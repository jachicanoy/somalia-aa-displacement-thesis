"""D2 - Build the F4 vulnerability predictors (FEWS NET classification and FSNAU prices) by district.

Inputs (data/raw/FEWSNET/, see ACCESS_DATE.txt): fdw_ipcphase_SO.csv and fdw_marketpricefacts_SO.csv.
Region of each district: COD-AB admin1 from data/interim/predictors/district_geometry.gpkg (built in October).

Outputs (data/interim/predictors/):
  fewsnet_classification_district_report.csv   district x Outlook report (Feb/Jun/Oct), available_from = R + 2
  fsnau_prices_district_month.csv              district x month, available_from = month + 2, B1 imputation flag
  outputs/d2_f4/coverage_summary.csv           coverage only (no relation with the outcome)

Run: python scripts/pipeline/d2_build_f4.py
"""
from __future__ import annotations  # modern type hints on Python 3.10

import sys  # import path handling
from pathlib import Path  # file paths

import geopandas as gpd  # read the district layer
import pandas as pd  # tabular data

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import somdisp without installing it

from somdisp.config import INTERIM, OUTPUTS, PROCESSED, RAW, period_of  # noqa: E402  folders and period labels
from somdisp.fewsnet import classification_by_report, prices_by_district  # noqa: E402  F4 builders


def main() -> None:  # build both tables and a coverage summary
    out_dir = INTERIM / "predictors"  # predictor tables live here
    summ_dir = OUTPUTS / "d2_f4"  # coverage summaries
    summ_dir.mkdir(parents=True, exist_ok=True)  # create if needed

    geo = gpd.read_file(INTERIM / "predictors" / "district_geometry.gpkg")  # 76 PRMN district units
    dr = geo[["district", "adm1_name"]].rename(columns={"adm1_name": "region"})  # district -> region
    keys = set(pd.read_csv(PROCESSED / "outcome_panel.csv", usecols=["district"])["district"])  # PRMN universe
    assert keys == set(dr["district"]), "district layer and outcome panel disagree"  # same 76 keys

    cls = classification_by_report(RAW / "FEWSNET" / "fdw_ipcphase_SO.csv")  # FEWS NET by district and report
    cls = cls[cls["district"].isin(keys)]  # PRMN districts only
    missing_cls = sorted(keys - set(cls["district"]))  # districts without any classification
    cls.to_csv(out_dir / "fewsnet_classification_district_report.csv", index=False)  # write

    pr = prices_by_district(RAW / "FEWSNET" / "fdw_marketpricefacts_SO.csv", dr)  # prices by district and month
    pr.to_csv(out_dir / "fsnau_prices_district_month.csv", index=False)  # write

    pr["period"] = pr["month"].map(period_of)  # development / test_V2 / other
    rows = []  # coverage summary rows
    for per, g in pr.groupby("period"):  # by study period
        rows.append({"table": "prices", "period": per, "district_months": len(g),
                     "share_own_market": round((~g["imputed"]).mean(), 3),  # cells with a market in the district
                     "share_cereal_missing": round(g["cereal_usd"].isna().mean(), 3),  # cells without any value
                     "share_water_missing": round(g["water_usd"].isna().mean(), 3)})
    rep = cls.drop_duplicates("report_month")["report_month"]  # distinct reports
    rows.append({"table": "classification", "period": "all", "district_months": len(cls),
                 "reports": len(rep), "first_report": rep.min(), "last_report": rep.max(),
                 "districts": cls["district"].nunique(), "districts_missing": ";".join(missing_cls)})
    s = pd.DataFrame(rows)  # summary table
    s.to_csv(summ_dir / "coverage_summary.csv", index=False)  # write
    print(s.to_string(index=False))  # show
    print("\nOutlook reports used:", ", ".join(sorted(rep)))  # list the reports
    print("Districts filled from FEWS NET parent:", sorted(cls.loc[cls["source"] != "own", "district"].unique()))


if __name__ == "__main__":  # run only as a script
    main()  # build
