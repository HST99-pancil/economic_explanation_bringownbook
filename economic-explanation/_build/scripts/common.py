"""Shared paths for the cheung17 build. Nothing here points at a particular computer: set the environment variables.

  CHEUNG17_PDF     optional note of where your scan is kept; the OCR steps read CHEUNG17_CACHE/book.pdf
  CHEUNG17_DIR     where the finished index goes (default: the economic-explanation folder this script sits in)
  CHEUNG17_CACHE   working folder for page images and OCR output, about 0.5 GB (default: ~/bookbuild/cheung17)
  TESSERACT        the tesseract program (default: the one on PATH)
"""
import os
import shutil

PDF = os.environ.get("CHEUNG17_PDF", "")
BOOK = "cheung17"
OUT = os.environ.get("CHEUNG17_DIR") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(OUT, "_build")
# Rendered images live outside the repository (about 0.5 GB); they are rebuilt from the PDF by render_tess.py.
CACHE = os.environ.get("CHEUNG17_CACHE") or os.path.join(os.path.expanduser("~"), "bookbuild", "cheung17")
IMG = os.path.join(CACHE, "img")
TSV = os.path.join(CACHE, "tess")
TE = os.environ.get("TESSERACT") or shutil.which("tesseract") or "tesseract"
# A local copy of the PDF, and chi_tra from tessdata_best, both placed in CACHE by you (see the README).
PDF_LOCAL = os.path.join(CACHE, "book.pdf")
TESSDATA = os.path.join(CACHE, "tessdata")
DPI = 300
N_PAGES = 1286          # the scan this pipeline was written for; see structure.py for its outline


def img_path(p):
    return os.path.join(IMG, "p%04d.png" % p)
