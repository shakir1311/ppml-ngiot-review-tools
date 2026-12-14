# Record correction after a fact check: instructions for each reader

**Why this task exists.** On 15 October 2026 five fields of every design's extraction record were filled by keyword matching on the
notes (`scripts/paper_ppml/reframe_sheets.py`): the costs reported, where they were measured, the parties still trusted, the evaluation
environment and the largest scale. A mention of a word anywhere (in related work, a baseline, a requirement or future work) set a tag.
The fact check of V128 (14 December 2026) (`reads-V<n>/fact-check/results/<id>.json`) found many of these tags wrong. You re-extract the five fields of each
assigned design from the paper itself, and settle the other findings of the fact check for that design.

## Where things are

- The record: `search-ppml/evidence/sheets/<id>.json` (answers P1 to P5; each answer has `answer` (text), `values` (tags), `evidence`).
- The fact-check packet and findings: `myliteraturereviewpaper/ppml2026/reads-V<n>/fact-check/packets/<id>.md` and `results/<id>.json`.
- The paper's verified text: its folder in `corpus/ppmlcorpus/included/INDEX.csv` (column `folder`), pages `<folder>/text/pages/page_NNNN.txt`.
  Read the sections you need (system and threat model, evaluation, experiments, tables of results), and more where they do not settle a
  value. Never rely on the notes or the record's text alone for a value.

## The five fields, and what counts

Each value must be about **the proposed design in this paper**: never a baseline, related work, a requirement or target, an assumption
of a scalability estimate, or future work.

- `costs_reported` (list; any of computation-time, latency, throughput, storage, communication, gas, energy, or none): a cost counts only
  where the paper reports a measured or computed value of it for the proposed design (a number in the text, a table or a plotted figure).
  Memory used by a device counts as storage. Constraint counts of a circuit are not a cost unless the paper reports time or memory.
- `cost_where` (one of device-class, server-workstation, simulation, not-stated): where those costs were measured. device-class = boards
  and devices of the kind deployed in the IoT (e.g. Raspberry Pi, Jetson, smartphones); server-workstation = a named or stated server,
  PC, workstation or cloud virtual machine; simulation = a simulator or simulated nodes with no machine named; not-stated otherwise; if no
  cost is reported, not-stated.
- `trusted` (list; any of none, trusted-authority-key-centre, certificate-authority, server-aggregator, non-colluding-servers, enclave-TEE,
  committee-honest-majority, trusted-setup, other, not-stated): the parties that the proposed design itself assumes trusted or honest in
  its system or threat model. `none` only where the paper states that no party need be trusted and its model assumes none; `not-stated`
  where the paper states no trust assumption. An enclave counts only if the design itself uses one.
- `environment` (list; any of real-devices, emulation, simulation, server-experiment, none, not-stated): where the design was evaluated.
  real-devices = physical IoT devices or a hardware test bed; emulation = an emulated network or devices; simulation = a network or system
  simulator, or simulated participants; server-experiment = experiments on data sets on servers, PCs or cloud machines; none = no
  experiment.
- `scale` (an integer, or the text "not stated"): the largest number of clients, nodes, users, devices or participants in the paper's own
  evaluation of the design (training, cost or attack experiments), as a number.

## Also settle

Every finding in `reads-V<n>/fact-check/results/<id>.json`: decide whether the record, the paper's paragraph, or neither is wrong, from
the full text. For a record tag (any field, e.g. `mechanisms`, `hidden_from`, `on_chain`, `personal_data_on_chain`, `erasure`, `claimed`,
`tested`, `checked`), give the corrected value with its quotation; for the paper's text, give the problem and the corrected wording.

## Output

Write `myliteraturereviewpaper/ppml2026/reads-V<n>/record-fix/results/<id>.json`:

```json
{"id": "<id>",
 "fields": {"costs_reported": {"value": [...], "quotes": [{"page": 7, "quote": "exact words from page_0007.txt"}], "note": "one line"},
            "cost_where": {...}, "trusted": {...}, "environment": {...}, "scale": {...}},
 "other_tags": [{"answer": "P2", "field": "mechanisms", "old": [...], "new": [...], "quotes": [...], "note": "..."}],
 "narrative": [{"answer": "P1", "old": "the exact clause of the record's answer text that states a wrong value", "new": "its corrected clause"}],
 "paper_text": [{"where": "the paper sentence, quoted exactly from the packet", "problem": "one line", "fix": "the corrected wording"}],
 "findings_settled": [{"finding": "one line naming the fact-check finding", "decision": "record wrong | paper wrong | both | neither", "how": "one line"}]}
```

Quotations: copy the exact words from the page file (a short passage, 5 to 40 words; line breaks may be written as spaces). A script
looks for every quotation on its page and rejects the result if one is missing. Give at least one quotation for every field value that
is not `none`, `not-stated` or "not stated"; for those, say in `note` what you searched. `narrative.old` must be copied exactly from the
record's answer text, so that a script can replace it. Touch no other file. Your final message: per design, the fields you changed (old →
new) and the other decisions, one line each.
