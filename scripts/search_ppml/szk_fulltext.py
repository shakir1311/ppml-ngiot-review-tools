#!/usr/bin/env python3
"""Full-text assessment of the S-ZK candidates: prepares the reading batches for the 62 reports the author kept at title and abstract, and checks every reader's result (allowed values, the decision following from the answers, every quotation found on its page).

The S-ZK supplementary search (ledger and zero-knowledge terms; `szk.py`) gave 644 candidates; the author kept 64 on 12 October
2026 and the full texts of 62 are in the workspace (61 in corpus/ppmlcorpus/check-szk/, LiFeChain in corpus/oldcorpus/ as O033;
two were not available). They were set aside before any full-text assessment. On 8 December 2026 the author asked for it: "yes
read the 64. you will be respoonsible for fully readin them. engage sonnet agents if need ... consider yourself to be vetting and
responsible for accuracy of claims." Each report is read in full, from the extraction pipeline's verified pages, by a reader that
applies criteria version 9 (search-ppml/CRITERIA-V9-2026-10-05.md) as set out in
search-ppml/evidence/szk-search/fulltext-assessment/GUIDE.md and writes results/<ID>.json; this script checks the result; Claude
then vets every decision against the paper's first page and the pages cited, and records the vetting in VETTING-<date>.json.

Usage: python3 scripts/search_ppml/szk_fulltext.py prepare          writes PAPERS.json and batches/BATCH-<letter>.md
       python3 scripts/search_ppml/szk_fulltext.py check [ID ...]   checks results/<ID>.json (default: all); writes CHECK.json when run on all
       python3 scripts/search_ppml/szk_fulltext.py summary          one line per report: decision, code, what fails
"""
import csv
import json
import pathlib
import re
import sys
import unicodedata

csv.field_size_limit(10 ** 9)
ROOT = pathlib.Path(__file__).resolve().parents[2]
SZK = ROOT / 'search-ppml' / 'evidence' / 'szk-search'
BASE = SZK / 'fulltext-assessment'
RESULTS = BASE / 'results'
LIFECHAIN = 'corpus/oldcorpus/5may2026/[13] LiFeChain_2025_Lightweight_Blockchain_Federated_Lifelong_Learning_IoT'
CODES = ['NOT-A-STUDY', 'NOT-FINAL-VERSION', 'NO-LEARNING', 'PRIVACY-INCIDENTAL', 'NO-NGIOT', 'NO-BLOCKCHAIN', 'OFF-FOCUS',
         'SURVEY-BEFORE-2024']                      # the codes of the main review's full-text stage (data.py), in the order applied
PARTS = ['poisoning', 'malicious or fake participants', 'free riding', 'verification', 'zero-knowledge proofs', 'blockchain',
         'ZK on blockchain']
YN = {'yes', 'no'}


def papers():
    """the 62 reports with full text: id, record number, title, year, type at screening, folder, pages"""
    kept = {r['n']: r for r in csv.DictReader(open(SZK / 'AUTHOR-DECISIONS-S-ZK.csv', encoding='utf-8')) if r['decision'] == 'INCLUDE'}
    recs = {r['n']: r for r in csv.DictReader(open(SZK / 'SZK-RECORDS-2026-10-12.csv', encoding='utf-8'))}
    man = {p['id']: p for p in json.loads((ROOT / 'corpus/ppmlcorpus/check-szk/MANIFEST-S-ZK.json').read_text())['papers']}
    out = []
    for n, r in sorted(kept.items()):
        pid = f'SZK-{n}'
        if pid in man:
            folder = ROOT / 'corpus' / man[pid]['folder']
        elif n == '503477':
            folder = ROOT / LIFECHAIN
        else:
            continue                                  # 500866 and 503103: not available to the author
        npages = len(list((folder / 'text' / 'pages').glob('page_*.txt')))
        out.append({'id': pid, 'n': n, 'title': r['title'], 'year': (recs.get(n) or {}).get('year', ''), 'screened_as': r['type'],
                    'folder': str(folder.relative_to(ROOT)), 'pages': npages})
    return out


