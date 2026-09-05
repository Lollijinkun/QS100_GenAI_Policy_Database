# -*- coding: utf-8 -*-
"""复用 analysis_rq.py 的 PCA 计算，生成图2+图3的合并图（左碎石图 / 右载荷热图）。"""
import os, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

BASE = "/Users/lijinkun/课题研究20260723"
for fp in ["/System/Library/Fonts/PingFang.ttc",
           "/System/Library/Fonts/STHeiti Light.ttc",
           "/System/Library/Fonts/Hiragino Sans GB.ttc"]:
    try:
        font_manager.fontManager.addfont(fp)
    except Exception:
        pass
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Heiti SC", "Hiragino Sans GB",
                                    "Arial Unicode MS", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

DIMS = ["A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4"]
DIM_NAMES = {"A1": "使用边界", "A2": "披露要求", "A3": "违规处罚", "A4": "学科差异",
             "B1": "透明度", "B2": "共识引导", "B3": "争议处理", "B4": "对话渠道",
             "C1": "教师素养", "C2": "学生素养", "C3": "支持体系", "C4": "评估改革"}

A = json.load(open(os.path.join(BASE, "coderA_scores.json"), encoding="utf-8"))
DS = json.load(open(os.path.join(BASE, "dataset_final.json"), encoding="utf-8"))
gmap = {d["uni"]: d["group"] for d in DS}
unis = list(A.keys())
X = np.array([[A[u]["scores"][d] for d in DIMS] for u in unis], dtype=float)
Xs = (X - X.mean(0)) / X.std(0)

R = np.corrcoef(X, rowvar=False)
eigvals, eigvecs = np.linalg.eigh(R)
eigvals = eigvals[::-1]; eigvecs = eigvecs[:, ::-1]
loadings = eigvecs * np.sqrt(eigvals)

fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.5, 5.0), dpi=150)
# 左：特征值碎石图
axL.plot(range(1, len(eigvals) + 1), eigvals, "o-", color="#2E86C1")
axL.axhline(1.0, ls="--", color="gray", label="特征值=1（Kaiser准则）")
axL.set_xlabel("主成分序号"); axL.set_ylabel("特征值")
axL.set_title("（a）特征值碎石图")
axL.legend(fontsize=9)
# 右：前3主成分载荷热图
im = axR.imshow(loadings[:, :3], cmap="RdBu", vmin=-1, vmax=1, aspect="auto")
axR.set_xticks([0, 1, 2]); axR.set_xticklabels(["PC1", "PC2", "PC3"])
axR.set_yticks(range(12)); axR.set_yticklabels([f"{d} {DIM_NAMES[d]}" for d in DIMS])
for i in range(12):
    for j in range(3):
        v = loadings[i, j]
        axR.text(j, i, f"{v:.2f}", ha="center", va="center",
                 color="white" if abs(v) > 0.5 else "black", fontsize=8)
axR.set_title("（b）前三个主成分载荷矩阵")
fig.colorbar(im, ax=axR, fraction=0.046, pad=0.04)
fig.tight_layout()
out = os.path.join(BASE, "figures", "figure_pca_combined.png")
fig.savefig(out, dpi=150)
plt.close(fig)
print("saved:", out, "size=", os.path.getsize(out))
print("特征值:", np.round(eigvals, 3))
