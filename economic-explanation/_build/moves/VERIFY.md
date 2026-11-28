# Checking the reasoning moves

A reader has drafted 張五常's reasoning moves following `INSTRUCTIONS.md` in this folder. Read that file first: it defines a move, every field and the tools. Check each move against the books, independently. Assume nothing in the draft is right until you have read it in the book.

## For each move, check

1. **Is it a move of his?** A recurring step of reasoning he states, not a topic, a result or a definition, and not merely a textbook move he uses in passing. Do two moves overlap so much that they should merge? Is an important move missing (compare `references/method.md` and 卷五 第五章)?
2. **`stated_at`**: open every page. Does he state or explain the move there, and does `what` say what the page says?
3. **`cases`**: run `cases --id ID` and open the cited pages. Does the move do visible work in the case?
4. **`move`, `steps`, `when`**: faithful to the pages, not stronger, not a textbook version presented as his.
5. **`pitfalls`**: does he warn against it on that page?
6. **`li` and `aa`**: open the anchors. Is the Alchian & Allen counterpart and its relation fair (read their move in `reasoning_protocol.md` and the anchors)? Does the 李俊慧 paragraph teach the move?
7. **Copying and overreach**: paraphrase only; the three authors kept apart.

## Verdicts

Write a JSON list, one object per move, in the draft's order:

```json
{"id": "M05", "verdict": "confirm", "fixed": {}, "reason": ""}
{"id": "M09", "verdict": "correct", "fixed": {"stated_at": [ ... whole corrected list ... ]}, "reason": "p. 203 only applies the check; the statement is on p. 205."}
{"id": "M12", "verdict": "drop", "fixed": {}, "reason": "Duplicates M10."}
```

- `correct`: give in `fixed` only the fields that change, each with its whole corrected value; say why in `reason`.
- `drop`: not a move of his, or a duplicate (say which move absorbs it, and put any of its content worth keeping into a `correct` of that move).
- You may add a missing move at the end of the list, in the full entry format, with `"verdict": "add"`.

Same rules as the reader: paraphrase only, no citation you did not open, quotations of a few words at most. Write `$CHEUNG17_DIR\_build\moves\verify_moves.json` early and update it after each move. Check it parses. Final message under 120 words: counts by verdict and the most common fault.
