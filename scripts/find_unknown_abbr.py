#!/usr/bin/env python3
"""papers.json / mine.json に出てくる略語のうち、glossary.json に無いものを一覧にする。
使い方: python3 scripts/find_unknown_abbr.py [論文id の前方一致 ...]
  例: python3 scripts/find_unknown_abbr.py 2026-12-05   （その日の論文だけ）
  引数なしなら全論文が対象。glossary.json の "ignore"（雑誌名・試験名など）は除外する。"""
import json, re, sys
from collections import defaultdict

g = json.load(open("glossary.json", encoding="utf-8"))
known = {k for t in g["terms"] for k in t.get("keys", [])}
ignore = set(g.get("ignore", []))
papers = json.load(open("papers.json", encoding="utf-8"))["papers"]
try:
    papers += json.load(open("mine.json", encoding="utf-8"))["papers"]
except Exception:
    pass
prefixes = sys.argv[1:]
FIELDS = ["titleJa", "summary", "clinical", "limitations", "whyChallenge", "related", "opposingNote", "design"]
TOKEN = re.compile(r"(?<![A-Za-z])([A-Z][A-Za-z0-9²₂\-]*[A-Z0-9²₂][A-Za-z0-9²₂]*)(?![A-Za-z])")
found = defaultdict(set)
for p in papers:
    if prefixes and not any(str(p.get("id", "")).startswith(x) for x in prefixes):
        continue
    o = p.get("opposing") or {}
    texts = [str(p.get(f, "")) for f in FIELDS] + [str(o.get("interpretation", "")), str(o.get("searched", ""))]
    texts += [str(it.get("point", "")) for it in o.get("items", [])]
    for m in TOKEN.findall(" ".join(texts)):
        m = m.rstrip("-")
        base = re.sub(r"\d+$", "", m) if re.search(r"[A-Z]{2,}\d+$", m) else m  # RCT2件 → RCT
        if base in known or m in known or base in ignore or m in ignore:
            continue
        if re.fullmatch(r"[A-Z]{1,2}\d{4,}.*|NCT\d+|CD\d+", m):  # 論文番号など
            continue
        found[base].add(p["id"])
for k in sorted(found):
    print(f"{k}\t{', '.join(sorted(found[k]))}")
