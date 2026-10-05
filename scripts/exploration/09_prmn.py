"""Step 09 - Audit of the UNHCR PRMN displacement dataset (HDX).

Source
------
HDX dataset "Somalia: Internally Displaced Persons (IDPs)" (UNHCR, PRMN),
licence CC BY, file `unhcr-prmn-displacement-dataset-1.xlsx`
(downloaded 2026-10-03, see data/raw/UNHCR_PRMN/PRMN_ACCESS_DATE.txt).
Producer methodology: data/raw/UNHCR_PRMN/PRMN_notes_on_methodology.pdf (Feb-2017).

Why
---
PRMN is the only candidate with a LONG series of displacement FLOWS with
reason and departure/arrival district. Before choosing it as outcome (ADR-0001)
we check the same things we checked for DTM (Steps 02-04):

Q1  record structure (what is one row?) and time keys (month vs. week)
Q2  reason categories and their stability over time
Q3  national monthly series and gaps
Q4  spatial coverage: arrival districts reporting each month (monitoring
    footprint) -> changes in footprint can create artificial trends
Q5  origin-destination structure (intra-district / intra-region / inter-region)
Q6  zeros: are months without movement recorded?
Q7  spatial keys: do district names match ACLED and DTM-ETT names?
Q8  cross-instrument check: PRMN vs. DTM ETT Bay (Sep-2022 .. Aug-2023 overlap)
    -> exploratory only: tells whether two instruments tell the same story.

Outputs
-------
outputs/exploration/09_prmn_summary.csv
outputs/exploration/09_prmn_reason_by_year.csv
outputs/exploration/09_prmn_monthly_national.csv
outputs/exploration/09_prmn_arrival_district_month.csv   (exploratory panel, NOT a model input)
outputs/exploration/09_prmn_district_coverage.csv
outputs/exploration/09_prmn_od_structure.csv
outputs/exploration/09_prmn_side_coverage_2018plus.csv
outputs/exploration/09_prmn_vs_ett_bay.csv
outputs/exploration/09_prmn_monthly.png
outputs/exploration/09_prmn_coverage_heatmap.png

Run
---
python scripts/exploration/09_prmn.py   (needs outputs of nothing else; Step 04 logic reused for ETT Bay)
"""
from __future__ import annotations

import re
import unicodedata

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from _common import OUT, RAW, classify, main_data_sheet, parse_mixed_dates, raw_files, read_sheet

FILE = RAW / "UNHCR_PRMN" / "unhcr-prmn-displacement-dataset-1.xlsx"
COLS = {  # short aliases for the producer's long column names
    "Month End": "month_end", "Year Week": "year_week",
    "Current (Arrival) Region": "arr_region", "Current (Arrival) District": "arr_district",
    "Previous (Departure) Region": "dep_region", "Previous (Departure) District": "dep_district",
    "Reason": "reason", "Current (Arrival) Priority Need": "need",
    "Number of Individuals": "individuals",
}


def norm(name) -> str:
    """Loose name normalisation for matching across sources."""
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s.lower())


def load() -> pd.DataFrame:
    df = read_sheet(FILE, "OutputsArrivals").dropna(how="all").rename(columns=COLS)
    # Some district/region cells are stored as numbers in the workbook: record how many
    # (data-quality flag) and cast everything to text so names can be compared.
    geo = ["arr_region", "arr_district", "dep_region", "dep_district"]
    df.attrs["non_text_geo_cells"] = {c: int(df[c].map(lambda v: not isinstance(v, str) and pd.notna(v)).sum()) for c in geo}
    df.attrs["non_text_geo_examples"] = sorted({str(v) for c in geo for v in df[c] if not isinstance(v, str) and pd.notna(v)})[:10]
    for c in geo:
        df[c] = df[c].where(df[c].isna(), df[c].astype(str).str.strip())
    df["month"] = pd.to_datetime(df["month_end"], dayfirst=True, errors="coerce").dt.to_period("M")
    # ISO-like year-week (e.g. 201614) -> year and week number, to check consistency with month
    df["yw_year"] = df["year_week"] // 100
    df["yw_week"] = df["year_week"] % 100
    return df


