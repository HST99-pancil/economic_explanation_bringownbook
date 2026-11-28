"""Prepare the eye spot-check: for each chosen page, top and bottom crops of the page image (full resolution,
10% overlap) and the page's text_final as a text file. Usage: spotcheck_prep.py <seed> [extra pages, comma-separated]"""
import os, random, sys
import pandas as pd
from PIL import Image
from common import *

SC = os.path.join(CACHE, "spotcheck")


def main():
    os.makedirs(SC, exist_ok=True)
    pages = pd.read_parquet(os.path.join(OUT, BOOK + "_pages.parquet"))
    body = pages[pages.page_type == "body"].pdf_page.tolist()
    random.seed(int(sys.argv[1]))
    pick = sorted(random.sample(body, 30))
    extra = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2] else []
    flagged = pages[pages.flagged].pdf_page.tolist()
    chosen = sorted(set(pick) | set(flagged) | set(extra))
    for p in chosen:
        im = Image.open(img_path(p))
        w, h = im.size
        im.crop((0, 0, w, int(h * 0.55))).save(os.path.join(SC, "p%04d_top.png" % p))
        im.crop((0, int(h * 0.45), w, h)).save(os.path.join(SC, "p%04d_bottom.png" % p))
        t = pages.loc[pages.pdf_page == p, "text_final"].iloc[0]
        with open(os.path.join(SC, "p%04d.txt" % p), "w", encoding="utf-8") as f:
            f.write(t)
    with open(os.path.join(SC, "pages.txt"), "w") as f:
        f.write("random: %s\nflagged: %s\nextra: %s\n" % (pick, flagged, extra))
    print("random", pick); print("flagged", len(flagged), flagged); print("total", len(chosen))


if __name__ == "__main__":
    main()
