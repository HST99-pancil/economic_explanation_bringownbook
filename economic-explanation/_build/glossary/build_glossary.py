"""Merge the readers' drafts (raw_X.json) with the checkers' verdicts (verify_X.json), apply later corrections
(audit_fixes.json, keyed by term), check every entry against both books, and write cheung17_glossary.json.

Checks: each cited page exists and its anchor is printed there; printed English occurs on its page; each 李俊慧 anchor
exists and the word given is in that paragraph; glosses are short and copy no 12-character run from either book.
Usage: build_glossary.py            -> report; writes the glossary only if there are no errors (--force to write anyway)"""
import glob, json, os, re, sys
from datetime import date
import pandas as pd
from opencc import OpenCC

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
EE = os.path.dirname(os.path.dirname(HERE))
OFFSET = [1, 251, 483, 787, 1017]
FOLD = str.maketrans("着裏内爲衆綫啓羣税黄麽峯牀綉滙", "著裡內為眾線啟群稅黃麼峰床繡匯")
CJK = re.compile(r"[一-鿿]+")
s2t = OpenCC("s2tw").convert
fold = lambda s: (s or "").translate(FOLD)

groups = json.load(open(os.path.join(HERE, "groups.json"), encoding="utf-8"))
p = pd.read_parquet(os.path.join(EE, "cheung17_pages.parquet"), columns=["pdf_page", "printed_page", "page_type", "text_final"])
p["vol"] = p.pdf_page.map(lambda x: sum(x > o for o in OFFSET[1:]) + 1)
page = {(int(r.vol), str(r.printed_page)): fold(r.text_final) for r in p.itertuples() if isinstance(r.printed_page, str)}
d = pd.read_parquet(os.path.join(EE, "li16_paragraphs.parquet"))
para = {r.anchor: fold(r.text + " " + r.text_trad + " " + " ".join(r.footnotes) + " " + " ".join(r.footnotes_trad)) for r in d.itertuples()}
book = "|".join(r for t in list(page.values()) + list(d.text) + list(d.text_trad) for r in CJK.findall(t))

fixes = {}
fp = os.path.join(HERE, "audit_fixes.json")
if os.path.exists(fp):
    fixes = {f["term"]: f for f in json.load(open(fp, encoding="utf-8"))}

entries, log = [], {"confirm": 0, "correct": 0, "drop": 0, "add": 0, "unchecked": 0}
for g in sorted(groups):
    raw_p = os.path.join(HERE, "raw_%s.json" % g)
    if not os.path.exists(raw_p):
        print("group %s: no draft yet" % g)
        continue
    raw = json.load(open(raw_p, encoding="utf-8"))
    ver_p = os.path.join(HERE, "verify_%s.json" % g)
    ver = json.load(open(ver_p, encoding="utf-8")) if os.path.exists(ver_p) else []
    verdict = {v["term"]: v for v in ver if v.get("verdict") != "add"}
    for e in raw:
        v = verdict.get(e["term"])
        if v is None:
            log["unchecked"] += 1
            e["checked"] = False
        else:
            log[v["verdict"]] += 1
            if v["verdict"] == "drop":
                continue
            e.update(v.get("fixed") or {})
            e["checked"] = True
        e["group"] = g
        entries.append(e)
    for v in ver:
        if v.get("verdict") == "add":
            log["add"] += 1
            e = {k: x for k, x in v.items() if k not in ("verdict", "fixed", "reason")}
            e.update(group=g, checked=False, added=True)
            entries.append(e)

# later corrections, keyed by term
out = []
for e in entries:
    f = fixes.get(e["term"])
    if f and f.get("drop"):
        continue
    if f:
        e.update(f.get("fixed", {}))
    out.append(e)

