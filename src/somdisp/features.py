"""D3 - Design matrix "as of" the prediction origin (ADR-0003 §1, ADR-0004 §1 and amendment 1). Objective O2.

One row per (district, origin t). Every family enters with the information published before t:
cutoff month c_f = t - lag_f (config.yaml: feature_lags), or the last FEWS NET report / FSNAU price whose
`available_from` <= t. A column `cut_<family>` records the cutoff month actually used, so leakage can be tested.

Closed list of transformations (ADR-0004 rule 3): sums/means over 1, 3 and 6 months; standardised anomalies;
district value and mean of its contiguous neighbours. Climatologies are FIXED before the development period
(CHIRPS and ERA5-Land 1981-2017, NDVI 2000-2017); FSNAU price anomalies are standardised with the district's own
past only (expanding window up to the cutoff, >= 24 months). Nothing here uses the target month's outcome:
the target is attached later (D5), after the pre-registration is frozen (D4).

Families and features
* outcome (B3 structure, same definitions as scripts/analysis/baselines_v1.py Feats.at): z_last, z_m3, z_m12,
  z_dmean, vol, med6, seas_h1..h3 (seasonal mean of the target calendar month for h = 1, 2, 3).
* F1 observed climate: precipitation sums 1/3/6 (mm), SPI-1/3/6 (gamma, McKee), NDVI z (1, 3), soil moisture z
  0-28 and 0-100 cm (3-month mean), Tmax z (1, 3); neighbour means of spi3, ndvi_z3, sm28_z3, tmax_z3.
  Consecutive dry days (ADR-0004 table) are NOT built: they need daily rainfall (declared omission).
* F2 forecast-related indices: ONI (season ending at the cutoff) and DMI (month at the cutoff; computed from ERSSTv5,
  see somdisp.climate_indices).
* F3 conflict (ACLED, cutoff t-1): events and fatalities over 1/3/6 months, battles / violence against civilians /
  explosions over 3 months, neighbour means of 3-month events and fatalities.
* F4 vulnerability: latest FEWS NET Outlook (CS, ML1, ML2 phase and share in Phase 3+, report age in months);
  FSNAU price anomalies (z of log price / terms of trade) and imputation flag; static: log population 2017,
  log density, livelihood-system shares.
"""
from __future__ import annotations  # modern type hints on Python 3.10

import geopandas as gpd  # contiguity of district polygons
import numpy as np  # numerical arrays
import pandas as pd  # tabular data
from scipy import stats  # gamma fit and normal quantiles for the SPI

from .config import load_config  # frozen settings (lags, climatology periods)

# ----------------------------------------------------------------------------------------------------- helpers
def wide(df: pd.DataFrame, col: str) -> pd.DataFrame:  # long (district, month) -> wide month x district
    """Monthly Period index, one column per district."""
    w = df.pivot(index="month", columns="district", values=col)  # reshape
    w.index = pd.PeriodIndex(w.index, freq="M")  # monthly periods
    full = pd.period_range(w.index.min(), w.index.max(), freq="M")  # no gaps in the time axis
    return w.reindex(full).sort_index()  # aligned grid


def long(w: pd.DataFrame, name: str) -> pd.Series:  # wide -> long Series indexed by (district, month)
    """Stack a month x district frame into a (district, month) Series named `name`."""
    s = w.stack(future_stack=True)  # (month, district) -> value, missing values kept
    s.index = s.index.set_names(["month", "district"])  # name levels
    s.index = s.index.set_levels(s.index.levels[0].astype(str), level="month")  # months as 'YYYY-MM' text
    return s.swaplevel().rename(name).sort_index()  # (district, month)


def _clim_mask(index: pd.PeriodIndex, years) -> np.ndarray:  # rows inside the climatology period
    """Boolean mask of months whose year lies within the fixed climatology [y0, y1]."""
    y = index.year  # year of each month
    return (y >= years[0]) & (y <= years[1])  # inclusive


def zscore(w: pd.DataFrame, k: int, years) -> pd.DataFrame:  # standardised anomaly of a k-month mean
    """k-month trailing mean, standardised by district x calendar month using the FIXED climatology years."""
    r = w.rolling(k, min_periods=k).mean()  # trailing window ending at each month (past only)
    clim = r[_clim_mask(r.index, years)]  # climatology rows (all before 2018)
    cal = r.index.month  # calendar month of each row
    mu = clim.groupby(clim.index.month).mean()  # mean by calendar month and district
    sd = clim.groupby(clim.index.month).std()  # standard deviation by calendar month and district
    return (r - mu.reindex(cal).to_numpy()) / sd.reindex(cal).to_numpy()  # anomaly


