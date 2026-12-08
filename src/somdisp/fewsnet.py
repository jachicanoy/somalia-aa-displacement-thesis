"""F4 vulnerability (ADR-0004, implementation note 2): FEWS NET classification and FSNAU market prices.

Sources (both from the public FEWS NET Data Warehouse API, saved in data/raw/FEWSNET/):
* `fdw_ipcphase_SO.csv`        FEWS NET IPC-compatible classification by livelihood zone x district (2009 ->).
* `fdw_marketpricefacts_SO.csv` FSNAU/FEWS NET monthly market prices (2002 ->), 39 markets in 38 districts.

Decisions taken by the author on 2026-12-08 (before relating any of this to the outcome):
* A1  FEWS NET classification is the single food-insecurity series for 2017-2026 (one instrument); the official
      IPC (HDX, 2021 ->) is kept only for a V2 sensitivity analysis. Only the three yearly *Food Security Outlook*
      reports (Feb, Jun, Oct) are used: monthly updates only exist from 2019, so using them would change the
      cadence inside the development period.
* B1  Districts without a market take the median of the markets of their region (admin1), flagged `imputed`;
      the same applies item by item when a market does not report an item (flags `imp_<item>`).
* C   Availability: a report or a price for month R is usable from the origin R + 2 (conservative). Evidence: the
      June 2019 Outlook was issued on 1 July 2019 (FSNAU); the February 2024 Outlook was announced for early March.

This module only builds tables. Nothing here is joined to the outcome.
"""
from __future__ import annotations  # modern type hints on Python 3.10

from pathlib import Path  # file paths

import numpy as np  # numerical arrays
import pandas as pd  # tabular data

from .districts import key  # harmonised district names

AVAILABILITY_LAG = 2  # months between the report/price month and the first origin allowed to use it (decision C)

# FEWS NET uses the 74-district map: its 'Badhan' covers the former Laasqoray district and Dhahar does not exist.
# PRMN districts absent from FEWS NET take the value of the FEWS NET district that contains them.
FEWS_PARENT: dict[str, str] = {"laasqoray": "badhan", "dhahar": "badhan"}  # PRMN key -> FEWS NET key

OUTLOOK_DOC = "Food Security Outlook, Somalia"  # the only report type used (decision A1)

# Local staple cereals, in order of preference when two have the same number of observations.
LOCAL_CEREALS = ["Sorghum (Red)", "Maize Grain (White)", "Sorghum (White)"]
PRODUCTS = {  # FEWS NET product name -> short column name
    "Rice (Parboiled)": "rice",  # imported staple, priced in all regions
    "Water (potable, drinking)": "water",  # water price, a classic drought signal in Somalia
    "Goats (Local Quality)": "goat",  # livestock value (pastoral income)
    "Casual Labor (unskilled, daily, without food)": "wage",  # daily casual-labour wage (income)
}


def district_of_unit(full_name: pd.Series) -> pd.Series:  # 'Zone, District, Region, Somalia' -> key
    """Harmonised district key from a FEWS NET geographic_unit_full_name (zone names may contain commas)."""
    parts = full_name.str.split(", ")  # split on comma + space
    return parts.str[-3].map(key)  # third element from the end is the district


def classification_by_report(raw_csv: Path, start: str = "2016-10-01") -> pd.DataFrame:
    """District x Outlook report: highest phase and share of livelihood-zone units in Phase 3+, for CS/ML1/ML2.

    CS = current situation in the report month; ML1 = near-term projection (report month to +3);
    ML2 = medium-term projection (+4 to +7). Shares are unweighted (zone areas/populations are not in the data).
    """
    c = pd.read_csv(raw_csv, encoding="utf-8-sig", low_memory=False,  # FDW export starts with a BOM
                    usecols=["unit_type", "geographic_unit_full_name", "geographic_unit", "source_document",
                             "scenario", "classification_scale", "reporting_date", "value", "data_usage_policy"])
    c = c[(c["unit_type"] == "fsc_admin_lhz")  # livelihood zone x district units only
          & (c["source_document"] == OUTLOOK_DOC)  # the three yearly Outlooks only (A1)
          & (c["reporting_date"] >= start)  # 2016-10 onwards: stable set of 199 units
          & c["scenario"].isin(["CS", "ML1", "ML2"])  # current and the two projections
          & (c["data_usage_policy"] == "Public")].copy()  # public rows only
    c["district"] = district_of_unit(c["geographic_unit_full_name"])  # harmonised district
    c["report_month"] = c["reporting_date"].str[:7]  # 'YYYY-MM' of the report
    c["phase"] = pd.to_numeric(c["value"], errors="coerce")  # IPC phase 1..5
    g = c.groupby(["district", "report_month", "scenario"])  # one group per district, report and scenario
    agg = g.agg(max_phase=("phase", "max"),  # worst livelihood zone in the district
                share_p3=("phase", lambda s: float((s >= 3).mean())),  # share of zones in Crisis or worse
                n_units=("geographic_unit", "nunique"),  # number of zones in the district
                scale=("classification_scale", "first"))  # IPC protocol version (2.0, 3.0, 3.1)
    wide = agg.unstack("scenario")  # scenarios as column groups
    wide.columns = [f"{s.lower()}_{v}" for v, s in wide.columns]  # e.g. cs_max_phase, ml1_share_p3
    wide = wide.reset_index()  # district and report_month as columns
    wide = wide.drop(columns=[c_ for c_ in wide.columns if c_.startswith(("ml1_n_units", "ml2_n_units",
                                                                          "ml1_scale", "ml2_scale"))])  # duplicates
    wide = wide.rename(columns={"cs_n_units": "n_units", "cs_scale": "ipc_scale"})  # keep one copy
    wide["source"] = "own"  # value from the district's own units
    extra = []  # rows for PRMN districts missing from the FEWS NET map
    for child, parent in FEWS_PARENT.items():  # Laasqoray and Dhahar
        e = wide[wide["district"] == parent].copy()  # copy the parent's rows
        e["district"] = child  # relabel
        e["source"] = f"parent:{parent}"  # flag the substitution
        extra.append(e)  # collect
    out = pd.concat([wide, *extra], ignore_index=True)  # all districts
    out["available_from"] = (pd.PeriodIndex(out["report_month"], freq="M") + AVAILABILITY_LAG).astype(str)  # rule C
    return out.sort_values(["district", "report_month"]).reset_index(drop=True)  # tidy order


