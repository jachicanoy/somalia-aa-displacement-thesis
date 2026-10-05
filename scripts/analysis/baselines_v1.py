"""
Reference models B0-B3 evaluated on V1 (development, rolling origin) — ADR-0003 (amendment 1).

Scope and safeguards
--------------------
* DEVELOPMENT only: origins 2020-01..2023-12 and only TARGET months <= 2023-12 (a 2024+ target
  belongs to V2, the confirmatory test, and is never evaluated here).
* Origin at the start of month t; outcome available up to the cutoff c = t - L (L = 2; --lag 3 for
  the sensitivity run). Horizon h -> target month t + h - 1 (h = 2 primary).
* District set S2 and ADR-0002 missing rule (missing targets are not evaluated).

Predictive distribution (amendment 1, 2026-10-05)
-------------------------------------------------
All models work on z = log1p(y) and share the same distributional layer:

    z_target ~ Student-t(df, loc = mu_model, scale = s_i * exp(g(vol)))

* mu_model: location from each reference model (below).
* scale: log|residual| ~ district effect + beta * log(recent volatility), fitted on the model's own
  OUT-OF-SAMPLE training residuals (amendment 2): B0-B2 locations are already past-only; for B3 each
  training residual comes from the B3 fit at that row's own cutoff (a genuine earlier forecast). Rows
  whose own cutoff has < 12 months of B3 training data use a leave-one-year-out cross-fitted residual
  inside the training window instead (no data after the origin's cutoff is ever used). Recent volatility = SD of month-to-month changes
  of z over the 12 months <= cutoff (past only).
* df: estimated by maximum likelihood on standardised training residuals (floored at 2.1).
The t median equals the location, so the median no longer collapses towards 0 as it did with a
global NB2 dispersion. Heavy tails and district/time-varying spread reflect the "routine flow +
shock-driven surges" process seen in the development diagnostic.

Reference models (locations)
----------------------------
B0 persistence         mu = z_last (last observed <= c)
B1 seasonal mean       mu = mean z of the target's calendar month, months <= c (fallback: B2)
B2 district mean       mu = mean z, months <= c
B3 linear model on z   district + target calendar month + z_last + mean z (3m) + mean z (12m); OLS
                       re-fitted at every origin and horizon on pairs whose target <= c.

Metrics (ADR-0003 + amendment 1)
--------------------------------
Hierarchical primaries (h = 2):  (1) MAE of z vs the predictive median; (2) Brier of the p90 spike.
Secondaries: Brier of surge onset (y > max(5 x median of the 6 months <= c, 100)); CRPS on z;
threshold-weighted CRPS on z above log1p(p90); 80% interval coverage; PIT; metrics by regime
(onset vs routine) and by year. CRPS is computed on the log scale because a log-t has no finite mean
on the original scale.
Skill vs B3 = 1 - score_model / score_B3, block bootstrap over districts and target years.

Run: python scripts/analysis/baselines_v1.py [--lag 2] [--boot 1000]
"""
from __future__ import annotations

import argparse
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
CFG = yaml.safe_load(open(ROOT / "config/config.yaml"))
PRED = CFG["prediction"]
ONSET = PRED["surge_onset"]
OUT = ROOT / "outputs/baselines_v1"
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(20261005)
DEV_END = pd.Period(CFG["outcome"]["development_period"][1], "M")
MODELS = ["B0", "B1", "B2", "B3"]
warnings.filterwarnings("ignore")


