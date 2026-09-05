# -*- coding: utf-8 -*-
"""
以 Coder-A（AI 辅助初码，全102校）为分析基础，重建 dataset 与 stats。
保留 dataset.json 的全部元数据（group/first_year/mode/sandbox/detect/scope/org/urls/docnames/core/found），
仅将 scores/dimA/dimB/dimC/total/enforcement 替换为 Coder-A 口径并重算派生统计。
输出：dataset_final.json, stats_final.json，并打印所有需要回填进论文叙述的数字。
"""
import os, json
from statistics import mean

BASE = "/Users/lijinkun/课题研究20260723"
DIMS = ["A1","A2","A3","A4","B1","B2","B3","B4","C1","C2","C3","C4"]
A = DIMS[0:4]; B = DIMS[4:8]; C = DIMS[8:12]
GO = ["美国","英国","中国（含香港）","澳大利亚","欧洲大陆","东亚（日韩）","加拿大","新加坡","其他"]

ds = json.load(open(os.path.join(BASE,"dataset.json"),encoding="utf-8"))
ca = json.load(open(os.path.join(BASE,"coderA_scores.json"),encoding="utf-8"))

def r3(x): return round(x,3)

def enforcement(sc, found):
    if not found:
        return "未知"
    s = sc["A1"] + sc["A3"]
    if s >= 3: return "强"
    if s >= 1.5: return "中"
    return "弱"

# ---- 1) 构建新 dataset ----
new_ds = []
missing = []
for d in ds:
    uni = d["uni"]
    if uni not in ca:
        missing.append(uni); continue
    sc = dict(ca[uni]["scores"])
    # 口径统一：未检索到成文校级政策者（found=False，如巴黎文理研究大学、索邦大学）按论文既定规则各维度记0分。
    # 注：Coder-A 曾基于索邦的教学发展活动（CAPSULE/SCAI）给过0.417，此处为与"成文政策记0"口径一致而置0。
    if not d.get("found", True):
        sc = {k: 0.0 for k in DIMS}
    nd = dict(d)  # copy metadata
    nd["scores"] = {k: sc[k] for k in DIMS}
    nd["dimA"] = r3(mean(sc[k] for k in A))
    nd["dimB"] = r3(mean(sc[k] for k in B))
    nd["dimC"] = r3(mean(sc[k] for k in C))
    nd["total"] = r3(mean([nd["dimA"], nd["dimB"], nd["dimC"]]))
    nd["enforcement"] = enforcement(sc, d.get("found", True))
    new_ds.append(nd)
if missing:
    print("!! Coder-A 缺学校:", missing)

# ---- 2) 重算派生统计 ----
def dim_mean(schools, key):  # key in dimA/dimB/dimC/total
    return r3(mean(s[key] for s in schools))

def subdim_mean(schools, dim):
    return r3(mean(s["scores"][dim] for s in schools))

stats = {}
stats["overall"] = {"n": len(new_ds),
                    "A": dim_mean(new_ds,"dimA"), "B": dim_mean(new_ds,"dimB"),
                    "C": dim_mean(new_ds,"dimC"), "total": dim_mean(new_ds,"total")}
stats["subdim_means"] = {d: subdim_mean(new_ds, d) for d in DIMS}

# groups
groups = {}
for g in GO:
    schools = [s for s in new_ds if s["group"] == g]
    if not schools:
        continue
    groups[g] = {"n": len(schools),
                 "A": dim_mean(schools,"dimA"), "B": dim_mean(schools,"dimB"),
                 "C": dim_mean(schools,"dimC"), "total": dim_mean(schools,"total"),
                 "sandbox_yes": sum(1 for s in schools if s["sandbox"]=="是"),
                 "found": sum(1 for s in schools if s.get("found",True))}
stats["groups"] = groups

# Pearson corr among dimA/dimB/dimC
def pearson(xs, ys):
    n=len(xs); mx=mean(xs); my=mean(ys)
    cov=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    vx=sum((x-mx)**2 for x in xs); vy=sum((y-my)**2 for y in ys)
    return r3(cov/((vx**0.5)*(vy**0.5))) if vx>0 and vy>0 else 0.0