def spi(w: pd.DataFrame, k: int, years) -> pd.DataFrame:  # Standardised Precipitation Index (McKee et al.)
    """k-month SPI: gamma fitted per district x calendar month on the fixed climatology, zero mass handled."""
    r = w.rolling(k, min_periods=k).sum()  # k-month accumulated precipitation (past only)
    out = pd.DataFrame(np.nan, index=r.index, columns=r.columns)  # result
    clim_rows = _clim_mask(r.index, years)  # climatology rows
    for m in range(1, 13):  # each calendar month separately
        rows = r.index.month == m  # all years, this calendar month
        for d in r.columns:  # each district
            ref = r.loc[clim_rows & rows, d].dropna().to_numpy()  # climatological sample (~37 values)
            if len(ref) < 10:  # too short to fit
                continue  # leave NaN
            q = np.mean(ref <= 0)  # probability of zero accumulation
            pos = ref[ref > 0]  # positive values for the gamma fit
            a, loc, scale = stats.gamma.fit(pos, floc=0) if len(pos) >= 5 else (np.nan, 0, np.nan)  # MLE fit
            x = r.loc[rows, d].to_numpy()  # values to transform
            g = np.where(x > 0, stats.gamma.cdf(np.maximum(x, 1e-9), a, loc=0, scale=scale), 0.0)  # gamma CDF
            p = np.clip(q + (1 - q) * g, 1e-6, 1 - 1e-6)  # mixed distribution, bounded
            out.loc[rows, d] = np.where(np.isnan(x), np.nan, stats.norm.ppf(p))  # equiprobable normal quantile
    return out  # SPI-k


def neighbours(layer: gpd.GeoDataFrame) -> dict[str, list[str]]:  # queen contiguity of COD-AB polygons
    """District -> list of contiguous districts. Badhan/Dhahar take their parent's neighbours."""
    real = layer[layer["parent"].isna()].reset_index(drop=True)  # own polygons
    nb = {}  # result
    for i, g in enumerate(real.geometry):  # each polygon
        touch = real.geometry.intersects(g.buffer(1e-6))  # touching (queen) with a tiny tolerance
        nb[real.loc[i, "district"]] = [d for d in real.loc[touch, "district"] if d != real.loc[i, "district"]]
    for _, r in layer[layer["parent"].notna()].iterrows():  # children
        nb[r["district"]] = [d for d in nb[r["parent"]]]  # parent's neighbours
    return nb  # adjacency lists


def neighbour_mean(w: pd.DataFrame, nb: dict[str, list[str]]) -> pd.DataFrame:  # spatial lag
    """Mean of the neighbours' values, month by month (NaN neighbours ignored)."""
    out = pd.DataFrame(index=w.index, columns=w.columns, dtype=float)  # result
    for d in w.columns:  # each district
        cols = [n for n in nb.get(d, []) if n in w.columns]  # its neighbours present in the table
        out[d] = w[cols].mean(axis=1) if cols else np.nan  # average (same month only)
    return out  # neighbour mean


def _shift_to_origin(s: pd.DataFrame, lag: int, family: str) -> pd.DataFrame:  # month -> origin
    """A value of month m is usable from origin m + lag; adds cut_<family> = m."""
    s = s.reset_index()  # district, month, features
    s[f"cut_{family}"] = s["month"].astype(str)  # the cutoff month actually used
    s["origin"] = (pd.PeriodIndex(s["month"], freq="M") + lag).astype(str)  # first origin that may use it
    return s.drop(columns="month")  # keyed by (district, origin)


