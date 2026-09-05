# -*- coding: utf-8 -*-
"""为小论文生成两张无内嵌标题的插图（图题在 Word 中添加）：
图1 前三个主成分的子维度载荷矩阵热图；图2 K-means聚类散点图。
数据与计算逻辑完全复用 analysis_rq.py。"""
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

DIMS = ["A1","A2","A3","A4","B1","B2","B3","B4","C1","C2","C3","C4"]
DIM_NAMES = {"A1":"使用边界","A2":"披露要求","A3":"违规处罚","A4":"学科差异",
             "B1":"透明度","B2":"共识引导","B3":"争议处理","B4":"对话渠道",
             "C1":"教师素养","C2":"学生素养","C3":"支持体系","C4":"评估改革"}

A = json.load(open(os.path.join(BASE, "coderA_scores.json"), encoding="utf-8"))
unis = list(A.keys())
X = np.array([[A[u]["scores"][d] for d in DIMS] for u in unis], dtype=float)
Xs = (X - X.mean(0)) / X.std(0)

R = np.corrcoef(X, rowvar=False)
eigvals, eigvecs = np.linalg.eigh(R)
eigvals = eigvals[::-1]; eigvecs = eigvecs[:, ::-1]
loadings = eigvecs * np.sqrt(eigvals)
coords = Xs @ eigvecs[:, :2]

def kmeans(X, k, n_init=25, max_iter=300, seed=42):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(n_init):
        centers = X[rng.integers(len(X))][None, :].astype(float)
        d = np.sum((X - centers[0]) ** 2, 1)
        for _ in range(1, k):
            probs = d / d.sum()
            nxt = X[rng.choice(len(X), p=probs)]
            centers = np.vstack([centers, nxt])
            d = np.minimum(d, np.sum((X - nxt) ** 2, 1))
        for _ in range(max_iter):
            dist = np.linalg.norm(X[:, None, :] - centers[None, :, :], axis=2)
            labels = dist.argmin(1)
            newc = np.array([X[labels == j].mean(0) if np.any(labels == j) else centers[j]
                             for j in range(k)])
            if np.allclose(newc, centers):
                break
            centers = newc
        inertia = float(sum(np.sum((X[labels == j] - centers[j]) ** 2) for j in range(k)))
        if best is None or inertia < best[0]:
            best = (inertia, labels.copy(), centers.copy())
    return best

# 图1 载荷热图（无标题，Word 中另行加图题）
fig, ax = plt.subplots(figsize=(4.6, 5.6))
im = ax.imshow(loadings[:, :3], cmap="RdBu", vmin=-1, vmax=1, aspect="auto")
ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["PC1", "PC2", "PC3"])
ax.set_yticks(range(12)); ax.set_yticklabels([f"{d} {DIM_NAMES[d]}" for d in DIMS])
for i in range(12):
    for j in range(3):
        v = loadings[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                color="white" if abs(v) > 0.5 else "black", fontsize=8)
fig.colorbar(im, fraction=0.046, pad=0.04)
fig.tight_layout()
fig.savefig(os.path.join(BASE, "figures", "fig1_pca_loadings_notitle.png"), dpi=200)
plt.close(fig)

# 图2 聚类散点（无标题）
inertia, labels, centers = kmeans(Xs, 2)
fig, ax = plt.subplots(figsize=(5.6, 4.2))
cmap = plt.cm.tab10
for c in range(2):
    m = labels == c
    ax.scatter(coords[m, 0], coords[m, 1], s=34, color=cmap(c % 10),
               label=f"簇{c}", alpha=0.78, edgecolor="k", linewidth=0.3)
ax.set_xlabel("PC1"); ax.set_ylabel("PC2")
ax.legend(fontsize=8, title="政策模式簇")
fig.tight_layout()
fig.savefig(os.path.join(BASE, "figures", "fig2_cluster_scatter_notitle.png"), dpi=200)
plt.close(fig)

print("saved: figures/fig1_pca_loadings_notitle.png, figures/fig2_cluster_scatter_notitle.png")
print("簇0 n =", int((labels == 0).sum()), " 簇1 n =", int((labels == 1).sum()))