def prepare():
    BASE.mkdir(parents=True, exist_ok=True)
    (BASE / 'batches').mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    P = papers()
    (BASE / 'PAPERS.json').write_text(json.dumps(P, indent=1, ensure_ascii=False))
    nb = 9
    batches = [[] for _ in range(nb)]
    for p in sorted(P, key=lambda p: -p['pages']):    # longest first, each to the batch with the fewest pages so far
        min(batches, key=lambda b: sum(x['pages'] for x in b)).append(p)
    for k, b in enumerate(batches):
        letter = 'ABCDEFGHI'[k]
        lines = [f'# Batch {letter}: {len(b)} reports, {sum(x["pages"] for x in b)} pages', '',
                 'Read every page of every report, in order. The pages are plain-text files `page_0001.txt`, `page_0002.txt`, … in the',
                 'folder given (relative to the workspace root). Where a folder `text/pages_ocr/` exists beside `text/pages/`, a page whose',
                 'text is unreadable in `pages/` is read from `pages_ocr/`.', '']
        for p in sorted(b, key=lambda p: p['id']):
            lines += [f'## {p["id"]}', f'- Title (from the search record): {p["title"]}', f'- Year: {p["year"]}; screened at title and abstract as: {p["screened_as"]}',
                      f'- Pages: {p["pages"]}', f'- Pages folder: `{p["folder"]}/text/pages/`', f'- Write the result to: `search-ppml/evidence/szk-search/fulltext-assessment/results/{p["id"]}.json`', '']
        (BASE / 'batches' / f'BATCH-{letter}.md').write_text('\n'.join(lines))
        print(f'BATCH-{letter}: {len(b)} reports, {sum(x["pages"] for x in b)} pages')
    print(f'{len(P)} reports, {sum(p["pages"] for p in P)} pages')