def main() -> None:
    df = load()

    # ---------------- Q1 / Q6 -----------------------------------------------------
    key = ["month", "year_week", "arr_district", "dep_district", "reason", "need"]
    summary = {
        "n_rows": len(df),
        "non_text_geo_cells": df.attrs["non_text_geo_cells"],
        "non_text_geo_examples": df.attrs["non_text_geo_examples"],
        "unparsed_month": int(df["month"].isna().sum()),
        "first_month": str(df["month"].min()), "last_month": str(df["month"].max()),
        "n_months_spanned": (df["month"].max() - df["month"].min()).n + 1,
        "n_months_with_records": df["month"].nunique(),
        "total_individuals": int(df["individuals"].sum()),
        # Q1: rows are aggregates of reports by week x OD pair x reason x need
        "max_rows_per_key": int(df.groupby(key).size().max()),
        # Q6: zero counts present?
        "rows_with_zero_individuals": int((df["individuals"] == 0).sum()),
        "median_individuals_per_row": float(df["individuals"].median()),
        "n_arrival_districts": df["arr_district"].nunique(),
        "n_departure_districts": df["dep_district"].nunique(),
        "n_arrival_regions": df["arr_region"].nunique(),
        "n_departure_regions": df["dep_region"].nunique(),
        "reasons": sorted(df["reason"].dropna().unique().tolist()),
        # year of the week key vs. year of month-end (week 52/53 can spill over)
        "share_rows_week_year_ne_month_year": round((df["yw_year"] != df["month"].dt.year).mean(), 4),
    }

    # ---------------- Q2: reasons by year (by individuals) -------------------------
    ry = (df.assign(year=df["month"].dt.year)
          .pivot_table(index="year", columns="reason", values="individuals", aggfunc="sum", fill_value=0))
    ry.to_csv(OUT / "09_prmn_reason_by_year.csv")

    # ---------------- Q3: national monthly series by reason --------------------------
    reason_grp = df["reason"].str.lower().map(
        lambda r: "drought" if "drought" in r else "flood" if "flood" in r
        else "conflict" if ("conflict" in r or "insecurity" in r) else "other")
    df["reason_grp"] = reason_grp
    monthly = df.pivot_table(index="month", columns="reason_grp", values="individuals",
                             aggfunc="sum", fill_value=0)
    full = pd.period_range(df["month"].min(), df["month"].max(), freq="M")
    missing_months = [str(m) for m in full if m not in monthly.index]
    monthly = monthly.reindex(full)
    # Q4: monitoring footprint proxy = arrival districts with >=1 record per month
    monthly["arrival_districts_reporting"] = df.groupby("month")["arr_district"].nunique().reindex(full)
    monthly.to_csv(OUT / "09_prmn_monthly_national.csv")
    summary["months_without_any_record"] = missing_months

    # ---------------- Q4: arrival district x month panel -----------------------------
    panel = (df.groupby(["arr_region", "arr_district", "month"])["individuals"].sum().reset_index())
    panel.to_csv(OUT / "09_prmn_arrival_district_month.csv", index=False)
    wide = panel.pivot_table(index="arr_district", columns="month", values="individuals").reindex(columns=full)
    cov = wide.notna().sum(axis=1).rename("months_with_records").to_frame()
    cov["share_of_months"] = (cov["months_with_records"] / len(full)).round(3)
    cov = cov.sort_values("months_with_records", ascending=False)
    cov.to_csv(OUT / "09_prmn_district_coverage.csv")
    summary["share_district_month_cells_with_records"] = round(wide.notna().values.mean(), 3)
    for thr in (0.9, 0.75, 0.5):
        summary[f"arrival_districts_with_records_in_>={int(thr*100)}pct_months"] = int((cov.share_of_months >= thr).sum())

    # ---------------- Q4b: arrival vs departure side, stable-footprint period ----------
    # From 2018 the monitoring footprint is stable (see Q4). Compare how dense a
    # district-month panel would be if indexed by ARRIVAL district vs DEPARTURE
    # (origin) district. Origins are reported by people arriving at monitored
    # locations, so the departure side can cover districts without monitors.
    p18 = pd.period_range("2018-01", df["month"].max(), freq="M")
    side_rows = []
    for side, col in [("arrival", "arr_district"), ("departure", "dep_district")]:
        w = (df[df["month"] >= p18[0]].groupby([col, "month"])["individuals"].sum()
             .unstack().reindex(columns=p18))
        sh = w.notna().mean(axis=1)
        side_rows.append({"side": side, "period": f"{p18[0]}..{p18[-1]}", "n_districts": len(w),
                          "share_cells_with_records": round(w.notna().values.mean(), 3),
                          "districts_>=75pct_months": int((sh >= 0.75).sum()),
                          "districts_>=90pct_months": int((sh >= 0.90).sum())})
    sides = pd.DataFrame(side_rows)
    sides.to_csv(OUT / "09_prmn_side_coverage_2018plus.csv", index=False)

    # ---------------- Q5: origin-destination structure ------------------------------
    same_d = df["arr_district"].map(norm) == df["dep_district"].map(norm)
    same_r = df["arr_region"].map(norm) == df["dep_region"].map(norm)
    od = pd.Series({
        "intra_district": df.loc[same_d, "individuals"].sum(),
        "intra_region_other_district": df.loc[~same_d & same_r, "individuals"].sum(),
        "inter_region": df.loc[~same_r, "individuals"].sum(),
    })
    od = (od / od.sum()).round(3).rename("share_of_individuals")
    od.to_csv(OUT / "09_prmn_od_structure.csv")

    # ---------------- Q7: spatial keys vs ACLED and ETT --------------------------------
    acled = pd.read_csv(RAW / "ACLED" / "ACLED Data_2026-04-28.csv", usecols=["country", "admin2"])
    acled_n = {norm(a) for a in acled.loc[acled.country == "Somalia", "admin2"].dropna().unique()}
    prmn_d = pd.Series(sorted(set(df["arr_district"].dropna()) | set(df["dep_district"].dropna())))
    summary["prmn_districts_total"] = len(prmn_d)
    summary["prmn_districts_matching_acled_name"] = int(prmn_d.map(norm).isin(acled_n).sum())
    summary["prmn_districts_not_matching_acled"] = prmn_d[~prmn_d.map(norm).isin(acled_n)].tolist()

    # ---------------- Q8: PRMN vs DTM ETT Bay (overlap Sep-2022..Aug-2023) -----------
    bay_frames = []
    for p in raw_files():
        if classify(p) != "DTM_ETT_BAY":
            continue
        b = read_sheet(p, main_data_sheet(p)).dropna(how="all")
        b = b[b["Round"].astype(str).str.startswith("ETT")]          # ETT tool only (not NAT)
        b["Data_collection"] = parse_mixed_dates(b["Data_collection"])
        bay_frames.append(b[["Round", "District", "Location", "Data_collection", "New arrivals"]])
    bay = pd.concat(bay_frames).drop_duplicates(["Round", "District", "Location"])
    # Each ETT round lasts ~1 week. Individual dates are unreliable (mixed formats,
    # possible day/month swaps), so every record gets the MEDIAN date of its round.
    round_date = bay.groupby("Round")["Data_collection"].median()
    bay["round_date"] = bay["Round"].map(round_date)
    spread = (bay["Data_collection"] - bay["round_date"]).abs().dt.days
    summary_bay_outliers = int((spread > 10).sum())
    bay["month"] = bay["round_date"].dt.to_period("M")
    ett_m = bay.groupby(["District", "month"])["New arrivals"].sum()
    prmn_bay = (df[df["arr_region"].map(norm) == "bay"]
                .groupby(["arr_district", "month"])["individuals"].sum())
    prmn_bay.index = prmn_bay.index.set_names(["District", "month"])
    comp = pd.concat({"prmn_arrivals": prmn_bay, "ett_new_arrivals": ett_m}, axis=1).dropna()
    comp.to_csv(OUT / "09_prmn_vs_ett_bay.csv")
    if len(comp) >= 5:
        summary["prmn_vs_ett_bay_n_district_months"] = len(comp)
        summary["prmn_vs_ett_bay_spearman"] = round(comp.corr(method="spearman").iloc[0, 1], 3)
        summary["ett_bay_dates_more_than_10d_from_round_median"] = summary_bay_outliers
        summary["prmn_vs_ett_bay_ratio_totals"] = round(comp.prmn_arrivals.sum() / comp.ett_new_arrivals.sum(), 3)

    pd.Series(summary).to_csv(OUT / "09_prmn_summary.csv", header=["value"])
    for k, v in summary.items():
        print(f"{k:55s} {v}")
    print("\nReasons by year (individuals):\n", ry.to_string())
    print("\nOD structure:\n", od.to_string())
    print("\nArrival vs departure panel density (2018+):\n", sides.to_string(index=False))
    print("\nTop arrival districts by months with records:\n", cov.head(15).to_string())
    print("\nPRMN vs ETT Bay:\n", comp.to_string())

    # ---------------- Figures -----------------------------------------------------------
    fig, ax = plt.subplots(2, 1, figsize=(12, 6.5), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
    m = monthly.copy(); m.index = m.index.to_timestamp()
    cols = [c for c in ["drought", "flood", "conflict", "other"] if c in m]
    ax[0].stackplot(m.index, *[m[c].fillna(0) / 1000 for c in cols], labels=cols, alpha=0.85)
    ax[0].set_ylabel("individuals (thousands)"); ax[0].legend(fontsize=7, loc="upper left")
    ax[0].set_title("UNHCR PRMN - monthly reported displacements by reason (national)", fontsize=9)
    ax[1].plot(m.index, m["arrival_districts_reporting"], color="k", lw=1)
    ax[1].set_ylabel("arrival districts\nwith records", fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "09_prmn_monthly.png", dpi=150); plt.close(fig)

    w = wide.loc[cov.index]
    fig, ax = plt.subplots(figsize=(13, 0.13 * len(w) + 1.5))
    ax.imshow(w.notna().values, aspect="auto", cmap="Greys", interpolation="nearest")
    ax.set_yticks(range(len(w)), w.index, fontsize=4.5)
    xt = range(0, len(full), 6)
    ax.set_xticks(list(xt), [str(full[i]) for i in xt], rotation=90, fontsize=6)
    ax.set_title("PRMN - arrival district x month with records (black); white = no record "
                 "(no movement reported OR not monitored)", fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / "09_prmn_coverage_heatmap.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    main()
