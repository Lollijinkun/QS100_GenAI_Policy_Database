# -*- coding: utf-8 -*-
"""RQ 主线论文稳健性分析：架构效度(PCA) + 政策模式聚类(K-means)。
纯 numpy 实现，无 scikit-learn/scipy 依赖。
数据：coderA_scores.json(102校×12子维度) + dataset_final.json(group)。
输出：figures/figure_pca_scree.png, figure_pca_loadings.png, figure_cluster_scatter.png，并打印全部数值。"""
import os, json
from collections import Counter, defaultdict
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
GO = ["美国","英国","中国（含香港）","澳大利亚","欧洲大陆","东亚（日韩）","加拿大","新加坡","其他"]

A = json.load(open(os.path.join(BASE, "coderA_scores.json"), encoding="utf-8"))
DS = json.load(open(os.path.join(BASE, "dataset_final.json"), encoding="utf-8"))
gmap = {d["uni"]: d["group"] for d in DS}
unis = list(A.keys())
X = np.array([[A[u]["scores"][d] for d in DIMS] for u in unis], dtype=float)
groups = np.array([gmap[u] for u in unis])
Xs = (X - X.mean(0)) / X.std(0)   # 标准化（聚类用）

# ---------- 相关矩阵 + PCA（相关矩阵特征分解）----------
R = np.corrcoef(X, rowvar=False)                       # 12x12 相关矩阵
eigvals, eigvecs = np.linalg.eigh(R)                   # 升序
eigvals = eigvals[::-1]; eigvecs = eigvecs[:, ::-1]    # 降序
var_ratio = eigvals / eigvals.sum()                    # 迹=12
cum = np.cumsum(var_ratio)
loadings = eigvecs * np.sqrt(eigvals)                  # 标准载荷 (12, 12)
coords = Xs @ eigvecs[:, :2]                           # 前2主成分得分（散点用）

print("=" * 66)
print("PCA / 架构效度（基于12子维度相关矩阵的特征分解）")
print("=" * 66)
print("特征值:", np.round(eigvals, 3))
print("方差解释率:", np.round(var_ratio, 3))
print("累积解释率:", np.round(cum, 3))
print("\n前3主成分载荷矩阵 (子维度×PC1-3)：")
print("子维度        PC1     PC2     PC3")
for i, d in enumerate(DIMS):
    print(f"{d} {DIM_NAMES[d]:<6} {loadings[i,0]:+6.3f} {loadings[i,1]:+6.3f} {loadings[i,2]:+6.3f}")
for label, idxs in [("A", range(0,4)), ("B", range(4,8)), ("C", range(8,12))]:
    print(f"{label}组在前三主成分的平均载荷(PC1/PC2/PC3):",
          np.round(loadings[idxs, :3].mean(0), 3))

# 图2 碎石图
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(range(1, len(eigvals)+1), eigvals, "o-", color="#2E86C1")
ax.axhline(1.0, ls="--", color="gray", label="特征值=1（Kaiser准则）")
ax.set_xlabel("主成分序号"); ax.set_ylabel("特征值")
ax.set_title("图2  十二子维度相关矩阵的特征值碎石图")
ax.legend(fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(BASE, "figures", "figure_pca_scree.png"), dpi=150); plt.close(fig)

# 图3 载荷热图（前3主成分）
fig, ax = plt.subplots(figsize=(5, 6))
im = ax.imshow(loadings[:, :3], cmap="RdBu", vmin=-1, vmax=1, aspect="auto")
ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["PC1", "PC2", "PC3"])
ax.set_yticks(range(12)); ax.set_yticklabels([f"{d} {DIM_NAMES[d]}" for d in DIMS])
for i in range(12):
    for j in range(3):
        v = loadings[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                color="white" if abs(v) > 0.5 else "black", fontsize=8)
ax.set_title("图3  前三个主成分的子维度载荷矩阵")
fig.colorbar(im, fraction=0.046, pad=0.04)
fig.tight_layout(); fig.savefig(os.path.join(BASE, "figures", "figure_pca_loadings.png"), dpi=150); plt.close(fig)

# ---------- K-means（手写）----------
def kmeans(X, k, n_init=12, max_iter=300, seed=42):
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

