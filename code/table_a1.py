from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "output"

df = pd.read_pickle(CLEAN / "sample.pkl")

Y = "log_sell_rev"     
X = "log_markup"        
FE = "year + ind"       
CLUSTER = "ind"    

SPECS = [
    (X,None, None),     
    (X,None, "cogs"),   
    (X,FE, None),     
    (X,FE,"cogs"),   
    (f"{X} + log_assets + age",  FE,   None),     
    (f"{X} + log_assets + age",  FE,   "cogs"),   
]
PAPER = [1.295, 2.195, 0.880, 1.843, 1.011, 1.720]     

def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""

rows = []
for k, (rhs, fe, w) in enumerate(SPECS, start=1):
    formula = f"{Y} ~ {rhs}" + (f" | {fe}" if fe else "")
    fit = pf.feols(formula, data=df, weights=w, vcov={"CRV1": CLUSTER})
    t = fit.tidy().loc[X]
    rows.append({
        "col": f"({k})",
        "coef": t["Estimate"],
        "se": t["Std. Error"],
        "p": t["Pr(>|t|)"],
        "r2": fit._r2,
        "N": int(fit._N),
        "paper": PAPER[k - 1],
    })
    print(f"({k}) {formula:<55s} weights={str(w):<5s} "
        f"coef = {t['Estimate']:.3f}{stars(t['Pr(>|t|)']):<3s} "
        f"se = {t['Std. Error']:.3f}   N = {int(fit._N):,}")

res = pd.DataFrame(rows).set_index("col")
res.to_csv(OUT / "table_a1.csv")


cols = res.index.tolist()
lines = [
    "| | " + " | ".join(cols) + " |",
    "|---|" + "---|" * len(cols),
    "| ln(Rev/COGS) | " + " | ".join(f"{r.coef:.3f}{stars(r.p)}" for r in res.itertuples()) + " |",
    "| | " + " | ".join(f"({r.se:.3f})" for r in res.itertuples()) + " |",
    "| R² | " + " | ".join(f"{r.r2:.3f}" for r in res.itertuples()) + " |",
    "| Fixed effects | — | — | Year+Ind | Year+Ind | Year+Ind | Year+Ind |",
    "| Weights | — | Cost | — | Cost | — | Cost |",
    "| Controls | — | — | — | — | Age+Size | Age+Size |",
    "| Observations | " + " | ".join(f"{r.N:,}" for r in res.itertuples()) + " |",
    "| Hubmer & Nord (2026), US | " + " | ".join(f"{r.paper:.3f}" for r in res.itertuples()) + " |",
]
note = ("\n\nDependent variable: ln(selling expenses / revenue). Sample: Chinese "
        "A-share listed firms (CSMAR), consolidated annual reports 2007–2025, "
        "excluding financial firms. Industry = CSRC 2012 major group (大类). "
        "Standard errors clustered by industry in parentheses. "
        "*** p<0.01, ** p<0.05, * p<0.1. Size = ln(total assets); age is a "
        "provisional proxy (years since the firm's first annual report in CSMAR).\n")
(OUT / "table_a1.md").write_text("# Table A1 (China): Demand investment and markups\n\n" + "\n".join(lines) + note, encoding="utf-8")
print("\nSaved output/table_a1.md and output/table_a1.csv")
