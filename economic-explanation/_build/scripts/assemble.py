"""Assemble cheung17_pages.parquet, cheung17_sections.parquet (without summaries until summaries.json exists)
and cheung17_qa_pages.csv from BUILD/built.jsonl."""
import json, os, re
from collections import Counter
import pandas as pd
from common import *
from structure import UNITS, VOLUMES, VOL_ZH, ZH_NUM, volume_of
import assemble_page as A

MODEL = "ocr-vote:PP-OCRv5-mobile(main)+PP-OCRv5-server(tie-break)+tesseract-5.4-chi_tra-best(reference)"
MANUAL = os.path.join(BUILD, "manual_pages.json")     # pdf_page -> {"text": ..., "note": ...} for hand-made pages
REC_MIN, PREC_MIN, MIN_REF = 0.95, 0.95, 50


def load():
    with open(os.path.join(BUILD, "built.jsonl"), encoding="utf-8") as f:
        return {r["pdf_page"]: r for r in map(json.loads, f)}


def printed_labels(B):
    """Folio per page. A folio read by both engines is trusted; otherwise one engine's reading is kept when its
    offset (printed - pdf) matches the nearest trusted folios. Unnumbered pages take the offset-implied label
    when the trusted folios on both sides share one offset."""
    trusted = {}
    for p, r in B.items():
        if r["folio_pp"] and r["folio_pp"] == r["folio_tess"]:
            trusted[p] = int(r["folio_pp"]) - p
    keys = sorted(trusted)

    def near(p):
        before = [k for k in keys if k < p and volume_of(k) == volume_of(p)]
        after = [k for k in keys if k > p and volume_of(k) == volume_of(p)]
        return (trusted[before[-1]] if before else None), (trusted[after[0]] if after else None)

    out = {}
    for p, r in B.items():
        if p in trusted:
            out[p] = (r["folio_pp"], "both"); continue
        b, a = near(p)
        cand = [(r["folio_pp"], "pp"), (r["folio_tess"], "tess")]
        hit = [(f, s) for f, s in cand if f and int(f) - p in (b, a)]
        if hit:
            out[p] = hit[0]; continue
        if r["folio_pp"]:
            out[p] = (None, "conflict:%s/%s" % (r["folio_pp"], r["folio_tess"])); continue
        # a Tesseract-only folio that contradicts the offset is noise (stray marks on blank pages)
        out[p] = (str(p + b), "implied") if b is not None and b == a else (None, "none")
    return out


def unit_of_pages(B, labels):
    """Unit index for every page. Unnumbered pages just before a unit's first page (epigraph pages, blanks)
    belong to that unit."""
    starts = [u[0] for u in UNITS]
    vol_starts = {v[1] for v in VOLUMES}
    unit = {}
    for p in B:
        idx = max([i for i, s in enumerate(starts) if s <= p and volume_of(s) == volume_of(p)], default=None)
        unit[p] = idx
    for i, s in enumerate(starts):
        q = s - 1
        while q in labels and q not in vol_starts and labels[q][1] in ("none", "implied") and i > 0 and unit[q] == i - 1 \
                and UNITS[i - 1][1] != "index":
            unit[q] = i; q -= 1
    return unit


def headings(md):
    return [(m.group(1), m.group(2).strip()) for m in re.finditer(r"^(#{1,3}) (.+)$", md, re.M)]


