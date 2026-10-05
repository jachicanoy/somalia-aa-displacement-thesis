"""
F3 conflict (ADR-0004): ACLED events and fatalities by PRMN district key and month.

* Source: ACLED export 2026-04-28 (single vintage; last event 2026-04-24). ACLED records are revised
  long after the event (median last modification 1,199 days after the event, audit Step 05), so any
  model using these features gives an OPTIMISTIC bound of the conflict contribution (ADR-0003/0004).
* Unit: ACLED admin2 name mapped with the common crosswalk (p1_build_panels.key). ACLED codes
  Mogadishu as admin2 'Banadir', matching the PRMN 'banadir' key.
* Badhan and Dhahar (PRMN districts without their own ACLED admin2 / COD-AB polygon) inherit the
  values of their parent district, the same rule used for CHIRPS. [VERIFICAR parents]
* Month = calendar month of event_date. Months without events are explicit zeros for every district
  (ACLED is an event dataset with national coverage, unlike PRMN).
* Months after the last fully covered month (2026-03) are left out: April 2026 is partial.

No lag, window or neighbour aggregation is applied here; that is done in the feature step.

Output: data/interim/predictors/acled_district_month.csv
Run:    python scripts/predictors/build_acled_district.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts/exploration"), str(ROOT / "scripts/analysis")]
from p1_build_panels import key  # noqa: E402

RAW = ROOT / "data/raw/ACLED/ACLED Data_2026-04-28.csv"
OUT = ROOT / "data/interim/predictors"
OUT.mkdir(parents=True, exist_ok=True)
PARENT = {"badhan": "ceerigaabo", "dhahar": "laasqoray"}     # same as CHIRPS step [VERIFICAR]
LAST_FULL_MONTH = "2026-03"
TYPES = {
    "Battles": "battles",
    "Violence against civilians": "vac",
    "Explosions/Remote violence": "explosions",
    "Strategic developments": "strategic",
    "Protests": "protests",
    "Riots": "riots",
}


def main() -> None:
    a = pd.read_csv(RAW, usecols=["country", "admin2", "event_date", "event_type", "fatalities"],
                    low_memory=False)
    a = a[(a["country"] == "Somalia") & a["admin2"].notna()].copy()
    a["district"] = a["admin2"].map(key)
    a["month"] = pd.to_datetime(a["event_date"]).dt.to_period("M").astype(str)
    a = a[a["month"] <= LAST_FULL_MONTH]
    a["type"] = a["event_type"].map(TYPES)

    ev = a.pivot_table(index=["district", "month"], columns="type", values="fatalities",
                       aggfunc="size", fill_value=0).add_prefix("ev_")
    fat = a.groupby(["district", "month"])["fatalities"].sum().rename("fatalities")
    df = ev.join(fat)
    df["ev_total"] = ev.sum(axis=1)

    keys = sorted(set(pd.read_csv(ROOT / "data/processed/outcome_panel.csv")["district"]))
    months = [str(p) for p in pd.period_range(a["month"].min(), LAST_FULL_MONTH, freq="M")]
    grid = pd.MultiIndex.from_product([keys, months], names=["district", "month"])
    df = df.reindex(grid, fill_value=0).reset_index()
    for child, parent in PARENT.items():
        df.loc[df["district"] == child, df.columns[2:]] = df.loc[df["district"] == parent, df.columns[2:]].values
    df.to_csv(OUT / "acled_district_month.csv", index=False)
    print(df.groupby(df["month"].str[:4])[["ev_total", "fatalities"]].sum())
    print(f"rows {len(df)}, districts {df['district'].nunique()}, months {months[0]}..{months[-1]}")


if __name__ == "__main__":
    main()
