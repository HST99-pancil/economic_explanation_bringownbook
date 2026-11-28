"""Merge the readers' drafts (raw_N.json) with the checkers' verdicts (verify_N.json), apply later corrections
(audit_fixes.json, keyed by topic code), check every citation against the three books, and write cheung17_crosswalk.json.

Checks: 張五常 pages exist; Alchian & Allen anchors exist (their pages are recorded); 李俊慧 anchors and lectures exist;
each agreement and difference cites both books; glossary terms are headwords or variants; no run of 12 Chinese characters
from either Chinese book and no run of 8 English words from Alchian & Allen.
Usage: build_crosswalk.py [--force]"""
import json, os, re, sys
from datetime import date
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
EE = os.path.dirname(os.path.dirname(HERE))
UE = os.path.join(os.path.dirname(EE), "universal-economics", "ue_corpus.json")
OFFSET = [1, 251, 483, 787, 1017]
CJK = re.compile(r"[一-鿿]+")
KINDS = {"substance", "emphasis", "terminology", "method"}

spec = json.load(open(os.path.join(HERE, "topics.json"), encoding="utf-8"))
p = pd.read_parquet(os.path.join(EE, "cheung17_pages.parquet"), columns=["pdf_page", "printed_page", "text_final"])
p["vol"] = p.pdf_page.map(lambda x: sum(x > o for o in OFFSET[1:]) + 1)
pages = {(int(r.vol), str(r.printed_page)) for r in p.itertuples() if isinstance(r.printed_page, str)}
d = pd.read_parquet(os.path.join(EE, "li16_paragraphs.parquet"), columns=["anchor", "lecture_id", "text", "text_trad"])
li_anchors, lectures = set(d.anchor), set(d.lecture_id)
zh_book = "|".join(r for t in list(p.text_final.fillna("")) + list(d.text) + list(d.text_trad) for r in CJK.findall(t))
gl = json.load(open(os.path.join(EE, "cheung17_glossary.json"), encoding="utf-8"))["terms"]
gl_names = {t["term"] for t in gl} | {v for t in gl for v in t.get("variants", [])}

# Alchian & Allen: every anchor with its page, and the 8-word runs of its text
ue = json.load(open(UE, encoding="utf-8"))
aa_page, aa_runs = {}, set()
words = lambda s: re.findall(r"[a-z0-9']+", s.lower())
def walk(x, page=None):
    if isinstance(x, dict):
        page = x.get("page", page)
        if isinstance(x.get("anchor"), str):
            aa_page.setdefault(x["anchor"], page)
        if isinstance(x.get("text"), str) and "unit_id" not in x:
            w = words(x["text"])
            aa_runs.update(" ".join(w[i:i + 8]) for i in range(len(w) - 7))
        for v in x.values():
            walk(v, page)
    elif isinstance(x, list):
        for v in x:
            walk(v, page)
walk({k: v for k, v in ue.items() if k != "units"})

fixes = {}
fp = os.path.join(HERE, "audit_fixes.json")
if os.path.exists(fp):
    fixes = {f["code"]: f for f in json.load(open(fp, encoding="utf-8"))}

topics, log = [], {"confirm": 0, "correct": 0, "drop": 0, "unchecked": 0}
for b in sorted(spec["batches"]):
    rp = os.path.join(HERE, "raw_%s.json" % b)
    if not os.path.exists(rp):
        print("batch %s: no draft yet" % b)
        continue
    ver = {}
    vp = os.path.join(HERE, "verify_%s.json" % b)
    if os.path.exists(vp):
        ver = {v["code"]: v for v in json.load(open(vp, encoding="utf-8"))}
    for e in json.load(open(rp, encoding="utf-8")):
        v = ver.get(e["code"])
        if v is not None and v.get("verdict") not in ("confirm", "correct", "drop"):
            v = None                    # a checker's placeholder ("pending") while it is still working
        if v is None:
            log["unchecked"] += 1
            e["checked"] = False
        else:
            log[v["verdict"]] += 1
            if v["verdict"] == "drop":
                continue
            e.update(v.get("fixed") or {})
            e["checked"] = True
        f = fixes.get(e["code"])
        if f and f.get("drop"):
            continue
        if f:
            e.update(f.get("fixed", {}))
        e["batch"] = b
        topics.append(e)

