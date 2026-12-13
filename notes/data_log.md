# Data log

Raw data, cleaning decisions and the resulting sample for the Table A1
replication with Chinese listed firms. Raw files are from CSMAR and are not
tracked in the repository (license).

## 1. Raw files

| File | CSMAR table | Used for |
|---|---|---|
| `FS_Comins.xlsx` | Income statement (利润表) | Revenue, COGS, selling expenses |
| `FS_Combas.xlsx` | Balance sheet (资产负债表) | Total assets (size control) |
| `上市公司基本信息.xlsx` | Listed firm basic information | Industry (CSRC 2012), province |
| `上市公司行业类型分类（2000-2023年全）.xlsx` | Industry classification | Not used (see 4.3) |
| `FN_FN010.xlsx` | Top five customers and suppliers | Planned: customer turnover |

`code/explore.ipynb` reads the xlsx files once and caches the needed columns
as pickles in `data/clean/` (reading the xlsx files takes several minutes).

## 2. Structure of the CSMAR financial statements

- **Header.** Row 0 holds field codes (e.g. `B001101000`), row 1 Chinese
  names, row 2 units ("没有单位"). Read with `skiprows=[1, 2]`.
- **Stock codes** are read as text so that leading zeros are kept (`000001`).
- **Fields used:**

| Variable | Field | Chinese name |
|---|---|---|
| Revenue | `B001101000` | 营业收入 |
| COGS | `B001201000` | 营业成本 |
| Selling expenses | `B001209000` | 销售费用 |
| Total assets | `A001000000` | 资产总计 |

| | Income statement | Balance sheet |
|---|---|---|
| Rows | 710,893 | 627,637 |
| Firms | 6,039 | 5,893 |
| Years | 1990–2026 | 2005–2025 |
| Typrep A (consolidated) | 395,950 | 337,310 |
| Typrep B (parent only) | 314,943 | 290,327 |
| Dated 12-31 | 153,937 | 140,119 |
| Dated 03-31 / 06-30 / 09-30 | 124,735 / 157,531 / 125,423 | 109,658 / 131,776 / 108,897 |
| Dated 01-01 | 149,267 | 137,187 |
| Duplicate (firm, date, Typrep) | 0 | 0 |

The balance sheet starts in 2005, which explains why it has fewer rows than
the income statement. This does not matter for the sample, which starts in 2007.

## 3. Decisions on the financial statements

1. **Consolidated statements only (Typrep = A).** The paper's firm data cover
   the whole firm; parent-only statements leave out subsidiaries and would
   count each firm twice.
2. **Annual reports only (dated 12-31).** The paper uses annual data. Quarterly
   and semi-annual reports cover part of the year; 01-01 rows are opening
   balances restated after accounting changes.
3. **No restatement handling needed.** There are no duplicate
   (firm, date, Typrep) rows, so each firm-year has one version of the
   statement.
4. **Sample period 2007–2025.** Chinese Accounting Standards (CAS 2006) took
   effect in 2007, so selling expenses and COGS are defined consistently from
   2007 on. 2026 contains interim reports only.
5. **Revenue and COGS, not total operating revenue / cost (营业总收入 / 营业总成本).**
   Total operating revenue adds interest, premium and fee income (financial
   business). Total operating cost includes selling expenses; using it in the
   markup would put selling expenses on both sides of the regression and
   create a mechanical negative correlation.
6. **Not operating profit.** Operating profit nets out selling expenses as
   well, so it would also create a mechanical correlation, and COGS cannot be
   recovered from it.

Key variables in consolidated annual reports, 2007–2025 (before other filters):

| | Missing | Zero | Negative |
|---|---|---|---|
| Revenue | 1,242 | 15 | 3 |
| COGS | 1,271 | 20 | 1 |
| Selling expenses | 1,821 | 882 | 2 |

Both regression variables are logs, so all three must be positive.

## 4. Industry

### 4.1 Basic information table

- 74,353 rows, 5,850 firms, 2000–2025; one row per firm and year (all dated
  12-31, no duplicates).
