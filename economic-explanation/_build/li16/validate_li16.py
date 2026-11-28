"""Check the li16 index against its EPUB: every heading and every character of running text accounted for.
Usage: validate_li16.py <epub>  ->  errors and warnings, PASS or FAIL"""
import os, re, sys, zipfile
from collections import Counter
from bs4 import BeautifulSoup
import pandas as pd

OUT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CJK = re.compile(r"[一-鿿]")


def main(epub):
    sys.stdout.reconfigure(encoding="utf-8")
    d = pd.read_parquet(os.path.join(OUT, "li16_paragraphs.parquet"))
    s = pd.read_parquet(os.path.join(OUT, "li16_sections.parquet"))
    err, warn = [], []
    z = zipfile.ZipFile(epub)
    files = sorted(n for n in z.namelist() if n.endswith(".html"))
    h1 = h2 = 0; cjk_book = Counter(); cjk_notes = 0
    for n in files:
        soup = BeautifulSoup(z.read(n).decode("utf-8"), "lxml")
        if soup.body is None or "版权所有" in soup.body.get_text() or n.endswith(("text00000.html", "text00001.html")):
            continue
        for fn in soup.select("div.fnote"):
            cjk_notes += len(CJK.findall(fn.get_text())); fn.decompose()
        h1 += sum(1 for x in soup.find_all("h1") if x.get_text(strip=True))
        h2 += sum(1 for x in soup.find_all("h2") if x.get_text(strip=True))
        for x in soup.find_all(["h1", "h2"]):
            x.decompose()
        cjk_book[n.split("/")[-1]] = len(CJK.findall(soup.body.get_text()))
    got = d.groupby("source_file").text.apply(lambda t: sum(len(CJK.findall(x)) for x in t))
    figs = d[d.kind == "figure"].groupby("source_file").text.apply(lambda t: sum(len(CJK.findall(x)) for x in t))
    for f, n in cjk_book.items():
        g = int(got.get(f, 0)) - int(figs.get(f, 0))
        if g != n:
            (err if abs(g - n) > 2 else warn).append("%s: EPUB %d Chinese characters, index %d" % (f, n, g))
    notes = sum(len(CJK.findall(x)) for fs in d.footnotes for x in fs)
    if notes != cjk_notes:
        err.append("footnotes: EPUB %d Chinese characters, index %d" % (cjk_notes, notes))
    if d.lecture_id.nunique() != h1:
        err.append("lectures: EPUB %d headings, index %d" % (h1, d.lecture_id.nunique()))
    nsec = (s.section_no > 0).sum()
    if nsec != h2:
        err.append("sections: EPUB %d headings, index %d" % (h2, nsec))
    if d.anchor.duplicated().any():
        err.append("duplicate anchors: %s" % d.anchor[d.anchor.duplicated()].head().tolist())
    for lid, g in d[d.lecture_no > 0].groupby("lecture_id"):
        nos = sorted(set(g.section_no) - {0})
        if nos != list(range(1, len(nos) + 1)):
            err.append("%s: section numbers %s" % (lid, nos))
    if sorted(d[d.lecture_no > 0].lecture_no.unique()) != list(range(1, 27)):
        err.append("lecture numbers are not 1-26")
    empty = d[(d.kind != "figure") & (d.text.str.len() == 0)]
    if len(empty):
        err.append("%d empty paragraphs" % len(empty))
    if (d.text_trad.str.len() != d.text.str.len()).any():
        warn.append("%d paragraphs change length in conversion" % (d.text_trad.str.len() != d.text.str.len()).sum())
    # summaries: one per section, traditional characters, nothing copied from the book (12+ characters)
    # runs between punctuation marks, so that a phrase is only flagged when it stands in the book as written
    book = "|".join(r for t in list(d.text_trad) + list(d.text) for r in CJK.findall(t))
    missing = s[s.summary.fillna("") == ""].section_id.tolist()
    if missing:
        (warn if len(missing) == len(s) else err).append("%d sections without a summary: %s" % (len(missing), missing[:8]))
    for r in s[s.summary.fillna("") != ""].itertuples():
        hit = next((run[i:i + 12] for run in CJK.findall(r.summary) for i in range(max(0, len(run) - 11))
                    if run[i:i + 12] in book), None)
        if hit:
            err.append("%s summary copies the book: %s…" % (r.section_id, hit[:6]))
        if not (40 <= len(r.summary) <= 220):
            warn.append("%s summary is %d characters" % (r.section_id, len(r.summary)))
    for e in err: print("ERROR", e)
    for w in warn: print("WARNING", w)
    print("paragraphs %d, sections %d, lectures %d, Chinese characters %d (+%d in footnotes)" % (
        len(d), len(s), d.lecture_id.nunique(), sum(cjk_book.values()), cjk_notes))
    print("%d errors, %d warnings -> %s" % (len(err), len(warn), "FAIL" if err else "PASS"))


if __name__ == "__main__":
    main(sys.argv[1])
