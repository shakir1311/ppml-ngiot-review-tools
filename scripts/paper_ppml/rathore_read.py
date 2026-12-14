#!/usr/bin/env python3
"""Reads a built version of the paper (or any formal text) sentence by sentence against the countable part of Dr Shailendra Rathore's
manner and writes every finding with the sentence quoted and, where the change is mechanical, the corrected form (the author, 13 December
2026: "if this read as Dr Shailendra can be made as a script that will be even better").

The script is the first half of the read "as Dr Shailendra" (skill `read-as-rathore`, agent `rathore-reader`): it checks what can be
checked without understanding the text, the same way on every run, against the bands and rules of the style guide
(Docs/RATHORE-WRITING-STYLE-GUIDE-2026-12-13.html). The second half, whether he would understand each sentence and whether the argument
holds, needs a reader and is done by the agent, which runs this script first.

Checks, per sentence: a figure or table cited in a closing parenthesis (with the sentence rewritten as "As shown in Fig. X, …"); an
opening "It", "They", "This", "These" or "Those" without a noun (a referent to name); "two of them", "the others" and the like; the
style checker's conversational and banned words, contrastive pivots and preambles; "namely" (his form is "(i.e., …)"); "X [n], for
example, …" (his form is "For instance, X [n] …"); sentences over 60 words; four or more numbers in one sentence; American spellings;
contractions and questions. Per paragraph: runs of three or more sentences of ten words or fewer, and more than one statement of absence
in a study paragraph. Per section: the share of sentences opening with "The" and the rates of "however" and "therefore/thus". For the
whole text: the measures of rathore_style.py against the guide's bands, and the rates of his phrases.

Usage: python3 scripts/paper_ppml/rathore_read.py <version | path to a .md, .txt or .html file>
Writes build/RATHORE-SCRIPT-READ-V<n>.md (or <file>.rathore-read.md beside another text) and prints the counts.
"""
import collections, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rathore_style as RS                                     # noqa: E402
from style_check import BANNED, CONVERSATIONAL, PIVOT, PREAMBLE  # noqa: E402

# The guide's target bands (Section 1); a measure outside its band is reported.
BANDS = {'sentence length': (25, 29), '<=8 words': (0.03, 0.05), '>=35 words': (0.15, 0.24), 'reading ease': (24, 35),
         'numbers/sentence': (0, 1.4), 'passive': (0.25, 0.35), 'however': (1.0, 1.3), 'therefore/thus': (0.6, 1.2),
         'pointers': (2.5, 3.6), 'examples': (2.5, 3.6)}
PHRASES = {'such as': r'\bsuch as\b', 'including': r'\bincluding\b', '(i.e., …)': r'\bi\.e\.', 'for example': r'[Ff]or example',
           'For instance': r'[Ff]or instance', 'Similarly': r'\bSimilarly\b', 'On the other hand': r'[Oo]n the other hand',
           'As shown in / is depicted in / Fig. X shows': r'[Aa]s (?:shown|illustrated|depicted) in (?:Fig|Table)|(?:Fig|Table)\.? ?[0-9IVX]+(?:\([a-z]\))? (?:shows|illustrates|depicts|summari[sz]es|lists|compares|grades)'}
HIS = {'such as': 2.91, 'including': 0.53, '(i.e., …)': 1.09, 'for example': 0.27, 'For instance': 0.31, 'Similarly': 0.31,
       'On the other hand': 0.31, 'As shown in / is depicted in / Fig. X shows': 1.31}
PROTECT = re.compile(r'\b(et al|e\.g|i\.e|Fig|Figs|Eq|vs|cf|No|Ref|approx)\.')
SPLIT = re.compile(r'(?<=[.!?])\s+(?=[A-Z\[(*“"])')
PAREN_PTR = re.compile(r'\s*\(((?:Fig|Figs|Table)\.? ?[0-9IVX]+(?:\([a-z]\))?(?:(?:,| and) ?(?:\([a-z]\)|[0-9IVX]+))*)\)(?=[.;,])')
VAGUE_OPEN = re.compile(r'^(?:It|They|Them)\b|^(?:This|These|Those) (?:is|are|was|were|has|have|had|can|could|may|might|shows?|means?|does|did|'
                        r'would|will|leads?|makes?|suggests?|indicates?|explains?|implies|reflects?|matters?)\b')
