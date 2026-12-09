"""D2 - Compare a new PSMN export with the frozen October-2026 export (revisions and new months).

The frozen export (config.yaml, ADR-0001) is never replaced: V2 uses it. New monthly exports are kept as
vintages for V3 and as evidence of the publication lag and of revisions (useful for P1).

Output: outputs/d2_psmn/vintage_<new>_vs_frozen.csv  (month, individuals in each export, % change)
Run:    python scripts/pipeline/d2_psmn_vintage_check.py data/raw/UNHCR_PRMN/powerbi_2026-12/UNHCR-PRMN-Displacement-Dataset.xlsx
"""
from __future__ import annotations  # modern type hints on Python 3.10

import sys  # command-line argument and import path
from pathlib import Path  # file paths

import openpyxl  # list the sheets of the new export
import pandas as pd  # tabular data

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import somdisp without installing it

from somdisp.config import OUTPUTS  # noqa: E402  output folder
from somdisp.excel import read_sheet  # noqa: E402  header-robust reader
from somdisp.outcome import load_psmn  # noqa: E402  frozen export (hash-checked)


def main(new_path: str) -> None:  # compare one new export with the frozen one
    p = ROOT / new_path  # absolute path of the new export
    sheet = openpyxl.load_workbook(p, read_only=True).sheetnames[0]  # the export has one data sheet
    new = read_sheet(p, sheet).dropna(how="all")  # read it
    new["month"] = pd.to_datetime(new["Month End"], errors="coerce").dt.to_period("M")  # reporting month
    old = load_psmn()  # frozen export with its SHA-256 check
    a = old.groupby("month")["ind"].sum().rename("frozen")  # individuals per month, frozen
    b = pd.to_numeric(new["TotalIndividuals"], errors="coerce").groupby(new["month"]).sum().rename("new")  # new
    c = pd.concat([a, b], axis=1)  # side by side
    c["pct_change"] = (c["new"] - c["frozen"]) / c["frozen"] * 100  # revision in %
    out = OUTPUTS / "d2_psmn"  # summary folder
    out.mkdir(parents=True, exist_ok=True)  # create
    c.index = c.index.astype(str)  # 'YYYY-MM'
    c.to_csv(out / f"vintage_{p.parent.name}_vs_frozen.csv", index_label="month")  # write
    rev = c.dropna()  # months present in both exports
    print(f"sheet {sheet}; new export {c['new'].dropna().index.min()}..{c['new'].dropna().index.max()}")  # coverage
    print(f"months revised by more than 0.5 %: {(rev['pct_change'].abs() > 0.5).sum()} of {len(rev)}")  # revisions
    print(rev[rev["pct_change"].abs() > 0].round(2).to_string())  # list revised months


if __name__ == "__main__":  # run as a script
    main(sys.argv[1])  # path of the new export
