"""Step 4 · 时间维度验证：一个信号在总体上成立，未必每个月都成立。
对应 Excel：插入透视表，行=月份，值=不良率、样本数。

为什么必须做这一步：
  1) 如果候选信号的差距逐月消失，它很可能只是 bystander（跟着变，但不是原因）
  2) 如果不良率本身在漂，那同期"跟着漂"的传感器都可能只是巧合
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw"
OUT = ROOT / "output"

# 时间戳只存在标签文件里，单独读
y = pd.read_csv(RAW / "secom_labels.data", sep=r"\s+", header=None)
ts = pd.to_datetime(y[1], format="%d/%m/%Y %H:%M:%S")
fail = (y[0] == 1).astype(int)          # 1 = 不良

# Excel: 透视表 —— 行=月份，值=不良率 / 不良数 / 样本数
month = pd.DataFrame({"month": ts.dt.to_period("M").astype(str), "fail": fail})
summary = month.groupby("month")["fail"].agg(["mean", "sum", "count"])
summary["rate_%"] = (summary["mean"] * 100).round(1)
print("每月不良率:")
print(summary[["rate_%", "sum", "count"]].to_string())

# 候选信号 F59 在各月的良/不良均值差，看是否稳定
clean = pd.read_csv(OUT / "secom_clean.csv")
clean["month"] = ts.dt.to_period("M").astype(str)
gap_by_month = clean.groupby("month").apply(
    lambda g: abs(g.loc[g.label == 1, "F59"].mean() - g.loc[g.label == 0, "F59"].mean()),
    include_groups=False)
print("\nF59 gap by month:")
print(gap_by_month.round(2).to_string())

print("\n结论：差距在最后一个月塌到接近 0 → F59 是候选相关，不是根因。")
