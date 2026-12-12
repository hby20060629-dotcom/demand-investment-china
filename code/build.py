from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "output"
OUT.mkdir(parents=True, exist_ok=True)

REV, COGS, SELL = "B001101000", "B001201000", "B001209000" 
ASSETS = "A001000000"   

FIRST_YEAR, LAST_YEAR = 2007, 2025

FILL_INDUSTRY = True

attrition = [] 

def log_step(df, step):
    attrition.append({"step": step, "obs": len(df), "firms": df["Stkcd"].nunique()})
    print(f"  {step:<40s} obs = {len(df):>7,}   firms = {df['Stkcd'].nunique():>5,}")
    
def annual_consolidated(df):
    df = df.copy()
    df["Accper"] = pd.to_datetime(df["Accper"])
    keep = ((df["Typrep"] == "A")
            & (df["Accper"].dt.month == 12)
            & (df["Accper"].dt.day == 31))
    df = df[keep].copy()
    df["year"] = df["Accper"].dt.year
    return df

inc = pd.read_pickle(CLEAN / "income_raw.pkl")
bal = pd.read_pickle(CLEAN / "assets_raw.pkl")
info = pd.read_pickle(CLEAN / "info_raw.pkl")

inc_a = annual_consolidated(inc)
bal_a = annual_consolidated(bal)[["Stkcd", "year", ASSETS]]

inc_a["age"] = inc_a["year"] - inc_a.groupby("Stkcd")["year"].transform("min")

df = inc_a.merge(bal_a, on=["Stkcd", "year"], how="left", validate="one_to_one")
log_step(df, "merge annual income and balance sheet")

df = df[df["year"].between(FIRST_YEAR, LAST_YEAR)].copy()
log_step(df, f"{FIRST_YEAR}-{LAST_YEAR} 年")

info = info.copy()
info["Stkcd"] = info["证券代码"].astype(str).str.zfill(6)        # 1 -> "000001"
info["year"] = pd.to_datetime(info["统计截止日期"]).dt.year
info = info.rename(columns={"行业代码D": "ind", "行业名称D": "ind_name",
                            "所属省份": "province"})
info = info[["Stkcd", "year", "ind", "ind_name", "province"]]

df = df.merge(info, on=["Stkcd", "year"], how="left", validate="one_to_one")
n_missing = df["ind"].isna().sum()

if FILL_INDUSTRY:
    df = df.sort_values(["Stkcd", "year"])
    for c in ["ind", "ind_name", "province"]:
        df[c] = df.groupby("Stkcd")[c].transform(lambda s: s.ffill().bfill())
    print(f"  （行业缺失 {n_missing:,} 个，其中 "
        f"{n_missing - df['ind'].isna().sum():,} 个用同一公司其他年份填补）")

df = df[df["ind"].notna()].copy()
log_step(df, "有行业代码")

df["ind_div"] = df["ind"].str[0]          
df = df[df["ind_div"] != "J"].copy()
log_step(df, "去掉金融业（门类 J）")

df = df[(df[REV] > 0) & (df[COGS] > 0)].copy()
log_step(df, "营业收入 > 0 且营业成本 > 0")

df = df[df[SELL] > 0].copy()
log_step(df, "销售费用 > 0（去掉 0 和缺失）")

df = df[df[ASSETS] > 0].copy()
log_step(df, "资产总计 > 0")

df["n_years"] = df.groupby("Stkcd")["year"].transform("size")
df = (df.sort_values(["year", "n_years", "Stkcd"], ascending=[True, False, True])
        .drop_duplicates(["year", REV, COGS, SELL], keep="first")
        .drop(columns="n_years"))
log_step(df, "去掉第二个代码下的重复报表")

df["log_sell_rev"] = np.log(df[SELL] / df[REV])      
df["log_markup"] = np.log(df[REV] / df[COGS])        
df["log_assets"] = np.log(df[ASSETS])              
df["post2020"] = (df["year"] >= 2020).astype(int)  

df = df.rename(columns={REV: "revenue", COGS: "cogs", SELL: "selling_exp",
                        ASSETS: "assets"})
cols = ["Stkcd", "ShortName", "year", "ind", "ind_name", "ind_div", "province",
        "revenue", "cogs", "selling_exp", "assets", "age",
        "log_sell_rev", "log_markup", "log_assets", "post2020"]
df = df[cols].sort_values(["Stkcd", "year"]).reset_index(drop=True) 

df.to_pickle(CLEAN / "sample.pkl")
pd.DataFrame(attrition).to_csv(OUT / "sample_attrition.csv", index=False,encoding="utf-8-sig")

print(f"\n已保存 {len(df):,} 个企业-年到 data/clean/sample.pkl")
print(f"行业：{df['ind_div'].nunique()} 个门类，{df['ind'].nunique()} 个大类")
print("\n回归变量描述统计")
print(df[["log_sell_rev", "log_markup", "log_assets", "age"]].describe(percentiles=[0.01, 0.5, 0.99]).T.to_string(float_format="%.3f")) 