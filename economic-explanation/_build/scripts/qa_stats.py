"""Print the numbers the QA report needs from the pages parquet and the QA CSV."""
import os
import pandas as pd
from common import *
from structure import volume_of

p = pd.read_parquet(os.path.join(OUT, BOOK + "_pages.parquet"))
q = pd.read_csv(os.path.join(OUT, BOOK + "_qa_pages.csv"))
print("page_type", p.page_type.value_counts().to_dict())
print("text_source", p.text_source.value_counts().to_dict())
print("label_source", q.label_source.value_counts().to_dict())
print("flagged", int(p.flagged.sum()), "of", len(p))
reasons = q.flag_reasons.dropna().str.split("; ").explode().str.split(" ").str[0]
print("flag reasons", reasons.value_counts().to_dict())
body = q[q.page_type == "body"]
for c in ("cjk_recall", "cjk_precision"):
    print(c, "median %.4f  p10 %.4f  min %.4f" % (body[c].median(), body[c].quantile(.1), body[c].min()))
print("lines filled", int(q.lines_filled.sum()), "fills rejected", int(q.fills_rejected.sum()))
print("disputed rows", int(q.disputed_rows.sum()), "vote changes", int(q.vote_changes.sum()),
      "three-way", int(q.three_way.sum()), "pages re-read", int(p.retranscribed.sum()))
# offset map: runs of printed - pdf per volume
runs = []
for r in q.itertuples():
    off = None if pd.isna(r.printed_page) else int(r.printed_page) - r.pdf_page
    v = volume_of(r.pdf_page)
    if runs and runs[-1][0] == v and runs[-1][3] == off:
        runs[-1][2] = r.pdf_page
    else:
        runs.append([v, r.pdf_page, r.pdf_page, off])
print("offset runs (vol, first, last, printed-pdf):")
for x in runs:
    if x[3] is not None or x[2] - x[1] > 3:
        print("  ", x)
dups = p.printed_page.dropna()
print("repeated printed labels", int(dups.duplicated().sum()))