def main():
    B = load()
    manual = json.load(open(MANUAL, encoding="utf-8")) if os.path.exists(MANUAL) else {}
    labels = printed_labels(B)
    unit = unit_of_pages(B, labels)
    patches, patched = {}, [0, 0]                     # applied; already fixed or no longer unique
    pf = os.path.join(BUILD, "proofread_patches.json")
    if os.path.exists(pf):
        for pt in json.load(open(pf, encoding="utf-8")):
            patches.setdefault(pt["pdf_page"], []).append(pt)
    rows, qa = [], []
    cur_sec = {}                                      # chapter key -> (section_id, title)
    sec_rows = []                                     # (key, section_id, title, type, pdf_page)
    for p in range(1, N_PAGES + 1):
        r = B[p]
        v = volume_of(p)
        u = UNITS[unit[p]] if unit[p] is not None else None
        md = A.text_fix(A.variant_fix(r["body_md"].strip()))
        note = ""
        # page-level fixes from the full-book proofread (proofread_patches.py): a snippet that occurs exactly once
        for pt in patches.get(p, []):
            if "join_para" in pt:                     # a paragraph split after a line-end —— the OCR dropped
                bl, k = md.split("\n\n"), pt["join_para"] - 1     # the report counts the page comment as block 0
                if 0 <= k < len(bl) - 1 and bl[k].endswith(pt["wrong"]) and not bl[k + 1].startswith("#"):
                    bl[k] = bl[k] + "——" + bl[k + 1]; del bl[k + 1]
                    md = "\n\n".join(bl); patched[0] += 1
                else:
                    patched[1] += 1
            elif md.count(pt["wrong"]) == 1:
                md = md.replace(pt["wrong"], pt["right"]); patched[0] += 1
            else:
                patched[1] += 1
        if p in patches:                              # a —— put back at a line end no longer ends the paragraph
            md = re.sub(r"——\n\n(?!#)", "——", md)
        # the owner's copy carries a Hong Kong Public Libraries stamp on a few pages; it is not book text
        blocks = md.split("\n\n")
        keep = [b for b in blocks if not (len(b) < 80 and re.search(r"公共圖.館|Public L", b))]
        if len(keep) < len(blocks):
            md = "\n\n".join(keep); note = "removed: library stamp"
        if str(p) in manual:
            md = manual[str(p)]["text"].strip(); note = "manual: " + manual[str(p)]["note"]
        label, lsrc = labels[p]
        comment_label = label if lsrc in ("both", "pp", "tess") else "none"
        has_text = len(A.norm(md)) > 0
        # page type
        if p == 1:
            ptype = "cover"
        elif not has_text:
            ptype = "blank"
        elif r.get("mode") == "toc":
            ptype = "toc"
        elif u is None:
            ptype = "front_matter"
        elif u[1] == "index":
            ptype = "index"
        elif u[1] == "front":
            ptype = "front_matter"
        elif u[1] == "back":
            ptype = "appendix"
        else:
            ptype = "body"
        chapter_no = chapter_title = section_id = section_title = None
        if u is not None and u[1] == "chapter":
            key = "%d.%d" % (v, u[2])
            chapter_no = key
            chapter_title = "第%s章：%s" % (ZH_NUM[u[2] - 1], u[3])
            hs = headings(md)
            if key not in cur_sec:
                cur_sec[key] = (None, chapter_title)
                sec_rows.append((key, None, chapter_title, "chapter_intro", p))
            first_block = md.split("\n\n", 1)[0] if md else ""
            top = cur_sec[key]
            for lvl, h in hs:
                m = re.match(r"第([一二三四五六七八九十]+)節[：:]\s*(.+)", h)
                new = None
                if lvl == "##" and m:
                    n = zh_int(m.group(1))
                    new = ("%s.%d" % (key, n), h, "numbered_section")
                elif lvl == "##" and h in ("參考文獻", "参考文獻"):
                    new = (None, "參考文獻", "other")
                if new:
                    if first_block == "## " + h:
                        top = new[:2]
                    cur_sec[key] = new[:2]
                    sec_rows.append((key, new[0], new[1], new[2], p))
            section_id, section_title = top
            if section_title == "參考文獻" and ptype == "body":
                ptype = "references"
        elif u is not None:
            section_title = u[3]
            if not sec_rows or sec_rows[-1][2] != u[3] or sec_rows[-1][0] != ("v%d" % v):
                sec_rows.append(("v%d" % v, None, u[3], {"front": "other", "index": "other", "back": "other"}[u[1]], p))
        text_final = "<!-- printed_page: %s -->" % comment_label + ("\n\n" + md if md else "")
        bag = r.get("mode") == "index"
        rc, pr, nref = A.score_cjk(md, r["ref_cjk"], bag=bag)
        nm = int(r["numbers_mismatch"])
        reasons = []
        if ptype not in ("index", "toc", "cover", "blank") and nref >= MIN_REF:
            if rc is not None and rc < REC_MIN:
                reasons.append("recall %.3f" % rc)
            if pr is not None and pr < PREC_MIN:
                reasons.append("precision %.3f" % pr)
        if nm and ptype != "index":
            reasons.append("numbers %d" % nm)
        if r["lost_rows"]:
            reasons.append("lost rows %d" % len(r["lost_rows"]))
        rej = [f for f in r["fills_rejected"] if len(A.cjk_only(f["tess"])) >= 6]
        if rej:
            reasons.append("unfilled rows %d" % len(rej))
        if lsrc.startswith("conflict"):
            reasons.append("folio " + lsrc)
        if note or ptype == "blank":
            reasons = [x for x in reasons if not x.startswith(("recall", "precision", "lost", "unfilled", "numbers"))]
        flagged = bool(reasons)
        rows.append({
            "book": BOOK, "pdf_page": p, "printed_page": label, "chapter_no": chapter_no, "chapter_title": chapter_title,
            "section_id": section_id, "section_title": section_title, "page_type": ptype,
            "transcription_md": None, "reference_text": r["ref_text"] or None, "reference_source": "ocr_tesseract",
            "word_recall": rc, "word_precision": pr, "numbers_mismatch": nm, "flagged": flagged,
            "retranscribed": r["disputed_rows"] > 0,
            "stop_reason": "content_filter" if has_text else "blank_page",
            "model": MODEL, "text_final": text_final, "text_source": "ocr_tesseract",
        })
        qa.append({"pdf_page": p, "printed_page": label, "label_source": lsrc, "volume": v, "page_type": ptype,
                   "mode": r.get("mode"), "columns": r.get("columns"), "ref_cjk_chars": nref,
                   "cjk_recall": rc, "cjk_precision": pr, "numbers_mismatch": nm,
                   "pp_rows": r["pp_rows"], "tess_rows": r["tess_rows"], "min_row_conf": r["min_conf"],
                   "low_conf_rows": r["low_conf_rows"], "lines_filled": len(r["fills"]),
                   "fills_rejected": len(r["fills_rejected"]), "lost_rows": len(r["lost_rows"]),
                   "disputed_rows": r["disputed_rows"], "vote_changes": sum(len(x["changes"]) for x in r["votes"]),
                   "three_way": r["three_way"], "flagged": flagged, "flag_reasons": "; ".join(reasons),
                   "manual_edit": note})
    pages = pd.DataFrame(rows)
    for c in ("word_recall", "word_precision"):
        pages[c] = pages[c].astype("float64")
    pages["numbers_mismatch"] = pages["numbers_mismatch"].astype("Int64")
    pages["pdf_page"] = pages["pdf_page"].astype("int64")
    pages.to_parquet(os.path.join(OUT, BOOK + "_pages.parquet"), index=False)
    pd.DataFrame(qa).to_csv(os.path.join(OUT, BOOK + "_qa_pages.csv"), index=False, encoding="utf-8-sig")
    build_sections(pages, sec_rows, labels)
    print("pages", len(pages), "flagged", int(pages.flagged.sum()))
    print("proofread patches applied", patched[0], "| already fixed or not unique", patched[1])


