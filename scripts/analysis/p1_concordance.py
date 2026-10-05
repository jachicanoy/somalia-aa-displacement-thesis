"""P1 - Step B: concordance between UNHCR PRMN/PSMN and IOM DTM-ETT (arrival side).

Implements the protocol fixed in docs/articulos/P1_plan_articulo_medicion.md, section 4.3-4.5.
Descriptive measurement analysis: no predictive or causal claims.

Unit of comparison: ARRIVAL district x calendar month, with harmonised district keys
(Step A, p1_build_panels.py). Two comparison periods = two DTM instruments:
  * 'ett_national' : DTM ETT national (Oct-2023 ..), restricted to months both sources cover
  * 'ett_bay'      : DTM ETT Bay, ETT tool only (Sep-2022 .. May-2023)

Cell sets
  * PRIMARY      = district-months with a record in BOTH sources (no zero is ever imputed).
  * SENSITIVITY  = union of cells with a record in EITHER source, missing filled with 0,
                   restricted to districts ever assessed by that DTM instrument and to months
                   in which that instrument operated. Absences are ambiguous in both sources
                   (no zeros recorded), so this set bounds disagreement from above.

Metrics (per period; log scale = log1p(count))
  magnitude : Spearman rho, Pearson r (log), Lin concordance correlation (log),
              Bland-Altman on d = log1p(prmn) - log1p(dtm): mean bias, SD, 95% limits,
              ratio of totals.
  peaks     : per district with >= 10 overlapping months, a month is a 'peak' if it is in
              the district's top decile (plan) - sensitivity: top quartile. Cohen's kappa
              pooled over cells; share of PRMN peaks that are also DTM peaks.
  timing    : per district with >= 10 pairs, Pearson r of log series with DTM shifted by
              lag -2..+2 months (pairs present in both); median over districts.
  heterogeneity : Spearman per district (n >= 8), and by reason group (inner join on reason).

Outputs: outputs/p1/  (CSV tables + PNG figures). Seed not needed (deterministic).
Run: python scripts/analysis/p1_concordance.py   (after p1_build_panels.py)
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
INT = ROOT / "data" / "interim" / "p1"
OUT = ROOT / "outputs" / "p1"
OUT.mkdir(parents=True, exist_ok=True)

GREY, ACCENT, INK, INK2 = "#8C8C8C", "#2F6DB5", "#222222", "#666666"


# --------------------------------------------------------------------------- data
def load() -> dict[str, pd.DataFrame]:
    prmn = pd.read_csv(INT / "prmn_arrivals_district_month.csv")
    nat = pd.read_csv(INT / "ett_national_district_month.csv")
    bay = pd.read_csv(INT / "ett_bay_district_month.csv")
    p_tot = prmn.groupby(["district", "month"], as_index=False)["individuals"].sum()
    n_tot = nat.groupby(["district", "month"], as_index=False)["arrivals"].sum()
    return {"prmn": p_tot, "prmn_reason": prmn, "ett_national": n_tot,
            "ett_national_reason": nat, "ett_bay": bay}


def pair(prmn: pd.DataFrame, dtm: pd.DataFrame, sensitivity: bool = False) -> pd.DataFrame:
    """Join PRMN and one DTM instrument on district-month within their common months."""
    months = sorted(set(prmn["month"]) & set(dtm["month"]))
    lo, hi = min(dtm["month"]), max(dtm["month"])
    months = [m for m in months if lo <= m <= hi]
    p = prmn[prmn["month"].isin(months)].rename(columns={"individuals": "prmn"})
    d = dtm[dtm["month"].isin(months)].rename(columns={"arrivals": "dtm"})
    if not sensitivity:
        return p.merge(d, on=["district", "month"], how="inner")
    dist = set(dtm["district"])
    m = p[p["district"].isin(dist)].merge(d, on=["district", "month"], how="outer")
    return m.fillna({"prmn": 0, "dtm": 0})


# ------------------------------------------------------------------------ metrics
def spearman(a: pd.Series, b: pd.Series) -> float:
    """Spearman rho = Pearson correlation of average ranks (no scipy dependency)."""
    return a.rank().corr(b.rank())


def lin_ccc(x: np.ndarray, y: np.ndarray) -> float:
    """Lin's concordance correlation coefficient."""
    mx, my = x.mean(), y.mean()
    cov = ((x - mx) * (y - my)).mean()
    return 2 * cov / (x.var() + y.var() + (mx - my) ** 2)


def kappa(a: np.ndarray, b: np.ndarray) -> float:
    """Cohen's kappa for two binary vectors."""
    po = (a == b).mean()
    pa, pb = a.mean(), b.mean()
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan


