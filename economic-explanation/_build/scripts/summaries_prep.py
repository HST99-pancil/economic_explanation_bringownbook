"""Split the sections into batches for the summary agents: one JSON file per batch with each section's key and the
text of its own pages (first 2,400 and last 800 characters when longer). Usage: summaries_prep.py <n_batches>"""
import json, os, re, sys
import pandas as pd
from common import *

SD = os.path.join(BUILD, "summaries")


def main():
    os.makedirs(SD, exist_ok=True)
    n = int(sys.argv[1])
    pages = pd.read_parquet(os.path.join(OUT, BOOK + "_pages.parquet")).set_index("pdf_page")
    secs = pd.read_parquet(os.path.join(OUT, BOOK + "_sections.parquet"))
    items = []
    for r in secs.itertuples():
        key = "%s|%s|%d" % (r.chapter_no if isinstance(r.chapter_no, str) else "v%d" % vol(r.pdf_page_start), r.section_title, r.pdf_page_start)
        txt = "\n\n".join(re.sub(r"^<!--.*?-->\s*", "", pages.loc[p, "text_final"])
                          for p in range(r.pdf_page_start, r.pdf_page_end + 1))
        if len(txt) > 3200:
            txt = txt[:2400] + "\n\n[……中略……]\n\n" + txt[-800:]
        items.append({"key": key, "chapter": r.chapter_title, "section": r.section_title, "type": r.section_type,
                      "text": txt})
    total = sum(len(i["text"]) for i in items)
    per = total / n
    batch, size, k = [], 0, 0
    for it in items:
        batch.append(it); size += len(it["text"])
        if size >= per and k < n - 1:
            json.dump(batch, open(os.path.join(SD, "batch_%02d.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            batch, size, k = [], 0, k + 1
    json.dump(batch, open(os.path.join(SD, "batch_%02d.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(items), "sections,", total, "chars,", k + 1, "batches")


def vol(p):
    from structure import volume_of
    return volume_of(p)


if __name__ == "__main__":
    main()
