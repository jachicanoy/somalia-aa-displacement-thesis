"""F1 climate (ADR-0004, amendment 1): ERA5-Land soil moisture and temperature, and MODIS NDVI, by district.

Inputs are the two CSV files exported from Google Earth Engine by scripts/gee/d2_era5land_modis_by_district.js
(data/raw/GEE/). The GEE script averages the pixels whose centre lies in each of the 74 COD-AB polygons
(same rule as CHIRPS). Here the values are converted to physical units, the soil layers are combined by depth,
Badhan/Dhahar take their parent's values, and the availability month is attached.

Availability (decision C, conservative): month m usable from origin m + 2. Observed on 2026-12-09: both
collections already contained November 2026 (ERA5-Land values of the last months may still be revised by ECMWF).
No anomaly or climatology is computed here.
"""
from __future__ import annotations  # modern type hints on Python 3.10

from pathlib import Path  # file paths

import pandas as pd  # tabular data

from .districts import PARENT  # Badhan -> Ceerigaabo, Dhahar -> Laasqoray

AVAILABILITY_LAG = 2  # months between the data month and the first origin allowed to use it
KELVIN = 273.15  # K -> degrees Celsius
LAYER_DEPTH_CM = {1: 7, 2: 21, 3: 72}  # ERA5-Land layer thickness: 0-7, 7-28, 28-100 cm


def _children(df: pd.DataFrame) -> pd.DataFrame:  # parent rule for districts without polygon
    """Append Badhan/Dhahar rows copying their parent district, flagged in `source`."""
    df = df.assign(source="own")  # own polygon
    extra = [df[df["district"] == p].assign(district=c, source=f"parent:{p}") for c, p in PARENT.items()]  # copies
    return pd.concat([df, *extra], ignore_index=True).sort_values(["district", "month"]).reset_index(drop=True)


def _available(df: pd.DataFrame) -> pd.DataFrame:  # attach the availability month
    """Add available_from = month + AVAILABILITY_LAG."""
    df["available_from"] = (pd.PeriodIndex(df["month"], freq="M") + AVAILABILITY_LAG).astype(str)  # rule C
    return df  # same frame


def era5land_by_district(csv: Path) -> pd.DataFrame:  # ERA5-Land table in physical units
    """Soil moisture (m3/m3) per layer and depth-weighted 0-28 / 0-100 cm; 2 m temperature mean and max (deg C)."""
    e = pd.read_csv(csv)  # GEE export
    l1, l2, l3 = (e[f"volumetric_soil_water_layer_{i}"] for i in (1, 2, 3))  # three soil layers
    d = LAYER_DEPTH_CM  # thicknesses
    out = pd.DataFrame({"district": e["district"], "month": e["month"],  # keys
                        "sm_0_7": l1,  # 0-7 cm
                        "sm_0_28": (d[1] * l1 + d[2] * l2) / (d[1] + d[2]),  # depth-weighted 0-28 cm (ADR: z 0-28 cm)
                        "sm_0_100": (d[1] * l1 + d[2] * l2 + d[3] * l3) / (d[1] + d[2] + d[3]),  # 0-100 cm
                        "t2m_c": e["temperature_2m"] - KELVIN,  # monthly mean temperature
                        "t2m_max_c": e["temperature_2m_max"] - KELVIN})  # monthly mean of daily maxima
    return _available(_children(out))  # add Badhan/Dhahar and availability


def ndvi_by_district(csv: Path) -> pd.DataFrame:  # MODIS NDVI table
    """Monthly NDVI (scale 0.0001 applied) and number of valid 1 km pixels."""
    n = pd.read_csv(csv)  # GEE export
    out = pd.DataFrame({"district": n["district"], "month": n["month"],  # keys
                        "ndvi": n["mean"] * 1e-4,  # MOD13A3 scale factor
                        "ndvi_pixels": n["count"].astype(int)})  # valid pixels behind the mean
    return _available(_children(out))  # add Badhan/Dhahar and availability
