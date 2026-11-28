"""Merge the per-chapter case files (_build/cases/raw_<chapter>.json) into cheung17_cases.json, with checks.
Each raw file is one reader's list of the worked cases in a chapter (see _build/cases/INSTRUCTIONS.md). A second reader
checks every entry against its pages and writes _build/cases/verify_<chapter>.json: a verdict per entry (ok, fix with the
corrected fields, or drop) and any case the first reader missed. This script applies the verdicts and then checks, by
machine, what a machine can check:
  - every cited page exists as a body page of that volume;
  - every anchor term occurs on the cited pages (so the pages are the right ones);
  - no paraphrase field carries a run of 12 or more Chinese characters taken from the book;
  - the fields, kinds and tags are well formed.
An entry that fails a check is left out and listed. It also adds `also`: other pages where the anchor terms occur
together, as possible further mentions. Usage: build_cases.py  ->  cheung17_cases.json, _build/cases/build_report.json"""
import datetime, glob, json, os, re, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
OUT = os.path.dirname(BUILD)
CASES = os.path.join(BUILD, "cases")
OFFSET = [1, 251, 483, 787, 1017]
KINDS = {"observed", "historical", "investigation", "others-work", "stylised"}
TAGS = {"price-control", "commons-open-access", "rent-dissipation", "contract-choice", "sharecropping-tenancy", "land",
        "middlemen-agents", "information-cost", "measurement-enforcement", "piece-rate-wages", "firm-organisation",
        "monopoly-licensing", "patents-knowledge", "pricing-arrangement", "quality-fixed-charge", "tax-vs-rent",
        "externality-social-cost", "public-goods", "money-macro", "government-regulation", "institutional-change",
        "competition-criteria", "labour-market", "method-testing", "growth-wealth-accumulation",
        "property-rights-delimitation", "pareto-efficiency", "custom-norms", "price-discrimination",
        "specialisation-trade", "income-distribution", "education-human-capital"}
TEXT = ["name_zh", "name_en", "kind", "place_time", "phenomenon", "constraint", "conclusion", "source"]
LISTS = ["problem_types", "terms_zh", "pages", "anchor_terms"]
PARA = ["place_time", "phenomenon", "constraint", "conclusion"]          # fields that must be paraphrase
PUNCT = re.compile(r"[^一-鿿]+")
FOLD = str.maketrans("着裏内爲衆綫啓羣税黄麽峯牀綉滙", "著裡內為眾線啟群稅黃麼峰床繡匯")
RUN = 12
AUDIT = {}


def vol_of(pdf):
    return sum(pdf > o for o in OFFSET[1:]) + 1


