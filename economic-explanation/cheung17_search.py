"""Find a term in the cheung17 index and print where it is, ready to cite.
Usage:  py -3 -X utf8 cheung17_search.py 租值消散          every body page with the term, with a short context
        py -3 -X utf8 cheung17_search.py 租值消散 -c       hits per chapter only (where the book treats it)
        py -3 -X utf8 cheung17_search.py 租值消散 -s       sections whose title or summary has the term
The context is 12 characters each side: enough to judge the hit, not a quotation. Check the page image before quoting."""
import os, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
VOL = "一二三四五"


def cite(chapter_no, printed):
    return "卷%s p.%s" % (VOL[int(str(chapter_no)[0]) - 1], printed)


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    term, mode = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "")
    if mode == "-s":
        s = pd.read_parquet(os.path.join(HERE, "cheung17_sections.parquet"))
        hit = s[s.section_title.str.contains(term, regex=False) | s.summary.fillna("").str.contains(term, regex=False)]
        for r in hit.itertuples():
            print("%s-%s | %s | %s" % (cite(r.chapter_no, r.printed_page_start), r.printed_page_end, r.chapter_title, r.section_title))
        print(len(hit), "sections"); return
    p = pd.read_parquet(os.path.join(HERE, "cheung17_pages.parquet"))
    p = p[(p.page_type == "body") & p.text_final.str.contains(term, regex=False)]
    if mode == "-c":
        n = p.groupby(["chapter_no", "chapter_title"], sort=False).text_final.apply(lambda x: int(x.str.count(term).sum()))
        for (no, title), k in n.sort_values(ascending=False).items():
            print("%4d | 卷%s %s" % (k, VOL[int(no[0]) - 1], title))
        return
    for r in p.itertuples():
        i = r.text_final.find(term)
        ctx = r.text_final[max(0, i - 12): i + len(term) + 12].replace("\n", " ")
        print("%s (pdf %d)%s | %s | %s" % (cite(r.chapter_no, r.printed_page), r.pdf_page, " [flagged]" if r.flagged else "", r.section_title, ctx))
    print(len(p), "pages")


if __name__ == "__main__":
    main()
