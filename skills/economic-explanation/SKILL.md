---
name: economic-explanation
description: Look up, cite and apply 張五常 (Steven Cheung)《經濟解釋》(2017) from a private page index of all five volumes. Gives what he says on a concept with volume-and-page citations, where he defines a term and his English for it, his closest worked case to a real-world question, where he and Alchian and Allen differ, and an analysis his way (the constraint that changed, the testable implication, what would refute it). Use whenever the user asks what 張五常 or Cheung says or means; wants a page, citation, definition or English term from 經濟解釋; writes 張五常怎樣看 or 用張五常的方法分析; wants a price-theory, property-rights, transaction-cost or contract explanation of a market, policy, land, commodity or institutional phenomenon; or raises 租值消散, 交易費用, 局限條件, 需求定律, 價格管制, 價格分歧, 佃農分成, 科斯定律, rent dissipation, the Coase theorem or sharecropping in his sense, even without naming the book. Also covers 李俊慧《經濟學講義》(2016). For Alchian and Allen alone use universal-economics; to audit a finished claim use refutability-audit.
---

# Economic Explanation (張五常《經濟解釋》2017, with 李俊慧《經濟學講義》2016)

## What this skill gives you

A page index of the whole book: 1,044 body pages across five volumes, 298 sections each with a short summary, and a query script. Four finding aids were drawn from the pages, each entry checked against them by a second reader: a bank of 801 worked cases, a glossary of 222 of his terms, a crosswalk that sets 24 topics beside Alchian and Allen's *Universal Economics*, and his 14 reasoning moves. A second book, 李俊慧《經濟學講義》, is indexed by paragraph. The aids tell you where to read; the pages are the source.

The book is a method with worked cases. It contains no datasets and nothing after 2017. Its value to the user, a columnist and analyst, is threefold: a precise citation for what 張五常 says, a worked case that resembles the question at hand, and a discipline for turning a hunch into an explanation that facts could refute.

The index is private and the book is under copyright. The page text is there for you to read. It is not there to be passed on. That shapes several rules below.

## The query script

Run it with Python. Output is UTF-8. It works in two places, with the same commands:

- **On the author's computer (Claude Code):** run it from the command line.
  ```
  py -3 "<this skill's folder>/scripts/cheung.py" find 租值消散 公海
  ```
- **In Claude Science:** load it as a module in a Python cell, then pass `run()` the same words you would type on the command line. It finds the data through the project's private artifacts.
  ```python
  import importlib.util
  spec = importlib.util.spec_from_file_location("cheung", "<this skill's folder>/scripts/cheung.py")
  cheung = importlib.util.module_from_spec(spec); spec.loader.exec_module(cheung)
  cheung.run("find", "租值消散", "公海")
  cheung.run("cases", "--type", "price-control")
  ```