As=[s["dimA"] for s in new_ds]; Bs=[s["dimB"] for s in new_ds]; Cs=[s["dimC"] for s in new_ds]
stats["corr"] = {"AB": pearson(As,Bs), "AC": pearson(As,Cs), "BC": pearson(Bs,Cs)}

# metadata-driven distributions：这些与分数无关，直接沿用旧 stats.json 的干净口径，保证正文百分比一致
_old = json.load(open(os.path.join(BASE,"stats.json"),encoding="utf-8"))
for _k in ["mode","sandbox","detect","year_total","year_none","year_by_group","detect_by_group"]:
    if _k in _old:
        stats[_k] = _old[_k]
# enforcement 为分数衍生（A1+A3），须重算
def dist(field):
    out={}
    for s in new_ds: out[s[field]] = out.get(s[field],0)+1
    return out
stats["enforcement"] = dist("enforcement")

# cohorts (by first_year)
def cohort_key(fy):
    if fy==2023: return "2023"
    if fy==2024: return "2024"
    return "2025-2026"
cohorts={}; cohort_subdims={}
for ck in ["2023","2024","2025-2026"]:
    schools=[s for s in new_ds if cohort_key(s.get("first_year"))==ck]
    cohorts[ck]={"n":len(schools),
                 "A":dim_mean(schools,"dimA") if schools else 0,
                 "B":dim_mean(schools,"dimB") if schools else 0,
                 "C":dim_mean(schools,"dimC") if schools else 0,
                 "total":dim_mean(schools,"total") if schools else 0}
    cohort_subdims[ck]={d: (subdim_mean(schools,d) if schools else 0) for d in DIMS}
stats["cohorts"]=cohorts; stats["cohort_subdims"]=cohort_subdims

# top10 / china
top10 = sorted(new_ds, key=lambda s:-s["total"])[:10]
stats["top10"]=[{"uni":s["uni"],"group":s["group"],"rank":s["rank"],
                 "A":s["dimA"],"B":s["dimB"],"C":s["dimC"],"total":s["total"]} for s in top10]
china=[s for s in new_ds if s["group"]=="中国（含香港）"]
china=sorted(china,key=lambda s:-s["total"])
stats["china"]=[{"uni":s["uni"],"rank":s["rank"],"A":s["dimA"],"B":s["dimB"],"C":s["dimC"],
                 "total":s["total"],"first_year":s.get("first_year"),"mode":s["mode"]} for s in china]

# ---- 3) 写出 ----
json.dump(new_ds, open(os.path.join(BASE,"dataset_final.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(stats, open(os.path.join(BASE,"stats_final.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- 4) 打印关键数字（供回填叙述） ----
print("== overall ==", stats["overall"])
print("\n== subdim_means =="); 
for d in DIMS: print(f"  {d}: {stats['subdim_means'][d]}")
print("\n== groups (9) ==")
for g in GO:
    if g in groups: print(f"  {g}: n={groups[g]['n']} A={groups[g]['A']} B={groups[g]['B']} C={groups[g]['C']} total={groups[g]['total']} sandbox_yes={groups[g]['sandbox_yes']}")
print("\n== corr ==", stats["corr"])
print("== enforcement ==", stats["enforcement"])
print("== mode ==", stats["mode"], "== sandbox ==", stats["sandbox"], "== detect ==", stats["detect"])
print("== year_total ==", stats["year_total"])
print("\n== cohorts =="); 
for ck in ["2023","2024","2025-2026"]: print(f"  {ck}: {cohorts[ck]}")
print("\n== top10 ==")
for t in stats["top10"]: print(f"  {t['uni']} [{t['group']}] rank{t['rank']} A={t['A']} B={t['B']} C={t['C']} total={t['total']}")
print("\n== china (含香港) ==")
for t in stats["china"]: print(f"  {t['uni']} rank{t['rank']} A={t['A']} B={t['B']} C={t['C']} total={t['total']} fy={t['first_year']}")
# 索邦 / PSL 核查
print("\n== 零分/未检索校核查 ==")
for s in new_ds:
    if not s.get("found",True) or s["total"]==0:
        print(f"  {s['uni']}: found={s.get('found')} total={s['total']} A={s['dimA']} B={s['dimB']} C={s['dimC']}")
print("\nsaved dataset_final.json + stats_final.json")
