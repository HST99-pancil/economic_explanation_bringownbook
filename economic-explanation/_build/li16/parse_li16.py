"""Parse 李俊慧《經濟學講義：顛覆傳統經濟學26講》(第二版, 中信出版社 2016) from its EPUB into a paragraph index.

The EPUB is born digital (no OCR) and has no print page markers, so every paragraph gets a stable anchor instead:
  L08.S2.P03 = 第八講 第二節, paragraph 3 of that section     (L00 = the opening paragraphs of a lecture before 第一節)
  F01 / F02  = the two prefaces (張五常序, 初版周燕序)
Kinds: body, quote (a 閱讀材料 passage he quotes), reading (the 擴展閱讀 lists of links), exercise (思考題), label (the
heading of those blocks), caption (a figure or table title),
source (a figure's source line), figure (an image, text = its caption), footnote (attached to the paragraph that cites it).
Text is kept as printed (simplified characters) and converted to traditional characters for search (OpenCC s2tw).

Usage: parse_li16.py <epub>  ->  li16_paragraphs.parquet, li16_sections.parquet, _build/li16/parse_report.json"""
import glob, json, os, re, sys, zipfile
from bs4 import BeautifulSoup
from opencc import OpenCC
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(os.path.dirname(HERE))
CN = "零一二三四五六七八九"
S2T = OpenCC("s2tw")             # Taiwan standard forms (為, 裡, 著), closest to how 經濟解釋 is printed


def cn_num(s):
    """第二十六讲 -> 26, 第三节 -> 3."""
    s = s.strip()
    if s == "十":
        return 10
    if "十" in s:
        a, _, b = s.partition("十")
        return (CN.index(a) if a else 1) * 10 + (CN.index(b) if b else 0)
    return CN.index(s)


def clean(t):
    t = re.sub(r"\[\d+\]", "", t)               # footnote markers are kept as links, not in the text
    return re.sub(r"\s+", " ", t).strip()


