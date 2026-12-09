"""F2 (ADR-0004): Indian Ocean Dipole Mode Index (DMI) computed from NOAA ERSSTv5.

Why: the NOAA PSL HadISST DMI used in October stopped updating at 2026-05 (file of 2026-07-25), so it cannot cover V3.
To avoid splicing two sources, the WHOLE series is recomputed from one monthly product (ERSSTv5, updated every month).

Definition (Saji et al., 1999; same boxes as the PSL product): DMI = mean SST anomaly over the western box
(10S-10N, 50E-70E) minus mean SST anomaly over the eastern box (10S-0, 90E-110E). Box means are weighted by
cos(latitude). Anomalies are relative to a monthly climatology of 1981-2017 (fixed, before the development period,
the same convention as the other climatologies of the thesis).
"""
from __future__ import annotations  # modern type hints on Python 3.10

from pathlib import Path  # file paths

import numpy as np  # numerical arrays
import pandas as pd  # tabular data
import xarray as xr  # netCDF reading

WEST = {"lat": (-10, 10), "lon": (50, 70)}  # western pole box (degrees)
EAST = {"lat": (-10, 0), "lon": (90, 110)}  # eastern pole box (degrees)
CLIMATOLOGY = (1981, 2017)  # fixed base period for the anomalies


def _box_mean(sst: xr.DataArray, box: dict) -> xr.DataArray:  # cos(lat)-weighted area mean
    """Area-weighted mean SST over a lat/lon box (ERSSTv5 grid: lat descending, lon 0-360)."""
    lat0, lat1 = box["lat"]  # latitude bounds
    lon0, lon1 = box["lon"]  # longitude bounds
    s = sst.where((sst.lat >= lat0) & (sst.lat <= lat1) & (sst.lon >= lon0) & (sst.lon <= lon1), drop=True)  # crop
    w = np.cos(np.deg2rad(s.lat))  # area weights
    return s.weighted(w).mean(dim=("lat", "lon"))  # one value per month


def dmi_from_ersst(nc: Path) -> pd.DataFrame:  # monthly DMI series
    """Return a table month ('YYYY-MM'), dmi (degrees C), using anomalies vs the fixed 1981-2017 climatology."""
    ds = xr.open_dataset(nc)  # ERSSTv5 monthly means
    sst = ds["sst"]  # sea surface temperature (deg C)
    series = {}  # west and east box series
    for name, box in (("west", WEST), ("east", EAST)):  # both poles
        s = _box_mean(sst, box).to_series()  # monthly box mean
        s.index = pd.PeriodIndex(s.index, freq="M")  # monthly periods
        base = s[(s.index.year >= CLIMATOLOGY[0]) & (s.index.year <= CLIMATOLOGY[1])]  # climatology rows
        clim = base.groupby(base.index.month).mean()  # mean by calendar month
        series[name] = s - clim.reindex(s.index.month).to_numpy()  # anomaly
    dmi = (series["west"] - series["east"]).dropna()  # dipole mode index
    ds.close()  # release the file
    return pd.DataFrame({"month": dmi.index.astype(str), "dmi": dmi.to_numpy()})  # tidy table
