#!/usr/bin/env python3
"""Measures the writing of a built version of the review against Dr Shailendra Rathore's papers, so that each style round can be judged
by the same numbers (the author, 13 December 2026: "let us now just work on improving the writing and matching his writing style").

Reads the verified texts of his first-author papers in supervisorcorpus/papers/SV-RATHORE-* (fourteen papers, 2017 to 2023, from the
author's collection SuperPapers/Shailendra Rathore/; the 2026 chapter he wrote with the author is shown apart and left out of the yardstick)
and build/paper-V<n>.md, and prints for each: sentence length (mean; shares of sentences of eight words or
fewer and of 35 or more), Flesch reading ease, numbers per sentence, passive sentences, "we"/"our", linking words, pointers to a Section,
Fig. or Table, parentheses, statements of absence ("does not state", "not specified"), and examples ("for example", "such as"), each per
1,000 words. The paper is measured as a whole and by part: the Introduction, the design paragraphs of Section IV-B, the answers to the
research questions (Sections IV-C to IV-G), the Discussion and the Limitations. Any other text (a plan, a proposal, a report, a section
drafted elsewhere) is measured as a whole when its path is given (Markdown or plain text; HTML is reduced to its text), so that every piece of
formal writing can be held to the same yardstick (`Docs/RATHORE-WRITING-STYLE-GUIDE-2026-12-13.html`). Sentence boundaries in the
supervisor's texts come from PDF extraction and are approximate.

Usage: python3 scripts/paper_ppml/rathore_style.py [<version> | <path to a .md, .txt or .html file> …] [--per-paper]
"""
import pathlib, re, statistics, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SV = ROOT / 'supervisorcorpus' / 'papers'
B = ROOT / 'myliteraturereviewpaper' / 'ppml2026' / 'build'
FIRST_AUTHOR = {'SV-RATHORE-2017': 2017, 'SV-RATHORE-2017-XSS': 2017, 'SV-RATHORE-2018-FUZZY': 2018, 'SV-RATHORE-2018-IKP': 2018,
                'SV-RATHORE-2018-SSL': 2018, 'SV-RATHORE-2018-SPAM': 2018, 'SV-RATHORE-2019-BLOCKDEEPNET': 2019, 'SV-RATHORE-2019-BLOCKSECIOTNET': 2019,
                'SV-RATHORE-2019-DEEPCACHNET': 2019, 'SV-RATHORE-2020-COGSCI': 2020, 'SV-RATHORE-TII-2021': 2021, 'SV-RATHORE-2021-5GIOT': 2021,
                'SV-RATHORE-2021-NEUROFATH': 2021, 'SV-RATHORE-2023-MEC': 2023}
APART = {'SV-RATHORE-2026-IOA': 'with the author, 2026'}
PERIODS = {'2017-2018': (2017, 2018), '2019-2020': (2019, 2020), '2021-2023': (2021, 2023)}
PAPERS = list(FIRST_AUTHOR)


def pdf_body(t):
    t = re.sub(r'-\n(\w)', r'\1', t)
    t = re.sub(r'\s*\n\s*', ' ', t)
    refs = list(re.finditer(r'\b(REFERENCES|References)\b', t))
    if refs:
        t = t[:refs[-1].start()]
    a = re.search(r'\b(Abstract|ABSTRACT)\b', t)
    return t[a.start():] if a else t


def md_prose(t):
    keep = [ln for ln in t.split('\n') if ln.strip() and not ln.startswith(('|', '!', 'Table:', '#', '---', 'title:', 'author:', '*†', '**List'))]
    keep = [re.sub(r'^\*(?:\d+\) )?[^*]+[.:]\*\s+', '', ln) for ln in keep]          # run-in headings are headings, not sentences
    return re.sub(r'\*', '', ' '.join(keep))


def syllables(w):
    g = re.findall(r'[aeiouy]+', w.lower())
    return max(1, len(g) - (1 if w.lower().endswith('e') and len(g) > 1 else 0))


