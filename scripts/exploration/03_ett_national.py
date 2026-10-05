"""Step 03 - Deep dive into the IOM DTM Emergency Trends Tracking (ETT), national tool.

Why this instrument
-------------------
The ETT national tracker (Oct-2023 onwards) is the only DTM instrument on disk
that records *new arrivals per week* with a *main cause of displacement*
(drought, flood, conflict...) across several regions. It is therefore the
main candidate for the thesis outcome variable. This script checks whether it
can actually support a district x time panel.

Questions answered
------------------
Q1  Record structure: what is one row? Is the numeric outcome a count?
Q2  Temporal coverage of each file and overlap between files (campaigns).
Q3  Spatial coverage: how many districts are assessed each week?
    (coverage is purposive and changes with funding/access -> selection)
Q4  Are weeks with no arrivals recorded as 0 or simply absent?
Q5  Cause attribution: one cause per row (majority) or a breakdown?
Q6  Retrospective revisions: do two releases of the same campaign
    (w46 vs w51) report the same values for the same settlement-date?

Outputs
-------
outputs/exploration/03_ett_files_summary.csv
outputs/exploration/03_ett_district_week_panel.csv   (exploratory, NOT a modelling input)
outputs/exploration/03_ett_coverage_heatmap.png
outputs/exploration/03_ett_cause_share.csv
outputs/exploration/03_ett_revisions_w46_vs_w51.csv
outputs/exploration/03_ett_weeks_per_district.csv

Run
---
python scripts/exploration/03_ett_national.py
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # headless backend: figures are saved, never shown
import matplotlib.pyplot as plt
import pandas as pd

from _common import OUT, RAW, classify, raw_files, read_sheet, rel

SHEET = "Full dataset by assessment"

# Harmonised names for the few fields we need. The 2023-24 release
# (sinceOct2023) uses a slightly different schema (Location ID instead of
# Settlement ID), which itself is evidence of instrument drift.
RENAME = {
    "Location ID": "Settlement ID",
    "Location Name": "Settlement Name",
}
KEEP = [
    "Date of Assessment", "Region Name", "District Name", "OCHA District Pcode",
    "Settlement ID", "Location Type", "Main Cause of Displacement",
    "Reason of Displacement", "New arrivals since last week",
    "Total new arrivals since last week", "Somalia District of Origin",
    "Origin_Destination",
]


def load(path) -> pd.DataFrame:
    """Load one ETT national release with harmonised column names."""
    df = read_sheet(path, SHEET).dropna(how="all").rename(columns=RENAME)
    df = df[[c for c in KEEP if c in df.columns]].copy()
    df["Date of Assessment"] = pd.to_datetime(df["Date of Assessment"], errors="coerce")
    df["n_arrivals"] = pd.to_numeric(df["Total new arrivals since last week"], errors="coerce")
    # ISO week start (Monday) used as the common weekly time index
    df["week"] = df["Date of Assessment"].dt.to_period("W-SUN").dt.start_time
    df["release"] = path.name
    return df


def main() -> None:
    files = [p for p in raw_files() if classify(p) == "DTM_ETT_NATIONAL"]
    data = {p.name: load(p) for p in files}

    # ---------------- Q1/Q2/Q4/Q5: per-release summary ----------------------
    rows = []
    for name, df in data.items():
        per_site_date = df.groupby(["Settlement ID", "Date of Assessment"]).size()
        rows.append({
            "release": name,
            "first_date": df["Date of Assessment"].min().date(),
            "last_date": df["Date of Assessment"].max().date(),
            "n_records": len(df),
            "n_weeks": df["week"].nunique(),
            "n_districts": df["District Name"].nunique(),
            "n_settlements": df["Settlement ID"].nunique(),
            # Q1: 1.0 means exactly one row per settlement and assessment date
            "max_rows_per_site_date": int(per_site_date.max()),
            # Q4: share of rows reporting zero arrivals (0 -> zeros are absent)
            "share_rows_zero_arrivals": round((df["n_arrivals"] == 0).mean(), 4),
            "values_new_arrivals_flag": "/".join(map(str, df["New arrivals since last week"].dropna().unique())),
            "total_arrivals": int(df["n_arrivals"].sum()),
        })
    summary = pd.DataFrame(rows).sort_values("first_date")
    summary.to_csv(OUT / "03_ett_files_summary.csv", index=False)
    print(summary.to_string(index=False))

    # ---------------- Q6: revisions between two releases ---------------------
    # w46 and w51 belong to the same campaign (since Feb 2025). For records
    # present in both releases we compare the reported arrivals and cause.
    w46 = data.get("IOM_DTM_ETT_SOM_Tracker_sinceFeb2025_w46.xlsx")
    w51 = data.get("IOM_DTM_ETT_SOM_Tracker_sinceFeb2025_w51.xlsx")
    if w46 is not None and w51 is not None:
        key = ["Settlement ID", "Date of Assessment"]
        m = w46.merge(w51, on=key, how="outer", suffixes=("_w46", "_w51"), indicator=True)
        both = m[m["_merge"] == "both"]
        rev = pd.DataFrame([{
            "records_only_w46": int((m["_merge"] == "left_only").sum()),
            "records_only_w51_within_w46_period": int(((m["_merge"] == "right_only") &
                (m["Date of Assessment"] <= w46["Date of Assessment"].max())).sum()),
            "records_in_both": len(both),
            "arrivals_changed": int((both["n_arrivals_w46"] != both["n_arrivals_w51"]).sum()),
            "cause_changed": int((both["Reason of Displacement_w46"] != both["Reason of Displacement_w51"]).sum()),
        }])
        rev.to_csv(OUT / "03_ett_revisions_w46_vs_w51.csv", index=False)
        print("\nRevisions w46 vs w51:\n", rev.to_string(index=False))

    # ---------------- Build one de-duplicated exploratory series -------------
    # Use the most recent release of each campaign (w51 supersedes w46).
    latest = [n for n in data if not n.endswith("w46.xlsx")]
    allr = pd.concat([data[n] for n in latest], ignore_index=True)
    dup = allr.duplicated(["Settlement ID", "Date of Assessment"]).sum()
    print(f"\nDuplicated settlement-date records across latest releases: {dup}")
    allr = allr.drop_duplicates(["Settlement ID", "Date of Assessment"])

    # ---------------- Q5: cause shares (by arrivals, not by rows) ------------
    cause = (allr.groupby("Reason of Displacement")["n_arrivals"].sum()
             .sort_values(ascending=False).to_frame("arrivals"))
    cause["share"] = (cause["arrivals"] / cause["arrivals"].sum()).round(3)
    cause.to_csv(OUT / "03_ett_cause_share.csv")
    print("\nArrivals by reported main reason:\n", cause.to_string())

    # ---------------- Q3: district x week panel and coverage -----------------
    # NOTE: the releases only contain records with new arrivals > 0 (Q4).
    # Hence an absent district-week means EITHER "not assessed" OR "assessed,
    # no arrivals reported" - the two cases cannot be told apart from the
    # record-level data. We keep NaN on purpose (never fill with 0 here).
    panel = (allr.groupby(["OCHA District Pcode", "District Name", "week"])
             .agg(arrivals=("n_arrivals", "sum"), n_sites=("Settlement ID", "nunique"))
             .reset_index())
    panel.to_csv(OUT / "03_ett_district_week_panel.csv", index=False)

    wide = panel.pivot_table(index="District Name", columns="week", values="arrivals")
    weeks = pd.date_range(panel.week.min(), panel.week.max(), freq="W-MON")
    wide = wide.reindex(columns=weeks)
    order = wide.notna().sum(axis=1).sort_values(ascending=False).index
    wide = wide.loc[order]

    print(f"\nDistricts ever assessed: {wide.shape[0]}; calendar weeks spanned: {len(weeks)}")
    print(f"Weeks with at least one district assessed: {int(wide.notna().any().sum())}")
    print(f"Share of district-week cells observed: {wide.notna().values.mean():.3f}")
    per_week = wide.notna().sum()
    print("Districts assessed per week: min/median/max =",
          int(per_week[per_week > 0].min()), int(per_week[per_week > 0].median()), int(per_week.max()))

    # Observed weeks per district: identifies the (small) set of districts with
    # a quasi-continuous record, the only candidates for a time-series design.
    obs = wide.notna().sum(axis=1).rename("weeks_with_records").to_frame()
    obs["share_of_weeks_spanned"] = (obs["weeks_with_records"] / len(weeks)).round(3)
    obs.to_csv(OUT / "03_ett_weeks_per_district.csv")
    print("\nTop districts by weeks with records:\n", obs.head(12).to_string())

    fig, ax = plt.subplots(figsize=(13, 0.22 * len(wide) + 1.5))
    ax.imshow(wide.notna().values, aspect="auto", cmap="Greys", interpolation="nearest")
    ax.set_yticks(range(len(wide)), wide.index, fontsize=6)
    xt = range(0, len(weeks), 8)
    ax.set_xticks(list(xt), [weeks[i].strftime("%Y-%m") for i in xt], rotation=90, fontsize=6)
    ax.set_title("DTM ETT national - district x week with records (black); white = not assessed OR no arrivals reported (indistinguishable)", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "03_ett_coverage_heatmap.png", dpi=150)


if __name__ == "__main__":
    main()
