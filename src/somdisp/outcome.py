"""Outcome variable (ADR-0001/0002/0003): displacement reported by UNHCR PRMN/PSMN, by ORIGIN district and month.

Pipeline (each step is a separate function so that it can be tested):
1. `load_psmn`              read the frozen Power BI export and check its SHA-256 against config.
2. `arrival_activity`       which ARRIVAL districts had >=1 record in month t, and in t-2..t (monitoring proxy).
3. `detection_exposure`     E[o,t] = sum_d w[o,d] * active_back3[d,t]; w = share of o's 2018-2023 outflow that
                            arrived in d. Weights use the development period only (never test data).
4. `build_outcome_panel`    full district x month grid; an empty cell is 0 if E >= 0.8, otherwise missing (ADR-0002);
                            spike thresholds per district from 2018-2023 only (ADR-0003).

Why the exposure rule: PRMN/PSMN never records zeros, and people leaving district o are only counted if they
arrive in a MONITORED district. An empty cell is a true zero only if o's usual destinations were monitored.

Nothing here relates predictors to the outcome, fits a model or computes a metric.
"""
from __future__ import annotations  # modern type hints on Python 3.10

import numpy as np  # numerical arrays
import pandas as pd  # tabular data

from .config import ROOT, load_config, period_of  # paths, frozen settings, period labels
from .districts import key  # harmonised district names
from .excel import read_sheet  # header-robust Excel reader
from .hashing import sha256  # file fingerprints

ORIGIN_COL = "PreviousDistrict"  # PSMN column: district the person left (origin)
ARRIVAL_COL = "CurrentMapDistrict"  # PSMN column: district where the person was recorded (arrival)
MONTH_COL = "Month End"  # PSMN column: last day of the reporting month


def reason_group(reason) -> str:  # collapse PSMN reasons into four groups
    """'Drought related' -> 'drought'; floods -> 'flood'; conflict/insecurity -> 'conflict'; rest -> 'other'."""
    r = str(reason).lower()  # case-insensitive matching
    if "drought" in r:  # any drought-related reason
        return "drought"
    if "flood" in r:  # any flood-related reason
        return "flood"
    if "conflict" in r or "insecurity" in r:  # conflict and insecurity are grouped together
        return "conflict"
    return "other"  # evictions, livelihoods, unknown, etc.


def _is_blank(s: pd.Series) -> pd.Series:  # PSMN encodes missing districts in several ways
    """True where a district field is NaN, empty, the text 'nan' or the placeholder '0'."""
    return s.isna() | s.astype(str).str.strip().isin(["0", "nan", ""])  # all observed encodings


def load_psmn(check_hash: bool = True) -> pd.DataFrame:  # read the frozen outcome source
    """Read the PSMN export named in config; optionally assert its SHA-256 (detects any silent change)."""
    oc = load_config()["outcome"]  # outcome settings (file, sheet, hash)
    path = ROOT / oc["file"]  # absolute path of the Power BI export
    if check_hash:  # integrity check requested
        assert sha256(path) == oc["sha256"], f"{path.name} does not match the SHA-256 frozen in config.yaml"
    df = read_sheet(path, oc["sheet"]).dropna(how="all")  # read the data sheet; drop fully empty rows
    df["month"] = pd.to_datetime(df[MONTH_COL], errors="coerce").dt.to_period("M")  # reporting month (Period)
    df["ind"] = pd.to_numeric(df[oc["value"]], errors="coerce").fillna(0)  # individuals; non-numeric -> 0
    df["reason_grp"] = df["Reason"].map(reason_group)  # four reason groups
    return df  # one row per PSMN record


