# Building the glossary: instructions for one group of terms

You are building part of a finding aid for two private, copyrighted books:

- 張五常《經濟解釋》(2017, five volumes), printed in traditional characters, cited by volume and printed page.
- 李俊慧《經濟學講義：顛覆傳統經濟學26講》(2016), a course in 張五常's method, printed in simplified characters, cited by paragraph anchor (`L25.S1.P03` = lecture 25, section 1, paragraph 3).

The aid is a Chinese–English glossary of 張五常's terms. For each term it gives the place where he says what the term means, the English he prints for it, a short gloss in our own words, and the paragraph where 李俊慧 explains the same idea. A later reader uses it to cite a definition, to write about the idea in English, and to search the second book under the right word.

You have one group of terms (in `groups.json`, given in your task). The group lists the chapters most likely to hold them, but a term is often defined earlier in the book than where it is used most: search the whole book.

## The query script

```
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" find 租值消散 --limit 15        (pages with the term, most hits first)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" find 租值消散 --chapter 4.3
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" sections 租值消散            (sections whose title or summary has it)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" page 4 69 --span 1          (read whole pages)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" find 租值消散 --book li16     (李俊慧; traditional or simplified input both match)
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" para L25.S1.P03 --span 2
py -3 "~/.claude/skills/economic-explanation/scripts/cheung.py" toc L25
```

`find` shows only a short context. **Open every page and paragraph you cite and read it.** A `find` hit is not evidence of a definition.

## For each term

1. **Find his wording.** The list gives a likely form. If the book prints it differently (租值的消散, 局限條件 / 侷限條件), use the form he uses most for `term` and list the others in `variants`. If he does not use the term or any close form anywhere, set `status: "absent"` and say in `note` what he says instead, if anything.
2. **Find where he says what it means.** Search, then read the candidate pages. Choose the page (or two adjacent pages) where he defines the term or, if he never defines it in so many words, where he explains it most fully. Set `def_kind` to `defined` or `explained`. Prefer the earliest such place; if a later volume restates it more fully or changes it, give that page in `cheung_more` and say so in `note`.
3. **Record the English.** If he prints an English term in brackets beside the Chinese, copy it exactly and give the page in `english_printed`. Otherwise write the usual English economics term (or a plain translation if there is none) and set `english_printed` to null.
4. **Write the gloss.** One or two English sentences, at most 45 words, in your own words: what the term means *in his usage*, including any way it departs from the standard textbook sense. Do not copy his sentences or translate them line by line. Keep other technical terms in Chinese with a short English gloss.
5. **Find 李俊慧's paragraph.** Search the second book (try the simplified form and mainland synonyms: 信息費用 for 訊息費用, 租值耗散 for 租值消散, 稀缺 for 缺乏, 價格歧視 for 價格分歧, 交易成本 for 交易費用, 委託代理 for 代辦). Read the paragraphs. Give the anchor of the paragraph where 李俊慧 defines or most fully explains it, the word as printed there (simplified), and up to three further anchors. If the second book does not treat the idea, set `li` to null.
6. **Note real differences.** If 李俊慧's usage or emphasis differs from 張五常's on this term in a way a reader should know, say how in `li_differs` (one sentence). Otherwise leave it empty. Different wording alone is not a difference in usage; it goes in `li.term`.

You may add up to five terms that he explicitly defines in your group's chapters and that are not on any group's list in `groups.json`. Mark them `"added": true`.

## The entry

Write a JSON list, one entry per term, in the order of your list:

```json
{
  "term": "租值消散",
  "variants": ["租值的消散"],
  "english": "dissipation of rent",
  "english_printed": {"vol": 4, "page": 69},
  "gloss": "The loss of the income a resource could yield when rights to it are not exclusive, as users compete by means that use up the value; he treats it as a cost of the institution rather than an externality.",
  "def_kind": "defined",
  "cheung_def": [{"vol": 4, "page": 69}],
  "cheung_more": [{"vol": 2, "page": 203}],
  "anchor": "租值消散",
  "li": {"term": "租值消散", "anchor": "L25.S1.P02", "def_kind": "explained", "more": ["L25.S2.P01"]},
  "li_differs": "",
  "related": ["租值", "產權", "公海"],
  "status": "ok",
  "note": "",
  "added": false
}
```

Field rules:

- Pages are **printed** page numbers with the volume, exactly as the script's citation shows them (`張五常 2017, 卷四, p. 69` → `{"vol": 4, "page": 69}`). Never give a pdf number, and never a page you did not open.
- `anchor`: a short string (2 to 8 characters) copied exactly from the `cheung_def` page, normally the term itself as printed there. A script will check that it occurs on that page.
- `cheung_more`: at most four further places, each one you read, where the term is restated, extended or applied in a way that adds to its meaning. Not every page that uses the word.
- `related`: two to four other terms from any group's list (or your additions) that a reader of this entry should also look up.
- `status`: `ok`, `absent`, or `uncertain` (say what in `note`: an OCR-garbled page, two candidate definitions that disagree, and so on).
- English fields in English. Chinese terms in traditional characters, except `li.term`, which is as printed (simplified).

## Rules

- **No copying.** Glosses and notes are paraphrase. A script rejects any run of 12 Chinese characters that also occurs in either book, and a reviewer will compare your English against the pages.
- **Do not supply what the page does not say.** If he does not say what a term means, say so (`def_kind: "explained"`, and a `note`), rather than filling in the textbook definition as his.
- **Keep the authors apart.** 李俊慧 restates 張五常 but adds examples and some views of their own. Do not attribute a 李俊慧 point to 張五常.
- **Do not quote** more than a few words of either book anywhere in your output or your final message.

## When you are done

Write the list to the file named in your task (UTF-8 JSON) and check it parses (`py -3 -c "import json;json.load(open(r'PATH',encoding='utf-8'))"`). Your final message: the number of entries by status, any terms you added, and anything a checker should look at first. Keep it under 150 words.
