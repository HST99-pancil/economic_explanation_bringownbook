"""Candidate glossary terms: Chinese terms printed with an English gloss in brackets, in both books.
Writes candidates.csv (term, english forms, count in cheung17, count in li16, first cheung17 page, first li16 anchor)."""
import os, re, sys
from collections import Counter, defaultdict
import pandas as pd
from opencc import OpenCC

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
EE = os.path.dirname(os.path.dirname(HERE))
s2t = OpenCC("s2tw").convert
# cheung17 is printed in traditional characters already; only li16 is converted (s2tw would turn 局限 into 侷限)
# a run of Chinese characters immediately followed by a bracketed English phrase
PAT = re.compile(r"([一-鿿]{2,10})\s*[（(]\s*([A-Za-z][A-Za-z .,'&/\-]{1,60}?)\s*[)）]")
STOP = set("的了是在和與而也或及等其這那此之")

def trim(zh):
    # keep the tail: the term usually ends right before the bracket; cut at the last function word
    for i in range(len(zh) - 2, -1, -1):
        if zh[i] in STOP:
            return zh[i + 1:]
    return zh

def scan(rows, conv=lambda x: x):
    hits = defaultdict(lambda: {"en": Counter(), "n": 0, "first": None})
    for loc, text in rows:
        for zh, en in PAT.findall(text or ""):
            zh = trim(conv(zh))
            if len(zh) < 2:
                continue
            h = hits[zh]
            h["en"][en.strip().lower()] += 1
            h["n"] += 1
            h["first"] = h["first"] or loc
    return hits

p = pd.read_parquet(os.path.join(EE, "cheung17_pages.parquet"))
p = p[p.page_type == "body"]
c = scan((("%s p.%s" % (str(r.chapter_no).split(".")[0], r.printed_page)), r.text_final) for r in p.itertuples())
d = pd.read_parquet(os.path.join(EE, "li16_paragraphs.parquet"))
l = scan(((r.anchor, r.text + " " + " ".join(r.footnotes)) for r in d.itertuples()), s2t)

rows = []
for zh in set(c) | set(l):
    en = (c[zh]["en"] if zh in c else Counter()) + (l[zh]["en"] if zh in l else Counter())
    rows.append(dict(term=zh, english="; ".join(e for e, _ in en.most_common(3)),
                     n_cheung=c[zh]["n"] if zh in c else 0, n_li=l[zh]["n"] if zh in l else 0,
                     first_cheung=c[zh]["first"] if zh in c else "", first_li=l[zh]["first"] if zh in l else ""))
df = pd.DataFrame(rows).sort_values(["n_cheung", "n_li"], ascending=False)
df.to_csv(os.path.join(HERE, "candidates.csv"), index=False, encoding="utf-8-sig")
print(len(df), "candidates;", (df.n_cheung > 0).sum(), "in cheung17,", (df.n_li > 0).sum(), "in li16,",
      ((df.n_cheung > 0) & (df.n_li > 0)).sum(), "in both")
