"""D1 - Rebuild the outcome panel and ACLED features with the `somdisp` package and verify them.

Purpose
-------
The October 2026 results (ADR-0002 exposure, outcome panel, spike thresholds, ACLED features) were produced by
stand-alone scripts. D1 moves that logic into the tested package `src/somdisp`. This script proves that the move
changed NOTHING: it rebuilds every table into a scratch folder and compares it with the frozen file
(SHA-256 of the CSV bytes; if the bytes differ, a numerical comparison shows where).

It never overwrites the frozen files. With --write it replaces them only if they are identical anyway.

Run: python scripts/pipeline/d1_rebuild_and_verify.py [--out outputs/d1_verify]
"""
from __future__ import annotations  # modern type hints on Python 3.10

import argparse  # command-line options
import sys  # import path handling
from pathlib import Path  # file paths

import numpy as np  # numerical comparisons
import pandas as pd  # tabular data

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # make `somdisp` importable without installing it

from somdisp.acled import build_acled_district_month  # noqa: E402  ACLED features
from somdisp.config import INTERIM, OUTPUTS, PROCESSED, RAW  # noqa: E402  standard folders
from somdisp.hashing import sha256  # noqa: E402  file fingerprints
from somdisp.outcome import build_outcome_panel, detection_exposure, load_psmn  # noqa: E402  outcome pipeline

# frozen file -> name of the rebuilt table (filled in main)
TARGETS = {
    "exposure": OUTPUTS / "adr0002" / "origin_detection_exposure.csv",  # ADR-0002 detection exposure
    "panel": PROCESSED / "outcome_panel.csv",  # outcome panel (ADR-0001/0002/0003)
    "thresholds": PROCESSED / "spike_thresholds.csv",  # spike thresholds (ADR-0003)
    "acled": INTERIM / "predictors" / "acled_district_month.csv",  # F3 conflict features
}


def compare(name: str, new_csv: Path, frozen_csv: Path) -> bool:  # byte check, then numeric check
    """Print and return whether the rebuilt CSV is identical to the frozen one."""
    h_new, h_old = sha256(new_csv), sha256(frozen_csv)  # fingerprints of both files
    if h_new == h_old:  # identical bytes: nothing changed
        print(f"[IDENTICAL] {name:<10} sha256 {h_new[:12]}...")  # report
        return True  # success
    a, b = pd.read_csv(new_csv), pd.read_csv(frozen_csv)  # bytes differ: compare the contents
    if list(a.columns) != list(b.columns) or a.shape != b.shape:  # structure differs
        print(f"[DIFFERENT] {name}: shape {a.shape} vs {b.shape}; columns equal={list(a.columns) == list(b.columns)}")
        return False  # failure
    for c in a.columns:  # column by column
        if pd.api.types.is_numeric_dtype(a[c]):  # numbers: compare with a tiny tolerance
            same = np.allclose(a[c].to_numpy(float), b[c].to_numpy(float), rtol=0, atol=1e-9, equal_nan=True)
        else:  # text/booleans: exact comparison
            same = a[c].astype(str).equals(b[c].astype(str))
        if not same:  # report the first differing column
            print(f"[DIFFERENT] {name}: column '{c}' differs")
            return False  # failure
    print(f"[EQUAL VALUES] {name:<10} bytes differ only in formatting")  # same numbers, different text format
    return True  # values reproduced


def main() -> int:  # rebuild, write to scratch, compare
    ap = argparse.ArgumentParser()  # command-line parser
    ap.add_argument("--out", default=str(OUTPUTS / "d1_verify"))  # scratch folder for rebuilt tables
    out = Path(ap.parse_args().out)  # parse options
    out.mkdir(parents=True, exist_ok=True)  # create the scratch folder

    df = load_psmn()  # read the frozen PSMN export (SHA-256 checked)
    expo = detection_exposure(df)  # ADR-0002 detection exposure
    expo.to_csv(out / "origin_detection_exposure.csv", index=False)  # write rebuilt exposure
    panel, th = build_outcome_panel(df, expo)  # outcome panel and spike thresholds
    panel.to_csv(out / "outcome_panel.csv", index=False)  # write rebuilt panel
    th.to_csv(out / "spike_thresholds.csv", index=False)  # write rebuilt thresholds
    keys = sorted(set(panel["district"]))  # district keys of the outcome universe
    acled = build_acled_district_month(RAW / "ACLED" / "ACLED Data_2026-04-28.csv", keys, "2026-03")  # ACLED
    acled.to_csv(out / "acled_district_month.csv", index=False)  # write rebuilt ACLED table

    ok = all(compare(n, out / f.name, f) for n, f in TARGETS.items())  # compare all four tables
    print("D1 verification:", "PASSED - the package reproduces the frozen results" if ok else "FAILED")  # verdict
    return 0 if ok else 1  # exit code for automation


if __name__ == "__main__":  # run only when executed as a script
    sys.exit(main())  # propagate the exit code
