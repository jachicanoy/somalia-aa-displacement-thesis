"""Step 08 - Timeline of all raw sources (what overlaps with what).

Purpose
-------
Put every instrument on one time axis to see (i) the gaps in the outcome
candidates, (ii) the period where outcome AND predictors coexist, which is
the only period usable for training/testing a predictive model.

Spans are taken from the evidence produced in Steps 02-07 (producer
methodology sheets, assessment dates in the data, file names where no date
field exists). Each span below cites where it comes from.

Inputs
------
outputs/exploration/03_ett_district_week_panel.csv (from Step 03)

Outputs
-------
outputs/exploration/08_sources_timeline.png
outputs/exploration/08_sources_timeline.csv
outputs/exploration/08_ett_districts_per_month.csv

Run
---
python scripts/exploration/08_timeline.py   (after 03_ett_national.py)
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from _common import OUT

# (label, start, end, concept, evidence)
SPANS = [
    ("CHIRPS-derived (adm1, monthly)", "1995-01-01", "2025-12-31", "predictor", "06_chirps.py: years in files"),
    ("ACLED (events)", "2015-01-01", "2026-04-24", "predictor", "05_acled.py: event_date range"),
    ("DTM MT rounds R1-R15 (IDP stock)", "2016-06-01", "2017-11-30", "stock", "file names (jun2016..nov2017)"),
    ("DTM FMR Oct-2017 (transit)", "2017-10-01", "2017-10-31", "transit", "file name"),
    ("DTM FMR Jan-2018 (transit)", "2018-01-01", "2018-01-31", "transit", "file name"),
    ("DTM FMR Oct-2018 (transit)", "2018-10-01", "2018-10-31", "transit", "Date of Survey field"),
    ("DTM B2 R1 (IDP stock, staggered)", "2020-02-01", "2022-01-31", "stock", "READ ME sheet (by region)"),
    ("DTM B2 R2 (IDP stock)", "2023-02-06", "2024-01-10", "stock", "assessment date field"),
    ("DTM B2 R3 (IDP stock)", "2024-02-14", "2024-09-19", "stock", "assessment date field"),
    ("DTM ETT Gedo (drought, stock)", "2022-01-23", "2023-05-24", "stock", "'data collection dates' sheet"),
    ("DTM ETT Bay (drought, arrivals)", "2022-09-17", "2023-05-17", "arrivals", "04_other_dtm_instruments.py (round dates)"),
    ("UNHCR PRMN (monthly flows, OD + reason)", "2016-01-01", "2023-08-31", "flows", "09_prmn.py: Month End range"),
]
COLORS = {"predictor": "#4C72B0", "stock": "#999999", "transit": "#C9A227",
          "arrivals": "#DD8452", "flows": "#55A868"}


def main() -> None:
    spans = pd.DataFrame(SPANS, columns=["source", "start", "end", "concept", "evidence"])
    spans[["start", "end"]] = spans[["start", "end"]].apply(pd.to_datetime)

    # ETT national: number of districts with records per month (from Step 03)
    panel = pd.read_csv(OUT / "03_ett_district_week_panel.csv", parse_dates=["week"])
    panel["month"] = panel["week"].dt.to_period("M").dt.to_timestamp()
    per_month = panel.groupby("month")["District Name"].nunique()
    months = pd.date_range(per_month.index.min(), per_month.index.max(), freq="MS")
    per_month = per_month.reindex(months, fill_value=0)
    per_month.to_csv(OUT / "08_ett_districts_per_month.csv", header=["districts_with_records"])
    spans.loc[len(spans)] = ["DTM ETT national (weekly arrivals)", months.min(),
                             months.max() + pd.offsets.MonthEnd(0), "arrivals", "03_ett_national.py"]
    spans.to_csv(OUT / "08_sources_timeline.csv", index=False)

    fig, ax = plt.subplots(figsize=(12, 5.5))
    for i, r in spans.iterrows():
        if r.source.startswith("DTM ETT national"):
            # draw month by month, opacity proportional to districts observed
            mx = per_month.max()
            for m, n in per_month.items():
                ax.barh(i, pd.Timedelta(days=30), left=m, color=COLORS["arrivals"],
                        alpha=0.1 + 0.9 * n / mx if n else 0.0, edgecolor="none")
        else:
            ax.barh(i, r.end - r.start + pd.Timedelta(days=15), left=r.start,
                    color=COLORS[r.concept], edgecolor="none")
    ax.set_yticks(range(len(spans)), spans.source, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(pd.Timestamp("2014-06-01"), pd.Timestamp("2026-12-31"))
    ax.grid(axis="x", alpha=0.3)
    ax.set_title("Raw sources on disk: period covered (colour = concept measured; "
                 "ETT national opacity = districts with records that month)", fontsize=9)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COLORS.values()]
    ax.legend(handles, ["predictor", "IDP stock", "transit flows", "new arrivals (DTM)", "displacement flows (PRMN)"],
              fontsize=7, loc="lower left")
    fig.tight_layout()
    fig.savefig(OUT / "08_sources_timeline.png", dpi=150)
    print(per_month.to_string())


if __name__ == "__main__":
    main()
