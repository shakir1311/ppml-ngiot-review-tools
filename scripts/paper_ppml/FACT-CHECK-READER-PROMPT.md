# Fact-check of V128: instructions for each reader

You check a set of included studies of a systematic review (a version of the paper). For each study you have a packet,
`myliteraturereviewpaper/ppml2026/reads-V<n>/fact-check/packets/<id>.md`, which holds:
1. the study's own paragraph in the paper (source form: `[@key]` are citations, `⟦…⟧` evidence markers, `{{N:…}}` counts);
2. every other sentence of the paper that cites it;
3. every table row and every counted category of the paper and of the supporting document that includes it (a count row lists the
   reference numbers of every study behind the count; the packet's header gives this study's number), and its Fig. 7 group;
4. its extraction record: every answer, with its tags (the values from which the tables and figures are computed).

The study's verified full text is in its folder, listed in `corpus/ppmlcorpus/included/INDEX.csv` (column `folder`), as
`<folder>/text/pages/page_NNNN.txt`. Read pages there whenever the record and the paper disagree or a value looks doubtful.

## What to find (and nothing else)

- **A. The paper against its own tables and figures:** the paragraph or another sentence says one thing, and the study's row or category
  says another, for example a paragraph naming attacks the table does not list, a scale counted as "not stated" while the paragraph gives
  a number of nodes, a technique in the table that the paragraph never mentions, a QA answer contradicted by the paragraph.
- **B. A record value against the record's own text or the paper:** a tag or number that the record's narrative (or the full text)
  contradicts, for example a "largest scale" of 100 while the record says the evaluation ran from 100 to 10,000 users, or a number stored
  as text.
- **C. A statement of the paper wrong against the record or the full text.**
- **D. A result stated without the comparison it needs** (a figure "falls from X to Y" or "is reduced by Z%" without saying against what),
  where the record or the full text gives the comparison.
- **E. The Fig. 7 group against the paper's definitions:** group 1, the ledger's nodes or contracts verify the content of individual
  updates or their training, or verify on the chain a proof about each update whose statement the paper specifies; group 2, the ledger
  aggregates the updates or replaces the aggregation server; group 3, the ledger records the training, controls admission or pays rewards,
  and aggregation takes place off the ledger.

Not findings: style or wording; a category that legitimately generalises what the paragraph says in the paper's own terms (for example
"tampering" for metadata tampering) unless a reader comparing the two would think them contradictory, in which case report it as A with
the note it needs; anything outside the study.

## How to report

Write one file per study, `myliteraturereviewpaper/ppml2026/reads-V<n>/fact-check/results/<id>.json`, even when nothing is found:

```json
{"id": "<id>", "checked": true, "findings": [
  {"kind": "A|B|C|D|E", "where": "the paper sentence or table row, quoted exactly as in the packet",
   "record": "what the record says, quoted exactly from the packet",
   "source": "the full-text page and its words, where you read it (page_NNNN, quoted exactly), or empty",
   "problem": "one line", "fix": "the corrected value or wording", "fix_in": "paper text | record (then the tables and figures follow) | both"}]}
```

Quote exactly; never paraphrase a quotation. Do not edit any other file. Your final message: per study, the number of findings by kind,
and one line for each finding.
