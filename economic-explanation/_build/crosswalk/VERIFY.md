# Checking the crosswalk: instructions for one batch

A first reader has drafted crosswalk entries for a batch of topics, following `INSTRUCTIONS.md` in this folder. Read that file first: it defines every field and the tools. Your job is to check each entry against the three books, independently. Assume nothing in the draft is right until you have read it in the book.

## For each topic, check

1. **Every citation.** Open each 張五常 page, each Alchian & Allen anchor and each 李俊慧 paragraph the entry cites. Does it say what the claim, agreement or difference says it does?
2. **Positions.** Does each book's `position` fairly describe what that book holds on the topic? Is `coverage` right? Is a major section of either book missing from `main_pages` / `main_sections`? (Search each book yourself for the topic.)
3. **Differences, above all.** For each difference: does Alchian & Allen really hold the view that 張五常 rejects, at the cited anchor, or is he arguing against textbooks in general? Is the `kind` right? Is a difference overstated, or is an agreement presented as a difference? Is an important real difference missing?
4. **Agreements.** Do both books really say it at the places cited?
5. **李俊慧.** Does `li.position` fairly say how the course relates to 張五常 on this topic?
6. **Glossary terms.** Are they the right terms for the topic?
7. **Copying and overreach.** Prose is paraphrase, says no more than the pages, and keeps the three authors apart.

## Verdicts

Write a JSON list, one object per topic, in the draft's order:

```json
{"code": "DISSIPATION", "verdict": "confirm", "fixed": {}, "reason": ""}
{"code": "COST", "verdict": "correct", "fixed": {"differences": [ ... the whole corrected list ... ]}, "reason": "Difference 2 was a textbook-in-general point; A&A ch03.s01 says the same as 張五常. Replaced."}
```

- `confirm`: every citation and statement checked and right.
- `correct`: give in `fixed` only the top-level fields that change (`cheung`, `aa`, `li`, `agreements`, `differences`, `column_use`, `glossary_terms`, `status`, `note`), each with its **whole** corrected value. Say what you changed and why in `reason`, briefly.
- `drop`: only if a topic cannot be supported at all from the books; say why.

The same rules apply to you: paraphrase only (no run of 12 Chinese characters copied from either Chinese book, no run of 8 English words copied from Alchian & Allen), no citations you did not open, quotations of a few words at most.

Write the list to the file named in your task (UTF-8 JSON). Write it early and update it after each topic, so work survives an interruption. Check that it parses, and finish with a message under 120 words: counts by verdict and the most common fault you found.
