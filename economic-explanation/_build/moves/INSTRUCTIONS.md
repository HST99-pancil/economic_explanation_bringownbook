# Building the reasoning moves: instructions for the reader

You are writing a short file of the reasoning moves 張五常 repeats in 《經濟解釋》(2017, five volumes, traditional characters, cited by volume and printed page). It is modelled on the ten moves of Alchian & Allen's *Universal Economics* used by the `universal-economics` skill, and it will replace the skill's `references/method.md`, which a later Claude reads before analysing a real-world phenomenon "his way". The books are private and copyrighted.

A **move** is a step of reasoning he applies again and again across the book: a question he asks of every phenomenon, a substitution he makes, or a check he runs on an answer. It is not a topic (price control), not a result (rent rarely dissipates in full), and not a definition. A good move can be stated as an instruction to the analyst ("Restate the change as a change in a price or a cost, then apply the law of demand").

## What already exists, and how to use it

All are finding aids, written for this index and checked, but not his words. Use them to find pages; then read the pages.

- `~/.claude/skills/economic-explanation/references/method.md`: the current six-step procedure, with section pointers. Your moves must cover everything in it.
- `py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" glossary TERM` (his terms, defining pages), `crosswalk CODE` (24 topics beside Alchian & Allen; `crosswalk` alone lists them), `cases --type TYPE` / `cases TERM` / `cases --id 4.4-06` (801 worked cases with ids and pages), `sections TERM`, `toc 5.5`, `read 5.5.4`, `page 2 191 --span 2`, `find TERM --limit 15`, `find TERM --book li16`, `para L08.S2.P03 --span 2`.
- Alchian & Allen's ten moves: `<universal-economics skill folder>/reference/reasoning_protocol.md` (their names: scarcity->competition->allocation-rules, property-rights-shape-competition, marginal-analysis, cost-as-forgone-alternative, full-price-incl-nonmoney-costs, prices-as-outcomes-not-causes, profit-as-unanticipated-gain, substitution-at-the-margin, wealth-maximizing-postulate, hypothesis-testing-against-evidence). Their text: `py -3 "economic-explanation/_build/crosswalk/ue.py" read ch05.s01` / `find TERMS`.

His own summary of the whole method is 卷五 第五章 (5.5), and 卷一 第一章 and 第九章 (1.1, 1.9); start there, then 卷二 第八章 (2.8).

## The list

Write **12 to 15 moves**. A candidate list, to be tested against the book, merged, split, renamed or replaced as the pages require:

1. Explain only what happened: start from an observed fact.
2. Derive a testable implication; screen out tautology and the other untestable forms.
3. Name the observable change in constraints (局限條件) that drives the change in behaviour.
4. Treat self-interest and maximizing as an untestable postulate; never test or relax it to rescue an explanation.
5. Restate every change as a change in a price or cost and let the law of demand (the one behavioural law) do the work.
6. Quantity demanded is not observable: tie it to transactions by specifying test conditions, or work only with changes.
7. Cost is the highest-valued forgone option; past (historical) cost is not cost; cost follows from price.
8. Competition needs a criterion; when price is not the criterion, another one (queue, rank, force) takes its place and rent dissipates.
9. Use rent dissipation as a check: rent left at the margin that competition should have removed signals a wrong analysis.
10. Count transaction (institution) costs, 制度費用: "waste", "inefficiency" and "market failure" mean a constraint was left out; the Pareto condition is met once every constraint is included.
11. Replace unobservables (shirking, opportunism, intentions, game-theoretic stories) with an observable cost or contract term.
12. Read contracts and institutions as choices that reduce transaction costs under the given rights (choice of contract, the firm as a contract).
13. Ask who holds which rights (use, income, transfer) and how clearly they are delineated; rent versus tax.
14. Look for the pricing arrangement that recovers overhead (上頭成本): price discrimination, bundling, entry fees.

## The entry

Write a JSON list, one object per move:

```json
{
  "id": "M05",
  "name_zh": "以價格或成本的轉變來處理",
  "name_en": "Restate the change as a price or a cost",
  "move": "Two to four sentences in your own words: what the analyst does and why, in his terms.",
  "when": "One sentence: the kind of question or phenomenon this move is for.",
  "steps": ["Three to five short instructions or questions, in order, that apply the move."],
  "stated_at": [{"vol": 2, "page": 191, "what": "One sentence: what he says on this page about the move."}],
  "cases": [{"id": "4.4-06", "how": "One sentence: how this case uses the move."}],
  "li": [{"anchor": "L08.S1.P06", "what": "One sentence."}],
  "aa": {"counterpart": "one of the ten Alchian & Allen move names, or \"none\"", "relation": "One sentence: same move, narrower, wider, or rejected by him, and how.", "anchors": ["ch05.s01.p01"], "crosswalk": ["DEMAND"]},
  "pitfalls": [{"text": "A misuse he warns against, in one sentence.", "pages": [{"vol": 1, "page": 146}]}],
  "glossary_terms": ["需求定律"],
  "related": ["M03"],
  "status": "ok",
  "note": ""
}
```

Field rules:

- `stated_at`: two to four pages where he states or explains the move itself (not just uses it), each one you opened and read. Printed page numbers with the volume, as the script's citation shows them.
- `cases`: two to four case-bank ids whose cited pages you read, where the move does visible work. Prefer cases from different volumes and kinds.
- `li`: zero to three 李俊慧 paragraphs that teach the move; `[]` if none.
- `aa`: the closest of Alchian & Allen's ten moves, with one to three anchors you read, and the crosswalk codes where the comparison is made. If he rejects their move (for example, he drops utility), say so in `relation`.
- `pitfalls`: one to three misuses he himself warns against, each with a page.
- `glossary_terms`: two to five headwords that `cheung.py glossary` finds.
- `name_zh`: his own wording where he has a name for the move; otherwise a short descriptive phrase, and say so in `note`.
- All prose in English, your own words, keeping his terms in traditional Chinese with a short gloss on first use.

## Rules

- **Read before you write.** Every page, case and paragraph you cite you have opened. A move you cannot anchor to at least two pages where he states it does not go in.
- **His moves, not economics in general.** If a candidate is really a standard textbook move he merely uses, say so in `aa.relation`, and keep it only if he states it in his own way.
- **No copying.** Paraphrase. No run of 12 Chinese characters from either Chinese book; no run of 8 English words from Alchian & Allen.
- **Keep the authors apart**: 李俊慧's and Alchian & Allen's points are theirs, not his.
- **Do not quote** more than a few words anywhere in your output or final message.

## When you are done

Write the list to `$CHEUNG17_DIR\_build\moves\raw_moves.json`, early, and update it after each move so work survives an interruption. Check it parses. Final message under 150 words: the moves (ids and English names), which candidates you merged or dropped and why, and what a checker should look at first.
