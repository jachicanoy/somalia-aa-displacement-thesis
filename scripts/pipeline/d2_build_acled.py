"""D2 - Rebuild ACLED conflict features from the December-2026 extraction (de-duplicated events).

Also compares the April and December extractions on their common window (2015-01 .. 2026-03) to document how much
ACLED revises past events (evidence for the 'optimistic bound' caveat of ADR-0004).

Output: data/interim/predictors/acled_district_month.csv (2015-01 .. last full month)
        outputs/d2_acled/revision_apr_vs_dec.csv
Run:    python scripts/pipeline/d2_build_acled.py
"""
from __future__ import annotations  # modern type hints on Python 3.10

import sys  # import path handling
from pathlib import Path  # file paths

import pandas as pd  # tabular data

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import somdisp without installing it

from somdisp.acled import build_acled_district_month  # noqa: E402  ACLED builder
from somdisp.config import INTERIM, OUTPUTS, PROCESSED, RAW  # noqa: E402  folders

DEC = RAW / "ACLED" / "ACLED Data_2026-12-09_event_date_from_2015-01-01_event_date_to_2026-12-09.csv"  # new extract
APR = RAW / "ACLED" / "ACLED Data_2026-04-28.csv"  # previous extract (kept for the revision check)
LAST_FULL_MONTH = "2026-11"  # December 2026 is partial (extraction of 2026-12-09)


def main() -> None:  # build the table and the revision summary
    keys = sorted(set(pd.read_csv(PROCESSED / "outcome_panel.csv", usecols=["district"])["district"]))  # 76 keys
    t = build_acled_district_month(DEC, keys, LAST_FULL_MONTH)  # de-duplicated district x month table
    t.to_csv(INTERIM / "predictors" / "acled_district_month.csv", index=False)  # write
    print(f"ACLED table {t['month'].min()}..{t['month'].max()}: events {t['ev_total'].sum():,}, "
          f"fatalities {t['fatalities'].sum():,} (Badhan/Dhahar copies included)")  # totals

    cols = ["event_id_cnty", "country", "event_date", "fatalities", "admin2", "event_type"]  # compared fields
    def window(path):  # Somali events 2015-01 .. 2026-03, one row per event
        d = pd.read_csv(path, usecols=cols, low_memory=False)  # read
        m = pd.to_datetime(d["event_date"]).dt.to_period("M").astype(str)  # month (the two exports format dates differently)
        d = d[(d["country"] == "Somalia") & m.between("2015-01", "2026-03")]  # Somalia, common window
        return d.drop_duplicates("event_id_cnty", keep="last").set_index("event_id_cnty")  # unique events
    a, b = window(APR), window(DEC)  # both vintages
    both = a.index.intersection(b.index)  # events present in both
    rev = pd.DataFrame([{  # one-row summary of revisions between vintages
        "events_april": len(a), "events_december": len(b),
        "dropped_since_april": len(a.index.difference(b.index)), "added_since_april": len(b.index.difference(a.index)),
        "fatalities_changed": int((a.loc[both, "fatalities"] != b.loc[both, "fatalities"]).sum()),
        "admin2_changed": int((a.loc[both, "admin2"] != b.loc[both, "admin2"]).sum()),
        "event_type_changed": int((a.loc[both, "event_type"] != b.loc[both, "event_type"]).sum())}])
    out = OUTPUTS / "d2_acled"  # summary folder
    out.mkdir(parents=True, exist_ok=True)  # create
    rev.to_csv(out / "revision_apr_vs_dec.csv", index=False)  # write
    print(rev.T.to_string(header=False))  # show


if __name__ == "__main__":  # run as a script
    main()  # go
