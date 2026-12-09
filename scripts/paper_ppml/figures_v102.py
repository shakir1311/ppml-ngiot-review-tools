#!/usr/bin/env python3
"""The figure of the designs by the role of the blockchain, with the privacy and security properties of each group (counts from the evidence sheets); since V122 the problem figure of V102 is drawn by figures_v122.py.

V102 (8 December 2026) follows the supervisors' own reviews (myliteraturereviewpaper/ppml2026/SUPERVISOR-STYLE-GUIDE.md), which
show the subject in a figure on the first or second page and carry the structure of the body in a taxonomy figure. `roles` draws the three groups of Section IV-B (the role of the blockchain), each with the number of designs,
how many conceal the update from the aggregating party, how many test an attack on the learning, and the two techniques used most
often; the numbers come from the sheets by the review's own rules (thematic.py), and verify_tables.py recounts them.
Drawn with the SVG primitives of scripts/review/figures_static.py, as the other figures of the paper; 20-px text on a 1,240-px
canvas prints at 8 pt two columns wide (check_figures.py). Called by data_v68.py.
"""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import figures as FG                     # noqa: E402  (sets the paper's palette on figures_static)
import thematic as T                     # noqa: E402

F = FG.F
S20 = 20
GROUPS = {'1': ['Verification of updates', 'on the blockchain'], '2': ['The blockchain', 'as aggregator'],
          '3': ['Recording, access control', 'and incentives']}
LABEL = {'ZKP': 'ZKP', 'HE': 'HE', 'DP': 'DP', 'LDP': 'LDP', 'SMPC': 'SMPC', 'secret-sharing': 'secret sharing', 'TEE': 'TEE',
         'masking-secure-aggregation': 'masking', 'pseudonyms-anonymity': 'pseudonyms', 'functional-encryption': 'functional encryption'}


def roles(groups, prim):
    """the designs by the role of the blockchain (Section IV-B), with each group's counts"""
    W, H, b = 1240, 600, []
    total = sum(len(v) for v in groups.values())
    b.append(F.box(370, 20, 500, 76, ['Role of the blockchain', f'in the {total} designs'], fill=FG.GOLD, stroke=FG.GOLD_EDGE, size=S20, weight='bold'))
    rows = []
    for i, g in enumerate(('1', '2', '3')):
        ids = groups.get(g, [])
        x = 15 + i * 410
        n = len(ids)
        hid = sum(1 for k in ids if T.hidden_kind(prim[k]) == 'hidden')     # Section III-E: noise alone does not qualify
        tested = sum(1 for k in ids if T.attacks_learning(prim[k]))
        mech = collections.Counter(m for k in ids for m in T.L(prim[k], 'P2', 'mechanisms') if m in LABEL)
        top = sorted(mech.items(), key=lambda kv: (-kv[1], kv[0]))[:2]
        b.append(F.arrow(620, 96, x + 195, 150))
        b.append(F.box(x, 150, 390, 110, GROUPS[g] + [f'{n} designs'], fill=F.AQUA_L, stroke=F.AQUA, size=S20, weight='bold'))
        lines = ['Update concealed from', f'the aggregator: {hid} of {n}', 'Attack on the learning',
                 f'tested: {tested} of {n}', 'Used most: ' + ', '.join(f'{LABEL[m]} ({c})' for m, c in top)]
        b.append(F.arrow(x + 195, 260, x + 195, 300))
        b.append(F.box(x, 300, 390, 200, lines, fill='#ffffff', stroke=F.AQUA, size=S20))
        rows.append({'group': g, 'title': ' '.join(GROUPS[g]), 'designs': n, 'concealed': hid, 'tested': tested,
                     'top': [[LABEL[m], c] for m, c in top], 'ids': ids})
    b.append(F.text(620, 545, 'Each design is counted once, under the main role of its ledger (Section IV-B)', S20, 'normal', fill=F.INK2))
    FG.record('roles', kind='groups', rows=rows)
    return F.render('roles', W, H, ''.join(b))


def main(groups, prim):
    roles(groups, prim)


if __name__ == '__main__':
    sys.exit(__doc__)