# ------------------------------------------------------------------ features (past only)
class Feats:
    """Pre-computes, for every cutoff month c, district features using months <= c only."""

    def __init__(self, Y: pd.DataFrame, start: pd.Period):
        self.Z = np.log1p(Y.loc[:, Y.columns >= start])
        self.Yr = Y.loc[:, Y.columns >= start]
        self.cache = {}

    def at(self, c: pd.Period) -> pd.DataFrame:
        if c in self.cache:
            return self.cache[c]
        Z = self.Z.loc[:, self.Z.columns <= c]
        Yh = self.Yr.loc[:, self.Yr.columns <= c]
        dmean = Z.mean(axis=1)
        f = pd.DataFrame({
            "z_last": Z.ffill(axis=1).iloc[:, -1],
            "z_m3": Z.iloc[:, -3:].mean(axis=1),
            "z_m12": Z.iloc[:, -12:].mean(axis=1),
            "z_dmean": dmean,
            "vol": Z.iloc[:, -13:].diff(axis=1).std(axis=1),
            "med6": Yh.iloc[:, -6:].median(axis=1),
        })
        for k in range(1, 13):
            cols = [x for x in Z.columns if x.month == k]
            f[f"seas{k}"] = Z[cols].mean(axis=1) if cols else np.nan
        f = f.apply(lambda s: s.fillna(dmean) if s.name != "vol" else s)
        f["vol"] = f["vol"].fillna(f["vol"].median()).clip(lower=0.05)
        self.cache[c] = f
        return f


def pairs(F: Feats, Y: pd.DataFrame, targets, h: int, lag: int) -> pd.DataFrame:
    """One row per (district, target month) with features at that target's own cutoff."""
    rows = []
    for m in targets:
        c = m - (h - 1) - lag
        f = F.at(c).copy()
        f["seas"] = f[f"seas{m.month}"].fillna(f["z_dmean"])
        f["cal"] = m.month
        f["target"] = m
        f["y"] = Y[m] if m in Y.columns else np.nan
        rows.append(f.reset_index())
    d = pd.concat(rows, ignore_index=True)
    d["z"] = np.log1p(d["y"])
    return d


def b3_X(d, districts):
    D = pd.get_dummies(pd.Categorical(d["district"], categories=districts), drop_first=True)
    C = pd.get_dummies(pd.Categorical(d["cal"], categories=range(1, 13)), drop_first=True)
    base = d[["z_last", "z_m3", "z_m12"]].reset_index(drop=True)
    return np.column_stack([np.ones(len(d)), base.values, D.values, C.values]).astype(float)


def b3_fit(rows, districts):
    beta, *_ = np.linalg.lstsq(b3_X(rows, districts), rows["z"].values, rcond=None)
    return beta


def locations(tr, te, districts, allp, cache, h, lag, start):
    """Locations for B0-B3. B3 training locations are out-of-sample (see docstring)."""
    for d in (tr, te):
        d["B0"], d["B1"], d["B2"] = d["z_last"], d["seas"], d["z_dmean"]
    te["B3"] = b3_X(te, districts) @ b3_fit(tr, districts)
    # out-of-sample B3 locations for training rows
    tr["B3"] = np.nan
    tr["own_cut"] = tr["target"] - (h - 1) - lag
    for c, idx in tr.groupby("own_cut").groups.items():
        if (c - (start + 12)).n + 1 < 12:           # < 12 months of training targets at that cutoff
            continue
        if c not in cache:
            fit_rows = allp[(allp["target"] <= c) & (allp["target"] >= start + 12)]
            cache[c] = b3_fit(fit_rows, districts)
        tr.loc[idx, "B3"] = b3_X(tr.loc[idx], districts) @ cache[c]
    miss = tr["B3"].isna()
    if miss.any():                                # leave-one-year-out inside the training window
        yr = tr["target"].apply(lambda m: m.year)
        for y_ in yr[miss].unique():
            fit = b3_fit(tr[yr != y_], districts)
            sel = miss & (yr == y_)
            tr.loc[sel, "B3"] = b3_X(tr.loc[sel], districts) @ fit
    tr["b3_resid_source"] = np.where(miss, "loyo_crossfit", "earlier_forecast")


def scale_layer(tr: pd.DataFrame, te: pd.DataFrame, model: str, districts):
    """Fit log|r| ~ district + beta*log(vol); then df by ML on standardised residuals."""
    r = tr["z"].values - tr[model].values

    def X(d):
        D = pd.get_dummies(pd.Categorical(d["district"], categories=districts), drop_first=True)
        return np.column_stack([np.ones(len(d)), np.log(d["vol"].values), D.values]).astype(float)

    la = np.log(np.abs(r) + 0.05)
    b, *_ = np.linalg.lstsq(X(tr), la, rcond=None)
    s_tr, s_te = np.exp(X(tr) @ b), np.exp(X(te) @ b)
    u = r / s_tr
    df, _, sc = stats.t.fit(u, floc=0)
    df = max(df, 2.1)
    return df, s_te * sc