def magnitude(df: pd.DataFrame) -> dict:
    lx, ly = np.log1p(df["prmn"].to_numpy()), np.log1p(df["dtm"].to_numpy())
    d = lx - ly
    return {
        "n_cells": len(df), "n_districts": df["district"].nunique(), "n_months": df["month"].nunique(),
        "spearman": spearman(df["prmn"], df["dtm"]),
        "pearson_log": np.corrcoef(lx, ly)[0, 1],
        "lin_ccc_log": lin_ccc(lx, ly),
        "ba_mean_log_ratio": d.mean(), "ba_sd": d.std(ddof=1),
        "ba_loa_low": d.mean() - 1.96 * d.std(ddof=1), "ba_loa_high": d.mean() + 1.96 * d.std(ddof=1),
        "ratio_totals_prmn_over_dtm": df["prmn"].sum() / df["dtm"].sum(),
    }


def peaks(df: pd.DataFrame, q: float) -> dict:
    """Peak-month agreement (top 1-q fraction within each district)."""
    rows = []
    for dist, g in df.groupby("district"):
        if len(g) < 10:
            continue
        rows.append(pd.DataFrame({
            "a": (g["prmn"] >= g["prmn"].quantile(q)).astype(int).to_numpy(),
            "b": (g["dtm"] >= g["dtm"].quantile(q)).astype(int).to_numpy()}))
    if not rows:
        return {"peak_q": q, "n_districts": 0}
    r = pd.concat(rows)
    return {"peak_q": q, "n_districts": len(rows), "n_cells": len(r), "kappa": kappa(r["a"].to_numpy(), r["b"].to_numpy()),
            "share_prmn_peaks_also_dtm_peaks": (r.loc[r.a == 1, "b"] == 1).mean(),
            "share_dtm_peaks_also_prmn_peaks": (r.loc[r.b == 1, "a"] == 1).mean()}


def timing(df: pd.DataFrame) -> pd.DataFrame:
    """Median cross-correlation (log) by lag; positive lag = DTM shifted later."""
    out = []
    for lag in range(-2, 3):
        rs = []
        for dist, g in df.groupby("district"):
            s = g.set_index(pd.PeriodIndex(g["month"], freq="M")).sort_index()
            dtm_shift = s["dtm"].copy()
            dtm_shift.index = dtm_shift.index + lag
            j = pd.concat([np.log1p(s["prmn"]), np.log1p(dtm_shift)], axis=1, join="inner").dropna()
            if len(j) >= 10:
                rs.append(j.corr().iloc[0, 1])
        out.append({"lag_months": lag, "n_districts": len(rs), "median_r": np.nanmedian(rs) if rs else np.nan})
    return pd.DataFrame(out)


def by_district(df: pd.DataFrame) -> pd.DataFrame:
    rows = [{"district": k, "n": len(g), "spearman": spearman(g["prmn"], g["dtm"]),
             "ratio_totals": g["prmn"].sum() / g["dtm"].sum()}
            for k, g in df.groupby("district") if len(g) >= 8]
    return pd.DataFrame(rows).sort_values("spearman")


def by_reason(prmn_r: pd.DataFrame, dtm_r: pd.DataFrame) -> pd.DataFrame:
    p = prmn_r.rename(columns={"individuals": "prmn"})
    d = dtm_r.rename(columns={"arrivals": "dtm"})
    m = p.merge(d, on=["district", "month", "reason_grp"], how="inner")
    return pd.DataFrame([{"reason_grp": k, "n_cells": len(g), "spearman": spearman(g["prmn"], g["dtm"]),
                          "ratio_totals": g["prmn"].sum() / g["dtm"].sum()} for k, g in m.groupby("reason_grp")])


# ------------------------------------------------------------------------ figures
def fig_scatter(pairs: dict[str, pd.DataFrame]) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharex=True, sharey=True)
    for ax, (name, df) in zip(axes, pairs.items()):
        lx, ly = np.log10(df["dtm"] + 1), np.log10(df["prmn"] + 1)
        ax.scatter(lx, ly, s=14, color=ACCENT, alpha=0.55, linewidths=0)
        lim = [0, max(lx.max(), ly.max()) * 1.05]
        ax.plot(lim, lim, color=GREY, lw=1, ls="--")
        ax.text(lim[1] * 0.98, lim[1] * 0.93, "1:1", color=INK2, fontsize=8, ha="right")
        rho = spearman(df["prmn"], df["dtm"])
        ax.set_title(f"{'DTM ETT national (2023-26)' if name == 'ett_national' else 'DTM ETT Bay (2022-23)'}\n"
                     f"n = {len(df)} district-months, Spearman = {rho:.2f}", fontsize=9, color=INK)
        ax.set_xlabel("DTM arrivals per district-month (log10 + 1)", fontsize=8, color=INK2)
        ax.grid(alpha=0.25, lw=0.5)
    axes[0].set_ylabel("PRMN/PSMN arrivals (log10 + 1)", fontsize=8, color=INK2)
    fig.suptitle("Arrivals recorded by two instruments for the same district and month", fontsize=10, color=INK)
    fig.tight_layout()
    fig.savefig(OUT / "fig_p1_scatter.png", dpi=200)
    plt.close(fig)


