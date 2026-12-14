#!/usr/bin/env python3
"""Checks the verifiers' results of a version (reads-V<n>/verify/results/<id>.json, one per study, written by agents that read the study's
original full text; VERIFY-ITEMS-READER-PROMPT.md) and lists what must be confirmed before anything changes.

For every study: every item has a verdict; every quotation is found on the page it names (in the page's text or its OCR, with the
quotation rule of the records, check_sheets.py); and the items judged partly, contradicted or not in the paper, or whose quotation is not
on its page, are listed with the item's text for a second reader to confirm (the author, 14 December 2026: Haiku verifiers, then a
stronger reader on the flagged items before any correction). Writes reads-V<n>/verify/FLAGGED-V<n>.json and .md, one packet per study
with flags for the second reader (reads-V<n>/verify/confirm/packets/<id>.md; VERIFY-CONFIRM-READER-PROMPT.md), and prints the counts.

With --confirm, checks the second readers' results instead (confirm/results/<id>.json): every flagged item has a verdict (confirmed,
rejected, judgement), every quotation is found on its page, and writes reads-V<n>/verify/CONFIRMED-V<n>.json and .md, the list that
Claude reviews and the author approves before any correction is applied (gates 3 and 4).

Usage: python3 scripts/paper_ppml/check_verify_results.py <version> [--confirm]
"""
import collections, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import check_sheets as CS                  # noqa: E402

VERDICTS = {'supported', 'partly', 'contradicted', 'not-in-paper', 'absence-confirmed', 'review-judgement'}   # review-judgement: earlier prompt (dry run of 14 December 2026)


def page_text(folder, page):
    out = ''
    for sub in ('pages', 'pages_ocr'):
        f = ROOT / folder / 'text' / sub / f'page_{int(page):04d}.txt'
        if f.exists():
            out += '\n' + f.read_text(encoding='utf-8')
    return out


