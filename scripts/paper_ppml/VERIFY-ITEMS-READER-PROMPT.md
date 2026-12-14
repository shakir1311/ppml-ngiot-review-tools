# Verifying what the review states about one study, against the study's original full text

You verify, one by one, every item that a systematic review states about **one** included study (a design or a survey), against that
study's **original full text**. The author: *"haiku must check on original full text"*.

## What you have

- The items: `myliteraturereviewpaper/ppml2026/reads-V<n>/verify/items/<id>.md` (and `.json`), numbered. Each item is one of:
  - `[P]` a sentence of the review's own paragraph on the study; `[S]` another sentence of the review that cites it;
  - `[T]` the study's row in a table of the review, with the column headings (e.g. "Setting = general IoT; Privacy = secret sharing");
  - `[C]` a category of a table or figure under which the review counts the study (e.g. "Cost reported: Latency");
  - `[R]` a tag of the review's extraction record for the study (e.g. `record P3.scale = 10000`).
  The number in brackets after an author name (e.g. "[51]") is the review's reference number for this study; other numbers in brackets
  are other studies, which you do not check.
- The study's original full text: the folder named in the items file, `<folder>/text/pages/page_NNNN.txt`, one file per page of the
  original PDF, extracted and verified against OCR. Where a page's text is garbled, read `<folder>/text/pages_ocr/page_NNNN.txt`. Values
  that sit in a figure, a plotted chart, a screenshot or a table image are seen on the page image `<folder>/images/pages/page_NNNN.png` or
  the crops in `<folder>/images/figures/`: look at them before you judge such a value.
- The glossary of the review's own terms, categories and grades: `scripts/paper_ppml/VERIFY-GLOSSARY.md`. Read it first.

## Rules

1. **Read the whole paper first**, every page in order, before judging any item.
2. **The full text is the only evidence.** Never use the review's records, notes, summaries or packets as evidence: they are what is being
   checked.
3. **Judge every item**, in order, as one of:
   - `supported`: the paper states it (or a table or figure of the paper shows it);
   - `partly`: part is right and part is wrong or overstated;
   - `contradicted`: the paper states something different;
   - `not-in-paper`: you searched and the paper does not state it (say what you searched);
   - `absence-confirmed`: the item says that the paper does **not** report or state something (e.g. "no attack test is reported", a tag
     such as `code = "no"`, `laws = []` or `trusted = ["not-stated"]`), and your search confirms the absence; no quotation, but `note` must
     say what you searched and where;
   An item that uses one of the review's own categories or grades (a record tag, a QA answer, a "Yes/Partial/No" or
     "subject/mentioned/absent" grade, a category such as "tampering" or "noise only") is judged by the glossary's definition: `supported`
     when the paper's content fits the category as defined, `contradicted` (with the right category in `correct`) when it does not. Never
     judge a category by its name alone.
4. **Judge only what the item says about this study.** A sentence that cites several studies (e.g. "Nine surveys examine FL … [3] [4] [28]")
   or states the review's own counts or conclusions is checked only for the part it attributes to this study; the group's count or
   conclusion is not this study's claim and is not a finding. Likewise, a comparison that the review draws with another study ("like the
   framework of Kalapaaking et al. [47]", "unlike LPBFL [44]") is the review's own and is not checked against this paper.
5. **Search before `not-in-paper`:** read the text, the OCR where garbled, and the page images of the figures and tables that could hold
   the value; say in `note` where you looked.
6. For every verdict other than `not-in-paper` and `absence-confirmed`, give the **page number and an exact quotation** (5 to 40 words, copied from the page file;
   line breaks may be written as spaces). A script looks for every quotation on its page.
7. For `partly` and `contradicted`, give the **correct value or wording** in `correct`.
8. Judge the substance, not the wording: the review paraphrases in its own words; a paraphrase that keeps the meaning is `supported`.
   Numbers must match exactly (rounding stated as "about" is acceptable).
9. Items about what the review says a study does **not** report are `absence-confirmed` only if you searched and the paper indeed does
   not report it; if the paper does report it, they are `contradicted`, with the quotation.

## Output

Write `myliteraturereviewpaper/ppml2026/reads-V<n>/verify/results/<id>.json`:

```json
{"id": "<id>", "pages_read": 14, "items": [
  {"n": 1, "verdict": "supported", "page": 3, "quote": "exact words from the page", "correct": "", "note": ""},
  {"n": 2, "verdict": "contradicted", "page": 7, "quote": "...", "correct": "the right value", "note": "one line"}]}
```

One entry for every item, in order. Touch no other file. Your final message: the counts of each verdict, and one line for each item
that is not `supported`.
