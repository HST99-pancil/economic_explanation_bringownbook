"""Turn the proofread reports (CACHE/proofread/result_NNN.json) into page-level patches.
Each reported error carries a short OCR snippet (wrong) and what the image shows (right). The subagents quote at most
12 characters, so a snippet is often cut at one end and the cut ends differ; the edit is trimmed to the characters
that really change. A patch is kept only when the trimmed snippet occurs exactly once on its page and the edit only
deletes OCR junk (a stray 一, a dot, an O for 。), never real text. Everything else goes to _build/proofread_skipped.json.
PATCH_BASE=<pages.parquet> reads the page text from that file instead of the current index (patches are made against
the text before the proofread fixes). Usage: proofread_patches.py  ->  _build/proofread_patches.json"""
import glob, json, os, re, sys
from difflib import SequenceMatcher
import pandas as pd
from common import *

PR = os.path.join(CACHE, "proofread")
# Reports the images contradict or that are not a safe edit: rare glyphs the subagents misread, table minus signs,
# and a Latin string they could not read.
SKIP = {
    (47, "黃腳鯛的"),          # the fish is 鱲 (see QA report); the subagent's 魶 is wrong
    (196, "$0.80一$0.50"), (196, "$0.80一$0.60"), (196, "$0.80一$0.70"), (196, "$1.20—$0.80"), (196, "+($0.80一"),
    (266, "tB香B Hono"),
    (606, "公開佔有的"),
    (865, "ality) O"),        # the same spot is reported again as ") O" -> "）。"
}
JUNK = set("一·.．…,，、 oO°'\"`¶|()（）-—–")      # characters an edit may delete or replace by something of another length
ALLOW = {(759, "random wallk")}                 # a doubled letter: the one real-text deletion checked by eye
END_PUNCT = set("。，、；：？！）”」》")


def load_reports():
    out = []
    for f in sorted(glob.glob(os.path.join(PR, "result_*.json"))):
        try:
            for x in json.load(open(f, encoding="utf-8")):
                for e in x.get("errors", []):
                    out.append((x["pdf_page"], e.get("type", ""), e.get("wrong", ""), e.get("right", ""), e.get("para")))
        except Exception:
            pass
    return out


def ops_of(w, r):
    return [o for o in SequenceMatcher(None, w, r, autojunk=False).get_opcodes() if o[0] != "equal"]


def trim(w, r):
    """Drop a leading or trailing deletion: the snippet was cut there, the characters are not an edit."""
    for _ in range(2):
        ops = ops_of(w, r)
        if not ops:
            break
        t, i1, i2, j1, j2 = ops[-1]
        if t == "delete" and i2 == len(w):
            w, r = w[:i1], r[:j1]; continue
        t, i1, i2, j1, j2 = ops[0]
        if t == "delete" and i1 == 0:
            w, r = w[i2:], r[j2:]; continue
        break
    return w, r


def safe(w, r):
    """Every character the edit removes or replaces by a different-length string is OCR junk."""
    ops = ops_of(w, r)
    if not ops or len(ops) > 3:
        return False
    for t, i1, i2, j1, j2 in ops:
        gone = w[i1:i2]
        if t == "delete" and not set(gone) <= JUNK:
            return False
        if t == "replace" and (i2 - i1) != (j2 - j1) and not set(gone) <= JUNK:
            return False
    return True


def main():
    pages = pd.read_parquet(os.environ.get("PATCH_BASE") or os.path.join(OUT, BOOK + "_pages.parquet")).set_index("pdf_page")
    keep, skipped = [], []
    seen = set()
    for p, t, w0, r0, para in load_reports():
        para = para if isinstance(para, int) else -1
        if (p, w0) in SKIP:
            skipped.append({"pdf_page": p, "wrong": w0, "right": r0, "why": "skip list"}); continue
        if (p, w0, r0) in seen:
            continue
        seen.add((p, w0, r0))
        txt = pages.text_final.get(p) or ""
        if t == "structure":
            skipped.append({"pdf_page": p, "wrong": w0, "right": r0, "why": "structure"}); continue
        if not w0 or w0 == r0 or r0 in ("(none)", "") or len(w0) > 40 or len(r0) > 40:
            skipped.append({"pdf_page": p, "wrong": w0, "right": r0, "why": "not a usable edit"}); continue
        w, r = trim(w0, r0)
        if not w or w == r or not ((p, w0) in ALLOW or safe(w, r)):
            skipped.append({"pdf_page": p, "wrong": w0, "right": r0, "why": "unsafe or empty edit"}); continue
        n = txt.count(w)
        if n != 1:
            # a line that ends in a —— the OCR dropped: the short line also split the paragraph. The snippet is the
            # end of a paragraph, so find it by paragraph number and join the next paragraph on.
            blocks = txt.split("\n\n")
            if r == w + "——" and 0 < para < len(blocks) - 1 and blocks[para].endswith(w) \
                    and not blocks[para + 1].startswith("#") and not blocks[para].startswith("#"):
                keep.append({"pdf_page": p, "wrong": w, "right": r, "join_para": para}); continue
            skipped.append({"pdf_page": p, "wrong": w0, "right": r0, "why": "snippet found %d times" % n}); continue
        keep.append({"pdf_page": p, "wrong": w, "right": r})
    json.dump(keep, open(os.path.join(BUILD, "proofread_patches.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    json.dump(skipped, open(os.path.join(BUILD, "proofread_skipped.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("patches", len(keep), "skipped", len(skipped))
    from collections import Counter
    print(Counter(s["why"] for s in skipped))


if __name__ == "__main__":
    main()