def arrival_activity(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, list[str], pd.PeriodIndex]:
    """Arrival-network activity (monitoring proxy), reproducing scripts/analysis/adr0002_coverage.py.

    Returns (act, back3, districts, months): 0/1 matrices district x month for 'same month' and
    't-2..t' (past-only window), the district universe and the full month range.
    """
    keep = ~_is_blank(df[ARRIVAL_COL]) & ~_is_blank(df[ORIGIN_COL]) & df["month"].notna()  # complete records only
    d = df[keep].copy()  # work on a copy (never modify the caller's frame)
    d["arr"] = d[ARRIVAL_COL].map(key)  # harmonised arrival district
    d["org"] = d[ORIGIN_COL].map(key)  # harmonised origin district
    months = pd.period_range(d["month"].min(), d["month"].max(), freq="M")  # every month, gaps included
    districts = sorted(set(d["arr"]) | set(d["org"]))  # union of arrival and origin districts
    act = (d.groupby(["arr", "month"]).size().unstack(fill_value=0)  # records per arrival district and month
             .reindex(index=districts, columns=months, fill_value=0) > 0).astype(int)  # 1 if >=1 record
    back3 = act.T.rolling(3, min_periods=1).max().T  # 1 if active in any of t-2, t-1, t (past only)
    return act, back3, districts, months  # matrices and their axes


def detection_exposure(df: pd.DataFrame) -> pd.DataFrame:  # ADR-0002 observability of each origin
    """Long table district, month, exposure_same, exposure_back3, period (same as outputs/adr0002/)."""
    cfg = load_config()["outcome"]["observation_rule"]  # frozen rule settings
    act, back3, districts, months = arrival_activity(df)  # monitoring proxy
    keep = ~_is_blank(df[ARRIVAL_COL]) & ~_is_blank(df[ORIGIN_COL]) & df["month"].notna()  # same filter as above
    d = df[keep].assign(arr=lambda x: x[ARRIVAL_COL].map(key), org=lambda x: x[ORIGIN_COL].map(key))  # keys
    a, b = cfg["weights_period"]  # weights from 2018-01..2023-12 only (frozen; no test data)
    ms = d["month"].astype(str)  # month as 'YYYY-MM' text for comparisons
    dev = d[(ms >= a) & (ms <= b)]  # development-period records
    w = dev.groupby(["org", "arr"])["ind"].sum()  # people from o recorded in d
    w = (w / w.groupby(level=0).transform("sum")).unstack(fill_value=0)  # share of o's outflow going to d
    w = w.reindex(columns=districts, fill_value=0)  # align destinations with the activity matrix
    mstr = [str(m) for m in months]  # month labels
    e_same = pd.DataFrame(w.values @ act.values, index=w.index, columns=mstr)  # exposure with same-month activity
    e_back = pd.DataFrame(w.values @ back3.values, index=w.index, columns=mstr)  # exposure with t-2..t activity
    out = (e_same.stack().rename("exposure_same").to_frame()  # long format
             .join(e_back.stack().rename("exposure_back3")).reset_index())  # add the back3 version
    out.columns = ["district", "month", "exposure_same", "exposure_back3"]  # explicit names
    out["period"] = out["month"].map(_adr0002_period)  # period labels used by the ADR-0002 outputs
    return out  # one row per origin with 2018-23 outflow x month


def _adr0002_period(m: str):  # period labels of outputs/adr0002 (kept for byte-identical output)
    """Map a month to the labels used in the frozen ADR-0002 outputs (None outside the periods)."""
    labels = {"development": "development_2018_23", "test_V2": "test_2024_26", "sensitivity": "sensitivity_2016_17"}
    return labels.get(period_of(m))  # None for 'other'


