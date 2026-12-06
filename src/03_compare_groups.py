"""Step 3 · 分组对比：良品和不良品，哪个传感器差得最多。
对应 Excel：按 label 分组求均值 → 比差距 → 再除以波动。

关键坑：直接比 gap 会被量纲骗。一个量级上万的传感器，差 300 看起来很大；
一个量级 10 的传感器，差 2 可能已经很反常。所以第二步必须除标准差。
"""
from pathlib import Path

import pandas as pd

import chart_style

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"

df = pd.read_csv(OUT / "secom_clean.csv")
X = df.drop(columns="label")

# Excel: 数据透视表 —— 行=传感器，列=label，值=平均值
m_pass = df[df.label == 1][X.columns].mean()
m_fail = df[df.label == 0][X.columns].mean()
gap = (m_pass - m_fail).abs().sort_values(ascending=False)

# Excel: 再用 STDEV.S 求每列波动，做"差距 ÷ 波动"第二次排序
spread = X.std()
score = (gap / spread).dropna().sort_values(ascending=False)

print("原始差距 Top3:", gap.head(3).round(1).to_dict())
print("标准化 Top3:", score.head(3).round(3).to_dict())

# 并排画两个箱线图：看"原始第一"和"标准化第一"分得开分不开
chart_style.apply_style()
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(9, 3.5))
for ax, col, title in zip(axes, ["F161", "F59"],
                          ["F161: raw gap #1", "F59: normalised gap #1"]):
    ax.boxplot([df.loc[df.label == 1, col], df.loc[df.label == 0, col]],
               tick_labels=["Pass", "Fail"], showfliers=False)
    ax.set_title(title, loc="left")
fig.suptitle("Raw difference favours F161; dividing by spread favours F59", fontsize=12, y=1.02)
plt.tight_layout()
plt.savefig(OUT / "fig02_pass_fail_box.png", dpi=150, bbox_inches="tight")
print("\n已保存: output/fig02_pass_fail_box.png")
