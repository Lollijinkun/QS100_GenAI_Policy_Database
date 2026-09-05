# -*- coding: utf-8 -*-
import os, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

# ---- 中文字体（macOS 系统字体）----
for fp in ["/System/Library/Fonts/PingFang.ttc",
           "/System/Library/Fonts/STHeiti Light.ttc",
           "/System/Library/Fonts/Hiragino Sans GB.ttc"]:
    if os.path.exists(fp):
        try:
            font_manager.fontManager.addfont(fp)
        except Exception:
            pass
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Heiti SC", "Hiragino Sans GB",
                                    "Arial Unicode MS", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

ST = json.load(open("stats.json", encoding="utf-8"))
OUT = "figures"
os.makedirs(OUT, exist_ok=True)
GRID = "#D5D8DC"

# ====================================================================
# 图1：政策扩散时间曲线（柱状 + 累计折线，双轴）—— 双色彩色+形状，黑白靠灰度与方块标记可辨
# ====================================================================
yt = ST["year_total"]
years = ["2023", "2024", "2025", "2026(上)"]
new = [yt["2023"], yt["2024"], yt["2025"], yt["2026"]]
cum = []
s = 0
for v in new:
    s += v; cum.append(s)

fig, ax1 = plt.subplots(figsize=(8, 4.6), dpi=150)
bars = ax1.bar(years, new, color="#D5D8DC", edgecolor="black", width=0.55,
               zorder=2, label="逐年首发高校数")
for b, v in zip(bars, new):
    ax1.text(b.get_x()+b.get_width()/2, v+1.2, str(v), ha="center", fontsize=10)
ax1.set_ylabel("逐年首发高校数", fontsize=11)
ax1.set_ylim(0, 60)
ax1.grid(axis="y", color=GRID, zorder=0)

ax2 = ax1.twinx()
ax2.plot(years, cum, color="black", marker="s", ms=8, lw=2.4,
         zorder=3, label="累计首发高校数")
for x, v in zip(years, cum):
    ax2.text(x, v+2.5, str(v), ha="center", color="black", fontsize=10, fontweight="bold")
ax2.set_ylabel("累计首发高校数", fontsize=11, color="black")
ax2.set_ylim(0, 120)
ax2.tick_params(axis="y", labelcolor="black")

ax1.set_title("图1  全球顶尖高校GenAI政策扩散时间曲线（N=102）",
              fontsize=12, fontweight="bold", pad=10)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1+h2, l1+l2, loc="upper right", fontsize=9, framealpha=0.9)
plt.tight_layout()
plt.savefig(f"{OUT}/figure1_diffusion_curve.png", bbox_inches="tight")
plt.close()

# ====================================================================
# 图2：九分组逐年首发分布（堆叠柱状图，9 种 hatch 纹理区分地区，黑白友好）
# ====================================================================
ybg = ST["year_by_group"]
order = ["2023", "2024", "2025", "2026"]
groups = list(ybg.keys())
hatches = ["/", "\\", "|", "-", "+", "x", "o", "O", "."]
fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=150)
bottom = np.zeros(len(order))
for i, g in enumerate(groups):
    vals = np.array([ybg[g].get(y, 0) for y in order])
    ax.bar(order, vals, bottom=bottom, color="white", edgecolor="black",
           hatch=hatches[i % 9], linewidth=1.0, label=g, zorder=2)
    bottom += vals
ax.set_xlabel("首次发布年份", fontsize=11)
ax.set_ylabel("当年首发高校数", fontsize=11)
ax.set_title("图2  九个国家与地区分组GenAI政策逐年首发分布（堆叠）",
             fontsize=12, fontweight="bold", pad=10)
ax.grid(axis="y", color=GRID, zorder=0)
ax.set_axisbelow(True)
ax.legend(fontsize=8.2, ncol=1, loc="center left", bbox_to_anchor=(1.01, 0.5), framealpha=0.95)
plt.tight_layout()
plt.savefig(f"{OUT}/figure2_region_cumulative.png", bbox_inches="tight")
plt.close()

