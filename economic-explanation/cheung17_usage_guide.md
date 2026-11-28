# Using the 張五常《經濟解釋》index for economic analysis

Written 2026-11-15. Covers the `cheung17` index in this folder (2017 fourth edition, five volumes, 1,044 body pages, 298 section summaries).

## The short version

The book is a method with worked cases. It holds no data and no ready answers. The index pays off when you use it for three things:

1. **Find the closest case.** Almost every question you will analyse resembles a case 張五常 already worked: a price ceiling, a commons, a contract choice, a pricing oddity. The case gives you the variables to look at.
2. **Borrow the discipline.** State the fact, name the constraint (局限條件) that changed, derive what must follow, and say what observation would prove you wrong.
3. **Cite precisely.** Every claim about what he says can carry a volume and page.

It will not tell you what happened in the palm oil market last month. You bring the facts; the index supplies the reasoning and the citation.

## What you have

| Tool | What it does | Use it for |
|---|---|---|
| `cheung17` index (this folder) | Page text and section summaries of 經濟解釋 | What 張五常 says, where, and his worked cases |
| `three-step-logic` skill | Turns a hunch into a three-step syllogism | A first check while the idea is still forming |
| `refutability-audit` skill | Full test of a claim against 卷一第一章 | Before you commit an argument to print |
| `universal-economics` skill | Alchian & Allen full text and 141 calculators | A second opinion from his teacher, and the arithmetic |
| `sustainability-science` skill | de Vries and Miller & Spoolman | The physical and environmental side of a question |

Since 2026-11-15 the index has its own skill, `economic-explanation`. Its folder is `skill-data\skills\economic-explanation`, linked from `~/.claude/skills` so that Claude Code finds it. It loads in any Claude Code session on this machine when you ask about 張五常 or ask for a price-theory explanation, so you no longer need to open the Bookshelf folder. It is a personal skill: it is not uploaded to claude.ai, and the book text stays in this folder.

## The workflow, from a news item to an argument

**Step 1. State the phenomenon as a fact.** Write one sentence saying what was observed, by whom and when. 卷一第一章 warns against explaining something that never happened. Check the fact before you spend effort explaining it.

**Step 2. Run the quick logic check.** Ask for `three-step-logic` on your first-draft explanation. It shows which inference you are making and writes the one sentence that would kill it. Drop or repair the idea here if it fails.

**Step 3. Find the closest case in the book.** Search the case bank (`cheung.py cases --type …` or by words), use the map in the next section, or ask: "which chapter of 經濟解釋 treats a case like this, with pages". Read the section summaries first, then the pages.

**Step 4. Name the constraint that changed.** This is the core of his method. An explanation in his sense says: this constraint changed, so by the law of demand (需求定律) this behaviour had to change. Look for the change in three places:
- a price or a cost, including costs nobody pays in money (time, queueing, risk);
- transaction costs in his wide sense, 制度費用: information, measurement, negotiation, enforcement;
- the rules of competition: who holds which rights, and what the contract allows.

If you cannot point to a constraint that changed and could be observed, you have a story, not an explanation.

**Step 5. Derive the implication and the refuting observation.** Ask for `refutability-audit`. It separates the theory from the testable implication, checks each variable can be observed, and screens the five untestable forms. Keep the sentence it produces that says what would prove you wrong. Put that sentence in your column; it is what makes the argument worth reading.

**Step 6. Get a second opinion and the numbers.** Ask the same question of `universal-economics`. Alchian taught 張五常, and the two books mostly agree on cost, price and property rights, so a place where they differ is worth a paragraph. Use its calculators for elasticity, present value and tax incidence. For anything physical (emissions, yields, land) use `sustainability-science`.

**Step 7. Write, then check the citations.** Cite as (張五常 2017, 卷四, p. 69). Printed page numbers restart in each volume, so the volume is part of the citation. Before you publish a direct quotation, open the scan at the pdf page and compare the wording: the text is OCR.

## Where to look, by type of question

Pages are printed pages within the volume.

