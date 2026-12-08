"""F4 static covariates (ADR-0004): population (WorldPop 2017) and livelihood zones (FEWS NET SO_LHZ_2015).

* Population: WorldPop Global 1 km, UN-adjusted, year 2017 = last year before the development period, so no
  later information enters a static variable. Sum of the pixels whose centre lies in the district polygon
  (same rasterisation rule as CHIRPS). Note: WorldPop 2000-2020 was modelled retrospectively (published 2020).
* Livelihood zones: FEWS NET layer SO_LHZ_2015 (valid 2015 -> present). The `zone_type` attribute delivered by the
  FEWS NET API is inconsistent with the zone names (e.g. 'Hawd Pastoral' coded 'agro_pastoral', riverine zones coded
  'mining'), so it is NOT used. The livelihood system of each zone is fixed below from its official name.
* Badhan and Dhahar take their parent's values (somdisp.districts.PARENT); population is then the parent's total.
"""
from __future__ import annotations  # modern type hints on Python 3.10

import json  # read the FEWS NET GeoJSON (pyogrio does not parse its properties)
from pathlib import Path  # file paths

import geopandas as gpd  # polygons
import numpy as np  # numerical arrays
import pandas as pd  # tabular data
import rasterio  # GeoTIFF reading
from rasterio.features import rasterize  # polygons -> pixel labels

EQUAL_AREA = "ESRI:102022"  # Africa Albers Equal Area Conic: areas in m2 for the overlay

# FEWS NET SO_LHZ_2015 zone code -> livelihood system (fixed a priori from the zone name; 19 zones).
LIVELIHOOD_SYSTEM: dict[str, str] = {
    "SO2015L101": "pastoral",      # Guban Pastoral
    "SO2015L102": "pastoral",      # West Golis Pastoral
    "SO2015L103": "agropastoral",  # Northwestern Agropastoral
    "SO2015L104": "agropastoral",  # Togdheer Agropastoral
    "SO2015L105": "pastoral",      # Hawd Pastoral
    "SO2015L106": "pastoral",      # Northern Inland Pastoral - Goats and Sheep
    "SO2015L107": "pastoral",      # East Golis - Frankincense, Goats, and Fishing
    "SO2015L108": "pastoral",      # Coastal Deeh Pastoral and Fishing
    "SO2015L109": "pastoral",      # Addun Pastoral
    "SO2015L110": "agropastoral",  # Cowpea Belt Agropastoral
    "SO2015L111": "pastoral",      # Southern Inland Pastoral - Camels, Goats, Sheep, and Cattle
    "SO2015L112": "agropastoral",  # Southern Agropastoral - Goats, Camels, and Sorghum
    "SO2015L113": "riverine",      # Riverine Pump Irrigation
    "SO2015L114": "riverine",      # Riverine Gravity Irrigation
    "SO2015L115": "agropastoral",  # Sorghum High Potential Agropastoral
    "SO2015L116": "agropastoral",  # Bay Bakool Low Potential Agropastoral
    "SO2015L117": "agropastoral",  # Southern Rainfed Agropastoral - Maize, Cattle, and Goats
    "SO2015L118": "pastoral",      # Juba Pastoral - Cattle and Goats
    "SO2015L119": "urban",         # Urban
}


def load_livelihood_zones(geojson: Path) -> gpd.GeoDataFrame:  # FEWS NET zones, 2015 layer only
    """Read the FEWS NET livelihood-zone GeoJSON and keep the SO_LHZ_2015 layer with its fixed system label."""
    feats = json.loads(Path(geojson).read_text(encoding="utf-8"))["features"]  # raw features
    z = gpd.GeoDataFrame.from_features(feats, crs=4326)  # parse properties explicitly
    z = z[z["layer_name"] == "SO_LHZ_2015"][["fnid", "name", "geometry"]].copy()  # current layer only
    z["system"] = z["fnid"].map(LIVELIHOOD_SYSTEM)  # fixed label
    assert z["system"].notna().all(), "unknown livelihood zone code"  # every zone must be mapped
    return z.reset_index(drop=True)  # 19 zones


