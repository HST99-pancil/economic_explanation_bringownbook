# Checking a chapter's case list against the book

Another reader has listed the worked cases in one chapter of 張五常《經濟解釋》(2017), a private copyrighted book, following `INSTRUCTIONS.md` in this folder. Read that file first so you know what an entry should be. Your job is to check each entry against the pages it cites. You are the control on the first reader: assume nothing they wrote is right until you have seen it on the page.

## How

Open the pages with:

```
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" page 4 70 --span 3      (volume, printed page)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" read 4.3.2
```

Read the whole chapter section by section (`toc` gives the section ids), with the case list beside you. For every entry, find the case on its cited pages and check each field:

- **pages**: is the case really described on these pages, and is the range complete for this chapter? A range that is too wide or too narrow is a fault. Never add an unnumbered page (an epigraph, a part title, a blank), even where it repeats the case: only numbered pages are cited.
- **phenomenon, constraint, conclusion**: does the page say this? Watch for three faults in particular: a constraint or conclusion the reader supplied from general knowledge where the text says nothing; a conclusion that belongs to a different case nearby; a statement that reverses or overstates what he says. "not stated" is correct when the text is silent.
- **place_time, source, kind**: as printed? A case from another economist must name them in `source`.
- **numbers and names**: check each against the page.
- **anchor_terms**: do they occur exactly on the cited pages?
- **copying**: any phrase lifted from the book (more than about ten Chinese characters) must be rewritten.

Then look for cases the list missed.

## What to write

One JSON file, valid and parseable, written with the Write tool:

```json
{
  "entries": [
    {"index": 0, "verdict": "ok", "reason": ""},
    {"index": 1, "verdict": "fix", "reason": "conclusion belongs to the next case; pages one short",
     "fixed": {"conclusion": "…", "pages": [{"vol": 4, "from": 74, "to": 77}]}},
    {"index": 2, "verdict": "drop", "reason": "a passing mention in one clause, not used as a case"}
  ],
  "missed": [
    { a complete entry in the INSTRUCTIONS.md format }
  ]
}
```

- `index` is the entry's position in the list, starting at 0. Give a verdict for **every** entry.
- `fix`: put only the corrected fields in `fixed`, each as a full replacement value. Fix what is wrong; do not restyle what is right.
- `drop`: only when it is not a case, duplicates another entry, or cannot be found on the pages.
- `missed`: full entries, held to the same rules (paraphrase, exact anchor terms, pages you read).

The same rules bind you as the first reader: paraphrase, never paste; record only what the pages say; when the text is unclear, say so in `uncertain` and do not guess.

Your final message: how many entries were ok, fixed and dropped, how many you added, and the two or three most serious faults you found, each in a line.