def fig_bland_altman(pairs: dict[str, pd.DataFrame]) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, (name, df) in zip(axes, pairs.items()):
        lx, ly = np.log1p(df["prmn"]), np.log1p(df["dtm"])
        mean, diff = (lx + ly) / 2, lx - ly
        m, sd = diff.mean(), diff.std(ddof=1)
        ax.scatter(mean, diff, s=12, color=ACCENT, alpha=0.5, linewidths=0)
        for v, lab in [(m, f"bias {m:+.2f}"), (m + 1.96 * sd, f"+1.96 SD {m + 1.96 * sd:+.2f}"),
                       (m - 1.96 * sd, f"-1.96 SD {m - 1.96 * sd:+.2f}")]:
            ax.axhline(v, color=GREY, lw=1, ls="-" if lab.startswith("bias") else ":")
            ax.text(mean.max(), v, lab, fontsize=7, color=INK2, ha="right", va="bottom")
        ax.axhline(0, color=INK, lw=0.6)
        ax.set_title("DTM ETT national" if name == "ett_national" else "DTM ETT Bay", fontsize=9, color=INK)
        ax.set_xlabel("mean of log(1+count)", fontsize=8, color=INK2)
        ax.grid(alpha=0.25, lw=0.5)
    axes[0].set_ylabel("log(1+PRMN) - log(1+DTM)", fontsize=8, color=INK2)
    fig.tight_layout()
    fig.savefig(OUT / "fig_p1_bland_altman.png", dpi=200)
    plt.close(fig)


def fig_by_district(t: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(6.5, 0.28 * len(t) + 1.2))
    y = np.arange(len(t))
    ax.hlines(y, 0, t["spearman"], color=GREY, lw=1)
    ax.scatter(t["spearman"], y, color=ACCENT, s=22, zorder=3)
    ax.axvline(0, color=INK, lw=0.6)
    ax.set_yticks(y, [f"{d} (n={n})" for d, n in zip(t["district"], t["n"])], fontsize=7)
    ax.set_xlabel("Spearman rho, PRMN vs DTM ETT national (district-months)", fontsize=8, color=INK2)
    ax.set_xlim(-1, 1)
    ax.set_title("Agreement differs widely between districts", fontsize=9, color=INK)
    ax.grid(axis="x", alpha=0.25, lw=0.5)
    fig.tight_layout()
    fig.savefig(OUT / "fig_p1_by_district.png", dpi=200)
    plt.close(fig)


# --------------------------------------------------------------------------- main
def main() -> None:
    d = load()
    results, pairs = [], {}
    for name in ["ett_national", "ett_bay"]:
        prim = pair(d["prmn"], d[name])
        sens = pair(d["prmn"], d[name], sensitivity=True)
        pairs[name] = prim
        prim.to_csv(OUT / f"pairs_{name}_primary.csv", index=False)
        for set_name, df in [("primary", prim), ("sensitivity_zero_fill", sens)]:
            r = {"comparison": name, "cell_set": set_name, **magnitude(df)}
            results.append(r)
        for q in (0.9, 0.75):
            pk = peaks(prim, q)
            pd.DataFrame([{"comparison": name, **pk}]).to_csv(OUT / f"peaks_{name}_q{int(q*100)}.csv", index=False)
        timing(prim).assign(comparison=name).to_csv(OUT / f"timing_{name}.csv", index=False)

    res = pd.DataFrame(results)
    res.to_csv(OUT / "concordance_summary.csv", index=False)
    bd = by_district(pairs["ett_national"])
    bd.to_csv(OUT / "by_district_ett_national.csv", index=False)
    br = by_reason(d["prmn_reason"], d["ett_national_reason"])
    br.to_csv(OUT / "by_reason_ett_national.csv", index=False)

    pd.set_option("display.width", 200)
    print(res.round(3).to_string(index=False))
    for name in ["ett_national", "ett_bay"]:
        for q in (90, 75):
            print(pd.read_csv(OUT / f"peaks_{name}_q{q}.csv").round(3).to_string(index=False))
        print(pd.read_csv(OUT / f"timing_{name}.csv").round(3).to_string(index=False))
    print(bd.round(2).to_string(index=False))
    print(br.round(3).to_string(index=False))

    fig_scatter(pairs)
    fig_bland_altman(pairs)
    fig_by_district(bd)


if __name__ == "__main__":
    main()
