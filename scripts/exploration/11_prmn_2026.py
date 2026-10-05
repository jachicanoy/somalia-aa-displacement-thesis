"""Step 11 - Audit of the updated UNHCR PRMN dataset (Power BI export, to Sep-2026).

Source
------
File downloaded by J. A. Achicanoy on 2026-10-03 from the UNHCR Somalia PRMN Power BI
dashboard (sheet name: 'GitHub_XLSX_Dataset_PRMN_202609'):
data/raw/UNHCR_PRMN/powerbi_2026-09/UNHCR-PRMN-Displacement-Dataset.xlsx

Questions
---------
Q1  structure and period (is it really 2016 -> 2026-09?)
Q2  consistency with the HDX release (2016-01..2023-08): same totals per month,
    reason and district? -> detects retrospective revisions / re-coding
Q3  reason categories over time (did the coding change?)
Q4  demographic fields add up to TotalIndividuals?
Q5  monitoring footprint per year (incl. 2024-2026) and arrival vs departure
    panel density in the stable period (2018+)
Q6  overlap with DTM ETT national (Oct-2023 ->): arrival district x month comparison
    (exploratory: do the two instruments agree?)

Outputs
-------
outputs/exploration/11_prmn26_summary.csv
outputs/exploration/11_prmn26_vs_hdx_monthly.csv
outputs/exploration/11_prmn26_reason_by_year.csv
outputs/exploration/11_prmn26_footprint_by_year.csv
outputs/exploration/11_prmn26_side_coverage_2018plus.csv
outputs/exploration/11_prmn26_vs_ett_national.csv
outputs/exploration/11_prmn26_monthly.png

Run
---
python scripts/exploration/11_prmn_2026.py   (after 03_ett_national.py, which writes the ETT panel)
"""
from __future__ import annotations

import re
import unicodedata

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from _common import OUT, RAW, read_sheet

NEW = RAW / "UNHCR_PRMN" / "powerbi_2026-09" / "UNHCR-PRMN-Displacement-Dataset.xlsx"
HDX = RAW / "UNHCR_PRMN" / "unhcr-prmn-displacement-dataset-1.xlsx"


def norm(name) -> str:
    """Loose name normalisation for cross-source matching."""
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s.lower())


def reason_group(r: str) -> str:
    r = str(r).lower()
    if "drought" in r: return "drought"
    if "flood" in r: return "flood"
    if "conflict" in r or "insecurity" in r: return "conflict"
    return "other"


def load_new() -> pd.DataFrame:
    df = read_sheet(NEW, "GitHub_XLSX_Dataset_PRMN_202609").dropna(how="all")
    df["month"] = pd.to_datetime(df["Month End"], errors="coerce").dt.to_period("M")
    for c in ["CurrentMapRegion", "CurrentMapDistrict", "PreviousRegion", "PreviousDistrict"]:
        df[c] = df[c].where(df[c].isna(), df[c].astype(str).str.strip())
    df["reason_grp"] = df["Reason"].map(reason_group)
    return df


def load_hdx() -> pd.DataFrame:
    h = read_sheet(HDX, "OutputsArrivals").dropna(how="all")
    h["month"] = pd.to_datetime(h["Month End"], dayfirst=True, errors="coerce").dt.to_period("M")
    h["reason_grp"] = h["Reason"].map(reason_group)
    return h


