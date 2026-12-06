"""Step 2 · 删掉有问题的列，再用中位数填剩下的零星空格。
对应 Excel：按条件筛列 → 删除 → 另存为。

两类列必须删，理由不同：
  高缺失  —— 传感器基本没有读数，均值没有意义
  常数列  —— 整列只有一个值，等于没信息
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

df = pd.read_csv(RAW / "secom_labeled.csv")
X = df.drop(columns="label")

# 每列算空值占比（Excel：数每列空单元格 ÷ 总行数）
miss = X.isna().mean()
bad_miss = miss[miss > 0.5].index.tolist()          # 超过一半没读数 → 采集出问题

# 常数列：整列只有一个值（SQL：GROUP BY 后只有 1 组）
bad_const = [c for c in X if X[c].nunique(dropna=True) <= 1]

print("删除: 高缺失 %d 列 + 常数 %d 列" % (len(bad_miss), len(bad_const)))
X2 = X.drop(columns=bad_miss + bad_const)

# 剩下还有零星空格，用该列中位数补（Excel：用中间值填空，比平均数抗极端值）
X2 = X2.fillna(X2.median())
print("剩下: %d 行 × %d 列  空格: %d" % (X2.shape[0], X2.shape[1], int(X2.isna().sum().sum())))

X2["label"] = df["label"]
X2.to_csv(OUT / "secom_clean.csv", index=False)
print("已保存: output/secom_clean.csv")
