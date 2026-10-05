"""Step 05 - ACLED conflict events: coverage, precision and reporting latency.

Purpose
-------
ACLED is the candidate source for the conflict signal. Before using it as a
predictor we need to know:
  * which countries / period the extract covers;
  * spatial precision (geo_precision 1 = exact town, 2 = near, 3 = region)
    -> events with geo_precision 3 cannot be assigned to a district reliably;
  * temporal precision (time_precision 1 = exact day ... 3 = month);
  * REPORTING LATENCY: the gap between `event_date` and `timestamp`
    (when the record was last uploaded/modified). If records are added or
    revised weeks after the event, a predictor built at time t with the
    current extract would use information NOT available at t (leakage).

Outputs
-------
outputs/exploration/05_acled_summary.csv        global facts of the extract
outputs/exploration/05_acled_som_by_year.csv    Somalia events/fatalities by year and type
outputs/exploration/05_acled_som_latency.csv    distribution of (timestamp - event_date) in days

Run
---
python scripts/exploration/05_acled.py
"""
from __future__ import annotations

import pandas as pd

from _common import OUT, RAW

FILE = RAW / "ACLED" / "ACLED Data_2026-04-28.csv"   # access date is in the file name
USECOLS = ["event_id_cnty", "event_date", "year", "time_precision", "disorder_type",
           "event_type", "sub_event_type", "actor1", "country", "admin1", "admin2",
           "geo_precision", "fatalities", "timestamp"]


def main() -> None:
    df = pd.read_csv(FILE, usecols=USECOLS, low_memory=False)
    # ACLED exports dates as m/d/Y in this extract; check parsing failures below.
    df["event_date"] = pd.to_datetime(df["event_date"], format="mixed", errors="coerce")
    df["upload"] = pd.to_datetime(df["timestamp"], unit="s", errors="coerce")

    summary = {
        "file": FILE.name,
        "n_events": len(df),
        "countries": df["country"].value_counts().to_dict(),
        "first_event": df["event_date"].min().date(),
        "last_event": df["event_date"].max().date(),
        "unparsed_dates": int(df["event_date"].isna().sum()),
    }

    som = df[df["country"] == "Somalia"].copy()
    summary.update({
        "som_events": len(som),
        "som_admin1": som["admin1"].nunique(),
        "som_admin2": som["admin2"].nunique(),
        # share of Somali events geolocated only at regional level (precision 3)
        "som_geo_precision_share": som["geo_precision"].value_counts(normalize=True).round(3).sort_index().to_dict(),
        "som_time_precision_share": som["time_precision"].value_counts(normalize=True).round(3).sort_index().to_dict(),
        "som_first_event": som["event_date"].min().date(),
        "som_last_event": som["event_date"].max().date(),
    })
    pd.Series(summary).to_csv(OUT / "05_acled_summary.csv", header=["value"])
    for k, v in summary.items():
        print(f"{k:28s} {v}")

    by_year = (som.groupby(["year", "event_type"])
               .agg(events=("event_id_cnty", "size"), fatalities=("fatalities", "sum"))
               .reset_index())
    by_year.to_csv(OUT / "05_acled_som_by_year.csv", index=False)
    print("\nSomalia events per year:")
    print(som.groupby("year").size().to_string())

    # Reporting latency: days between event and last upload/modification.
    # NOTE: `timestamp` is the LAST modification, so it is an upper bound of
    # the first-publication latency; it still shows that the extract mixes
    # records revised long after the event.
    som["latency_days"] = (som["upload"] - som["event_date"]).dt.days
    q = som["latency_days"].quantile([0.1, 0.25, 0.5, 0.75, 0.9, 0.99]).round(0)
    q.to_csv(OUT / "05_acled_som_latency.csv", header=["latency_days"])
    print("\nLatency (timestamp - event_date), days, quantiles:")
    print(q.to_string())
    print(f"Share of Somali events modified > 30 days after the event: {(som['latency_days'] > 30).mean():.3f}")


if __name__ == "__main__":
    main()
