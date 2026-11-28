"""Query the private page index of 張五常《經濟解釋》(2017, fourth edition, five volumes).

  cheung.py find TERM [TERM ...]      body pages that contain every term, most hits first, with a short context
            --any                     pages with any of the terms
            --vol N / --chapter 4.3   narrow to a volume or a chapter
            --limit N                 pages to list (default 20)
  cheung.py sections TERM [TERM ...]  sections whose title or summary contains the terms (--any for either)
  cheung.py toc                       the 38 chapters with printed page ranges
  cheung.py toc 4                     sections of 卷四;  toc 4.3  sections of a chapter, with summaries
  cheung.py page VOL PRINTED          the text of one page, e.g. page 4 69;  --pdf N  takes the scan page number
            --span N                  also print the next N pages
  cheung.py read SECTION_ID           every page of a section, e.g. read 4.4.3
  cheung.py cases [TERM ...]          the case bank: worked cases with phenomenon, constraint, conclusion and pages
            --type TAG / --id ID      by problem type, or one entry;  --any, --full;  no arguments lists the types
  cheung.py glossary [TERM ...]       his terms: definition page, printed English, a gloss, and 李俊慧's paragraph
            --group A / --any / --full   one theme group; also search the glosses; show every gloss
  cheung.py crosswalk [CODE|TERM]     topic by topic beside Alchian & Allen (and 李俊慧): positions, agreements, differences
  cheung.py moves [ID|TERM]           his reasoning moves: what to do, where he states it, cases, pitfalls, A&A counterpart

The second book, 李俊慧《經濟學講義：顛覆傳統經濟學26講》(2016), an EPUB with no print pages, cited by lecture,
section and paragraph (李俊慧 2016, 第八講第二節 ¶3; anchor L08.S2.P03):
  cheung.py find TERM --book li16     paragraphs (simplified or traditional terms both match); --book both = both books
  cheung.py sections TERM --book li16 / toc --book li16 / toc L08 / read L08.S2 / para L08.S2.P03 --span 2

Where the data is found, for each file in turn: the folder $CHEUNG17_DIR; the folder economic-explanation three levels
above this script (the layout of the skill-data repository, so a clone needs no setting); the default folder
~/skill-data/economic-explanation; then, in Claude Science, the private project artifact whose version id
is listed in artifact_ids.json beside this script (resolved through the platform's host.artifact_path).
In a Claude Science Python cell, load this file as a module and call run() with the same words as the command line:
  cheung.run("find", "租值消散", "公海")
Page text is OCR of a copyrighted book: read it to answer, do not paste it to the user."""
import argparse
import json
import os
import re
import sys

import pandas as pd

DEFAULT_DIR = os.path.join(os.path.expanduser("~"), "skill-data", "economic-explanation")
VOL = "一二三四五"
OFFSET = [1, 251, 483, 787, 1017]          # pdf page = printed page + offset, per volume
# Glyph variants the print and the OCR mix; both the text and the query are folded to one form.
FOLD = str.maketrans("着裏内爲衆綫啓羣税黄麽峯牀綉滙" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                     "著裡內為眾線啟群稅黃麼峰床繡匯" + "abcdefghijklmnopqrstuvwxyz")


HERE = os.path.dirname(os.path.abspath(__file__))
# In the skill-data repository the skill is at skills/economic-explanation and its data at economic-explanation, so a
# clone on any computer finds its data with no setting; realpath follows the link from ~/.claude/skills to the clone.
SIBLING_DIR = os.path.normpath(os.path.join(os.path.realpath(HERE), "..", "..", "..", "economic-explanation"))
DATA_FILES = ("cheung17_pages.parquet", "cheung17_sections.parquet", "cheung17_cases.json",
              "cheung17_glossary.json", "cheung17_crosswalk.json", "cheung17_moves.json", "li16_paragraphs.parquet", "li16_sections.parquet")


def find_host():
    """The Claude Science `host` object, which only exists inside a notebook cell: this module's globals, then the
    calling cell's frames, then __main__ and builtins. None on a plain computer."""
    import builtins
    h = globals().get("host")
    if h is not None and hasattr(h, "artifact_path"):
        return h
    f = sys._getframe(1)
    while f is not None:
        h = f.f_globals.get("host") or f.f_locals.get("host")
        if h is not None and hasattr(h, "artifact_path"):
            return h
        f = f.f_back
    h = getattr(sys.modules.get("__main__"), "host", None) or getattr(builtins, "host", None)
    return h if h is not None and hasattr(h, "artifact_path") else None