def check(c, text, book):
    """Return the list of faults of one entry (empty = fit to publish)."""
    bad = []
    for k in TEXT:
        if not isinstance(c.get(k), str):
            bad.append("field %s missing" % k)
    for k in LISTS:
        if not isinstance(c.get(k), list) or not c[k]:
            bad.append("field %s missing or empty" % k)
    if bad:
        return bad
    if c["kind"] not in KINDS:
        bad.append("kind %r" % c["kind"])
    for k in ("name_zh", "name_en", "phenomenon", "conclusion", "constraint"):
        if not c[k].strip():
            bad.append("field %s blank" % k)
    cited = ""
    for r in c["pages"]:
        if not (isinstance(r, dict) and all(isinstance(r.get(k), int) for k in ("vol", "from", "to")) and r["from"] <= r["to"]):
            bad.append("page range %r" % (r,)); continue
        for n in range(r["from"], r["to"] + 1):
            if (r["vol"], str(n)) not in text:
                bad.append("no body page 卷%d p.%d" % (r["vol"], n))
            else:
                cited += text[(r["vol"], str(n))]
    for t in c["anchor_terms"]:
        # 2-8 Chinese characters; a Latin-script name printed in the text (Reckendorfer) may be longer
        if not (isinstance(t, str) and 2 <= len(t) <= (24 if t.isascii() else 8)):
            bad.append("anchor %r not 2-8 characters" % (t,))
        elif t.translate(FOLD) not in cited:
            bad.append("anchor %s not on the cited pages" % t)
    for k in PARA:
        s = PUNCT.sub("\n", c[k])
        for chunk in s.split("\n"):
            for i in range(0, max(0, len(chunk) - RUN + 1)):
                if chunk[i:i + RUN].translate(FOLD) in book:
                    bad.append("%s copies the book: %s…" % (k, chunk[i:i + 6])); break
    return bad


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = pd.read_parquet(os.path.join(OUT, "cheung17_pages.parquet"), columns=["pdf_page", "printed_page", "page_type", "text_final"])
    p = p[p.page_type == "body"]
    text = {(vol_of(r.pdf_page), str(r.printed_page)): (r.text_final or "").translate(FOLD) for r in p.itertuples()}
    book = PUNCT.sub("", "".join(text.values()))
    # The text as printed, less quote marks and spaces, and the same again less bracketed glosses, so that both
    # “賣身契” and 霍特林（H. Hotelling）悖論 count as his terms. A term found in neither was composed by the reader.
    quoted = re.sub(r"[\s“”‘’「」『』]", "", "".join(text.values()))
    printed = quoted + "|" + re.sub(r"（[^（）]{0,80}）|[(][^()]{0,80}[)]", "", quoted)
    cases, report, chapters = [], {"left_out": [], "dropped_by_checker": [], "fixed_by_checker": 0, "added_by_checker": 0,
                                   "unknown_tags": {}, "unverified_chapters": [], "terms_removed": []}, []
    # Corrections from the whole-bank audit (a third reader's re-check of a sample), keyed by chapter and name so that
    # they survive a rebuild: [{"chapter": "4.3", "name_zh": "…", "fixed": {...}}] or {"drop": true, "reason": "…"}.
    af = os.path.join(CASES, "audit_fixes.json")
    global AUDIT
    AUDIT = {(x["chapter"], x["name_zh"]): x for x in (json.load(open(af, encoding="utf-8")) if os.path.exists(af) else [])}
    for f in sorted(glob.glob(os.path.join(CASES, "raw_*.json"))):
        ch = os.path.basename(f)[4:-5]
        raw = json.load(open(f, encoding="utf-8"))
        # a long chapter is split between checkers: verify_5.1a.json, verify_5.1b.json
        parts = [json.load(open(g, encoding="utf-8")) for g in sorted(glob.glob(os.path.join(CASES, "verify_%s*.json" % ch)))]
        v = {"entries": [x for q in parts for x in q.get("entries", [])], "missed": [x for q in parts for x in q.get("missed", [])]}
        verdict = {x["index"]: x for x in v["entries"]}
        # A chapter goes into the bank only when a second reader has given a verdict on every entry.
        if any(i not in verdict for i in range(len(raw))):
            report["unverified_chapters"].append("%s (%d entries)" % (ch, len(raw)))
            continue
        kept = []
        for i, c in enumerate(raw):
            x = verdict[i]
            if x["verdict"] == "drop":
                report["dropped_by_checker"].append({"chapter": ch, "name": c.get("name_zh"), "why": x.get("reason", "")}); continue
            if x["verdict"] == "fix":
                c = dict(c, **x.get("fixed", {})); report["fixed_by_checker"] += 1
            kept.append(dict(c, checked=True))
        for c in v["missed"]:
            kept.append(dict(c, checked=False, added_by="checker")); report["added_by_checker"] += 1
        chapters.append(ch)
        n = 0
        kept = [dict(c, **AUDIT[(ch, c.get("name_zh"))].get("fixed", {})) if (ch, c.get("name_zh")) in AUDIT else c
                for c in kept if not AUDIT.get((ch, c.get("name_zh")), {}).get("drop")]
        for c in sorted(kept, key=lambda c: (c.get("pages") or [{}])[0].get("from", 0) if isinstance(c.get("pages"), list) else 0):
            bad = check(c, text, book)
            if bad:
                report["left_out"].append({"chapter": ch, "name": c.get("name_zh"), "faults": bad}); continue
            for t in c["problem_types"]:
                if t not in TAGS:
                    report["unknown_tags"][t] = report["unknown_tags"].get(t, 0) + 1
            n += 1
            own = {(r["vol"], str(k)) for r in c["pages"] for k in range(r["from"], r["to"] + 1)}
            cited = "".join(text.get(k, "") for k in own)
            # tidy three things the audit found: "not stated" as a place, terms the reader composed, a lone anchor
            if c["place_time"].strip().lower() in ("not stated", "none", "n/a"):
                c["place_time"] = ""
            his = [t for t in c["terms_zh"] if PUNCT.search(t) or t.translate(FOLD) in printed]
            report["terms_removed"] += [[ch, c["name_zh"], t] for t in c["terms_zh"] if t not in his]
            c["terms_zh"] = his
            if len(c["anchor_terms"]) < 2:
                c["anchor_terms"] = c["anchor_terms"] + [t for t in c["terms_zh"] if t.translate(FOLD) in cited
                                                         and t not in c["anchor_terms"]][:2 - len(c["anchor_terms"])]
            anchors = [t.translate(FOLD) for t in c["anchor_terms"]]
            also = sorted(k for k, s in text.items() if k not in own and len(anchors) >= 2 and all(t in s for t in anchors))
            c = {k: c[k] for k in TEXT + LISTS + ["checked"]} | {
                "id": "%s-%02d" % (ch, n), "chapter": ch, "uncertain": c.get("uncertain", ""),
                "also": [{"vol": v_, "from": int(pp), "to": int(pp)} for v_, pp in sorted(also, key=lambda k: (k[0], int(k[1])))][:8]}
            cases.append(c)
    json.dump({"built": datetime.date.today().isoformat(), "chapters": chapters, "cases": cases},
              open(os.path.join(OUT, "cheung17_cases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(report, open(os.path.join(CASES, "build_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("cases %d in chapters %s | left out %d | dropped by checker %d | fixed by checker %d | added by checker %d" % (
        len(cases), ", ".join(chapters), len(report["left_out"]), len(report["dropped_by_checker"]),
        report["fixed_by_checker"], report["added_by_checker"]))
    for x in report["left_out"]:
        print("  LEFT OUT %s %s: %s" % (x["chapter"], x["name"], "; ".join(x["faults"][:3])))
    if report["unknown_tags"]:
        print("  new tags:", report["unknown_tags"])
    if report["unverified_chapters"]:
        print("  held out, not yet checked by a second reader:", ", ".join(report["unverified_chapters"]))


if __name__ == "__main__":
    main()
