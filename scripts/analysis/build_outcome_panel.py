"""
Build the outcome panel (thesis predictive core / P2), applying ADR-0001, ADR-0002 and ADR-0003.

What it does
------------
1. Aggregates PRMN/PSMN individuals by ORIGIN district (PreviousDistrict) and month (ADR-0001),
   total and by reason group (drought / conflict / flood / other).
2. Applies the ADR-0002 observation rule: an empty cell is 0 if detection exposure E_back3 >= 0.8,
   otherwise missing (NaN). Exposure comes from outputs/adr0002/origin_detection_exposure.csv,
   computed with past-only arrival activity and weights frozen on 2018-2023.
3. Flags the primary district set S2 (config/district_set_S2.csv; sha256 checked against config).
4. Computes the spike threshold per district (ADR-0003): p90 of observed cells in 2018-2023, only if the
   district has >= 48 observed months there; otherwise left empty and flagged for livelihood-zone pooling
   (pending zone data).

What it does NOT do
-------------------
No model, no baseline, no metric. Nothing here looks at the relationship between predictors and outcome,
and nothing is evaluated on V2 (2024-01..2026-08). Thresholds use 2018-2023 only.

Outputs
-------
data/processed/outcome_panel.csv          district, month, period, in_S2, exposure_back3, observed_record,
                                          y (NaN = missing), y_<reason>, spike_threshold, spike
data/processed/spike_thresholds.csv       district, n_obs_dev, p90_dev, rule
outputs/outcome_panel/summary.csv         cells, missing and zero shares by period and district set

Run: python scripts/analysis/build_outcome_panel.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "exploration"))
sys.path.insert(0, str(HERE.parent))
from _common import ROOT, read_sheet  # noqa: E402
from p1_build_panels import key, reason_group  # noqa: E402

CFG = yaml.safe_load(open(ROOT / "config/config.yaml"))
OC = CFG["outcome"]
PROC = ROOT / "data/processed"
SUMM = ROOT / "outputs/outcome_panel"
PROC.mkdir(parents=True, exist_ok=True)
SUMM.mkdir(parents=True, exist_ok=True)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def period_of(m: str) -> str:
    if OC["development_period"][0] <= m <= OC["development_period"][1]:
        return "development"
    if OC["out_of_time_test"][0] <= m <= OC["out_of_time_test"][1]:
        return "test_V2"
    if OC["sensitivity_period"][0] <= m <= OC["sensitivity_period"][1]:
        return "sensitivity"
    return "other"


def main() -> None:
    # --- integrity checks: raw file and district set must match config ------------------
    raw = ROOT / OC["file"]
    assert sha256(raw) == OC["sha256"], "raw PSMN export does not match config sha256"
    s2_path = ROOT / OC["district_set"]["file"]
    assert sha256(s2_path) == OC["district_set"]["sha256"], "district_set_S2.csv changed"
    s2 = set(pd.read_csv(s2_path)["district"])
    thr = OC["observation_rule"]["exposure_threshold"]

    # --- 1. aggregate by origin district and month --------------------------------------
    df = read_sheet(raw, OC["sheet"]).dropna(how="all")
    bad = df["PreviousDistrict"].isna() | df["PreviousDistrict"].astype(str).str.strip().isin(["0", "nan", ""])
    df = df[~bad].copy()
    df["district"] = df["PreviousDistrict"].map(key)
    df["month"] = pd.to_datetime(df["Month End"], errors="coerce").dt.to_period("M").astype(str)
    df["reason"] = df["Reason"].map(reason_group)
    df["ind"] = pd.to_numeric(df[OC["value"]], errors="coerce").fillna(0)
    tot = df.groupby(["district", "month"])["ind"].sum().rename("y_record")
    by_r = df.pivot_table(index=["district", "month"], columns="reason", values="ind",
                          aggfunc="sum", fill_value=0).add_prefix("y_")

    # --- 2. full grid + ADR-0002 rule ---------------------------------------------------
    expo = pd.read_csv(ROOT / "outputs/adr0002/origin_detection_exposure.csv")
    months = sorted(df["month"].unique())
    districts = sorted(set(df["district"]) | set(expo["district"]))
    grid = pd.MultiIndex.from_product([districts, months], names=["district", "month"]).to_frame(index=False)
    p = (grid.merge(tot.reset_index(), how="left", on=["district", "month"])
             .merge(by_r.reset_index(), how="left", on=["district", "month"])
             .merge(expo[["district", "month", "exposure_back3"]], how="left", on=["district", "month"]))
    p["exposure_back3"] = p["exposure_back3"].fillna(0.0)   # origins without 2018-23 outflow: no weights
    p["observed_record"] = p["y_record"].notna()
    zero_ok = ~p["observed_record"] & (p["exposure_back3"] >= thr)
    p["y"] = np.where(p["observed_record"], p["y_record"], np.where(zero_ok, 0.0, np.nan))
    rcols = [c for c in p.columns if c.startswith("y_") and c != "y_record"]
    for c in rcols:   # reason counts follow the same mask as the total
        p[c] = np.where(p["y"].isna(), np.nan, p[c].fillna(0.0))
    p = p.drop(columns="y_record")
    p["period"] = p["month"].map(period_of)
    p["in_S2"] = p["district"].isin(s2)

    # --- 4. spike thresholds (development only) -----------------------------------------
    minm = CFG["prediction"]["spike_event"]["min_observed_months_dev"]
    q = CFG["prediction"]["spike_event"]["quantile"]
    dev = p[(p["period"] == "development") & p["y"].notna()]
    th = dev.groupby("district")["y"].agg(n_obs_dev="size", p90_dev=lambda s: s.quantile(q)).reset_index()
    th["rule"] = np.where(th["n_obs_dev"] >= minm, "district_p90", "pool_by_livelihood_zone_PENDING")
    th.loc[th["rule"] != "district_p90", "p90_dev"] = np.nan
    th.to_csv(PROC / "spike_thresholds.csv", index=False)
    p = p.merge(th[["district", "p90_dev"]].rename(columns={"p90_dev": "spike_threshold"}),
                on="district", how="left")
    p["spike"] = np.where(p["y"].isna() | p["spike_threshold"].isna(), np.nan,
                          (p["y"] > p["spike_threshold"]).astype(float))

    cols = ["district", "month", "period", "in_S2", "exposure_back3", "observed_record", "y"] + rcols + \
           ["spike_threshold", "spike"]
    p[cols].to_csv(PROC / "outcome_panel.csv", index=False)

    # --- summary (coverage only; no model) ----------------------------------------------
    rows = []
    for (per, s2flag), g in p.groupby(["period", "in_S2"]):
        rows.append({"period": per, "set": "S2" if s2flag else "not_S2",
                     "districts": g["district"].nunique(), "cells": len(g),
                     "share_missing": round(g["y"].isna().mean(), 3),
                     "share_zero": round((g["y"] == 0).mean(), 3)})
    summ = pd.DataFrame(rows)
    summ.to_csv(SUMM / "summary.csv", index=False)
    print(summ.to_string(index=False))
    s2th = th[th["district"].isin(s2)]
    print(f"\nS2 districts with own spike threshold: {(s2th['rule'] == 'district_p90').sum()} / {len(s2)}; "
          f"pending pooling: {(s2th['rule'] != 'district_p90').sum()}")
    print(f"panel: {len(p)} rows, {p['district'].nunique()} districts, {p['month'].min()}..{p['month'].max()}")


if __name__ == "__main__":
    main()
