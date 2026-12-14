#!/usr/bin/env python3
"""Lists, for every included study, every item the review states about it, numbered, so that one verifier per study can check each item
against the study's full text (the author, 14 December 2026: "launch sets of Haiku 5.5 agents for each paper giving it papers full text
and the various statements and facts and figures and counts we have for the paper and find any inaacuracies").

Items, per study: each sentence of its own paragraph (P) and every other sentence of the paper that cites it (S); each table row of the
paper and of the supporting document that is about it, with the table's column headings (T); each counted category, in the paper or the
supporting document, under which it is counted (C); and each tag of its extraction record from which the tables and figures are computed
(R). Writes myliteraturereviewpaper/ppml2026/reads-V<n>/verify/items/<id>.json and .md, and index.json (the study's full-text folder and its
number of items). The verifiers follow scripts/paper_ppml/VERIFY-ITEMS-READER-PROMPT.md; check_verify_results.py then checks their
quotations on the pages and lists the items they flag.

Usage: python3 scripts/paper_ppml/verify_items.py <version>
"""
import csv, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT / 'myliteraturereviewpaper' / 'ppml2026'
SHEETS = ROOT / 'search-ppml' / 'evidence' / 'sheets'
MARK = re.compile(r'\s*⟦[^⟧]*⟧')


def sentences(text):
    t = re.sub(r'\bet al\.', 'et al§', MARK.sub('', text))
    return [s.replace('§', '.').strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z\[(*“"])', t) if len(s.split()) > 3]


def tables(md):
    """[(title, header cells, row cells, raw row)] for every table of a markdown text"""
    out, title, head = [], '', None
    for line in md.split('\n'):
        if line.startswith('Table:'):
            title, head = line[6:].strip(), None
        elif line.startswith('|') and not re.match(r'^\|[\s:|-]+\|$', line):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if head is None:
                head = cells
            else:
                out.append((title, head, cells, line.strip()))
        elif not line.startswith('|'):
            head = None if line.strip() else head
    return out


def main(v):
    out = P / f'reads-V{v}' / 'verify' / 'items'
    out.mkdir(parents=True, exist_ok=True)
    rep = json.loads((P / 'build' / f'BUILD-REPORT-V{v}.json').read_text(encoding='utf-8'))
    num = {k: i + 1 for i, k in enumerate(rep['citations'])}
    paper = (P / 'build' / f'paper-V{v}.md').read_text(encoding='utf-8').split('\n# References')[0]
    supp = (P / 'build' / f'supporting-V{v}.md').read_text(encoding='utf-8')
    studies = {m.group(1): m.group(2).strip() for m in
               re.finditer(r'^### (\S+)\n(.+?)(?=^### |\Z)', (P / f'studies-v{v}' / 'paragraphs.md').read_text(encoding='utf-8'), re.M | re.S)}
    folder = {r['corpus_id']: r['folder'] for r in csv.DictReader(open(ROOT / 'corpus' / 'ppmlcorpus' / 'included' / 'INDEX.csv', encoding='utf-8'))}
    prose = [s for line in paper.split('\n') if line.strip() and not line.startswith(('|', '!', '#', 'Table:')) for s in sentences(line)]
    rows = [('paper',) + t for t in tables(paper)] + [('supporting document',) + t for t in tables(supp)]
    index = {}
    for k, n in num.items():
        f = SHEETS / f'{k}.json'
        if not f.exists():
            continue
        sh = json.loads(f.read_text(encoding='utf-8'))
        tag = re.compile(r'\[' + str(n) + r'\](?!\d)')
        inside = lambda s: bool(tag.search(s)) or any(int(a) <= n <= int(b) for a, b in re.findall(r'\[(\d+)\]\s*[–-]\s*\[(\d+)\]', s))
        items = []
        own = sentences(re.sub(r'\[@([\w-]+)\]', lambda m: f'[{num.get(m.group(1), "?")}]', studies.get(k, '')))
        for s in own:
            items.append({'kind': 'P', 'text': s})
        for s in prose:
            if inside(s) and re.sub(r'\s+', ' ', s) not in {re.sub(r'\s+', ' ', o) for o in own}:
                items.append({'kind': 'S', 'text': s})
        for doc, title, head, cells, raw in rows:
            if not inside(raw):
                continue
            if cells and tag.fullmatch(cells[0].strip()):                  # a row about this study alone
                items.append({'kind': 'T', 'text': f'{doc}, {title}: ' + '; '.join(f'{h} = {c}' for h, c in zip(head[1:], cells[1:]))})
            else:                                                          # a counted category that includes it
                label = ' / '.join(c for c in cells if c and not re.match(r'^\d+\s*\[', c) and not re.fullmatch(r'[\d–\-]+', c))[:200]
                items.append({'kind': 'C', 'text': f'{doc}, {title}: counted under "{label}"'})
        for key, a in sh['answers'].items():
            for field, val in (a.get('values') or {}).items():
                items.append({'kind': 'R', 'text': f'record {key}.{field} = {json.dumps(val, ensure_ascii=False)}'})
        for i, it in enumerate(items, 1):
            it['n'] = i
        info = {'id': k, 'cited_as': f'[{n}]', 'kind': sh.get('kind'), 'title': sh.get('title'), 'full_text': folder.get(k, ''), 'items': items}
        (out / f'{k}.json').write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding='utf-8')
        md = [f'# Items to verify: {k}, cited as [{n}]', '', f'Title: {sh.get("title")}', f'Full text: {folder.get(k, "")}/text/pages/', '']
        md += [f'{it["n"]}. [{it["kind"]}] {it["text"]}' for it in items]
        (out / f'{k}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
        index[k] = {'n': n, 'kind': sh.get('kind'), 'items': len(items), 'full_text': folder.get(k, '')}
    (out.parent / 'index.json').write_text(json.dumps(index, indent=1), encoding='utf-8')
    print(f'{len(index)} studies; {sum(v["items"] for v in index.values())} items -> {out.relative_to(ROOT)}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
