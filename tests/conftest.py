"""Shared pytest setup: make `src/somdisp` importable and expose the real-data fixtures."""
import sys  # import path handling
from pathlib import Path  # file paths

import pytest  # test framework

ROOT = Path(__file__).resolve().parents[1]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import the package without installing it


@pytest.fixture(scope="session")  # load the real PSMN export once for all tests
def psmn():
    """Frozen PSMN export; tests that need it are skipped where the raw data is absent (e.g. CI)."""
    from somdisp.config import ROOT as R, load_config  # local import after the path is set
    if not (R / load_config()["outcome"]["file"]).exists():  # raw data is never in git
        pytest.skip("raw PSMN export not available")  # skip instead of failing
    from somdisp.outcome import load_psmn  # loader with SHA-256 check
    return load_psmn()  # one row per PSMN record