# ----------------------------------------------------------------------------------------------- families
def outcome_features(panel: pd.DataFrame, origins: list[str], lag: int, start: str) -> pd.DataFrame:
    """B3-structure features at cutoff c = t - lag (port of baselines_v1.Feats.at), computed separately for the
    S2 districts (same universe as the frozen baselines) and for all 76 districts (used for non-S2 rows)."""
    rows = []  # result rows
    for universe in ("S2", "all"):  # two universes, as explained above
        p = panel[panel["in_S2"]] if universe == "S2" else panel  # choose districts
        Y = p.pivot(index="district", columns="month", values="y")  # district x month outcome (NaN = missing)
        Y.columns = pd.PeriodIndex(Y.columns, freq="M")  # monthly periods
        Y = Y.loc[:, Y.columns >= pd.Period(start, "M")].sort_index(axis=1)  # from the training start
        Z = np.log1p(Y)  # log1p scale
        for t in origins:  # each origin
            c = pd.Period(t, "M") - lag  # outcome cutoff
            Zc, Yc = Z.loc[:, Z.columns <= c], Y.loc[:, Y.columns <= c]  # history known at the origin
            if Zc.shape[1] == 0:  # origins before any outcome history
                continue  # skip (features stay missing)
            dmean = Zc.mean(axis=1)  # district mean of log1p(y)
            f = pd.DataFrame({"z_last": Zc.ffill(axis=1).iloc[:, -1],  # last observed value
                              "z_m3": Zc.iloc[:, -3:].mean(axis=1),  # mean of the last 3 months
                              "z_m12": Zc.iloc[:, -12:].mean(axis=1),  # mean of the last 12 months
                              "z_dmean": dmean,  # long-run district mean
                              "vol": Zc.iloc[:, -13:].diff(axis=1).std(axis=1),  # recent volatility
                              "med6": Yc.iloc[:, -6:].median(axis=1)})  # 6-month median (surge-onset event)
            for h in (1, 2, 3):  # seasonal mean of the target calendar month
                m = (pd.Period(t, "M") + (h - 1)).month  # calendar month of the target
                cols = [x for x in Zc.columns if x.month == m]  # same calendar month in the past
                f[f"seas_h{h}"] = Zc[cols].mean(axis=1) if cols else np.nan  # seasonal mean
            for col in [x for x in f.columns if x != "vol"]:  # same gap filling as the baselines
                f[col] = f[col].fillna(dmean)  # fall back to the district mean
            f["vol"] = f["vol"].fillna(f["vol"].median()).clip(lower=0.05)  # pooled median, floor 0.05
            f["origin"], f["cut_outcome"], f["universe"] = t, str(c), universe  # keys
            rows.append(f.reset_index())  # collect
    o = pd.concat(rows, ignore_index=True)  # both universes
    s2 = set(panel.loc[panel["in_S2"], "district"])  # S2 districts
    keep = ((o["universe"] == "S2") & o["district"].isin(s2)) | ((o["universe"] == "all") & ~o["district"].isin(s2))
    return o[keep].drop(columns="universe")  # S2 rows from the S2 universe, others from all districts


def climate_features(chirps, era5, ndvi, nb, cfg) -> pd.DataFrame:  # F1 monthly panel (before shifting)
    """F1 features by district and month (not yet shifted to origins)."""
    cl = cfg["climatology"]  # fixed climatology periods
    P = wide(chirps, "precip_mm")  # precipitation, month x district
    f = {}  # name -> wide frame
    for k in (1, 3, 6):  # three windows
        f[f"precip_s{k}"] = P.rolling(k, min_periods=k).sum()  # accumulated rainfall
        f[f"spi{k}"] = spi(P, k, cl["chirps"])  # SPI
    N = wide(ndvi, "ndvi")  # NDVI
    f["ndvi_z1"], f["ndvi_z3"] = zscore(N, 1, cl["ndvi"]), zscore(N, 3, cl["ndvi"])  # vegetation anomalies
    f["sm28_z3"] = zscore(wide(era5, "sm_0_28"), 3, cl["era5land"])  # soil moisture 0-28 cm
    f["sm100_z3"] = zscore(wide(era5, "sm_0_100"), 3, cl["era5land"])  # soil moisture 0-100 cm
    T = wide(era5, "t2m_max_c")  # maximum temperature
    f["tmax_z1"], f["tmax_z3"] = zscore(T, 1, cl["era5land"]), zscore(T, 3, cl["era5land"])  # heat anomalies
    for name in ("spi3", "ndvi_z3", "sm28_z3", "tmax_z3"):  # spatial lags
        f[f"nb_{name}"] = neighbour_mean(f[name], nb)  # neighbours' mean
    groups = {"chirps": [n for n in f if "precip" in n or "spi" in n],  # features per source (own lag each)
              "ndvi": [n for n in f if "ndvi" in n], "era5land": [n for n in f if "sm" in n or "tmax" in n]}
    return {src: pd.concat([long(f[n], n) for n in names], axis=1) for src, names in groups.items()}  # per source