def main(v):
    base = ROOT / 'myliteraturereviewpaper' / 'ppml2026' / f'reads-V{v}' / 'verify'
    index = json.loads((base / 'index.json').read_text(encoding='utf-8'))
    counts, flagged, missing = collections.Counter(), [], []
    for cid, info in sorted(index.items()):
        rf = base / 'results' / f'{cid}.json'
        if not rf.exists():
            missing.append(cid); continue
        items = {it['n']: it for it in json.loads((base / 'items' / f'{cid}.json').read_text(encoding='utf-8'))['items']}
        res = {r.get('n'): r for r in json.loads(rf.read_text(encoding='utf-8')).get('items', [])}
        for n, it in items.items():
            r = res.get(n)
            if not r or r.get('verdict') not in VERDICTS:
                counts['no verdict'] += 1
                flagged.append({'id': cid, 'n': n, 'item': it['text'], 'why': 'no valid verdict', 'result': r}); continue
            counts[r['verdict']] += 1
            quote_ok = True
            if r['verdict'] not in ('not-in-paper', 'absence-confirmed'):
                quote_ok = bool(r.get('quote')) and r.get('page') not in (None, '') and \
                    CS.found(str(r['quote']), page_text(info['full_text'], r['page']))
                if not quote_ok:
                    counts['quotation not on its page'] += 1
            if r['verdict'] == 'absence-confirmed' and not str(r.get('note', '')).strip():
                counts['absence without a search note'] += 1
                quote_ok = False
            if r['verdict'] in ('partly', 'contradicted', 'not-in-paper') or not quote_ok:
                flagged.append({'id': cid, 'n': n, 'kind': it['kind'], 'item': it['text'], 'verdict': r['verdict'], 'page': r.get('page'),
                                'quote': r.get('quote', ''), 'quote_on_page': quote_ok, 'correct': r.get('correct', ''), 'note': r.get('note', '')})
    (base / f'FLAGGED-V{v}.json').write_text(json.dumps(flagged, indent=1, ensure_ascii=False), encoding='utf-8')
    md = [f'# Items flagged by the verifiers of V{v}', '', f'{len(flagged)} items to confirm; studies without results: {", ".join(missing) or "none"}', '']
    for f in flagged:
        md.append(f"- **{f['id']} #{f['n']}** [{f.get('kind', '')}] {f.get('verdict', f.get('why'))}"
                  f"{'' if f.get('quote_on_page', True) else ' (quotation not on its page)'}: {f['item'][:300]}"
                  + (f" → {f['correct']}" if f.get('correct') else '') + (f" (p. {f['page']})" if f.get('page') else ''))
    (base / f'FLAGGED-V{v}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    pk = base / 'confirm' / 'packets'
    pk.mkdir(parents=True, exist_ok=True)
    by = collections.defaultdict(list)
    for f in flagged:
        by[f['id']].append(f)
    for cid, fl in by.items():
        out = [f'# Second reading of {cid}: {len(fl)} flagged items', '', f"Full text: `{index[cid]['full_text']}`", '',
               'Read scripts/paper_ppml/VERIFY-GLOSSARY.md first. For each item: the review\'s statement, then the first verifier\'s flag.', '']
        for f in fl:
            out += [f"## Item {f['n']} [{f.get('kind', '')}]", '', f"The review states: {f['item']}", '',
                    f"First verifier: **{f.get('verdict', f.get('why'))}**" + (f", proposed correction: {f['correct']}" if f.get('correct') else ''),
                    f"Page {f.get('page')}; quotation: \"{f.get('quote', '')}\"" + ('' if f.get('quote_on_page', True) else ' (not found on that page)'),
                    f"Note: {f.get('note', '')}", '']
        (pk / f'{cid}.md').write_text('\n'.join(out), encoding='utf-8')
    print(f'{len(index) - len(missing)} of {len(index)} studies have results; verdicts: {dict(counts)}; flagged: {len(flagged)}'
          + (f'; missing: {", ".join(missing)}' if missing else ''))


def confirm(v):
    base = ROOT / 'myliteraturereviewpaper' / 'ppml2026' / f'reads-V{v}' / 'verify'
    index = json.loads((base / 'index.json').read_text(encoding='utf-8'))
    flagged = json.loads((base / f'FLAGGED-V{v}.json').read_text(encoding='utf-8'))
    counts, rows, missing = collections.Counter(), [], set()
    for f in flagged:
        rf = base / 'confirm' / 'results' / f"{f['id']}.json"
        if not rf.exists():
            missing.add(f['id']); continue
        res = {r.get('n'): r for r in json.loads(rf.read_text(encoding='utf-8')).get('items', [])}
        r = res.get(f['n'])
        if not r or r.get('verdict') not in ('confirmed', 'rejected', 'judgement'):
            counts['no verdict'] += 1
            rows.append({**f, 'second': r, 'second_ok': False}); continue
        counts[r['verdict']] += 1
        ok = True
        if r.get('quote'):
            ok = r.get('page') not in (None, '') and CS.found(str(r['quote']), page_text(index[f['id']]['full_text'], r['page']))
        elif not str(r.get('reason', '')).strip():
            ok = False
        if not ok:
            counts['second quotation not on its page'] += 1
        rows.append({'id': f['id'], 'n': f['n'], 'kind': f.get('kind', ''), 'item': f['item'], 'first': f.get('verdict', f.get('why')),
                     'first_correct': f.get('correct', ''), 'second': r['verdict'], 'correct': r.get('correct', ''), 'page': r.get('page'),
                     'quote': r.get('quote', ''), 'reason': r.get('reason', ''), 'second_ok': ok})
    (base / f'CONFIRMED-V{v}.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding='utf-8')
    md = [f'# Second reading of the flagged items of V{v}', '', f"{dict(counts)}; studies without a second reading: {', '.join(sorted(missing)) or 'none'}", '']
    for kind in ('confirmed', 'judgement', 'rejected'):
        sel = [r for r in rows if r.get('second') == kind]
        md += [f'## {kind} ({len(sel)})', '']
        for r in sel:
            md.append(f"- **{r['id']} #{r['n']}** [{r['kind']}]{'' if r['second_ok'] else ' (quotation not on its page)'}: {r['item'][:300]}"
                      + (f" → {r['correct']}" if r.get('correct') else '') + (f" (p. {r['page']})" if r.get('page') else '')
                      + (f". {r['reason']}" if r.get('reason') else ''))
        md.append('')
    (base / f'CONFIRMED-V{v}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(f"second reading: {dict(counts)}" + (f"; missing: {', '.join(sorted(missing))}" if missing else ''))


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != '--confirm'):
        sys.exit(__doc__)
    confirm(sys.argv[1]) if len(sys.argv) == 3 else main(sys.argv[1])
