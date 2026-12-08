"""Regression and leakage tests on the REAL frozen PSMN export (skipped if raw data is absent)."""
import numpy as np  # numerical arrays
import pandas as pd  # tabular data

from somdisp.config import PROCESSED, load_config
from somdisp.outcome import build_outcome_panel, detection_exposure, spike_thresholds


def test_panel_reproduces_frozen_values(psmn):  # D1 must not change any result
    expo = detection_exposure(psmn)  # rebuild exposure
    panel, _ = build_outcome_panel(psmn, expo)  # rebuild panel
    frozen = pd.read_csv(PROCESSED / "outcome_panel.csv")  # October 2026 file
    assert panel.shape == frozen.shape  # same rows and columns
    assert np.array_equal(panel["y"].isna().to_numpy(), frozen["y"].isna().to_numpy())  # same missing mask
    assert np.allclose(panel["y"].fillna(-1), frozen["y"].fillna(-1))  # same counts


def test_no_cell_sits_on_the_exposure_threshold(psmn):  # floating-point robustness of the 0.8 rule
    thr = load_config()["outcome"]["observation_rule"]["exposure_threshold"]  # 0.8
    e = detection_exposure(psmn)["exposure_back3"]  # all exposures
    assert not ((e - thr).abs() < 1e-9).any()  # no value within 1e-9 of 0.8 -> platform rounding cannot flip a cell


def test_development_cells_ignore_test_period_data(psmn):  # strongest leakage check on the outcome side
    full = detection_exposure(psmn)  # with all records (2016 - 2026-08)
    cut = psmn[psmn["month"] <= pd.Period("2023-12", "M")]  # drop every record after development
    dev_only = detection_exposure(cut)  # rebuild without test-period data
    a = full[full["month"] <= "2023-12"].set_index(["district", "month"])["exposure_back3"]  # development cells
    b = dev_only.set_index(["district", "month"])["exposure_back3"].reindex(a.index)  # same cells
    assert np.allclose(a, b, atol=1e-12)  # identical: development exposure never sees the future


def test_spike_thresholds_use_development_only(psmn):  # thresholds must not move with test data
    expo = detection_exposure(psmn)  # exposure
    panel, th = build_outcome_panel(psmn, expo)  # panel and thresholds
    shuffled = panel.copy()  # perturb the test period only
    test_rows = shuffled["period"] == "test_V2"  # 2024-01..2026-08
    shuffled.loc[test_rows, "y"] = shuffled.loc[test_rows, "y"] * 100  # absurd values in the test period
    th2 = spike_thresholds(shuffled)  # recompute
    pd.testing.assert_frame_equal(th.reset_index(drop=True), th2.reset_index(drop=True))  # unchanged
