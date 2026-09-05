# -*- coding: utf-8 -*-
"""
计算 Coder-A（本研究的 AI 辅助初码，全102校）与 Coder-B（另一个大模型的独立复码，
30校分层抽样）之间的【线性加权 Cohen's Kappa】。
注意：这是 INTER-MODEL CONSISTENCY（跨模型一致性）检验，不是人工验证。
"""
import json, sys

DIMS = ['A1','A2','A3','A4','B1','B2','B3','B4','C1','C2','C3','C4']
SCALE = [0, 0.5, 1, 1.5, 2]          # 有序类别
MAXD = 2.0                            # 最大分值差（用于线性权重归一）

def load(path):
    return json.load(open(path, encoding='utf-8'))

def weight(i, j):
    # 线性一致权重：完全相同=1，最大分值差(0 vs 2)=0
    # 标准 linear-weighted kappa 用"一致权重"而非"分歧权重"
    return 1.0 - abs(SCALE[i] - SCALE[j]) / MAXD

def linear_weighted_kappa(a_list, b_list):
    # a_list, b_list: 同长度的分数列表（取值于 SCALE）
    n = len(a_list)
    # 类别索引
    ai = [SCALE.index(x) for x in a_list]
    bi = [SCALE.index(x) for x in b_list]
    # 混淆矩阵 O
    O = [[0]*len(SCALE) for _ in range(len(SCALE))]
    for x, y in zip(ai, bi):
        O[x][y] += 1
    # 加权观察一致度 Po
    Po = sum(O[i][j] * weight(i, j) for i in range(len(SCALE)) for j in range(len(SCALE))) / n
    # 期望一致度 Pe
    row = [sum(O[i]) for i in range(len(SCALE))]
    col = [sum(O[i][j] for i in range(len(SCALE))) for j in range(len(SCALE))]
    Pe = sum(weight(i, j) * (row[i]/n) * (col[j]/n)
             for i in range(len(SCALE)) for j in range(len(SCALE)))
    kappa = (Po - Pe) / (1 - Pe) if (1 - Pe) != 0 else 1.0
    return kappa, Po, Pe

def main():
    coderA_path = 'coderA_scores.json'
    coderB_path = sys.argv[1] if len(sys.argv) > 1 else 'coderB_package/coderB_result.json'
    A = load(coderA_path)
    B = load(coderB_path)

    common = [u for u in B if u in A]
    missing = [u for u in B if u not in A]
    if missing:
        print('!! Coder-B 中有学校不在 Coder-A:', missing)
    print(f'== 跨模型一致性检验 (Coder-A vs Coder-B) ==')
    print(f'共同学校数: {len(common)}')

    # 总体
    a_all, b_all = [], []
    for u in common:
        for d in DIMS:
            a_all.append(A[u]['scores'][d])
            b_all.append(B[u]['scores'][d])
    k_overall, Po, Pe = linear_weighted_kappa(a_all, b_all)
    # 名义（不加权）
    exact = sum(1 for a, b in zip(a_all, b_all) if a == b)
    within05 = sum(1 for a, b in zip(a_all, b_all) if abs(a-b) <= 0.5)
    # 名义 kappa (unweighted, 0/1 一致)
    nom_a = [1 if a == b else 0 for a, b in zip(a_all, b_all)]
    nom_k, _, _ = linear_weighted_kappa(nom_a, nom_a)  # 占位，下面单独算
    # 名义 kappa 用标准公式：类别只有 一致/不一致 两类
    n = len(a_all)
    Po_nom = exact / n
    # 期望：a 的边缘分布 * b 的边缘分布 在"一致"上
    from collections import Counter
    ca, cb = Counter(a_all), Counter(b_all)
    Pe_nom = sum((ca[v]/n)*(cb[v]/n) for v in set(list(ca)+list(cb)))
    kappa_nom = (Po_nom - Pe_nom)/(1 - Pe_nom)

    print(f'线性加权 Cohen κ (overall): {k_overall:.3f}')
    print(f'名义 Cohen κ (exact-match) : {kappa_nom:.3f}')
    print(f'完全一致率: {exact/n*100:.1f}%    ±0.5 一致率: {within05/n*100:.1f}%')

    print('\n-- 各子维度线性加权 κ --')
    per = {}
    for d in DIMS:
        a_d = [A[u]['scores'][d] for u in common]
        b_d = [B[u]['scores'][d] for u in common]
        kd, _, _ = linear_weighted_kappa(a_d, b_d)
        per[d] = kd
        print(f'  {d}: κ={kd:+.3f}')

    # 维度组均值
    A_dims, B_dims, C_dims = DIMS[:4], DIMS[4:8], DIMS[8:12]
    print('\n-- 维度组 κ --')
    for name, grp in [('A',A_dims),('B',B_dims),('C',C_dims)]:
        ks = [per[d] for d in grp]
        print(f'  {name}: mean κ = {sum(ks)/len(ks):+.3f}  ({", ".join(f"{d}={per[d]:+.2f}" for d in grp)})')

    # 一致性判定
    def band(k):
        if k < 0: return 'poor (负值)'
        if k < 0.2: return 'slight'
        if k < 0.4: return 'fair'
        if k < 0.6: return 'moderate'
        if k < 0.8: return 'substantial'
        return 'almost perfect'
    print(f'\n总体判定: {band(k_overall)}（同一模型家族·盲编码·AI-AI，非人工验证）')

    # A vs B 系统偏差方向（均值差）
    print('\n-- A/B 各维度均值与系统偏差 (正值=Coder-A更高) --')
    for d in DIMS:
        ma = sum(A[u]['scores'][d] for u in common)/len(common)
        mb = sum(B[u]['scores'][d] for u in common)/len(common)
        print(f'  {d}: A={ma:.2f}  B={mb:.2f}  (A-B={ma-mb:+.2f})')

    # 输出建议披露语（如实：同一模型家族·盲编码·AI-AI，非不同家族、非人工）
    disc = (
        f"本研究采用盲编码者间一致性检验评估编码稳健性：编码者甲为基于本研究的 AI 辅助初码（全 102 校），"
        f"编码者乙为同一模型家族、经盲处理（编码全程不接触编码者甲结果）的第二 AI 编码代理，"
        f"对 30 校分层样本独立复码；线性加权 Cohen's κ = {k_overall:.2f}（{band(k_overall)}），"
        f"完全一致率 {exact/n*100:.1f}%、±0.5 分一致率 {within05/n*100:.1f}%。"
        f"须明确：该 κ 反映同一模型家族下两个盲编码 AI 代理之间的一致性，"
        f"既非同族之外的跨模型验证，更不能等同独立人类复码；两代理可能共享训练分布带来的系统性偏差，"
        f"本研究未纳入人工复码，相关结论的稳健性须审慎对待，后续宜补充人类复码或异构模型交叉验证。"
    )
    print('\n== 建议论文披露语（须如实写入方法/局限） ==')
    print(disc)

    # 保存结果
    out = {
        'type': 'same-model-family blind AI-AI inter-coder consistency, NOT cross-family, NOT human verification',
        'n_common': len(common),
        'kappa_linear_overall': round(k_overall, 3),
        'kappa_nominal': round(kappa_nom, 3),
        'exact_agreement': round(exact/n, 3),
        'within_05_agreement': round(within05/n, 3),
        'per_dim': {d: round(per[d], 3) for d in DIMS},
        'band': band(k_overall),
        'disclosure_zh': disc,
    }
    json.dump(out, open('kappa_coderB_result.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n>> 已保存 kappa_coderB_result.json')

if __name__ == '__main__':
    main()
