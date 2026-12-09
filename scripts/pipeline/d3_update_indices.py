"""D3 - Recompute the DMI from ERSSTv5 and compare it with the old NOAA PSL HadISST series (one source, no splicing).

Output: data/interim/predictors/dmi_ersst_month.csv (month, dmi) and outputs/d3/dmi_ersst_vs_hadisst.csv
Run:    python scripts/pipeline/d3_update_indices.py
"""
from __future__ import annotations  # modern type hints on Python 3.10

import sys  # import path handling
from pathlib import Path  # file paths

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import somdisp without installing it

from somdisp.climate_indices import dmi_from_ersst  # noqa: E402  DMI computation
from somdisp.config import INTERIM, OUTPUTS, RAW  # noqa: E402  folders
from somdisp.features import index_features  # noqa: E402  legacy HadISST reader

SRC = RAW / "CLIMATE_INDICES" / "v2026-12"  # files downloaded on 2026-12-09


def main() -> None:  # compute, compare, write
    d = dmi_from_ersst(SRC / "ersst.v5.sst.mnmean.nc")  # DMI from ERSSTv5
    d.to_csv(INTERIM / "predictors" / "dmi_ersst_month.csv", index=False)  # predictor table
    had = index_features(str(SRC / "oni.ascii.txt"), str(SRC / "dmi.had.long.data"))["dmi"].reset_index()  # old one
    m = d.merge(had, on="month", suffixes=("_ersst", "_hadisst"))  # common months
    m = m[m["month"] >= "1981-01"]  # comparison window
    (OUTPUTS / "d3").mkdir(parents=True, exist_ok=True)  # output folder
    m.to_csv(OUTPUTS / "d3" / "dmi_ersst_vs_hadisst.csv", index=False)  # comparison table
    print(f"DMI ERSSTv5 {d['month'].min()}..{d['month'].max()}; vs HadISST {m['month'].min()}..{m['month'].max()}: "
          f"r = {m['dmi_ersst'].corr(m['dmi_hadisst']):.3f}")  # agreement
    print(d.tail(6).round(3).to_string(index=False))  # latest values


if __name__ == "__main__":  # run as a script
    main()  # go