VAGUE_PHRASE = re.compile(r'^(?:\S+ ){0,5}?(?:one|two|three|four|five|six|some|several|most|many|few|all|none|each) of them\b|\bthe others\b|\bthe other designs\b(?! (?:that|of|which|whose))')
ABSENCE = re.compile(r'(?:does|do|did) not (?:state|describe|specify|name|report)|\bnot stated\b|\bnot specified\b|\bnot described\b|\bleaves? [^.]{0,60}(?:unspecified|undescribed|unclear|open)\b|\breports? no\b|\bstates? no\b|\bdescribes? no\b|\bnames? neither\b|\bstates? neither\b')
AMERICAN = re.compile(r'\b\w+(?:iz(?:e|es|ed|ing|ation|ations|er|ers)|yz(?:e|es|ed|ing))\b')
NOT_AMERICAN = {'size', 'sizes', 'sized', 'seize', 'seized', 'prize', 'prizes', 'resize', 'resized', 'capsize', 'oversized', 'downsized'}
# V129: checks learned from the reads (the rulebook .claude/skills/write-as-rathore/LESSONS.md; each finding names its lesson)
IDIOMS = re.compile(r"\b(open to attack|by far|at the price of|did not settle|like every other|reach(?:es|ed)? the contract|asked (?:which|whether|how)|"
                    r"would keep|what can go wrong|in the clear|noised|go wrong|does not see|do not see|(?:is|are) kept with|checks the quality|cannot be bothered|for free|under the hood|in a nutshell|"
                    r"the bottom line|a lot of|lots of|kind of|sort of|pretty much|big deal|so-called)\b", re.I)
ACTOR = re.compile(r"\b(?:this|the|each|a|that) (?:group|design|framework|scheme|test|study's design) (?:measured|tested|reported|states|stated|"
                   r"observes|observed|reports|measures|tests)\b", re.I)
UNNAMED_CITES = re.compile(r"\b(?:two|three|four|five|six|seven|eight|nine|several|both)\s+(?:designs|surveys|studies)\b(?![^.]{0,60}\bthose of\b)"
                           r"[^.]{0,80}?(?:\[\d+\]\s*){2,}")
NUMBER = re.compile(r'(?<![A-Za-z\[-])\d[\d,.]*%?(?![A-Za-z\]])')
NUM_EXEMPT = re.compile(r'\b(?:19|20)\d\d\b|\[\d+(?:[,–-]\s?\d+)*\]|(?:Fig|Figs|Table|Section|Sections)\.? ?[0-9IVX]+(?:-[A-G])?(?:\([a-z]\))?|\b(?:RQ|QA|SQ)\d\b|\b[56]G\b|\bB5G\b|PRISMA 2020|⟦[^⟧]*⟧')
MARKER = re.compile(r'\s*⟦[^⟧]*⟧')


def sentences(par):
    p = PROTECT.sub(lambda m: m.group(1).replace('.', '§') + '§', par)
    return [s.replace('§', '.').strip() for s in SPLIT.split(p) if s.strip()]


def units(md):
    """(section, paragraph text) in order: the abstract, then every paragraph of the body up to the references; tables, figures and
    headings are left out, run-in headings removed; a study paragraph of Section IV-B is labelled by its first words."""
    out, sec = [], 'front'
    m = re.search(r'^\*\*Abstract\*\* — (.+)$', md, re.M)
    if m:
        out.append(('Abstract', m.group(1)))
    body = md.split('\n# References')[0]
    start = body.find('\n# ')
    for block in re.split(r'\n\s*\n', body[start:] if start >= 0 else body):
        b = block.strip()
        if not b:
            continue
        if b.startswith('#'):
            line = b.splitlines()[0]
            h = re.match(r'^(#+) (.+)$', line)
            if h:
                if len(h.group(1)) == 1:
                    top = re.match(r'([IVX]+)\.', h.group(2))
                    sec = top.group(1) if top else h.group(2)
                else:
                    sub = re.match(r'([A-G])\.', h.group(2))
                    sec = (sec.split('-')[0] + '-' + sub.group(1)) if sub else sec
            rest = '\n'.join(b.splitlines()[1:]).strip()
            if not rest:
                continue
            b = rest
        if b.startswith(('|', '![', 'Table:', '---', '*†', '**List', ':::', '{{')):
            continue
        b = re.sub(r'^\*(?:\d+\) )?[^*]+[.:]\*\s+', '', b)
        label = sec
        if sec == 'IV-B' and re.match(r'^[A-Z][\w.\- ]{0,60}?(?: et al\.)? \[\d+\]', b):
            label = 'IV-B, ' + ' '.join(b.split()[:4])
        out.append((label, b.replace('\n', ' ')))
    return out


def lower_first(s):
    return s if re.match(r'^[A-Z]{2}|^[A-Z][a-z]*[A-Z]|^(?:I|IoT|NG-IoT|FL|ZKP|HE|DP)\b', s) else s[:1].lower() + s[1:]


