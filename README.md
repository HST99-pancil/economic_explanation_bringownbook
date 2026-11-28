# economic-explanation

A Claude Code skill for looking up, citing and applying 張五常 (Steven N. S. Cheung)《經濟解釋》(2017, fourth edition, five volumes), with 李俊慧《經濟學講義：顛覆傳統經濟學26講》(2016) as a second book.

**The books are not in this repository.** Both are under copyright. You bring your own legally obtained copies and build the page index on your own computer with the scripts here ("bring your own book"). Nothing you build should be published.

## What the skill does

Once the index is built, Claude can:

- say what the book says on a concept, with volume-and-page citations, for example (張五常 2017, 卷四, p. 71);
- give the page where he defines a term and the English he prints for it;
- find his closest worked case to a real-world question;
- set his view beside Alchian and Allen's *Universal Economics*, topic by topic;
- analyse a phenomenon his way: name the constraint that changed, derive the testable implication, state what would refute it.

The skill's rules are in `skills/economic-explanation/SKILL.md`. Its one script, `scripts/cheung.py`, does all the lookups.

## What is in this repository

| Path | What it is |
|---|---|
| `skills/economic-explanation/` | The skill: `SKILL.md`, the query script, a chapter map, the method as 14 reasoning moves, three evaluation cases |
| `economic-explanation/cheung17_cases.json` | Case bank: 801 of his worked cases, each paraphrased (phenomenon, constraint, conclusion) with its pages |
| `economic-explanation/cheung17_glossary.json` | Glossary: 222 of his terms with the defining page, his printed English and a short gloss |
| `economic-explanation/cheung17_crosswalk.json` | 24 topics set beside Alchian and Allen, with citations to both |
| `economic-explanation/cheung17_moves.json` | His 14 reasoning moves, with pages and cases |
| `economic-explanation/_build/` | The build scripts, the reader and checker briefs, the readers' drafts and checkers' verdicts, and the tests |
| `economic-explanation/cheung17_usage_guide.md`, `cheung17_qa_report.md` | How to use the index; how the page text was built and checked |

The four JSON files are finding aids written in the builders' own words. They were checked by script to share no run of 12 or more Chinese characters with either book. They give page numbers; they are not a substitute for the pages.

**Not included, and ignored by `.gitignore`:** the page text (`*.parquet`), scans and page images, OCR output, the section summaries of 經濟解釋, and anything else that holds the books' words.

## Install

You need Python 3 with `pandas` and `pyarrow`.

```
git clone <this repository> economic-explanation-public
pip install pandas pyarrow
```

Link the skill into Claude Code. On macOS or Linux:

```
ln -s "$PWD/economic-explanation-public/skills/economic-explanation" ~/.claude/skills/economic-explanation
```

On Windows (PowerShell):

```
New-Item -ItemType Junction -Path "$HOME\.claude\skills\economic-explanation" -Target "$PWD\economic-explanation-public\skills\economic-explanation"
```

The script finds its data by following that link to this repository's `economic-explanation` folder. To keep the data elsewhere, set the environment variable `CHEUNG17_DIR` to that folder.

Without the books, three commands already work, because they read only the finding aids:

```
python skills/economic-explanation/scripts/cheung.py glossary 租值消散
python skills/economic-explanation/scripts/cheung.py crosswalk DEMAND
python skills/economic-explanation/scripts/cheung.py moves M09
```

Everything else (`find`, `page`, `read`, `sections`, `toc`, `cases`, and all 李俊慧 commands) needs the index you build below. The skill's own rule is to read the page before making a claim about it, so build the index before relying on its answers.

## Build the index from your own books

Run the commands from the repository folder. Built files land in `economic-explanation/` and are ignored by git.

### 李俊慧《經濟學講義》(2016): from the EPUB

This one is quick, because the EPUB is born digital.

```
pip install beautifulsoup4 lxml opencc
python economic-explanation/_build/li16/parse_li16.py "path/to/your.epub"
python economic-explanation/_build/li16/validate_li16.py "path/to/your.epub"
```

The first command writes `li16_paragraphs.parquet` and `li16_sections.parquet`. The second checks them against the EPUB and should end with `PASS`. The parser was written for the 第二版 (中信出版社 2016) EPUB; another edition or file may be marked up differently and need the parser adjusted.

### 張五常《經濟解釋》(2017): from a scan, by OCR

This takes hours and some setup. The pipeline reads each page with two OCR engines and a third as tie-breaker.

