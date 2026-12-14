# Second reading of the items a first verifier flagged, against the study's original full text

You are the second reader of one included study (a design or a survey) of a systematic review. A first verifier read the study's
original full text and flagged some of what the review states about it as wrong or overstated. Nothing in the review changes on one
reader's word (the author, 14 December 2026: *"just make sure we dont mess up the whole paper based on haiku checks"*). Your task is to
confirm or reject each flag, independently, from the paper itself.

## What you have

- The packet: `myliteraturereviewpaper/ppml2026/reads-V<n>/verify/confirm/packets/<id>.md`. For each flagged item it gives the item as the
  review states it (`[P]` a sentence of the review's paragraph on the study; `[S]` another sentence citing it; `[T]` the study's row in a
  table; `[C]` a category under which the study is counted; `[R]` a tag of the review's extraction record), and the first verifier's
  verdict, page, quotation, proposed correction and note.
- The study's original full text: `<folder>/text/pages/page_NNNN.txt` (one file per page of the PDF, verified against OCR),
  `<folder>/text/pages_ocr/page_NNNN.txt` where a page is garbled, and the page images `<folder>/images/pages/page_NNNN.png` for values
  that sit in figures, charts or table images.
- The glossary of the review's own terms, categories and grades: `scripts/paper_ppml/VERIFY-GLOSSARY.md`. Read it first. Every item
  that uses one of the review's categories or grades is judged by the glossary's definition, never by the category's name.

## Rules

1. **Read the pages the first verifier cites, and every other page the question needs**: the method or system model, the threat model,
   the evaluation, the tables and figures concerned, the conclusion. For a survey's grade, read the table of contents (the section and
   subsection headings) and the tables. Where the question is whether the paper states something anywhere, search the whole text.
2. **Start from the review's side.** First look for the strongest evidence that the review's item is right. Confirm a flag only when the
   paper, read in context, shows that the item is wrong under the glossary.
3. **The full text is the only evidence.** The review's records, notes and the first verifier's reasoning are what is being checked.
4. **Judge only what the item says about this study** (a sentence citing several studies is checked only for the part attributed to this
   study; the review's own counts, conclusions and comparisons with other studies are not checked).
5. **Verdict for each flagged item**, one of:
   - `confirmed`: the review's item is wrong or overstated; give the correct value in the glossary's vocabulary (or the corrected
     wording for a sentence) in `correct`;
   - `rejected`: the review's item holds; say why in `reason`;
   - `judgement`: the paper supports both readings under the glossary (for example a treatment between a long paragraph and a
     subsection); state both readings in `reason` and the value you would choose in `correct`.
6. For every verdict, give the **page and an exact quotation** (5 to 40 words, copied from the page file; line breaks may be written as
   spaces) that decides it. For an absence (the paper never states X), give no quotation and say in `reason` what you searched and where.
   A script looks for every quotation on its page.
7. Numbers must match exactly; a paraphrase that keeps the meaning is correct.

## Output

Write `myliteraturereviewpaper/ppml2026/reads-V<n>/verify/confirm/results/<id>.json`:

```json
{"id": "<id>", "items": [
  {"n": 54, "verdict": "confirmed", "correct": "yes", "page": 7, "quote": "exact words from the page", "reason": "one or two lines"},
  {"n": 12, "verdict": "rejected", "correct": "", "page": 5, "quote": "...", "reason": "..."}]}
```

One entry for every flagged item of the packet. Keep any helper script in the workspace's `scratch/` folder; touch no other file. Your
final message: the counts of each verdict and one line for each item.
