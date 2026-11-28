"""Prepare the full proofread of body pages: top and bottom crops of each page image (full resolution, 10% overlap)
and the page's text_final as a text file, in batches of N pages for subagents.
Usage: proofread_prep.py [pages per batch, default 10]  ->  CACHE/proofread/p####_{top,bottom}.png, p####.txt, batches.json"""
import json, os, sys
import pandas as pd
from PIL import Image
from common import *

PR = os.path.join(CACHE, "proofread")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    os.makedirs(PR, exist_ok=True)
    pages = pd.read_parquet(os.path.join(OUT, BOOK + "_pages.parquet"))
    body = pages[pages.page_type == "body"].sort_values("pdf_page")
    for r in body.itertuples():
        p = r.pdf_page
        if not os.path.exists(os.path.join(PR, "p%04d_bottom.png" % p)):
            im = Image.open(img_path(p))
            w, h = im.size
            im.crop((0, 0, w, int(h * 0.55))).save(os.path.join(PR, "p%04d_top.png" % p))
            im.crop((0, int(h * 0.45), w, h)).save(os.path.join(PR, "p%04d_bottom.png" % p))
        with open(os.path.join(PR, "p%04d.txt" % p), "w", encoding="utf-8") as f:
            f.write(r.text_final)
    ps = body.pdf_page.tolist()
    batches = [ps[i:i + n] for i in range(0, len(ps), n)]
    json.dump(batches, open(os.path.join(PR, "batches.json"), "w"))
    print("body pages", len(ps), "batches", len(batches), "dir", PR)


if __name__ == "__main__":
    main()
