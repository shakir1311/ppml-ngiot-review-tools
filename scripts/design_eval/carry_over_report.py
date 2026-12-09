#!/usr/bin/env python3
"""Writes the critical analysis of the 48 designs not carried forward and what the proposed design can take from them, as one short document in Docs.

Reads design-evaluation/study/CARDS.json (study_cards.py: the evidence sheets the author verified for the 43 review designs, the
study readers' records for the five new ones, the Phase 1 build verdicts) and the reviewer's reading of those records,
design-evaluation/study/CARRY-OVER-<date>.json (one verdict per design, the families, the ideas to carry, the gaps they expose).
Every count is computed here from the cards; every worded count in the reading ("only", "one", "all but") is checked against the
cards before anything is written. Writes Docs/PHASE2-DESIGNS-NOT-CARRIED-FORWARD-<date>.html, printable in portrait and
landscape, never overwritten (-V2-, -V3-).

A record with "layout": "plain" (V2 onwards) is rendered as the essence in a few slide-sized parts, with the 48 listed at the end;
an earlier record without it keeps the first layout (families, ideas, gaps).

Usage: python3 scripts/design_eval/carry_over_report.py [design-evaluation/study/CARRY-OVER[-V<n>]-<date>.json]
"""
import collections, datetime, html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import EVAL, ROOT   # noqa: E402
from report import CSS   # noqa: E402

E = lambda x: html.escape(str(x))
STUDY = EVAL / 'study'
TIER_ORDER = ['anchor', 'carry', 'know', 'none']
EXTRA_CSS = """
h3 { font-size:1.02rem; margin:18px 0 6px; } ol { margin:6px 0 6px 22px; padding:0; }
.id { font-family: ui-monospace, Menlo, monospace; font-size:.75rem; color:var(--muted); white-space:nowrap; }
td.n { text-align:right; white-space:nowrap; } .gap { border:1px solid var(--line); border-radius:8px; padding:8px 12px; margin:8px 0; break-inside:avoid; }
.gap b { display:block; margin-bottom:2px; } table.long { break-inside:auto; } table.long tr, tbody.keep { break-inside:avoid; }
th.grp { background:none; border-bottom:2px solid var(--line); font-size:1.02rem; padding:14px 0 6px; }
@media print { .gap { break-inside:avoid; } h2, h3 { break-after:avoid; } table.long { break-inside:auto; } tbody.keep { break-inside:avoid; } }
"""


def as_list(x):
    if x is None:
        return []
    return list(x) if isinstance(x, list) else [x]


def table(headers, rows, cls='', group=None):
    """A table whose header row (and group heading) stays on one page with its first row: they share a tbody that is not split."""
    n = len(headers)
    head = (f'<tr><th colspan="{n}" class="grp">{group}</th></tr>' if group else '') + '<tr>' + ''.join(f'<th>{h}</th>' for h in headers) + '</tr>'
    cells = ['<tr>' + ''.join(f'<td{c[0]}>{c[1]}</td>' if isinstance(c, tuple) else f'<td>{c}</td>' for c in r) + '</tr>' for r in rows]
    body = f'<tbody class="keep">{head}{cells[0] if cells else ""}</tbody>'
    if len(cells) > 1:
        body += '<tbody>' + ''.join(cells[1:]) + '</tbody>'
    return f'<div class="wrap"><table class="{cls}">{body}</table></div>'


def load(record_path):
    cards = json.loads((STUDY / 'CARDS.json').read_text(encoding='utf-8'))['cards']
    nc = {c['id']: c for c in cards if c['status'] != 'carried forward'}
    rec = json.loads(record_path.read_text(encoding='utf-8'))
    missing, extra = set(nc) - set(rec['designs']), set(rec['designs']) - set(nc)
    if missing or extra:
        sys.exit(f'record and cards disagree: missing {sorted(missing)}, not among the 48 {sorted(extra)}')
    for i, d in rec['designs'].items():
        if d['tier'] not in TIER_ORDER:
            sys.exit(f'{i}: unknown tier {d["tier"]}')
    for row in rec['ideas'] + rec['gaps']:
        bad = [i for i in row.get('from', []) + row.get('ids', []) if i not in nc]
        if bad:
            sys.exit(f'ids not among the 48: {bad}')
    return nc, rec


