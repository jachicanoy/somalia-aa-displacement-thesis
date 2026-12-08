"""Project configuration: paths and the frozen settings of config/config.yaml.

Every module of the package reads paths and methodological settings from here, so that
no path, period or threshold is hard-coded twice (CLAUDE.md §2, reproducibility).
"""
from __future__ import annotations  # allow modern type hints on Python 3.10

from functools import lru_cache  # cache the parsed YAML so it is read only once
from pathlib import Path  # object-oriented file paths

import yaml  # parser for config/config.yaml

ROOT = Path(__file__).resolve().parents[2]  # repository root: src/somdisp/config.py -> two levels up
CONFIG_FILE = ROOT / "config" / "config.yaml"  # single source of methodological settings
RAW = ROOT / "data" / "raw"  # original downloads (read-only, never modified)
INTERIM = ROOT / "data" / "interim"  # intermediate tables derived from raw
PROCESSED = ROOT / "data" / "processed"  # analysis-ready tables
OUTPUTS = ROOT / "outputs"  # tables and figures produced by scripts


@lru_cache(maxsize=1)  # parse the file only on the first call
def load_config() -> dict:  # return the whole configuration as a nested dict
    """Read config/config.yaml (UTF-8) and return it as a dictionary."""
    with CONFIG_FILE.open(encoding="utf-8") as fh:  # open the YAML file as text
        return yaml.safe_load(fh)  # safe_load never executes code embedded in YAML


def period_of(month: str) -> str:  # classify a 'YYYY-MM' string into a study period
    """Return 'development', 'test_V2', 'sensitivity' or 'other' for a month (ADR-0001)."""
    oc = load_config()["outcome"]  # outcome block holds the period boundaries
    if oc["development_period"][0] <= month <= oc["development_period"][1]:  # 2018-01..2023-12
        return "development"  # model fitting and V1 validation period
    if oc["out_of_time_test"][0] <= month <= oc["out_of_time_test"][1]:  # 2024-01..2026-08
        return "test_V2"  # confirmatory out-of-time test, never used for fitting
    if oc["sensitivity_period"][0] <= month <= oc["sensitivity_period"][1]:  # 2016-01..2017-12
        return "sensitivity"  # used only in sensitivity analyses
    return "other"  # any month outside the three declared periods