def main(epub):
    sys.stdout.reconfigure(encoding="utf-8")
    z = zipfile.ZipFile(epub)
    opf = next(n for n in z.namelist() if n.endswith(".opf"))
    base = opf.rsplit("/", 1)[0] + "/" if "/" in opf else ""
    o = z.read(opf).decode("utf-8")
    items = {m.group(1): m.group(2) for m in re.finditer(r'<item\b[^>]*?id="([^"]+)"[^>]*?href="([^"]+)"', o)}
    items.update({m.group(2): m.group(1) for m in re.finditer(r'<item\b[^>]*?href="([^"]+)"[^>]*?id="([^"]+)"', o)})
    spine = [items[i] for i in re.findall(r'<itemref[^>]*idref="([^"]+)"', o)]

    rows, notes, report = [], {}, {"files": len(spine), "skipped_files": [], "unplaced_footnotes": [], "figures": 0}
    lec = {"no": None, "id": None, "title": None}
    sec = {"no": 0, "title": None}
    para = {}
    pending_note_refs = []
    state = {"label": ""}

    def add(kind, text, src, refs=()):
        if not text and kind != "figure":
            return
        key = (lec["id"], sec["no"])
        para[key] = para.get(key, 0) + 1
        sid = lec["id"] if sec["no"] == 0 else "%s.S%d" % (lec["id"], sec["no"])
        rows.append({"book": "li16", "lecture_id": lec["id"], "lecture_no": lec["no"], "lecture_title": lec["title"],
                     "section_no": sec["no"], "section_title": sec["title"] or "", "section_id": sid,
                     "para_no": para[key], "anchor": "%s.S%d.P%02d" % (lec["id"], sec["no"], para[key]),
                     "kind": kind, "text": text, "text_trad": S2T.convert(text), "note_refs": list(refs),
                     "source_file": src})

    for i, href in enumerate(spine):
        h = z.read(base + href).decode("utf-8")
        soup = BeautifulSoup(h, "lxml")
        body = soup.body
        if body is None:
            continue
        if i < 2 or "版权所有" in body.get_text():          # title page, contents, copyright page
            report["skipped_files"].append(href); continue
        # footnotes in this file
        for fn in body.select("div.fnote"):
            a = fn.find("a")
            nid = a.get("id", "") if a else ""
            txt = fn.get_text(" ", strip=True)
            txt = re.sub(r"^\[\d+\]\s*", "", txt)
            notes[nid[:-1] if nid.endswith("n") else nid] = clean(txt)      # note5n (the footnote) <- note5 (its marker)
            fn.decompose()
        for el in body.find_all(["h1", "h2", "p", "div", "img"], recursive=True):
            if el.name in ("h1", "h2"):
                title = clean(el.get_text(" ", strip=True))
                if not title:
                    continue
                if el.name == "h1":
                    m = re.match(r"第(.+?)讲\s*(.*)", title)
                    if m:
                        lec.update(no=cn_num(m.group(1)), id="L%02d" % cn_num(m.group(1)), title=title)
                    else:
                        n = 1 if "张五常" in title else 2
                        lec.update(no=0, id="F%02d" % n, title=title)
                    sec.update(no=0, title=None)
                else:
                    m = re.match(r"第(.+?)节\s*(.*)", title)
                    sec.update(no=cn_num(m.group(1)) if m else sec["no"] + 1, title=title)
                # a footnote on a heading is carried by the first paragraph under it
                pending_note_refs.extend(a.get("id") for a in el.select("sup a") if a.get("id"))
                state["label"] = ""
                continue
            if el.name == "img":
                continue
            if el.name == "div":
                if "image-single" in (el.get("class") or []):
                    report["figures"] += 1
                    add("figure", "", href)
                continue
            if el.find_parent(["p"]) is not None:
                continue
            cls = el.get("class") or []
            refs = [a.get("id") for a in el.select("sup a") if a.get("id")]
            text = clean(el.get_text(" ", strip=True))
            if "tushuo" in cls:
                kind = "caption"
            elif "songti" in cls and text.startswith("资料来源"):
                kind = "source"
            elif "jz" in cls:
                kind = "label"                       # 擴展閱讀 / 閱讀材料：… / 思考題, heading the block after it
            elif el.find_parent("blockquote") is not None:
                prev = el.find_parent("blockquote").find_previous_sibling()
                lab = prev.get_text(strip=True) if prev is not None and "jz" in (prev.get("class") or []) else ""
                kind = ("reading" if lab.startswith("扩展阅读") else "exercise" if lab.startswith("思考题")
                        else "quote")
            else:
                kind = "body"
            if lec["id"] is None:
                continue
            if kind == "label":
                state["label"] = text
            elif kind == "body" and state["label"].startswith("思考题"):
                kind = "exercise"
            if pending_note_refs and kind != "label":
                refs = pending_note_refs + refs; pending_note_refs.clear()
            add(kind, text, href, refs)
    df = pd.DataFrame(rows)
    # a figure takes the caption that precedes it as its text
    for j in df.index[df.kind == "figure"]:
        if j > 0 and df.at[j - 1, "kind"] == "caption":
            df.at[j, "text"] = df.at[j - 1, "text"]; df.at[j, "text_trad"] = df.at[j - 1, "text_trad"]
    df["lecture_title_trad"] = df.lecture_title.map(S2T.convert)
    df["section_title_trad"] = df.section_title.map(S2T.convert)
    df["footnotes"] = df.note_refs.map(lambda refs: [notes.get(r, "") for r in refs])
    df["footnotes_trad"] = df.footnotes.map(lambda fs: [S2T.convert(f) for f in fs])
    used = {r for refs in df.note_refs for r in refs}
    report["unplaced_footnotes"] = sorted(set(notes) - used)
    report["footnotes"] = len(notes)
    df.to_parquet(os.path.join(OUT, "li16_paragraphs.parquet"), index=False)
    sec_df = (df.groupby(["lecture_id", "lecture_no", "lecture_title", "section_no", "section_title", "section_id"], sort=False)
                .agg(first=("anchor", "first"), last=("anchor", "last"), paras=("anchor", "size"),
                     chars=("text", lambda s: int(s.str.len().sum()))).reset_index())
    sec_df["lecture_title_trad"] = sec_df.lecture_title.map(S2T.convert)
    sec_df["section_title_trad"] = sec_df.section_title.map(S2T.convert)
    # summaries written by subagents (summaries_*.json, section id -> text) are merged in on every build
    summ = {}
    for g in sorted(glob.glob(os.path.join(HERE, "summaries_*.json"))):
        summ.update(json.load(open(g, encoding="utf-8")))
    sec_df["summary"] = sec_df.section_id.map(lambda i: summ.get(i, ""))
    report["summaries"] = int((sec_df.summary != "").sum())
    report["summaries_unknown_ids"] = sorted(set(summ) - set(sec_df.section_id))
    sec_df.to_parquet(os.path.join(OUT, "li16_sections.parquet"), index=False)
    report.update(paragraphs=len(df), sections=len(sec_df), lectures=int(df.lecture_id.nunique()),
                  kinds=df.kind.value_counts().to_dict(), chars=int(df.text.str.len().sum()))
    json.dump(report, open(os.path.join(HERE, "parse_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main(sys.argv[1])
