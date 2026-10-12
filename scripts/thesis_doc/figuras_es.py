"""Figuras en español para el documento de tesis (a partir de salidas ya calculadas)."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
U="/mnt/user-data/uploads/ULoyola_PhD_Thesis/outputs"; F="/home/claude/tesisdoc/fig"
G, A, INK = "#9aa0a6", "#2a6fdb", "#333333"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#888", "axes.labelcolor": INK})
def es(x): return f"{x:.2f}".replace(".", ",")

# 1. Dispersión PRMN/PSMN frente a DTM
fig, axs = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
for ax, f, t in [(axs[0], "pairs_ett_national_primary.csv", "ETT nacional (2023–2026)"),
                 (axs[1], "pairs_ett_bay_primary.csv", "ETT Bay (2022–2023)")]:
    d = pd.read_csv(f"{U}/p1/{f}")
    x, y = np.log10(d["dtm"] + 1), np.log10(d["prmn"] + 1)
    rho = d["dtm"].rank().corr(d["prmn"].rank())
    ax.scatter(x, y, s=12, color=A, alpha=0.55, linewidths=0)
    m = max(x.max(), y.max()) + 0.3
    ax.plot([0, m], [0, m], ls="--", color=G, lw=1); ax.text(m - 0.6, m - 0.15, "1:1", color=G)
    ax.set_title(f"{t}\nn = {len(d)} distrito-mes; Spearman = {es(rho)}", fontsize=9)
    ax.set_xlabel("Llegadas DTM por distrito y mes (log10 + 1)")
    ax.spines[["top", "right"]].set_visible(False); ax.grid(color="#eee")
axs[0].set_ylabel("Llegadas PRMN/PSMN (log10 + 1)")
fig.tight_layout(); fig.savefig(f"{F}/fig2_concordancia.png", dpi=200); plt.close(fig)

# 2. Concordancia por distrito
b = pd.read_csv(f"{U}/p1/by_district_ett_national.csv")
rc = [c for c in b.columns if "spearman" in c.lower() or c.lower() in ("rho",)][0]
nc = [c for c in b.columns if c.lower().startswith("n")][0]
b = b.sort_values(rc)
fig, ax = plt.subplots(figsize=(6.5, 5.5))
yy = np.arange(len(b))
ax.hlines(yy, 0, b[rc], color=G, lw=1.2); ax.plot(b[rc], yy, "o", color=A, ms=5)
ax.set_yticks(yy); ax.set_yticklabels([f"{d.capitalize()} (n = {n})" for d, n in zip(b["district"], b[nc])], fontsize=8)
ax.axvline(0, color="#555", lw=0.8); ax.set_xlim(-1, 1)
ax.set_xlabel("Spearman, PRMN/PSMN frente a ETT nacional (distrito-mes)")
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#eee")
fig.tight_layout(); fig.savefig(f"{F}/fig3_concordancia_distrito.png", dpi=200); plt.close(fig)

# 3. Cobertura de observación
s = pd.read_csv(f"{U}/adr0002/monthly_coverage_summary.csv")
x = pd.PeriodIndex(s["month"], freq="M").to_timestamp()
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.axvspan(pd.Timestamp("2018-01-01"), pd.Timestamp("2023-12-31"), color="#f2f4f7", zorder=0)
ax.text(pd.Timestamp("2018-03-01"), 22, "Desarrollo (2018–2023)", color="#666", fontsize=8)
ax.text(pd.Timestamp("2024-02-01"), 22, "Prueba (2024–2026)", color="#666", fontsize=8)
ax.plot(x, s["arrival_active_same"], color=G, lw=1.5, label="Distritos de llegada con al menos un registro")
ax.plot(x, s["origins_with_record"], color=A, lw=2, label="Distritos de origen con al menos un registro")
ax.set_ylabel("Distritos por mes"); ax.set_ylim(18, 78)
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#eee")
ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
fig.tight_layout(); fig.savefig(f"{F}/fig1_cobertura.png", dpi=200); plt.close(fig)

# 4. Referencias por régimen
r = pd.read_csv("/home/claude/thesis/outputs/baselines_v1/v1_by_regime_lag2.csv"); r = r[r.h == 2]
lab = {"B0": "B0 Persistencia", "B1": "B1 Media estacional", "B2": "B2 Media del distrito", "B3": "B3 Lineal con historial"}
models = ["B0", "B1", "B2", "B3"]; yy = np.arange(4)
fig, ax = plt.subplots(figsize=(8, 3.8))
for reg, col, off, name in [("routine", G, -0.18, "Meses sin inicio de pico (n = 2.043)"),
                            ("onset", A, 0.18, "Meses con inicio de pico (n = 373)")]:
    v = r[r.regime == reg].set_index("model").loc[models, "mae_log"]
    ax.barh(yy + off, v, height=0.34, color=col, label=name)
    for a_, b_ in zip(yy + off, v): ax.text(b_ + 0.03, a_, es(b_), va="center", fontsize=8, color=INK)
ax.set_yticks(yy); ax.set_yticklabels([lab[m] for m in models]); ax.invert_yaxis(); ax.set_xlim(0, 3.5)
ax.set_xlabel("Error absoluto medio en escala log1p, horizonte h = 2")
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#eee"); ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2)
fig.tight_layout(); fig.savefig(f"{F}/fig4_referencias_regimen.png", dpi=200); plt.close(fig)
print("ok")
