from pathlib import Path

import matplotlib
matplotlib.use("Agg")            
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "output"

Y, X, W = "log_sell_rev", "log_markup", "cogs"
FES = ["year", "ind"]
N_BINS = 20


def residualize(df, cols, fes, w, tol=1e-10, max_iter=1000):
    out = df[cols].astype(float).copy()
    for _ in range(max_iter):
        old = out.copy()
        for fe in fes:
            group_sum = out.mul(w, axis=0).groupby(df[fe]).transform("sum")
            group_w = w.groupby(df[fe]).transform("sum")
            out = out - group_sum.div(group_w, axis=0)
        if (out - old).abs().to_numpy().max() < tol:
            break
    return out


def wmean(v, w):
    return np.sum(v * w) / np.sum(w)


df = pd.read_pickle(CLEAN / "sample.pkl")
w = df[W] / df[W].mean()          

res = residualize(df, [Y, X], FES, w)
y_adj = res[Y] + wmean(df[Y], w)
x_adj = res[X] + wmean(df[X], w)

order = np.argsort(x_adj.to_numpy())
cum_w = np.cumsum(w.to_numpy()[order]) / w.sum()
bin_id = np.empty(len(df), dtype=int)
bin_id[order] = np.minimum((cum_w * N_BINS).astype(int), N_BINS - 1)

tmp = pd.DataFrame({"bin": bin_id, "x": x_adj * w, "y": y_adj * w, "w": w})
g = tmp.groupby("bin").sum()
bins = pd.DataFrame({"x": g["x"] / g["w"], "y": g["y"] / g["w"], "obs": tmp.groupby("bin").size()})
bins.to_csv(OUT / "figure1_bins.csv")

slope = np.sum(w * res[X] * res[Y]) / np.sum(w * res[X] ** 2)
intercept = wmean(y_adj, w) - slope * wmean(x_adj, w)
print(f"Slope of fitted line: {slope:.3f}  (should equal Table A1, column 4)")

# Plot
fig, ax = plt.subplots(figsize=(6, 4.2))
ax.scatter(bins["x"], bins["y"], color="#1f4e79", s=30, zorder=3)
xs = np.linspace(bins["x"].min(), bins["x"].max(), 100)
ax.plot(xs, intercept + slope * xs, color="#c00000", lw=1.5,
        label=f"slope = {slope:.2f}")
ax.set_xlabel("Log markup")
ax.set_ylabel("Log selling expenses / revenue")
ax.set_title("Demand investment vs. markup: Chinese listed firms")
ax.legend(frameon=False)
ax.grid(alpha=0.3)
fig.text(0.01, 0.01, "Binscatter, 20 bins. Adjusted for industry and year fixed "
         "effects; COGS-weighted. Data: CSMAR, 2007–2025.", fontsize=7, color="0.4")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "figure1_china.png", dpi=200)
print("Saved output/figure1_china.png and output/figure1_bins.csv")