#!/usr/bin/env python3
"""Checks that every quotation in the positioning read's records (design-evaluation/positioning/results/*.json) is found on the page it cites, in the verified extracted text.

The papers filed for the positioning read are under design-evaluation/positioning/papers/<ID>/; the review's own designs (N…, O…, S…)
are found through corpus/_extraction/MANIFEST.json. Text and quotation are compared after Unicode compatibility normalisation
(ligatures), collapsing white space and ignoring case; a hyphen at a line end is tried both joined and kept. Writes
design-evaluation/positioning/results/QUOTE-CHECK.json and prints a line per record.

Usage: python3 scripts/design_eval/positioning_verify.py
"""
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = ROOT / 'design-evaluation' / 'positioning'
MANIFEST = ROOT / 'corpus' / '_extraction' / 'MANIFEST.json'


def pages_dir(rid):
    own = BASE / 'papers' / rid / 'text' / 'pages'
    if own.is_dir():
        return own
    man = json.loads(MANIFEST.read_text(encoding='utf-8'))
    for p in man['papers'] if isinstance(man, dict) else man:
        if p.get('id') == rid:
            return ROOT / 'corpus' / p['folder'] / 'text' / 'pages'
    return None


def norm(text):
    text = unicodedata.normalize('NFKC', text).replace('­', '')
    return re.sub(r'\s+', ' ', text).strip().lower()


def variants(page_text):
    joined = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', page_text)
    kept = re.sub(r'(\w-)\s*\n\s*(\w)', r'\1\2', page_text)
    return {norm(joined), norm(kept), norm(page_text)}


def main():
    report, total, found = {}, 0, 0
    for rec_path in sorted((BASE / 'results').glob('*.json')):
        if rec_path.name == 'QUOTE-CHECK.json':
            continue
        rec = json.loads(rec_path.read_text(encoding='utf-8'))
        rid = rec.get('id', rec_path.stem)
        pdir = pages_dir(rid)
        rows = []
        for q in rec.get('quotes', []):
            page = int(q['page'])
            f = pdir / f'page_{page:04d}.txt' if pdir else None
            ok = bool(f and f.exists()) and any(norm(q['text']) in v for v in variants(f.read_text(encoding='utf-8', errors='replace')))
            rows.append({'page': page, 'found': ok, 'text': q['text']})
        n_ok = sum(r['found'] for r in rows)
        total += len(rows)
        found += n_ok
        report[rid] = {'quotes': len(rows), 'found': n_ok, 'missing': [r for r in rows if not r['found']]}
        print(f'{rid}: {n_ok} of {len(rows)} quotations found on their pages')
    (BASE / 'results' / 'QUOTE-CHECK.json').write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f'all records: {found} of {total} found')


if __name__ == '__main__':
    main()