def read(md):
    findings, sec_sents = [], collections.defaultdict(list)
    for sec, par in units(md):
        ss = sentences(par)
        short_run = []
        absences = 0
        for s in ss:
            plain = MARKER.sub('', s)
            words = plain.split()
            n = len(words)
            sec_sents[sec.split(',')[0]].append(plain)
            add = lambda kind, problem, fix='': findings.append((sec, kind, s, problem, fix))
            m = PAREN_PTR.search(plain)
            if m:
                rest = (plain[:m.start()] + plain[m.end():]).strip()
                add('manner', 'figure or table cited in a closing parenthesis; he reads it in the running text',
                    f'As shown in {m.group(1)}, {lower_first(rest)}')
            if VAGUE_OPEN.search(plain):
                add('clarity', 'the sentence opens on a pronoun without a noun; name the referent (the study, the design or the party)')
            for mv in VAGUE_PHRASE.finditer(plain):
                v = re.search(r'\w+ of them|the others|the other designs', mv.group(0)).group(0)
                add('clarity', f'"{v}" without a named referent; name the studies or parties')
            for rx, what in ((CONVERSATIONAL, 'conversational'), (BANNED, 'banned word')):
                for w in {x if isinstance(x, str) else x[0] for x in rx.findall(plain)}:
                    add('register', f'{what}: "{w}"')
            if PIVOT.search(plain):
                add('register', 'contrastive pivot ("not X but Y"); state the point directly')
            if PREAMBLE.search(plain) and sec not in ('VII', 'Abstract'):
                add('register', 'preamble; open on the content')
            if re.search(r"\b\w+'(?:t|s|re|ve|ll|d)\b", plain) and re.search(r"\b(?:don|doesn|isn|aren|can|won|it|that|there)'", plain):
                add('register', 'contraction')
            if plain.rstrip().endswith('?') and sec not in ('III-A',):
                add('register', 'question in the running text; state the point')
            if re.search(r'\bnamely\b', plain):
                add('manner', '"namely"; his form is "(i.e., …)"', re.sub(r',? namely ([^.;]+?)(?=[,;.]| rather| and whether)', r' (i.e., \1)', plain, count=1))
            fm = re.match(r'^(.{2,90}?\]), for example, (.+)$', plain)
            if fm:
                lead = lower_first(fm.group(1))
                sep = ', ' if re.match(r'(?:in|on|at|for|among|under|across|within|with) ', lead) else ' '
                add('manner', '"X [n], for example, …" (acceptable where the case is a named study; his commoner form is "For instance, …")',
                    f'For instance, {lead}{sep}{fm.group(2)}')
            if n > 60:
                add('manner', f'{n} words; split where the sentence carries two claims')
            enumerated = re.search(r'(?:^|[\s(:])[1-9]\)\s', plain) or re.search(r'\bin the (?:second|third)\b', plain, re.I) or \
                (':' in plain and ';' in plain and plain.index(':') < plain.index(';') and re.search(r';\s+and\s', plain))   # a list after a colon
            if not enumerated and (plain.count(';') >= 2 or (plain.count(';') == 1 and n > 45)):
                add('manner', 'L03: clauses joined by semicolons; one claim per sentence')
            REL = r',\s+which\b(?!\s+(?:data|part(?:y|ies)|attacks?|designs?|threats?|stud(?:y|ies)|surveys?|ones?|of)\b)'   # not "which data …"
            if len(re.findall(REL, plain)) >= 2 or re.search(REL + r'[^.]{0,80}\band which\b(?!\s+(?:data|part(?:y|ies)|attacks?|threats?)\b)', plain):
                add('clarity', 'L01: two "which" clauses; check what each attaches to, or restructure')
            for w in {m.group(0) for m in IDIOMS.finditer(plain)}:
                add('register', f'L05: idiom or conversational phrase "{w}" (see the rulebook for the academic form)')
            if ACTOR.search(plain):
                add('precision', 'L13: a group, design, framework or test as the actor; its authors or its parties act')
            if UNNAMED_CITES.search(plain):
                add('clarity', 'L07: studies cited by number only; name them by their authors ("those of X et al. [n] and Y et al. [m]")')
            nums = NUMBER.findall(NUM_EXEMPT.sub(' ', plain))
            if len(nums) >= 4:
                add('precision', f'{len(nums)} numbers in one sentence; leave the counts to a table or figure and state what they mean')
            for w in {w for w in AMERICAN.findall(plain) if w.lower() not in NOT_AMERICAN}:
                add('rule', f'American spelling "{w}"; British spelling is the workspace rule')
            if sec.startswith('IV-B,') and ABSENCE.search(plain):
                absences += 1
            short_run = short_run + [s] if n <= 10 else []
            if len(short_run) == 3:
                add('manner', 'three sentences of ten words or fewer in a row; he joins related facts into one sentence')
        if absences > 1:
            findings.append((sec, 'manner', ss[0][:120] + ' …', f'{absences} sentences state an absence; gather them in one closing sentence', ''))
    return findings, sec_sents