FAMILY_RULES = {
    'zk': lambda c: bool(c['zk_used']),
    'ss': lambda c: any(m in as_list(c['mechanisms']) for m in ('SMPC', 'secret-sharing', 'masking-secure-aggregation')),
    'he': lambda c: 'HE' in as_list(c['mechanisms']),
    'dp': lambda c: any(m in as_list(c['mechanisms']) for m in ('DP', 'LDP')),
    'tee': lambda c: 'TEE' in as_list(c['mechanisms']) or 'enclave-TEE' in as_list(c['trusted']),
    'acc': lambda c: 'test-accuracy-quality' in as_list(c['checked']),
    'rep': lambda c: 'contribution-reputation' in as_list(c['checked']),
    'stat': lambda c: any(m in as_list(c['checked']) for m in ('similarity-distance', 'norm-bound', 'anomaly-detection')),
}


def stats(nc):
    cs = list(nc.values())
    n = lambda f: sum(1 for c in cs if f(c))
    s = {
        'n_all': len(cs),
        'n_trust_server': n(lambda c: 'server-aggregator' in as_list(c['trusted'])),
        'n_trust_authority': n(lambda c: 'trusted-authority-key-centre' in as_list(c['trusted'])),
        'n_trust_any': n(lambda c: {'server-aggregator', 'trusted-authority-key-centre'} & set(as_list(c['trusted']))),
        'n_sees': n(lambda c: c['checker_sees_update'] in ('yes', 'partly')),
        'n_unclear': n(lambda c: c['checker_sees_update'] == 'unclear'),
        'n_nocheck': n(lambda c: c['checker_sees_update'] == 'no-check'),
        'n_tested_any': n(lambda c: bool(as_list(c['tested']))),
        'n_c1': n(lambda c: c['conditions']['C1']),
        'n_c3': n(lambda c: c['conditions']['C3']),
        'n_fr': n(lambda c: c['phd_threats']['free_riding']['tested']),
        'n_notviable': n(lambda c: c['buildable']['reader'] == 'not viable'),
        'n_zk_identity': n(lambda c: as_list(c['zk_shows']) == ['identity']),
        'n_zk_device': n(lambda c: c['zk_used'] and c['conditions']['C1']),
        'n_review': n(lambda c: c['from'] == 'review'),
        'n_new': n(lambda c: c['from'] != 'review'),
        'n_nocode': n(lambda c: c['group_label'].startswith('No code')),
        'n_nolicence': n(lambda c: c['group_label'] == 'Code exists, but carries no licence'),
        'n_undeclared': n(lambda c: c['group_label'] == 'Licensed code, but the paper does not declare it'),
    }
    if s['n_nocode'] + s['n_nolicence'] + s['n_undeclared'] != s['n_all']:
        sys.exit('the reasons for not carrying forward do not cover the 48')
    fam = {k: [c['id'] for c in cs if f(c)] for k, f in FAMILY_RULES.items()}
    return s, fam


def check_worded(nc, s, fam):
    """The worded counts of the reading, tested against the cards (a check never copies the rule it checks)."""
    fails = []
    fr = [i for i, c in nc.items() if c['phd_threats']['free_riding']['tested']]
    if fr != ['n3348']:
        fails.append(f'"one, Chai et al. 2026, tests free riding": cards say {fr}')
    unseen = sorted(i for i in fam['acc'] if nc[i]['checker_sees_update'] == 'no')
    if unseen != ['N004', 'Z09']:
        fails.append(f'"only Kalapaaking 2024 and FedTemporal score without seeing the update": cards say {unseen}')
    zk_dev = sorted(i for i in fam['zk'] if nc[i]['conditions']['C1'])
    if zk_dev != ['Z08', 'n3910']:
        fails.append(f'"only TeleZK-FL and ZK-FLGuard measure proof cost on device-class hardware": cards say {zk_dev}')
    ss_quality = {'N004', 'N015', 'Z09'}
    for i in ss_quality:
        if i not in fam['ss'] or nc[i]['checker_sees_update'] != 'no':
            fails.append(f'{i}: named as checking an update before summing it, without seeing it; cards disagree')
    norm = {'N015', 'n1640', 'n3348', 'Z08'}
    for i in norm:
        if 'norm-bound' not in as_list(nc[i]['checked']):
            fails.append(f'{i}: named as proving a norm bound; cards have no norm-bound check')
    if fails:
        sys.exit('worded counts that the cards do not support:\n  ' + '\n  '.join(fails))


