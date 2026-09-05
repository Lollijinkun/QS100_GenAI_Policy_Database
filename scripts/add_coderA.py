# -*- coding: utf-8 -*-
"""增量写入 Coder-A（AI辅助初码）评分。用法：python3 add_coderA.py <<'JSON'
JSON 为 {uni: {"scores":{A1..C4}, "notes":{dim: 证据短语}}} 的字典。
合并写入 coderA_scores.json（已存在的校会被覆盖更新）。
"""
import os, json, sys
BASE = "/Users/lijinkun/课题研究20260723"
path = os.path.join(BASE, "coderA_scores.json")
db = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
new = json.loads(sys.stdin.read())
db.update(new)
json.dump(db, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"已写入 {len(new)} 校；Coder-A 累计 {len(db)} 校")