def zh_int(s):
    if s == "十":
        return 10
    if s.startswith("十"):
        return 10 + ZH_NUM.index(s[1]) + 1
    if s.endswith("十"):
        return 10 * (ZH_NUM.index(s[0]) + 1)
    if "十" in s:
        a, b = s.split("十")
        return 10 * (ZH_NUM.index(a) + 1) + ZH_NUM.index(b) + 1
    return ZH_NUM.index(s) + 1


def build_sections(pages, sec_rows, labels):
    summ_path = os.path.join(BUILD, "summaries.json")
    summ = json.load(open(summ_path, encoding="utf-8")) if os.path.exists(summ_path) else {}
    # summaries are keyed "chapter|title|start page"; a title touched by a later spacing fix still matches with
    # spaces ignored
    loose = {re.sub(r"\s", "", k): v for k, v in summ.items()}
    out = []
    chap = pages.set_index("pdf_page")
    for i, (key, sid, title, stype, start) in enumerate(sec_rows):
        # end = page before the next section of the same chapter/volume unit starts, or the unit's last page
        if key.startswith("v"):
            same = pages[(pages.section_title == title) & (pages.chapter_no.isna())]
            same = same[same.pdf_page >= start]
            end = start
            for q in same.pdf_page:
                if q == end + 1 or q == start:
                    end = q
            ch_no = ch_t = None
        else:
            in_ch = pages[pages.chapter_no == key].pdf_page
            nxt = [s for (k, _, _, _, s) in sec_rows[i + 1:] if k == key]
            end = (nxt[0] - 1 if nxt and nxt[0] > start else start) if nxt else int(in_ch.max())
            if nxt and nxt[0] == start:
                end = start
            ch_no = key; ch_t = chap.loc[start, "chapter_title"]
        out.append({"book": BOOK, "chapter_no": ch_no, "chapter_title": ch_t, "section_id": sid, "section_title": title,
                    "section_type": stype, "pdf_page_start": int(start), "pdf_page_end": int(max(end, start)),
                    "printed_page_start": labels[start][0], "printed_page_end": labels[max(end, start)][0],
                    "summary": summ.get("%s|%s|%d" % (key, title, start))
                    or loose.get(re.sub(r"\s", "", "%s|%s|%d" % (key, title, start)))})
    s = pd.DataFrame(out)
    s["pdf_page_start"] = s["pdf_page_start"].astype("int64"); s["pdf_page_end"] = s["pdf_page_end"].astype("int64")
    s.to_parquet(os.path.join(OUT, BOOK + "_sections.parquet"), index=False)
    print("sections", len(s))


if __name__ == "__main__":
    main()