| Your question | Go to | Pages |
|---|---|---|
| Is my claim testable? Is it a tautology (套套邏輯)? | 卷一 第一章 科學的方法 | 41–73 |
| What does "explain" mean in economics; the structure of the theory | 卷一 第九章; 卷五 第五章 | 223–242; 195–214 |
| Why did behaviour change when a price or cost changed? | 卷一 第五章 需求定律; 第六章 小試牛刀 (quotas, quality) | 135–166; 169–188 |
| What is the real cost here? Rent, profit, overhead cost (上頭成本) | 卷二 第五章, 第六章, 第七章 | 113–188 |
| Interest, capital values, wealth | 卷二 第二章, 第四章 | 27–53; 93–110 |
| Macro claims, why curve-crossing misleads | 卷二 第三章 | 55–90 |
| Unemployment | 卷二 第三章; 卷四 第七章 | 55–90; 183–220 |
| Transaction costs and 制度費用 as a class | 卷二 第八章 | 189–221 |
| Price takers, price searchers, crowding | 卷三 第二章, 第六章 | 41–84; 169–202 |
| Monopoly, patents, trade secrets, antitrust | 卷三 第三章, 第四章, 第五章 | 87–167 |
| Price discrimination, bundling, tie-ins | 卷三 第七章 | 205–243 |
| Information costs: brands, bargaining, jade, quality signals | 卷三 第八章 | 245–292 |
| Pollution, social cost, the Coase theorem | 卷四 第二章 | 45–67 |
| Commons, open access, waste (租值消散); bees, fisheries | 卷四 第三章; also 卷二 第八章 | 69–109 |
| Price controls: what replaces price as the criterion | 卷四 第四章 | 111–127 |
| Why this contract and not another; piece rates, monitoring | 卷四 第一章, 第五章, 第六章 | 13–42; 129–181 |
| Why firms exist; the firm as a contract | 卷四 第七章 | 183–220 |
| Land, tenancy, sharecropping, China's county competition | 卷五 第一章 | 13–73 |
| The state, income distribution, ranking systems | 卷五 第二章 | 75–142 |
| Money, exchange rates, inflation, monetary anchors | 卷五 第三章 | 145–175 |

Three chapters matter most for commodity, land and environmental work: 卷四第三章 (租值消散), 卷四第四章 (price controls) and 卷五第一章 (tenancy and land).

## How to ask

Ask in Chinese or English. These forms work well:

- **Definition with pages.** "張五常怎樣定義制度費用？列出卷與頁碼。"
- **Closest case.** "Smallholders sell fruit through dealers and not straight to the mill. Which case in 經濟解釋 is closest? Give the pages and the variables he looks at."
- **Apply the method.** "用局限條件的轉變解釋這個現象：[fact]。寫出可驗證的含意，以及什麼觀察會推翻它。逐點附頁碼。"
- **Prediction under a rule.** "A price ceiling is set on cooking oil. From 卷四第四章, what takes over from price in deciding who gets the oil? What would I expect to see in the shops?"
- **Compare the two teachers.** "Do 張五常 and Alchian & Allen treat overhead cost the same way? Cite both."
- **Stress test.** "Here is my draft argument. Run refutability-audit, then tell me which page of 經濟解釋 a critic would cite against me."

Two habits improve the answers. Give the fact and its source in the question. Ask for pages every time, so that a claim with no page stands out.

To look something up yourself:

```
py -3 -X utf8 "$CHEUNG17_DIR\cheung17_search.py" 租值消散 -c
```

`-c` counts hits per chapter, `-s` searches section titles and summaries, and no flag lists every page with a short context.

The skill's own script does more: it prints a whole page or section and takes several terms at once.

```
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" toc 4.4
```

## Limits you should plan around

- **The text is OCR.** A re-check of 30 fixed pages after the November 2026 proofread found no character errors, but 28 pages stay flagged and a stray character is possible anywhere. Compare with the scan before quoting.
- **Tables and figures are flattened.** Read numeric tables and diagrams from the scan, not from the index.
- **The section summaries are machine-written.** Use them to find a passage. Cite the page, never the summary.
- **The book stops in 2017** and its examples are mostly Hong Kong, mainland China and the United States. Applying a case to Malaysia or Indonesia is your inference, and your text should say so.
- **Copyright.** Keep quotations short and keep this folder private.
- **One author's view.** 張五常 rejects several standard tools, among them utility analysis, externality as a concept and much of macroeconomics. A reader trained on standard textbooks will object. Step 6 is how you find out where.

## Build-out plan

The index answers "where does he say this". These additions would make it answer "how would he analyse this". They are listed in the order I would build them.

