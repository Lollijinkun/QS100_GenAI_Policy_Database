# -*- coding: utf-8 -*-
"""步骤1：分层抽样30%可靠性样本，并导出其政策原文供编码者乙独立编码。"""
import os, re, json, random

BASE = "/Users/lijinkun/课题研究20260723"
DIR = os.path.join(BASE, "QS2027前100高校GenAI政策")
OUT = os.path.join(BASE, "reliability_check")
os.makedirs(OUT, exist_ok=True)

coding = json.load(open(os.path.join(BASE, "coding_results.json"), encoding="utf-8"))
coding_by_uni = {c["uni"]: c for c in coding}

# 与 build_dataset.py 一致的分组映射（论文九大分组）
GROUP_MAP = {
    "美国": "美国", "英国": "英国",
    "中国": "中国（含香港）", "中国香港": "中国（含香港）",
    "澳大利亚": "澳大利亚", "加拿大": "加拿大", "新加坡": "新加坡",
    "日本": "东亚（日韩）", "韩国": "东亚（日韩）",
    "法国": "欧洲大陆", "德国": "欧洲大陆", "瑞士": "欧洲大陆", "瑞典": "欧洲大陆",
    "荷兰": "欧洲大陆", "爱尔兰": "欧洲大陆", "比利时": "欧洲大陆",
    "意大利": "欧洲大陆", "丹麦": "欧洲大陆",
    "沙特阿拉伯": "其他", "马来西亚": "其他", "阿根廷": "其他",
    "新西兰": "其他", "中国台湾": "其他",
}
GO = ["美国","英国","中国（含香港）","澳大利亚","欧洲大陆","东亚（日韩）","加拿大","新加坡","其他"]

# 仅纳入已检索到政策的高校（found=True）
found = [c for c in coding if c["found"]]
print("已检索到政策的高校数:", len(found))
by_group = {g: [] for g in GO}
for c in found:
    g = GROUP_MAP.get(c["country"], "其他")
    by_group[g].append(c)
print("按论文九大分组分布:")
for g in GO:
    print(f"  {g}: {len(by_group[g])}")

# 分层比例分配：目标30所
TARGET = 30
# 计算每组配额
counts = {g: len(by_group.get(g, [])) for g in GO}
total = sum(counts.values())
alloc = {}
remain = TARGET
# 先按floor分配，再按余数补足
raw = {g: counts[g] * TARGET / total for g in GO}
floor_alloc = {g: int(raw[g]) for g in GO}
remain = TARGET - sum(floor_alloc.values())
# 按小数部分从大到小补足
frac_order = sorted(GO, key=lambda g: raw[g]-floor_alloc[g], reverse=True)
for i in range(remain):
    floor_alloc[frac_order[i]] += 1
alloc = floor_alloc
print("配额:", alloc, "合计:", sum(alloc.values()))

random.seed(20260822)
sample = []
for g in GO:
    items = by_group.get(g, [])
    k = alloc.get(g, 0)
    if k > 0 and items:
        k = min(k, len(items))
        picked = random.sample(items, k)
        sample.extend(picked)

print("实际抽样数:", len(sample))

# 导出政策原文（与coding_script.py中column A使用的证据基一致：完整政策内容，去掉检索说明）
def extract_policy_text(content):
    m = re.search(r"—— 完整政策内容 ——(.*?)——————", content, re.S)
    pt = m.group(1) if m else ""
    pt = re.split(r"检索说明|检索过程", pt)[0]
    return pt.strip()

# 建立 uni -> 文件名
files = {f[:-4].split("_",1)[1]: f for f in os.listdir(DIR) if f.endswith(".txt")}

records = []
for c in sample:
    uni = c["uni"]
    fname = files.get(uni)
    if not fname:
        continue
    content = open(os.path.join(DIR, fname), encoding="utf-8").read()
    pt = extract_policy_text(content)
    records.append({"uni": uni, "groupp": GROUP_MAP.get(c["country"], "其他"), "rank": c["rank"], "policy_text": pt})

# 写出合并原文（供人工/独立编码阅读）
with open(os.path.join(OUT, "sample_policy_texts.txt"), "w", encoding="utf-8") as f:
    for r in records:
        f.write(f"\n{'='*80}\n")
        f.write(f"【{r['rank']:03d}】{r['uni']}  （{r['groupp']}）\n")
        f.write(f"{'='*80}\n")
        f.write(r["policy_text"])
        f.write("\n")

# 写出样本清单（含原scripts A列，但编码者乙编码时不应看，故单独保存为coder1_reference.json供事后比对）
json.dump([{"uni": r["uni"], "groupp": r["groupp"], "rank": r["rank"],
            "A1": coding_by_uni[r["uni"]]["A"]["A1"], "A2": coding_by_uni[r["uni"]]["A"]["A2"],
            "A3": coding_by_uni[r["uni"]]["A"]["A3"], "A4": coding_by_uni[r["uni"]]["A"]["A4"],
            "B1": coding_by_uni[r["uni"]]["A"]["B1"], "B2": coding_by_uni[r["uni"]]["A"]["B2"],
            "B3": coding_by_uni[r["uni"]]["A"]["B3"], "B4": coding_by_uni[r["uni"]]["A"]["B4"],
            "C1": coding_by_uni[r["uni"]]["A"]["C1"], "C2": coding_by_uni[r["uni"]]["A"]["C2"],
            "C3": coding_by_uni[r["uni"]]["A"]["C3"], "C4": coding_by_uni[r["uni"]]["A"]["C4"]}
           for r in records],
          open(os.path.join(OUT, "coder1_reference.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# 样本清单（不含分值）
json.dump([{"uni": r["uni"], "groupp": r["groupp"], "rank": r["rank"]} for r in records],
          open(os.path.join(OUT, "sample_list.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

print("样本名单:", [r["uni"] for r in records])
print("已写出 sample_policy_texts.txt / coder1_reference.json / sample_list.json")
