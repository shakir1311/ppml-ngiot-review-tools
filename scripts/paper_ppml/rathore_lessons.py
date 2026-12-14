#!/usr/bin/env python3
"""Learns from every read as Dr Rathore: collects the corrections of all the reader's reports (build/RATHORE-READ-V<n>[-k].md and their
copies in reads-V<n>/reports/), sorts each into a lesson of the writing rulebook (.claude/skills/write-as-rathore/LESSONS.md) and counts the
lessons per read, so that the writing skill is updated after every read and the trend shows whether the rules prevent the corrections.

Why it exists (the author, 14 December 2026): "can we not create a write as Dr Shailendra so that such errors dont happen to begin with ...
we must continusouly learn and update our writing skill in light of these various Dr Shailendra rounds we had". The reads correct after the
fact; this script turns their corrections into the rules applied while writing (the skill write-as-rathore) and shows, read by read, which
lessons still recur. A correction that matches no lesson is listed as NEW: a rule for it is added to LESSONS.md the same day.

Writes myliteraturereviewpaper/ppml2026/rathore-lessons/CORRECTIONS.json (every correction with its read and lesson) and
COUNTS.md (lessons by read), and prints the trend. Usage: python3 scripts/paper_ppml/rathore_lessons.py
"""
import collections, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT / 'myliteraturereviewpaper' / 'ppml2026'
OUT = P / 'rathore-lessons'

# lesson code -> patterns on the reader's "Problem" (and, for a few, on the sentence); the first lesson that matches is taken. The codes are
# the rules of LESSONS.md; keep the two in step.
LESSONS = [
    ('L13 the actor acts', r"(\ba (design|group|test|framework|study|scheme) (does not|conceals|measures|states|tests|observes|reports) (nothing|anything)|its authors (do|did|measured|test)|its designs (conceal|do)|concerns the verifying party|is not proved; a property|is performed, not trained|a user has no)"),
    ('L07 name and attribute the study', r"(only (as|by) (their )?numbers?|given only as numbers|identified only by their numbers|named by (its|their) authors|named by number only|should be named where it is cited|the term is the authors|authors' own|named without a citation|attribut|is \[\d+\],? the survey|not named until)"),
    ('L02 define at first use', r"(first use of|first time .{0,60}without|appears here for the first time|before (it is|its|being|the paper says|the definition)|is (never|not) defined|never defines|never says what|without (its )?(meaning|definition|learning what|being defined)|undefined|term of the threat model|comes .{0,20}later|definition .{0,40}(later|two sections)|defined only in|without a definition of)"),
    ('L01 one clear referent', r"(referent|nearest (noun|to)|noun nearest|opens on \"?(its|this|these)|opens the sentence without a noun|names no|\"which\" (attaches|can attach|makes)|second \"which\"|which\" attaches|can (mean|refer to)|has not been introduced|definite article|stands for (two|three)|two \"it\"s|\"(it|its|they|their|them|these|this|these designs|the others?)\"|without a noun|no \"designs\" has been named|used before any|has no noun|no noun to refer|refers back two sentences|name the set)"),
    ('L14 one name per thing', r"(one set of names|second name for|defines .{0,60}then defines|in the same words|take \[\d+\] for \[\d+\]|two frameworks of|a reader may take (it|them) for (another|two)|one scale)"),
    ('L03 one claim per sentence', r"(\b(two|three|four) (claims|findings|statements|limitations|separate findings)\b|carr(y|ies|ying) (two|three|four)|\b\d{2} words\b|joined by semicolons|packed into one sentence|share one sentence|separate claim|three more limitations follow)"),
    ('L04 no contradiction across places', r"(contradict|reads as a contradiction|clash|inconsisten|disagrees? with|does not match|elsewhere .{0,40}(says|states|gives)|the opposite of the|seems to ask|announces three questions|the text and the figure|implies that only|limits .{0,40} while this sentence)"),
    ('L15 one reading only', r"(can be read as|ambigu|parse (it )?twice|commas allow|elliptical|does not fit the structure|reads at first as|catches the reader|reads as \"|can mean that|reads as (three|a secret|an?) )"),
    ('L05 academic register', r"(conversational|idiom|intensifier|colloquial|informal|plain form|lacks its preposition)"),
    ('L06 read every figure and table', r"(never reads?|is not read|not discussed|never discussed|the figure that carries|rests on (fig|table)|which the text (introduces|never)|the image counts)"),
    ('L16 say what a finding means', r"(does not say what (the finding|it) means|without what it means|not related to the claim|needs its contrast|its consequence is not said|what the finding means)"),
    ('L08 exact counts and scope', r"(exact number|the text contains the exact|true of the proportion|unaccounted|presents the list as complete|\"several\"|\"the designs\" implies|overstat|understat|count(s|ed)? (only|includes)|leave[s]? \d+ of|term of comparison|comparison stated|drops the third category|larger total needs|does not illustrate the claim|counts \d+ designs|cannot show that|fits .{0,30} but not|cannot find the|closest to what)"),
    ('L09 tense and voice', r"(present tense|past tense|\btense\b|passive|active voice|completed research activity|indicative)"),
    ('L10 order and links of the argument', r"(unlinked|link(ed|s)? to the one before|turn from claim|does not follow|follows the second|reads as an example of|topic sentence|opens on (its )?definition|the reason .{0,30}(unstated|semicolon)|the colon presents|buried|\bthus\b|therefore|a related finding)"),
    ('L11 compare, not list, the studies', r"(never compared|not compared|contribution (and limitation )?(is|are) missing|only listed|named nowhere|stops at seven|compares only|tells the reader nothing)"),
    ('L12 absences in one closing sentence', r"(statements? of absence|two absences|gathers? them in one closing|closing sentence)"),
]
COMPILED = [(c, re.compile(p, re.I)) for c, p in LESSONS]


