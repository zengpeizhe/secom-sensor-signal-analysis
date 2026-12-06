"""生成 README 里引用的两张核心图（fig03 / fig04）。
必须先跑完 02、03 两步，因为要读 output/secom_clean.csv。
"""
from pathlib import Path

import pandas as pd

import chart_style
from chart_style import BLUE, GREY, ORANGE, apply_style, label_bars, label_bars_v

apply_style()
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw"
OUT = ROOT / "output"
FIGS = ROOT / "figures"
FIGS.mkdir(exist_ok=True)

df = pd.read_csv(OUT / "secom_clean.csv")
X = df.drop(columns="label")
gap = (df[df.label == 1][X.columns].mean() - df[df.label == 0][X.columns].mean()).abs()
score = (gap / X.std()).dropna().sort_values(ascending=False)

# ---------- fig03：同一份数据，两种排序 ----------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

raw = gap.sort_values(ascending=False).head(8)[::-1]
bars = axes[0].barh(raw.index, raw.values,
                    color=[ORANGE if c == "F161" else GREY for c in raw.index])
label_bars(axes[0], bars)
axes[0].set_title("Raw gap ranks F161 first — but it is noise", loc="left")
axes[0].set_xlabel("Absolute mean difference")

norm = score.head(8)[::-1]
bars = axes[1].barh(norm.index, norm.values,
                    color=[BLUE if c == "F59" else GREY for c in norm.index])
label_bars(axes[1], bars, fmt="{:.2f}", offset=0.008)
axes[1].set_title("After dividing by spread, F59 leads", loc="left")
axes[1].set_xlabel("Gap / standard deviation")

fig.suptitle("Same data, different ranking: bigger difference is not always a stronger signal",
             fontsize=12, y=1.02)
fig.text(0.5, -0.02, "UCI SECOM (public dataset) · n=1567 · 446 sensors after cleaning",
         ha="center", fontsize=9, color=GREY)
plt.tight_layout()
plt.savefig(FIGS / "fig03_ranking_fixed.png", dpi=180, bbox_inches="tight")
print("saved: figures/fig03_ranking_fixed.png")

# ---------- fig04：信号随时间不稳定 ----------
y = pd.read_csv(RAW / "secom_labels.data", sep=r"\s+", header=None)
ts = pd.to_datetime(y[1], format="%d/%m/%Y %H:%M:%S")
fail = (y[0] == 1).astype(int)

month = pd.DataFrame({"month": ts.dt.to_period("M"), "fail": fail})
rate = month.groupby("month")["fail"].mean() * 100

clean = df.assign(month=ts.dt.to_period("M").astype(str))
gap_m = clean.groupby("month").apply(
    lambda g: abs(g.loc[g.label == 1, "F59"].mean() - g.loc[g.label == 0, "F59"].mean()),
    include_groups=False)

fig, axes = plt.subplots(1, 2, figsize=(11, 4))

bars = axes[0].bar(rate.index.astype(str), rate.values, color=BLUE, width=0.55)
label_bars_v(axes[0], bars, fmt="{:.1f}%", offset=0.6)
axes[0].set_title("Failure rate keeps moving on its own", loc="left")
axes[0].set_ylabel("Failure rate (%)")
axes[0].set_ylim(0, 26)

bars = axes[1].bar(gap_m.index, gap_m.values,
                   color=[ORANGE if v < 1 else GREY for v in gap_m.values], width=0.55)
label_bars_v(axes[1], bars, fmt="{:.1f}", offset=0.2)
axes[1].set_title("F59 gap collapses to 0.1 in the last month", loc="left")
axes[1].set_ylabel("Absolute mean difference")
axes[1].set_ylim(0, 10)          # 留头，否则 8.8 的标签会顶到标题

fig.suptitle("A candidate signal is not a root cause: check it over time", fontsize=12, y=1.02)
fig.text(0.5, -0.02, "UCI SECOM (public dataset) · n=1567 · monthly grouping",
         ha="center", fontsize=9, color=GREY)
plt.tight_layout()
plt.savefig(FIGS / "fig04_time_drift.png", dpi=180, bbox_inches="tight")
print("saved: figures/fig04_time_drift.png")
