"""F1 climate (ADR-0004): CHIRPS v2.0 monthly precipitation averaged over each district.

Migrated from scripts/predictors/build_chirps_district.py (October 2026) with the same algorithm:
the district mean is the average of the valid 0.05-degree pixels whose centre falls inside the district polygon
(COD-AB v03, Banadir dissolved; layer data/interim/predictors/district_geometry.gpkg). Badhan and Dhahar take
the value of their parent district (somdisp.districts.PARENT).

Change on 2026-12-08: the Climate Hazards Center moved CHIRPS v2.0 from /products/CHIRPS-2.0/ to
/products/CHIRPS/v2.0/. The HTTP Last-Modified date of every file is kept as evidence of the publication lag.
No climatology, anomaly or threshold is computed here (feature step, climatology 1981-2017 only).
"""
from __future__ import annotations  # modern type hints on Python 3.10

import gzip  # the monthly GeoTIFFs are gzip-compressed
import hashlib  # fingerprint of each downloaded file
import io  # in-memory bytes buffer
import time  # pause between download retries

import geopandas as gpd  # district polygons
import numpy as np  # numerical arrays
import pandas as pd  # tabular data
import rasterio  # GeoTIFF reading
import requests  # HTTP downloads
from rasterio.features import rasterize  # polygons -> pixel labels
from rasterio.windows import from_bounds  # crop the Africa grid to Somalia

BASE = "https://data.chc.ucsb.edu/products/CHIRPS/v2.0/africa_monthly/tifs/chirps-v2.0.{y}.{m:02d}.tif.gz"  # new path


def url(month: str) -> str:  # file URL for a 'YYYY-MM' month
    """CHIRPS v2.0 Africa monthly GeoTIFF URL."""
    y, m = int(month[:4]), int(month[5:7])  # split year and month
    return BASE.format(y=y, m=m)  # fill the template


def fetch(month: str, retries: int = 6) -> dict:  # download one month with retries
    """Download a month; return its decompressed bytes, Last-Modified header, size and SHA-256."""
    u = url(month)  # file address
    for attempt in range(retries):  # transient network errors are frequent
        try:
            r = requests.get(u, timeout=120)  # download
            r.raise_for_status()  # raise on 4xx/5xx
            break  # success
        except requests.RequestException:  # network or HTTP error
            if attempt == retries - 1:  # last attempt failed
                raise  # give up
            time.sleep(5 * (attempt + 1))  # wait longer each time
    return {"month": month, "url": u, "last_modified": r.headers.get("Last-Modified"),  # publication evidence
            "bytes": len(r.content), "sha256": hashlib.sha256(r.content).hexdigest(),  # integrity
            "tif": gzip.decompress(r.content)}  # decompressed GeoTIFF bytes


def latest_available(start: str | None = None) -> str:  # newest published month
    """Walk back from the current month until a CHIRPS file exists."""
    p = pd.Period.now("M") if start is None else pd.Period(start, "M")  # starting point
    while requests.head(url(str(p)), timeout=60).status_code != 200:  # not published yet
        p -= 1  # previous month
    return str(p)  # 'YYYY-MM'


def district_means(tif: bytes, layer: gpd.GeoDataFrame) -> pd.DataFrame:
    """Mean precipitation (mm) and pixel count per district polygon for one monthly GeoTIFF."""
    real = layer[layer["parent"].isna()].reset_index(drop=True)  # districts with their own polygon
    bounds = real.total_bounds + np.array([-0.1, -0.1, 0.1, 0.1])  # Somalia bounding box plus a margin
    with rasterio.MemoryFile(io.BytesIO(tif)) as mf, mf.open() as src:  # open the GeoTIFF from memory
        win = from_bounds(*bounds, transform=src.transform)  # pixel window covering Somalia
        arr = src.read(1, window=win).astype("float32")  # read only that window
        arr[arr < 0] = np.nan  # -9999 = no data (sea)
        transform = src.window_transform(win)  # georeference of the window
    labels = rasterize(((g, i + 1) for i, g in enumerate(real.geometry)),  # pixel centre -> district index (1..n)
                       out_shape=arr.shape, transform=transform, fill=0, dtype="int32")  # 0 = outside all districts
    lab, v = labels.ravel(), arr.ravel()  # flatten
    ok = (lab > 0) & ~np.isnan(v)  # valid pixels inside a district
    s = np.bincount(lab[ok], weights=v[ok], minlength=len(real) + 1)  # sum of precipitation per district
    n = np.bincount(lab[ok], minlength=len(real) + 1)  # number of pixels per district
    out = pd.DataFrame({"district": real["district"],  # one row per district
                        "precip_mm": np.where(n[1:] > 0, s[1:] / np.maximum(n[1:], 1), np.nan),  # mean (NaN if empty)
                        "n_pixels": n[1:].astype(int)})  # pixel count
    for _, r in layer[layer["parent"].notna()].iterrows():  # Badhan and Dhahar
        e = out[out["district"] == r["parent"]].copy()  # parent's value
        e["district"] = r["district"]  # relabel
        out = pd.concat([out, e], ignore_index=True)  # append
    return out  # district, precip_mm, n_pixels
