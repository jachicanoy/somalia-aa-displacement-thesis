"""Robust reading of humanitarian Excel workbooks (title rows above the header, messy column names)."""
from __future__ import annotations  # modern type hints on Python 3.10

import re  # regular expressions for column-name cleaning
import warnings  # silence harmless openpyxl warnings
from pathlib import Path  # file paths

import pandas as pd  # tabular data

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")  # data-validation warnings are harmless


def detect_header_row(head: pd.DataFrame) -> int:  # find the real header among the first rows
    """Index of the row (among the first 15) with the most non-empty text cells."""
    best_row, best_score = 0, -1  # best candidate so far
    for i in range(min(len(head), 15)):  # inspect at most 15 rows
        score = sum(isinstance(v, str) and v.strip() != "" for v in head.iloc[i])  # count text cells
        if score > best_score:  # strictly better than the previous best (first wins ties)
            best_row, best_score = i, score  # keep it
    return best_row  # zero-based header row


def read_sheet(path: Path, sheet: str, nrows: int | None = None) -> pd.DataFrame:  # read one sheet
    """Read a sheet with an auto-detected header; collapse whitespace in column names."""
    head = pd.read_excel(path, sheet_name=sheet, header=None, nrows=15)  # first rows without header
    hdr = detect_header_row(head)  # where the real header is
    df = pd.read_excel(path, sheet_name=sheet, header=hdr, nrows=nrows)  # read with that header
    df.columns = [re.sub(r"\s+", " ", str(c)).strip() for c in df.columns]  # 'Total  Individuals\n' -> 'Total Individuals'
    return df  # the record-level table
