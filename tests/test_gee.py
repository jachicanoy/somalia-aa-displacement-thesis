"""GEE converters: physical units, depth weighting, parent rule and availability."""
import pandas as pd  # tabular data

from somdisp.gee import era5land_by_district, ndvi_by_district


def test_era5_units_depth_weights_and_children(tmp_path):  # synthetic GEE export for two parents
    f = tmp_path / "era5.csv"  # temporary file
    pd.DataFrame({"district": ["ceerigaabo", "laasqoray"], "month": ["2020-01", "2020-01"],
                  "volumetric_soil_water_layer_1": [0.10, 0.20], "volumetric_soil_water_layer_2": [0.20, 0.20],
                  "volumetric_soil_water_layer_3": [0.30, 0.20], "temperature_2m": [300.15, 300.15],
                  "temperature_2m_max": [310.15, 310.15]}).to_csv(f, index=False)  # write
    t = era5land_by_district(f).set_index("district")  # convert
    assert abs(t.loc["ceerigaabo", "sm_0_28"] - (7 * 0.1 + 21 * 0.2) / 28) < 1e-12  # depth-weighted 0-28 cm
    assert abs(t.loc["ceerigaabo", "sm_0_100"] - (7 * 0.1 + 21 * 0.2 + 72 * 0.3) / 100) < 1e-12  # 0-100 cm
    assert abs(t.loc["ceerigaabo", "t2m_c"] - 27.0) < 1e-9  # Kelvin -> Celsius
    assert t.loc["badhan", "source"] == "parent:ceerigaabo" and t.loc["dhahar", "source"] == "parent:laasqoray"
    assert t.loc["badhan", "available_from"] == "2020-03"  # month + 2


def test_ndvi_scale(tmp_path):  # MOD13A3 scale factor
    f = tmp_path / "ndvi.csv"  # temporary file
    pd.DataFrame({"district": ["ceerigaabo", "laasqoray"], "month": ["2020-01"] * 2, "mean": [2500.0, 5000.0],
                  "count": [10, 20]}).to_csv(f, index=False)  # write
    t = ndvi_by_district(f).set_index("district")  # convert
    assert t.loc["ceerigaabo", "ndvi"] == 0.25 and t.loc["laasqoray", "ndvi_pixels"] == 20  # scaled, counts kept