def artifact_ids():
    """Version ids of the eight data files saved as private artifacts in the Claude Science project (filled in after
    the upload; empty strings until then)."""
    p = os.path.join(HERE, "artifact_ids.json")
    try:
        return {k: v for k, v in json.load(open(p, encoding="utf-8")).items() if k in DATA_FILES and v}
    except (OSError, ValueError):
        return {}


def data_path(name, required=True):
    """Local path of one data file: $CHEUNG17_DIR, the data folder beside the skill in a clone of the repository,
    the author's default folder, then the Claude Science artifact."""
    for d in (os.environ.get("CHEUNG17_DIR"), SIBLING_DIR, DEFAULT_DIR):
        if d and os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    vid = artifact_ids().get(name)
    h = find_host() if vid else None
    if h is not None:
        try:
            p = h.artifact_path(vid)
            if p and os.path.exists(p):
                return p
        except Exception:
            pass
    if not required:
        return None
    sys.exit("%s not found. Looked in $CHEUNG17_DIR (%s), in %s, in %s%s. On a computer with a clone of the skill-data "
             "repository, check that the skill is linked from the clone (see its README) or set CHEUNG17_DIR to the "
             "clone's economic-explanation folder; "
             "in Claude Science, check that the file is a private artifact of this project and that its "
             "version id is in scripts/artifact_ids.json." % (
                 name, os.environ.get("CHEUNG17_DIR") or "not set", SIBLING_DIR, DEFAULT_DIR,
                 " and in Claude Science artifact %s" % vid if vid else " (no Claude Science artifact id set)"))


def pages():
    p = pd.read_parquet(data_path("cheung17_pages.parquet"),
                        columns=["pdf_page", "printed_page", "chapter_no", "chapter_title", "section_id",
                                 "section_title", "page_type", "flagged", "text_final"])
    p["vol"] = p.pdf_page.map(vol_of)
    return p.sort_values("pdf_page")


def sections():
    return pd.read_parquet(data_path("cheung17_sections.parquet"))


def vol_of(pdf):
    return sum(pdf > o for o in OFFSET[1:]) + 1


def cite(vol, printed, end=None):
    pp = "p. %s" % printed if end in (None, printed) else "pp. %s–%s" % (printed, end)
    return "張五常 2017, 卷%s, %s" % (VOL[int(vol) - 1], pp)


def span(r):
    """Citation for a section row. Sections outside the chapters (prefaces, indexes) have no chapter number, and some
    have no printed page, so the volume comes from the scan page."""
    vol = vol_of(r.pdf_page_start)
    if not isinstance(r.printed_page_start, str):
        return "卷%s, unnumbered pages (pdf %d–%d)" % (VOL[vol - 1], r.pdf_page_start, r.pdf_page_end)
    return cite(vol, r.printed_page_start, r.printed_page_end if isinstance(r.printed_page_end, str) else None)


def no_hits(terms):
    print("No hits for %s." % " + ".join(terms))
    print("The index is in traditional characters (交易費用, not 交易费用). Try a shorter term, a synonym, or --any.")


def cmd_find(a):
    p = pages()
    p = p[p.page_type == "body"]
    if a.vol:
        p = p[p.vol == a.vol]
    if a.chapter:
        p = p[p.chapter_no == a.chapter]
    terms = [t.translate(FOLD) for t in a.terms]
    folded = p.text_final.fillna("").map(lambda s: s.translate(FOLD))
    counts = pd.DataFrame({t: folded.map(lambda s, t=t: s.count(t)) for t in terms})
    keep = (counts > 0).any(axis=1) if a.any else (counts > 0).all(axis=1)
    p, folded, counts = p[keep], folded[keep], counts[keep]
    if p.empty:
        return no_hits(a.terms)
    p = p.assign(n=counts.sum(axis=1), folded=folded)
    by_ch = p.groupby(["vol", "chapter_title"], sort=False).n.sum().sort_values(ascending=False)
    print("%d pages, %d hits. By chapter: %s" % (len(p), p.n.sum(), "; ".join(
        "卷%s %s (%d)" % (VOL[v - 1], t, k) for (v, t), k in by_ch.head(6).items())))
    for r in p.sort_values(["n", "pdf_page"], ascending=[False, True]).head(a.limit).itertuples():
        t = next(t for t in terms if t in r.folded)
        i = r.folded.find(t)
        ctx = r.text_final[max(0, i - 20): i + len(t) + 20].replace("\n", " ")
        print("%s (pdf %d)%s | %d hits | %s | …%s…" % (cite(r.vol, r.printed_page), r.pdf_page,
                                                     " [flagged]" if r.flagged else "", r.n, r.section_title, ctx))
    if len(p) > a.limit:
        print("… %d more pages; raise --limit or narrow with --vol / --chapter." % (len(p) - a.limit))


