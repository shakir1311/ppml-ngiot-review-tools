#!/usr/bin/env python3
"""Scan the prose of a built version of the PPML review for the writing rules of 15 October 2026 (CLAUDE.md): banned words;
conversational forms (the global rule of 9 December 2026);
preambles ("In this section", "This section"); contrastive pivots ("not X, but Y", "it is not X, it is Y"); rhetorical
questions followed by an instruction; three sentences in a row of about the same length (within 15%); groups of three
single words joined "A, B and C"; "moreover", "furthermore" and "in addition" above about two per 1,000 words (allowed
since 9 December 2026, used sparingly). Tables, captions, headings, references and the front matter are left out. Each line
printed names the section and quotes our own sentence. Usage: python3 scripts/paper_ppml/style_check.py <version>
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = ROOT / 'myliteraturereviewpaper' / 'ppml2026' / 'build'
BANNED = re.compile(r'\b(delv\w*|tapestr\w*|testament|paramount|leverag\w*|multifaceted|bolster\w*|in conclusion)\b', re.I)
PIVOT = re.compile(r"\b(it is|this is|that is|it's|that's) not [^.;]{2,60}?,? (it is|it's|but)\b|\bnot (only|just|merely) [^.;]{2,60}?,? but (also )?\b", re.I)
PREAMBLE = re.compile(r'^(In this (section|paper|article|review)|This (section|paper|article) (will|describes|presents|discusses))', re.I)
TRIAD = re.compile(r'\b(\w+), (\w+),? and (\w+)\b')
# conversational forms (the author's global rule of 9 December 2026: never write in a conversational style; Dr Rathore's comment
# that the writing read as conversational rather than academic)
CONVERSATIONAL = re.compile(r"\b(lets?|letting|hides?|hidden|hiding|has to|have to|had to|is meant to|are meant to|was meant to|take over|takes over|go(?:es)? through|one by one|actually|come together|hard to|one way is|how well|is said to|are said to|also said to|a lot|lots of|big|huge|get|gets|got|kind of|sort of|pretty|really|basically|of course|the very|cannot tell|in its own terms|point to one|paid for|rebuild\w*|vouch\w*|well ahead of|turns on|reads? what|read against|decides how|stands under|does not give|is not given|are not given|gives no|too heavy|rarely meet|take two directions|engage with|ran on a PC|on one PC|keeps|drops|better-resourced|does not decide|single out|without saying|it says|under control|ran on|contracts see|add behavioural|carries the)\b", re.I)

def main(v):
    text = (B / f'paper-V{v}.md').read_text(encoding='utf-8')
    body = text.split('\n# References')[0]
    body = body.split('**List of Abbreviations**')[-1]
    sec, out = '', []
    for para in body.split('\n\n'):
        p = para.strip()
        if not p or p.startswith('|') or p.startswith('Table:') or p.startswith('![') or p.startswith('```') or p.startswith('<w:') or p.startswith('{{'):
            continue
        if p.startswith('#'):
            sec = p.lstrip('# ').strip(); continue
        p = re.sub(r'^\d+\. |^- ', '', p)
        p = re.sub(r'\[\d{1,3}\](?:[–-]\[\d{1,3}\])?', '', p)
        sents = [x.strip() for x in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9(])', p) if x.strip()]
        for i, x in enumerate(sents):
            for m in BANNED.finditer(x): out.append((sec, 'banned word', m.group(0), x))
            for m in CONVERSATIONAL.finditer(x): out.append((sec, 'conversational', m.group(0), x))
            if PIVOT.search(x): out.append((sec, 'contrastive pivot', PIVOT.search(x).group(0), x))
            if PREAMBLE.search(x): out.append((sec, 'preamble', '', x))
            if x.endswith('?') and i + 1 < len(sents) and re.match(r'^(Try|Use|Do|Start|Make|Take|Run)\b', sents[i + 1]): out.append((sec, 'hook and answer', '', x))
            for m in TRIAD.finditer(x):
                a, b, c = m.groups()
                if all(len(w) > 2 and w[0].islower() for w in (a, b, c)): out.append((sec, 'group of three', m.group(0), x))
        L = [len(x.split()) for x in sents]
        for i in range(len(L) - 2):
            a, b, c = L[i:i + 3]
            if min(a, b, c) >= 6 and max(a, b, c) <= 1.15 * min(a, b, c):
                out.append((sec, 'three sentences of about the same length', f'{a}/{b}/{c} words', sents[i][:80] + ' …'))
    # connectives allowed since 9 December 2026, used sparingly as in Dr Rathore's papers (at most about two per 1,000 words)
    prose = ' '.join(p for p in body.split('\n\n') if p.strip() and not p.lstrip().startswith(('|', 'Table:', '![', '#')))
    words = len(prose.split()) or 1
    n_add = len(re.findall(r'\b(moreover|furthermore|in addition)\b', prose, re.I))
    if 1000 * n_add / words > 2:
        out.append(('whole paper', 'additive connectives above two per 1,000 words', f'{n_add} in {words} words', 'moreover / furthermore / in addition'))
    for sec, kind, hit, x in out:
        print(f'[{kind}] {sec[:38]:38} | {hit[:40]:40} | {x[:140]}')
    print(f'{len(out)} finding(s)')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '68')
