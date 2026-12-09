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
    """the designs by the role of the blockchain (Section IV-B), with each group's counts, drawn in the manner of the Winter
    Conference poster since V125 (the author, 10 December 2026: "fig 7 also need to be redesigned"): one card per group with
    its icon, the number of designs, the shares concealing the update and testing an attack as filled bars, and the techniques
    used most; the record the recount reads (roles.data.json) is unchanged"""
    import figures_v122 as P                                           # the poster's icons and arrows
    W, H, b = 1240, 580, []
    total = sum(len(v) for v in groups.values())
    b.append(f'<rect x="370" y="10" width="500" height="76" rx="8" fill="{FG.GOLD}" stroke="{FG.GOLD_EDGE}" stroke-width="1.3"/>')
    b.append(P.icon('cube', 392, 24, 48))
    b.append(F.text(470, 48, ['Main role of the blockchain', f'in the {total} designs'], S20, 'bold', 'start', P.NAVY))
    icons = {'1': 'seal-check', '2': 'sigma', '3': 'book-open'}
    rows, y0 = [], 136
    for i, g in enumerate(('1', '2', '3')):
        ids = groups.get(g, [])
        x = 15 + i * 410
        n = len(ids)
        hid = sum(1 for k in ids if T.hidden_kind(prim[k]) == 'hidden')     # Section III-E: noise alone does not qualify
        tested = sum(1 for k in ids if T.attacks_learning(prim[k]))
        mech = collections.Counter(m for k in ids for m in T.L(prim[k], 'P2', 'mechanisms') if m in LABEL)
        top = sorted(mech.items(), key=lambda kv: (-kv[1], kv[0]))[:2]
        b.append(P.curve_arrow(620, 86, x + 195, y0))
        b.append(f'<rect x="{x}" y="{y0}" width="390" height="390" rx="10" fill="#ffffff" stroke="{P.NAVY}" stroke-width="1.6"/>')
        b.append(f'<path d="M {x} {y0 + 10} Q {x} {y0} {x + 10} {y0} L {x + 380} {y0} Q {x + 390} {y0} {x + 390} {y0 + 10} L {x + 390} {y0 + 80} L {x} {y0 + 80} Z" fill="{P.NAVY}"/>')
        b.append(P.icon(icons[g], x + 16, y0 + 14, 52, '#ffffff'))
        b.append(F.text(x + 84, y0 + 40, GROUPS[g], S20, 'bold', 'start', '#ffffff'))
        b.append(F.text(x + 195, y0 + 120, [f'{n} designs'], 30, 'bold', 'middle', P.NAVY))
        for j, (lab, k, col) in enumerate((('Concealed from the aggregator', hid, P.BLUE_D), ('Attack on the learning tested', tested, P.RED_D))):
            y = y0 + 166 + j * 78
            b.append(F.text(x + 22, y, [lab], S20, 'normal', 'start'))
            b.append(f'<rect x="{x + 22}" y="{y + 16}" width="250" height="26" rx="13" fill="#E9EEF5"/>')
            if k:
                b.append(f'<rect x="{x + 22}" y="{y + 16}" width="{max(26, 250 * k / n):.1f}" height="26" rx="13" fill="{col}"/>')
            b.append(F.text(x + 286, y + 29, [f'{k} of {n}'], S20, 'bold', 'start', col))
        b.append(P.icon('lock', x + 20, y0 + 320, 40))
        b.append(F.text(x + 72, y0 + 340, ['Techniques used most:', ', '.join(f'{LABEL[m]} ({c})' for m, c in top)], S20, 'normal', 'start'))
        rows.append({'group': g, 'title': ' '.join(GROUPS[g]), 'designs': n, 'concealed': hid, 'tested': tested,
                     'top': [[LABEL[m], c] for m, c in top], 'ids': ids})
    b.append(F.text(620, 556, ['Each design is counted once, under the main role of its ledger (Section IV-B)'], S20, 'normal', 'middle', F.INK2))
    FG.record('roles', kind='groups', rows=rows)
    return F.render('roles', W, H, ''.join(b))


def main(groups, prim):
    roles(groups, prim)


if __name__ == '__main__':
    sys.exit(__doc__)
