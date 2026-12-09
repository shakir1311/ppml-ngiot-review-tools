#!/usr/bin/env python3
"""Marks the writing patterns of the humanizer rules in the prose of a version, and guards a reworded version against any change of fact: every paragraph must keep its numbers, citations, count tokens and evidence markers.

The author, 8 December 2026, after a test run of the humanizer skill (github.com/blader/humanizer, MIT, kept in
third-party/humanizer/; Docs/HUMANIZER-TEST-RUN-2026-12-08.html): "yes drop that rule and make V105". The rules are applied by
Claude, inside the supervisory committee's academic register; this script does the two mechanical parts.

tells <n>          lists, per part file and per study paragraph of parts-v<n>/ and studies-v<n>/, the sentences that carry a pattern
                   of SKILL.md that a script can see (contrasts of the not-X-but-Y kind, stock AI words, inflated significance,
                   shallow -ing phrases, avoided "is"/"has", vague association, stacked qualifiers, staged run-ups, em dashes),
                   with the pattern's number in SKILL.md. Triads and rhythm are left to style_check.py and to reading.
guard <prev> <n>   compares parts-v<prev>/ with parts-v<n>/ and studies-v<prev>/ with studies-v<n>/: for every file (and every
                   study paragraph) the multisets of {{N:}}, {{C:}}, {{FIG:}}, {{TAB:}}, {{STUDY:}} and {{LIST:}} tokens, [@key]
                   numbers must be equal, the same [@key] citations and ⟦…⟧ markers must be present (a split sentence may repeat one), and every
                   number that sat in a sentence directly before a marker must still sit in a sentence directly before that marker. Prints every difference; exit code 1 when there is one.

long <n> [words]   lists the sentences of more than 30 words (or [words]), which academic-humanizer's Layer 2.11 splits
                   (github.com/AIScientists-Dev/academic-humanizer, MIT, kept in third-party/academic-humanizer/; V106).

Usage: python3 scripts/paper_ppml/humanizer_check.py tells <n>
       python3 scripts/paper_ppml/humanizer_check.py long <n> [words]
       python3 scripts/paper_ppml/humanizer_check.py guard <prev> <n>
"""
import collections
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PPML = ROOT / 'myliteraturereviewpaper' / 'ppml2026'
TELLS = [
    ('1 not X but Y', r"\bnot (?:just|only|merely)\b|\brather than\b|\bnot\b[^.;:]{0,50}\bbut\b|\bit is not\b"),
    ('3 deep-sounding saying', r"\bat its core\b|\bin reality\b|\bthe real question\b|\bfundamentally\b|\bthe heart of\b|\bwhat really matters\b"),
    ('4 staged run-up', r"\bthe remainder of this (?:paper|article)\b|\bis organi[sz]ed as follows\b|\blet us\b|\bthe part that\b|\bhere is\b"),
    ('5 arguing with no one', r"\bto be clear\b|\bthis is not to say\b|\bone might\b|\bit would be easy\b"),
    ('8 dash', r" — |—"),
    ('9 stacked qualifiers', r"\bcould potentially\b|\bmay possibly\b|\bmight arguably\b|\bit is also possible\b"),
    ('12 stock AI word', r"\b(?:additionally|crucial|delve|enhance[sd]?|garner|highlight(?:s|ed|ing)?|interplay|intricate|key(?= [a-z]+(?:s|ion|ment|ty|ge)\b)|landscape|meticulous(?:ly)?|pivotal|robust|showcas\w*|tapestry|testament|underscor\w*|valuable|vibrant|align(?:s|ed)? with|bolster\w*|enduring|furthermore|moreover|notably|comprehensive|leverag\w*|seamless\w*|holistic)\b"),
    ('13 inflated significance', r"\bplays? an? (?:key|crucial|pivotal|important|vital) role\b|\bsetting the stage\b|\bevolving landscape\b|\breflects a broader\b|\bmarks? a (?:shift|turning)\b"),
    ('14 vague association', r"\bassociated with\b|\bin connection with\b|\blinked to\b|\btied to\b"),
    ('15 shallow -ing phrase', r",\s(?:highlighting|underscoring|emphasi[sz]ing|ensuring|reflecting|symboli[sz]ing|contributing to|fostering|encompassing|showcasing|demonstrating)\b"),
    ('18 avoided is/has', r"\b(?:serves?|stands?|functions?|operates?) as\b|\bboasts?\b|\brepresents an?\b"),
]
TOKEN = re.compile(r'\{\{(?:N|C|FIG|TAB|STUDY|LIST):\w+\}\}|\[@[\w-]+\]|⟦[^⟧]*⟧')
NUMBER = re.compile(r'(?<![\w@:{])\d[\d,.]*\d(?![\w}])|(?<![\w@:{.-])\d(?![\w}.,])')


def sentences(text):
    s = re.sub(r'\b(e\.g|i\.e|et al|Fig|cf|vs|No|Sect)\.', lambda m: m.group(0).replace('.', '§'), text)
    return [x.replace('§', '.').strip() for x in re.split(r'(?<=[.?!])\s+(?=[A-Z*(“"{])|(?<=⟧)\s+(?=[A-Z*(“"{])|\n+(?=\d+\. |- )', s) if x.strip()]


def files(n):
    parts = sorted((PPML / f'parts-v{n}').glob('0*.md'))
    para = (PPML / f'studies-v{n}' / 'paragraphs.md').read_text(encoding='utf-8')
    studies = {m.group(1): m.group(2).strip() for m in re.finditer(r'(?ms)^### (\w+)\n(.*?)(?=^### |\Z)', para)}
    return {p.name: p.read_text(encoding='utf-8') for p in parts}, studies


