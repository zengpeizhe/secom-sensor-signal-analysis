# SECOM sensor data: which signals are real, and which are noise?

> Practice project on a public dataset. Not related to any employer or production line.

## Problem

A semiconductor process records hundreds of sensors per unit. When a unit fails, which sensor readings are actually worth investigating — and which "big differences" are just noise?

## Result (headline)

Ranking sensors by raw mean difference puts F161 first (gap 344.9). But its own spread is 4236.9 — the two groups overlap almost completely. After dividing the gap by spread, F59 leads (0.63). Yet checking F59 across time, its gap collapses from 8.8 to 0.1 in the final month.

**A bigger difference is not a stronger signal — and a signal that does not hold over time is not a root cause.**

![Ranking comparison](figures/fig03_ranking_fixed.png)

![Time drift](figures/fig04_time_drift.png)

## Data

- Source: [UCI SECOM Data Set](https://archive.ics.uci.edu/dataset/179/secom) (public, donated 2008).
- Size: 1567 samples, 590 sensor columns + pass/fail label.
- Label: 1463 pass / 104 fail (6.6% failure) — imbalanced, so accuracy alone is misleading.

## Approach

1. **Quality check** — counted rows/columns, label split, missing rates. Missingness was concentrated in a few sensors, not spread across rows.
2. **Cleaning** — dropped 28 columns with >50% missing and 116 constant columns; filled remaining sporadic blanks with column medians. 446 sensors remain.
3. **Group comparison** — for each sensor, compared mean between pass and fail, then divided the gap by standard deviation to rank candidate signals.
4. **Time validation** — grouped by month (timestamps came with the labels) to check whether the candidate signal stays stable.

## Findings

- Missingness was concentrated in columns, not rows → collection problem, so those columns were dropped rather than filled.
- Raw-gap ranking is dominated by sensors with large numeric scale; normalising by spread gives a different, more meaningful leader.
- F59 looked promising overall, but its pass/fail gap varied 8.8 → 3.5 → 6.5 → 0.1 across four months. A real root cause does not vanish in one month. It is a **candidate correlation**, not a root cause.
- Failure rate itself drifted across the four months: 22.2% → 9.2% → 2.9% → 6.1%. When the outcome moves over time, any sensor moving with it may be a bystander — this is why time validation matters. (Note the small first month, n=63, so that 22.2% is noisy.)

## Figures

| File | What it shows |
|---|---|
| `figures/fig01_missing_top10.png` | Missingness concentrated in a handful of sensors |
| `figures/fig02_pass_fail_box.png` | F161 versus F59: raw gap vs normalised gap |
| `figures/fig03_ranking_fixed.png` | Same data, two rankings — why dividing by spread changes the leader |
| `figures/fig04_time_drift.png` | Failure rate drifting, and the F59 gap collapsing over time |

## Glossary / 术语表

**Nouns / 名词**：sample 样本 · feature 特征 · label 标签 · missing rate 缺失率 · constant column 常数列 · imputation 填充 · median 中位数 · standard deviation 标准差 · gap 差距 · candidate signal 候选信号 · root cause 根因 · confounding factor 混杂因素 · bystander 目击者（跟着变但不是原因）· common cause 普通原因 · special cause 特殊原因

**Verbs / 动词**：inspect 检查 · profile 概览 · clean 清洗 · identify 识别 · drop 删除 · fill 填充 · group by 分组 · compare 对比 · normalise 标准化 · rank 排序 · validate 验证 · hold 成立 · collapse 塌陷

## Limitations

- No model, no causal claim. This is exploratory analysis only.
- Median imputation used the full dataset (fine for practice; would need train-only statistics in production to avoid leakage).
- Public dataset from 2008; not representative of any current process.
- Monthly grouping is coarse — 4 groups only, so "stable over time" here means "did not collapse", not a formal trend test.

## How to run

```bash
# 1. download the two raw files from UCI and put them in data_raw/
#    https://archive.ics.uci.edu/dataset/179/secom
#    data_raw/secom.data
#    data_raw/secom_labels.data

pip install -r requirements.txt

python src/00_prepare_data.py          # merge raw files -> data_raw/secom_labeled.csv
python src/01_profile_data.py          # data quality check  -> output/fig01_missing_top10.png
python src/02_clean_columns.py         # drop bad columns   -> output/secom_clean.csv
python src/03_compare_groups.py        # group comparison   -> output/fig02_pass_fail_box.png
python src/04_validate_over_time.py    # time validation
python src/make_readme_figures.py      # figures/fig03, fig04
```

All data is public. No proprietary or confidential information is included.

---

Written from a production test floor perspective — the analysis style follows the same logic used for SPC out-of-control judgement: **before asking "what changed", check whether the measurement itself is trustworthy.**
