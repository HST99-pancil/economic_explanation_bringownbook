# Writing section summaries for 李俊慧《經濟學講義》

The book is 李俊慧《經濟學講義：顛覆傳統經濟學26講》(第二版, 中信出版社 2016), a private copyrighted book now in a paragraph index. Each section needs a short summary: a finding aid that tells a reader what the section covers and where to look, written for a skill that also indexes 張五常《經濟解釋》. You will write the summaries for a range of lectures.

## How to read

```
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" toc L08          (the sections of a lecture, with ids)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" read L08.S2       (every paragraph of a section)
```

A lecture's opening paragraphs, before its 第一節, are their own section with an id like `L08`. A preface is `F01` or `F02`. Read every section in your range in full before writing its summary.

## The summary

- Traditional Chinese, two or three sentences, 60 to 150 characters. Start with what the section argues or explains: `本節說明…`, `作者指出…`, or the point itself.
- Name the concepts in his own terms, converted to traditional characters (需求定律, 租值消散, 交易費用, 信息費用 as he writes it). Name the examples or cases he uses (a market, an episode, a study, a person), because a reader searches for those.
- Say where he follows or departs from 張五常 only where the section itself says so.
- A section that is mostly a 閱讀材料 he quotes, exercises (思考題) or a reading list: say what the material is and what point he draws from it.
- Your own words. Never copy a phrase of more than about ten characters from the text: the book is copyrighted, and the summaries may be shown to a user.
- Record only what the section says. No background from your own knowledge.

## What to write

One JSON file, an object from section id to summary, valid and parseable, written with the Write tool:

```json
{"L08": "…", "L08.S1": "…", "L08.S2": "…"}
```

Give every section in your range an entry, the openings (`L08`) included. Your final message: the number of sections written, the lectures covered, and any section you found hard to summarise and why.
