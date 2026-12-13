# Demand investment and markups: evidence from Chinese listed firms

This repository takes a key empirical fact of Hubmer and Nord (2026) to
Chinese data: firms with higher markups invest more in demand.

> Joachim Hubmer and Lukas Nord, "Investment in Demand and Dynamic Competition
> for Customers," working paper, April 2026.

## Motivation

In the paper, suppliers pay to contact new customers, and a customer is worth
more to a supplier that earns a higher markup. The model therefore predicts
that high-markup firms spend more on acquiring customers (eq. 39). The paper
documents this relationship for US public firms (Figure 1, Table A1): within
industry and year, a 1% higher markup goes with a 1.84% higher ratio of sales
and marketing spending to revenue. In the calibration, this elasticity
disciplines the persistence of firm productivity.

The question here: **does the same relationship hold among Chinese listed
firms, and how strong is it?**

## Data

CSMAR, Chinese A-share listed firms, consolidated annual reports 2007–2025,
excluding financial firms: **63,312 firm-years, 5,648 firms.**

| Paper (US, Capital IQ) | This repository (China, CSMAR) |
|---|---|
| Sales and marketing spending (He, Mostrom and Sufi, 2025) | Selling expenses (销售费用) |
| Markup = sales / COGS | Markup = revenue / COGS (营业收入 / 营业成本) |
| 2-digit NAICS industries | CSRC 2012 major groups (证监会行业大类) |

Selling expenses cover advertising, promotion, sales staff and after-sales
service. Unlike US filings, Chinese income statements report selling,
administrative and R&D expenses separately. All cleaning decisions are
documented in [`notes/data_log.md`](notes/data_log.md).

## Results

### Table A1 (China)

ln(selling expenses / revenue) on ln(revenue / COGS):

| | (1) | (2) | (3) | **(4)** | (5) | (6) |
|---|---|---|---|---|---|---|
| China | 1.674 | 3.631 | 1.128 | **2.053** | 1.110 | 2.148 |
| | (0.123) | (0.658) | (0.093) | **(0.419)** | (0.090) | (0.444) |
| US (paper) | 1.295 | 2.195 | 0.880 | **1.843** | 1.011 | 1.720 |
| Year + industry FE | | | ✓ | ✓ | ✓ | ✓ |
| COGS weights | | ✓ | | ✓ | | ✓ |
| Age + size controls | | | | | ✓ | ✓ |

All coefficients significant at 1%; standard errors clustered by industry.
Full table: [`output/table_a1.md`](output/table_a1.md).

- **Preferred specification (4): 2.05 in China vs. 1.84 in the US.** The
  difference (0.21) is less than half of its standard error (≈ 0.57): the
  demand-investment channel operates with about the same strength in both
  countries.
- **The pattern across columns matches the paper.** Fixed effects lower the
  coefficient by about a third; COGS weights roughly double it; age and size
  controls barely change it.

### Figure 1 (China)

![Figure 1](output/figure1_china.png)

Binscatter adjusted for year and industry fixed effects, COGS-weighted. By the
Frisch–Waugh–Lovell theorem, the slope (2.05) equals column (4).

### Robustness

| Specification | Coef. | SE |
|---|---|---|
| Baseline (column 4) | 2.053 | 0.419 |
| 2007–2019 (before the 2020 revenue standard) | 2.147 | 0.375 |
| 2010–2020 (paper's period) | 2.061 | 0.384 |
| Winsorized 1% / 99% | 2.228 | 0.427 |
| Industry × year fixed effects | 2.232 | 0.412 |
| Cluster by firm | 2.053 | 0.221 |

The coefficient lies between 2.05 and 2.23 in all checks. The 2020 revenue
standard, which moved shipping costs from selling expenses to COGS, does not
drive the result. Full table: [`output/table_a1_robustness.md`](output/table_a1_robustness.md).

### Caveats

- Selling expenses are a proxy for demand investment; until 2019 they include
  shipping costs.
- Revenue / COGS is a markup measure up to an industry-specific factor, which
  industry fixed effects absorb (as argued in the paper, footnote 13).
- Listed firms only.
- Firm age is a provisional proxy (years since the first annual report in CSMAR).

## How to run

Requires Python 3 with `pandas`, `numpy`, `matplotlib`, `openpyxl` and
`pyfixest`. Place the CSMAR files listed below in `data/raw/`, then from the
repository root:

```
# 1. Read the raw xlsx files once and cache them in data/clean/ (several minutes)
#    -> run the reading cells of code/explore.ipynb
python code/build.py        # build the regression sample
python code/table_a1.py     # Table A1
python code/figure1.py      # Figure 1
python code/robustness.py   # robustness of column (4)
```

## Data files (not included)

Raw data are not included because of license restrictions.

| File | CSMAR table |
|---|---|
| `FS_Comins.xlsx` | Income statement (利润表) |
| `FS_Combas.xlsx` | Balance sheet (资产负债表) |
| `上市公司基本信息.xlsx` | Listed firm basic information |
| `FN_FN010.xlsx` | Top five customers and suppliers (planned extension) |

## Repository structure

```
code/      exploration notebook, sample construction, regressions, figure
data/      raw/ and clean/ (not tracked)
notes/     data log and notes
output/    tables and figures
```
