# QA report: cheung17 (張五常《經濟解釋》第四版，全五卷，花千樹 2017)

**Source:** a 1,286-page PDF scan of the 2017 fourth edition (the builder's own copy; not distributed).
- **Scan:** 1,286 pages, a 600 dpi 1-bit copier scan (RICOH MP C4504) of all five volumes, 3568 × 5480 px per page.
- **Text layer:** none.
- **Citation form:** 張五常 2017, with the volume: 卷一 … 卷五.
- **Built:** 31 Oct – 1 Nov 2026.

## Method, and how it departs from `book-to-parquet.md`

**No vision transcription.** As with the 牟宗三 build (`chinese-philosophy/mou19_qa_report.md`), Claude did not transcribe the copyrighted book page by page. `text_final` comes from OCR software run on your scan, reconciled by a vote:

| reading | engine | role |
|---|---|---|
| P | PP-OCRv5 mobile recogniser + PP-OCRv5 mobile detector (RapidOCR 3.10, onnxruntime) on 300 dpi greyscale renders | main reading: every line of `text_final` |
| T | Tesseract 5.4, `chi_tra` from tessdata_best, `--psm 6` | independent reference (`reference_text`): finds dropped lines, votes, scores |
| S | PP-OCRv5 server recogniser, run only on disputed line crops | tie-breaker |

On the pilot page (pdf 47), P made 1 character error in about 700 characters. T made about 1.5% character errors and often confused ，with 。.

**Per-page steps** (`_build/scripts/build_pages.py`):

1. **Dropped lines.** A T line with no P line at the same height is re-read from its crop by P's recogniser. It is inserted only when that reading's confidence is at least 0.8. Across the book none qualified: P never dropped a real line, and the one candidate was a pencil mark, rejected.
2. **The vote.** A P line whose Chinese characters differ from its T line is re-read by S, on 4,512 lines over 1,063 pages, which is why `retranscribed` is True on those pages. Each disputed character goes to the majority: S's character replaces P's only where T agrees with S. This changed 642 characters, mostly restoring traditional forms the mobile model got wrong: 製→制, 捲→卷, 舍→捨, 额→額. 72 characters stayed three-way splits (P, S and T all differ), and P was kept.
3. **〇 in years.** P drops runs of 〇 in Chinese-numeral years (二〇〇九年 → 二九年) and sometimes writes O for 〇. T reads these zeros as 0/O, so its zeros are put back where P lacks them, between or before Chinese numerals. A year is never made longer than four digits, which also guards against T reading too many zeros, as in 二OOO0年. A year split across two lines whose second line opens with 〇 (一九七 / 〇年) also gets its 〇 back when T reads that line as starting 0年. This restored 455 〇.
4. **Running headers and folios.** The running header (top of page) is dropped and gives the printed page number. On chapter openers the bare folio at the foot does the same.
5. **Layout to Markdown.**
   - 第N章 becomes a level-1 heading (#), 第N節 and 參考文獻 level-2 (##), and centred subheadings level-3 (###).
   - Paragraphs break at the two-character indent or after a short line.
   - Contents pages keep one row per line.
   - The two-column 人名索引 pages are read column by column, with one entry per block.

**Book-wide text fixes** (`assemble_page.text_fix`, `variant_fix`, applied at assembly). Each one was tested on the spot-check pages, and every change it made there was checked:
- **Glyph forms.** Hong Kong typefaces print some characters in shapes PP-OCR maps to non-Big5 code points (税, 黄, 内, 户, 兑, 脱, 説, 横, 虚, 迹, …). These are normalised to the Big5 traditional form (稅, 黃, 內 …) so search is consistent; the vote already did this whenever T and S agreed.
- **Simplified slips.** The few truly simplified characters P slipped in (个, 图, 题, 额, 决 …) are corrected.
- **Kept as printed:** 着 (the book prints 着, not 著, checked against the image), 窰, 埗, 枱, 邨.
- **註 for 注** in words that only take 注: 注意, 關注, 專注, and 下注 (a bet). 註冊, 註腳 and 附註 are untouched.
- **Doubled ”.** The doubled closing quote ”” that P invents becomes ”.
- **Dashes.** —— read as a single — or a hyphen between Chinese characters becomes ——, and a line ending in a dash no longer ends a paragraph.
- **English words run together**, which P produces often:
  - camelCase joins after a word of four or more letters (CoaseTheorem → Coase Theorem; JohnMcGee → John McGee; McDonald and DeVany untouched);
  - a space after initials and titles (H.S.Gordon → H. S. Gordon, Mrs.J. → Mrs. J.);
  - lower-case runs split into common English words with `wordninja` when every part is a common word (newinstitutionaleconomics → new institutional economics; imputedrent → imputed rent). Capitalised words, and so names, are never split.
  - These rules match English that directly follows a Chinese character too (的vonThünen → 的von Thünen); the first version missed it, because Python's `` treats Chinese characters as word characters.

**Not in the vote:**
- **The one vertical-text page** (pdf 5, an epigraph from 蘇軾《永遇樂》) and **the two diagram pages** (pdf 227 and 1215, the same 一九七一圖表) were finished by hand; see Manual edits.
- **A Hong Kong Public Libraries stamp** on pdf 16, 498 and 1032 is not book text and was removed.

### Columns, as used here

- **`text_final`:**
  - `text_source = ocr_tesseract` on all 1,286 pages. The prompt has no value for "OCR vote", so this means software OCR. The main engine is PP-OCRv5, not Tesseract; see `model`.
  - Every page starts `<!-- printed_page: N -->`.
- **`model`** = `ocr-vote:PP-OCRv5-mobile(main)+PP-OCRv5-server(tie-break)+tesseract-5.4-chi_tra-best(reference)`.
- **`transcription_md`** is null everywhere: there is no vision reading.
- **`stop_reason`** = `content_filter` on pages with text, the same convention as mou19 for "no vision reading by design", and `blank_page` on empty pages.
- **`reference_text`** is the raw Tesseract reading of the page, without the running header (`reference_source = ocr_tesseract`).
- **`word_recall` / `word_precision`:**
  - They are measured on **Chinese characters only**: the share of T's characters found in order in `text_final`, and the reverse.
  - Tesseract's `chi_tra` model turns English italics into invented Chinese characters, so low-confidence T lines that P reads as mostly Latin are left out of the reference.
  - Because T has about 1.5% character errors, these numbers measure agreement with T, not accuracy.
  - Body pages: recall median 0.989 (10th percentile 0.977); precision median 0.993 (10th percentile 0.983).
  - On index pages they ignore order, because T reads straight across the two columns.
- **`numbers_mismatch`:** numbers that differ between P and T, compared line by line, only on confident T lines (confidence ≥ 70), after restoring 〇. A lone digit at the end of a T line is ignored, since it is usually a misread quote mark.
- **`chapter_no`** is `volume.chapter` ("2.3" = 卷二第三章), because each volume restarts its chapter numbers. **`section_id`** is `volume.chapter.section` ("2.3.4" = 第四節).
- **`chapter_title`** is as printed, e.g. `第三章：宏觀分析的失誤`; the outline's typo 公用品 for 共用品 (卷一第八章) is not followed.

## Page counts

| page_type | pages | notes |
|---|---|---|
| body | 1,044 | chapters, including the epigraph page before each chapter |
| references | 25 | pages whose top falls in a chapter's 參考文獻 |
| front_matter | 39 | volume title pages, 第四版引言, 序 (卷一: 序：尋尋覓覓五十年, 神州版序, 原序) |
| toc | 18 | 目錄 of each volume |
| index | 44 | 人名索引 of each volume |
| appendix | 12 | 悼文兩則 (卷五), the nearest allowed type |
| blank | 103 | blank pages and blank versos |
| cover | 1 | pdf 1 |

By `text_source`: ocr_tesseract 1,286.

## Page-offset map (printed − pdf)

Each volume numbers its own pages, and within a volume the offset never changes, so no page is missing from the scan.

| volume | pdf pages | offset | printed pages |
|---|---|---|---|
| 卷一 科學說需求 | 16–248 | −1 | 15–247 |
| 卷二 收入與成本 | 262–480 | −251 | 11–229 |
| 卷三 受價與覓價 | 494–783 | −483 | 11–300 |
| 卷四 合約的一般理論 | 798–1014 | −787 | 11–227 |
| 卷五 國家理論與經濟解釋的理論結構 | 1028–1283 | −1017 | 11–266 |

- **Printed labels found:** the folio was read by both engines on 1,047 pages, and by PP-OCR alone (agreeing with the offset) on 52.
- **Implied labels:** 116 unnumbered pages inside a volume's numbered run (epigraph pages, blanks) take the offset-implied label. Their first-line comment says "none", which accounts for the validator's comment-mismatch warning.
- **No label:** 71 pages, the title pages, contents and back pages around each volume.
- **Folio noise:** on blank pages Tesseract sometimes "reads" a folio from scanner edge marks; a Tesseract-only folio that contradicts the offset is ignored.
- **Labels repeat across volumes** (the validator's second warning). Cite with the volume, e.g. 張五常 2017, 卷二, p. 46; `chapter_no` carries the volume.

## Sections

`cheung17_sections.parquet` has 298 rows:
- 208 numbered sections (第N節);
- 38 chapter openings (`chapter_intro`, from the chapter's first page to its 第一節);
- 52 `other`: each chapter's 參考文獻, plus the front matter, 人名索引 and 悼文兩則 of each volume.

Ranges come from the PDF outline (decoded from UTF-16), cross-checked against the headings found in the text. Each chapter's range starts at its epigraph page. One 第N節 heading whose title fills its whole line (卷五第六章第十一節) was at first not recognised; the rule was widened and no other 第N節 line outside the contents pages is unheaded.

**Section summaries are model-written and unaudited.** Claude Sonnet subagents wrote them in Traditional Chinese, 2–4 sentences each, from each section's own pages; long sections were cut to their first 2,400 and last 800 characters. They run 50–175 characters. One (卷五 5.6.11) was written by the main session from that section's text. Use them as finding aids only.

## Flags

**Rule:** a page is flagged when it has at least 50 Chinese reference characters and either
- character recall or precision against T is below **0.95**, or
- `numbers_mismatch` > 0, or
- a confident T prose line has no P line, or
- a candidate line was rejected, or
- the folio conflicts with the page offset.

**Why 0.95 and not the prompt's 0.98:** T's own errors put clean pages at 0.975–0.998. On the pilot, pdf 47 has one real error and scores 0.977 / 0.979.

**Counts:**
- 65 pages at the first assembly.
- 31 after the 〇 fixes.
- **28 (2.2%) at the end.**

| reason | pages |
|---|---|
| numbers differ from T | 17 |
| recall < 0.95 | 9 |
| precision < 0.95 | 6 |

Still flagged: pdf 33, 76, 114, 195, 196, 206, 226, 284, 320, 372, 379, 426, 440, 463, 524, 688, 714, 767, 831, 842, 881, 942, 1006, 1090, 1121, 1133, 1162, 1257. Reasons per page are in `cheung17_qa_pages.csv`.

All of these were inspected by eye in the spot-check (below). Most flags are T's errors:
- tables T misreads (pdf 195, 196, 372, 426);
- garbled English;
- low T confidence.

The real errors found on them are listed below.

## Manual edits

| pdf | edit |
|---|---|
| 5 | Vertical text (epigraph from 蘇軾《永遇樂》). PP-OCR's column readings were put in right-to-left order, and punctuation and the dropped 遇 restored by eye from the image. The poem is in the public domain. |
| 227, 1215 | The 一九七一圖表 diagram. OCR fragments of the axis and curve labels are replaced by one `[Figure content: …]` line, written from the image, that describes the diagram and lists every printed label. Body text is the OCR reading. |
| 16, 498, 1032 | A Hong Kong Public Libraries stamp, OCR'd as a paragraph, was removed. |

No content-filter refusals occurred: no vision model was used.

## Spot-check against the page images

The check covered 61 pages: 30 random body pages (seed 2017) plus all 31 pages flagged at the time. Six Claude Sonnet subagents compared each page's `text_final` with full-resolution top and bottom crops of the page and counted errors without transcribing the page.

Rules for counting:
- A wrong, missing or invented Chinese character, English word or number counts as one character error. Glyph variants (稅/税, 着) don't count.
- Punctuation errors are counted separately.

| pages | characters | char errors at check | after fixes | per 1,000 after fixes | punctuation (per 1,000 marks) |
|---|---|---|---|---|---|
| 30 random | 16,136 | 26 (1.61 / 1,000) | 5 | **0.31** | 16 → ~4 of 1,601 (~2.5) |
| 31 flagged | 11,241 | 24 (2.14 / 1,000) | 11 | 0.98 | 15 → ~6 of 1,196 |
| all 61 | 27,377 | 50 (1.83 / 1,000) | 16 | 0.58 | |

The first count, 1.61 per 1,000 on random pages, was above the prompt's 1.0. The causes were systematic, and the book-wide fixes and manual figure lines above address them:
- **English words run together:** 17 errors.
- **註 for 注:** 6.
- **〇 over-inserted by the first version of the zero fix** (二〇〇〇〇年): 2.
- **Diagram label fragments** on pdf 227: 7.

The "after fixes" column was re-scored by matching each recorded error against the revised text: every change the fixes made on these pages was checked, and none introduced an error. The pages were not re-read by eye after the fixes.

**Remaining errors seen:**
- years where both engines dropped a 〇 (一九六年 for 一九六〇年, 一九的, 二年算起, 本世紀八年);
- 製 for 制 where T agreed with P (福利製度);
- 鷹品 for 贋品, and 仿者 for 仿傚者;
- 可干 for 可幹;
- one English join the splitter left (imputedrent), since fixed (see Revisions);
- minus signs in a price table read as 一 (pdf 196).

The previous books scored 0.06 (Miller, text layer), 0.48 (de Vries, image-only, vision) and about 8.7 (牟宗三, three-engine OCR on a poor 1-bit scan).

## Known weak spots

- **Years in Chinese numerals.** Thirteen years of 2005–2009 were repaired (see Revisions). Where both engines dropped a 〇 elsewhere, the year stays short (一九七年 for 一九七〇年). There is no safe way to put the 〇 back without the image: 一九八年 could be 一九〇八 or 一九八〇. When searching for a year, also try the form without 〇.
- **Dashes.** The proofread put back about 120 —— that PP-OCR read as 一 or dropped. A —— read as 一 on a page the subagents reported clean is still possible, since the two cannot be told apart without the image.
- **Tables** are flattened into text rows (pdf 195, 196, 372, 426): the numbers are right, the layout is gone.
- **Diagrams.** Only pdf 227 and 1215 have one. Their `[Figure content]` lines are the least reliable text on those pages.
- **English.** Italic titles in the 參考文獻 lists read well, but spacing and punctuation inside them are approximate, and the odd join may remain.
- **Character choices the vote could not settle.** 製/制, 捲/卷 and 註/注 are fixed only where T and the server model agreed, or (for 注) in the listed words. Rare characters and proper names (e.g. the fish 鱲, read as 鯛) can be wrong.
- **Pencil marks:** your pencil ticks on the 目錄 pages sometimes appear as a stray "·".
- **Glyph normalisation:** see Method. The index holds 稅, 黃, 內 and so on where the print shows the Hong Kong shapes 税, 黄, 内.

## Revisions

**2026-11-01, after a test query on 租值消散.** Reading 卷四 pp. 89–96 turned up three slips, each traced to a rule and fixed book-wide:
- **Year split across lines.** PP-OCR drops a 〇 that opens a line before 年. Only pdf 842 (一九六〇年) and 881 (一九七〇年) have this, both checked against the image.
- **English after a Chinese character.** The camelCase, initials and Mr/Dr rules never fired there. This added a space in 46 places (J.Viner → J. Viner, vonThünen → von Thünen), matching the print's spaced initials (R. H. Coase, checked on pdf 30 and 405).
- **Rarer words in lower-case joins.** Parts of seven or more letters may now rank up to 150,000 in wordninja's word list, up from 60,000, so imputedrent and pecuniarygoods split.

In all, 66 changes on 54 pages; every one was reviewed in a diff against the previous build. The first try split JohnMcGee as JohnMc Gee; a rule for Mc and Mac fixed that, and an older split of the same kind on pdf 1203. No other column changed, and the validator still passes with 0 errors.

**2026-11-02, full-book proofread against the page images.** Sonnet subagents compared every body page (1,044 pages, 105 batches of up to 10) with full-resolution crops of the page images and reported only the differences, as snippets of at most 12 characters; they transcribed no pages. The reports are model output and unaudited; I checked a sample against the images (pdf 50, 73) and found them right there, but they misread one rare glyph (the fish 鱲, left as is).

| reported by the subagents | count |
|---|---|
| pages with no error | 625 of 1,044 |
| character errors (Chinese, English, numbers) | 257 |
| punctuation errors | 438 |
| structure issues (paragraph splits and joins) | 38 |
| uncertain, not counted | 138 |

Fixes, in `assemble_page.proofread_fix` and `proofread_patches.py`:
- **Word-level rules** for slips that recurred: 製度, 管製, 限製, 壓製 (all → 制), 膠捲, 捲一 to 捲五 (→ 卷), 取舍 (→ 取捨), 寬闆, 廣闆, 開闆 (→ 闊), 鷹品, 瀏除, 斗除, 緯夫, 側隱, 特征, 首蓿, and 乾 for 幹, 註 for 注 in a handful of compounds. I checked the contexts of every match before applying them.
- **Years:** 二五年, 二七年, 二八年 and 二九年 with no 一九 before them became 二〇〇五 to 二〇〇九 (13 places; all clearly 2005–2009 in a 2017 book).
- **English:** `&` spacing (Law &Economics), "Theoremof Exchange", 1 for l in Marshal1, a comma before a year (Pigou，1877 → Pigou, 1877), full-width dots in initials, and English parentheses opened and closed at different widths.
- **668 page-level patches** from the reports. A patch applies only when its snippet occurs once on the page and the edit deletes nothing but OCR junk (a stray 一, a dot, an O for 。). The subagents cut snippets at 12 characters, so the cut ends are trimmed first; an early version without that trimming damaged "nonsense" on pdf 112 and was caught in review. Six patches also rejoin a paragraph that a dropped line-end —— had split.
- **Not applied (64):** 38 structure notes, 10 whose snippet no longer exists after the rules, 9 skip-listed (table minus signs, the fish glyph, a Latin string nobody could read) and 7 whose snippet was not unique.

Result: 457 pages changed, 4 section titles corrected (收藏、消費、職業; 價格管制理論; 知識累積、土地價值; Eldon Dvorak) with their summaries re-keyed. The 28 flagged pages are unchanged, and the validator still passes with 0 errors. **Re-check after the fixes.** The same kind of subagent compared 30 random body pages whose text the fixes had changed (seed 2018, 3 batches of 10, pdf 63 to 1170) with the page images. Result: 0 character errors in 18,550 characters, 4 punctuation slips in 1,696 marks (2.4 per 1,000), 0 structure issues. All four slips were a half-width closing bracket where the print has a full-width one; the same pattern stood in 8 more places, which a final rule now fixes. The 30 pages are a sample of pages the fixes touched, not of the whole book, and the check is again by subagent, so it counts only what they saw.

## Files

- **`cheung17_pages.parquet`:** 1,286 rows, schema as in the prompt.
- **`cheung17_sections.parquet`:** 298 rows.
- **`cheung17_qa_pages.csv`:** per-page metrics:
  - label source;
  - Chinese-character recall and precision against T;
  - numbers mismatch;
  - P and T line counts and minimum P line confidence;
  - lines filled or rejected;
  - disputed lines, vote changes and three-way splits;
  - flags and reasons;
  - manual edits.
- **`_build/`:**
  - `scripts/` holds the pipeline. Rebuild in this order: `render_tess.py` → `ppocr.py mobile` → `build_all.py` (8 workers; uses the server model for disputed lines) → `assemble.py`.
  - `build_all.py` with `REUSE=1` rebuilds from the recorded server readings in `built_v1` without any OCR.
  - `built.jsonl` holds per-page build records (P/T rows, votes, fills, folios).
  - `manual_pages.json` holds the manual pages (5, 227, 1215).
  - `summaries/` and `summaries.json` hold the summary batches and results.
- **On the local disk** (`$CHEUNG17_CACHE/`, not synced; rebuilt from the PDF by the scripts):
  - rendered images;
  - Tesseract TSV and PP-OCR JSON per page;
  - the spot-check crops. The spot-check results (`result_*.json`, `pages.txt`) are also copied to `_build/spotcheck/`.

**Validator result:** `0 errors, 2 warnings -> PASS`. The warnings are the offset-implied labels and the repeated printed labels across volumes, both explained above.
