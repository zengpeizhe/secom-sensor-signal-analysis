"""Step 0 · 把 UCI 的两个原始文件合并成一张表。
对应 Excel：把两个 sheet 左右拼起来，另存为 CSV。

用法：先把下面两个文件放进 data_raw/
  secom.data        (1567 行 × 590 列，空格分隔，缺失写作 NaN)
  secom_labels.data (两列：label 和 timestamp)
下载页：https://archive.ics.uci.edu/dataset/179/secom
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw"

# 1) 读传感器数据。sep=r"\s+" 因为原文件用不等宽空格对齐
X = pd.read_csv(RAW / "secom.data", sep=r"\s+", header=None, na_values="NaN")
X.columns = [f"F{i}" for i in range(X.shape[1])]   # 原文件没表头，自己起名 F0..F589（0 起始，跟 UCI 惯例一致）

# 2) 读标签。第一列 -1 = pass, 1 = fail
y = pd.read_csv(RAW / "secom_labels.data", sep=r"\s+", header=None)

# 3) 统一成 1 = pass, 0 = fail（跟直觉一致：1 代表好的）
#    用 concat 拼而不是 X["label"] = ...，590 次列插入会触发 fragmentation 警告
label = pd.Series((y[0] == -1).astype(int).values, name="label")
X = pd.concat([X, label], axis=1)

print("行 × 列:", X.shape)
print("pass:", int((X.label == 1).sum()), " fail:", int((X.label == 0).sum()))

X.to_csv(RAW / "secom_labeled.csv", index=False)
print("已保存: data_raw/secom_labeled.csv")
