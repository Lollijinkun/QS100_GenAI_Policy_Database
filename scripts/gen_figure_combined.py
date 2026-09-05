# -*- coding: utf-8 -*-
import os, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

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

ST = json.load(open("stats_final.json", encoding="utf-8"))
OUT = "figures"
os.makedirs(OUT, exist_ok=True)
GRID = "#D5D8DC"

fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.5, 5.0), dpi=150)

# ---------------- 左面板：政策扩散时间曲线 ----------------
yt = ST["year_total"]
years = ["2023", "2024", "2025", "2026(上)"]
new = [yt["2023"], yt["2024"], yt["2025"], yt["2026"]]
cum = []
s = 0
for v in new:
    s += v; cum.append(s)
bars = axL.bar(years, new, color="#D5D8DC", edgecolor="black", width=0.55,
               zorder=2, label="逐年首发高校数")
for b, v in zip(bars, new):
    axL.text(b.get_x()+b.get_width()/2, v+1.2, str(v), ha="center", fontsize=10)
axL.set_ylabel("逐年首发高校数", fontsize=11)
axL.set_ylim(0, 60)
axL.grid(axis="y", color=GRID, zorder=0)
ax2 = axL.twinx()
ax2.plot(years, cum, color="black", marker="s", ms=8, lw=2.4, zorder=3,
         label="累计首发高校数")
for x, v in zip(years, cum):
    ax2.text(x, v+2.5, str(v), ha="center", color="black", fontsize=10, fontweight="bold")
ax2.set_ylabel("累计首发高校数", fontsize=11, color="black")
ax2.set_ylim(0, 120)
ax2.tick_params(axis="y", labelcolor="black")
axL.set_title("（a）政策扩散时间曲线", fontsize=12, fontweight="bold", pad=8)
h1, l1 = axL.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
axL.legend(h1+h2, l1+l2, loc="upper left", fontsize=8.5, framealpha=0.9)

# ---------------- 右面板：首发队列成熟度演进 ----------------
co = ST["cohorts"]
ck = ["2023", "2024", "2025-2026"]
xA = [co[k]["A"] for k in ck]
xB = [co[k]["B"] for k in ck]
xC = [co[k]["C"] for k in ck]
xT = [co[k]["total"] for k in ck]
axR.plot(ck, xA, color="#C0392B", marker="o", ms=9, lw=2.4, ls="-",
        label="A 规则显性化", zorder=3)
axR.plot(ck, xB, color="#2E86C1", marker="s", ms=8, lw=2.4, ls="--",
        label="B 认知协同", zorder=3)
axR.plot(ck, xC, color="#27AE60", marker="^", ms=9, lw=2.4, ls=":",
        label="C 能力内化", zorder=3)
axR.plot(ck, xT, color="black", marker="D", ms=8, lw=2.6, ls="-.",
        label="综合", zorder=3)
for xx, yy in zip(ck, xA): axR.text(xx, yy+0.03, f"{yy:.3f}", ha="center", color="#C0392B", fontsize=8.5)
for xx, yy in zip(ck, xB): axR.text(xx, yy-0.05, f"{yy:.3f}", ha="center", color="#2E86C1", fontsize=8.5)
for xx, yy in zip(ck, xC): axR.text(xx, yy-0.06, f"{yy:.3f}", ha="center", color="#27AE60", fontsize=8.5)
for xx, yy in zip(ck, xT): axR.text(xx, yy+0.035, f"{yy:.3f}", ha="center", color="black", fontsize=8.5, fontweight="bold")
axR.set_xlabel("首发年份队列（越早 → 越晚）", fontsize=11)
axR.set_ylabel("维度均值（0–2分）", fontsize=11)
axR.set_ylim(0, 1.5)
axR.set_title("（b）首发队列治理成熟度演进", fontsize=12, fontweight="bold", pad=8)
axR.grid(color=GRID, zorder=0)
axR.legend(fontsize=8.5, loc="upper right", framealpha=0.9)

fig.suptitle("图1  政策扩散时间过程与首发时序的成熟度差异", fontsize=13, fontweight="bold", y=0.99)
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig(f"{OUT}/figure_combined_diffusion_cohort.png", bbox_inches="tight")
plt.close()
print("saved combined figure")
