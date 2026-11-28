"""Turn the OCR line readings of one page into Markdown text.

P (PP-OCRv5) is the main reading. Tesseract (T) is the independent reference: a T row with no P row at the same height
is a line P dropped, and it is re-read by PP-OCR from the crop. The running header is dropped and its folio kept."""
import re
from difflib import SequenceMatcher

CJK = "㐀-鿿豈-﫿"
HDR_Y = 300            # running header sits at y ~ 220-260 px on a 2740 px page
HALF = str.maketrans({",": "，", ";": "；", ":": "：", "?": "？", "!": "！", "(": "（", ")": "）"})
SEC = re.compile(r"^第[一二三四五六七八九十]+節[：:]")
CHAP = re.compile(r"^第[一二三四五六七八九十]+章[：:]")


def rows(lines):
    """Group boxes whose vertical extents overlap into physical rows, left to right."""
    out = []
    for l in sorted(lines, key=lambda l: (l["y0"] + l["y1"]) / 2):
        c = (l["y0"] + l["y1"]) / 2
        for r in out:
            if r["y0"] < c < r["y1"] and min(l["y1"], r["y1"]) - max(l["y0"], r["y0"]) > 0.5 * min(l["y1"] - l["y0"], r["y1"] - r["y0"]):
                r["parts"].append(l)
                r["y0"] = min(r["y0"], l["y0"]); r["y1"] = max(r["y1"], l["y1"])
                break
        else:
            out.append({"parts": [l], "y0": l["y0"], "y1": l["y1"]})
    for r in out:
        r["parts"].sort(key=lambda l: l["x0"])
        r["x0"] = r["parts"][0]["x0"]; r["x1"] = max(l["x1"] for l in r["parts"])
        r["text"] = join_parts([l["text"] for l in r["parts"]])
        r["conf"] = min(l["conf"] for l in r["parts"])
    return out


def join_parts(parts):
    s = ""
    for t in parts:
        t = t.strip()
        if s and re.search(r"[A-Za-z0-9.,;:)]$", s) and re.match(r"[A-Za-z0-9(]", t):
            s += " "
        s += t
    return s


def norm(s):
    """Comparison form: CJK, Latin letters and digits only, lower case."""
    return re.sub(r"[^%sA-Za-z0-9]" % CJK, "", s).lower()


def overlap(a, b):
    return min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])


def header_folio(text):
    m = re.match(r"^\s*(\d{1,4})\D", text + " ") or re.search(r"\D(\d{1,4})\s*$", " " + text)
    return m.group(1) if m else None


def match_rows(P, T):
    """For each T row, the P row at the same height (index) or None."""
    out = []
    for t in T:
        best, bo = None, 0
        for i, p in enumerate(P):
            o = overlap(p, t)
            if o > bo:
                best, bo = i, o
        out.append(best if bo > 0.4 * (t["y1"] - t["y0"]) else None)
    return out


def missing_rows(P, T):
    """T rows that P has no row for and that look like real text."""
    m = match_rows(P, T)
    miss = []
    for t, i in zip(T, m):
        if i is None and t["y0"] >= HDR_Y:
            n = norm(t["text"])
            if (len(re.findall("[%s]" % CJK, n)) >= 2 or len(re.findall("[a-z]", n)) >= 4) and t["conf"] >= 50:
                miss.append(t)
    return miss