errors, warns, seen = [], [], {}
for e in out:
    t = e["term"]
    if t in seen:
        errors.append("%s: in groups %s and %s; keep one (audit_fixes.json drop) or merge" % (t, seen[t], e["group"]))
    seen[t] = e["group"]
    if e.get("status") == "absent":
        continue
    for k in ("term", "english", "gloss", "def_kind", "cheung_def", "anchor"):
        if not e.get(k):
            errors.append("%s: missing %s" % (t, k))
    for r in e.get("cheung_def", []) + e.get("cheung_more", []):
        if (int(r["vol"]), str(r["page"])) not in page:
            errors.append("%s: no page 卷%s p.%s" % (t, r["vol"], r["page"]))
    defs = [page.get((int(r["vol"]), str(r["page"])), "") for r in e.get("cheung_def", [])]
    if e.get("anchor") and not any(fold(e["anchor"]) in x for x in defs):
        errors.append("%s: anchor %s not on the definition page" % (t, e["anchor"]))
    ep = e.get("english_printed")
    if ep:
        txt = re.sub(r"[^a-z]", "", page.get((int(ep["vol"]), str(ep["page"])), "").lower())
        parts = [re.sub(r"[^a-z]", "", x) for x in re.split(r"[;(),/]", e["english"].lower())]
        if not any(x and x in txt for x in parts):
            warns.append("%s: English '%s' not found on 卷%s p.%s" % (t, e["english"], ep["vol"], ep["page"]))
    li = e.get("li")
    if li:
        for a in [li.get("anchor")] + li.get("more", []):
            if a not in para:
                errors.append("%s: no 李俊慧 paragraph %s" % (t, a))
        if li.get("anchor") in para and fold(li.get("term")) not in para[li["anchor"]] and fold(s2t(li.get("term", ""))) not in para[li["anchor"]]:
            warns.append("%s: 李俊慧 word %s not in %s" % (t, li.get("term"), li["anchor"]))
        li["term_trad"] = s2t(li.get("term", ""))
    words = len(e.get("gloss", "").split())
    if words > 60:
        warns.append("%s: gloss is %d words" % (t, words))
    for field in ("gloss", "note", "li_differs"):
        for run in CJK.findall(e.get(field) or ""):
            hit = next((run[i:i + 12] for i in range(max(0, len(run) - 11)) if run[i:i + 12] in book), None)
            if hit:
                errors.append("%s: %s copies the book (%s…)" % (t, field, hit[:6]))
# related links may use a listed form or a variant; point them at the headword, and drop links to absent terms
# list forms from groups.json that the readers replaced with his own wording
ALIAS = {"價格準則": "以市價為準則", "全有全無需求曲線": "全部或零的需求曲線", "可被事實推翻": "可能被事實推翻",
         "他不變": "其他因素不變", "時間偏好": "邊際時間替換意圖", "前言不對後語": "互相矛盾", "爭取最大利益": "爭取利益極大化",
         "口味": "品味", "沉沒成本": "歷史成本", "回報率下降定律": "邊際產量下降定律"}
head = dict(ALIAS)
# aliases: terms a reader may look up that are not his wording; `glossary 沉沒成本` then finds 歷史成本
by_term = {e["term"]: e for e in out}
for alias, h in ALIAS.items():
    if h in by_term and alias not in by_term[h].get("variants", []):
        by_term[h]["aliases"] = sorted(set(by_term[h].get("aliases", []) + [alias]))
for e in out:
    for v in e.get("variants", []):
        head.setdefault(v, e["term"])
for e in out:
    head[e["term"]] = e["term"]
absent = {e["term"] for e in out if e.get("status") == "absent"}
for e in out:
    rel = []
    for r in e.get("related", []):
        h = head.get(r, r)
        if h not in rel and h != e["term"] and h not in absent:
            rel.append(h)
    e["related"] = rel
names = set(seen)
for e in out:
    missing = [r for r in e.get("related", []) if r not in names]
    if missing:
        warns.append("%s: related terms not in the glossary: %s" % (e["term"], "、".join(missing)))

# terms he does not use: kept apart, so that a lookup can say so and point to what he writes instead
gone = []
for e in out:
    if e.get("status") != "absent":
        continue
    li = e.get("li")
    if li:
        for a in [li.get("anchor")] + li.get("more", []):
            if a not in para:
                errors.append("%s (absent): no 李俊慧 paragraph %s" % (e["term"], a))
        li["term_trad"] = s2t(li.get("term", ""))
    for run in CJK.findall(e.get("note") or ""):
        if next((1 for i in range(max(0, len(run) - 11)) if run[i:i + 12] in book), None):
            errors.append("%s (absent): note copies the book" % e["term"])
    gone.append({"term": e["term"], "english": e.get("english", ""), "note": e.get("note", ""), "li": li})

for x in errors:
    print("ERROR", x)
for x in warns:
    print("WARNING", x)
st = {s: sum(e.get("status") == s for e in out) for s in ("ok", "absent", "uncertain")}
print("verdicts %s; entries %d (%s); with 李俊慧 %d; %d errors, %d warnings" % (
    log, len(out), st, sum(bool(e.get("li")) for e in out), len(errors), len(warns)))
keep = [e for e in out if e.get("status") != "absent"]
if not errors or "--force" in sys.argv:
    json.dump({"built": date.today().isoformat(), "groups": {k: v["theme"] for k, v in groups.items()},
               "stats": dict(log, entries=len(keep), absent=len(out) - len(keep)), "terms": keep, "absent": gone},
              open(os.path.join(EE, "cheung17_glossary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote cheung17_glossary.json: %d terms" % len(keep))
