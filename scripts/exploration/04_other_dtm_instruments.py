"""Step 04 - The other DTM instruments: what they measure and whether they can be chained.

Instruments covered
-------------------
* DTM_MT_ROUNDS_2016_17 : Mobility Tracking rounds (Jun-2016 .. Nov-2017), IDP *stock* by district
* DTM_ETT_BAY           : ETT drought tracker, Bay region only (2022-23), mixed with CCCM NAT records
* DTM_ETT_GEDO          : ETT drought pilot, Gedo region only, wide format (one column per round)
* DTM_BASELINE_B2       : Baseline-2 assessments (settlement-level IDP *stock* snapshots)
* DTM_FMR               : Flow Monitoring at transit points (people on the move, not IDPs per district)

Key question: can any of these be appended to the ETT national series
(Step 03) to obtain a longer outcome series? This requires the SAME concept
(stock vs. new arrivals), the SAME unit and a COMPARABLE coverage design.

Outputs
-------
outputs/exploration/04_mt_rounds_coverage.csv  per round: districts reported and IDP stock
outputs/exploration/04_instrument_summary.csv  one row per instrument: concept, unit, period, coverage
outputs/exploration/04_ett_bay_tools.csv       ETT vs NAT records inside the Bay files

Run
---
python scripts/exploration/04_other_dtm_instruments.py
"""
from __future__ import annotations

import re

import pandas as pd

from _common import OUT, classify, find_cols, main_data_sheet, parse_mixed_dates, raw_files, read_sheet, rel


# --------------------------------------------------------------------------
# A. Mobility Tracking rounds 2016-2017
# --------------------------------------------------------------------------
def mt_rounds() -> pd.DataFrame:
    """IDP stock per round and number of districts reported.

    If the number of districts grows from round to round, an increase in the
    national IDP stock may reflect COVERAGE EXPANSION rather than new
    displacement. This is checked by comparing totals on a constant set of
    districts (those present in every 2017 round).
    """
    rows, per_district = [], []
    for p in raw_files():
        if classify(p) != "DTM_MT_ROUNDS_2016_17":
            continue
        m = re.search(r"Round (\d+)_(\w+?)(\d{4})", p.name)
        rnd = int(m.group(1))
        df = read_sheet(p, "BA") if rnd >= 4 else None   # rounds 1-3 use other layouts
        if df is None:
            rows.append({"round": rnd, "file": rel(p), "layout": "pre-BA (settlement/site lists)"})
            continue
        df = df.dropna(how="all")
        ind = pd.to_numeric(df.get("Total No# of IDPs Ind#"), errors="coerce")
        rows.append({
            "round": rnd, "file": rel(p), "layout": "BA (district rows)",
            "n_rows": len(df), "n_districts": df["Admin 2 pcode"].nunique(),
            "idp_ind_total": int(ind.sum()),
            # cause columns are 0/1 FLAGS, not counts -> no cause-specific volumes
            "cause_columns_are_binary": bool(df[["Conflict", "Natural Disaster"]].isin([0, 1]).all().all())
                                        if {"Conflict", "Natural Disaster"} <= set(df.columns) else None,
        })
        per_district.append(df.assign(round=rnd, ind=ind)[["round", "Admin 2 pcode", "ind"]])

    cov = pd.DataFrame(rows).sort_values("round")
    pdist = pd.concat(per_district)
    rounds_2017 = [r for r in pdist["round"].unique() if r >= 5]
    stable = (pdist[pdist["round"].isin(rounds_2017)].groupby("Admin 2 pcode")["round"].nunique())
    stable = stable[stable == len(rounds_2017)].index
    const = pdist[pdist["Admin 2 pcode"].isin(stable)].groupby("round")["ind"].sum()
    cov["idp_ind_constant_districts"] = cov["round"].map(const)
    cov.attrs["n_constant_districts"] = len(stable)
    return cov


# --------------------------------------------------------------------------
# B. ETT Bay: two different tools in the same sheet
# --------------------------------------------------------------------------
def ett_bay() -> pd.DataFrame:
    """Separate ETT (DTM, fixed locations, stock + flows) from NAT (CCCM,
    variable sites, flows only). The producer states the two tools are not
    equivalent (different recall period and different location sets)."""
    frames = []
    for p in raw_files():
        if classify(p) != "DTM_ETT_BAY":
            continue
        df = read_sheet(p, main_data_sheet(p)).dropna(how="all")
        df["tool"] = df["Round"].astype(str).str.extract(r"^(ETT|NAT)", expand=False)
        df["round_no"] = pd.to_numeric(df["Round"].astype(str).str.extract(r"(\d+)", expand=False))
        df["file"] = p.name
        # Dates mix Excel datetimes, ISO text, 'dd-Mon-yy' text and an HXL tag row
        # ('#date+occurred'); parse explicitly (see _common.parse_mixed_dates).
        df["Data_collection"] = parse_mixed_dates(df["Data_collection"])
        frames.append(df[["file", "tool", "round_no", "Data_collection", "District", "Location", "New arrivals"]])
    bay = pd.concat(frames)
    # Several releases are cumulative (R1-R9, R20-R32): de-duplicate records.
    bay = bay.drop_duplicates(["tool", "round_no", "District", "Location"])
    out = (bay.groupby("tool").agg(first=("Data_collection", "min"), last=("Data_collection", "max"),
                                   rounds=("round_no", "nunique"), districts=("District", "nunique"),
                                   records=("Location", "size")).reset_index())
    out.to_csv(OUT / "04_ett_bay_tools.csv", index=False)
    return out


