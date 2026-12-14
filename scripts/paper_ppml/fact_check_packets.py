#!/usr/bin/env python3
"""Builds one fact-check packet per included study of a version of the paper: what the paper says about the study (its own paragraph and every other
sentence that cites it), every table row and every counted category of the paper and the supporting document in which it appears, and
its full extraction record (every answer with its values), so that a reader can find any place where the paper, its tables and figures,
and the record disagree (the author, 14 December 2026: "Do we have other factual mistakes or incorrect graphs, tables etc?").

The check this adds to the pipeline: the claims audit asks whether each sentence is supported by the record and the source, and the
recounts ask whether each count follows from the record; neither compares a study's paragraph with that study's rows and categories,
nor a record's values with the record's own narrative. Run from the workspace root:
python3 scripts/paper_ppml/fact_check_packets.py <version>
Writes myliteraturereviewpaper/ppml2026/reads-V<n>/fact-check/packets/<id>.md and index.json; the readers follow
scripts/paper_ppml/FACT-CHECK-READER-PROMPT.md (copied into the version's folder) and write results/<id>.json; record corrections then
go through RECORD-FIX-READER-PROMPT.md and apply_record_fixes.py.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT / 'myliteraturereviewpaper' / 'ppml2026'
SHEETS = ROOT / 'search-ppml' / 'evidence' / 'sheets'


def main(v):
    OUT = P / f'reads-V{v}' / 'fact-check' / 'packets'
    OUT.mkdir(parents=True, exist_ok=True)
    rep = json.loads((P / 'build' / f'BUILD-REPORT-V{v}.json').read_text(encoding='utf-8'))
    num = {k: i + 1 for i, k in enumerate(rep['citations'])}
    paper = (P / 'build' / f'paper-V{v}.md').read_text(encoding='utf-8').split('\n# References')[0]
    sp = sorted(P.glob('build/supporting-V*.md'), key=lambda f: int(f.stem.split('-V')[1]))
    supp = sp[-1].read_text(encoding='utf-8')     # the latest supporting document (a working draft's equals the last emitted)
    studies = {}
    for m in re.finditer(r'^### (\S+)\n(.+?)(?=^### |\Z)', (P / f'studies-v{v}' / 'paragraphs.md').read_text(encoding='utf-8'), re.M | re.S):
        studies[m.group(1)] = m.group(2).strip()
    group, g = {}, None                                                   # Fig. 7: the group under which the paragraph stands
    for line in (P / f'parts-v{v}' / '05-results.md').read_text(encoding='utf-8').splitlines():
        m = re.match(r'\*(\d)\)\s*([^:*]+)', line)
        if m:
            g = f'group {m.group(1)} ({m.group(2).strip()})'
        if line.startswith('#'):
            g = None
        for sid in re.findall(r'\{\{STUDY:(\w+)\}\}', line):
            group[sid] = g
    index = {}
    for k, n in num.items():
        f = SHEETS / f'{k}.json'
        if not f.exists():
            continue
        sh = json.loads(f.read_text(encoding='utf-8'))
        tag = f'[{n}]'
        pat = re.compile(r'\[' + str(n) + r'\](?!\d)')
        has = lambda line: bool(pat.search(line)) or any(int(a) <= n <= int(b) for a, b in re.findall(r'\[(\d+)\]\s*[–-]\s*\[(\d+)\]', line))
        prose, rows = [], []
        heading = ''
        for doc, text in (('paper', paper), ('supporting document', supp)):
            for line in text.split('\n'):
                if line.startswith('#'):
                    heading = line.strip('# ').strip()
                if line.startswith('Table:'):
                    heading = line[6:].strip()
                if not has(line):
                    continue
                if line.startswith('|'):
                    rows.append(f'- {doc} · {heading[:90]} · {line.strip()[:700]}')
                elif doc == 'paper':
                    for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])', line):
                        if pat.search(s):
                            prose.append(f'- ({heading[:40]}) {s.strip()}')
        lines = [f'# Fact-check packet: {k}, cited as {tag} in V{v} ({sh.get("kind", "")})', '',
                 f'Title: {sh.get("title", "")}', '',
                 f'Fig. 7 (main role of the blockchain): {group.get(k) or "not a design paragraph of Section IV-B"}', '',
                 '## 1. The study\'s own paragraph (source text; [@key] are citations, ⟦…⟧ evidence markers)', '',
                 studies.get(k, '(no paragraph of its own)'), '',
                 '## 2. Every other sentence of the paper that cites it', ''] + (prose or ['(none)']) + [
                 '', '## 3. Every table row and counted category, in the paper and the supporting document, that includes it',
                 '(A count row lists the reference numbers of every study behind the count; this study is ' + tag + '.)', ''] + (rows or ['(none)']) + [
                 '', '## 4. The extraction record (every answer, its tags and its pages)', '']
        for a, x in sh['answers'].items():
            lines += [f'### {a}', '', str(x.get('answer', '')).strip(), '', 'Tags: ' + json.dumps(x.get('values', {}), ensure_ascii=False), '']
        (OUT / f'{k}.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        index[k] = {'n': n, 'kind': sh.get('kind'), 'rows': len(rows), 'prose': len(prose)}
    (OUT.parent / 'index.json').write_text(json.dumps(index, indent=1), encoding='utf-8')
    print(len(index), 'packets;', sum(1 for v in index.values() if v['kind'] == 'primary'), 'designs,',
          sum(1 for v in index.values() if v['kind'] != 'primary'), 'other')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
