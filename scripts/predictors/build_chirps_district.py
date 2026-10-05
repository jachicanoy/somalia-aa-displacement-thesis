"""
F1 climate (ADR-0004): CHIRPS v2.0 monthly precipitation aggregated to PRMN district keys.

Steps
-----
1. District geometry: OCHA COD-AB admin2 (v03, valid 2025-01-08, CC BY-IGO), names mapped to the PRMN
   keys with the same crosswalk used elsewhere (p1_build_panels.key). Banadir sub-districts are
   dissolved into one 'banadir' unit (PRMN reports Banadir as one district).
   Two PRMN districts have no COD-AB polygon (Badhan, Dhahar: newer districts). They take the climate
   of the COD-AB district that contains their town (PARENT below). [VERIFICAR coordinates/parents]
2. For every month 1981-01 .. latest, download the CHIRPS Africa monthly GeoTIFF, crop it to Somalia,
   and average all valid pixels whose centre falls inside each district (0.05 deg grid). The file is
   deleted after use; only the cropped stack and district means are kept.
3. The HTTP Last-Modified date of each file is stored as evidence of the publication lag
   (ADR-0003/0004: information available at the origin).

No climatology, anomaly or threshold is computed here (that is done in the feature step with
1981-2017 only).

Outputs (data/interim/predictors/)
----------------------------------
chirps_district_month.csv     district, month, precip_mm, n_pixels
chirps_file_metadata.csv      month, url, last_modified, bytes, sha256
chirps_somalia_stack.npz      cropped monthly grids (float32) + transform, for reproducibility
district_geometry.gpkg        the 76-unit district layer actually used (PRMN keys)

Run: python scripts/predictors/build_chirps_district.py [--workers 8] [--start 1981-01]
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import requests
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from shapely.geometry import Point

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts/exploration"), str(ROOT / "scripts/analysis")]
from p1_build_panels import key  # noqa: E402

BASE = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/africa_monthly/tifs/chirps-v2.0.{y}.{m:02d}.tif.gz"
COD = ROOT / "data/raw/COD_AB/som_admin2.geojson"
OUT = ROOT / "data/interim/predictors"
OUT.mkdir(parents=True, exist_ok=True)
# Approximate town coordinates for PRMN districts missing from COD-AB v03. [VERIFICAR]
MISSING_TOWNS = {"badhan": (48.33, 10.71), "dhahar": (48.85, 9.77)}


def district_layer() -> gpd.GeoDataFrame:
    g = gpd.read_file(COD)[["adm2_name", "adm2_pcode", "adm1_name", "geometry"]]
    g["district"] = np.where(g["adm1_name"] == "Banadir", "banadir", g["adm2_name"].map(key))
    g = g.dissolve(by="district", as_index=False, aggfunc="first")
    rows = []
    for d, (lon, lat) in MISSING_TOWNS.items():
        parent = g[g.contains(Point(lon, lat))]
        assert len(parent) == 1, d
        r = parent.iloc[0].copy()
        r["parent"] = r["district"]
        r["district"] = d
        rows.append(r)
    g["parent"] = None
    g = pd.concat([g, gpd.GeoDataFrame(rows, crs=g.crs)], ignore_index=True)
    return g


def fetch(ym):
    y, m = ym
    url = BASE.format(y=y, m=m)
    for attempt in range(6):                       # retry transient resets (proxy / server)
        try:
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 5:
                raise
            time.sleep(5 * (attempt + 1))
    raw = gzip.decompress(r.content)
    return ym, url, r.headers.get("Last-Modified"), len(r.content), hashlib.sha256(r.content).hexdigest(), raw


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--start", default="1981-01")
    ap.add_argument("--end", default=None)
    a = ap.parse_args()

    g = district_layer()
    g.to_file(OUT / "district_geometry.gpkg", driver="GPKG")
    real = g[g["parent"].isna()].reset_index(drop=True)          # polygons used for rasterizing
    bounds = real.total_bounds + np.array([-0.1, -0.1, 0.1, 0.1])

    end = a.end
    if end is None:  # latest file actually published
        p = pd.Period.now("M")
        while requests.head(BASE.format(y=p.year, m=p.month), timeout=60).status_code != 200:
            p -= 1
        end = str(p)
    months = pd.period_range(a.start, end, freq="M")
    print(f"months {months[0]}..{months[-1]} ({len(months)}); districts {len(g)}")

    grids, meta, rows = [], [], []
    labels = transform = None
    with ThreadPoolExecutor(a.workers) as ex:
        for (y, m), url, lm, nbytes, sha, raw in ex.map(fetch, [(p.year, p.month) for p in months]):
            with rasterio.MemoryFile(io.BytesIO(raw)) as mf, mf.open() as src:
                win = from_bounds(*bounds, transform=src.transform)
                arr = src.read(1, window=win).astype("float32")
                arr[arr < 0] = np.nan                                  # -9999 nodata (sea)
                if labels is None:
                    transform = src.window_transform(win)
                    labels = rasterize(((geom, i + 1) for i, geom in enumerate(real.geometry)),
                                       out_shape=arr.shape, transform=transform, fill=0, dtype="int32")
            grids.append(arr)
            meta.append({"month": f"{y}-{m:02d}", "url": url, "last_modified": lm, "bytes": nbytes, "sha256": sha})
            lab = labels.ravel()
            v = arr.ravel()
            ok = (lab > 0) & ~np.isnan(v)
            s = np.bincount(lab[ok], weights=v[ok], minlength=len(real) + 1)
            n = np.bincount(lab[ok], minlength=len(real) + 1)
            for i, d in enumerate(real["district"]):
                rows.append({"district": d, "month": f"{y}-{m:02d}",
                             "precip_mm": s[i + 1] / n[i + 1] if n[i + 1] else np.nan, "n_pixels": int(n[i + 1])})

    df = pd.DataFrame(rows)
    # districts without polygon inherit the parent's climate
    extra = []
    for _, r in g[g["parent"].notna()].iterrows():
        e = df[df["district"] == r["parent"]].copy()
        e["district"] = r["district"]
        extra.append(e)
    df = pd.concat([df, *extra], ignore_index=True).sort_values(["district", "month"])
    df.to_csv(OUT / "chirps_district_month.csv", index=False)
    pd.DataFrame(meta).to_csv(OUT / "chirps_file_metadata.csv", index=False)
    np.savez_compressed(OUT / "chirps_somalia_stack.npz", grids=np.stack(grids),
                        months=np.array([m["month"] for m in meta]), transform=np.array(transform)[:6],
                        labels=labels, districts=np.array(real["district"]))
    print(df.groupby("district")["n_pixels"].first().describe())
    print(f"rows {len(df)}; districts {df['district'].nunique()}")


if __name__ == "__main__":
    main()
