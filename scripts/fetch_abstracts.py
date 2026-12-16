#!/usr/bin/env python3
"""日本語訳がまだない論文の英語要旨を PubMed から取ってくる（翻訳の下準備）。
使い方: python3 scripts/fetch_abstracts.py [id ...] > 出力.json
  id を省略すると、abstracts-ja.json にまだ無い論文すべて。
出力: {id: {"pmid": "...", "en": [[見出し, 本文], ...]}}"""
import json, re, sys, time, urllib.parse, urllib.request, os
import xml.etree.ElementTree as ET

E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(name, key, default):
    try: return json.load(open(os.path.join(root, name), encoding="utf-8")).get(key, default)
    except FileNotFoundError: return default
papers = load("papers.json", "papers", []) + load("mine.json", "papers", [])
done = load("abstracts-ja.json", "abstracts", {})
want = set(sys.argv[1:])

def get(url, tries=4):
    for i in range(tries):
        try: return urllib.request.urlopen(url, timeout=40).read()
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(2 * (i + 1))

def ids(p):
    u = urllib.parse.unquote(p.get("url") or "")
    m = re.search(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)", u)
    pmid = m.group(1) if m else str(p.get("pmid") or "")
    m = re.search(r"10\.\d{4,9}/[^\s?#\"<>]+", u)
    doi = re.sub(r"[.,;)\]]+$", "", m.group(0)) if m else ""
    return pmid, doi

target = {}
for p in papers:
    if (want and p["id"] not in want) or (not want and p["id"] in done): continue
    pmid, doi = ids(p)
    if not pmid and doi:
        try:
            r = json.loads(get(E + "esearch.fcgi?db=pubmed&retmode=json&term=" + urllib.parse.quote(doi + "[doi]")))
            pmid = (r["esearchresult"]["idlist"] or [""])[0]; time.sleep(0.4)
        except Exception as e: print(f"{p['id']}: {e}", file=sys.stderr)
    if pmid: target[p["id"]] = pmid
    else: print(f"{p['id']}: PMID が見つかりません", file=sys.stderr)

out, pm = {}, list(set(target.values()))
abst = {}
for i in range(0, len(pm), 50):
    x = ET.fromstring(get(E + "efetch.fcgi?db=pubmed&retmode=xml&id=" + ",".join(pm[i:i+50])))
    for art in x.iter("PubmedArticle"):
        pid = art.findtext(".//MedlineCitation/PMID")
        secs = [[el.get("Label") or "", re.sub(r"\s+", " ", "".join(el.itertext())).strip()] for el in art.findall(".//Abstract/AbstractText")]
        abst[pid] = [s for s in secs if s[1]]
    time.sleep(0.4)
for pid_, pmid in target.items():
    if abst.get(pmid): out[pid_] = {"pmid": pmid, "en": abst[pmid]}
    else: print(f"{pid_}: 要旨なし (PMID {pmid})", file=sys.stderr)
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