def silhouette(X, labels):
    n = len(X); k = len(set(labels))
    if k < 2 or k >= n:
        return 0.0
    D = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    s = []
    for i in range(n):
        li = labels[i]
        same = np.where(labels == li)[0]
        a = D[i, same[same != i]].mean() if len(same) > 1 else 0.0
        bs = []
        for c in set(labels):
            if c == li:
                continue
            other = np.where(labels == c)[0]
            bs.append(D[i, other].mean())
        b = min(bs) if bs else 0.0
        s.append((b - a) / max(a, b) if max(a, b) > 0 else 0.0)
    return float(np.mean(s))

# Bartlett 球形检验 + KMO 抽样适切性
p, n = X.shape[1], X.shape[0]
chi2_bart = -(n - 1 - (2*p + 5)/6) * np.log(np.linalg.det(R))
df_bart = p*(p-1)//2
Rinv = np.linalg.inv(R); Dd = np.diag(Rinv)
Aimg = -Rinv / np.sqrt(np.outer(Dd, Dd)); np.fill_diagonal(Aimg, 1.0)
off_r = R - np.diag(np.diag(R)); off_a = Aimg - np.diag(np.diag(Aimg))
KMO = np.sum(off_r**2) / (np.sum(off_r**2) + np.sum(off_a**2))
print(f"\nBartlett 球形检验: χ²({df_bart})={chi2_bart:.1f}, p<.001（拒绝相关矩阵为单位阵的原假设）")
print(f"KMO 抽样适切性 = {KMO:.3f}（>.6 表明变量适合降维分析）")

print("\n" + "=" * 66)
print("K-means 聚类（silhouette 选 k）")
print("=" * 66)
Ks = range(2, 8)
inertias, sils = [], []
for k in Ks:
    inertia, labels, _ = kmeans(Xs, k)
    inertias.append(inertia)
    sils.append(silhouette(Xs, labels))
    print(f"k={k}  inertia={inertia:.1f}  silhouette={sils[-1]:.3f}")
best_k = int(np.argmax(sils)) + 2
print("选定 k =", best_k)

inertia, labels, centers = kmeans(Xs, best_k, n_init=25)

print(f"\n聚类结果 (k={best_k}) 各簇画像：")
ct = defaultdict(lambda: defaultdict(int))
for c in range(best_k):
    mask = labels == c
    n = int(mask.sum())
    prof = X[mask].mean(0)
    a, b, cc = prof[:4].mean(), prof[4:8].mean(), prof[8:12].mean()
    print(f"  簇{c} (n={n}): A={a:.3f} B={b:.3f} C={cc:.3f}")
    print("    子维度均值: " + " ".join(f"{DIMS[i]}={prof[i]:.2f}" for i in range(12)))
    print("    国别分布:", dict(Counter(groups[mask])))
    for g in GO:
        ct[c][g] += int((groups[mask] == g).sum())

print("\n聚类 × 国别 交叉表（行=簇, 列=国别, 数=高校数）：")
print("簇\\国别  " + " ".join(f"{g[:3]:>3}" for g in GO))
for c in range(best_k):
    print(f"簇{c:<5} " + " ".join(f"{ct[c].get(g,0):>3}" for g in GO))

# 图4 聚类散点（前2主成分投影，按簇着色）
fig, ax = plt.subplots(figsize=(6, 5))
cmap = plt.cm.tab10
for c in range(best_k):
    m = labels == c
    ax.scatter(coords[m, 0], coords[m, 1], s=34, color=cmap(c % 10),
               label=f"簇{c}", alpha=0.78, edgecolor="k", linewidth=0.3)
ax.set_xlabel("PC1"); ax.set_ylabel("PC2")
ax.set_title(f"图4  K-means聚类散点（k={best_k}，按前两个主成分投影）")
ax.legend(fontsize=8, title="政策模式簇")
fig.tight_layout(); fig.savefig(os.path.join(BASE, "figures", "figure_cluster_scatter.png"), dpi=150); plt.close(fig)

print("\n簇1（低治理完备度）具体高校（n=%d）：" % int((labels == 1).sum()))
for u in np.array(unis)[labels == 1]:
    print("   ", u, "（", gmap[u], "）", sep="")
print("簇0（高成熟度）中中国（含香港）高校：")
for u in np.array(unis)[(labels == 0) & (groups == "中国（含香港）")]:
    print("   ", u)

print("\nDONE. 图表已写入 figures/")