def tells(n):
    parts, studies = files(n)
    total = collections.Counter()
    for name, text in list(parts.items()) + [(f'study {k}', t) for k, t in studies.items()]:
        prose = '\n'.join(l for l in text.splitlines() if not l.startswith(('|', '#', '{{')))
        found = []
        for s in sentences(prose):
            plain = re.sub(r'⟦[^⟧]*⟧', '', s)
            hits = [lab for lab, pat in TELLS if re.search(pat, plain, re.I)]
            if hits:
                found.append((hits, plain))
                total.update(hits)
        if found:
            print(f'== {name}: {len(found)} sentence(s)')
            for hits, s in found:
                print(f'   [{"; ".join(hits)}] {s[:220]}')
    print('\n' + ', '.join(f'§{k}: {v}' for k, v in sorted(total.items(), key=lambda kv: int(kv[0].split()[0]))))


def words(sentence):
    """words as a reader counts them: citations, markers and tokens count as nothing, a count token as one word"""
    t = re.sub(r'⟦[^⟧]*⟧|\[@[\w-]+\]|\{\{(?:C|FIG|TAB|STUDY|LIST):\w+\}\}', ' ', sentence)
    t = re.sub(r'\{\{N:\w+\}\}', ' 9 ', t)
    return len(re.findall(r"[\w'’-]+", t))


def long(n, limit=30):
    """the sentences of more than <limit> words (academic-humanizer, Layer 2.11: split them, one idea per sentence)"""
    parts, studies = files(n)
    total = 0
    for name, text in list(parts.items()) + [(f'study {k}', t) for k, t in studies.items()]:
        prose = '\n'.join(l for l in text.splitlines() if not l.startswith(('|', '#', '{{', '---', 'title:', 'author:')))
        found = [(words(s), s) for s in sentences(prose) if words(s) > limit]
        if found:
            total += len(found)
            print(f'== {name}: {len(found)}')
            for w, s in found:
                print(f'   ({w}) {re.sub(r"⟦[^⟧]*⟧", "", s)[:200]}')
    print(f'\n{total} sentence(s) of more than {limit} words')
    return total


def signature(text):
    toks = collections.Counter(TOKEN.findall(text))
    nums = collections.Counter(NUMBER.findall(re.sub(TOKEN, ' ', re.sub(r'\b(?:Section|Sections|Table|Fig\.)\s+[IVX\d]+(?:-[A-H])?', ' ', text))))
    return toks, nums


def marker_numbers(text):
    """each evidence marker with the numbers of the sentences directly before it (the build checks only those sentences); a split
    sentence may repeat its marker, so the numbers are pooled per marker"""
    out = collections.defaultdict(collections.Counter)
    for m in re.finditer(r'⟦[^⟧:]+:[^⟧]*⟧', text):
        before = re.sub(r'(?:⟦[^⟧]*⟧\s*)+$', '', text[:m.start()].rstrip())
        ss = sentences(before)
        sent = ss[-1] if ss else ''
        sent = re.sub(TOKEN, lambda t: t.group(0) if t.group(0).startswith('{{N:') else ' ', sent)
        nums = collections.Counter(NUMBER.findall(sent) + re.findall(r'\{\{N:\w+\}\}', sent))
        out[m.group(0)] |= nums
    return out


def guard(prev, n):
    bad = 0
    (pa, sa), (pb, sb) = files(prev), files(n)
    pairs = [(k, pa.get(k, ''), pb.get(k, '')) for k in sorted(set(pa) | set(pb))]
    pairs += [(f'study {k}', sa.get(k, ''), sb.get(k, '')) for k in sorted(set(sa) | set(sb))]
    for name, a, b in pairs:
        (ta, na), (tb, nb) = signature(a), signature(b)
        diffs = []
        mk = lambda c: {k for k in c if k.startswith(('⟦', '[@'))}      # markers and citations: the same set (a split may repeat one)
        plain = lambda c: collections.Counter({k: v for k, v in c.items() if not k.startswith(('⟦', '[@'))})
        if plain(ta) != plain(tb) or mk(ta) != mk(tb):                  # a marker may be repeated after a split sentence
            diffs.append(f'tokens lost {dict(plain(ta) - plain(tb))} gained {dict(plain(tb) - plain(ta))}; markers lost {mk(ta) - mk(tb)} gained {mk(tb) - mk(ta)}')
        if na != nb:
            diffs.append(f'numbers lost {dict(na - nb)} gained {dict(nb - na)}')
        ma, mb = marker_numbers(a), marker_numbers(b)
        lost = {k: sorted(set(v) - set(mb.get(k, {}))) for k, v in ma.items() if set(v) - set(mb.get(k, {}))}   # presence, not count
        if lost:
            diffs.append(f'numbers no longer directly before their marker: {lost}')
        if diffs:
            bad += 1
            print(f'{name}:\n   ' + '\n   '.join(diffs))
    print(f'{len(pairs)} files and study paragraphs compared; {bad} with a difference')
    return bad


if __name__ == '__main__':
    if sys.argv[1:2] == ['tells'] and len(sys.argv) == 3:
        tells(sys.argv[2])
    elif sys.argv[1:2] == ['long'] and len(sys.argv) in (3, 4):
        long(sys.argv[2], int(sys.argv[3]) if len(sys.argv) == 4 else 30)
    elif sys.argv[1:2] == ['guard'] and len(sys.argv) == 4:
        sys.exit(1 if guard(sys.argv[2], sys.argv[3]) else 0)
    else:
        sys.exit(__doc__)
