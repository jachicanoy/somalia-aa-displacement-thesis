"""
ADR-0002 support: observation coverage of the PRMN/PSMN outcome (descriptive only).

Purpose
-------
The outcome fixed in ADR-0001 is *reported displacement by district of origin*
(PreviousDistrict), monthly. PRMN/PSMN never records zeros: a district-month with
no row can mean "nobody left" or "nobody was recorded". This script describes the
observation process so that ADR-0002 can fix, *before any model is trained*:

1. the zero-vs-missing rule;
2. the district set;
3. the temporal resolution (monthly main, weekly secondary?).

Key point: origin-side counts are observed *through the arrival network*. People
leaving district o are only counted if they arrive in a monitored district d. So
the observability of an origin depends on which arrival districts are monitored,
not on whether the origin itself is monitored.

What it computes (no predictive result, no model)
-------------------------------------------------
A. Arrival-network activity per district-month (proxy for monitoring), three rules:
   - same  : >=1 arrival record in month t;
   - back3 : >=1 arrival record in t-2..t (uses only past information);
   - win5  : >=1 arrival record in t-2..t+2 (centered; descriptive only, uses future).
B. Monthly summary: active arrival districts, origin districts with >=1 record,
   total individuals.
C. Origin "detection exposure": E[o,t] = sum_d w[o,d] * active[d,t], where w[o,d] is
   the share of o's outflow that arrived in d during the DEVELOPMENT period
   (2018-2023). Weights never use test-period data. E close to 1 means the
   destinations o usually sends people to were monitored in month t.
D. Origin record frequency: share of months with >=1 record, per period.
E. Effect of each candidate rule on the outcome panel (cell counts, share of zeros,
   share of missing), for each period.
F. Weekly key check: YrWeek = year + unpadded week number (0..53).

Outputs: outputs/adr0002/*.csv and fig_adr0002_coverage.png
Run:     python scripts/analysis/adr0002_coverage.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "exploration"))
sys.path.insert(0, str(HERE.parent))
from _common import ROOT, read_sheet  # noqa: E402
from p1_build_panels import key  # noqa: E402  (same name crosswalk as P1)

PRMN = ROOT / "data/raw/UNHCR_PRMN/powerbi_2026-09/UNHCR-PRMN-Displacement-Dataset.xlsx"
SHEET = "GitHub_XLSX_Dataset_PRMN_202609"
OUT = ROOT / "outputs/adr0002"
OUT.mkdir(parents=True, exist_ok=True)

PERIODS = {  # from config.yaml (ADR-0001)
    "sensitivity_2016_17": ("2016-01", "2017-12"),
    "development_2018_23": ("2018-01", "2023-12"),
    "test_2024_26": ("2024-01", "2026-08"),
}
EXPOSURE_THRESHOLD = 0.8   # candidate value, to be discussed in ADR-0002 (not tuned on outcomes)


def period_of(m: str) -> str | None:
    for name, (a, b) in PERIODS.items():
        if a <= m <= b:
            return name
    return None


def load() -> pd.DataFrame:
    df = read_sheet(PRMN, SHEET).dropna(how="all")
    df["month"] = pd.to_datetime(df["Month End"], errors="coerce").dt.to_period("M")
    bad = lambda s: s.isna() | s.astype(str).str.strip().isin(["0", "nan", ""])  # noqa: E731
    n0 = len(df)
    df = df[~bad(df["CurrentMapDistrict"]) & ~bad(df["PreviousDistrict"]) & df["month"].notna()].copy()
    print(f"rows kept {len(df)} / {n0} (dropped rows with missing district or month)")
    df["arr"] = df["CurrentMapDistrict"].map(key)
    df["org"] = df["PreviousDistrict"].map(key)
    df["ind"] = pd.to_numeric(df["TotalIndividuals"], errors="coerce").fillna(0)
    return df


def main() -> None:
    df = load()
    months = pd.period_range(df["month"].min(), df["month"].max(), freq="M")
    mstr = [str(m) for m in months]
    districts = sorted(set(df["arr"]) | set(df["org"]))
    print(f"months {mstr[0]}..{mstr[-1]} ({len(months)}), districts in universe {len(districts)}")

    # ---- A. arrival activity matrix (district x month), 3 rules -------------------
    act = (df.groupby(["arr", "month"]).size().unstack(fill_value=0)
             .reindex(index=districts, columns=months, fill_value=0) > 0).astype(int)
    back3 = act.T.rolling(3, min_periods=1).max().T          # t-2..t
    win5 = act.T.rolling(5, center=True, min_periods=1).max().T  # t-2..t+2
    long = (act.stack().rename("same").to_frame()
              .join(back3.stack().rename("back3")).join(win5.stack().rename("win5"))
              .reset_index())
    long.columns = ["district", "month", "same", "back3", "win5"]
    long["month"] = long["month"].astype(str)
    long.to_csv(OUT / "arrival_activity_district_month.csv", index=False)

    # ---- B. monthly summary ------------------------------------------------------
    org_any = df.groupby("month")["org"].nunique().reindex(months, fill_value=0)
    summ = pd.DataFrame({
        "month": mstr,
        "arrival_active_same": act.sum().values,
        "arrival_active_back3": back3.sum().values.astype(int),
        "origins_with_record": org_any.values,
        "individuals": df.groupby("month")["ind"].sum().reindex(months, fill_value=0).values,
    })
    summ["period"] = summ["month"].map(period_of)
    summ.to_csv(OUT / "monthly_coverage_summary.csv", index=False)
    print("\nMean per month by period:")
    print(summ.groupby("period")[["arrival_active_same", "arrival_active_back3", "origins_with_record",
                                  "individuals"]].mean().round(1).to_string())

    # ---- C. origin detection exposure (weights from development period only) -----
    a, b = PERIODS["development_2018_23"]
    dev = df[(df["month"].astype(str) >= a) & (df["month"].astype(str) <= b)]
    w = dev.groupby(["org", "arr"])["ind"].sum()
    w = (w / w.groupby(level=0).transform("sum")).unstack(fill_value=0).reindex(columns=districts, fill_value=0)
    exp_same = pd.DataFrame(w.values @ act.values, index=w.index, columns=mstr)
    exp_back = pd.DataFrame(w.values @ back3.values, index=w.index, columns=mstr)
    expo = (exp_same.stack().rename("exposure_same").to_frame()
              .join(exp_back.stack().rename("exposure_back3")).reset_index())
    expo.columns = ["district", "month", "exposure_same", "exposure_back3"]
    expo["period"] = expo["month"].map(period_of)
    expo.to_csv(OUT / "origin_detection_exposure.csv", index=False)
    print("\nOrigin detection exposure (back3), quantiles by period "
          "(origins with outflow in 2018-23):")
    print(expo.groupby("period")["exposure_back3"].quantile([.1, .25, .5, .75]).unstack().round(2).to_string())

    # ---- D. origin record frequency ---------------------------------------------
    pres = (df.groupby(["org", "month"]).size().unstack(fill_value=0)
              .reindex(index=districts, columns=months, fill_value=0) > 0)
    freq = {}
    for name, (a_, b_) in PERIODS.items():
        cols = [m for m in months if a_ <= str(m) <= b_]
        freq[name] = pres[cols].mean(axis=1)
    freq = pd.DataFrame(freq).round(3)
    freq["class_dev"] = pd.cut(freq["development_2018_23"], [-.01, 0, .25, .75, .9, 1],
                               labels=["never", "sporadic", "intermittent", "frequent", "near_always"])
    freq.index.name = "district"
    freq.to_csv(OUT / "origin_record_frequency.csv")
    print("\nOrigin districts by record frequency in 2018-23:")
    print(freq["class_dev"].value_counts().sort_index().to_string())

    # ---- E. effect of candidate rules on the outcome panel ------------------------
    y = (df.groupby(["org", "month"])["ind"].sum().unstack(fill_value=np.nan)
           .reindex(index=districts, columns=months))
    yl = y.stack(dropna=False).rename("y").reset_index()
    yl.columns = ["district", "month", "y"]
    yl["month"] = yl["month"].astype(str)
    yl = yl.merge(expo[["district", "month", "exposure_back3"]], on=["district", "month"], how="left")
    yl["exposure_back3"] = yl["exposure_back3"].fillna(0)
    yl["period"] = yl["month"].map(period_of)
    rules = {
        "R0_observed_only": lambda d: d["y"].notna(),                    # missing = no record (no zeros)
        "R1_all_zero": lambda d: pd.Series(True, index=d.index),          # every empty cell = 0
        "R2_exposure_back3": lambda d: d["y"].notna() | (d["exposure_back3"] >= EXPOSURE_THRESHOLD),
    }
    rows = []
    for rname, f in rules.items():
        keep = f(yl)
        for p, g in yl[keep].groupby("period"):
            n = len(g)
            zeros = g["y"].isna().sum()
            rows.append({"rule": rname, "period": p, "cells": n,
                         "share_zero": round(zeros / n, 3) if n else np.nan,
                         "share_of_all_cells": round(n / (yl["period"] == p).sum(), 3)})
    eff = pd.DataFrame(rows)
    eff.to_csv(OUT / "rule_effect_on_panel.csv", index=False)
    print("\nEffect of candidate rules (cells kept, share imputed as zero):")
    print(eff.to_string(index=False))

    # ---- F. weekly key -----------------------------------------------------------
    wk = df["YrWeek"].astype(str)
    wnum = wk.str[4:].astype(int)
    span = df.assign(w=wnum, mm=df["month"].dt.month).groupby("mm")["w"].agg(["min", "max"])
    multi = df.assign(w=wk).groupby("w")["month"].nunique()
    print(f"\nYrWeek: year + unpadded week 0..{wnum.max()}; weeks appearing in >1 month: "
          f"{(multi > 1).sum()} of {len(multi)} (week split across Month End or ambiguous assignment)")
    span.to_csv(OUT / "yrweek_span_by_calendar_month.csv")

    # ---- figure ------------------------------------------------------------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x = pd.PeriodIndex(summ["month"], freq="M").to_timestamp()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(x, summ["arrival_active_same"], color="#9aa0a6", lw=1.5, label="Arrival districts with ≥1 record")
    ax.plot(x, summ["origins_with_record"], color="#2a6fdb", lw=2, label="Origin districts with ≥1 record")
    for name, (a_, b_) in PERIODS.items():
        ax.axvline(pd.Period(a_, "M").to_timestamp(), color="#d0d0d0", lw=1, ls=":")
    ax.set_ylabel("Districts per month")
    ax.set_title("PRMN/PSMN observation coverage, 2016–2026", loc="left", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#eeeeee")
    ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    fig.tight_layout()
    fig.savefig(OUT / "fig_adr0002_coverage.png", dpi=200)
    print(f"\nOutputs in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
