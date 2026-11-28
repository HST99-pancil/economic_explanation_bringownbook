"""Independent audit of cheung17_cases.json. It re-derives every check from the parquet files and the raw/verify
files without importing build_cases.py, so a fault in the build's own checks does not hide here.
Usage: audit_cases.py  ->  findings on stdout, _build/cases/audit_report.json"""
import glob, json, os, re, sys
from collections import Counter, defaultdict
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(os.path.dirname(HERE))
CASES = os.path.join(os.path.dirname(HERE), "cases")
OFFSET = [1, 251, 483, 787, 1017]
FOLD = str.maketrans("着裏内爲衆綫啓羣税黄麽峯牀綉滙", "著裡內為眾線啟群稅黃麼峰床繡匯")
CJK = re.compile(r"[一-鿿]+")
KINDS = {"observed", "historical", "investigation", "others-work", "stylised"}


def vol_of(pdf):
    return sum(pdf > o for o in OFFSET[1:]) + 1


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    find = defaultdict(list)                      # finding type -> list of strings
    p = pd.read_parquet(os.path.join(OUT, "cheung17_pages.parquet"))
    s = pd.read_parquet(os.path.join(OUT, "cheung17_sections.parquet"))
    p["vol"] = p.pdf_page.map(vol_of)
    body = p[p.page_type == "body"]
    page = {(r.vol, str(r.printed_page)): r for r in body.itertuples()}
    anyp = {(r.vol, str(r.printed_page)): r for r in p.itertuples() if isinstance(r.printed_page, str)}
    book = "".join(CJK.findall("".join(body.text_final.fillna("")).translate(FOLD)))
    # chapter page span (body pages), by pdf page so that it is unambiguous
    span = body.groupby("chapter_no").pdf_page.agg(["min", "max"]).to_dict("index")
    bank = json.load(open(os.path.join(OUT, "cheung17_cases.json"), encoding="utf-8"))
    cases = bank["cases"]
    tags = Counter(t for c in cases for t in c["problem_types"])

    # ---- 1. shape
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)):
        find["duplicate id"] += [i for i, n in Counter(ids).items() if n > 1]
    if set(bank["chapters"]) != set(s.chapter_no.dropna().unique()):
        find["chapter coverage"].append("bank %d chapters, book %d" % (len(bank["chapters"]), s.chapter_no.dropna().nunique()))
    for c in cases:
        i = c["id"]
        if not re.fullmatch(r"\d\.\d-\d\d", i) or not i.startswith(c["chapter"] + "-"):
            find["bad id"].append(i)
        for k in ("name_zh", "name_en", "phenomenon", "constraint", "conclusion", "source", "kind"):
            if not isinstance(c.get(k), str) or not c[k].strip():
                find["blank field"].append("%s %s" % (i, k))
        if c["kind"] not in KINDS:
            find["bad kind"].append("%s %s" % (i, c["kind"]))
        if not (1 <= len(c["problem_types"]) <= 3):
            find["tag count not 1-3"].append("%s %d" % (i, len(c["problem_types"])))
        if not (2 <= len(c["terms_zh"]) <= 6):
            find["terms_zh count"].append("%s %d" % (i, len(c["terms_zh"])))
        if not (2 <= len(c["anchor_terms"]) <= 4):
            find["anchor count"].append("%s %d" % (i, len(c["anchor_terms"])))
        if c["place_time"].strip().lower() in ("not stated", "none", "n/a"):
            find["place_time should be empty"].append(i)
        if c["kind"] == "others-work" and c["source"].strip().lower() == "own":
            find["others-work with source own"].append(i)

        # ---- 2. pages
        cited, own = "", set()
        lo, hi = span[c["chapter"]]["min"], span[c["chapter"]]["max"]
        for r in c["pages"]:
            if r["vol"] != int(c["chapter"][0]):
                find["page in another volume"].append("%s 卷%d" % (i, r["vol"]))
            for n in range(r["from"], r["to"] + 1):
                key = (r["vol"], str(n)); own.add(key)
                if key not in page:
                    find["cited page is not a body page"].append("%s 卷%d p.%d (%s)" % (
                        i, r["vol"], n, anyp[key].page_type if key in anyp else "no such page"))
                    continue
                row = page[key]
                cited += (row.text_final or "")
                if not (lo <= row.pdf_page <= hi):
                    find["cited page outside its chapter"].append("%s 卷%d p.%d" % (i, r["vol"], n))
                first = (row.text_final or "").split("\n", 1)[0]
                if "printed_page: none" in first:
                    find["cites an unnumbered page"].append("%s 卷%d p.%d" % (i, r["vol"], n))
                if row.flagged:
                    find["cites a flagged page (information only)"].append("%s 卷%d p.%d" % (i, r["vol"], n))
            if r["to"] - r["from"] >= 8:
                find["wide page range (information only)"].append("%s pp.%d-%d" % (i, r["from"], r["to"]))
        cited = cited.translate(FOLD)
        for t in c["anchor_terms"]:
            if t.translate(FOLD) not in cited:
                find["anchor not on cited pages"].append("%s %s" % (i, t))
        for r in c.get("also", []):
            if (r["vol"], str(r["from"])) in own or (r["vol"], str(r["from"])) not in page:
                find["bad also page"].append("%s 卷%d p.%d" % (i, r["vol"], r["from"]))

        # ---- 3. copying: any run of 12+ Chinese characters in a paraphrase field that occurs in the book
        for k in ("place_time", "phenomenon", "constraint", "conclusion", "uncertain", "name_en", "source"):
            for run in CJK.findall(c.get(k) or ""):
                run = run.translate(FOLD)
                for j in range(0, max(0, len(run) - 11)):
                    if run[j:j + 12] in book:
                        find["copied run of 12+ characters"].append("%s %s %s…" % (i, k, run[j:j + 8])); break
        # Chinese share of the English fields (a paraphrase field written mostly in Chinese would be near-quotation)
        for k in ("phenomenon", "constraint", "conclusion"):
            n = sum(len(x) for x in CJK.findall(c[k]))
            if len(c[k]) > 40 and n / len(c[k]) > 0.35:
                find["field mostly Chinese"].append("%s %s %.0f%%" % (i, k, 100 * n / len(c[k])))
        if len(c["phenomenon"]) + len(c["constraint"]) + len(c["conclusion"]) > 2600:
            find["very long entry (information only)"].append("%s %d chars" % (i, len(c["phenomenon"]) + len(c["constraint"]) + len(c["conclusion"])))

    # terms_zh that never occur anywhere in the book (a term the reader composed)
    quoted = re.sub(r"[\s“”‘’「」『』]", "", "".join(body.text_final.fillna("")).translate(FOLD))
    whole = quoted + "|" + re.sub(r"（[^（）]{0,80}）|[(][^()]{0,80}[)]", "", quoted)
    for c in cases:
        for t in c["terms_zh"]:
            if CJK.fullmatch(t) and t.translate(FOLD) not in whole:
                find["terms_zh not printed anywhere in the book"].append("%s %s" % (c["id"], t))

    # ---- 4. same name twice in one chapter
    for (ch, name), n in Counter((c["chapter"], c["name_zh"]) for c in cases).items():
        if n > 1:
            find["same name twice in a chapter"].append("%s %s" % (ch, name))

    # ---- 5. raw and verify files against the bank (with the whole-bank audit's own corrections applied last)
    af = os.path.join(CASES, "audit_fixes.json")
    AUD = {(x["chapter"], x["name_zh"]): x for x in (json.load(open(af, encoding="utf-8")) if os.path.exists(af) else [])}
    tot = Counter()
    for f in sorted(glob.glob(os.path.join(CASES, "raw_*.json"))):
        ch = os.path.basename(f)[4:-5]
        raw = json.load(open(f, encoding="utf-8"))
        ver = [json.load(open(g, encoding="utf-8")) for g in sorted(glob.glob(os.path.join(CASES, "verify_%s*.json" % ch)))]
        ents = [x for v in ver for x in v.get("entries", [])]
        missed = [x for v in ver for x in v.get("missed", [])]
        idx = Counter(x["index"] for x in ents)
        if sorted(idx) != list(range(len(raw))) or max(idx.values()) > 1:
            find["verdicts do not match the raw list"].append("%s raw %d verdicts %d dup %s" % (
                ch, len(raw), len(ents), [k for k, n in idx.items() if n > 1]))
        v = Counter(x["verdict"] for x in ents)
        tot.update(v); tot["raw"] += len(raw); tot["added"] += len(missed)
        aud_drop = sum(1 for (c_, n_), x in AUD.items() if c_ == ch and x.get("drop"))
        tot["audit drop"] += aud_drop
        expect = len(raw) - v["drop"] + len(missed) - aud_drop
        got = sum(c["chapter"] == ch for c in cases)
        if expect != got:
            find["chapter count mismatch"].append("%s expected %d in bank %d" % (ch, expect, got))
        inbank = {c["name_zh"]: c for c in cases if c["chapter"] == ch}
        for x in ents:
            r = dict(raw[x["index"]], **x.get("fixed", {})) if x["verdict"] == "fix" else raw[x["index"]]
            if x["verdict"] == "drop":
                if raw[x["index"]]["name_zh"] in inbank and not any(
                        y["verdict"] != "drop" and dict(raw[y["index"]], **y.get("fixed", {}))["name_zh"] == raw[x["index"]]["name_zh"] for y in ents):
                    find["dropped entry still in bank"].append("%s %s" % (ch, raw[x["index"]]["name_zh"]))
                continue
            a = AUD.get((ch, r["name_zh"]))
            if a and a.get("drop"):
                if r["name_zh"] in inbank:
                    find["audit-dropped entry still in bank"].append("%s %s" % (ch, r["name_zh"]))
                continue
            if a:
                r = dict(r, **a.get("fixed", {}))
            b = inbank.get(r["name_zh"])
            if b is None:
                find["kept entry missing from bank"].append("%s %s" % (ch, r["name_zh"])); continue
            if str(r.get("place_time", "")).strip().lower() in ("not stated", "none", "n/a"):
                r = dict(r, place_time="")              # the build blanks these
            for k in ("phenomenon", "constraint", "conclusion", "place_time", "source", "kind", "pages", "problem_types"):
                if b[k] != r[k]:
                    find["bank differs from raw+fix"].append("%s %s %s" % (ch, r["name_zh"], k))
            if not b["checked"]:
                find["checked flag wrong"].append("%s %s" % (ch, r["name_zh"]))
        for m in missed:
            a = AUD.get((ch, m["name_zh"]))
            if a and a.get("drop"):
                if m["name_zh"] in inbank:
                    find["audit-dropped entry still in bank"].append("%s %s" % (ch, m["name_zh"]))
                continue
            b = inbank.get(m["name_zh"])
            if b is None or b["checked"]:
                find["added entry missing or marked checked"].append("%s %s" % (ch, m["name_zh"]))
    counts = {"reader entries": tot["raw"], "ok": tot["ok"], "fix": tot["fix"], "drop": tot["drop"], "added by checkers": tot["added"],
              "in bank": len(cases), "single-reader": sum(not c["checked"] for c in cases), "chapters": len(bank["chapters"]),
              "tags": len(tags), "not-stated constraint": sum(c["constraint"].strip().lower().startswith("not stated") for c in cases),
              "not-stated conclusion": sum(c["conclusion"].strip().lower().startswith("not stated") for c in cases),
              "with uncertain note": sum(bool(c["uncertain"]) for c in cases)}
    counts["dropped by audit"] = tot["audit drop"]
    if tot["raw"] - tot["drop"] + tot["added"] - tot["audit drop"] != len(cases):
        find["total mismatch"].append(str(counts))
    print("COUNTS", json.dumps(counts, ensure_ascii=False))
    print("TAGS", ", ".join("%s %d" % kv for kv in tags.most_common()))
    for k in sorted(find):
        v = find[k]
        print("\n[%d] %s" % (len(v), k))
        for x in v[:12]:
            print("    " + x)
        if len(v) > 12:
            print("    … %d more" % (len(v) - 12))
    json.dump({"counts": counts, "findings": find}, open(os.path.join(CASES, "audit_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