def main() -> None:
    df = load_new()
    demo = ["TotalMen", "TotalWomen", "Boys", "TotalGirls", "TotalElderlyMen", "TotalElderlyFemale"]

    # ---------------- Q1 / Q4 ----------------------------------------------------
    full = pd.period_range(df["month"].min(), df["month"].max(), freq="M")
    s = {
        "n_rows": len(df), "first_month": str(df["month"].min()), "last_month": str(df["month"].max()),
        "months_spanned": len(full), "months_without_records": [str(m) for m in full if m not in set(df["month"])],
        "unparsed_month": int(df["month"].isna().sum()),
        "total_individuals": int(df["TotalIndividuals"].sum()),
        "rows_zero_individuals": int((df["TotalIndividuals"] == 0).sum()),
        "reasons": sorted(df["Reason"].dropna().astype(str).unique().tolist()),
        "n_arrival_districts": df["CurrentMapDistrict"].nunique(),
        "n_departure_districts": df["PreviousDistrict"].nunique(),
        # Q4: share of rows where demographic breakdown sums exactly to the total
        "share_rows_demo_sum_eq_total": round((df[demo].sum(axis=1) == df["TotalIndividuals"]).mean(), 4),
        "share_individuals_with_demo_sum_eq_total": round(
            df.loc[df[demo].sum(axis=1) == df["TotalIndividuals"], "TotalIndividuals"].sum() / df["TotalIndividuals"].sum(), 4),
    }

    # ---------------- Q2: consistency with HDX release on the common period ------
    h = load_hdx()
    common = (df["month"] >= h["month"].min()) & (df["month"] <= h["month"].max())
    a = df[common].groupby(["month", "reason_grp"])["TotalIndividuals"].sum().rename("powerbi_2026")
    b = h.groupby(["month", "reason_grp"])["Number of Individuals"].sum().rename("hdx_2023")
    cmp_ = pd.concat([a, b], axis=1).fillna(0)
    cmp_["diff"] = cmp_["powerbi_2026"] - cmp_["hdx_2023"]
    cmp_.to_csv(OUT / "11_prmn26_vs_hdx_monthly.csv")
    s["common_period"] = f"{h['month'].min()}..{h['month'].max()}"
    s["common_total_powerbi"] = int(cmp_["powerbi_2026"].sum())
    s["common_total_hdx"] = int(cmp_["hdx_2023"].sum())
    s["share_month_reason_cells_identical"] = round((cmp_["diff"] == 0).mean(), 3)
    s["max_abs_rel_diff_month_reason"] = round((cmp_["diff"].abs() / cmp_[["powerbi_2026", "hdx_2023"]].max(axis=1).clip(lower=1)).max(), 3)
    # district level, arrival side, all reasons
    ad = df[common].groupby(["CurrentMapDistrict", "month"])["TotalIndividuals"].sum()
    bd = h.groupby(["Current (Arrival) District", "month"])["Number of Individuals"].sum()
    ad.index = ad.index.set_levels(ad.index.levels[0].map(norm), level=0)
    bd.index = bd.index.set_levels(bd.index.levels[0].map(norm), level=0)
    dd = pd.concat({"p": ad.groupby(level=[0, 1]).sum(), "h": bd.groupby(level=[0, 1]).sum()}, axis=1).fillna(0)
    s["share_arrival_district_month_cells_identical"] = round((dd.p == dd.h).mean(), 3)

    # ---------------- Q3: reasons by year ---------------------------------------
    ry = df.assign(year=df["month"].dt.year).pivot_table(index="year", columns="Reason",
                                                          values="TotalIndividuals", aggfunc="sum", fill_value=0)
    ry.to_csv(OUT / "11_prmn26_reason_by_year.csv")

    # ---------------- Q5: footprint and panel density ---------------------------
    fp = (df.groupby("month")["CurrentMapDistrict"].nunique().rename("arrival_districts")
          .to_frame().join(df.groupby("month")["PreviousDistrict"].nunique().rename("departure_districts")))
    fpy = fp.groupby(fp.index.year).agg(["min", "median", "max"])
    fpy.to_csv(OUT / "11_prmn26_footprint_by_year.csv")
    # Panel density for the full stable-start period and for the two candidate
    # sub-periods of ADR-0001 (training 2018-2023, out-of-time test 2024-2026).
    rows = []
    periods = [("2018-01", str(df["month"].max())), ("2018-01", "2023-12"), ("2024-01", str(df["month"].max()))]
    for start, end in periods:
        pr = pd.period_range(start, end, freq="M")
        for side, col in [("arrival", "CurrentMapDistrict"), ("departure", "PreviousDistrict")]:
            sub = df[(df["month"] >= pr[0]) & (df["month"] <= pr[-1])]
            w = sub.groupby([col, "month"])["TotalIndividuals"].sum().unstack().reindex(columns=pr)
            sh = w.notna().mean(axis=1)
            rows.append({"side": side, "period": f"{pr[0]}..{pr[-1]}", "n_districts": len(w),
                         "share_cells_with_records": round(w.notna().values.mean(), 3),
                         "districts_>=75pct_months": int((sh >= .75).sum()),
                         "districts_>=90pct_months": int((sh >= .90).sum())})
    sides = pd.DataFrame(rows); sides.to_csv(OUT / "11_prmn26_side_coverage_2018plus.csv", index=False)

    # ---------------- Q6: PRMN vs DTM ETT national (arrival district x month) -----
    ett = pd.read_csv(OUT / "03_ett_district_week_panel.csv", parse_dates=["week"])
    ett["month"] = ett["week"].dt.to_period("M")
    em = ett.groupby(["District Name", "month"])["arrivals"].sum()
    em.index = em.index.set_levels(em.index.levels[0].map(norm), level=0)
    pm = df[df["month"] >= pd.Period("2023-10", "M")].groupby(["CurrentMapDistrict", "month"])["TotalIndividuals"].sum()
    pm.index = pm.index.set_levels(pm.index.levels[0].map(norm), level=0)
    both = pd.concat({"prmn": pm.groupby(level=[0, 1]).sum(), "ett": em.groupby(level=[0, 1]).sum()}, axis=1).dropna()
    both.to_csv(OUT / "11_prmn26_vs_ett_national.csv")
    s["prmn_vs_ett_nat_district_months"] = len(both)
    s["prmn_vs_ett_nat_districts"] = both.index.get_level_values(0).nunique()
    s["prmn_vs_ett_nat_spearman"] = round(both.corr(method="spearman").iloc[0, 1], 3)
    s["prmn_vs_ett_nat_ratio_totals"] = round(both.prmn.sum() / both.ett.sum(), 3)

    pd.Series(s).to_csv(OUT / "11_prmn26_summary.csv", header=["value"])
    for k, v in s.items():
        print(f"{k:48s} {v}")
    print("\nReasons by year:\n", ry.to_string())
    print("\nFootprint by year:\n", fpy.to_string())
    print("\nPanel density 2018+:\n", sides.to_string(index=False))

    # ---------------- Figure ------------------------------------------------------
    mon = df.pivot_table(index="month", columns="reason_grp", values="TotalIndividuals", aggfunc="sum").reindex(full)
    mon.index = mon.index.to_timestamp()
    fig, ax = plt.subplots(2, 1, figsize=(12, 6.5), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
    cols = [c for c in ["drought", "flood", "conflict", "other"] if c in mon]
    ax[0].stackplot(mon.index, *[mon[c].fillna(0) / 1000 for c in cols], labels=cols, alpha=.85)
    ax[0].axvline(pd.Timestamp("2023-08-31"), color="k", ls="--", lw=.8)
    ax[0].text(pd.Timestamp("2023-09-15"), ax[0].get_ylim()[1] * .9, "end of HDX release", fontsize=7)
    ax[0].set_ylabel("individuals (thousands)"); ax[0].legend(fontsize=7, loc="upper left")
    ax[0].set_title("UNHCR PRMN/PSMN (Power BI export; data to Aug-2026) - monthly displacements by reason", fontsize=9)
    f = fp.copy(); f.index = f.index.to_timestamp()
    ax[1].plot(f.index, f["arrival_districts"], lw=1, label="arrival districts")
    ax[1].plot(f.index, f["departure_districts"], lw=1, label="departure districts")
    ax[1].legend(fontsize=7); ax[1].set_ylabel("districts\nwith records", fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "11_prmn26_monthly.png", dpi=150)


if __name__ == "__main__":
    main()