# ------------------------------------------------------------------ scoring
def crps_samples(x, obs, w_thr=None):
    """Sample CRPS (or threshold-weighted CRPS with chaining v(x)=max(x,thr)) per column."""
    if w_thr is not None:
        x, obs = np.maximum(x, w_thr), np.maximum(obs, w_thr)
    half = x.shape[0] // 2
    return np.abs(x - obs).mean(0) - 0.5 * np.abs(x[:half] - x[half:2 * half]).mean(0)


def score(te, model, df, scale, thr_spike):
    mu, z = te[model].values, te["z"].values
    dist = stats.t(df, loc=mu, scale=scale)
    z_on = np.log1p(np.maximum(ONSET["factor"] * te["med6"].values, ONSET["min_people"]))
    z_sp = np.log1p(thr_spike)
    draws = dist.rvs(size=(1000, len(te)), random_state=RNG)
    onset = (te["y"].values > np.expm1(z_on)).astype(float)
    spike = (te["y"].values > thr_spike).astype(float)
    p_sp, p_on = dist.sf(z_sp), dist.sf(z_on)
    return pd.DataFrame({
        "district": te["district"].values, "target": te["target"].astype(str).values,
        "y": te["y"].values, "z": z, "mu": mu, "scale": scale, "df": df,
        "abs_log": np.abs(z - mu),
        "brier_spike": (p_sp - spike) ** 2, "spike": spike, "p_spike": p_sp,
        "brier_onset": (p_on - onset) ** 2, "onset": onset, "p_onset": p_on,
        "crps_log": crps_samples(draws, z),
        "twcrps_log": crps_samples(draws, z, w_thr=z_sp),
        "cover80": ((z >= dist.ppf(0.1)) & (z <= dist.ppf(0.9))).astype(float),
        "pit": dist.cdf(z),
    })


def boot_skill(res, model, metric, B, ref="B3"):
    piv = res.pivot_table(index=["district", "target"], columns="model", values=metric).dropna()
    keys = piv.reset_index()
    keys["year"] = keys["target"].str[:4]
    by = {k: g.index.values for k, g in keys.groupby(["district", "year"])}
    dists, years = keys["district"].unique(), keys["year"].unique()
    est = 1 - piv[model].mean() / piv[ref].mean()
    vals = []
    for _ in range(B):
        idx = [by.get((d, y)) for d in RNG.choice(dists, len(dists)) for y in RNG.choice(years, len(years))]
        idx = np.concatenate([i for i in idx if i is not None])
        s = piv.iloc[idx]
        vals.append(1 - s[model].mean() / s[ref].mean())
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return round(est, 3), round(lo, 3), round(hi, 3)


