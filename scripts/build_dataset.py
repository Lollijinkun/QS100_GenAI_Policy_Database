# -*- coding: utf-8 -*-
"""构建统一数据集：解析102份txt政策档案 + 双人编码结果，生成 dataset.json"""
import os, re, json

BASE = "/Users/lijinkun/课题研究20260723"
DIR = os.path.join(BASE, "QS2027前100高校GenAI政策")
DIMS = ["A1","A2","A3","A4","B1","B2","B3","B4","C1","C2","C3","C4"]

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
GROUP_ORDER = ["美国", "英国", "中国（含香港）", "澳大利亚", "欧洲大陆",
               "东亚（日韩）", "加拿大", "新加坡", "其他"]

coding = json.load(open(os.path.join(BASE, "coding_results.json"), encoding="utf-8"))
coding_by_uni = {c["uni"]: c for c in coding}

def half(x):
    return round(x * 2) / 2

dataset = []
for fname in sorted(os.listdir(DIR)):
    if not fname.endswith(".txt"):
        continue
    content = open(os.path.join(DIR, fname), encoding="utf-8").read()
    rank = int(fname.split("_")[0])
    uni = fname[:-4].split("_", 1)[1]

    m = re.search(r"国家/地区：([^|]+)\|\s*区域：(\S+)", content)
    country = m.group(1).strip() if m else ""
    region = m.group(2).strip() if m else ""
    group = GROUP_MAP.get(country, "其他")

    m = re.search(r"发布日期[:：](.+)", content)
    date_line = m.group(1).strip() if m else ""
    years = sorted(set(int(y) for y in re.findall(r"(20\d{2})\s*年", date_line)))
    gy = [y for y in years if y >= 2023]
    first_year = gy[0] if gy else (years[0] if years else None)
    last_year = years[-1] if years else None

    m = re.search(r"发布机构[:：](.+)", content)
    org = m.group(1).strip() if m else ""

    m = re.search(r"官方文件名称[:：]\s*\n?(.+?)(?=\n政策模式)", content, re.S)
    docnames = re.findall(r"《([^》]+)》", m.group(1)) if m else []

    m = re.search(r"政策来源[:：]\s*\n?(.+?)(?=\n官方文件名称)", content, re.S)
    urls = re.findall(r"https?://\S+", m.group(1)) if m else []

    m = re.search(r"政策模式[:：](.+)", content)
    mode = m.group(1).strip() if m else "未明确"
    mode_main = mode.split("（")[0].strip()

    m = re.search(r"校内AI沙盒[:：]\s*(\S+)", content)
    sandbox = "是" if (m and m.group(1).startswith("是")) else "否"
    m = re.search(r"AI检测立场[:：]\s*(\S+)", content)
    detect = m.group(1).split("（")[0].strip() if m else "未明确"

    m = re.search(r"—— 完整政策内容 ——(.*?)——————", content, re.S)
    policy_text = m.group(1).strip() if m else ""
    found = "未检索到相关政策" not in policy_text[:300]

    c = coding_by_uni[uni]
    scores = {d: half((c["A"][d] + c["B"][d]) / 2) for d in DIMS}
    dimA = round(sum(scores[d] for d in DIMS[0:4]) / 4, 3)
    dimB = round(sum(scores[d] for d in DIMS[4:8]) / 4, 3)
    dimC = round(sum(scores[d] for d in DIMS[8:12]) / 4, 3)
    total = round((dimA + dimB + dimC) / 3, 3)

    # 适用范围：从政策正文解析覆盖人群
    scope = []
    if re.search(r"学生|student", policy_text, re.I): scope.append("学生")
    if re.search(r"本科", policy_text): scope.append("本科生")
    if re.search(r"研究生|硕士", policy_text): scope.append("研究生")
    if re.search(r"博士", policy_text): scope.append("博士生")
    if re.search(r"教师|教职|教学人员", policy_text): scope.append("教师")
    if re.search(r"科研|研究活动|研究人员", policy_text): scope.append("科研人员")
    if not found: scope = ["—"]
    elif not scope: scope = ["全校师生"]

    # 执行力度：以A1使用边界+A3违规处罚之和为代理指标
    if not found:
        enforcement = "未知"
    else:
        es = scores["A1"] + scores["A3"]
        enforcement = "强" if es >= 3 else ("中" if es >= 1.5 else "弱")

    # 核心内容提炼：取政策要点前5条并压缩
    pts = []
    for line in policy_text.split("\n"):
        line = line.strip()
        mm = re.match(r"^(?:\d+[\.、]|[-·•])\s*(.+)", line)
        if mm and len(mm.group(1)) > 15:
            pts.append(mm.group(1))
        if len(pts) >= 5:
            break
    core = [p[:110] + ("……" if len(p) > 110 else "") for p in pts]

    dataset.append({
        "rank": rank, "uni": uni, "country": country, "region": region, "group": group,
        "date_line": date_line, "first_year": first_year, "last_year": last_year,
        "org": org, "docnames": docnames, "urls": urls,
        "mode": mode, "mode_main": mode_main, "sandbox": sandbox, "detect": detect,
        "found": found, "scope": scope, "enforcement": enforcement,
        "scores": scores, "dimA": dimA, "dimB": dimB, "dimC": dimC, "total": total,
        "core": core,
    })

dataset.sort(key=lambda x: x["rank"])
json.dump(dataset, open(os.path.join(BASE, "dataset.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

from collections import Counter
print("高校数:", len(dataset))
print("分组分布:", dict(Counter(d["group"] for d in dataset)))
print("首年分布:", dict(Counter(d["first_year"] for d in dataset)))
print("政策模式:", dict(Counter(d["mode_main"] for d in dataset)))
print("执行力度:", dict(Counter(d["enforcement"] for d in dataset)))
print("无核心要点文件:", [d["uni"] for d in dataset if d["found"] and not d["core"]])