errors, warns = [], []
def chk_pages(code, where, refs):
    for r in refs or []:
        for n in ([r["page"]] if "page" in r else [r["from"], r["to"]]):
            if (int(r["vol"]), str(n)) not in pages:
                errors.append("%s %s: no page 卷%s p.%s" % (code, where, r["vol"], n))
def chk_aa(code, where, refs):
    for a in refs or []:
        if a not in aa_page:
            errors.append("%s %s: no Alchian & Allen anchor %s" % (code, where, a))
def chk_li(code, where, refs):
    for a in refs or []:
        if a not in li_anchors:
            errors.append("%s %s: no 李俊慧 paragraph %s" % (code, where, a))
def prose(e):
    out = [e.get("column_use", ""), e.get("note", "")]
    for k in ("cheung", "aa", "li"):
        b = e.get(k) or {}
        out += [b.get("position", "")] + [c.get("claim", "") for c in b.get("key_claims", [])]
    out += [x.get("point", "") for x in e.get("agreements", []) + e.get("differences", [])]
    return [s for s in out if s]

codes = [c for b in sorted(spec["batches"]) for c in spec["batches"][b]]
seen = {e["code"] for e in topics}
for c in codes:
    if c not in seen:
        warns.append("%s: no entry" % c)
for e in topics:
    c = e["code"]
    ch, aa, li = e.get("cheung") or {}, e.get("aa") or {}, e.get("li")
    chk_pages(c, "main_pages", ch.get("main_pages"))
    for k in ch.get("key_claims", []):
        chk_pages(c, "key claim", k.get("pages"))
    chk_aa(c, "main_sections", aa.get("main_sections"))
    for k in aa.get("key_claims", []):
        chk_aa(c, "key claim", k.get("anchors"))
    if li:
        for L in li.get("lectures", []):
            if L not in lectures:
                errors.append("%s: no 李俊慧 lecture %s" % (c, L))
        for k in li.get("key_claims", []):
            chk_li(c, "key claim", k.get("anchors"))
    for kind in ("agreements", "differences"):
        for x in e.get(kind, []):
            chk_pages(c, kind, x.get("cheung"))
            chk_aa(c, kind, x.get("aa"))
            if not x.get("cheung") or not x.get("aa"):
                errors.append("%s %s: a point without a citation from both books: %s…" % (c, kind, x.get("point", "")[:40]))
            if kind == "differences" and x.get("kind") not in KINDS:
                errors.append("%s: difference kind %r" % (c, x.get("kind")))
    if not e.get("differences"):
        warns.append("%s: no differences recorded" % c)
    for t in e.get("glossary_terms", []):
        if t not in gl_names:
            warns.append("%s: glossary term %s not in the glossary" % (c, t))
    for s in prose(e):
        for run in CJK.findall(s):
            hit = next((run[i:i + 12] for i in range(max(0, len(run) - 11)) if run[i:i + 12] in zh_book), None)
            if hit:
                errors.append("%s: copies a Chinese book (%s…)" % (c, hit[:6]))
        w = words(s)
        hit = next((" ".join(w[i:i + 8]) for i in range(len(w) - 7) if " ".join(w[i:i + 8]) in aa_runs), None)
        if hit:
            errors.append("%s: copies Alchian & Allen (%s…)" % (c, hit[:40]))
    # record A&A pages so the query script can print them without the corpus
    e["aa_pages"] = {a: aa_page[a] for a in set(aa.get("main_sections", []) + [x for k in aa.get("key_claims", []) for x in k.get("anchors", [])]
                                                  + [x for y in e.get("agreements", []) + e.get("differences", []) for x in y.get("aa", [])]) if a in aa_page}

for x in errors:
    print("ERROR", x)
for x in warns:
    print("WARNING", x)
print("verdicts %s; topics %d; agreements %d, differences %d; %d errors, %d warnings" % (
    log, len(topics), sum(len(e.get("agreements", [])) for e in topics), sum(len(e.get("differences", [])) for e in topics),
    len(errors), len(warns)))
if "--dry" in sys.argv:
    print("dry run: nothing written")
elif not errors or "--force" in sys.argv:
    order = {c: i for i, c in enumerate(codes)}
    topics.sort(key=lambda e: order.get(e["code"], 99))
    json.dump({"built": date.today().isoformat(), "stats": dict(log, topics=len(topics)), "topics": topics},
              open(os.path.join(EE, "cheung17_crosswalk.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote cheung17_crosswalk.json: %d topics" % len(topics))
