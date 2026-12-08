"""ADR-0002 observation rule on synthetic data: activity window, exposure weights, zero vs missing."""
import pandas as pd  # tabular data

from somdisp.outcome import arrival_activity, detection_exposure


def _records(rows):  # build a minimal PSMN-like frame
    """rows: (month, origin, arrival, individuals)."""
    df = pd.DataFrame(rows, columns=["m", "PreviousDistrict", "CurrentMapDistrict", "ind"])  # toy records
    df["month"] = pd.PeriodIndex(df["m"], freq="M")  # monthly Period, as load_psmn produces
    return df  # frame with the columns used by the functions


def test_back3_window_uses_only_past_months():  # activity in t+1 must not make month t active
    df = _records([("2018-01", "A", "X", 10), ("2018-05", "A", "X", 10)])  # X active in Jan and May only
    act, back3, districts, months = arrival_activity(df)  # activity matrices
    x = back3.loc["x"]  # row of arrival district X (keys are lower case)
    assert x[pd.Period("2018-03", "M")] == 1  # March: Jan is within t-2..t
    assert x[pd.Period("2018-04", "M")] == 0  # April: Jan is outside, May is future -> inactive
    assert x[pd.Period("2018-05", "M")] == 1  # May: active itself


def test_exposure_weights_follow_development_outflow():  # E = sum_d w[o,d] * active[d,t]
    df = _records([("2018-01", "A", "X", 75), ("2018-01", "A", "Y", 25),  # A sends 75 % to X, 25 % to Y
                   ("2018-04", "B", "X", 5)])  # in April only X is active
    e = detection_exposure(df).set_index(["district", "month"])  # exposure table
    assert abs(e.loc[("a", "2018-01"), "exposure_same"] - 1.0) < 1e-12  # both destinations active in Jan
    assert abs(e.loc[("a", "2018-04"), "exposure_same"] - 0.75) < 1e-12  # only X active in April -> 0.75


def test_test_period_records_do_not_change_weights():  # weights are frozen on 2018-2023
    base = [("2018-01", "A", "X", 50), ("2018-01", "A", "Y", 50)]  # 50/50 split in development
    e1 = detection_exposure(_records(base)).set_index(["district", "month"])  # without test-period data
    e2 = detection_exposure(_records(base + [("2024-06", "A", "Y", 10_000)])).set_index(["district", "month"])  # with
    assert abs(e1.loc[("a", "2018-01"), "exposure_back3"] - e2.loc[("a", "2018-01"), "exposure_back3"]) < 1e-12
