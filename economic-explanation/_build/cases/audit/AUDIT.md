# Auditing a sample of the finished case bank

The case bank of 張五常《經濟解釋》(2017), a private copyrighted book, is finished: 806 entries, each a paraphrase of one worked case with the pages it cites. Each entry was written by one reader and checked by a second. You are the audit: a third, independent read of a random sample, to measure how many faults are still in the bank. Assume nothing in an entry is right until you have seen it on the page. An honest count matters more than a clean one: do not pass an entry because two readers already did, and do not invent faults to look thorough.

Entries marked `"checked": false` were added by a second reader and have never been checked by anyone. Give those the same full check.

## How

Your sample is a JSON list of entries. The rules the entries were written under are in `..\INSTRUCTIONS.md` (read it first; the field rules and "Rules that matter" sections are what you are checking against).

Open the cited pages with:

```
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" page 4 70 --span 3      (volume, printed page)
```

Read every cited page of every entry in full, plus the page before and after when you need them to judge where the case begins and ends. For each entry check every field:

- **pages**: is the case on these pages? Is the range complete for this chapter, and free of pages that are not about the case?
- **phenomenon, constraint, conclusion**: does the page say this? Look hardest for the faults found before:
  1. a detail the page does not give (a country or place, a date, a figure, a constraint, a motive, a legal provision, a reason linking two facts);
  2. an act, view or proof credited to the wrong person;
  3. a conclusion stated more strongly than the page (a hedge dropped, "often" turned into "always", a question turned into a claim), or reasoning the page does not draw, or a reason borrowed from a neighbouring case;
  4. a number, name or date that differs from the page.
  "not stated" is right when the page is silent.
- **place_time, source, kind**: as printed? Does `source` credit the right person?
- **is it a case at all?** A definition, a theorem, a general claim with no situation attached, or a stylised example that only illustrates a definition is not a case.
- **anchor_terms**: do they occur on the cited pages?
- **copying**: any phrase of more than about ten Chinese characters lifted from the book.

A page the index marks `FLAGGED` can be compared with its scan image under `$CHEUNG17_CACHE/img/` (file `pNNNN.png` by pdf page number, which the page header prints).

## What to write

One JSON file, valid and parseable, written with the Write tool: a list with one object per entry in your sample, in the same order.

```json
{
  "id": "4.3-17",
  "verdict": "clean",
  "faults": [],
  "fixed": {}
}
```

- `verdict`:
  - `clean`: every field matches the pages.
  - `minor`: something is loose but a user relying on the entry would not be misled about what the book says (a page range one page off, a tag that fits poorly, a slightly loose word, a missing nuance that changes nothing).
  - `substantive`: a user relying on the entry would be misled: a fact, name, number or date that is wrong or not on the page; a view credited to the wrong person; a conclusion reversed or clearly overstated; pages that do not contain the case; or an entry that is not a case.
- `faults`: one object per fault: `{"field": "conclusion", "kind": "supplied detail | wrong person | overstated | wrong number or name | wrong pages | not a case | copying | other", "note": "what the entry says, what the page says, and the page number"}`. Empty for `clean`.
- `fixed`: for `minor` and `substantive`, the corrected fields, each as a full replacement value (same format as the entry). To recommend removing an entry that is not a case, put `{"drop": true}`. Fix what is wrong; do not restyle what is right. Keep the paraphrase rule: your own English words, his terms in traditional Chinese, nothing pasted from the book.

Judge strictly but fairly: a compression that keeps the sense is not a fault. If you cannot tell from the page, say so in a fault of kind `other` and give the verdict you can defend.

Your final message: how many entries were clean, minor and substantive; the substantive faults, each in one line with the entry id; and anything you could not check.
