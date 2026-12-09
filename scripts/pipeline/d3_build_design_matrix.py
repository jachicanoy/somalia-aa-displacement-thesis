"""D3 - Build the as-of design matrix (features only; no target, no model) and check it for leakage.

Output: data/processed/design_matrix_asof.csv   one row per district x origin (2018-01 .. last origin)
        outputs/d3/leakage_check.csv            cutoff violations per family (must all be 0)
        outputs/d3/coverage.csv                 share of missing values per feature and period
Run:    python scripts/pipeline/d3_build_design_matrix.py [--last-origin 2026-12]
"""
from __future__ import annotations  # modern type hints on Python 3.10

import argparse  # command-line options
import sys  # import path handling
from pathlib import Path  # file paths

import geopandas as gpd  # district layer
import pandas as pd  # tabular data

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import somdisp without installing it

from somdisp.config import INTERIM, OUTPUTS, PROCESSED, RAW, load_config, period_of  # noqa: E402
from somdisp.features import build_design_matrix, check_no_leakage  # noqa: E402

PRED = INTERIM / "predictors"  # predictor tables


def load_inputs() -> dict:  # every table the matrix needs
    """Read the predictor tables produced in D2 and the outcome panel."""
    return {"panel": pd.read_csv(PROCESSED / "outcome_panel.csv"),  # outcome (ADR-0001/0002)
            "layer": gpd.read_file(PRED / "district_geometry.gpkg"),  # polygons for contiguity
            "chirps": pd.read_csv(PRED / "chirps_district_month.csv"),  # F1 rainfall
            "era5land": pd.read_csv(PRED / "era5land_district_month.csv"),  # F1 soil moisture, temperature
            "ndvi": pd.read_csv(PRED / "ndvi_district_month.csv"),  # F1 vegetation
            "acled": pd.read_csv(PRED / "acled_district_month.csv"),  # F3 conflict
            "oni_txt": str(RAW / "CLIMATE_INDICES" / "v2026-12" / "oni.ascii.txt"),  # F2 ENSO
            "dmi_txt": str(PRED / "dmi_ersst_month.csv"),  # F2 IOD (ERSSTv5, scripts/pipeline/d3_update_indices.py)
            "prices": pd.read_csv(PRED / "fsnau_prices_district_month.csv"),  # F4 prices
            "fews": pd.read_csv(PRED / "fewsnet_classification_district_report.csv"),  # F4 classification
            "static": pd.read_csv(PRED / "static_district.csv")}  # F4 static


def main() -> None:  # build, check, summarise
    ap = argparse.ArgumentParser()  # options
    ap.add_argument("--last-origin", default="2026-12")  # last origin to build
    a = ap.parse_args()  # parse
    start = load_config()["features_start_origin"]  # 2018-01
    origins = [str(p) for p in pd.period_range(start, a.last_origin, freq="M")]  # all origins
    X = build_design_matrix(load_inputs(), origins)  # the matrix
    out = OUTPUTS / "d3"  # summaries
    out.mkdir(parents=True, exist_ok=True)  # create
    leak = check_no_leakage(X)  # cutoff check
    leak.to_csv(out / "leakage_check.csv", index=False)  # write
    print(leak.to_string(index=False))  # show
    assert leak["violations"].sum() == 0, "LEAKAGE: some feature uses information after its cutoff"  # hard stop
    X.to_csv(PROCESSED / "design_matrix_asof.csv", index=False)  # write the matrix
    X["period"] = X["origin"].map(period_of)  # development / test_V2 / other
    feats = [c for c in X.columns if c not in ("district", "origin", "in_S2", "period") and not c.startswith("cut_")]
    cov = X[X["in_S2"]].groupby("period")[feats].apply(lambda g: g.isna().mean()).T.round(3)  # missing share, S2
    cov.to_csv(out / "coverage.csv")  # write
    print(f"\nmatrix: {len(X)} rows x {len(feats)} features; origins {origins[0]}..{origins[-1]}")  # size
    print("features with > 5 % missing in S2 (by period):")  # flag gaps
    print(cov[(cov > 0.05).any(axis=1)].to_string())  # list


if __name__ == "__main__":  # run as a script
    main()  # go
