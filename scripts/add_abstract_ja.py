#!/usr/bin/env python3
"""要旨の日本語訳を abstracts-ja.json に追加する。
使い方: python3 scripts/add_abstract_ja.py 訳.txt [fetch_abstracts.py の出力.json]
訳.txt の書き方:
  ### 論文id
  見出し｜本文        （見出しが無い段落は「｜本文」）
同じ id が既にあれば上書きする。"""
import json, os, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(root, "abstracts-ja.json")
try: data = json.load(open(path, encoding="utf-8"))
except FileNotFoundError: data = {"abstracts": {}}
src = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else {}

cur, n = None, 0
for line in open(sys.argv[1], encoding="utf-8"):
    line = line.strip()
    if not line: continue
    if line.startswith("### "):
        cur = line[4:].strip(); n += 1
        data["abstracts"][cur] = {"pmid": src.get(cur, {}).get("pmid", ""), "ja": []}
        continue
    if cur is None: continue
    lab, _, text = line.partition("｜") if "｜" in line else ("", "", line)
    data["abstracts"][cur]["ja"].append([lab.strip(), text.strip()])

data["abstracts"] = dict(sorted(data["abstracts"].items(), reverse=True))
json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(path, "a", encoding="utf-8").write("\n")
print(f"{n}件を追加（合計 {len(data['abstracts'])}件）")