def section_rates(sec_sents):
    rows = []
    for sec, ss in sec_sents.items():
        text = ' '.join(ss)
        w = len(re.findall(r"[A-Za-z][A-Za-z'-]*", text))
        if w < 250 or len(ss) < 8:
            continue
        the = sum(1 for s in ss if s.split()[:1] == ['The']) / len(ss)
        how = 1000 * len(re.findall(r'\b[Hh]owever\b', text)) / w
        thf = 1000 * len(re.findall(r'\b(?:[Tt]herefore|[Tt]hus|[Cc]onsequently)\b', text)) / w
        rows.append((sec, len(ss), w, the, how, thf))
    return rows


def main(arg):
    f = pathlib.Path(arg)
    if f.suffix.lower() in ('.md', '.txt', '.html', '.htm') and f.exists():
        md = f.read_text(encoding='utf-8')
        if f.suffix.lower() in ('.html', '.htm'):
            md = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', md)
            md = re.sub(r'(?i)</(p|li|h[1-6]|tr|div)>', '\n\n', md)
            md = re.sub(r'<[^>]+>', ' ', md)
        out, name = f.with_name(f.stem + '.rathore-read.md'), f.name
    else:
        md = (RS.B / f'paper-V{arg}.md').read_text(encoding='utf-8')
        out, name = RS.B / f'RATHORE-SCRIPT-READ-V{arg}.md', f'V{arg}'
    findings, sec_sents = read(md)
    prose = RS.md_prose(md.split('\n# References')[0])
    m = RS.measure(prose)
    wc = len(re.findall(r"[A-Za-z][A-Za-z'-]*", prose))
    L = [f'# Read as Dr Rathore, the countable part: {name}', '',
         'Written by `scripts/paper_ppml/rathore_read.py` against `Docs/RATHORE-WRITING-STYLE-GUIDE-2026-12-13.html`. It checks what can be checked',
         'without understanding the text; whether he would follow each sentence is the reader\'s part (`.claude/agents/rathore-reader.md`).', '',
         '## Measures against the guide\'s bands', '', '| Measure | Text | Band | |', '|---|---|---|---|']
    for k, (lo, hi) in BANDS.items():
        v = m[k]
        fmt = (lambda x: f'{x:.0%}') if k in ('<=8 words', '>=35 words', 'passive') else (lambda x: f'{x:.1f}')
        L.append(f'| {k} | {fmt(v)} | {fmt(lo)} to {fmt(hi)} | {"" if lo <= v <= hi else "outside"} |')
    L += ['', '## His phrases (per 1,000 words)', '', '| Phrase | Text | His papers |', '|---|---|---|']
    for k, rx in PHRASES.items():
        L.append(f'| {k} | {1000 * len(re.findall(rx, prose)) / wc:.2f} | {HIS[k]:.2f} |')
    L += ['', '## Sections', '', '| Section | Sentences | Words | Opening "The" (his 15%) | "however" (band 1.0 to 1.3) | "therefore/thus" (band 0.6 to 1.2) |',
          '|---|---|---|---|---|---|']
    for sec, n, w, the, how, thf in section_rates(sec_sents):
        L.append(f'| {sec} | {n} | {w} | {the:.0%}{" ↑" if the > 0.2 else ""} | {how:.1f}{" ↑" if how > 1.3 else ""} | {thf:.1f}{" ↑" if thf > 1.2 else ""} |')
    kinds = collections.Counter(k for _, k, *_ in findings)
    L += ['', f'## Findings ({len(findings)})', '']
    for i, (sec, kind, s, problem, fix) in enumerate(findings, 1):
        L += [f'{i}. **{sec}** · {kind} · {problem}', f'   - Sentence: {s}']
        if fix:
            L.append(f'   - Correction: {fix}')
    out.write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f'{out.relative_to(RS.ROOT) if out.is_relative_to(RS.ROOT) else out}: {len(findings)} findings '
          f'({", ".join(f"{k} {v}" for k, v in kinds.most_common()) or "none"}); measures outside their bands: '
          f'{", ".join(k for k, (lo, hi) in BANDS.items() if not lo <= m[k] <= hi) or "none"}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