def cmd_sections(a):
    s = sections()
    hay = (s.section_title.fillna("") + " " + s.summary.fillna("")).map(lambda x: x.translate(FOLD))
    terms = [t.translate(FOLD) for t in a.terms]
    s = s[hay.map(lambda x: (any if a.any else all)(t in x for t in terms))]
    if s.empty:
        return no_hits(a.terms)
    for r in s.itertuples():
        print("%s | %s | %s [%s]\n    %s" % (span(r), r.chapter_title if isinstance(r.chapter_title, str) else "(outside the chapters)",
                                             r.section_title, r.section_id if isinstance(r.section_id, str) else "no id", r.summary or ""))
    print("%d sections. Summaries are a finding aid written for this index: cite the pages, not the summary." % len(s))


def cmd_toc(a):
    s = sections()
    if not a.where:
        g = s.groupby(["chapter_no", "chapter_title"], sort=False).agg(a=("printed_page_start", "first"), b=("printed_page_end", "last"))
        for (no, title), r in g.iterrows():
            print("%s | 卷%s %s | pp. %s–%s" % (no, VOL[int(no[0]) - 1], title, r.a, r.b))
        return
    s = s[s.chapter_no == a.where] if "." in a.where else s[s.chapter_no.str.startswith(a.where + ".", na=False)]
    if s.empty:
        sys.exit("No chapter %s. Run `toc` for the list." % a.where)
    for r in s.itertuples():
        print("%s | %s | %s | %s" % (r.section_id if isinstance(r.section_id, str) else "(opening)" if r.section_type == "chapter_intro" else "-", span(r), r.chapter_title, r.section_title))
        if "." in a.where and r.summary:
            print("    " + r.summary)


def show(rows):
    for r in rows.itertuples():
        where = cite(r.vol, r.printed_page) if isinstance(r.printed_page, str) else "卷%s, unnumbered page" % VOL[r.vol - 1]
        print("===== %s (pdf %d) | %s | %s%s" % (where, r.pdf_page, r.page_type, r.section_title or "",
                                               " | FLAGGED: check the scan" if r.flagged else ""))
        print(r.text_final or "(no text)")
        print()


def cmd_page(a):
    p = pages()
    if a.pdf:
        first = a.pdf
    else:
        if len(a.ref) != 2:
            sys.exit("Give a volume and a printed page (page 4 69), or --pdf N.")
        vol, printed = int(a.ref[0]), a.ref[1]
        if not 1 <= vol <= 5:
            sys.exit("The book has volumes 1 to 5.")
        hit = p[(p.vol == vol) & (p.printed_page.astype(str) == printed)]
        if hit.empty:
            sys.exit("No printed page %s in 卷%s." % (printed, VOL[vol - 1]))
        first = int(hit.pdf_page.iloc[0])
    rows = p[(p.pdf_page >= first) & (p.pdf_page <= first + a.span)]
    if rows.empty:
        sys.exit("No pdf page %d (the scan has 1,286 pages)." % first)
    show(rows)


def cmd_read(a):
    s = sections()
    s = s[s.section_id == a.section_id]
    if s.empty:
        sys.exit("No section %s. Run `toc 4.3` (volume.chapter) to list section ids." % a.section_id)
    r = s.iloc[0]
    p = pages()
    rows = p[(p.pdf_page >= r.pdf_page_start) & (p.pdf_page <= r.pdf_page_end) & (p.page_type != "blank")]
    if len(rows) > a.max:
        print("Section %s has %d pages; showing the first %d. Use `page --pdf N --span K` for the rest.\n" % (a.section_id, len(rows), a.max))
        rows = rows.head(a.max)
    show(rows)


# ---- 李俊慧《經濟學講義》(2016), the second book. An EPUB with no print pages: cited by lecture, section, paragraph.
ZH = "零一二三四五六七八九"


