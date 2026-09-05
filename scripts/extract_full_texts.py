# -*- coding: utf-8 -*-
"""抽取 102 校政策全文（修复截断 bug）。

旧脚本 coding_script.py 第121行用  "—— 完整政策内容 ——(.*?)——————"  非贪婪正则，
只抓到第一个 "——————" 之前的内容；对含多份政策文档、被中间 "——————" 拼接的校，
会丢失后续文档（13/102 校被截到约一半）。

本脚本改为：取 "—— 完整政策内容 ——" 之后的全部内容，再剔除末尾 "检索说明/检索过程" 脚注块，
从而得到完整政策全文（含所有拼接文档）。
"""
import os, re, json, glob

BASE = "/Users/lijinkun/课题研究20260723"
DIR = os.path.join(BASE, "QS2027前100高校GenAI政策")
results = json.load(open(os.path.join(BASE, "coding_results.json"), encoding="utf-8"))

# 精确匹配：优先 rank_uni.txt 完全匹配；并列排名时按校名消歧（避免两校指向同一文件）
all_files = glob.glob(os.path.join(DIR, "*.txt"))

def find_file(rank, uni):
    exact = os.path.join(DIR, f"{rank:03d}_{uni}.txt")
    if os.path.exists(exact):
        return exact
    cands = [x for x in all_files if os.path.basename(x).startswith(f"{rank:03d}_")
             and uni in os.path.basename(x)]
    if cands:
        return cands[0]
    # 兜底：忽略零填充，按数字前缀+校名
    cands = [x for x in all_files if re.match(rf"{rank}_", os.path.basename(x))
             and uni in os.path.basename(x)]
    return cands[0] if cands else None

out = []
truncated_before = 0
for r in results:
    rank = r["rank"]
    f = find_file(rank, r["uni"])
    if not f:
        out.append({"rank": rank, "uni": r["uni"], "country": r["country"],
                    "full_text": "", "n_chars": 0, "found": False})
        continue
    content = open(f, encoding="utf-8").read()
    idx = content.find("—— 完整政策内容 ——")
    if idx < 0:
        out.append({"rank": rank, "uni": r["uni"], "country": r["country"],
                    "full_text": "", "n_chars": 0, "found": False})
        continue
    after = content[idx + len("—— 完整政策内容 ——"):]
    # 旧正则（非贪婪，到第一个——————）抽取长度，用于对比
    m_old = re.search(r"—— 完整政策内容 ——(.*?)——————", content, re.S)
    old_len = len(m_old.group(1)) if m_old else 0
    # 新策略：取全部 after，再剔除末尾检索说明/过程脚注
    full = re.split(r"检索说明|检索过程", after)[0].strip()
    full = re.sub(r"^——————\s*", "", full)  # 去掉头部可能的分隔符
    n_old, n_new = old_len, len(full)
    if n_old < n_new * 0.6:
        truncated_before += 1
    out.append({"rank": rank, "uni": r["uni"], "country": r["country"],
                "full_text": full, "n_chars": n_new, "found": n_new > 0})

json.dump(out, open(os.path.join(BASE, "policy_fulltext.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"已抽取 {len(out)} 校全文 -> policy_fulltext.json")
print(f"相较旧正则，{truncated_before} 校存在明显截断（新全文更长）")
# 抽样展示
for o in out[:2]:
    print(f"  {o['rank']:>3} {o['uni']:<12} n_chars={o['n_chars']} found={o['found']}")
