from pathlib import Path

import pandas as pd
import pyfixest as pf

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "output"

Y, X, W = "log_sell_rev", "log_markup", "cogs"

df = pd.read_pickle(CLEAN / "sample.pkl")
df["ind_year"] = df["ind"] + "_" + df["year"].astype(str)


def winsorize(s, lo=0.01, hi=0.99):
    return s.clip(s.quantile(lo), s.quantile(hi))


df_w = df.copy()
df_w[Y] = winsorize(df_w[Y])
df_w[X] = winsorize(df_w[X])

CHECKS = {
    "Baseline (column 4)":                 (df, "year + ind", "ind"),
    "2007-2019 (before revenue standard)": (df[df["year"] <= 2019], "year + ind", "ind"),
    "2010-2020 (paper's period)":          (df[df["year"].between(2010, 2020)], "year + ind", "ind"),
    "Winsorized 1% / 99%":                 (df_w, "year + ind", "ind"),
    "Industry x year FE":                  (df, "ind_year", "ind"),
    "Cluster by firm":                     (df, "year + ind", "Stkcd"),
}


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


rows = []
for name, (data, fe, cl) in CHECKS.items():
    fit = pf.feols(f"{Y} ~ {X} | {fe}", data=data, weights=W, vcov={"CRV1": cl})
    t = fit.tidy().loc[X]
    rows.append({"check": name, "coef": t["Estimate"], "se": t["Std. Error"], "p": t["Pr(>|t|)"], "N": int(fit._N), "clusters": data[cl].nunique()})
    print(f"{name:<38s} coef = {t['Estimate']:.3f}{stars(t['Pr(>|t|)']):<3s} " f"se = {t['Std. Error']:.3f}   N = {int(fit._N):,}   clusters = {data[cl].nunique():,}")

res = pd.DataFrame(rows).set_index("check")
res.to_csv(OUT / "table_a1_robustness.csv")

lines = ["| Specification | Coef. | SE | Observations | Clusters |", "|---|---|---|---|---|"]
for r in res.itertuples():
    lines.append(f"| {r.Index} | {r.coef:.3f}{stars(r.p)} | ({r.se:.3f}) | {r.N:,} | {r.clusters:,} |")
note = ("\n\nAll regressions: ln(selling expenses / revenue) on ln(revenue / COGS), "
        "weighted by COGS, with year and industry fixed effects unless stated "
        "otherwise. Standard errors clustered by industry unless stated otherwise. "
        "*** p<0.01, ** p<0.05, * p<0.1. Paper's column (4): 1.843 (0.379).\n")
(OUT / "table_a1_robustness.md").write_text(
    "# Table A1 (China): robustness of column (4)\n\n" + "\n".join(lines) + note,
    encoding="utf-8")
print("\nSaved output/table_a1_robustness.md and output/table_a1_robustness.csv")