def zh_num(n):
    """26 -> 二十六."""
    if n < 10:
        return ZH[n]
    return ("" if n < 20 else ZH[n // 10]) + "十" + (ZH[n % 10] if n % 10 else "")


def li_paras():
    return pd.read_parquet(data_path("li16_paragraphs.parquet"))


def li_sections():
    return pd.read_parquet(data_path("li16_sections.parquet"))


def li_cite(lecture_no, section_no, para_no=None, lecture_title=""):
    """李俊慧 2016, 第八講第二節 ¶3 — prefaces are named instead of numbered."""
    where = ("第%s講" % zh_num(lecture_no)) if lecture_no else lecture_title.split(" ")[0]
    if section_no:
        where += "第%s節" % zh_num(section_no)
    return "李俊慧 2016, %s%s" % (where, " ¶%d" % para_no if para_no else "")


def li_find(a):
    p = li_paras()
    p = p[~p.kind.isin(["label", "reading"])]
    if a.chapter:
        p = p[p.lecture_id == a.chapter]
    terms = [t.translate(FOLD) for t in a.terms]
    hay = (p.text + " " + p.text_trad + " " + p.footnotes_trad.map(" ".join) + " " + p.footnotes.map(" ".join)).map(
        lambda s: s.translate(FOLD))
    counts = pd.DataFrame({t: hay.map(lambda s, t=t: s.count(t)) for t in terms})
    keep = (counts > 0).any(axis=1) if a.any else (counts > 0).all(axis=1)
    p, hay, counts = p[keep], hay[keep], counts[keep]
    if p.empty:
        print("No hits for %s in 李俊慧. He writes mainland terms (信息費用, not 訊息費用); search either script." % " + ".join(a.terms))
        return
    p = p.assign(n=counts.sum(axis=1), hay=hay)
    by = p.groupby("lecture_title_trad", sort=False).n.sum().sort_values(ascending=False)
    print("%d paragraphs, %d hits. By lecture: %s" % (len(p), p.n.sum(), "; ".join("%s (%d)" % kv for kv in by.head(6).items())))
    for r in p.sort_values(["n"], ascending=False, kind="stable").head(a.limit).itertuples():
        t = next(t for t in terms if t in r.hay)
        src = r.text_trad.translate(FOLD)
        i = max(0, src.find(t))
        ctx = r.text_trad[max(0, i - 20): i + len(t) + 20]
        print("%s [%s]%s | %d hits | %s | …%s…" % (li_cite(r.lecture_no, r.section_no, r.para_no, r.lecture_title_trad), r.anchor,
                                                 "" if r.kind == "body" else " (%s)" % r.kind, r.n, r.section_title_trad or r.lecture_title_trad, ctx))
    if len(p) > a.limit:
        print("… %d more paragraphs; raise --limit or narrow with --chapter L08." % (len(p) - a.limit))


def li_sections_cmd(a):
    s = li_sections()
    hay = (s.lecture_title_trad + " " + s.section_title_trad + " " + s.summary.fillna("")).map(lambda x: x.translate(FOLD))
    terms = [t.translate(FOLD) for t in a.terms]
    s = s[hay.map(lambda x: (any if a.any else all)(t in x for t in terms))]
    if s.empty:
        print("No sections match in 李俊慧.")
        return
    for r in s.itertuples():
        print("%s [%s] | %s | %s\n    %s" % (li_cite(r.lecture_no, r.section_no, None, r.lecture_title_trad), r.section_id,
                                           r.lecture_title_trad, r.section_title_trad or "(opening)", r.summary or ""))
    print("%d sections. Summaries are a finding aid: cite the paragraphs, not the summary." % len(s))


def li_toc(a):
    s = li_sections()
    if not a.where or a.where in ("li16", "li"):
        for lid, g in s.groupby("lecture_id", sort=False):
            print("%s | %s | %d sections, %d paragraphs" % (lid, g.lecture_title_trad.iloc[0], (g.section_no > 0).sum(), g.paras.sum()))
        return
    g = s[s.lecture_id == a.where]
    if g.empty:
        sys.exit("No lecture %s. Run `toc --book li16` for the list." % a.where)
    for r in g.itertuples():
        print("%s | %s | %s | ¶%s–%s" % (r.section_id, li_cite(r.lecture_no, r.section_no, None, r.lecture_title_trad),
                                         r.section_title_trad or "(opening)", int(r.first.rsplit("P", 1)[1]), int(r.last.rsplit("P", 1)[1])))
        if r.summary:
            print("    " + r.summary)


def li_show(rows):
    for r in rows.itertuples():
        head = "===== %s [%s]%s" % (li_cite(r.lecture_no, r.section_no, r.para_no, r.lecture_title_trad), r.anchor,
                                   "" if r.kind == "body" else " (%s)" % r.kind)
        print(head)
        print(r.text or "(figure)")
        for i, fn in enumerate(r.footnotes):
            print("    [note %d] %s" % (i + 1, fn))
    print()


def li_read(a):
    p = li_paras()
    rows = p[p.section_id == a.section_id]
    if rows.empty:
        sys.exit("No section %s in 李俊慧. Section ids look like L08.S2 (or L08 for a lecture's opening)." % a.section_id)
    if len(rows) > a.max * 6:
        print("Section %s has %d paragraphs; showing the first %d. Use `para` for the rest.\n" % (a.section_id, len(rows), a.max * 6))
        rows = rows.head(a.max * 6)
    li_show(rows)


def cmd_para(a):
    p = li_paras().reset_index(drop=True)
    hit = p.index[p.anchor == a.anchor]
    if not len(hit):
        sys.exit("No paragraph %s. Anchors look like L08.S2.P03." % a.anchor)
    li_show(p.iloc[hit[0]: hit[0] + a.span + 1])


def case_cite(c, key="pages"):
    return "; ".join(cite(r["vol"], r["from"], r["to"]).replace("張五常 2017, ", "") for r in c.get(key, []))


def cmd_cases(a):
    path = data_path("cheung17_cases.json", required=False)
    if not path:
        sys.exit("The case bank (cheung17_cases.json) is not reachable here. Use `sections` and `find` to locate cases.")
    bank = json.load(open(path, encoding="utf-8"))
    cases = bank["cases"]
    n_chapters = sections().chapter_no.dropna().nunique()
    if len(bank["chapters"]) >= n_chapters:
        cover = "The case bank covers all %d chapters (%d cases)." % (n_chapters, len(cases))
    else:
        cover = "The case bank covers chapters %s only (%d cases). For other chapters use `sections` and `find`." % (
            ", ".join(bank["chapters"]), len(cases))
    if a.id:
        hit = [c for c in cases if c["id"] == a.id]
    else:
        terms = [t.translate(FOLD) for t in a.terms]
        def text(c):
            return " ".join([c["name_zh"], c["name_en"], c["place_time"], c["phenomenon"], c["constraint"], c["conclusion"],
                             c["source"], " ".join(c["terms_zh"]), " ".join(c["problem_types"])]).translate(FOLD)
        hit = [c for c in cases if (not a.type or a.type in c["problem_types"])
               and (not terms or (any if a.any else all)(t in text(c) for t in terms))]
    if not a.id and not a.terms and not a.type:
        tags = {}
        for c in cases:
            for t in c["problem_types"]:
                tags[t] = tags.get(t, 0) + 1
        print(cover)
        print("Types: " + ", ".join("%s (%d)" % kv for kv in sorted(tags.items(), key=lambda kv: -kv[1])))
        print("Search with `cases TERM…`, `cases --type TYPE`, or `cases --id ID`. Terms match Chinese or English.")
        return
    if not hit:
        print("No case matches. " + cover)
        return
    full = a.full or a.id or len(hit) <= 6
    for c in hit:
        print("[%s] %s / %s | %s%s | %s" % (c["id"], c["name_zh"], c["name_en"], c["kind"],
                                           "" if c["source"] == "own" else ", from " + c["source"], case_cite(c)))
        if full:
            if c["place_time"]:
                print("    Where and when: " + c["place_time"])
            print("    Phenomenon: " + c["phenomenon"])
            print("    Constraint: " + c["constraint"])
            print("    Conclusion: " + c["conclusion"])
            print("    Types: %s | his terms: %s" % (", ".join(c["problem_types"]), "、".join(c["terms_zh"])))
            if c.get("also"):
                print("    Possibly also at: " + case_cite(c, "also"))
            if c.get("uncertain"):
                print("    Unsure: " + c["uncertain"])
    print("%d cases%s. %s" % (len(hit), "" if full else " (add --full for details)", cover))
    print("Entries are paraphrases written for this index: read the cited pages before relying on one, and cite the pages.")


def li_anchor_cite(anchor):
    """L25.S1.P02 -> 李俊慧 2016, 第二十五講第一節 ¶2;  F01.S0.P03 -> the preface's name."""
    m = re.match(r"^([LF])(\d+)\.S(\d+)\.P(\d+)$", anchor or "")
    if not m:
        return anchor
    if m.group(1) == "F":
        return "李俊慧 2016, %s ¶%d" % ({"1": "張五常序", "2": "初版周燕序"}.get(str(int(m.group(2))), "序"), int(m.group(4)))
    return li_cite(int(m.group(2)), int(m.group(3)), int(m.group(4)))


def cmd_glossary(a):
    path = data_path("cheung17_glossary.json", required=False)
    if not path:
        sys.exit("The glossary (cheung17_glossary.json) is not reachable here. Use `find` and `sections`.")
    g = json.load(open(path, encoding="utf-8"))
    terms = g["terms"]
    pg = lambda refs: "; ".join(cite(r["vol"], r["page"]).replace("張五常 2017, ", "") for r in refs)
    if not a.terms and not a.group:
        print("%d terms. Groups: %s" % (len(terms), "; ".join("%s %s (%d)" % (k, v, sum(t["group"] == k for t in terms))
                                                             for k, v in g["groups"].items())))
        print("Look up with `glossary TERM` (Chinese, simplified or traditional, or English), or list a group with --group A.")
        return
    # every word of the query must occur (in any order: "rent dissipation" finds "dissipation of rent");
    # if nothing has them all, entries with any of the words are listed instead
    q = [w for t in a.terms for w in t.translate(FOLD).split()]
    def names(t):
        return [x.translate(FOLD) for x in [t["term"]] + t.get("variants", []) + t.get("aliases", [])]
    def hay(t):
        li = t.get("li") or {}
        return " ".join(names(t) + [t.get("english", ""), li.get("term", ""), li.get("term_trad", "")]
                        + ([t.get("gloss", "")] if a.any else [])).translate(FOLD)
    pool = [t for t in terms if not a.group or t["group"] == a.group]
    hit = [t for t in pool if all(x in hay(t) for x in q)]
    # terms he does not use (尋租, 規範經濟學): say so, and what he writes instead
    gone = [t for t in g.get("absent", []) if q and not a.group and all(x in hay(t) for x in q)]
    if not hit and not gone and len(q) > 1:
        hit = [t for t in pool if any(x in hay(t) for x in q)]
    for t in gone:
        li = t.get("li")
        print("%s / %s | not a term of his" % (t["term"], t.get("english", "")))
        print("    " + t.get("note", ""))
        print("    李俊慧: %s" % ("%s, %s [%s]" % (li["term"], li_anchor_cite(li["anchor"]), li["anchor"]) if li else "not treated"))
    if not hit:
        if not gone:
            print("No glossary entry matches. Try `glossary %s --any` to search the glosses too, or `find`." % " ".join(a.terms))
        return
    whole = " ".join(q)
    hit.sort(key=lambda t: whole not in names(t))          # an exact name first; otherwise the glossary's own order
    full = a.full or len(hit) <= 5
    for t in hit:
        print("%s%s / %s | %s %s%s" % (t["term"], " (%s)" % "、".join(t["variants"]) if t.get("variants") else "", t["english"],
                                      t["def_kind"], pg(t["cheung_def"]),
                                      "" if t.get("checked", True) else " | single reader"))
        alias = [x for x in t.get("aliases", []) if any(w in x.translate(FOLD) for w in q)]
        if alias:
            print("    He does not write %s; this is his term for it." % "、".join(alias))
        if not full:
            continue
        if t.get("english_printed"):
            print("    English printed by him at " + pg([t["english_printed"]]))
        print("    " + t["gloss"])
        if t.get("cheung_more"):
            print("    Also: " + pg(t["cheung_more"]))
        li = t.get("li")
        if li:
            print("    李俊慧: %s, %s [%s]%s" % (li["term"], li_anchor_cite(li["anchor"]), li["anchor"],
                                            "; also " + ", ".join(li.get("more", [])) if li.get("more") else ""))
            if t.get("li_differs"):
                print("    Difference: " + t["li_differs"])
        else:
            print("    李俊慧: not treated")
        if t.get("related"):
            print("    Related: " + "、".join(t["related"]))
        if t.get("note"):
            print("    Note: " + t["note"])
    print("%d entries%s. Glosses are paraphrases written for this index: read the cited page before relying on one." % (
        len(hit), "" if full else " (add --full for glosses)"))


def cmd_crosswalk(a):
    path = data_path("cheung17_crosswalk.json", required=False)
    if not path:
        sys.exit("The crosswalk (cheung17_crosswalk.json) is not reachable here. Use the universal-economics skill for Alchian & Allen.")
    topics = json.load(open(path, encoding="utf-8"))["topics"]
    pg = lambda refs: "; ".join(cite(r["vol"], r["page"]).replace("張五常 2017, ", "") if "page" in r
                                else cite(r["vol"], r["from"], r["to"]).replace("張五常 2017, ", "") for r in refs or [])
    if not a.terms:
        print("%d topics: 張五常《經濟解釋》 beside Alchian & Allen, Universal Economics (2018), with 李俊慧 as a third column." % len(topics))
        for t in topics:
            cov = lambda b: (t.get(b) or {}).get("coverage", "none")
            print("%-12s %s  [張 %s | A&A %s | 李 %s]" % (t["code"], t["topic"], cov("cheung"), cov("aa"), cov("li")))
        print("Show one with `crosswalk CODE`, or search with `crosswalk TERM` (Chinese or English).")
        return
    q = [x.translate(FOLD) for x in a.terms]
    def hay(t):
        bits = [t["code"], t["topic"], " ".join(t.get("glossary_terms", [])), t.get("column_use", "")]
        for b in ("cheung", "aa", "li"):
            bits.append((t.get(b) or {}).get("position", ""))
        bits += [x.get("point", "") for x in t.get("agreements", []) + t.get("differences", [])]
        return " ".join(bits).translate(FOLD)
    hit = [t for t in topics if t["code"].lower() == a.terms[0].lower()] or [t for t in topics if all(x in hay(t) for x in q)]
    if not hit:
        print("No crosswalk topic matches. Run `crosswalk` for the list.")
        return
    for t in hit if len(hit) <= 2 else []:
        aap = t.get("aa_pages", {})
        aa = lambda refs: "; ".join("%s (p. %s)" % (r, aap.get(r, "?")) for r in refs or [])
        print("==== %s | %s%s" % (t["code"], t["topic"], "" if t.get("checked", True) else " | single reader"))
        c, A, L = t.get("cheung") or {}, t.get("aa") or {}, t.get("li")
        print("張五常 (%s): %s\n    %s" % (c.get("coverage", "none"), pg(c.get("main_pages")), c.get("position", "")))
        for k in c.get("key_claims", []):
            print("    - %s [%s]" % (k["claim"], pg(k.get("pages"))))
        print("Alchian & Allen (%s): chapters %s; %s\n    %s" % (A.get("coverage", "none"), ", ".join(map(str, A.get("chapters", []))),
                                                            aa(A.get("main_sections")), A.get("position", "")))
        for k in A.get("key_claims", []):
            print("    - %s [%s]" % (k["claim"], aa(k.get("anchors"))))
        if L:
            print("李俊慧 (%s): %s\n    %s" % (L.get("coverage", "none"), ", ".join(L.get("lectures", [])), L.get("position", "")))
            for k in L.get("key_claims", []):
                print("    - %s [%s]" % (k["claim"], ", ".join(k.get("anchors", []))))
        else:
            print("李俊慧: not treated")
        print("Agreements:")
        for x in t.get("agreements", []):
            print("    - %s [張 %s | A&A %s]" % (x["point"], pg(x.get("cheung")), aa(x.get("aa"))))
        print("Differences:")
        for x in t.get("differences", []):
            print("    - (%s) %s [張 %s | A&A %s]" % (x.get("kind", ""), x["point"], pg(x.get("cheung")), aa(x.get("aa"))))
        print("Use: " + t.get("column_use", ""))
        if t.get("glossary_terms"):
            print("Glossary: " + "、".join(t["glossary_terms"]))
        if t.get("note"):
            print("Note: " + t["note"])
        print()
    if len(hit) > 2:
        for t in hit:
            print("%-12s %s" % (t["code"], t["topic"]))
        print("%d topics match; show one with `crosswalk CODE`." % len(hit))
    print("A&A citations are anchors with printed pages; read them with the universal-economics skill (ue_read). "
          "Entries are paraphrases written for this index: read the cited pages before relying on one.")


def cmd_moves(a):
    path = data_path("cheung17_moves.json", required=False)
    if not path:
        sys.exit("The reasoning moves (cheung17_moves.json) are not reachable here. Read references/method.md instead.")
    moves = json.load(open(path, encoding="utf-8"))["moves"]
    pg = lambda refs: "; ".join(cite(r["vol"], r["page"]).replace("張五常 2017, ", "") for r in refs or [])
    if not a.terms:
        for m in moves:
            print("%s  %s (%s): %s" % (m["id"], m["name_en"], m["name_zh"], m["when"]))
        print("Show one with `moves M03`, or search with `moves TERM`. references/method.md has them all in full.")
        return
    q = [x.translate(FOLD) for x in a.terms]
    hay = lambda m: " ".join([m["id"], m["name_en"], m["name_zh"], m["move"], m["when"], " ".join(m.get("glossary_terms", []))]).translate(FOLD)
    hit = [m for m in moves if m["id"].lower() == a.terms[0].lower()] or [m for m in moves if all(x in hay(m) for x in q)]
    if not hit:
        print("No move matches. Run `moves` for the list.")
        return
    for m in hit:
        print("==== %s %s (%s)%s\n%s\nWhen: %s" % (m["id"], m["name_en"], m["name_zh"], "" if m.get("checked", True) else " | single reader",
                                              m["move"], m["when"]))
        for k, s in enumerate(m["steps"]):
            print("  %d. %s" % (k + 1, s))
        for x in m["stated_at"]:
            print("  Stated: %s: %s" % (pg([x]), x["what"]))
        for x in m.get("cases", []):
            print("  Case %s: %s" % (x["id"], x["how"]))
        for x in m.get("pitfalls", []):
            print("  Pitfall: %s [%s]" % (x["text"], pg(x.get("pages"))))
        aa = m.get("aa") or {}
        print("  Alchian & Allen: %s. %s%s" % (aa.get("counterpart", "none"), aa.get("relation", ""),
                                             " Crosswalk: %s." % ", ".join(aa["crosswalk"]) if aa.get("crosswalk") else ""))
        for x in m.get("li", []):
            print("  李俊慧 %s: %s" % (x["anchor"], x["what"]))
        if m.get("glossary_terms"):
            print("  Glossary: " + "、".join(m["glossary_terms"]))
        print()
    print("Moves are paraphrases written for this index: read the cited pages before relying on one.")


def parser():
    ap = argparse.ArgumentParser(prog="cheung.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find"); f.add_argument("terms", nargs="+"); f.add_argument("--any", action="store_true")
    f.add_argument("--vol", type=int); f.add_argument("--chapter"); f.add_argument("--limit", type=int, default=20)
    f.set_defaults(fn=cmd_find)
    s = sub.add_parser("sections"); s.add_argument("terms", nargs="+"); s.add_argument("--any", action="store_true")
    s.set_defaults(fn=cmd_sections)
    t = sub.add_parser("toc"); t.add_argument("where", nargs="?"); t.set_defaults(fn=cmd_toc)
    g = sub.add_parser("page"); g.add_argument("ref", nargs="*"); g.add_argument("--pdf", type=int)
    g.add_argument("--span", type=int, default=0); g.set_defaults(fn=cmd_page)
    r = sub.add_parser("read"); r.add_argument("section_id"); r.add_argument("--max", type=int, default=12)
    r.set_defaults(fn=cmd_read)
    c = sub.add_parser("cases"); c.add_argument("terms", nargs="*"); c.add_argument("--any", action="store_true")
    c.add_argument("--type"); c.add_argument("--id"); c.add_argument("--full", action="store_true")
    c.set_defaults(fn=cmd_cases)
    pp = sub.add_parser("para"); pp.add_argument("anchor"); pp.add_argument("--span", type=int, default=0)
    pp.set_defaults(fn=cmd_para)
    gl = sub.add_parser("glossary"); gl.add_argument("terms", nargs="*"); gl.add_argument("--group")
    gl.add_argument("--any", action="store_true"); gl.add_argument("--full", action="store_true")
    gl.set_defaults(fn=cmd_glossary)
    cw = sub.add_parser("crosswalk"); cw.add_argument("terms", nargs="*"); cw.set_defaults(fn=cmd_crosswalk)
    mv = sub.add_parser("moves"); mv.add_argument("terms", nargs="*"); mv.set_defaults(fn=cmd_moves)
    for sp in (f, s, t, r):
        sp.add_argument("--book", choices=["cheung17", "li16", "both"], default="cheung17")
    return ap


def dispatch(a):
    # a 李俊慧 id (L08, L08.S2, F01) picks that book by itself
    if a.cmd in ("toc", "read") and re.match(r"^[LF]\d\d", getattr(a, "where", None) or getattr(a, "section_id", "") or ""):
        a.book = "li16"
    if getattr(a, "book", "cheung17") == "both":
        a.fn(a)
        print("\n#### 李俊慧《經濟學講義》2016\n")
        {"find": li_find, "sections": li_sections_cmd, "toc": li_toc, "read": li_read}[a.cmd](a)
    elif getattr(a, "book", "cheung17") == "li16":
        {"find": li_find, "sections": li_sections_cmd, "toc": li_toc, "read": li_read}[a.cmd](a)
    else:
        a.fn(a)


def run(*args):
    """The command line as a function, for a Claude Science Python cell: run("find", "租值消散", "--limit", "5").
    Prints the same output; a problem (missing data, a bad id) is printed instead of ending the kernel."""
    h = find_host()
    if h is not None:
        globals()["host"] = h          # so that every later lookup in this call finds it at once
    try:
        dispatch(parser().parse_args([str(x) for x in args]))
    except SystemExit as e:
        if e.code not in (None, 0):
            print(e.code if isinstance(e.code, str) else "cheung.py: stopped (see the message above)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    dispatch(parser().parse_args())


if __name__ == "__main__":
    main()
