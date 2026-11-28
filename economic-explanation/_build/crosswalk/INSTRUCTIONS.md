# Building the crosswalk: instructions for one batch of topics

You are building part of a finding aid that sets three private, copyrighted books side by side, topic by topic:

- **張五常《經濟解釋》(2017, five volumes)**, traditional characters, cited by volume and printed page.
- **Alchian & Allen, *Universal Economics* (ed. Jordan, Liberty Fund 2018)**, cited by anchor and page. Alchian was 張五常's teacher, so the two share a great deal; where they part is what a reader most needs to know.
- **李俊慧《經濟學講義》(2016)**, a course in 張五常's method, simplified characters, cited by paragraph anchor (`L25.S1.P07`).

A later reader (a columnist who writes on economics) uses the crosswalk to answer: on this topic, what does each book hold, where do 張五常 and Alchian & Allen agree, where do they differ, and which book should I open for what. The pair that matters is 張五常 and Alchian & Allen; 李俊慧 is a third column.

Your batch is a list of topic codes; `topics.json` (in this folder) gives each topic's description and the chapters and lectures most likely to treat it. They are a starting point: search beyond them.

## The tools

```
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" sections 租值消散      (張五常: sections by title and summary)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" toc 4.3 / read 4.3.2 / page 4 69 --span 2 / find 租值消散 --limit 15
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" glossary 租值消散      (his terms: defining page, English, gloss)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" toc L25 / para L25.S1.P07 --span 3 / find 租值消散 --book li16
py -3 "economic-explanation/_build/crosswalk/ue.py" toc 12            (Alchian & Allen: one chapter's sections)
py -3 "economic-explanation/_build/crosswalk/ue.py" summary 12         (a chapter summary: a finding aid, not the text)
py -3 "economic-explanation/_build/crosswalk/ue.py" find price ceiling --chapter 12
py -3 "economic-explanation/_build/crosswalk/ue.py" kb rent dissipation  (knowledge-base entries with anchors)
py -3 "economic-explanation/_build/crosswalk/ue.py" read ch12.s02      (the text of a section or paragraph anchor)
py -3 "economic-explanation/_build/crosswalk/ue.py" cite ch12.s02.p03
```

**Read before you write.** Summaries, glossary glosses, knowledge-base statements and search snippets are finding aids. Every claim you record must rest on pages or paragraphs you opened and read. Budget your reading: for each topic, read the core sections of each book in full and sample the rest; do not read whole chapters you do not need.

## For each topic

1. **Locate** the topic in each book: his main sections and pages, their main sections and anchors, 李俊慧's lectures.
2. **State each book's position** in two or three English sentences of your own: what it holds on this topic and how it frames it.
3. **Record key claims**: two to four per book, each a single sentence with its exact citations. These are the claims a reader would most want to cite.
4. **Agreements**: points where 張五常 and Alchian & Allen hold the same view, each with citations from both books.
5. **Differences**: points where they part, each with citations from both books and a `kind`:
   - `substance`: they reach different conclusions or one rejects a concept the other uses (for example, utility, externality);
   - `emphasis`: same view, but one develops a point the other only mentions;
   - `terminology`: the same idea under different names;
   - `method`: different ways of arguing (worked numbers, diagrams, cases, history).
   A difference must be a real contrast between what the two books say, not merely that one book is silent; if one book does not treat the topic, say so in its `position` and `coverage` instead.
6. **李俊慧**: how the course treats the topic (restates 張五常, extends him, departs from him, or draws on the standard textbook), with anchors, in `li`.
7. **Column use**: one or two sentences on which book to open for what (a citation to 張五常, a worked numerical example from Alchian & Allen, a step-by-step explanation from 李俊慧).

## The entry

Write a JSON list, one object per topic, in your batch's order:

```json
{
  "code": "DISSIPATION",
  "topic": "Rent dissipation, the commons, and price controls",
  "cheung": {
    "coverage": "main",
    "chapters": ["4.3", "4.4"],
    "main_pages": [{"vol": 4, "from": 69, "to": 109}],
    "position": "Two or three sentences in your own words.",
    "key_claims": [{"claim": "One sentence.", "pages": [{"vol": 4, "page": 71}]}]
  },
  "aa": {
    "coverage": "main",
    "chapters": [12],
    "main_sections": ["ch12.s01", "ch12.s02"],
    "position": "Two or three sentences.",
    "key_claims": [{"claim": "One sentence.", "anchors": ["ch12.s02.p03"]}]
  },
  "li": {
    "coverage": "main",
    "lectures": ["L25"],
    "position": "Two or three sentences, including how it relates to 張五常.",
    "key_claims": [{"claim": "One sentence.", "anchors": ["L25.S1.P07"]}]
  },
  "agreements": [{"point": "One or two sentences.", "cheung": [{"vol": 4, "page": 71}], "aa": ["ch12.s03.p02"]}],
  "differences": [{"point": "One or two sentences.", "kind": "substance", "cheung": [{"vol": 4, "page": 80}], "aa": ["ch03.s04.p01"]}],
  "column_use": "One or two sentences.",
  "glossary_terms": ["租值消散", "價格管制"],
  "status": "ok",
  "note": ""
}
```

Field rules:

- `coverage` for each book: `main` (a chapter or more), `partial` (a section or a few pages), `passing` (mentions only) or `none`. With `none`, leave the other fields of that book empty (`[]`, `""`) and set `li` to null if the second book does not treat it.
- 張五常 pages are **printed** page numbers with the volume, as the script's citation shows them. Alchian & Allen citations are anchors exactly as `ue.py` prints them (`ch12.s02.p03`); prefer paragraph anchors (ending in `.pNN`) for claims, section anchors for `main_sections`. 李俊慧 citations are paragraph anchors.
- `agreements`: two to four. `differences`: two to five, the most important first. Each needs at least one citation from each of the two books.
- `glossary_terms`: two to five headwords from 張五常's glossary (`cheung.py glossary TERM` must find them) that a reader of this topic should look up.
- `status`: `ok` or `uncertain` (say what in `note`).
- All prose in English, your own words. Keep 張五常's terms in traditional Chinese with a short English gloss on first use.

## Rules

- **No copying.** Paraphrase everything. A script rejects any run of 12 Chinese characters that occurs in either Chinese book and any run of 8 English words that occurs in Alchian & Allen.
- **Do not supply what the pages do not say.** You know a great deal about both authors; record only what these books say, at the places you cite. If you believe they differ on something but cannot find it in both texts, leave it out (or mention it in `note` as unconfirmed).
- **Do not overstate a difference.** 張五常 often states a disagreement with "the textbooks" in general; count it as a difference with Alchian & Allen only if Alchian & Allen actually take the view he rejects, at the place you cite.
- **Keep the authors apart.** Do not attribute 李俊慧's points to 張五常, or a point from one of Alchian & Allen's chapters to another chapter.
- **Do not quote** more than a few words of any book in your output or final message.

## When you are done

Write the list to the file named in your task (UTF-8 JSON), and write it early and update it as you go, topic by topic, so that work survives an interruption. Check it parses (`py -3 -c "import json;json.load(open(r'PATH',encoding='utf-8'))"`). Final message under 150 words: topics done, any marked uncertain, and what a checker should look at first.