def norm(s):
    s = unicodedata.normalize('NFKC', s)
    s = s.replace('­', '')
    s = re.sub(r'[‘’‚′`´]', "'", s)
    s = re.sub(r'[“”„″]', '"', s)
    s = re.sub(r'[‐-―−]', '-', s)
    s = re.sub(r'-\s*\n\s*', '', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip().lower()


def squash(s):
    return re.sub(r'[^a-z0-9]', '', norm(s))


def page_text(folder, page):
    texts = []
    for sub in ('pages', 'pages_ocr'):
        f = ROOT / folder / 'text' / sub / f'page_{page:04d}.txt'
        if f.exists():
            texts.append(f.read_text(encoding='utf-8', errors='replace'))
    return '\n'.join(texts)


def expected(r):
    """the decision and code that follow from the answers, by the guide's rule"""
    q = r.get('questions', {})
    a = lambda k: (q.get(k) or {}).get('answer')
    fails = []
    if r.get('type') == 'neither':
        fails.append('NOT-A-STUDY')
    if r.get('final_version') == 'no':
        fails.append('NOT-FINAL-VERSION')
    if a('learning') == 'no':
        fails.append('NO-LEARNING')
    if a('privacy') == 'no':
        fails.append('PRIVACY-INCIDENTAL')
    if a('ngiot') == 'no':
        fails.append('NO-NGIOT')
    if r.get('type') == 'primary' and a('blockchain') == 'no':
        fails.append('NO-BLOCKCHAIN')
    if r.get('type') == 'secondary':
        if not r.get('focus_parts'):
            fails.append('OFF-FOCUS')
        if r.get('survey_currency') == 'no':
            fails.append('SURVEY-BEFORE-2024')
    return ('EXCLUDE', fails[0], fails) if fails else ('INCLUDE', '', [])


def check_one(p):
    path = RESULTS / f'{p["id"]}.json'
    problems, nq = [], 0
    if not path.exists():
        return {'id': p['id'], 'status': 'MISSING', 'problems': ['no result'], 'quotes': 0}
    try:
        r = json.loads(path.read_text(encoding='utf-8'))
    except Exception as ex:                             # noqa: BLE001
        return {'id': p['id'], 'status': 'FAIL', 'problems': [f'not readable JSON: {ex}'], 'quotes': 0}
    if r.get('id') != p['id']:
        problems.append(f'id {r.get("id")!r}')
    if r.get('type') not in ('primary', 'secondary', 'neither'):
        problems.append(f'type {r.get("type")!r}')
    if r.get('final_version') not in YN:
        problems.append(f'final_version {r.get("final_version")!r}')
    if sorted(r.get('pages_read') or []) != list(range(1, p['pages'] + 1)):
        problems.append(f'pages_read is not 1..{p["pages"]}')
    q = r.get('questions') or {}
    need = ['privacy', 'learning', 'ngiot'] + (['blockchain'] if r.get('type') == 'primary' else [])
    for k in need:
        a = q.get(k)
        if not isinstance(a, dict) or a.get('answer') not in YN:
            problems.append(f'{k}: answer {None if not isinstance(a, dict) else a.get("answer")!r}')
            continue
        if not (a.get('why') or '').strip():
            problems.append(f'{k}: no reason')
        if a['answer'] == 'yes' and not a.get('evidence'):
            problems.append(f'{k}: yes without evidence')
        if a['answer'] == 'no' and not (a.get('evidence') or a.get('searched')):
            problems.append(f'{k}: no without evidence or terms searched')
    for part in r.get('focus_parts') or []:
        if part.get('part') not in PARTS:
            problems.append(f'focus part {part.get("part")!r}')
        if not part.get('evidence'):
            problems.append(f'focus part {part.get("part")!r}: no evidence')
    if r.get('type') == 'secondary' and r.get('survey_currency') not in YN:
        problems.append(f'survey_currency {r.get("survey_currency")!r}')
    ev = [(k, e) for k in q for e in (q[k].get('evidence') or [])] + \
         [(f'part {part.get("part")}', e) for part in r.get('focus_parts') or [] for e in part.get('evidence') or []] + \
         [('zk', e) for e in ((r.get('zk') or {}).get('evidence') or [])] + [('final_version', e) for e in (r.get('final_version_evidence') or [])]
    for where, e in ev:
        nq += 1
        page, quote = e.get('page'), (e.get('quote') or '').strip()
        if not isinstance(page, int) or not 1 <= page <= p['pages']:
            problems.append(f'{where}: page {page!r}')
            continue
        if len(quote.split()) < 4:
            problems.append(f'{where}: quotation too short on p{page}: {quote!r}')
            continue
        text = page_text(p['folder'], page)
        if not (norm(quote) in norm(text) or squash(quote) in squash(text)):
            problems.append(f'{where}: not found on p{page}: {quote[:70]!r}')
    dec, code, fails = expected(r)
    if r.get('decision') != dec or (r.get('code') or '') != code:
        problems.append(f'decision {r.get("decision")!r}/{r.get("code")!r} but the answers give {dec}/{code!r}')
    if not (r.get('summary') or '').strip():
        problems.append('no summary')
    return {'id': p['id'], 'status': 'FAIL' if problems else 'PASS', 'problems': problems, 'quotes': nq, 'decision': r.get('decision'),
            'code': r.get('code') or '', 'fails': fails, 'type': r.get('type')}


def check(ids):
    P = json.loads((BASE / 'PAPERS.json').read_text())
    todo = [p for p in P if not ids or p['id'] in ids]
    out = [check_one(p) for p in todo]
    for o in out:
        print(f'{o["id"]}: {o["status"]}; {o.get("decision", "")} {o.get("code", "")}; {o["quotes"]} quotations' + ''.join(f'\n    - {x}' for x in o['problems']))
    n = lambda s: sum(o['status'] == s for o in out)
    print(f'{len(out)} reports: {n("PASS")} pass, {n("FAIL")} fail, {n("MISSING")} missing; {sum(o["quotes"] for o in out)} quotations checked on their pages')
    if not ids:
        (BASE / 'CHECK.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def summary():
    P = json.loads((BASE / 'PAPERS.json').read_text())
    for p in P:
        f = RESULTS / f'{p["id"]}.json'
        if f.exists():
            r = json.loads(f.read_text())
            print(f'{p["id"]} | {r.get("type")} | {r.get("decision")} {r.get("code") or ""} | {p["title"][:80]}')
        else:
            print(f'{p["id"]} | no result')


if __name__ == '__main__':
    if sys.argv[1:2] == ['prepare']:
        prepare()
    elif sys.argv[1:2] == ['check']:
        check(set(sys.argv[2:]))
    elif sys.argv[1:2] == ['summary']:
        summary()
    else:
        sys.exit(__doc__)
