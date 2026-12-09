#!/usr/bin/env python3
"""Evidence sheets of the S-ZK designs that passed the full-text assessment: checks each sheet with the main review's own checker (allowed tags, evidence for every answer, every quotation on its page) and writes the list the Sheet Reviewer opens them from.

The sheets (search-ppml/evidence/szk-search/sheets/<ID>.json) have the form of the main review's sheets (P1, P2, P3;
search-ppml/evidence/szk-search/sheets/GUIDE.md repeats EXTRACTION-GUIDE-V3) and are kept apart from them: nothing here touches
search-ppml/evidence/sheets/ or the review's list of included studies, so the paper's records stay as they are until the author
decides whether these designs join the review. The check is scripts/paper_ppml/check_sheets.py's own `check`, pointed at this
folder and at the reports' page files. `reviewer` writes notes-verifier/data-szk/papers.json; the author then opens the sheets
with `notes-verifier/run-review-szk.sh`, where every answer, tag and quotation can be ticked against the PDF as for the 45.

Usage: python3 scripts/search_ppml/szk_sheets.py check [ID ...]   (default: every sheet in the folder; writes CHECK-SHEETS.json when run on all)
       python3 scripts/search_ppml/szk_sheets.py reviewer         writes notes-verifier/data-szk/papers.json for the sheets that pass
"""
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SZK = ROOT / 'search-ppml' / 'evidence' / 'szk-search'
SHEETS = SZK / 'sheets'
PAPERS = SZK / 'fulltext-assessment' / 'PAPERS.json'

spec = importlib.util.spec_from_file_location('check_sheets', ROOT / 'scripts' / 'paper_ppml' / 'check_sheets.py')
CS = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CS)


def papers():
    return {p['id']: p for p in json.loads(PAPERS.read_text())}


def check(ids):
    P = papers()
    CS.SHEETS = SHEETS                                              # this folder's sheets, the reports' own page files
    CS.folder_of = lambda cid: ROOT / P[cid]['folder']
    todo = sorted(ids) if ids else sorted(f.stem for f in SHEETS.glob('SZK-*.json'))
    S = {cid: {'kind': 'primary'} for cid in todo if cid in P}
    out = []
    for cid in todo:
        r = CS.check(cid, S)
        sheet = SHEETS / f'{cid}.json'
        if sheet.exists() and cid in P:
            try:
                s = json.loads(sheet.read_text(encoding='utf-8'))
                if s.get('pages') != P[cid]['pages']:
                    r['problems'].append(f'pages {s.get("pages")!r} but the report has {P[cid]["pages"]}')
                for key, a in (s.get('answers') or {}).items():
                    if len(a.get('evidence') or []) < 4:
                        r['problems'].append(f'{key}: fewer than 4 quotations')
                if r['problems']:
                    r['status'] = 'FAIL'
            except Exception:                                       # noqa: BLE001
                pass
        out.append(r)
        print(f'{cid}: {r["status"]}; {r["quotes"]} quotations' + ''.join(f'\n    - {x}' for x in r['problems']) +
              (f'\n    (to look at by eye, from tables or images: {len(r["manual"])})' if r['manual'] else ''))
    n = lambda st: sum(o['status'] == st for o in out)
    print(f'{len(out)} sheets: {n("PASS")} pass, {n("FAIL")} fail; {sum(o["quotes"] for o in out)} quotations')
    if not ids:
        (SHEETS / 'CHECK-SHEETS.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def reviewer():
    P = papers()
    out = []
    for k, f in enumerate(sorted(SHEETS.glob('SZK-*.json')), 1):
        cid = f.stem
        p = P[cid]
        folder = ROOT / p['folder']
        pdfs = sorted(folder.glob('*.pdf'))
        out.append({'key': cid, 'n': k, 'label': f'{p["title"]} ({p["year"]})', 'role': 'S-ZK candidate that passed the full-text assessment',
                    'folder': p['folder'], 'pdf': str(pdfs[0].relative_to(ROOT)) if pdfs else '', 'notes': '', 'summary': ''})
    data = ROOT / 'notes-verifier' / 'data-szk'
    data.mkdir(exist_ok=True)
    (data / 'papers.json').write_text(json.dumps({'paper_version': 'S-ZK', 'papers': out}, indent=1, ensure_ascii=False))
    print(f'notes-verifier/data-szk/papers.json: {len(out)} sheets')


if __name__ == '__main__':
    if sys.argv[1:2] == ['check']:
        check(set(sys.argv[2:]))
    elif sys.argv[1:2] == ['reviewer']:
        reviewer()
    else:
        sys.exit(__doc__)
