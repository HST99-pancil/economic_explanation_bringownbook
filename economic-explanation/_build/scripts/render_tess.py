"""Step 1-2: render every page to a 300 dpi greyscale PNG and run Tesseract (chi_tra, tessdata_best, psm 6) -> TSV.
Resumable: pages whose TSV exists are skipped."""
import os, subprocess, sys
from multiprocessing import Pool
import fitz
from common import *


def work(p):
    tsv = os.path.join(TSV, "p%04d" % p)
    if os.path.exists(tsv + ".tsv"):
        return p
    if not os.path.exists(img_path(p)):
        d = fitz.open(PDF_LOCAL)
        d[p - 1].get_pixmap(dpi=DPI, colorspace=fitz.csGRAY).save(img_path(p))
    subprocess.run([TE, "--tessdata-dir", TESSDATA, img_path(p), tsv, "-l", "chi_tra", "--psm", "6", "-c", "tessedit_create_tsv=1", "-c", "tessedit_create_txt=0"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
                   env=dict(os.environ, OMP_THREAD_LIMIT="1"))
    return p


if __name__ == "__main__":
    need_tesseract()
    for needed in (PDF_LOCAL, os.path.join(TESSDATA, "chi_tra.traineddata")):
        if not os.path.exists(needed):
            sys.exit("Missing %s. Copy your scan to book.pdf and chi_tra.traineddata to tessdata, both in the "
                     "working folder (CHEUNG17_CACHE); see the README." % needed)
    os.makedirs(IMG, exist_ok=True); os.makedirs(TSV, exist_ok=True)
    pages = range(int(sys.argv[1]) if len(sys.argv) > 1 else 1, (int(sys.argv[2]) if len(sys.argv) > 2 else N_PAGES) + 1)
    with Pool(8) as pool:
        for i, p in enumerate(pool.imap_unordered(work, pages)):
            if i % 100 == 0:
                print(i, p, flush=True)
    print("done")
