"""Anti-leakage guards: information allowed at the prediction origin (ADR-0003)."""
import pandas as pd  # tabular data
import pytest  # test framework

from somdisp.availability import asof, assert_no_future, last_usable_month, outcome_lag, target_month


def test_outcome_lag_is_read_from_config():  # never hard-coded
    assert outcome_lag() == 2  # ADR-0003: last usable PSMN month at origin t is t-2


def test_last_usable_month_and_target():  # calendar arithmetic of the task
    assert str(last_usable_month("2020-05", 2)) == "2020-03"  # origin May 2020 -> data up to March
    assert str(target_month("2020-05", 2)) == "2020-06"  # primary horizon h = 2 -> June
    assert str(target_month("2020-12", 2)) == "2021-01"  # year boundary handled


def test_lag_zero_is_forbidden():  # the origin month is not observed at its start
    with pytest.raises(ValueError):  # must raise
        last_usable_month("2020-05", 0)


def test_asof_drops_unpublished_months():  # past-only slice
    df = pd.DataFrame({"month": ["2020-02", "2020-03", "2020-04", "2020-05"], "x": [1, 2, 3, 4]})  # toy series
    kept = asof(df, origin="2020-05", lag=2)  # information set at origin May 2020
    assert kept["month"].tolist() == ["2020-02", "2020-03"]  # April and May are not yet published


def test_assert_no_future_catches_leakage():  # the design-matrix guard
    ok = pd.DataFrame({"origin": ["2020-05"], "source_month": ["2020-03"]})  # allowed (t-2)
    assert_no_future(ok)  # must not raise
    bad = pd.DataFrame({"origin": ["2020-05"], "source_month": ["2020-04"]})  # t-1: not published yet
    with pytest.raises(AssertionError):  # must raise
        assert_no_future(bad)
