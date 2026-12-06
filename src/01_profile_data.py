"""Step 1 · 认识这张表：多大、标签什么比例、哪几列缺得最厉害。
对应 Excel：打开文件 → 看行列数 → 看前几行 → 数标签。

先看数据质量再谈分析。如果一列 90% 都是空的，后面所有均值都不可信。
"""
from pathlib import Path

import pandas as pd

import chart_style

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

df = pd.read_csv(RAW / "secom_labeled.csv")

# 1) Excel 里看"一共多少行、多少列"
print("表的大小:", df.shape)

# 2) 数良品/不良品 —— SQL: SELECT label, COUNT(*) FROM t GROUP BY label
print("标签分布(1=良品, 0=不良):")
print(df["label"].value_counts().sort_index())

# 3) 每列数一遍空值占比，取最严重的 10 列
#    Excel: 对每列做 COUNTBLANK / COUNTA，再除以总行数
miss = df.drop(columns="label").isna().mean().sort_values(ascending=False)
print("\n缺失率最高的 10 列:")
print((miss.head(10) * 100).round(1).to_string())

# 4) 画出来：这 10 列是不是集中在少数几个传感器上
#    如果集中在少数列 → 采集坏了（删列）；如果每列都缺一点 → 业务本身就有空档（留着填）
chart_style.apply_style()
import matplotlib.pyplot as plt

top = (miss.head(10) * 100)[::-1]
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.barh(top.index, top.values, color=chart_style.BLUE)
chart_style.label_bars(ax, bars, fmt="{:.1f}%", offset=1.5)
ax.set_title("Missingness is concentrated in a few sensors", loc="left")
ax.set_xlabel("Missing rate (%)")
ax.set_xlim(0, 105)
plt.tight_layout()
plt.savefig(OUT / "fig01_missing_top10.png", dpi=150, bbox_inches="tight")
print("\n已保存: output/fig01_missing_top10.png")