def _main_local_cereal(p: pd.DataFrame, dev_end: str = "2023-12-31") -> pd.Series:
    """Per market, the local cereal with most retail observations up to the end of development (fixed a priori)."""
    q = p[p["product"].isin(LOCAL_CEREALS) & (p["period_date"] <= dev_end)]  # development period only
    n = q.groupby(["market", "product"]).size().unstack(fill_value=0)  # observations per market and cereal
    n = n.reindex(columns=LOCAL_CEREALS, fill_value=0)  # fixed column order = tie-break order
    best = n.idxmax(axis=1)  # first cereal with the maximum count
    return best[n.max(axis=1) > 0]  # markets without any local cereal are dropped


def prices_by_district(raw_csv: Path, district_region: pd.DataFrame, start: str = "2016-01-01") -> pd.DataFrame:
    """District x month prices (USD), terms of trade (local currency ratios) and the B1 regional imputation.

    district_region: columns district, region (COD-AB admin1) for every PRMN district key.
    """
    p = pd.read_csv(raw_csv, encoding="utf-8-sig", low_memory=False,  # FDW export with BOM
                    usecols=["admin_2", "market", "product", "price_type", "period_date", "value",
                             "common_currency_price", "status", "data_usage_policy"])
    p = p[(p["period_date"] >= start) & (p["status"] == "Collected")  # observed prices only
          & (p["data_usage_policy"] == "Public") & (p["price_type"].isin(["Retail", "Wage"]))].copy()  # retail + wage
    p["district"] = p["admin_2"].map(key)  # harmonised district of the market
    p["month"] = p["period_date"].str[:7]  # 'YYYY-MM'
    cereal = _main_local_cereal(p)  # market -> its local cereal
    p["item"] = p["product"].map(PRODUCTS)  # short names for the fixed products
    is_cereal = p["product"] == p["market"].map(cereal)  # row is the market's local cereal
    p.loc[is_cereal, "item"] = "cereal"  # label it
    p = p[p["item"].notna()]  # keep only the six items
    m = p.groupby(["district", "market", "month", "item"]).agg(  # median if a market reports twice
        usd=("common_currency_price", "median"), local=("value", "median")).reset_index()
    items = ["cereal"] + list(PRODUCTS.values())  # fixed item list: the output always has the same columns
    usd = m.pivot_table(index=["district", "market", "month"], columns="item", values="usd")  # USD prices
    usd = usd.reindex(columns=items)  # add any item absent from the data as an all-missing column
    loc = m.pivot_table(index=["district", "market", "month"], columns="item", values="local")  # local currency
    loc = loc.reindex(columns=items)  # same fixed columns
    mk = usd.add_suffix("_usd")  # rice_usd, cereal_usd, water_usd, goat_usd, wage_usd
    mk["tot_wage_cereal"] = loc["wage"] / loc["cereal"]  # kg of local cereal per day of casual labour
    mk["tot_goat_cereal"] = loc["goat"] / loc["cereal"]  # kg of local cereal per goat
    mk = mk.reset_index()  # flat table, one row per market-month
    cols = [c for c in mk.columns if c not in ("district", "market", "month")]  # value columns
    own = mk.groupby(["district", "month"])[cols].median()  # district = median of its markets
    own["n_markets"] = mk.groupby(["district", "month"])["market"].nunique()  # markets behind the value
    own = own.reset_index()  # flat
    reg = own.merge(district_region, on="district", how="left")  # attach each market district's region
    regional = reg.groupby(["region", "month"])[cols].median()  # B1: regional median
    months = sorted(own["month"].unique())  # every month with any price
    grid = pd.MultiIndex.from_product([sorted(district_region["district"]), months],
                                      names=["district", "month"]).to_frame(index=False)  # all districts x months
    out = grid.merge(own, on=["district", "month"], how="left")  # own values where a market exists
    out = out.merge(district_region, on="district", how="left")  # region of every district
    has_own = out["n_markets"].notna()  # district had its own market that month
    reg_vals = out[["region", "month"]].merge(regional.reset_index(), on=["region", "month"], how="left")  # B1 values
    flags = []  # names of the per-variable imputation flags
    for c in cols:  # B1 applied variable by variable: a market may not report every item
        miss = out[c].isna()  # no own value for this item (no market, or market without the item)
        out[f"imp_{c}"] = miss & reg_vals[c].notna().to_numpy()  # True where the regional median is used
        out.loc[miss, c] = reg_vals.loc[miss.to_numpy(), c].to_numpy()  # fill with the regional median
        flags.append(f"imp_{c}")  # remember the flag column
    out["n_markets"] = out["n_markets"].fillna(0).astype(int)  # 0 = no market in the district that month
    out["imputed"] = ~has_own  # True = district without any market that month (all values regional)
    out["available_from"] = (pd.PeriodIndex(out["month"], freq="M") + AVAILABILITY_LAG).astype(str)  # rule C
    return out[["district", "month", "available_from", "region", "n_markets", "imputed"] + cols + flags]  # tidy
