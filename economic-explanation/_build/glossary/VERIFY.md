# Checking the glossary: instructions for one group

A first reader has drafted glossary entries for one group of terms from two private, copyrighted books, following `INSTRUCTIONS.md` in this folder. Read that file first: it defines every field. Your job is to check each entry against the books, independently. Assume nothing in the draft is right until you have seen it on the page.

Use the same query script (`cheung.py`: `find`, `page`, `para`, `toc`, `sections`). Open every page and paragraph the entry cites.

## For each entry, check

1. **The definition page.** Open each `cheung_def` page. Is the term (or its `anchor`) printed there, and does the page say what the term means (`defined`) or explain it fully (`explained`)? Then run `find TERM --limit 15` yourself and look at the earlier hits, especially in 卷一 and 卷二: is there an earlier or clearer place where he defines it? If so, correct the entry.
2. **The English.** If `english_printed` gives a page, is that English printed there beside the term? If it is null, is `english` a fair standard term?
3. **The gloss.** Does it say what the pages say, no more? Watch for: a textbook definition presented as his; a claim stronger than the page; a point that is 李俊慧's, not 張五常's; a gloss that copies or closely translates his sentences.
4. **`cheung_more`.** Does each place really restate or extend the term? Remove ones that only use the word.
5. **李俊慧.** Open `li.anchor`. Does the paragraph define or explain the idea, under the word given in `li.term`? Search the second book yourself (`find TERM --book li16`, and the mainland synonyms in `INSTRUCTIONS.md`): is there a better paragraph? If `li` is null, confirm the second book really does not treat the idea. Check `li_differs` against both books.
6. **`absent` and `uncertain` entries.** Search with other wordings before agreeing the term is absent.

## Verdicts

Write a JSON list, one object per entry, in the draft's order:

```json
{"term": "租值消散", "verdict": "confirm", "fixed": {}, "reason": ""}
{"term": "缺乏", "verdict": "correct", "fixed": {"cheung_def": [{"vol": 1, "page": 94}], "anchor": "缺乏"}, "reason": "Earlier definition in 1.3; the cited page only applies it."}
{"term": "準確", "verdict": "drop", "fixed": {}, "reason": "Not a term of his; used only in its everyday sense."}
```

- `confirm`: every field checked and right.
- `correct`: give in `fixed` only the fields that change, each with its full corrected value (a whole list, a whole `li` object). Say why in `reason`, briefly.
- `drop`: the entry should not be in the glossary (not his term, only everyday use, a duplicate of another entry). Say why.

Also, at the end of the list, you may add entries the reader missed among their group's chapters, in the full entry format of `INSTRUCTIONS.md`, with `"verdict": "add"` added to the object. Add only terms he explicitly defines.

The same rules apply to you: paraphrase only, no run of 12 Chinese characters copied from either book, no pages you did not open, quotations of a few words at most.

Write the list to the file named in your task (UTF-8 JSON), check that it parses, and finish with a message under 120 words: counts by verdict and the most common fault you found.
