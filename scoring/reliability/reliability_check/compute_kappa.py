# -*- coding: utf-8 -*-
"""步骤3：计算编码者甲（原脚本A列，主编码）与编码者乙（独立编码）在30样本上的真实一致性。"""
import os, json
from collections import Counter

OUT = "/Users/lijinkun/课题研究20260723/reliability_check"
c1 = json.load(open(os.path.join(OUT, "coder1_reference.json"), encoding="utf-8"))
c2 = json.load(open(os.path.join(OUT, "coder2_scores.json"), encoding="utf-8"))

DIMS = ["A1","A2","A3","A4","B1","B2","B3","B4","C1","C2","C3","C4"]
VALS = [0, 0.5, 1, 1.5, 2]
MAXD = 2.0

def weighted_kappa(a, b, linear=True):
    n = len(a)
    ca, cb = Counter(a), Counter(b)
    pa = {v: ca.get(v,0)/n for v in VALS}
    pb = {v: cb.get(v,0)/n for v in VALS}
    num = den = 0.0
    for i in VALS:
        for j in VALS:
            if linear:
                w = abs(i-j)/MAXD
            else:
                w = 0 if i==j else 1
            oij = sum(1 for x,y in zip(a,b) if x==i and y==j)/n
            eij = pa[i]*pb[j]
            num += w*oij
            den += w*eij
    return 1 - num/den if den else 1.0

# 对齐顺序
uni_order = [x["uni"] for x in c1]
a1 = {x["uni"]: x for x in c1}

per_dim_c1, per_dim_c2 = {}, {}
for d in DIMS:
    per_dim_c1[d] = [a1[u][d] for u in uni_order]
    per_dim_c2[d] = [c2[u][d] for u in uni_order]

print("="*78)
print("逐维度一致性（30样本，线性加权Cohen's Kappa + 一致率）")
print("="*78)
print(f"{'维度':<6}{'C1均值':>8}{'C2均值':>8}{'加权κ':>9}{'名义κ':>9}{'完全一致':>10}{'±0.5一致':>10}")
kappas = {}
for d in DIMS:
    k_lin = weighted_kappa(per_dim_c1[d], per_dim_c2[d], linear=True)
    k_nom = weighted_kappa(per_dim_c1[d], per_dim_c2[d], linear=False)
    exact = sum(1 for x,y in zip(per_dim_c1[d], per_dim_c2[d]) if x==y)/30
    within = sum(1 for x,y in zip(per_dim_c1[d], per_dim_c2[d]) if abs(x-y)<=0.5)/30
    m1 = sum(per_dim_c1[d])/30; m2 = sum(per_dim_c2[d])/30
    kappas[d] = k_lin
    print(f"{d:<6}{m1:>8.3f}{m2:>8.3f}{k_lin:>9.3f}{k_nom:>9.3f}{exact:>9.1%}{within:>9.1%}")

# 总体
all_c1 = [a1[u][d] for u in uni_order for d in DIMS]
all_c2 = [c2[u][d] for u in uni_order for d in DIMS]
k_overall_lin = weighted_kappa(all_c1, all_c2, linear=True)
k_overall_nom = weighted_kappa(all_c1, all_c2, linear=False)
exact_all = sum(1 for x,y in zip(all_c1, all_c2) if x==y)/len(all_c1)
within_all = sum(1 for x,y in zip(all_c1, all_c2) if abs(x-y)<=0.5)/len(all_c1)
print("-"*78)
print(f"{'总体':<6}{sum(all_c1)/len(all_c1):>8.3f}{sum(all_c2)/len(all_c2):>8.3f}{k_overall_lin:>9.3f}{k_overall_nom:>9.3f}{exact_all:>9.1%}{within_all:>9.1%}")
print("="*78)

# 分歧清单（用于共识裁决）
print("\n分歧项（C1≠C2，按维度）:")
disagreements = []
for u in uni_order:
    for d in DIMS:
        x, y = a1[u][d], c2[u][d]
        if x != y:
            disagreements.append((u, d, x, y))
            print(f"  {u:<14}{d:<5} C1={x}  C2={y}  Δ={y-x:+.1f}")
print(f"\n分歧总数: {len(disagreements)} / {30*12} = {len(disagreements)/360:.1%}")

# 保存Kappa结果
res = {
    "n_sample": 30,
    "per_dim_linear_kappa": {d: round(kappas[d],3) for d in DIMS},
    "per_dim_mean_c1": {d: round(sum(per_dim_c1[d])/30,3) for d in DIMS},
    "per_dim_mean_c2": {d: round(sum(per_dim_c2[d])/30,3) for d in DIMS},
    "overall_linear_kappa": round(k_overall_lin,3),
    "overall_nominal_kappa": round(k_overall_nom,3),
    "exact_agreement": round(exact_all,3),
    "within_half_agreement": round(within_all,3),
    "n_disagreements": len(disagreements),
}
json.dump(res, open(os.path.join(OUT, "kappa_result.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\n已保存 kappa_result.json")
