"""Load the two OCR readings of a page as lists of lines with boxes.
T = Tesseract chi_tra best (TSV), P = PP-OCRv5 (RapidOCR JSON)."""
import json, os, re
from common import *

CJK = r"㐀-鿿豈-﫿"
_sp = re.compile(r"(?<=[^A-Za-z0-9.,;:%'\"()\-]) | (?=[^A-Za-z0-9.,;:%'\"()\-])")


def squeeze(s):
    """Tesseract puts spaces between CJK characters; keep spaces only between Latin words or numbers."""
    s = re.sub(r"\s+", " ", s.strip())
    return _sp.sub("", s)


def tess_lines(p):
    path = os.path.join(TSV, "p%04d.tsv" % p)
    rows = {}
    with open(path, encoding="utf-8") as f:
        next(f)
        for ln in f:
            c = ln.rstrip("\n").split("\t")
            if len(c) < 12 or c[0] != "5" or not c[11].strip():
                continue
            key = (int(c[2]), int(c[3]), int(c[4]))
            l, t, w, h, conf = int(c[6]), int(c[7]), int(c[8]), int(c[9]), float(c[10])
            r = rows.setdefault(key, {"words": [], "x0": l, "y0": t, "x1": l + w, "y1": t + h, "conf": []})
            r["words"].append(c[11]); r["conf"].append(conf)
            r["x0"] = min(r["x0"], l); r["y0"] = min(r["y0"], t); r["x1"] = max(r["x1"], l + w); r["y1"] = max(r["y1"], t + h)
    out = []
    for k in sorted(rows):
        r = rows[k]
        out.append({"text": squeeze(" ".join(r["words"])), "x0": r["x0"], "y0": r["y0"], "x1": r["x1"], "y1": r["y1"],
                    "conf": sum(r["conf"]) / len(r["conf"])})
    return out


def pp_lines(p, model="mobile"):
    path = os.path.join(CACHE, "pp_" + model, "p%04d.json" % p)
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    out = []
    for l in d["lines"]:
        xs = [x for x, y in l["box"]]; ys = [y for x, y in l["box"]]
        out.append({"text": l["text"], "x0": min(xs), "y0": min(ys), "x1": max(xs), "y1": max(ys), "conf": l["score"]})
    return out
