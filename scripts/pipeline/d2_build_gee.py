"""D2 - Convert the GEE exports (ERA5-Land, MODIS NDVI) into district x month predictor tables.

Output: data/interim/predictors/era5land_district_month.csv and ndvi_district_month.csv
Run:    python scripts/pipeline/d2_build_gee.py
"""
from __future__ import annotations  # modern type hints on Python 3.10

import sys  # import path handling
from pathlib import Path  # file paths

import pandas as pd  # tabular data

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import somdisp without installing it

from somdisp.config import INTERIM, PROCESSED, RAW  # noqa: E402  folders
from somdisp.gee import era5land_by_district, ndvi_by_district  # noqa: E402  converters


def main() -> None:  # convert, check and write
    keys = set(pd.read_csv(PROCESSED / "outcome_panel.csv", usecols=["district"])["district"])  # 76 PRMN keys
    for name, fn, src in [("era5land", era5land_by_district, "somdisp_era5land_district_month.csv"),
                          ("ndvi", ndvi_by_district, "somdisp_modis_ndvi_district_month.csv")]:  # two tables
        t = fn(RAW / "GEE" / src)  # convert
        assert set(t["district"]) == keys, f"{name}: district set differs from the outcome panel"  # 76 keys
        months = pd.period_range(t["month"].min(), t["month"].max(), freq="M").astype(str)  # full range
        assert len(t) == len(keys) * len(months), f"{name}: incomplete district x month grid"  # no gaps
        t.to_csv(INTERIM / "predictors" / f"{name}_district_month.csv", index=False)  # write
        print(f"{name}: {t['month'].min()}..{t['month'].max()}, {len(t)} rows, "
              f"nulls {int(t.drop(columns=['source']).isna().sum().sum())}")  # summary


if __name__ == "__main__":  # run as a script
    main()  # go
