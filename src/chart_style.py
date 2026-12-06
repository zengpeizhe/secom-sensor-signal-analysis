"""统一图表风格（依据 Anthropic 官方 data-visualization 技能）。

三条原则：
  1) 标题写结论，不写"图 3 排名对比"
  2) 讲故事的柱子给颜色，其余压成灰
  3) 去掉上/右边框和多余网格，减少 chart junk
"""
import matplotlib.pyplot as plt

# 蓝橙主色：避开红绿色盲；灰作为背景色突出故事
BLUE = "#4C72B0"
ORANGE = "#DD8452"
GREY = "#B4B2A9"


def apply_style():
    plt.rcParams.update({
        "figure.dpi": 150,
        "font.size": 11,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.color": GREY,
    })


def label_bars(ax, bars, fmt="{:.1f}", offset=0.3):
    """水平柱 barh：柱条右端标数值。读 get_width()。"""
    for bar in bars:
        w = bar.get_width()
        ax.text(w + offset, bar.get_y() + bar.get_height() / 2,
                fmt.format(w), ha="left", va="center", fontsize=10)


def label_bars_v(ax, bars, fmt="{:.1f}", offset=0.5):
    """垂直柱 bar：柱顶标数值。读 get_height()，别读成 get_width()。"""
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + offset,
                fmt.format(h), ha="center", va="bottom", fontsize=10)