1. **A skill, `economic-explanation`. Done 2026-11-15.** It holds the retrieval rules, the citation convention, a chapter map and his method as a procedure, with a query script (`find`, `sections`, `toc`, `page`, `read`). The folder is wired through the env var `CHEUNG17_DIR`, listed in `skill-data\README.md` and covered by `check_skill_data.py`.
2. **A case bank. Done 2026-11-22: 801 cases covering all 38 chapters.** Each case gives the phenomenon, the constraint he names, his conclusion, the type of problem and the pages. It was built in seven batches (15–22 Nov 2026). For each chapter one reader listed the cases and a second reader checked every entry against its pages: of the readers' 825 entries the checkers confirmed 629, corrected 161 and dropped 35 (stylised illustrations of a definition, general claims with no situation, and duplicates), and added 16 the readers had missed; those 16 are single-reader entries and are marked so. A final audit on 2026-11-22 re-read a random sample of 59 checked entries plus all 16 single-reader ones against the pages: 64 of 75 were clean, 6 had minor faults and 5 were not cases at all (3 of them single-reader). The 5 were dropped and the 6 corrected, leaving 801 cases; the corrections live in `_build\cases\audit_fixes.json` and survive a rebuild. A script then confirmed that every cited page exists, that each entry's anchor words occur on its pages, and that no entry copies the book. The chapters on method and theory (卷一, 卷五第五、六章) hold few cases by design. Look cases up with `cheung.py cases` (no arguments lists the types); the build files are in `_build\cases`.
3. **A glossary in Chinese and English. Done 2026-11-24: 222 terms** (`cheung17_glossary.json`, `cheung.py glossary`). Each gives the page where he defines or most fully explains the term, the English he prints beside it (with its page) or the usual English term, a gloss of at most 45 words, further places, related terms, and 李俊慧's paragraph and word for the same idea (194 terms). Terms are filed under his own wording (歷史成本, not 沉沒成本); six common terms he never uses are left out. Seven Opus readers drafted 229 entries by theme; seven Fable checkers confirmed 156, corrected 71, dropped 2, added 1; an audit of 31 found 24 clean, 7 minor, none wrong. Build files and `build_glossary.py` are in `_build\glossary`; corrections go in its `audit_fixes.json`.
4. **His reasoning moves. Done 2026-11-28: 14 moves** (`cheung17_moves.json`, `cheung.py moves [ID|TERM]`), modelled on the ten moves in `universal-economics`. Each move is an instruction to the analyst with its steps, two to four pages where he states it, cases from the case bank where it does visible work, the misuses he warns against, 李俊慧 paragraphs and the Alchian & Allen counterpart. They replace the hand-written `references/method.md`, which `_build\moves\build_moves.py` now generates from the JSON plus `method_header.md` (the answer-shape table); the old version is kept as `_build\moves\method_v1_2026-11-15.md`. One Opus reader drafted them; one Fable checker confirmed 6 and corrected 8; an audit of 5 moves graded 71 items: 61 ok, 9 minor, 1 wrong, all corrected.
5. **A crosswalk with Alchian & Allen. Done 2026-11-24: 24 topics** (`cheung17_crosswalk.json`, `cheung.py crosswalk [CODE|TERM]`). For each topic: every book's coverage, main pages or sections, position and key claims with citations; 90 agreements and 94 differences between 張五常 and Alchian & Allen, each cited to both books and typed (35 emphasis, 26 method, 10 terminology, 23 substance); 李俊慧 as a third column; which book to use for what; glossary terms. Alchian & Allen are cited by anchor and page (`ch12.s02.p03`, p. 158); `_build\crosswalk\ue.py` queries their text from the command line. Four Opus readers drafted six topics each; four Fable checkers corrected all 24 (most often a difference typed as substance where the textbook shares his view); an audit of 8 topics found 9 minor faults in 59 points and none wrong. Rebuild with `_build\crosswalk\build_crosswalk.py`; corrections go in its `audit_fixes.json` (keyed by topic code, whole fields).
6. **A test set. Done 2026-11-28: 56 tests, 57 once a check of the skill description was added the same day** (`_build\tests\test_set.json`, run with `_build\tests\run_tests.py`; also part of `check_skill_data.py`). Each test is a question with a known answer, run as a `cheung.py` command: the defining page for a term, a page's text, a search that must put the right page near the top, a section, a case, a 李俊慧 paragraph, a crosswalk topic, a move. 30 of the known answers come from entries a third reader audited, 20 from entries a second reader checked, and 6 test behaviour (a missing page, a simplified query, a variant glyph). It is a scripted check of retrieval, not of the answers Claude writes; the three agent-graded cases in the skill's `evals\` folder cover that. Writing it found two gaps in the glossary lookup, both fixed: a standard term he does not write (沉沒成本) now leads to his own (歷史成本), a term he never uses (尋租) is reported as not his, and English words match in any order. Add a test whenever a lookup is found to fail.

Items 2 to 5 need each entry checked against the page image, as the proofread was.

**Second book. Done 2026-11-23.** 李俊慧《經濟學講義：顛覆傳統經濟學26講》(第二版, 中信出版社 2016), which teaches the same method as a course, is indexed by paragraph from its EPUB: 1,700 paragraphs in 156 sections, each section with a summary written for the index (`li16_paragraphs.parquet`, `li16_sections.parquet`). `validate_li16.py` confirms that every Chinese character (317,307, plus 6,661 in 75 footnotes) and every heading matches the EPUB and that no summary copies the book. The EPUB has no print pages, so cite by lecture, section and paragraph: (李俊慧 2016, 第八講第二節 ¶3), anchor `L08.S2.P03`. Query it with `cheung.py ... --book li16` or `--book both`, `toc L08`, `read L08.S2`, `para L08.S2.P03`. Items 3 to 5 now draw on both books: the glossary gives his term beside 張五常's where they differ (信息費用 / 訊息費用), the crosswalk gives 李俊慧 a third column, and the reasoning moves cite both.

Ostrom's *Governing the Commons*, the standard counter-view to 租值消散 on common resources, is on the shelf but not indexed, and there is no plan to index it (decided 2026-11-28).
