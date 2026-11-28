# Building the case bank: instructions for one chapter

You are building one part of a finding aid for a private, copyrighted book: 張五常《經濟解釋》(2017, five volumes). The aid is a table of the worked cases in the book, so that a later reader with a real-world question ("why do smallholders sell through dealers?") can look up the case closest to it. You will read one chapter and list its cases.

## How to read the chapter

The book is in a page index. Query it with:

```
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" toc 4.3        (sections of a chapter, with ids)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" read 4.3.2     (every page of a section)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" page 4 69 --span 3
```

Read every body section of your chapter in full, in order, including the chapter opening. Skip the 參考文獻 section. Each page prints with its citation, for example `張五常 2017, 卷四, p. 70 (pdf 857)`. The page numbers you record are the printed ones (70), with the volume number.

## What counts as a case

A case is a concrete situation the author uses to make or test an argument: something observed, a historical episode, an investigation of his own or of another economist, a market practice, a policy and what followed, or a stylised example with numbers (mark those `"kind": "stylised"`). A case has a place, a thing or people, and something that happens.

Not cases: a definition, a theorem, a criticism of another theory with no situation attached, a passing mention in one clause that he does not use for anything, and a stylised example that only illustrates a definition or theorem (record a stylised example only if he uses it to argue about a situation). When a case runs across several pages or is returned to later in the chapter, make one entry and give the full page range or several ranges.

Expect roughly one case every two to four pages, but record what is there: do not pad and do not merge distinct cases.

## The entry

Write a JSON list. Each entry:

```json
{
  "name_zh": "公海漁業",
  "name_en": "Open-sea fishery",
  "kind": "observed",
  "place_time": "Open sea; discussed from Gordon (1954)",
  "phenomenon": "What happens, in one or two sentences.",
  "constraint": "The cost, price, right or rule he identifies as doing the work.",
  "conclusion": "What he concludes from the case, in one or two sentences.",
  "problem_types": ["commons-open-access", "rent-dissipation"],
  "terms_zh": ["租值消散", "公海"],
  "pages": [{"vol": 4, "from": 70, "to": 73}],
  "anchor_terms": ["公海", "漁"],
  "source": "own",
  "uncertain": ""
}
```

Field rules:

- `name_zh`: the name he uses, or a short descriptive one. `name_en`: a plain English name.
- `kind`: `observed` (a real situation), `historical`, `investigation` (his own fieldwork or study), `others-work` (a case from another economist that he discusses), or `stylised` (a made-up or numerical illustration).
- `place_time`: where and when, as far as the text says. Empty string if it does not say.
- `phenomenon`, `constraint`, `conclusion`: **English, in your own words.** Keep his technical terms in traditional Chinese with a gloss on first use, for example "rent dissipation (租值消散)". If the text names no constraint for this case, write "not stated" and do not supply one. If he draws no conclusion, write "not stated".
- `problem_types`: one to three tags from the list below. If none fits, add a new tag in the same style and say so in your final message.
- `terms_zh`: two to five of his own terms that a reader would search for.
- `pages`: the printed pages **where this case is actually described**, as ranges with the volume. Check them against the page headers you saw. Do not include pages you did not read.
- `anchor_terms`: two or three short strings (two to six characters each), copied exactly from the cited pages, that are specific to this case. A script will check that each one occurs on the pages you cite, so copy them exactly as printed (traditional characters). Prefer nouns from the case itself (a place, a good, a name) over general terms.
- `source`: `own` if it is his observation or study; otherwise the name of the person whose work it is, as printed.
- `uncertain`: empty string normally. If you could not tell something from the text (a garbled passage, an unclear page boundary, a number in a flattened table), say what in a few words.

## Problem-type tags

`price-control`, `commons-open-access`, `rent-dissipation`, `contract-choice`, `sharecropping-tenancy`, `land`, `middlemen-agents`, `information-cost`, `measurement-enforcement`, `piece-rate-wages`, `firm-organisation`, `monopoly-licensing`, `patents-knowledge`, `pricing-arrangement`, `quality-fixed-charge`, `tax-vs-rent`, `externality-social-cost`, `public-goods`, `money-macro`, `government-regulation`, `institutional-change`, `competition-criteria`, `labour-market`, `method-testing`, `growth-wealth-accumulation`, `property-rights-delimitation`, `pareto-efficiency`, `custom-norms`, `price-discrimination`, `specialisation-trade`, `income-distribution`, `education-human-capital`

## Rules that matter

1. **Do not copy the book.** Every field except `name_zh`, `terms_zh` and `anchor_terms` is your paraphrase. No phrase of more than about ten Chinese characters taken from the text. The book is under copyright and this file may be read out to a user.
2. **Do not invent.** Record only what the pages say. Do not add what you know about the topic from elsewhere, and do not complete a case from memory of his other writings. A gap is better than a guess: use `"not stated"` or the `uncertain` field.
3. **The text is OCR.** A stray wrong character is possible, and tables and diagrams are flattened into running text. Do not report numbers from a table unless the sentence around them makes them clear; note it in `uncertain` if a number matters and you are not sure.
4. Write the file with the Write tool as UTF-8 JSON, valid and parseable. Nothing else in the file.

Your final message: the number of cases, the page range you read, any new tags you added, and anything in the chapter you could not read.
