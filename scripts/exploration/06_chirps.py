"""Step 06 - Audit of the CHIRPS-derived CSVs (Somalia_CHIRPS_P95_P10_<year>.csv).

Context
-------
These files are NOT raw CHIRPS: they are region-level (admin1) monthly
aggregates with precomputed thresholds (p95_flood_mm, p10_drought_mm) and
flags, produced earlier by an undocumented script (likely Google Earth
Engine). Before reusing them we check:
  1. spatial unit (admin1 = 18 regions vs. district needed for the outcome);
  2. whether the thresholds are constant across years for a given
     region-month -> if so they were computed on the WHOLE period
     (1995-2025), which includes future years relative to any forecast
     origin = look-ahead leakage;
  3. the meaning of the flags (binary or fractional?);
  4. completeness (regions x months).

Outputs
-------
outputs/exploration/06_chirps_audit.csv
outputs/exploration/06_chirps_threshold_variation.csv

Run
---
python scripts/exploration/06_chirps.py
"""
from __future__ import annotations

import pandas as pd

from _common import OUT, RAW


def main() -> None:
    files = sorted((RAW / "CHIRPS").glob("Somalia_CHIRPS_P95_P10_*.csv"))
    df = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)

    # 1-4: structure and completeness
    expected = df["adm1_name"].nunique() * df["year"].nunique() * 12
    audit = {
        "n_files": len(files),
        "columns": list(df.columns),
        "years": f"{df.year.min()}-{df.year.max()}",
        "n_regions_adm1": df["adm1_name"].nunique(),
        "rows": len(df), "expected_rows_region_x_month": expected,
        "flood_flag_distinct_values": df["flood_flag"].nunique(),
        "flood_flag_is_binary": bool(df["flood_flag"].isin([0, 1]).all()),
        "drought_flag_is_binary": bool(df["drought_flag"].isin([0, 1]).all()),
        "precip_rounded_to_integer_mm": bool((df["precip_mm"] % 1 == 0).all()),
    }

    # 2: are thresholds identical across years for each region-month?
    var = (df.groupby(["adm1_name", "month"])
           .agg(p95_distinct=("p95_flood_mm", "nunique"), p10_distinct=("p10_drought_mm", "nunique"))
           .reset_index())
    var.to_csv(OUT / "06_chirps_threshold_variation.csv", index=False)
    audit["share_region_months_constant_p95"] = round((var.p95_distinct == 1).mean(), 3)
    audit["share_region_months_constant_p10"] = round((var.p10_distinct == 1).mean(), 3)

    # 3: does flood_flag relate to precip > p95? (if not binary, it is something else,
    #    e.g. a fraction of pixels above threshold - undocumented)
    audit["corr_flood_flag_vs_precip_gt_p95"] = round(
        df["flood_flag"].corr((df["precip_mm"] > df["p95_flood_mm"]).astype(float)), 3)

    pd.Series(audit).to_csv(OUT / "06_chirps_audit.csv", header=["value"])
    for k, v in audit.items():
        print(f"{k:40s} {v}")
    print("\nflood_flag summary:\n", df["flood_flag"].describe().round(3).to_string())


if __name__ == "__main__":
    main()
