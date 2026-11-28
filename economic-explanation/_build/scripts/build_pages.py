"""Build each page's text from the OCR readings.

P = PP-OCRv5 mobile (main reading), T = Tesseract chi_tra (independent reference), S = PP-OCRv5 server (tie-breaker).
1. A T row with no P row at its height is a line P dropped: it is re-read from the crop by P's recogniser and inserted
   when that reading is confident (score >= 0.8).
2. A P row whose Chinese characters differ from its T row is re-read by S. Each disputed character goes to the
   majority: S's character wins over P's when T agrees with S. Otherwise P stands.
3. The running header (top) and a bare folio at the foot (chapter openers) are removed; the folio gives printed_page.
Usage: build_pages.py <first> <last> [out.jsonl]  ->  one JSON line per page."""
import json, os, re, sys
from difflib import SequenceMatcher
import numpy as np
from PIL import Image
from common import *
from lines import tess_lines, pp_lines
import assemble_page as A

_eng = {}
FOOT_Y = 2450          # bare folio of a chapter opener sits at y ~ 2500-2560
FILL_MIN = 0.8


def eng(kind):
    if kind not in _eng:
        import logging
        from rapidocr import RapidOCR, OCRVersion, ModelType
        logging.getLogger("RapidOCR").setLevel(logging.WARNING)
        mt = ModelType.SERVER if kind == "server" else ModelType.MOBILE
        _eng[kind] = RapidOCR(params={"Rec.ocr_version": OCRVersion.PPOCRV5, "Rec.model_type": mt,
                                      "Det.ocr_version": OCRVersion.PPOCRV5, "Global.use_cls": False,
                                      "Global.log_level": "warning",
                                      "EngineConfig.onnxruntime.intra_op_num_threads": 2})
    return _eng[kind]


def reread(im, row, kind, pad=6):
    crop = im.crop((max(0, row["x0"] - pad), max(0, row["y0"] - pad), row["x1"] + pad, row["y1"] + pad))
    r = eng(kind)(np.array(crop.convert("RGB")), use_det=False, use_cls=False)
    return (r.txts[0], float(r.scores[0])) if r.txts else ("", 0.0)


def is_cjk(c):
    return bool(re.match("[%s]" % A.CJK, c))