# ====================================================================
# 图3：三首发队列 A/B/C/综合 成熟度折线 —— 颜色+线型+标记 三重视觉编码
# ====================================================================
co = ST["cohorts"]
ck = ["2023", "2024", "2025-2026"]
xA = [co[k]["A"] for k in ck]
xB = [co[k]["B"] for k in ck]
xC = [co[k]["C"] for k in ck]
xT = [co[k]["total"] for k in ck]

fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
ax.plot(ck, xA, color="#C0392B", marker="o", ms=9, lw=2.4, ls="-",
        label="A 规则显性化", zorder=3)
ax.plot(ck, xB, color="#2E86C1", marker="s", ms=8, lw=2.4, ls="--",
        label="B 认知协同", zorder=3)
ax.plot(ck, xC, color="#27AE60", marker="^", ms=9, lw=2.4, ls=":",
        label="C 能力内化", zorder=3)
ax.plot(ck, xT, color="black", marker="D", ms=8, lw=2.6, ls="-.",
        label="综合", zorder=3)
# 标签错位避免重叠：A上、B下、C下、综合上
for xx, yy in zip(ck, xA): ax.text(xx, yy+0.03, f"{yy:.3f}", ha="center", color="#C0392B", fontsize=8.5)
for xx, yy in zip(ck, xB): ax.text(xx, yy-0.05, f"{yy:.3f}", ha="center", color="#2E86C1", fontsize=8.5)
for xx, yy in zip(ck, xC): ax.text(xx, yy-0.06, f"{yy:.3f}", ha="center", color="#27AE60", fontsize=8.5)
for xx, yy in zip(ck, xT): ax.text(xx, yy+0.035, f"{yy:.3f}", ha="center", color="black", fontsize=8.5, fontweight="bold")
ax.set_xlabel("首发年份队列（越早 → 越晚）", fontsize=11)
ax.set_ylabel("维度均值（0–2分）", fontsize=11)
ax.set_ylim(0, 1.25)
ax.set_title("图3  首发年份队列的治理成熟度演进", fontsize=12, fontweight="bold", pad=10)
ax.grid(color=GRID, zorder=0)
ax.legend(fontsize=9, loc="upper right", framealpha=0.9)
plt.tight_layout()
plt.savefig(f"{OUT}/figure3_cohort_maturity.png", bbox_inches="tight")
plt.close()

# ====================================================================
# 图4：九分组三维度均值分组柱状图 —— 颜色+填充纹理 双编码
# ====================================================================
gr = ST["groups"]
order2 = sorted(gr.keys(), key=lambda g: gr[g]["total"], reverse=True)
names = [g.replace("（含香港）", "") for g in order2]
A = [gr[g]["A"] for g in order2]
B = [gr[g]["B"] for g in order2]
C = [gr[g]["C"] for g in order2]
x = np.arange(len(names))
w = 0.26
fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=150)
ax.bar(x-w, A, w, color="#C0392B", edgecolor="black", hatch="//", label="A 规则显性化", zorder=2)
ax.bar(x,   B, w, color="#2E86C1", edgecolor="black", hatch="\\\\", label="B 认知协同", zorder=2)
ax.bar(x+w, C, w, color="#27AE60", edgecolor="black", hatch="..", label="C 能力内化", zorder=2)
ax.set_xticks(x)
ax.set_xticklabels(names, fontsize=9, rotation=20, ha="right")
ax.set_ylabel("维度均值（0–2分）", fontsize=11)
ax.set_ylim(0, 1.35)
ax.set_title("图4  九个国家与地区分组三维度均值对比（按综合得分降序）",
             fontsize=12, fontweight="bold", pad=10)
ax.grid(axis="y", color=GRID, zorder=0)
ax.set_axisbelow(True)
ax.legend(fontsize=9, loc="upper right", framealpha=0.9)
plt.tight_layout()
plt.savefig(f"{OUT}/figure4_group_bars.png", bbox_inches="tight")
plt.close()

print("已生成（黑白友好版）4 张图：")
for f in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, f)
    print("  ", p, f"{os.path.getsize(p)//1024} KB")