def livelihood_by_district(layer: gpd.GeoDataFrame, zones: gpd.GeoDataFrame) -> pd.DataFrame:
    """Area shares of each livelihood system per district, and the dominant zone (largest area)."""
    real = layer[layer["parent"].isna()][["district", "geometry"]].to_crs(EQUAL_AREA)  # own polygons, equal-area
    zz = zones.to_crs(EQUAL_AREA)  # zones in the same projection
    inter = gpd.overlay(real, zz, how="intersection", keep_geom_type=True)  # district x zone pieces
    inter["area"] = inter.geometry.area  # m2 of each piece
    tot = inter.groupby("district")["area"].transform("sum")  # district area covered by zones
    inter["share"] = inter["area"] / tot  # share of the district in each piece
    sys_share = inter.pivot_table(index="district", columns="system", values="share", aggfunc="sum",
                                  fill_value=0.0)  # share by livelihood system
    sys_share = sys_share.reindex(columns=["pastoral", "agropastoral", "riverine", "urban"], fill_value=0.0)
    sys_share.columns = [f"lhz_share_{c}" for c in sys_share.columns]  # lhz_share_pastoral, ...
    dom = (inter.groupby(["district", "fnid", "name", "system"])["share"].sum().reset_index()  # zone shares
               .sort_values(["district", "share"], ascending=[True, False]).drop_duplicates("district"))  # largest
    dom = dom.rename(columns={"fnid": "lhz_dominant_code", "name": "lhz_dominant_name",
                              "system": "lhz_dominant_system", "share": "lhz_dominant_share"})  # explicit names
    out = dom.merge(sys_share.reset_index(), on="district", how="left")  # one row per district
    return _add_children(out, layer)  # Badhan and Dhahar


def population_by_district(tif: Path, layer: gpd.GeoDataFrame) -> pd.DataFrame:  # WorldPop sum per district
    """Population (sum of WorldPop pixels whose centre lies in the district), area (km2) and density."""
    real = layer[layer["parent"].isna()].reset_index(drop=True)  # own polygons
    with rasterio.open(tif) as src:  # WorldPop GeoTIFF (EPSG:4326)
        arr = src.read(1).astype("float64")  # people per pixel
        arr[arr < 0] = np.nan  # nodata is a large negative number
        labels = rasterize(((g, i + 1) for i, g in enumerate(real.to_crs(src.crs).geometry)),  # district index
                           out_shape=arr.shape, transform=src.transform, fill=0, dtype="int32")  # pixel labels
    lab, v = labels.ravel(), arr.ravel()  # flatten
    ok = (lab > 0) & ~np.isnan(v)  # valid pixels inside a district
    pop = np.bincount(lab[ok], weights=v[ok], minlength=len(real) + 1)[1:]  # people per district
    area = real.to_crs(EQUAL_AREA).geometry.area.to_numpy() / 1e6  # km2
    out = pd.DataFrame({"district": real["district"], "pop_2017": pop, "area_km2": area,
                        "pop_density_2017": pop / area})  # people per km2
    return _add_children(out, layer)  # Badhan and Dhahar


def _add_children(df: pd.DataFrame, layer: gpd.GeoDataFrame) -> pd.DataFrame:  # parent rule
    """Append Badhan/Dhahar rows copying their parent's values and flag them."""
    df = df.copy()  # do not modify the input
    df["source"] = "own"  # own polygon
    extra = []  # child rows
    for _, r in layer[layer["parent"].notna()].iterrows():  # Badhan and Dhahar
        e = df[df["district"] == r["parent"]].copy()  # parent's row
        e["district"] = r["district"]  # relabel
        e["source"] = f"parent:{r['parent']}"  # flag
        extra.append(e)  # collect
    return pd.concat([df, *extra], ignore_index=True).sort_values("district").reset_index(drop=True)  # tidy
