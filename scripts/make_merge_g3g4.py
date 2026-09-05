# -*- coding: utf-8 -*-
"""重绘 图3(载荷热图) + 图4(K-means聚类散点) 合并图。
数据完全复用 analysis_rq.py 的 PCA 与 K-means 计算（手写、种子42）。"""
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
DS = json.load(open(os.path.join(BASE, "dataset_final.json"), encoding="utf-8"))
gmap = {d["uni"]: d["group"] for d in DS}
unis = list(A.keys())
X = np.array([[A[u]["scores"][d] for d in DIMS] for u in unis], dtype=float)
Xs = (X - X.mean(0)) / X.std(0)

R = np.corrcoef(X, rowvar=False)
eigvals, eigvecs = np.linalg.eigh(R)
eigvals = eigvals[::-1]; eigvecs = eigvecs[:, ::-1]
loadings = eigvecs * np.sqrt(eigvals)
coords = Xs @ eigvecs[:, :2]

# ---- 手写 K-means，k=2（与图4一致），种子42 ----
def kmeans(X, k, n_init=25, max_iter=300, seed=42):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(n_init):
        centers = X[rng.integers(len(X))][None, :].astype(float)
        dd = np.sum((X - centers[0]) ** 2, 1)
        for _ in range(1, k):
            probs = dd / dd.sum()
            nxt = X[rng.choice(len(X), p=probs)]
            centers = np.vstack([centers, nxt])
            dd = np.minimum(dd, np.sum((X - nxt) ** 2, 1))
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

_, labels, _ = kmeans(Xs, 2)

# ===== 合并图 =====
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.4),
                                gridspec_kw={"width_ratios": [1.0, 1.35]})
# 左：载荷热图（前3主成分）
im = ax1.imshow(loadings[:, :3], cmap="RdBu", vmin=-1, vmax=1, aspect="auto")
ax1.set_xticks([0, 1, 2]); ax1.set_xticklabels(["PC1", "PC2", "PC3"])
ax1.set_yticks(range(12)); ax1.set_yticklabels([f"{d} {DIM_NAMES[d]}" for d in DIMS], fontsize=9)
for i in range(12):
    for j in range(3):
        v = loadings[i, j]
        ax1.text(j, i, f"{v:.2f}", ha="center", va="center",
                 color="white" if abs(v) > 0.5 else "black", fontsize=8)
ax1.set_title("(a) 前三个主成分载荷矩阵", fontsize=12, pad=8)
fig.colorbar(im, ax=ax1, fraction=0.046, pad=0.04)

# 右：聚类散点
cmap = plt.cm.tab10
for c in range(2):
    m = labels == c
    name = "高成熟度簇 (n=%d)" % int(m.sum()) if c == 0 else "低完备度簇 (n=%d)" % int(m.sum())
    ax2.scatter(coords[m, 0], coords[m, 1], s=34, color=cmap(c % 10),
                label=name, alpha=0.78, edgecolor="k", linewidth=0.3)
ax2.set_xlabel("PC1"); ax2.set_ylabel("PC2")
ax2.set_title("(b) K-means 聚类散点 (k=2，按前两个主成分投影)", fontsize=12, pad=8)
ax2.legend(fontsize=9, title="政策模式簇")

fig.tight_layout()
out = os.path.join(BASE, "figures", "figure_pca_cluster_merged.png")
fig.savefig(out, dpi=150); plt.close(fig)
print("saved:", out)
print("簇规模:", int((labels==0).sum()), int((labels==1).sum()))