# ------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lag", type=int, default=PRED["outcome_publication_lag_months"])
    ap.add_argument("--boot", type=int, default=1000)
    a = ap.parse_args()

    p = pd.read_csv(ROOT / "data/processed/outcome_panel.csv")
    p = p[p["in_S2"]]
    p["m"] = pd.PeriodIndex(p["month"], freq="M")
    Y = p.pivot(index="district", columns="m", values="y").sort_index(axis=1)
    districts = list(Y.index)
    thr = p.groupby("district")["spike_threshold"].first()
    start = pd.Period(PRED["validation"]["V1_development"]["train_start"], "M")
    o0, o1 = [pd.Period(x, "M") for x in PRED["validation"]["V1_development"]["origins"]]
    horizons = sorted({PRED["primary_horizon"], *PRED["secondary_horizons"]})
    F = Feats(Y, start)

    recs, src = [], []
    for h in horizons:
        all_t = [m for m in Y.columns if start + 12 <= m <= DEV_END]
        allp = pairs(F, Y, all_t, h, a.lag).dropna(subset=["z"])
        cache = {}
        for origin in pd.period_range(o0, o1, freq="M"):
            target = origin + (h - 1)
            if target > DEV_END:                      # never evaluate on V2
                continue
            cut = origin - a.lag
            tr_targets = [m for m in Y.columns if start + 12 <= m <= cut]
            tr = allp[allp["target"].isin(tr_targets)].copy()
            te = pairs(F, Y, [target], h, a.lag).dropna(subset=["z"])
            locations(tr, te, districts, allp, cache, h, a.lag, start)
            src.append({"h": h, "origin": str(origin),
                        "share_earlier_forecast": (tr["b3_resid_source"] == "earlier_forecast").mean()})
            for mdl in MODELS:
                df, sc = scale_layer(tr, te, mdl, districts)
                s = score(te, mdl, df, sc, thr.reindex(te["district"]).values)
                s["model"], s["h"], s["origin"] = mdl, h, str(origin)
                recs.append(s)
        print(f"h={h} done")
    res = pd.concat(recs, ignore_index=True)
    res.to_csv(OUT / f"v1_predictions_lag{a.lag}.csv", index=False)

    agg = dict(n=("y", "size"), mae_log=("abs_log", "mean"), brier_spike=("brier_spike", "mean"),
               brier_onset=("brier_onset", "mean"), crps_log=("crps_log", "mean"),
               twcrps_log=("twcrps_log", "mean"), cover80=("cover80", "mean"), df=("df", "median"))
    summ = res.groupby(["h", "model"]).agg(**agg).reset_index()
    regime = (res.assign(regime=np.where(res["onset"] == 1, "onset", "routine"))
                 .groupby(["h", "model", "regime"]).agg(n=("y", "size"), mae_log=("abs_log", "mean"),
                                                          brier_onset=("brier_onset", "mean")).reset_index())
    year = (res.assign(year=res["target"].str[:4]).groupby(["h", "model", "year"])
               .agg(mae_log=("abs_log", "mean"), brier_spike=("brier_spike", "mean")).reset_index())
    pit = (res.assign(bin=pd.cut(res["pit"], np.linspace(0, 1, 11), include_lowest=True))
              .groupby(["h", "model", "bin"]).size().rename("n").reset_index())
    rows = []
    for h in horizons:
        d = res[res["h"] == h]
        for mdl in ["B0", "B1", "B2"]:
            for metric in ["abs_log", "brier_spike", "brier_onset", "crps_log", "twcrps_log"]:
                e, lo, hi = boot_skill(d, mdl, metric, a.boot)
                rows.append({"h": h, "model": mdl, "metric": metric, "skill_vs_B3": e,
                             "ci95_lo": lo, "ci95_hi": hi})
    skill = pd.DataFrame(rows)
    # calibration acceptance criterion (fixed before this run): h = primary, cover80 in [0.75, 0.85]
    # and no PIT decile above 0.15
    hp = PRED["primary_horizon"]
    pitw = pit[pit["h"] == hp].pivot(index="bin", columns="model", values="n")
    pitw = pitw / pitw.sum()
    cal = pd.DataFrame({
        "cover80": summ[summ["h"] == hp].set_index("model")["cover80"],
        "max_pit_decile": pitw.max(),
    })
    cal["cover_ok"] = cal["cover80"].between(0.75, 0.85)
    cal["pit_ok"] = cal["max_pit_decile"] <= 0.15
    cal["calibrated"] = cal["cover_ok"] & cal["pit_ok"]
    tag = f"lag{a.lag}"
    summ.round(4).to_csv(OUT / f"v1_summary_{tag}.csv", index=False)
    regime.round(4).to_csv(OUT / f"v1_by_regime_{tag}.csv", index=False)
    year.round(4).to_csv(OUT / f"v1_by_year_{tag}.csv", index=False)
    pit.to_csv(OUT / f"v1_pit_{tag}.csv", index=False)
    skill.to_csv(OUT / f"v1_skill_vs_B3_{tag}.csv", index=False)
    cal.round(3).to_csv(OUT / f"v1_calibration_check_{tag}.csv")
    pd.DataFrame(src).to_csv(OUT / f"v1_b3_residual_source_{tag}.csv", index=False)
    print(cal.round(3).to_string())
    print(summ.round(3).to_string(index=False))
    print(regime[regime["h"] == 2].round(3).to_string(index=False))
    print(skill[skill["h"] == 2].to_string(index=False))


if __name__ == "__main__":
    main()