def layout(body):
    """Left/right text margins and character width from the full-width rows."""
    widths = sorted(r["x1"] - r["x0"] for r in body)
    if not widths:
        return 0, 0, 47
    full = [r for r in body if r["x1"] - r["x0"] >= 0.8 * widths[-1]]
    x0s = sorted(r["x0"] for r in full); x1s = sorted(r["x1"] for r in full)
    left = x0s[len(x0s) // 4]; right = x1s[len(x1s) // 2]
    cw = []
    for r in full:
        n = len(re.sub(r"\s", "", r["text"]))
        if n >= 15 and re.search("[%s]" % CJK, r["text"]):
            cw.append((r["x1"] - r["x0"]) / n)
    cw.sort()
    return left, right, (cw[len(cw) // 2] if cw else 47)


def to_markdown(body, chapter_titles=(), line_mode=False):
    """Rows (header and footer removed) -> Markdown. Returns (markdown, counts).
    line_mode keeps one row per line (contents pages)."""
    left, right, cw = layout(body)
    n_full = sum(1 for r in body if r["x1"] - r["x0"] >= 0.8 * (right - left))
    blocks, cur = [], []
    counts = {"headings": 0}

    def flush():
        if cur:
            blocks.append(join_lines(cur)); cur.clear()

    for r in body:
        t = r["text"].strip()
        if not t:
            continue
        ind = r["x0"] - left
        short = r["x1"] < right - 2 * cw
        centred = n_full >= 5 and ind > 2.5 * cw and short and abs((r["x0"] - left) - (right - r["x1"])) < 3 * cw and len(norm(t)) <= 30
        if not line_mode and (CHAP.match(t) or t in chapter_titles):
            flush(); blocks.append("# " + t); counts["headings"] += 1; continue
        if not line_mode and SEC.match(t) and (short or len(norm(t)) <= 30):
            flush(); blocks.append("## " + t); counts["headings"] += 1; continue
        if centred and not line_mode:
            flush(); blocks.append("### " + t); counts["headings"] += 1; continue
        if t in ("參考文獻", "参考文獻"):
            flush(); blocks.append("## " + t); counts["headings"] += 1; continue
        if line_mode:
            blocks.append(t); continue
        if ind > 1.2 * cw:
            flush()
        cur.append(t)
        # a row ending in a dash is a break inside a sentence (——), not a paragraph end
        if r["x1"] < right - 1.5 * cw and not re.search(r"[—\-一]$", t):
            flush()
    flush()
    return "\n\n".join(blocks), counts


def join_lines(lines):
    s = ""
    for t in lines:
        if not s:
            s = t
        elif s.endswith("-") and re.match("[a-z]", t) and re.search("[A-Za-z]-$", s):
            s = s[:-1] + t
        elif re.search(r"[A-Za-z0-9,.;:)]$", s) and re.match(r"[A-Za-z0-9(“\"]", t):
            s += " " + t
        else:
            s += t
    return s


def score(final_md, ref):
    """Character-level agreement between the final text and the reference reading (CJK, letters, digits)."""
    f = norm(re.sub(r"<!--.*?-->", "", final_md)); r = norm(ref)
    if not r or not f:
        return None, None
    sm = SequenceMatcher(None, r, f, autojunk=False)
    m = sum(b.size for b in sm.get_matching_blocks())
    return m / len(r), m / len(f)


def numbers(s):
    return re.findall(r"(?<![A-Za-z0-9])\d+(?:\.\d+)?(?![A-Za-z0-9])", s)


def numbers_mismatch(final_md, ref):
    from collections import Counter
    a = Counter(numbers(re.sub(r"<!--.*?-->", "", final_md))); b = Counter(numbers(ref))
    return sum(((a - b) + (b - a)).values())


def squeeze_punct(s):
    """Tesseract's half-width punctuation in full-width form, for alignment with PP-OCR."""
    return s.translate(HALF)


def split_columns(lines, width=1784):
    """Left and right column boxes of a two-column page, or None if the page is not two-column."""
    mid = width / 2
    left = [l for l in lines if l["x1"] < mid + 20]
    right = [l for l in lines if l["x0"] > mid - 60]
    span = [l for l in lines if l not in left and l not in right]
    if len(left) >= 5 and len(right) >= 5 and len(span) <= 2:
        return left, right, span
    return None


def index_markdown(rows_):
    """Index entries: rows joined with a space; a new entry after a vertical gap wider than the usual row step."""
    if not rows_:
        return ""
    steps = sorted(b["y0"] - a["y0"] for a, b in zip(rows_, rows_[1:]))
    step = steps[len(steps) // 4] if steps else 0
    blocks, cur = [], [rows_[0]["text"].strip()]
    for a, b in zip(rows_, rows_[1:]):
        if b["y0"] - a["y0"] > 1.35 * step:
            blocks.append(" ".join(cur)); cur = []
        cur.append(b["text"].strip())
    blocks.append(" ".join(cur))
    return "\n\n".join(blocks)


_C = "[%s]" % CJK


def punct_fix(s):
    """Half-width punctuation touching a Chinese character becomes full-width, as the book prints it."""
    s = re.sub(r"(?<=%s)\s*,\s*" % _C, "，", s)
    s = re.sub(r"(?<=%s)\s*;\s*" % _C, "；", s)
    s = re.sub(r"(?<=%s)\s*:\s*" % _C, "：", s)
    s = re.sub(r"(?<=%s)\?" % _C, "？", s)
    s = re.sub(r"(?<=%s)!" % _C, "！", s)
    s = re.sub(r"\(\s*(?=%s)" % _C, "（", s)
    s = re.sub(r"(?<=%s)\s*\)" % _C, "）", s)
    return s


def cjk_only(s):
    return "".join(re.findall("[%s]" % CJK, s))


def score_cjk(final_md, ref, bag=False):
    """Agreement on Chinese characters only (Tesseract chi_tra garbles Latin italics).
    bag=True ignores order (two-column pages, where Tesseract reads across both columns)."""
    from collections import Counter
    f = cjk_only(re.sub(r"<!--.*?-->", "", final_md)); r = cjk_only(ref)
    if not r or not f:
        return None, None, len(r)
    if bag:
        m = sum((Counter(f) & Counter(r)).values())
    else:
        m = sum(b.size for b in SequenceMatcher(None, r, f, autojunk=False).get_matching_blocks())
    return m / len(r), m / len(f), len(r)


def zero_fix(s):
    """The numeral 〇 (as in 二〇〇九年) is read as 0, O or Ｏ, sometimes with spaces between; restore it next to
    Chinese numerals, and before them at the start of a row (a year broken across lines)."""
    nums = "〇一二三四五六七八九十"
    s = re.sub(r"(?<=[%s])(?:\s*[0OoＯ])+(?![0-9A-Za-z])" % nums, lambda m: "〇" * len(re.sub(r"\s", "", m.group())), s)
    s = re.sub(r"^(?:[0OoＯ]\s*)+(?=[%s])" % nums, lambda m: "〇" * len(re.sub(r"\s", "", m.group())), s)
    return s


# Hong Kong typefaces print some characters in shapes that PP-OCR maps to non-Big5 code points (税 for 稅, 黄 for 黃);
# the vote maps the same glyph to the Big5 form when Tesseract and the server model agree, so the text would mix
# both. These are normalised to the Big5 traditional form. PP-OCR also slips in a few true simplified characters
# (个, 图, 题 ...), which a traditional-print book never prints; those are corrected. 着, 窰, 埗, 枱 and 邨 are real
# Hong Kong characters and stay.
VARIANTS = str.maketrans({
    "税": "稅", "内": "內", "户": "戶", "黄": "黃", "兑": "兌", "脱": "脫", "説": "說", "横": "橫", "虚": "虛",
    "迹": "跡", "蟇": "蟆", "鈎": "鉤",
    "额": "額", "题": "題", "锚": "錨", "图": "圖", "决": "決", "装": "裝", "个": "個", "竞": "競", "别": "別",
    "赝": "贋", "亩": "畝", "绸": "綢", "钩": "鉤", "琼": "瓊",
})


def variant_fix(s):
    return s.translate(VARIANTS)


import wordninja
_WC = wordninja.DEFAULT_LANGUAGE_MODEL._wordcost
_RANK = {w: i for i, w in enumerate(sorted(_WC, key=_WC.get))}
_SMALL = {"a", "an", "of", "in", "on", "to", "the", "and", "by", "at", "for", "or", "as", "is"}


_SUFFIX = {"ian", "ism", "ist", "ity", "ness", "tion", "ment", "able", "ally", "ing", "ers", "ese", "ive", "ize", "ise"}


def _part_ok(x, first):
    r = _RANK.get(x, 10 ** 9)
    if not first and x in _SUFFIX:
        return False
    if len(x) <= 2:
        return x in _SMALL
    if len(x) == 3:
        return x in _SMALL or r < 1500
    return r < (150000 if len(x) >= 7 else 60000 if len(x) >= 6 else 20000)     # imputed is about 105,000


def _split_latin(m):
    """Split an all-lower-case run of joined English words when every part is a common word. Capitalised
    tokens (names) are never split here."""
    w = m.group()
    if w in _WC and _RANK[w] < 60000:
        return w
    parts = wordninja.split(w)
    if 2 <= len(parts) <= 5 and "".join(parts) == w and parts[-1] != "a" \
            and all(_part_ok(x, i == 0) for i, x in enumerate(parts)):
        return " ".join(parts)
    return w


def _camel(m):
    left = m.group(1)
    mc = re.search(r"(?:Mc|Mac)$", left)          # JohnMcGee -> John McGee
    if mc:
        return left[:mc.start()] + " " + mc.group() if mc.start() >= 2 else left
    if len(left) >= 4 or (left.islower() and len(left) >= 3):
        return left + " "
    return left


def text_fix(s):
    """Systematic PP-OCR slips found in the spot-check, fixed book-wide.
    - 註 read for 注 in words that only take 注 (注意, 關注, 專注, 下注 as a bet).
    - A doubled closing quote ”” that PP-OCR invents after 。or ！.
    - The two-em dash —— read as one — or as a hyphen between Chinese characters.
    - English words run together: camelCase joins after a word of 4+ letters (CoaseTheorem; not McDonald), a space
      after initials and titles (H.S.Gordon, Mrs.J.), and runs of 5+ letters split into common words (wordninja)."""
    # a year broken across two lines can get a restored 〇 on each line (二〇〇 | 〇二年); trim the 〇 run so the
    # year has four digits
    s = re.sub(r"(?<![〇一二三四五六七八九十])([一二])(〇{3,})([一二三四五六七八九])(?=年)",
               lambda m: m.group(1) + "〇〇" + m.group(3), s)
    s = s.replace("註意", "注意")
    s = re.sub(r"(?<=[關專])註", "注", s)
    s = re.sub(r"下註(?![腳解釋明冊])", "下注", s)
    s = s.replace("””", "”")
    c = "[%s，。、；：？！「」“”（）]" % CJK
    s = re.sub(r"(?<=%s)(?<!—)[—\-](?!—)(?=%s)" % (c, c), "——", s)
    s = re.sub(r"(?<=%s)(?<!—)[—\-](?=\n|$)" % c, "——", s)
    # (?<![A-Za-z]) rather than \b: a Chinese character counts as a word character, so \b never fires after one
    s = re.sub(r"(?<![A-Za-z])([A-Za-z]*[a-z])(?=[A-Z][a-z])", _camel, s)
    s = re.sub(r"(?<![A-Za-z])(A|An|The)(?=[A-Z][a-z]{2,})", r"\1 ", s)
    s = re.sub(r"(?<=(?<![A-Za-z])[A-Z]\.)(?=[A-Z])(?![A-Z][a-z]+\.)", " ", s)     # not D.Sc.
    s = re.sub(r"(?<![A-Za-z])(Mr|Mrs|Ms|Dr|St)\.(?=[A-Z])", r"\1. ", s)
    s = re.sub(r"(?<![A-Za-z])[a-z]{5,}(?![A-Za-z])", _split_latin, s)
    return proofread_fix(s)


# Word-level slips the full-book proofread found more than once. Each pair is a Hong Kong print form that PP-OCR and
# Tesseract both read as a look-alike (製 for 制, 乾 for 幹, 闆 for 闊 ...). Only compounds that never take the OCR form.
PROOF_WORDS = [
    ("製度", "制度"), ("管製", "管制"), ("限製", "限制"), ("壓製", "壓制"),
    ("膠捲", "膠卷"), ("取舍", "取捨"), ("鷹品", "贗品"), ("瀏除", "剷除"), ("斗除", "剷除"),
    ("緯夫", "縴夫"), ("締夫", "縴夫"), ("側隱", "惻隱"), ("特征", "特徵"), ("首蓿", "苜蓿"),
    ("苦乾", "苦幹"), ("樹乾", "樹幹"), ("枝乾", "枝幹"), ("乾部", "幹部"), ("乾下去", "幹下去"),
    ("註重", "注重"), ("下了註", "下了注"), ("下重註", "下重注"), ("頭註", "頭注"), ("投資的註", "投資的注"),
]


def proofread_fix(s):
    """Book-wide fixes for error classes the full-book proofread (Sonnet subagents against the page images) found
    again and again."""
    for a, b in PROOF_WORDS:
        s = s.replace(a, b)
    s = re.sub(r"捲(?=[一二三四五])", "卷", s)                           # 卷一 .. 卷五 (the five volumes)
    s = re.sub(r"(?<=[寬廣開])闆", "闊", s)
    # 二〇〇X written 二X年: this book is from 2017 and no 一九 precedes any of them (checked: all 13)
    s = re.sub(r"(?<![〇一二三四五六七八九十])二([五七八九])年", r"二〇〇\1年", s)
    # English that PP-OCR joins to a neighbour
    s = re.sub(r"&(?=[A-Z])", "& ", s)
    s = re.sub(r"(?<=[A-Za-z])&(?= )", " &", s)
    s = re.sub(r"\b([A-Z][a-z]{3,})of(?= [A-Z])", r"\1 of", s)
    s = re.sub(r"(?<=[A-Za-z]{3})1(?=[）)\s,.;])", "l", s)                  # Marshal1 -> Marshall
    s = s.replace("(1ump", "(lump").replace("（1ump", "（lump")
    s = re.sub(r"(?<=[A-Za-z])，(?=\d{4}\b)", ", ", s)                     # Pigou，1877 -> Pigou, 1877
    s = re.sub(r"(?<=[A-Z])．\s?(?=[A-Z])", ". ", s)                      # A．Marshall -> A. Marshall
    # an English parenthesis the OCR opened and closed with different widths: make both full-width
    s = re.sub(r"\(([^()（）\n]{1,80}?)）", r"（\1）", s)
    s = re.sub(r"（([^()（）\n]{1,80}?)\)", r"（\1）", s)
    # the book prints English in full-width brackets after Chinese text; a half-width pair right after a Chinese
    # character is the OCR's reading (the re-check found these as the only remaining slip, 8 places book-wide)
    s = re.sub(r"(?<=[^\x00-\x7f])\(([A-Za-z][^()（）\n]{0,78}?)\)", r"（\1）", s)
    return s
