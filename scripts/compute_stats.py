# -*- coding: utf-8 -*-
"""计算论文与报告所需的全部统计数据，输出 stats.json"""
import os, json, math
from collections import Counter

BASE = "/Users/lijinkun/课题研究20260723"
ds = json.load(open(os.path.join(BASE, "dataset.json"), encoding="utf-8"))
DIMS = ["A1","A2","A3","A4","B1","B2","B3","B4","C1","C2","C3","C4"]
GO = ["美国","英国","中国（含香港）","澳大利亚","欧洲大陆","东亚（日韩）","加拿大","新加坡","其他"]

def mean(xs):
    return round(sum(xs)/len(xs), 3) if xs else None

def pearson(x, y):
    n = len(x)
    mx, my = sum(x)/n, sum(y)/n
    cov = sum((a-mx)*(b-my) for a, b in zip(x, y))
    vx = sum((a-mx)**2 for a in x)
    vy = sum((b-my)**2 for b in y)
    return round(cov/math.sqrt(vx*vy), 3) if vx*vy > 0 else 0

S = {}

# 1. 全样本三维均值与12子维度均值
S["overall"] = {
    "n": len(ds),
    "A": mean([d["dimA"] for d in ds]),
    "B": mean([d["dimB"] for d in ds]),
    "C": mean([d["dimC"] for d in ds]),
    "total": mean([d["total"] for d in ds]),
}
S["subdim_means"] = {d: mean([u["scores"][d] for u in ds]) for d in DIMS}

# 2. 分组均值
S["groups"] = {}
for g in GO:
    sub = [d for d in ds if d["group"] == g]
    S["groups"][g] = {
        "n": len(sub),
        "A": mean([d["dimA"] for d in sub]),
        "B": mean([d["dimB"] for d in sub]),
        "C": mean([d["dimC"] for d in sub]),
        "total": mean([d["total"] for d in sub]),
        "sandbox_yes": sum(1 for d in sub if d["sandbox"] == "是"),
        "found": sum(1 for d in sub if d["found"]),
    }

# 3. 维度间Pearson相关
A = [d["dimA"] for d in ds]; B = [d["dimB"] for d in ds]; C = [d["dimC"] for d in ds]
S["corr"] = {"AB": pearson(A, B), "AC": pearson(A, C), "BC": pearson(B, C)}

# 4. 政策模式 / 沙盒 / 检测立场 / 执行力度分布
S["mode"] = dict(Counter(d["mode_main"] for d in ds))
S["sandbox"] = dict(Counter(d["sandbox"] for d in ds))
S["detect"] = dict(Counter(d["detect"] for d in ds))
S["enforcement"] = dict(Counter(d["enforcement"] for d in ds))

# 5. 时间序列：首次发布年份 × 地区矩阵
YEARS = [2023, 2024, 2025, 2026]
S["year_total"] = {y: sum(1 for d in ds if d["first_year"] == y) for y in YEARS}
S["year_none"] = sum(1 for d in ds if not d["first_year"])
S["year_by_group"] = {}
for g in GO:
    sub = [d for d in ds if d["group"] == g]
    S["year_by_group"][g] = {y: sum(1 for d in sub if d["first_year"] == y) for y in YEARS}

# 6. 队列分析：按首次发布年份分组的三维均值（2025-2026合并）
def cohort(yrs):
    return [d for d in ds if d["first_year"] in yrs]
S["cohorts"] = {}
for label, yrs in [("2023", [2023]), ("2024", [2024]), ("2025-2026", [2025, 2026])]:
    sub = cohort(yrs)
    S["cohorts"][label] = {
        "n": len(sub),
        "A": mean([d["dimA"] for d in sub]),
        "B": mean([d["dimB"] for d in sub]),
        "C": mean([d["dimC"] for d in sub]),
        "total": mean([d["total"] for d in sub]),
    }
# 各队列12子维度均值（用于趋势深挖）
S["cohort_subdims"] = {}
for label, yrs in [("2023", [2023]), ("2024", [2024]), ("2025-2026", [2025, 2026])]:
    sub = cohort(yrs)
    S["cohort_subdims"][label] = {d: mean([u["scores"][d] for u in sub]) for d in DIMS}

# 7. TOP10高校 & 中国高校明细
S["top10"] = [{"uni": d["uni"], "group": d["group"], "rank": d["rank"],
               "A": d["dimA"], "B": d["dimB"], "C": d["dimC"], "total": d["total"]}
              for d in sorted(ds, key=lambda x: -x["total"])[:10]]
S["china"] = [{"uni": d["uni"], "rank": d["rank"], "A": d["dimA"], "B": d["dimB"],
               "C": d["dimC"], "total": d["total"], "first_year": d["first_year"],
               "mode": d["mode_main"]}
              for d in ds if d["group"] == "中国（含香港）"]

# 8. 各组检测立场分布
S["detect_by_group"] = {}
for g in GO:
    sub = [d for d in ds if d["group"] == g]
    S["detect_by_group"][g] = dict(Counter(d["detect"] for d in sub))

json.dump(S, open(os.path.join(BASE, "stats.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(json.dumps(S, ensure_ascii=False, indent=1)[:3000])