def char_map(src, dst):
    """For each index of src, the aligned character of dst (equal or same-length replacement), else None."""
    out = [None] * len(src)
    for op, i1, i2, j1, j2 in SequenceMatcher(None, src, dst, autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                out[i1 + k] = dst[j1 + k]
    return out


def disputed(ptext, ttext):
    """Positions in ptext holding a CJK character that T reads as a different CJK character."""
    m = char_map(ptext, A.squeeze_punct(ttext))
    return [i for i, c in enumerate(ptext) if is_cjk(c) and m[i] is not None and is_cjk(m[i]) and m[i] != c]


def vote(ptext, stext, ttext):
    """Return (new text, changes, three_way). S's character replaces P's where T agrees with S."""
    ms = char_map(ptext, stext); mt = char_map(ptext, A.squeeze_punct(ttext))
    out, changes, three = list(ptext), [], 0
    for i, c in enumerate(ptext):
        s, t = ms[i], mt[i]
        if s is None or s == c or not is_cjk(c):
            continue
        if s == t:
            out[i] = s; changes.append((c, s))
        elif t is not None and t != c:
            three += 1
    return "".join(out), changes, three


def restore_zero(ptext, ttext):
    """PP-OCR drops runs of 〇 in years (二〇〇九 -> 二九) or writes O for 〇. Normalise P's own zeros, then insert
    the 〇s Tesseract reads between (or, at a row start, before) Chinese numerals."""
    nums = "〇一二三四五六七八九十"
    ptext = A.zero_fix(ptext)
    t = re.sub(r"\s+(?=[，。；：？！）」”、])", "", A.zero_fix(A.squeeze_punct(ttext)))
    t = re.sub(r"^\s*(?:[0OoＯ○]\s*){1,2}(?=年)", lambda m: "〇" * len(re.sub(r"\s", "", m.group())), t)
    if "〇" not in t:
        return ptext, 0
    ins = []                                   # (position in ptext, number of 〇)
    for op, i1, i2, j1, j2 in SequenceMatcher(None, ptext, t, autojunk=False).get_opcodes():
        m = re.match("〇+", t[j1:j2])
        if op != "insert" or not m or len(t[j1:j2]) - m.end() > 1:
            continue
        before = i1 > 0 and ptext[i1 - 1] in nums
        after = i1 < len(ptext) and ptext[i1] in nums
        if before and after or (i1 == 0 and after) or (before and len(t[j1:j2]) == m.end()):
            ins.append((i1, m.end()))
        elif i1 == 0 and ptext[:1] == "年" and len(t[j1:j2]) == m.end():
            # a year split across lines (一九七 | 〇年): P drops the 〇 that opens the second line
            ins.append((0, min(m.end(), 2)))
    out, n, shift = ptext, 0, 0
    for i, k in ins:
        pos = i + shift
        a = pos
        while a > 0 and out[a - 1] in nums:
            a -= 1
        b = pos
        while b < len(out) and out[b] in nums:
            b += 1
        # Tesseract sometimes reads an extra zero (二OOO0年); never make a numeral run longer than a
        # four-digit year, so insert at most enough 〇 to reach four digits.
        k = min(k, 4 - (b - a))
        if k <= 0:
            continue
        out = out[:pos] + "〇" * k + out[pos:]
        shift += k; n += k
    return out, n


def build(p, do_vote=True, mode="body", prior=None):
    """mode: body, toc (one row per line) or index (two columns, entries split by gaps).
    prior: this page's earlier build record; its recorded server readings are reused instead of re-running OCR
    (a disputed row with no recorded vote had no change)."""
    im = Image.open(img_path(p))
    T = A.rows(tess_lines(p))
    raw = pp_lines(p)
    cols = A.split_columns([l for l in raw if l["y0"] >= A.HDR_Y]) if mode == "index" else None
    if cols:
        P = A.rows([l for l in raw if l["y0"] < A.HDR_Y]) + A.rows(cols[0]) + A.rows(cols[1]) + A.rows(cols[2])
    else:
        P = A.rows(raw)
    rec = {"pdf_page": p, "fills": [], "fills_rejected": [], "votes": [], "disputed_rows": 0, "three_way": 0}
    if mode == "index":
        do_vote = False      # Tesseract merges the two columns into one row, so it cannot vote or find dropped lines here
    for t in (A.missing_rows(P, T) if mode != "index" else []):
        txt, sc = reread(im, t, "mobile")
        if len(A.norm(txt)) >= 2 and sc >= FILL_MIN:
            P.append({"parts": [], "x0": t["x0"], "x1": t["x1"], "y0": t["y0"], "y1": t["y1"], "text": txt, "conf": sc})
            rec["fills"].append({"y0": t["y0"], "tess": t["text"], "pp": txt, "score": round(sc, 3)})
        else:
            rec["fills_rejected"].append({"y0": t["y0"], "tess": t["text"], "pp": txt, "score": round(sc, 3)})
    if not cols:
        P.sort(key=lambda r: r["y0"])
    if do_vote:
        match = {}
        for t, i in zip(T, A.match_rows(P, T)):
            if i is not None:
                match.setdefault(i, []).append(t)
        for i, r in enumerate(P):
            ts = match.get(i)
            if not ts or r["y0"] < A.HDR_Y:
                continue
            ttext = "".join(t["text"] for t in sorted(ts, key=lambda t: t["x0"]))
            if not disputed(r["text"], ttext):
                continue
            rec["disputed_rows"] += 1
            if prior is not None:
                hit = [v for v in prior["votes"] if v["pp"] == r["text"]]
                if not hit:
                    continue
                stext = hit[0]["server"]
            else:
                stext, ssc = reread(im, r, "server")
            new, changes, three = vote(r["text"], stext, ttext)
            rec["three_way"] += three
            if changes:
                rec["votes"].append({"y0": r["y0"], "pp": r["text"], "server": stext, "tess": ttext, "changes": changes})
                r["text"] = new
    rec["zeros_restored"] = 0
    if mode != "index":
        for t, i in zip(T, A.match_rows(P, T)):
            if i is not None and t["y0"] >= A.HDR_Y:
                P[i]["text"], n = restore_zero(P[i]["text"], t["text"])
                rec["zeros_restored"] += n
    # Row-level checks against confident Tesseract rows: numbers, and prose rows with no reading in P.
    # The Chinese-character reference skips low-confidence T rows that P reads as mostly Latin: chi_tra turns
    # italics into invented Chinese characters there.
    nm, lost, ref_cjk = 0, [], []
    from collections import Counter
    for t, i in zip(T, A.match_rows(P, T)):
        if t["y0"] < A.HDR_Y:
            continue
        if i is None or t["conf"] >= 70 or len(A.cjk_only(P[i]["text"])) >= 0.5 * max(len(A.norm(P[i]["text"])), 1):
            ref_cjk.append(t["text"])
        if t["conf"] < 70 or mode == "index":
            continue
        if i is None:
            if len(A.cjk_only(t["text"])) >= 12:
                lost.append(t["text"])
            continue
        # a lone digit at the end of a Tesseract row is usually a misread quote mark or full stop
        a = Counter(A.numbers(A.zero_fix(P[i]["text"])))
        b = Counter(A.numbers(re.sub(r"(?<!\d)\d\s*$", "", A.zero_fix(t["text"]))))
        nm += sum(((b - a) + (a - b)).values())
    if mode == "index":
        a = Counter(A.numbers(" ".join(r["text"] for r in P if r["y0"] >= A.HDR_Y)))
        b = Counter(A.numbers(" ".join(t["text"] for t in T if t["y0"] >= A.HDR_Y)))
        nm = sum(((b - a) + (a - b)).values())
    rec["numbers_mismatch"] = nm
    rec["ref_cjk"] = "".join(A.cjk_only(t) for t in ref_cjk)
    rec["lost_rows"] = lost
    hdr = [r for r in P if r["y0"] < A.HDR_Y and r["y1"] < A.HDR_Y + 40]
    foot = [r for r in P if r["y0"] > FOOT_Y and re.fullmatch(r"\s*\d{1,4}\s*", r["text"])]
    body = [r for r in P if r not in hdr and r not in foot]
    for r in body:
        r["text"] = A.punct_fix(r["text"])
    thdr = [r for r in T if r["y0"] < A.HDR_Y and r["y1"] < A.HDR_Y + 40]
    tfoot = [r for r in T if r["y0"] > FOOT_Y and re.fullmatch(r"\s*\d{1,4}\s*", r["text"])]
    rec["header_pp"] = " ".join(r["text"] for r in hdr + foot)
    rec["header_tess"] = " ".join(r["text"] for r in thdr + tfoot)
    rec["folio_pp"] = A.header_folio(rec["header_pp"]) if hdr or foot else None
    rec["folio_tess"] = A.header_folio(rec["header_tess"]) if thdr or tfoot else None
    rec["folio_pos"] = "header" if hdr else ("foot" if foot else None)
    if mode == "index" and cols:
        md, counts = A.index_markdown(body), {"headings": 0}
    else:
        md, counts = A.to_markdown(body, line_mode=(mode != "body"))
    rec["columns"] = 2 if cols else 1
    rec["body_md"] = md
    rec["ref_text"] = "\n".join(r["text"] for r in T if r not in thdr and r not in tfoot)
    rec["pp_rows"] = len(body); rec["tess_rows"] = len(T) - len(thdr) - len(tfoot)
    rec["min_conf"] = round(min([r["conf"] for r in body], default=1.0), 3)
    rec["low_conf_rows"] = sum(1 for r in body if r["conf"] < 0.9)
    rec.update(counts)
    return rec


if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(BUILD, "built_%04d_%04d.jsonl" % (a, b))
    with open(out, "w", encoding="utf-8") as f:
        for p in range(a, b + 1):
            f.write(json.dumps(build(p), ensure_ascii=False) + "\n")
    print("wrote", out)