# --------------------------------------------------------------------------
# C. Baseline-2 snapshots
# --------------------------------------------------------------------------
def baseline_b2() -> list[dict]:
    rows = []
    for p in raw_files():
        if classify(p) != "DTM_BASELINE_B2":
            continue
        df = read_sheet(p, main_data_sheet(p)).dropna(how="all")
        date_col = find_cols(df.columns, r"date of the assessment")
        dist_col = find_cols(df.columns, r"OCHA District Pcode|District Pcode|District code")
        acc_col = find_cols(df.columns, r"^Is the area accessible")
        phone_col = find_cols(df.columns, r"type of interview")
        d = pd.to_datetime(df[date_col[0]], errors="coerce") if date_col else pd.Series(dtype="datetime64[ns]")
        rows.append({
            "file": rel(p), "n_settlements": len(df),
            "n_districts": df[dist_col[0]].nunique() if dist_col else None,
            "first_date": d.min(), "last_date": d.max(),
            # accessibility as reported by key informants (NaN kept as its own category)
            "accessibility": df[acc_col[0]].value_counts(normalize=True, dropna=False).round(3).to_dict() if acc_col else None,
            "interview_types": df[phone_col[0]].value_counts(normalize=True).round(3).to_dict() if phone_col else None,
        })
    return rows


def main() -> None:
    cov = mt_rounds()
    cov.to_csv(OUT / "04_mt_rounds_coverage.csv", index=False)
    print("A. Mobility Tracking rounds")
    print(cov.drop(columns="file").to_string(index=False))
    print(f"   districts present in ALL 2017 rounds: {cov.attrs['n_constant_districts']}")

    print("\nB. ETT Bay - tools inside the files")
    bay = ett_bay()
    print(bay.to_string(index=False))

    print("\nC. Baseline-2 snapshots")
    b2 = pd.DataFrame(baseline_b2())
    print(b2.to_string(index=False))

    # ------------------------------------------------------------------
    # D. Instrument summary (concept/unit taken from producer methodology
    #    sheets, see outputs/exploration/02_dtm_methodology.txt)
    # ------------------------------------------------------------------
    summary = pd.DataFrame([
        {"instrument": "DTM_MT_ROUNDS_2016_17", "concept": "IDP stock (cumulative presence)",
         "unit": "district (rows grow with coverage)", "time": "monthly rounds Jun-2016..Nov-2017 (gaps)",
         "cause": "binary flags per district (no volumes)", "chainable_with_ETT": "no"},
        {"instrument": "DTM_FMR", "concept": "persons transiting flow-monitoring points",
         "unit": "transit point / individual-group survey", "time": "Oct-2017, Jan-2018, Oct-2018",
         "cause": "reason of movement (incl. seasonal, economic)", "chainable_with_ETT": "no"},
        {"instrument": "DTM_BASELINE_B2", "concept": "IDP stock snapshot",
         "unit": "settlement", "time": "R1 Feb-2020..Jan-2022 (staggered by region); R2 ~2023; R3 Feb-Sep 2024",
         "cause": "primary reason of the IDP population (stock)", "chainable_with_ETT": "no (stock); usable as exposure/denominator"},
        {"instrument": "DTM_ETT_GEDO", "concept": "IDP stock per settlement by round (drought only)",
         "unit": "settlement, Gedo only", "time": "2022-2023 pilot", "cause": "drought only",
         "chainable_with_ETT": "no (single region, single hazard)"},
        {"instrument": "DTM_ETT_BAY", "concept": "new arrivals + stock (ETT) mixed with NAT new arrivals",
         "unit": "location, Bay only", "time": "Sep-2022..May-2023", "cause": "drought only",
         "chainable_with_ETT": "no (single region, single hazard, mixed tools)"},
        {"instrument": "DTM_ETT_NATIONAL", "concept": "weekly new arrivals (primary + secondary)",
         "unit": "settlement -> district (purposive coverage)", "time": "Oct-2023..Sep-2026 with gaps",
         "cause": "main reason of the majority (one cause per record)", "chainable_with_ETT": "-"},
    ])
    summary.to_csv(OUT / "04_instrument_summary.csv", index=False)


if __name__ == "__main__":
    main()