The data is eight files: `cheung17_pages.parquet`, `cheung17_sections.parquet`, `cheung17_cases.json`, `cheung17_glossary.json`, `cheung17_crosswalk.json`, `cheung17_moves.json`, `li16_paragraphs.parquet` and `li16_sections.parquet`. The script looks for each in `$CHEUNG17_DIR`, then in the `economic-explanation` data folder of the skill-data repository this skill sits in (found by following the skill's link), then in `~/skill-data/economic-explanation`, then in the Claude Science artifact whose version id is in `scripts/artifact_ids.json`. It needs `pandas` and `pyarrow`.

| Command | Use |
|---|---|
| `find TERM [TERM…]` | Body pages containing every term, most hits first, with a citation and a short context. `--any` for either term, `--vol 4` or `--chapter 4.3` to narrow, `--limit N`. |
| `sections TERM [TERM…]` | Sections whose title or summary has the terms. The fastest way to find where a topic is treated. `--any` for either term. |
| `toc`, `toc 4`, `toc 4.3` | Chapters; sections of a volume; sections of a chapter with summaries. |
| `page VOL PRINTED` | The text of one page, for example `page 4 69`. `--pdf N` takes the scan page number. `--span 3` adds the next three pages. |
| `read SECTION_ID` | All pages of a section, for example `read 4.4.3`. |
| `cases [TERM…]` | The case bank: his worked cases, each with phenomenon, constraint, conclusion and pages. Terms match Chinese or English. `--type price-control` filters by kind of problem, `--id 4.4-06` shows one entry, and no arguments lists the types and which chapters are covered. |
| `glossary [TERM…]` | His terms (222): the page where he defines or explains each, the English he prints, a short gloss, related terms, and 李俊慧's paragraph and word for the same idea. Matches Chinese (either script) or English words in any order; `--any` also searches the glosses, `--group B` lists a theme. A standard term he does not write (沉沒成本) leads to his own (歷史成本), and a term he never uses (尋租) is reported as such, with what he writes instead. |
| `crosswalk [CODE\|TERM]` | 24 topics set beside Alchian & Allen's *Universal Economics* (and 李俊慧): each book's position and key claims with citations, where 張五常 and Alchian & Allen agree, where they differ (substance, emphasis, terminology or method), and which book to open for what. No arguments lists the topics. |
| `moves [ID\|TERM]` | His 14 reasoning moves: what the analyst does, the steps, the pages where he states the move, cases where it does visible work, the misuses he warns against, and the Alchian & Allen counterpart. No arguments lists them. `references/method.md` has them all in full. |

For "what does he mean by X" or "what is X in English", start with `glossary`: it gives the defining page to open and his own English term, so you need not guess a translation. A gloss is a paraphrase written for this index and checked by a second reader: open the cited page before you rely on it. Six common terms are not his (規範經濟學, 尋租, 全部價格, 無主資源, 價格上限, 特許): `glossary` says so and points to his nearest wording, which you then search with `find`. When it reports "not a term of his", tell the user that rather than supplying a definition in his name.

When a topic has several possible wordings, put them in one call with `--any` (`find 配給 限購 黑市 排隊 --any`) instead of one call per word.

Search in traditional characters, because the book is printed in them: 交易費用, not 交易费用. Convert a simplified query yourself before searching. If a term finds nothing, try a shorter form or his own wording: he writes 制度費用 as well as 交易費用, 覓價 for price searching, 共用品 for public goods, 隔離 for exclusion. English names and terms are searchable too, since the book prints them in brackets.

## The second book: 李俊慧《經濟學講義》(2016)

李俊慧《經濟學講義：顛覆傳統經濟學26講》(第二版, 中信出版社 2016) teaches 張五常's method as a course in 26 lectures, with a preface by 張五常. It is useful when the user wants his ideas laid out step by step, in mainland usage, or set against standard textbooks. It is indexed by paragraph: 1,700 paragraphs in 156 sections, each section with a summary.

| Command | Use |
|---|---|
| `find TERM… --book li16` | Paragraphs with the terms. `--book both` searches both books in one call. `--chapter L08` narrows to a lecture. |
| `sections TERM… --book li16` | Sections whose title or summary has the terms. |
| `toc --book li16`, `toc L08` | The lectures; the sections of one lecture, with summaries. |
| `read L08.S2` | Every paragraph of a section, with its footnotes. `L08` alone is the lecture's opening. |
| `para L08.S2.P03 --span 2` | One paragraph and the next two. |

**Cite it by lecture, section and paragraph:** (李俊慧 2016, 第八講第二節 ¶3). The EPUB has no print pages, so never give a page number for this book. The script prints the citation and the anchor (`L08.S2.P03`).

**Two differences from 經濟解釋.** The text is born digital, so it has no OCR slips and short quotations are exact; the copyright rule on quoting still applies. And it is printed in simplified characters with mainland terms: 信息費用 where 張五常 writes 訊息費用, 覓價 and 受價 as he does. The search matches simplified or traditional input, but not a different word for the same idea, so try both books' terms.

**Keep the two authors apart.** 李俊慧 restates 張五常 but adds examples, exercises and some views of their own. Credit a point to 張五常 only when 經濟解釋 says it, and say when you are citing 李俊慧's explanation instead.

**If the script reports that a data file is missing,** say so in the first line of your answer and give no page, section or paragraph citations: not from memory, and not from the chapter map in `references/`, which is a summary, not the text. You may still reason with his method, labelled "method only; the book was not checked". Tell the user how to restore it: check that the repository is cloned, that the data files have been built into its `economic-explanation` folder (the repository README has the steps) and that the skill is linked from the clone; in Claude Science, check that the data files are private artifacts of the project and that their version ids are in `scripts/artifact_ids.json`. Do not look for the files anywhere else, and do not use another copy or edition of either book.

## Three kinds of request

**1. Lookup: "what does he say about X", "where does he define Y".**
Run `sections` and `find` to locate the passage, then `page` or `read` to read it. Answer in your own words and cite each point. Where he treats the topic in more than one volume, say so and give each place: his view often develops between volumes, and the later one is usually the fuller statement.

**2. Closest case: "is there anything in the book like this?"**
Start with the case bank: run `cases` with no arguments to see the problem types, then search by type first (`cases --type middlemen-agents`), and by words second (`cases 排隊 queue --any`). Type search finds cases that word search misses, because his wording varies; a word search with `--any` and short words also returns loose matches, so read the names before opening pages. Tags are a finding aid and a few are loose. The bank covers all 38 chapters, about 800 cases. If no case fits, do not stop there: some situations he uses are too brief to have entries, so read `references/chapter-map.md` to pick candidate chapters, then `toc` those chapters and read the sections that fit.

A case-bank entry is a paraphrase written for this index and checked against the pages by a second reader. It tells you where to read. It is not the source: open the cited pages before you rely on an entry, and cite the pages. Entries also list pages where the case may be mentioned again; those were found by word match alone, so check them before citing.

Report the case, the variables he looks at, and how the user's situation differs from it. The difference matters as much as the likeness, because his cases are mostly from Hong Kong, mainland China and the United States.

**3. Analysis: "explain this phenomenon his way", "用張五常的方法分析".**
Read `references/method.md` and follow it: it sets out his 14 reasoning moves (M01–M14) and maps them onto the answer below. In brief: state the phenomenon as a fact; find the closest case; name the constraint (局限條件) that changed and could be observed, restated as a price or cost; derive what must follow by the law of demand; state the observation that would refute it; then run his checks (undissipated rent, "waste" as an omitted cost, nothing unobservable doing the work). Name the moves you use, with the pages where he states them, so the user can see the reasoning is his. A default shape for the answer:

```
現象        the fact to be explained, with its source
最接近的案例  the case in the book, with pages
局限的轉變   which price, cost or rule changed
含意        what must then be observed
推翻的條件   the observation that would prove this wrong
界線        what the book does not cover; what is your inference
```

Use the headings in the user's language, and drop the template when a short answer serves better.

## Rules, and why they exist

**Read the page before you make a claim about it.** A `find` hit shows forty characters and a section summary is a finding aid written for this index, not his words. A claim built on either is a guess. Open the page.

**Cite every claim about the book with volume and page:** (張五常 2017, 卷四, p. 69). Printed page numbers restart in each volume, so a page number without the volume points to five places. The script prints citations in this form. A claim you cannot cite should be labelled as your reading or dropped.

**Paraphrase. Quote at most one short phrase in an answer, under fifteen words.** There are two reasons. The book is copyrighted and this index is a private copy. And the text is OCR: a paraphrase survives a wrong character, a quotation does not. When the user needs exact wording for publication, give the citation and the scan page number (`pdf N`, printed by the script) and tell them to check the wording against the scan. Give his key terms in Chinese with an English gloss, since the terms are how the user will search and cite.

**Keep three layers apart.** What the book says, with a page. What follows when you apply it to the user's case, labelled as inference. Facts about the world, which come from the user or a source you name. The book cannot tell you what happened to a market last year, and passing an inference off as his view would put words in a living author's mouth.

**Say when the book is silent.** If the index has no passage on the point, say so. You may add what you know of his other writings (the 1969 tenancy study, the 1974 price control paper, 《中國的經濟制度》) as background, labelled as outside this index and uncited.

**Mind the weak spots of the text.** A page marked `[flagged]` or `FLAGGED` failed a quality check: say so if you rely on it. Tables and diagrams are flattened into running text, so do not read numbers off a table without warning the user to check the scan.

**Answer in the user's language.** Keep his terms in traditional Chinese whichever language you answer in.

## Sibling skills

- `three-step-logic`: a quick check of an idea still forming. Use it before this skill's analysis when the user's explanation is only a hunch.
- `refutability-audit`: a full test of a finished claim against 卷一第一章. Use it after the analysis, on the implication you derived.
- `universal-economics`: Alchian and Allen's textbook, with calculators. Alchian taught 張五常, so comparing the two on a point is often worth a paragraph, and the calculators supply the arithmetic this book lacks. Run `crosswalk TERM` first: it says where the two books agree and differ on the topic, with citations to both, so you know which Alchian & Allen passages to read (`ue_read(anchor)` in that skill). Most of the 94 recorded differences are of emphasis or method; only 23 are differences of substance, so do not present the two as opposed unless the crosswalk entry says they are.
- `sustainability-science`: the physical side of an environmental or resource question.

Offer these when they fit. Do not run them unasked.

## Reference files

- `references/chapter-map.md`: which chapters answer which kind of question, with page ranges. Read it for closest-case and analysis requests.
- `references/method.md`: his method as 14 reasoning moves, each with the pages where he states it, cases, pitfalls and the Alchian & Allen counterpart, plus how they fit the answer shape. Read it for analysis requests. It is generated from `cheung17_moves.json` by `_build\moves\build_moves.py` in the data folder; do not edit it by hand.