def reports():
    seen, out = set(), []
    key = lambda f: tuple(int(x) for x in re.findall(r'\d+', f.stem)) + ((1,) if '-' not in f.stem.split('V', 1)[1] else ())
    files = list((P / 'build').glob('RATHORE-READ-V*.md')) + list(P.glob('reads-V*/reports/RATHORE-READ-V*.md'))
    for f in sorted(files, key=lambda f: (int(re.search(r'V(\d+)', f.stem).group(1)), int((re.search(r'V\d+-(\d+)', f.stem) or [0, 1])[1]))):
        if f.name in seen or 'SCRIPT' in f.name:
            continue
        seen.add(f.name)
        out.append(f)
    return out


def parse(f):
    t = f.read_text(encoding='utf-8')
    body = t.split('## 3.', 1)[-1].split('## 4.', 1)[0]
    items = re.split(r'\n(?=\d+\.\s)', body)
    out = []
    for it in items:
        g = lambda k: (re.search(r'(?:-\s*)?\**' + k + r':?\**:?\s*(.+?)(?=\n\s*-\s*\**(?:Section|Kind|Sentence|Problem|Correction)\b|\Z)', it, re.S) or [None, ''])[1].strip()
        kind, prob = g('Kind'), g('Problem')
        if kind or prob:
            out.append({'section': g('Section'), 'kind': kind.lower(), 'sentence': g('Sentence'), 'problem': prob, 'correction': g('Correction'),
                        'tag': g('Lesson')})
    return out


def lesson(c):
    m = re.match(r'(L\d\d)', c.get('tag', ''))                  # the reader's own tag (rathore-reader, since V129) comes first
    if m:
        return next((code for code, _ in LESSONS if code.startswith(m.group(1))), m.group(1))
    if c.get('tag', '').upper().startswith('NEW'):
        return 'NEW'
    text = c['problem']
    for code, rx in COMPILED:
        if rx.search(text):
            return code
    return {'register': 'L05 academic register', 'structure': 'L10 order and links of the argument', 'manner': 'L03 one claim per sentence',
            'critical analysis': 'L11 compare, not list, the studies', 'precision': 'L08 exact counts and scope'}.get(c['kind'], 'NEW')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, by_read = [], collections.OrderedDict()
    for f in reports():
        read = f.stem.replace('RATHORE-READ-', '')
        cs = parse(f)
        for c in cs:
            c['read'], c['lesson'] = read, lesson(c)
            rows.append(c)
        by_read[read] = collections.Counter(c['lesson'] for c in cs)
    (OUT / 'CORRECTIONS.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding='utf-8')
    codes = [c for c, _ in LESSONS] + ['NEW']
    md = ['# Corrections of the reads as Dr Rathore, by lesson and read', '',
          'Written by `scripts/paper_ppml/rathore_lessons.py` from every reader report; the lessons are the rules of '
          '`.claude/skills/write-as-rathore/LESSONS.md`. NEW: a correction no lesson covers yet (a rule is added for it).', '',
          '| Lesson | ' + ' | '.join(by_read) + ' | All |', '|---|' + '---|' * (len(by_read) + 1)]
    for code in codes:
        n = [by_read[r].get(code, 0) for r in by_read]
        if sum(n):
            md.append(f'| {code} | ' + ' | '.join(str(x) for x in n) + f' | {sum(n)} |')
    md.append('| **Total** | ' + ' | '.join(str(sum(by_read[r].values())) for r in by_read) + f' | {len(rows)} |')
    new = [r for r in rows if r['lesson'] == 'NEW']
    if new:
        md += ['', '## Corrections no lesson covers yet', ''] + [f"- {r['read']}, {r['section']}: {r['problem'][:220]}" for r in new]
    (OUT / 'COUNTS.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(f'{len(rows)} corrections from {len(by_read)} reads; per read: ' + ', '.join(f'{r} {sum(c.values())}' for r, c in by_read.items())
          + f'; not covered by a lesson: {len(new)}')
    for code in codes:
        n = sum(by_read[r].get(code, 0) for r in by_read)
        if n:
            print(f'  {code}: {n}')


if __name__ == '__main__':
    main()