def render_plain(nc, rec, s):
    """V2 onwards: the essence in a few slide-sized parts, then the 48 for reference."""
    D = rec['designs']
    tiers = collections.Counter(d['tier'] for d in D.values())
    s = dict(s, n_carry=tiers['carry'], n_know=tiers['know'], n_none=tiers['none'])
    fmt = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', E(t.format_map(s)))   # **bold** for a point's name
    css = CSS + EXTRA_CSS + """
.slide { border:1px solid var(--line); border-radius:10px; padding:10px 16px 8px; margin:14px 0; break-inside:avoid; }
.slide h2 { border:none; margin:4px 0 6px; padding:0; } .slide .k { color:var(--muted); font-size:.8rem; text-transform:uppercase; letter-spacing:.04em; }
.slide li { margin:4px 0; } dl.dt { margin:4px 0 2px; } dl.dt dt { font-weight:600; font-size:.86rem; color:var(--muted); margin-top:4px; }
dl.dt dd { margin:0 0 2px 0; }
"""
    p = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
         f'<title>The 48 not carried forward</title><style>{css}</style></head><body>',
         f'<h1>{E(rec["title"])}</h1>',
         f'<p class="sub">For the presentation to the supervisors. {datetime.date.fromisoformat(rec["made"]).strftime("%-d %B %Y")}. '
         'Built from the designs\' verified records.</p>']
    p += [f'<p>{E(t)}</p>' for t in rec['opening']]
    for k, sl in enumerate(rec['slides'], 1):
        p.append(f'<div class="slide"><span class="k">Slide {k}</span><h2>{E(sl["title"])}</h2><ul>')
        p += [f'<li>{fmt(b)}</li>' for b in sl['bullets']]
        p.append('</ul></div>')
        if sl.get('details'):   # V3 onwards: the slide's points explained, for the speaker
            p.append(f'<h2>Slide {k} in detail</h2>')
            for j, dt in enumerate(sl['details'], 1):
                p.append(f'<div class="gap"><b>{j}. {E(dt["title"])}</b><dl class="dt">'
                         + ''.join(f'<dt>{lbl}</dt><dd>{E(dt[key])}</dd>' for lbl, key in
                                   [('What it is', 'what'), ('Why the proposed design needs it', 'why'),
                                    ('Where it comes from', 'source'), ('Limits', 'limits')]) + '</dl></div>')
            if sl.get('later'):
                p.append('<h3>Three more, for later</h3><ul>')
                p += [f'<li><b>{E(x["title"])}.</b> {E(x["text"])}</li>' for x in sl['later']]
                p.append('</ul>')
    p.append('<h2>Appendix: the 48, one by one</h2>')
    p.append('<p>For reference, grouped by what they offer the proposed design. The identifier is the design\'s folder in '
             '<span class="mono">design-evaluation/</span>.</p>')
    for t in TIER_ORDER:
        ids = sorted((i for i, d in D.items() if d['tier'] == t), key=lambda i: (nc[i]['from'] != 'review', i.lower()))
        p.append(table(['Design', 'What it does', 'Weak point', 'What the proposed design can use'],
                       [[f'<b>{E(D[i]["label"])}</b><br><span class="id">{E(i)}</span>', E(D[i]['does']), E(D[i]['short']), E(D[i]['use'])]
                        for i in ids], cls='long', group=f'{E(rec["tiers"][t])} ({len(ids)})'))
    p.append('<p class="muted" style="margin-top:24px">Records: <span class="mono">design-evaluation/study/CARDS.json</span> and '
             f'<span class="mono">design-evaluation/study/{E(RECORD.name)}</span>. Built by '
             '<span class="mono">scripts/design_eval/carry_over_report.py</span>, which computes every count from the cards.</p></body></html>')
    return '\n'.join(p)


