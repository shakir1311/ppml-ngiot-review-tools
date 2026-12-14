#!/usr/bin/env python3
"""Applies the record corrections settled by the readers of a version's fact check (myliteraturereviewpaper/ppml2026/reads-V<n>/record-fix/
results/<id>.json) to the extraction records, only where every value is allowed and every quotation is found on its page.

Why it exists (the author, 14 December 2026: "correct facts and figures is the core part of any SLR"): on 15 October 2026 the costs
reported, the place of measurement, the parties still trusted, the evaluation environment and the largest scale were filled by keyword
matching on the notes (reframe_sheets.py) and never checked against the papers; the fact check of V128 found many of them wrong. Readers
re-extracted them from the papers' verified text with quotations; this script applies their values:
- `fields`: the five fields, set in whichever answer of the record holds them; each value other than none / not-stated / "not stated"
  must carry a quotation found on its page, and the quotations are added to that answer's evidence with the field they support;
- `other_tags`: any other tag the readers corrected (old must match the record; the same quotation rule; since V129 an absence, such as
  no law named or a point the paper does not state, may instead carry `search_note`, the search that settled it, as the verifiers' do);
- `narrative`: an exact clause of an answer's text replaced by its corrected clause (old must occur exactly once).
Before a record changes, it is copied to notes-verifier/history/<id>/SHEET-before-fact-check-<stamp>.json; every change is logged in
search-ppml/evidence/SHEET-CORRECTIONS-<date>.json. Anything rejected is listed and left unchanged. `paper_text` and `findings_settled`
are reported for the text of the paper, which this script does not touch.

Usage: python3 scripts/paper_ppml/apply_record_fixes.py <version> [--write]
"""
import csv, datetime, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import check_sheets as CS            # noqa: E402  (norm, found, folder_of: the quotation rule of the records)

SHEETS = ROOT / 'search-ppml' / 'evidence' / 'sheets'
HIST = ROOT / 'notes-verifier' / 'history'
ALLOWED = {
    'costs_reported': {'computation-time', 'latency', 'throughput', 'storage', 'communication', 'gas', 'energy', 'none'},
    'cost_where': {'device-class', 'server-workstation', 'simulation', 'not-stated'},
    'trusted': {'none', 'trusted-authority-key-centre', 'certificate-authority', 'server-aggregator', 'non-colluding-servers', 'enclave-TEE',
                'committee-honest-majority', 'trusted-setup', 'other', 'not-stated'},
    'environment': {'real-devices', 'emulation', 'simulation', 'server-experiment', 'none', 'not-stated'},
}
EMPTY = {'none', 'not-stated', 'not stated'}
INCLUDED = {r['corpus_id']: ROOT / r['folder'] for r in csv.DictReader(open(ROOT / 'corpus' / 'ppmlcorpus' / 'included' / 'INDEX.csv', encoding='utf-8'))}


def page_text(cid, page):
    out = ''
    for folder in (CS.folder_of(cid), INCLUDED.get(cid)):
        if folder:
            for sub in ('pages', 'pages_ocr'):                       # the pipeline's OCR of the page where the text layer is garbled
                f = pathlib.Path(folder) / 'text' / sub / f'page_{int(page):04d}.txt'
                if f.exists():
                    out += '\n' + f.read_text(encoding='utf-8')
    return out


def quotes_ok(cid, quotes):
    bad = [q for q in quotes if not CS.found(str(q.get('quote', '')), page_text(cid, q.get('page', 0)))]
    return not bad, bad


def holder(sheet, field):
    """the answer that holds a field (the answers were merged on 15 October 2026; a field lives in one answer)"""
    for key, a in sheet['answers'].items():
        if field in (a.get('values') or {}):
            return key
    return None


