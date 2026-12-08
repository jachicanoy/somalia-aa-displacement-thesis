"""Information available at the prediction origin (ADR-0003): the core guard against data leakage.

Conventions (config.yaml, block `prediction`):
* origin   = start of month t (nothing of month t is known yet);
* lag L    = publication lag in months: at origin t the last COMPLETE month of a source is t - L
             (outcome: L = 2, i.e. the PSMN export available on day 1 of t ends at t-2);
* horizon h counts from the origin month: h = 1 -> target month t, h = 2 -> target t+1 (primary).

Every feature table must be filtered with `asof()` before it is joined to an origin, and every design
matrix must pass `assert_no_future()`. Tests in tests/test_availability.py check both functions.
"""
from __future__ import annotations  # modern type hints on Python 3.10

import pandas as pd  # tabular data

from .config import load_config  # frozen settings


def to_period(m) -> pd.Period:  # accept 'YYYY-MM' strings or Periods
    """Return a monthly pandas Period."""
    return m if isinstance(m, pd.Period) else pd.Period(str(m), freq="M")  # convert text to Period


def last_usable_month(origin, lag: int) -> pd.Period:  # newest month allowed for a source
    """Last month of a source that is complete and published at the origin: origin - lag."""
    if lag < 1:  # a lag of 0 would use the origin month itself, which has not happened yet
        raise ValueError("lag must be >= 1: month t is not observed at the start of month t")
    return to_period(origin) - lag  # e.g. origin 2020-05, lag 2 -> 2020-03


def target_month(origin, horizon: int) -> pd.Period:  # month being predicted
    """Target month for a horizon h >= 1 counted from the origin month (h = 1 -> origin month)."""
    if horizon < 1:  # horizons start at 1 by definition
        raise ValueError("horizon must be >= 1")
    return to_period(origin) + (horizon - 1)  # h = 2 -> origin + 1


def outcome_lag() -> int:  # frozen outcome publication lag
    """Publication lag of the PSMN outcome from config.yaml (2 months)."""
    return int(load_config()["prediction"]["outcome_publication_lag_months"])  # read, never hard-code


def asof(df: pd.DataFrame, origin, lag: int, month_col: str = "month") -> pd.DataFrame:  # past-only slice
    """Rows of a monthly table whose month is <= origin - lag (the information set at the origin)."""
    cutoff = last_usable_month(origin, lag)  # newest allowed month
    months = df[month_col].map(to_period)  # parse the month column
    return df[months <= cutoff]  # keep only past, published months


def assert_no_future(design: pd.DataFrame, origin_col: str = "origin", source_month_col: str = "source_month",
                     lag: int | None = None) -> None:  # leakage check for a long design table
    """Raise if any row uses a source month later than origin - lag (default lag: outcome lag)."""
    L = outcome_lag() if lag is None else lag  # default to the outcome lag
    o = design[origin_col].map(to_period)  # origin of each row
    s = design[source_month_col].map(to_period)  # month of the information used
    bad = s > (o - L)  # information newer than allowed
    if bad.any():  # at least one leaking row
        raise AssertionError(f"{int(bad.sum())} rows use information after origin - {L} (leakage)")
