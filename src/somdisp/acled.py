"""F3 conflict (ADR-0004): ACLED events and fatalities by district key and month.

ACLED is revised long after the events (median last modification 1,199 days after the event, audit
Step 05) and only one vintage exists: any model using these features gives an OPTIMISTIC bound of the
conflict contribution. Months with no event are explicit zeros (ACLED has national coverage, unlike PSMN).
Fix 2026-12-09: the April-2026 export repeats most Somali rows (75,445 rows, 39,583 unique events), and the October
table counted them twice. Events are now de-duplicated by `event_id_cnty`. The December-2026 extraction is the one used.
"""
from __future__ import annotations  # modern type hints on Python 3.10

from pathlib import Path  # file paths

import pandas as pd  # tabular data

from .districts import PARENT, key  # parent rule for Badhan/Dhahar and harmonised names

TYPES = {  # ACLED event_type -> short column suffix
    "Battles": "battles",
    "Violence against civilians": "vac",
    "Explosions/Remote violence": "explosions",
    "Strategic developments": "strategic",
    "Protests": "protests",
    "Riots": "riots",
}


def build_acled_district_month(raw_csv: Path, district_keys: list[str], last_full_month: str) -> pd.DataFrame:
    """Events by type, total events and fatalities per district key and month up to `last_full_month`."""
    a = pd.read_csv(raw_csv, usecols=["event_id_cnty", "country", "admin2", "event_date", "event_type", "fatalities"],
                    low_memory=False)  # read only the needed columns (event id included for de-duplication)
    a = a[(a["country"] == "Somalia") & a["admin2"].notna()].copy()  # Somalia events with a district
    a = a.drop_duplicates(subset="event_id_cnty", keep="last")  # one row per event (the April-2026 export repeats rows)
    a["district"] = a["admin2"].map(key)  # harmonised district (ACLED codes Mogadishu as 'Banadir')
    a["month"] = pd.to_datetime(a["event_date"]).dt.to_period("M").astype(str)  # calendar month of the event
    a = a[a["month"] <= last_full_month]  # drop the last, partially covered month
    a["type"] = a["event_type"].map(TYPES)  # short type names
    ev = a.pivot_table(index=["district", "month"], columns="type", values="fatalities",  # count events by type
                       aggfunc="size", fill_value=0).add_prefix("ev_")  # columns ev_battles, ev_vac, ...
    fat = a.groupby(["district", "month"])["fatalities"].sum().rename("fatalities")  # fatalities per cell
    df = ev.join(fat)  # one table
    df["ev_total"] = ev.sum(axis=1)  # all event types
    months = [str(p) for p in pd.period_range(a["month"].min(), last_full_month, freq="M")]  # full month range
    grid = pd.MultiIndex.from_product([sorted(district_keys), months], names=["district", "month"])  # full grid
    df = df.reindex(grid, fill_value=0).reset_index()  # no event = explicit zero
    for child, parent in PARENT.items():  # districts without ACLED admin2 take their parent's values
        df.loc[df["district"] == child, df.columns[2:]] = df.loc[df["district"] == parent, df.columns[2:]].values
    return df  # district, month, ev_*, fatalities, ev_total
