"""Merge the reader's draft (raw_moves.json) with the checker's verdicts (verify_moves.json) and later corrections
(audit_fixes.json, keyed by move id), check every citation, write cheung17_moves.json and render the skill's
references/method.md from method_header.md plus the moves.

Checks: 張五常 pages exist; case ids exist; 李俊慧 and Alchian & Allen anchors exist; the Alchian & Allen counterpart is one of
their ten moves; crosswalk codes, glossary terms and related ids exist; no run of 12 Chinese characters from either Chinese
book and no run of 8 English words from Alchian & Allen.
Usage: build_moves.py [--dry] [--force]"""
import json, os, re, sys
from datetime import date
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
EE = os.path.dirname(os.path.dirname(HERE))
SKILL = os.path.join(os.path.dirname(EE), "skills", "economic-explanation")
UE = os.path.join(os.path.dirname(EE), "universal-economics", "ue_corpus.json")
OFFSET = [1, 251, 483, 787, 1017]
VOL = "一二三四五"
CJK = re.compile(r"[一-鿿]+")
AA_MOVES = {"scarcity->competition->allocation-rules", "property-rights-shape-competition", "marginal-analysis",
            "cost-as-forgone-alternative", "full-price-incl-nonmoney-costs", "prices-as-outcomes-not-causes",
            "profit-as-unanticipated-gain", "substitution-at-the-margin", "wealth-maximizing-postulate",
            "hypothesis-testing-against-evidence", "none"}

p = pd.read_parquet(os.path.join(EE, "cheung17_pages.parquet"), columns=["pdf_page", "printed_page", "text_final"])
p["vol"] = p.pdf_page.map(lambda x: sum(x > o for o in OFFSET[1:]) + 1)
pages = {(int(r.vol), str(r.printed_page)) for r in p.itertuples() if isinstance(r.printed_page, str)}
d = pd.read_parquet(os.path.join(EE, "li16_paragraphs.parquet"), columns=["anchor", "text", "text_trad"])
li_anchors = set(d.anchor)
zh_book = "|".join(r for t in list(p.text_final.fillna("")) + list(d.text) + list(d.text_trad) for r in CJK.findall(t))
cases = {c["id"]: c for c in json.load(open(os.path.join(EE, "cheung17_cases.json"), encoding="utf-8"))["cases"]}
gl = json.load(open(os.path.join(EE, "cheung17_glossary.json"), encoding="utf-8"))["terms"]
gl_names = {t["term"] for t in gl} | {v for t in gl for v in t.get("variants", [])}
cw_codes = {t["code"] for t in json.load(open(os.path.join(EE, "cheung17_crosswalk.json"), encoding="utf-8"))["topics"]}
ue = json.load(open(UE, encoding="utf-8"))
aa_page, aa_runs = {}, set()
words = lambda s: re.findall(r"[a-z0-9']+", s.lower())
def walk(x, page=None):
    if isinstance(x, dict):
        page = x.get("page", page)
        if isinstance(x.get("anchor"), str):
            aa_page.setdefault(x["anchor"], page)
        if isinstance(x.get("text"), str):
            w = words(x["text"])
            aa_runs.update(" ".join(w[i:i + 8]) for i in range(len(w) - 7))
        for v in x.values():
            walk(v, page)
    elif isinstance(x, list):
        for v in x:
            walk(v, page)
walk({k: v for k, v in ue.items() if k != "units"})

raw = json.load(open(os.path.join(HERE, "raw_moves.json"), encoding="utf-8"))
vp = os.path.join(HERE, "verify_moves.json")
ver = json.load(open(vp, encoding="utf-8")) if os.path.exists(vp) else []
vmap = {v["id"]: v for v in ver if v.get("verdict") in ("confirm", "correct", "drop")}
log = {"confirm": 0, "correct": 0, "drop": 0, "add": 0, "unchecked": 0}
moves = []
for m in raw:
    v = vmap.get(m["id"])
    if v is None:
        log["unchecked"] += 1
        m["checked"] = False
    else:
        log[v["verdict"]] += 1
        if v["verdict"] == "drop":
            continue
        m.update(v.get("fixed") or {})
        m["checked"] = True
    moves.append(m)
for v in ver:
    if v.get("verdict") == "add":
        log["add"] += 1
        moves.append(dict({k: x for k, x in v.items() if k not in ("verdict", "fixed", "reason")}, checked=False, added=True))
fp = os.path.join(HERE, "audit_fixes.json")
for f in json.load(open(fp, encoding="utf-8")) if os.path.exists(fp) else []:
    for m in list(moves):
        if m["id"] == f["id"]:
            if f.get("drop"):
                moves.remove(m)
            else:
                m.update(f.get("fixed", {}))

errors, warns = [], []
ids = {m["id"] for m in moves}
def pg(m, where, refs):
    for r in refs or []:
        if (int(r["vol"]), str(r["page"])) not in pages:
            errors.append("%s %s: no page 卷%s p.%s" % (m["id"], where, r["vol"], r["page"]))