def acled_features(acled: pd.DataFrame, nb) -> pd.DataFrame:  # F3 monthly panel
    """Event and fatality sums over 1/3/6 months, type sums over 3 months, neighbour means (3 months)."""
    f = {}  # name -> wide frame
    E, D = wide(acled, "ev_total"), wide(acled, "fatalities")  # events and fatalities
    for k in (1, 3, 6):  # windows
        f[f"ev_s{k}"] = E.rolling(k, min_periods=k).sum()  # events
        f[f"fat_s{k}"] = D.rolling(k, min_periods=k).sum()  # fatalities
    for t in ("battles", "vac", "explosions"):  # main violent event types
        f[f"{t}_s3"] = wide(acled, f"ev_{t}").rolling(3, min_periods=3).sum()  # 3-month sums
    f["nb_ev_s3"], f["nb_fat_s3"] = neighbour_mean(f["ev_s3"], nb), neighbour_mean(f["fat_s3"], nb)  # spatial lags
    return pd.concat([long(v, n) for n, v in f.items()], axis=1)  # (district, month) panel


def index_features(oni_txt: str, dmi_txt: str) -> dict[str, pd.DataFrame]:  # F2
    """ONI by end month of its 3-month season, and monthly DMI; national (same value for all districts)."""
    seasons = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]  # CPC order
    o = pd.read_csv(oni_txt, sep=r"\s+")  # columns SEAS, YR, TOTAL, ANOM
    centre = o["SEAS"].map({s: i + 1 for i, s in enumerate(seasons)})  # centre month (DJF -> January)
    end = [pd.Period(f"{y}-{c:02d}", "M") + 1 for y, c in zip(o["YR"], centre)]  # last month of the season
    oni = pd.DataFrame({"month": [str(e) for e in end], "oni": o["ANOM"].to_numpy()})  # ONI by end month
    if str(dmi_txt).endswith(".csv"):  # DMI computed from ERSSTv5 (somdisp.climate_indices), the source since 2026-12-09
        return {"oni": oni.set_index("month"), "dmi": pd.read_csv(dmi_txt).set_index("month")[["dmi"]]}  # two series
    rows = []  # DMI rows (legacy PSL HadISST text format, kept for comparison)
    for line in open(dmi_txt).read().splitlines()[1:]:  # skip the header line with the year range
        parts = line.split()  # year + 12 values
        if len(parts) != 13 or not parts[0].isdigit():  # footer lines
            break  # end of data
        for m, v in enumerate(parts[1:], start=1):  # months
            if float(v) > -999:  # -9999 = missing
                rows.append({"month": f"{parts[0]}-{m:02d}", "dmi": float(v)})  # keep value
    return {"oni": oni.set_index("month"), "dmi": pd.DataFrame(rows).set_index("month")}  # two national series


def price_features(prices: pd.DataFrame) -> pd.DataFrame:  # F4 prices, standardised with the past only
    """z of log price / terms of trade vs the district's own history up to the price month (>= 24 months)."""
    cols = ["cereal_usd", "water_usd", "goat_usd", "wage_usd", "tot_wage_cereal", "tot_goat_cereal"]  # items
    out = prices[["district", "month", "available_from", "imp_cereal_usd"]].copy()  # keys and flag
    for c in cols:  # each item
        w = np.log(wide(prices, c).where(lambda x: x > 0))  # log scale; non-positive -> missing
        mu = w.expanding(min_periods=24).mean()  # mean of the months up to and including this one
        sd = w.expanding(min_periods=24).std()  # standard deviation, same window
        out = out.merge(long((w - mu) / sd, f"{c.replace('_usd', '')}_z").reset_index(), on=["district", "month"],
                        how="left")  # standardised anomaly
    return out.rename(columns={"imp_cereal_usd": "price_imputed"})  # flag: regional median used


def fews_asof(fews: pd.DataFrame, origins: list[str], districts) -> pd.DataFrame:  # latest Outlook per origin
    """For every district and origin, the last FEWS NET Outlook with available_from <= origin."""
    keep = ["cs_max_phase", "cs_share_p3", "ml1_max_phase", "ml1_share_p3", "ml2_max_phase", "ml2_share_p3"]  # fields
    f = fews.assign(av=pd.PeriodIndex(fews["available_from"], freq="M"))  # availability as Period
    grid = pd.MultiIndex.from_product([sorted(districts), origins], names=["district", "origin"]).to_frame(index=False)
    grid["o"] = pd.PeriodIndex(grid["origin"], freq="M")  # origin as Period
    out = []  # per-district results
    for d, g in grid.groupby("district"):  # merge_asof per district
        r = f[f["district"] == d].sort_values("av")  # this district's reports
        m = pd.merge_asof(g.sort_values("o"), r[["av", "report_month"] + keep], left_on="o", right_on="av",
                          direction="backward")  # last report available at the origin
        out.append(m)  # collect
    o = pd.concat(out, ignore_index=True)  # all districts
    o["fews_age"] = [(a - pd.Period(r, "M")).n if isinstance(r, str) else np.nan
                     for a, r in zip(o["o"], o["report_month"])]  # months since the report
    return o.rename(columns={"report_month": "cut_fews"}).drop(columns=["o", "av"])  # keyed by district, origin