def measure(t):
    t = re.sub(r'\bet al\.', 'et al', t)
    t = re.sub(r'\b(e\.g|i\.e|Fig|Eq|Sect|vs|cf|no|Ref)\.', r'\1', t)
    ss = [s for s in re.split(r'(?<=[.!?])\s+(?=[A-Z\[(])', t) if len(s.split()) >= 3]
    if not ss:
        return None
    lens = [len(s.split()) for s in ss]
    n_words = sum(lens)
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", t)
    k = lambda pat: 1000 * len(re.findall(pat, t)) / n_words
    return {
        'words': n_words,
        'sentence length': statistics.mean(lens),
        '<=8 words': sum(x <= 8 for x in lens) / len(lens),
        '>=35 words': sum(x >= 35 for x in lens) / len(lens),
        'reading ease': 206.835 - 1.015 * (len(words) / len(ss)) - 84.6 * (sum(syllables(w) for w in words) / len(words)),
        'numbers/sentence': sum(len(re.findall(r'\b\d[\d,.]*%?', s)) for s in ss) / len(ss),
        'passive': sum(1 for s in ss if re.search(r'\b(is|are|was|were|be|been|being)\s+(\w+ly\s+)?\w+(ed|en)\b', s)) / len(ss),
        'we/our': k(r'\b(?:[Ww]e|[Oo]ur|[Uu]s)\b'),
        'however': k(r'\b[Hh]owever\b'),
        'therefore/thus': k(r'\b(?:[Tt]herefore|[Tt]hus|[Cc]onsequently)\b'),
        'pointers': k(r'\b(?:Section|Fig|Table)s?\b'),
        'parentheses': k(r'\('),
        'absences': k(r'(?:does|do|did) not (?:state|describe|specify|name|report)|not stated|not specified|not described'),
        'examples': k(r'\b(?:e\.g|such as|for example|For example)\b'),
    }


def parts_of(md):
    full = md.split('\n# References')[0]
    get = lambda a, b: full.split(a, 1)[1].split(b, 1)[0] if a in full else ''
    return {
        'whole paper': md_prose(full),
        'Introduction': md_prose(get('# I. Introduction', '# II. Background')),
        'design paragraphs (IV-B)': md_prose(get('## B. Classification of the Designs', '## C. RQ1')),
        'answers to the RQs (IV-C to IV-G)': md_prose(get('## C. RQ1', '# V. Discussion')),
        'Discussion': md_prose(get('# V. Discussion', '# VI. Limitations')),
        'Limitations': md_prose(get('# VI. Limitations', '# VII. Conclusion')),
    }


COLS = ['sentence length', '<=8 words', '>=35 words', 'reading ease', 'numbers/sentence', 'passive', 'we/our', 'however', 'therefore/thus',
        'pointers', 'parentheses', 'absences', 'examples']


def row(name, m):
    cells = []
    for c in COLS:
        v = m[c]
        cells.append(f'{v:4.0%}' if c in ('<=8 words', '>=35 words', 'passive') else f'{v:5.1f}')
    return f'{name:38s} ' + ' '.join(f'{x:>7s}' for x in cells)


def text_of(p):
    return pdf_body((SV / p / 'text' / 'full.txt').read_text(encoding='utf-8'))


def main(versions, per_paper=False):
    print(f"{'':38s} " + ' '.join(f'{c[:7]:>7s}' for c in COLS))
    print(row(f'Dr Rathore, {len(PAPERS)} first-author papers', measure(' '.join(text_of(p) for p in PAPERS))))
    for name, (a, b) in PERIODS.items():
        print(row(f'  his papers {name}', measure(' '.join(text_of(p) for p, y in FIRST_AUTHOR.items() if a <= y <= b))))
    if per_paper:
        for p, y in FIRST_AUTHOR.items():
            print(row(f'    {p[11:] or p} ({y})', measure(text_of(p))))
        for p, why in APART.items():
            print(row(f'  apart: {p[11:]} ({why})', measure(text_of(p))))
    for v in versions:
        f = pathlib.Path(v)
        if f.suffix.lower() in ('.md', '.txt', '.html', '.htm') and f.exists():
            raw = f.read_text(encoding='utf-8')
            if f.suffix.lower() in ('.html', '.htm'):
                raw = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', raw)
                raw = re.sub(r'(?i)</(p|li|h[1-6]|tr|div)>', '\n', raw)
                raw = re.sub(r'<[^>]+>', ' ', raw)
            m = measure(md_prose(raw))
            if m:
                print(row(f.name[:38], m))
            continue
        md = (B / f'paper-V{v}.md').read_text(encoding='utf-8')
        for name, text in parts_of(md).items():
            m = measure(text)
            if m:
                print(row(f'V{v} {name}', m))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--per-paper']
    main(args, per_paper='--per-paper' in sys.argv)