for m in moves:
    i = m["id"]
    for k in ("name_zh", "name_en", "move", "when", "steps", "stated_at"):
        if not m.get(k):
            errors.append("%s: missing %s" % (i, k))
    if len(m.get("stated_at", [])) < 2:
        warns.append("%s: fewer than two stated_at pages" % i)
    pg(m, "stated_at", m.get("stated_at"))
    for x in m.get("pitfalls", []):
        pg(m, "pitfall", x.get("pages"))
    for c in m.get("cases", []):
        if c["id"] not in cases:
            errors.append("%s: no case %s" % (i, c["id"]))
    for x in m.get("li", []):
        if x["anchor"] not in li_anchors:
            errors.append("%s: no 李俊慧 paragraph %s" % (i, x["anchor"]))
    aa = m.get("aa") or {}
    if aa.get("counterpart") not in AA_MOVES:
        errors.append("%s: Alchian & Allen counterpart %r is not one of their ten moves" % (i, aa.get("counterpart")))
    for a in aa.get("anchors", []):
        if a not in aa_page:
            errors.append("%s: no Alchian & Allen anchor %s" % (i, a))
    for c in aa.get("crosswalk", []):
        if c not in cw_codes:
            errors.append("%s: no crosswalk topic %s" % (i, c))
    for t in m.get("glossary_terms", []):
        if t not in gl_names:
            warns.append("%s: glossary term %s not in the glossary" % (i, t))
    for r in m.get("related", []):
        if r not in ids:
            warns.append("%s: related move %s does not exist" % (i, r))
    prose = [m.get("move", ""), m.get("when", ""), m.get("note", ""), aa.get("relation", "")] + list(m.get("steps", [])) + \
            [x.get("what", "") for x in m.get("stated_at", []) + m.get("li", [])] + [x.get("how", "") for x in m.get("cases", [])] + \
            [x.get("text", "") for x in m.get("pitfalls", [])]
    for s in prose:
        for run in CJK.findall(s or ""):
            hit = next((run[j:j + 12] for j in range(max(0, len(run) - 11)) if run[j:j + 12] in zh_book), None)
            if hit:
                errors.append("%s: copies a Chinese book (%s…)" % (i, hit[:6]))
        w = words(s or "")
        hit = next((" ".join(w[j:j + 8]) for j in range(len(w) - 7) if " ".join(w[j:j + 8]) in aa_runs), None)
        if hit:
            errors.append("%s: copies Alchian & Allen (%s…)" % (i, hit[:40]))
    m["aa_pages"] = {a: aa_page.get(a) for a in aa.get("anchors", [])}

for x in errors:
    print("ERROR", x)
for x in warns:
    print("WARNING", x)
print("verdicts %s; moves %d; %d errors, %d warnings" % (log, len(moves), len(errors), len(warns)))


def render():
    c = lambda r: "卷%s p. %s" % (VOL[int(r["vol"]) - 1], r["page"])
    out = [open(os.path.join(HERE, "method_header.md"), encoding="utf-8").read().rstrip(), ""]
    for m in moves:
        out += ["## %s %s (%s)" % (m["id"], m["name_en"], m["name_zh"]), "", m["move"], "", "**When:** " + m["when"], ""]
        out += ["%d. %s" % (k + 1, s) for k, s in enumerate(m["steps"])] + [""]
        out.append("**Where he states it:** " + "; ".join("%s (%s)" % (c(x), x["what"].rstrip(".")) for x in m["stated_at"]) + ".")
        if m.get("cases"):
            out.append("**Cases:** " + "; ".join("`%s` %s" % (x["id"], x["how"].rstrip(".")) for x in m["cases"]) + ".")
        if m.get("pitfalls"):
            out.append("**Pitfalls:** " + " ".join("%s (%s)" % (x["text"].rstrip("."), ", ".join(c(r) for r in x.get("pages", []))) + "." for x in m["pitfalls"]))
        aa = m.get("aa") or {}
        out.append("**Alchian & Allen:** `%s`. %s%s" % (aa.get("counterpart", "none"), aa.get("relation", ""),
                   (" Crosswalk: %s." % ", ".join(aa["crosswalk"])) if aa.get("crosswalk") else ""))
        if m.get("li"):
            out.append("**李俊慧:** " + "; ".join("`%s` %s" % (x["anchor"], x["what"].rstrip(".")) for x in m["li"]) + ".")
        if m.get("glossary_terms"):
            out.append("**Glossary:** " + "、".join(m["glossary_terms"]))
        out.append("")
    return "\n".join(out)


if "--dry" in sys.argv:
    print("dry run: nothing written")
elif not errors or "--force" in sys.argv:
    json.dump({"built": date.today().isoformat(), "stats": dict(log, moves=len(moves)), "moves": moves},
              open(os.path.join(EE, "cheung17_moves.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(SKILL, "references", "method.md"), "w", encoding="utf-8").write(render())
    print("wrote cheung17_moves.json and references/method.md: %d moves" % len(moves))