def main(version, write):
    res_dir = ROOT / 'myliteraturereviewpaper' / 'ppml2026' / f'reads-V{version}' / 'record-fix' / 'results'
    stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    log_path = ROOT / 'search-ppml' / 'evidence' / f'SHEET-CORRECTIONS-{datetime.date.today().isoformat()}.json'
    log = json.loads(log_path.read_text(encoding='utf-8')) if log_path.exists() else []
    applied, rejected, text_items = [], [], []
    for f in sorted(res_dir.glob('*.json')):
        r = json.loads(f.read_text(encoding='utf-8'))
        cid = r['id']
        sheet = json.loads((SHEETS / f'{cid}.json').read_text(encoding='utf-8'))
        before = json.dumps(sheet, ensure_ascii=False)
        changes = []
        for field, spec in (r.get('fields') or {}).items():
            val = spec.get('value')
            if field == 'scale':
                if isinstance(val, str) and val.strip().isdigit():
                    val = int(val.strip())
                if not (isinstance(val, int) or val == 'not stated'):
                    rejected.append((cid, field, f'scale must be an integer or "not stated": {val!r}')); continue
            else:
                vals = val if isinstance(val, list) else [val]
                if field not in ALLOWED or any(v not in ALLOWED[field] and not (isinstance(v, str) and v.startswith('other: ')) for v in vals):
                    rejected.append((cid, field, f'value not allowed: {val!r}')); continue
                val = vals if field in ('costs_reported', 'trusted', 'environment') else vals[0]
            nonempty = [v for v in (val if isinstance(val, list) else [val]) if str(v) not in EMPTY]
            ok, bad = quotes_ok(cid, spec.get('quotes') or [])
            if nonempty and (not spec.get('quotes') or not ok):
                rejected.append((cid, field, f'quotation missing or not found on its page: {[b.get("quote", "")[:60] for b in bad] or "none given"}')); continue
            key = holder(sheet, field)
            if key is None:
                rejected.append((cid, field, 'no answer of the record holds this field')); continue
            old = sheet['answers'][key]['values'].get(field)
            sheet['answers'][key]['values'][field] = val
            ev = sheet['answers'][key].setdefault('evidence', [])
            have = {(e.get('page'), e.get('quote'), e.get('supports')) for e in ev}
            for q in spec.get('quotes') or []:
                if (int(q['page']), q['quote'], field) not in have:
                    ev.append({'page': int(q['page']), 'quote': q['quote'], 'supports': field})
            # a value confirmed as it was is logged as verified, so that its supporting quotation is on record
            changes.append({'answer': key, 'field': field, 'old': old, 'new': val, 'note': spec.get('note', ''),
                            'kind': 'changed' if old != val else 'verified'})
        for t in r.get('other_tags') or []:
            key, field = t.get('answer'), t.get('field')
            vals = (sheet['answers'].get(key) or {}).get('values') or {}
            if field not in vals:
                key = holder(sheet, field)
                vals = (sheet['answers'].get(key) or {}).get('values') or {} if key else {}
            ok, bad = quotes_ok(cid, t.get('quotes') or [])
            # an absence (no law named, a point the paper does not state) has no quotation: it carries the search that settled it
            absence = t.get('new') in ([], 'unclear', 'not-stated', 'not stated', 'not-addressed', 'none') and str(t.get('search_note', '')).strip()
            if field not in vals or not ok or not (t.get('quotes') or absence):
                rejected.append((cid, field, 'tag not in the record, or quotation missing or not found')); continue
            if vals[field] != t.get('old'):
                rejected.append((cid, field, f'old value {t.get("old")!r} does not match the record {vals[field]!r}')); continue
            vals[field] = t['new']
            for q in t['quotes']:
                sheet['answers'][key].setdefault('evidence', []).append({'page': int(q['page']), 'quote': q['quote'], 'supports': field})
            changes.append({'answer': key, 'field': field, 'old': t['old'], 'new': t['new'], 'note': t.get('note', '') or t.get('search_note', '')})
        for n in r.get('narrative') or []:
            a = sheet['answers'].get(n.get('answer'))
            if not a or str(a.get('answer', '')).count(n.get('old', '')) != 1 or not n.get('old'):
                rejected.append((cid, n.get('answer'), f'narrative clause not found exactly once: {str(n.get("old"))[:60]}')); continue
            a['answer'] = a['answer'].replace(n['old'], n['new'])
            changes.append({'answer': n['answer'], 'field': 'answer text', 'old': n['old'], 'new': n['new']})
        for p in r.get('paper_text') or []:
            text_items.append((cid, p))
        if changes:
            applied.append((cid, changes))
            if write:
                h = HIST / cid
                h.mkdir(parents=True, exist_ok=True)
                (h / f'SHEET-before-fact-check-{stamp}.json').write_text(before, encoding='utf-8')
                (SHEETS / f'{cid}.json').write_text(json.dumps(sheet, indent=1, ensure_ascii=False), encoding='utf-8')
                log.append({'id': cid, 'when': stamp, 'source': f'reads-V{version}/record-fix/results/{cid}.json', 'changes': changes})
    if write:
        log_path.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding='utf-8')
    n = sum(len(c) for _, c in applied)
    print(f"{'applied' if write else 'dry run: would apply'} {n} change(s) in {len(applied)} record(s); rejected {len(rejected)}; "
          f'{len(text_items)} item(s) for the paper text')
    for cid, field, why in rejected:
        print(f'  REJECTED {cid} {field}: {why}')
    return applied, rejected, text_items


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], '--write' in sys.argv)