def out_path(day):
    base = ROOT / 'Docs' / f'PHASE2-DESIGNS-NOT-CARRIED-FORWARD-{day}.html'
    if not base.exists():
        return base
    k = 2
    while (ROOT / 'Docs' / f'PHASE2-DESIGNS-NOT-CARRIED-FORWARD-V{k}-{day}.html').exists():
        k += 1
    return ROOT / 'Docs' / f'PHASE2-DESIGNS-NOT-CARRIED-FORWARD-V{k}-{day}.html'


def render(nc, rec, s, fam):
    D = rec['designs']
    lab = lambda i: D[i]['label']
    tiers = collections.Counter(d['tier'] for d in D.values())
    fmt = lambda t: E(t.format_map(s))
    parts = []
    a = parts.append
    a('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">')
    a('<title>Designs not carried forward</title><style>' + CSS + EXTRA_CSS + '</style></head><body>')
    a('<h1>The designs not carried forward: what our design can use</h1>')
    a(f'<p class="sub">A critical reading of the {s["n_all"]} designs not carried to Phase 2 ({sum(1 for c in nc.values() if c["from"] == "review")} '
      f'from the review, {sum(1 for c in nc.values() if c["from"] != "review")} from the new search), against the design proposed in the '
      f'Research Design Plan. {datetime.date.fromisoformat(rec["made"]).strftime("%-d %B %Y")}.</p>')

    a('<div class="tiles">')
    for t, sub in [('carry', 'hold an idea our design can take'), ('know', 'hold something worth knowing'),
                   ('none', 'hold nothing we can use')]:
        a(f'<div class="tile"><b>{tiers[t]}</b><span>{E(sub)}</span></div>')
    a('<div class="tile"><b>1</b><span>is already our anchor (Kalapaaking et al. 2024)</span></div></div>')

    a('<h2>In short</h2><ul>')
    a(f'<li>Of the {s["n_all"]}, {tiers["carry"]} hold an idea our design can take directly, {tiers["know"]} hold something worth knowing, and '
      f'{tiers["none"]} hold nothing we can use: their core is only named, or it rests on a trusted party our design removes. '
      'Kalapaaking et al. 2024, set aside for lack of code, is already the anchor of our design.</li>')
    a('<li>The most useful ideas sit at the proof step: proving about the committed model (BV-ICVs), quantising the model so that '
      'proofs run on small devices (TeleZK-FL), and a proved lower bound on the update\'s size that stops free riders (Chai et al. 2026, '
      'the only one of the 48 that tests free riding).</li>')
    a('<li>For aggregation: recovering the sum when clients drop out (Huang et al. 2025) and cross-checking the validators\' partial '
      'sums (LiPFed).</li>')
    a(f'<li>Common weaknesses: trust in a server or an authority ({s["n_trust_any"]} of {s["n_all"]}), checkers that see the updates '
      f'({s["n_sees"]}), few attack tests ({s["n_c3"]} test the PhD\'s threats), and cost on device-class hardware measured by {s["n_c1"]}.</li>')
    a(f'<li>Read against our design, the {s["n_all"]} expose {len(rec["gaps"])} gaps in it (section 4), the first two the most serious: nothing yet ties the '
      'proved model to the shares that are summed, and a free rider that returns the model it received passes the probe check.</li>')
    a('<li>Two records come close to our fresh-probe idea (Li et al. 2026; Kumar et al. 2025). One of them should be read in full '
      'before the second paper claims fresh probes as new.</li></ul>')

    a('<h2>1. How they were read</h2>')
    a('<p>Each design is read from its record: the evidence sheet the author verified against the paper (the designs from the review) '
      'or the study reader\'s record (the new search), with the Phase 1 verdict on whether it can be built. No paper was re-read for '
      'this document. Each design is judged against one round of our design:</p>')
    a('<ol><li><b>Commit:</b> each client posts a commitment to its model on the ledger.</li>'
      '<li><b>Challenge:</b> the validators reveal a fresh random set of probes.</li>'
      '<li><b>Prove:</b> the client proves in zero knowledge its model\'s score on the probes.</li>'
      '<li><b>Verify:</b> the validators check the proof and reject low scores.</li>'
      '<li><b>Aggregate:</b> the accepted updates are summed on secret shares, so that no validator sees one.</li></ol>')
    a('<p>And against what the plan measures besides: free riding, honest clients with non-IID data (H3), and cost on edge clients '
      '(H2).</p>')

    a('<h2>2. Critical analysis by family</h2>')
    a('<p>A design can belong to several families. The count is out of the 48.</p>')
    a(table(['Family', 'Of 48', 'What works', 'Where it falls short', 'For our design'],
            [[f'<b>{E(f["family"])}</b>', (' class="n"', len(fam[f['key']])), fmt(f['good']), fmt(f['short']), fmt(f['for_us'])]
             for f in rec['families']], cls='long'))
    a('<h3>Weaknesses common to the 48</h3><ul>')
    for w in rec['weaknesses']:
        a(f'<li>{fmt(w)}</li>')
    a('</ul>')

    a('<h2>3. What our design can take</h2>')
    a('<p>In the order of the round. "When" says whether the idea belongs in the design now, at the final design (after the '
      'baselines), or only if a hypothesis is not supported.</p>')
    a(table(['Step', 'Idea', 'Taken from', 'Evidence on record', 'When'],
            [[f'<b>{E(r["step"])}</b>', E(r['idea']), '; '.join(E(lab(i)) for i in r['from']), E(r['evidence']), E(r['when'])]
             for r in rec['ideas']], cls='long'))

    a('<h2>4. Gaps the 48 expose in our design</h2>')
    for k, g in enumerate(rec['gaps'], 1):
        a(f'<div class="gap"><b>{k}. {E(g["title"])}</b>{E(g["text"])}</div>')
    a(f'<div class="note"><b>Novelty check.</b> {E(rec["novelty"])}</div>')

    a('<h2>5. The 48, one by one</h2>')
    a('<p>Grouped by what they offer our design. The identifier is the design\'s folder in <span class="mono">design-evaluation/</span>.</p>')
    for t in TIER_ORDER:
        ids = sorted((i for i, d in D.items() if d['tier'] == t), key=lambda i: (nc[i]['from'] != 'review', i.lower()))
        a(table(['Design', 'What it does', 'Where it falls short', 'What we can use'],
                [[f'<b>{E(D[i]["label"])}</b><br><span class="id">{E(i)}</span>', E(D[i]['does']), E(D[i]['short']), E(D[i]['use'])]
                 for i in ids], cls='long', group=f'{E(rec["tiers"][t])} ({len(ids)})'))

    a('<p class="muted" style="margin-top:24px">Records: <span class="mono">design-evaluation/study/CARDS.json</span> (the cards) and '
      f'<span class="mono">design-evaluation/study/{E(RECORD.name)}</span> (this reading). Built by '
      '<span class="mono">scripts/design_eval/carry_over_report.py</span>, which computes every count from the cards and checks the '
      'worded counts against them.</p>')
    a('</body></html>')
    return '\n'.join(parts)


if __name__ == '__main__':
    RECORD = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else STUDY / 'CARRY-OVER-V6-2026-12-01.json'
    nc, rec = load(RECORD)
    s, fam = stats(nc)
    check_worded(nc, s, fam)
    page = render_plain(nc, rec, s) if rec.get('layout') == 'plain' else render(nc, rec, s, fam)
    out = out_path(rec['made'])
    out.write_text(page, encoding='utf-8')
    tiers = collections.Counter(d['tier'] for d in rec['designs'].values())
    print(f'{out.relative_to(ROOT)}: {s["n_all"]} designs; tiers {dict(tiers)}; {len(rec["ideas"])} ideas; {len(rec["gaps"])} gaps')
    print('families: ' + ', '.join(f'{k} {len(v)}' for k, v in fam.items()))
    print('counts: ' + ', '.join(f'{k} {v}' for k, v in s.items()))