1. Install the tools: `pip install pymupdf rapidocr onnxruntime`, and [Tesseract](https://github.com/tesseract-ocr/tesseract) with the `chi_tra` model from `tessdata_best`. If the `tesseract` program is not on your PATH, set the environment variable `TESSERACT` to its full path (on Windows the scripts also look in `C:\Program Files\Tesseract-OCR`).
2. Choose a working folder for page images and OCR output (about 0.5 GB) and set `CHEUNG17_CACHE` to it. The default is `~/bookbuild/cheung17`.
3. Copy your PDF to `$CHEUNG17_CACHE/book.pdf`, and put `chi_tra.traineddata` in `$CHEUNG17_CACHE/tessdata/`.
4. Run the pipeline, in this order, from `economic-explanation/_build/scripts/`:

   ```
   python render_tess.py        # render every page at 300 dpi and run Tesseract
   python ppocr.py mobile       # run PP-OCRv5 on every page
   python build_all.py 8        # reconcile the readings page by page (8 workers)
   python assemble.py           # write cheung17_pages.parquet and cheung17_sections.parquet
   ```

Things to know before you start:

- **The pipeline was written for one particular scan**: a 1,286-page PDF of the 花千樹 2017 edition. `structure.py` holds that PDF's outline (the PDF page where each chapter starts), `common.py` holds its page count, and `cheung.py` holds the offset between PDF pages and printed pages for each volume (`OFFSET`). With a different scan you must edit all three.
- **`proofread_patches.json`** holds 668 small corrections found by proofreading that scan's OCR against the page images. `assemble.py` applies a correction only where its snippet occurs exactly once on its page, so with a different scan most will simply not apply. With the same scan about 370 apply; the build's own rules have already fixed the rest.
- **Section summaries are not included.** `assemble.py` writes the sections file without them. To add them, run `summaries_prep.py`, have a model summarise each batch in its own words, save the result as `_build/summaries.json`, and run `assemble.py` again. `sections` then searches titles and summaries; without summaries it searches titles only.
- **Three pages were typed by hand** in the original build because OCR failed on them; `cheung17_qa_report.md` says which. Yours will be whatever the OCR gives.
- `cheung17_qa_report.md` describes the method, the checks and the known weak spots in full.
- **What has been tested.** On 28 November 2026 the build was run from a fresh clone of this repository, on the computer that holds the original scan:
  - the three OCR steps on a 20-page sample, in an empty working folder: the page text came out identical to the original build, character for character (about three minutes for 20 pages with 4 workers, so allow three to four hours for the whole book);
  - `assemble.py` on the whole book, from existing OCR output: 1,283 of 1,286 pages identical to the original index, with every printed page number, chapter and section the same. The three that differ are the hand-typed pages;
  - the test set afterwards: 57 of 57 passed, without section summaries.
- **What has not been tested:** a full OCR run of all 1,286 pages from scratch, a different computer, another operating system, or a different scan.

### The finding aids

The four JSON files are already here, so you do not need to rebuild them. They were made by having one model read each chapter and a second model check every entry against the pages; the briefs (`INSTRUCTIONS.md`, `VERIFY.md`), the drafts (`raw_*.json`) and the verdicts (`verify_*.json`) are in `_build/cases`, `_build/glossary`, `_build/crosswalk` and `_build/moves`, each with its build script. To correct an entry, add it to that folder's `audit_fixes.json` and rerun the build script; do not edit the built JSON by hand. Rebuilding the crosswalk and the moves also needs the text of Alchian and Allen's book, which is not included.

## Run the tests

`run_tests.py` asks 57 questions with known answers and names any that fail:

```
python economic-explanation/_build/tests/run_tests.py --skill skills/economic-explanation
```

- Before you build anything, only the glossary, crosswalk, moves and file tests can pass.
- After both builds, all should pass if your scan is the same edition and the OCR is good (they did in the test described above). The page tests check that a given printed page carries a given term, so they also tell you whether your page offsets are right. A few search tests expect a page among the top five results and can shift with OCR differences.
- `--list` prints the questions; `--id D05` shows one test's output.

## Rules the skill follows

It reads the page before claiming anything about it, cites every claim with volume and page, paraphrases instead of quoting (at most one short phrase), and keeps what the book says apart from its own inference. Please keep to the same rules when you publish anything made with it: the index you build is for your own reading.

## Related skills

`SKILL.md` mentions sibling skills (`three-step-logic`, `refutability-audit`, `universal-economics`, `sustainability-science`). They are separate and not part of this repository; the skill works without them.

## Licence

No licence has been granted yet, so all rights are reserved: you may read and clone this repository, but reuse beyond that needs the author's permission. The two books remain the property of their authors and publishers and are not part of this repository.