def build_outcome_panel(df: pd.DataFrame, exposure: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Outcome panel and spike thresholds, reproducing scripts/analysis/build_outcome_panel.py.

    Returns (panel, thresholds). panel.y is NaN where the cell is missing under the ADR-0002 rule.
    """
    cfg = load_config()  # frozen settings
    oc = cfg["outcome"]  # outcome block
    thr = oc["observation_rule"]["exposure_threshold"]  # 0.8, fixed a priori
    s2_path = ROOT / oc["district_set"]["file"]  # primary district set S2
    assert sha256(s2_path) == oc["district_set"]["sha256"], "config/district_set_S2.csv changed"  # integrity
    s2 = set(pd.read_csv(s2_path)["district"])  # the 52 S2 districts

    d = df[~_is_blank(df[ORIGIN_COL])].copy()  # records with a known origin (arrival may be blank)
    d["district"] = d[ORIGIN_COL].map(key)  # harmonised origin district
    d["month"] = d["month"].astype(str)  # 'YYYY-MM' text (NaT becomes 'NaT', as in the frozen code)
    tot = d.groupby(["district", "month"])["ind"].sum().rename("y_record")  # people per origin and month
    by_r = d.pivot_table(index=["district", "month"], columns="reason_grp", values="ind",  # by reason group
                         aggfunc="sum", fill_value=0).add_prefix("y_")  # columns y_conflict, y_drought...

    months = sorted(d["month"].unique())  # months present in the records
    districts = sorted(set(d["district"]) | set(exposure["district"]))  # origins with records or with weights
    grid = pd.MultiIndex.from_product([districts, months], names=["district", "month"]).to_frame(index=False)  # full grid
    p = (grid.merge(tot.reset_index(), how="left", on=["district", "month"])  # attach totals
             .merge(by_r.reset_index(), how="left", on=["district", "month"])  # attach reason counts
             .merge(exposure[["district", "month", "exposure_back3"]], how="left", on=["district", "month"]))  # attach E
    p["exposure_back3"] = p["exposure_back3"].fillna(0.0)  # origins without 2018-23 outflow have no weights -> E = 0
    p["observed_record"] = p["y_record"].notna()  # True if PSMN has at least one record
    zero_ok = ~p["observed_record"] & (p["exposure_back3"] >= thr)  # empty but well observed -> true zero
    p["y"] = np.where(p["observed_record"], p["y_record"], np.where(zero_ok, 0.0, np.nan))  # ADR-0002 rule R2
    rcols = [c for c in p.columns if c.startswith("y_") and c != "y_record"]  # reason columns
    for c in rcols:  # reason counts follow the same missing mask as the total
        p[c] = np.where(p["y"].isna(), np.nan, p[c].fillna(0.0))
    p = p.drop(columns="y_record")  # raw sum no longer needed
    p["period"] = p["month"].map(period_of)  # development / test_V2 / sensitivity / other
    p["in_S2"] = p["district"].isin(s2)  # flag the primary district set

    th = spike_thresholds(p)  # per-district spike threshold from 2018-2023 only
    p = p.merge(th[["district", "p90_dev"]].rename(columns={"p90_dev": "spike_threshold"}),  # attach threshold
                on="district", how="left")
    p["spike"] = np.where(p["y"].isna() | p["spike_threshold"].isna(), np.nan,  # undefined if y or threshold missing
                          (p["y"] > p["spike_threshold"]).astype(float))  # 1 if above the district p90
    cols = ["district", "month", "period", "in_S2", "exposure_back3", "observed_record", "y"] + rcols + \
           ["spike_threshold", "spike"]  # column order of the frozen file
    return p[cols], th  # panel and thresholds


def spike_thresholds(panel: pd.DataFrame) -> pd.DataFrame:  # ADR-0003 spike definition
    """p90 of observed development cells per district, only if >= 48 observed months; else pooled (pending)."""
    se = load_config()["prediction"]["spike_event"]  # quantile and minimum months
    dev = panel[(panel["period"] == "development") & panel["y"].notna()]  # observed 2018-2023 cells only
    th = dev.groupby("district")["y"].agg(n_obs_dev="size",  # number of observed months
                                          p90_dev=lambda s: s.quantile(se["quantile"])).reset_index()  # 90th percentile
    th["rule"] = np.where(th["n_obs_dev"] >= se["min_observed_months_dev"],  # enough history?
                          "district_p90", "pool_by_livelihood_zone_PENDING")  # else pooling (zones pending)
    th.loc[th["rule"] != "district_p90", "p90_dev"] = np.nan  # no own threshold for short histories
    return th  # district, n_obs_dev, p90_dev, rule