# --------------------------------------------------------------------------------------------------- matrix
def build_design_matrix(inputs: dict, origins: list[str]) -> pd.DataFrame:
    """Assemble all families for the given origins. `inputs` holds the predictor tables (see d3 script)."""
    cfg = load_config()  # lags and climatologies
    L = cfg["feature_lags"]  # cutoff lags per source
    panel = inputs["panel"]  # outcome panel
    districts = sorted(panel["district"].unique())  # 76 keys
    nb = neighbours(inputs["layer"])  # contiguity
    X = pd.MultiIndex.from_product([districts, origins], names=["district", "origin"]).to_frame(index=False)  # rows
    X = X.merge(panel.groupby("district")["in_S2"].first().reset_index(), on="district", how="left")  # S2 flag

    X = X.merge(outcome_features(panel, origins, L["outcome"], cfg["features_start_origin"]),
                on=["district", "origin"], how="left")  # outcome history
    for src, tab in climate_features(inputs["chirps"], inputs["era5land"], inputs["ndvi"], nb, cfg).items():  # F1
        X = X.merge(_shift_to_origin(tab, L[src], src), on=["district", "origin"], how="left")  # own lag per source
    X = X.merge(_shift_to_origin(acled_features(inputs["acled"], nb), L["acled"], "acled"),
                on=["district", "origin"], how="left")  # F3
    idx = index_features(inputs["oni_txt"], inputs["dmi_txt"])  # F2 national series
    for name, s in idx.items():  # ONI and DMI
        t = s.reset_index()  # month, value
        t["origin"] = (pd.PeriodIndex(t["month"], freq="M") + L[name]).astype(str)  # usable from month + lag
        t[f"cut_{name}"] = t["month"]  # cutoff month used
        X = X.merge(t.drop(columns="month"), on="origin", how="left")  # same for all districts
    pf = price_features(inputs["prices"]).drop(columns="month").rename(columns={"available_from": "origin"})  # F4
    pf["cut_prices"] = (pd.PeriodIndex(pf["origin"], freq="M") - 2).astype(str)  # price month used
    X = X.merge(pf, on=["district", "origin"], how="left")  # prices
    X = X.merge(fews_asof(inputs["fews"], origins, districts), on=["district", "origin"], how="left")  # FEWS NET
    st = inputs["static"]  # static covariates
    st = st.assign(log_pop=np.log(st["pop_2017"]), log_density=np.log(st["pop_density_2017"]))  # log scale
    X = X.merge(st[["district", "log_pop", "log_density", "lhz_share_pastoral", "lhz_share_agropastoral",
                    "lhz_share_riverine", "lhz_share_urban"]], on="district", how="left")  # static
    return X.sort_values(["district", "origin"]).reset_index(drop=True)  # tidy


CUTOFF_RULES = {"outcome": "outcome", "chirps": "chirps", "ndvi": "ndvi", "era5land": "era5land", "acled": "acled",
                "oni": "oni", "dmi": "dmi", "prices": 2}  # cut_<family> -> lag key (or fixed lag)


def check_no_leakage(X: pd.DataFrame) -> pd.DataFrame:  # one row per family: violations found
    """For every cut_<family> column: number of rows whose cutoff is later than origin - lag (must be 0).
    FEWS NET: the report month + 2 must be <= origin."""
    L = load_config()["feature_lags"]  # lags
    o = pd.PeriodIndex(X["origin"], freq="M")  # origins
    res = []  # results
    for fam, rule in {**CUTOFF_RULES, "fews": 2}.items():  # each family
        col = f"cut_{fam}"  # its cutoff column
        ok = X[col].notna()  # rows with information
        lag = rule if isinstance(rule, int) else L[rule]  # lag in months
        cut = pd.PeriodIndex(X.loc[ok, col], freq="M")  # cutoff months
        res.append({"family": fam, "rows": int(ok.sum()), "lag": lag,
                    "violations": int((cut > (o[ok.to_numpy()] - lag)).sum())})  # must be zero
    return pd.DataFrame(res)  # summary
