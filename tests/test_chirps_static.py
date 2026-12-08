"""CHIRPS district means and static covariates on synthetic rasters and polygons."""
import io  # in-memory bytes

import geopandas as gpd  # polygons
import numpy as np  # arrays
import pandas as pd  # tables
import rasterio  # write a test GeoTIFF
from rasterio.transform import from_origin  # georeference of the test grid
from shapely.geometry import box  # rectangular polygons

from somdisp.chirps import district_means, url
from somdisp.static import LIVELIHOOD_SYSTEM, _add_children


def _layer():  # two districts side by side plus one child without polygon
    g = gpd.GeoDataFrame({"district": ["ceerigaabo", "laasqoray", "badhan"],  # real, real, child
                          "parent": [None, None, "ceerigaabo"],
                          "geometry": [box(0, 0, 1, 1), box(1, 0, 2, 1), box(0, 0, 1, 1)]}, crs=4326)
    return g  # layer like district_geometry.gpkg


def _tif(values):  # 2 x 4 grid of 0.5-degree pixels covering x 0..2, y 0..1
    buf = io.BytesIO()  # in-memory file
    with rasterio.open(buf, "w", driver="GTiff", height=2, width=4, count=1, dtype="float32", crs="EPSG:4326",
                       transform=from_origin(0, 1, 0.5, 0.5)) as dst:  # top-left at (0, 1)
        dst.write(np.array(values, dtype="float32"), 1)  # pixel values
    return buf.getvalue()  # GeoTIFF bytes


def test_chirps_means_nodata_and_parent():  # mean of pixel centres, -9999 ignored, child copies parent
    tif = _tif([[10, 20, 30, -9999], [30, 40, 50, 70]])  # left half = district 1, right half = district 2
    out = district_means(tif, _layer()).set_index("district")  # compute
    assert out.loc["ceerigaabo", "precip_mm"] == 25.0 and out.loc["ceerigaabo", "n_pixels"] == 4  # (10+20+30+40)/4
    assert out.loc["laasqoray", "precip_mm"] == 50.0 and out.loc["laasqoray", "n_pixels"] == 3  # nodata pixel dropped
    assert out.loc["badhan", "precip_mm"] == 25.0  # Badhan takes Ceerigaabo


def test_chirps_url_uses_new_server_path():  # path moved by the CHC in 2026
    assert url("2026-10").endswith("/products/CHIRPS/v2.0/africa_monthly/tifs/chirps-v2.0.2026.10.tif.gz")


def test_every_2015_zone_has_a_fixed_system():  # 19 zones, 4 systems, no free text
    assert len(LIVELIHOOD_SYSTEM) == 19  # complete mapping of SO_LHZ_2015
    assert set(LIVELIHOOD_SYSTEM.values()) == {"pastoral", "agropastoral", "riverine", "urban"}  # closed set


def test_children_are_flagged():  # Badhan row copied and flagged
    df = pd.DataFrame({"district": ["ceerigaabo"], "pop_2017": [100.0]})  # parent only
    out = _add_children(df, _layer()).set_index("district")  # add child
    assert out.loc["badhan", "pop_2017"] == 100.0 and out.loc["badhan", "source"] == "parent:ceerigaabo"