- `证券代码` is stored as an integer (`1`); padded to six digits to match.
- Two industry fields:
  - `行业代码` / `行业名称`: mixes classification versions over time (codes
    with 1, 2, 3 or 5 characters, e.g. `C0399`, `I0199` next to `C39`).
    **Not used.**
  - `行业代码D` / `行业名称D`: **CSRC 2012 classification**, consistent across
    years, 19 divisions (门类), 87 major groups (大类), no missing values.
    **Used.** The major group is the analogue of the paper's 2-digit NAICS.
- 1,414 of 5,850 firms change their major group over time. We use the code
  of each year (industry as reported).
- No founding or IPO date, so firm age cannot be computed from this table
  (see 6).

### 4.2 Decisions

- Firm-years without an industry code (mostly pre-listing years, which CSMAR
  takes from prospectuses) are filled with the nearest code of the same firm
  (`FILL_INDUSTRY = True` in `build.py`).
- Financial firms (division J) are dropped, as in the paper.

### 4.3 Industry classification file

Covers 2000–2023 only, so the last two sample years would need another
source. Not used; comparison with `行业代码D` still to do.

## 5. Sample construction (`code/build.py`)

| Step | Firm-years | Firms |
|---|---|---|
| Consolidated annual reports, income + balance sheet, all years | 81,837 | 5,940 |
| Years 2007–2025 | 67,755 | 5,877 |
| Industry code available (2,386 missing, 831 filled) | 66,200 | 5,789 |
| Drop financial firms (division J) | 64,757 | 5,695 |
| Revenue > 0 and COGS > 0 | 64,680 | 5,692 |
| Selling expenses > 0 (drops zeros and missing) | 63,365 | 5,654 |
| Total assets > 0 | 63,364 | 5,654 |
| Drop duplicate statements under a second stock code | 63,312 | 5,648 |

- **Same sample in all six columns.** Total assets are required in every
  column (as in the paper, where N is the same across columns).
- **Duplicate statements.** The same firm can appear under two stock codes
  with identical numbers (code change after restructuring, A/B dual listing).
  Rows with identical (year, revenue, COGS, selling expenses) are treated as
  one firm; the code with more years in the sample is kept. 52 rows dropped.
- Final sample: **63,312 firm-years, 5,648 firms, 18 divisions, 83 major groups.**

## 6. Variables

| Variable | Definition |
|---|---|
| `log_sell_rev` | ln(selling expenses / revenue): demand investment intensity |
| `log_markup` | ln(revenue / COGS): markup |
| `log_assets` | ln(total assets): size |
| `age` | Provisional proxy: years since the firm's first annual report in CSMAR |
| `cogs` | Regression weight |

Selling expenses as a proxy for demand investment: they cover advertising,
promotion, sales staff, exhibitions and after-sales service, close to the
sales and marketing measure of He, Mostrom and Sufi (2025) used in the paper.
Chinese income statements report selling, administrative and R&D expenses
separately, which US filings do not. Differences that are proportional within
an industry are absorbed by industry fixed effects. Known issue: until 2019,
selling expenses also include shipping costs; the 2020 revenue standard moved
them to COGS (checked in the robustness table).

Descriptive statistics:

| | Mean | SD | 1% | Median | 99% |
|---|---|---|---|---|---|
| log_sell_rev | −3.322 | 1.353 | −7.407 | −3.228 | −0.719 |
| log_markup | 0.384 | 0.365 | −0.048 | 0.292 | 1.823 |
| log_assets | 22.021 | 1.408 | 18.972 | 21.854 | 26.164 |
| age | 10.024 | 7.907 | 0 | 8 | 30 |

Median selling expenses / revenue ≈ 4.0% (paper, US aggregate: 4.5%); median
markup ≈ 1.34; median total assets ≈ 3.1 billion yuan.

**Extreme values.** A few firms have selling expenses up to ~770 times revenue
(max log_sell_rev 6.64) or revenue up to ~3,000 times COGS (max log_markup
8.01), likely firms with tiny revenue. The main regressions keep them (as in
the paper); the robustness table winsorizes both variables at 1% / 99%.

## 7. Open issues

- [ ] **Firm age.** Replace the proxy with founding or IPO year (download a
      CSMAR table with these dates).
- [ ] **1,555 firm-years without any industry record.** Check which firms
      these are (e.g. firms delisted early, B-share codes).
- [ ] Compare `行业代码D` with the industry classification file.
- [ ] Possible extension: split by ownership (SOE vs. private); needs an
      ownership table from CSMAR.