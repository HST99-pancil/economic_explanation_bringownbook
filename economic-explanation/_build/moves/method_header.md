# His method as reasoning moves

Use this for analysis requests ("explain this his way", 用張五常的方法分析). It is generated from `cheung17_moves.json` by `_build\moves\build_moves.py`; do not edit it by hand. `cheung.py moves` lists the moves and `moves M05` shows one.

Each move below is a step of reasoning 張五常 repeats across 《經濟解釋》: what the analyst does, the pages where he states it, case-bank cases where it does visible work, the misuses he warns against, and its nearest counterpart among Alchian & Allen's ten moves (the `universal-economics` skill). The moves were drafted by one reader and checked against the pages by a second. They tell you where to read: open the pages before you cite them.

## The procedure

An analysis follows the answer shape in SKILL.md. The moves fit it like this:

| Step of the answer | Moves |
|---|---|
| 現象: state the phenomenon as a fact, with its source | M01 |
| 最接近的案例: find his closest case (`cases --type`, then `cases TERM`) | M01, and the moves the case uses |
| 局限的轉變: name the observable constraint that changed, and restate it as a price or cost | M03, M05, M07, M13 |
| 含意: derive what must then be observed | M05, M06, M08 |
| 推翻的條件: state what would refute it | M02 |
| His checks on the result, before you write | M04, M09, M10, M11 |
| Contracts, firms, rights and pricing arrangements | M08, M12, M13, M14 |

Run the checks (M04, M09, M10, M11) on every analysis: they catch the mistakes he most often finds in other economists' work, namely an explanation that leans on motives or exempts someone from self-interest, rent left undissipated, "waste" that is really an omitted cost, and an explanation resting on something nobody can observe.

## What the method will not do

It gives no numbers and no forecast of magnitude. It rejects several tools the user's readers may expect, among them utility analysis, externality as a concept and most macroeconomics. Say so when it bears on the answer, and offer `universal-economics` for a second view; `cheung.py crosswalk TERM` shows where he and Alchian & Allen actually differ on the topic, which is less often than his attacks on "the textbooks" suggest.

## The moves
