#!/usr/bin/env python3
"""Two figures of V102 of the review: the problem the review is about (a schematic, page one) and the designs by the role of the blockchain, with the privacy and security properties of each group (counts from the evidence sheets).

V102 (8 December 2026) follows the supervisors' own reviews (myliteraturereviewpaper/ppml2026/SUPERVISOR-STYLE-GUIDE.md), which
show the subject in a figure on the first or second page and carry the structure of the body in a taxonomy figure. `problem`
draws federated learning with a single aggregator, where an update can reveal its data, where a poisoned update enters, why the
aggregator must be trusted, and the dilemma between hiding and checking updates that blockchain-based designs set out to resolve;
it carries no counts. `roles` draws the three groups of Section IV-B (the role of the blockchain), each with the number of designs,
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


def problem():
    """the problem: one aggregator, three devices (one malicious), what goes wrong and where, and the dilemma (no counts)"""
    W, H, b = 1240, 640, []
    for i, (lab, bad) in enumerate([('Device (honest)', False), ('Device (honest)', False), ('Device (malicious)', True)]):
        y = 60 + i * 100
        b.append(F.box(30, y, 250, 70, [lab], fill=F.RED_L if bad else F.BLUE_XL, stroke=F.RED if bad else F.BLUE, size=S20))
        b.append(F.arrow(280, y + 35, 500, 185 + (i - 1) * 22, color=F.RED if bad else F.INK2))
    b.append(F.box(500, 140, 260, 90, ['Aggregator', '(server)'], fill=FG.PANEL, stroke=FG.SLATE, size=S20, weight='bold'))
    b.append(F.arrow(760, 185, 950, 185))
    b.append(F.box(950, 145, 260, 80, ['Global model'], fill=FG.PANEL, stroke=FG.SLATE, size=S20, weight='bold'))
    b.append(F.box(400, 20, 460, 76, ['An update can reveal the', "device's training data"], fill=F.RED_L, stroke=F.RED, size=S20))
    b.append(F.arrow(630, 96, 630, 138, color=F.RED))
    b.append(F.box(880, 20, 340, 76, ['A poisoned update', 'damages the global model'], fill=F.RED_L, stroke=F.RED, size=S20))
    b.append(F.arrow(1080, 96, 1080, 143, color=F.RED))
    b.append(F.box(500, 262, 260, 76, ['A single aggregator', 'must be trusted'], fill=F.RED_L, stroke=F.RED, size=S20))
    b.append(F.arrow(630, 262, 630, 232, color=F.RED))
    b.append(F.box(30, 376, 560, 110, ['Conceal the updates', '(encryption, secret shares, noise):', 'the data remain private, but poisoning is undetected'],
                   fill='#ffffff', stroke=F.VIOLET, size=S20))
    b.append(f'<circle cx="620" cy="431" r="26" fill="#ffffff" stroke="{F.RED}" stroke-width="1.6"/>')
    b.append(F.text(620, 431, 'vs', S20, 'bold', fill=F.RED))
    b.append(F.box(650, 376, 560, 110, ['Verify the updates', '(tests on data, similarity, norm bounds):', 'poisoning is detected, but every update is observed'],
                   fill='#ffffff', stroke=F.AQUA, size=S20))
    b.append(F.box(30, 520, 1180, 96, ['Blockchain-based PPML designs seek both: to verify the updates without disclosing them,',
                                       'and to replace the trusted aggregator with the nodes of a ledger'], fill=FG.GOLD, stroke=FG.GOLD_EDGE, size=S20))
    return F.render('problem', W, H, ''.join(b))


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
    problem()
    roles(groups, prim)


if __name__ == '__main__':
    sys.exit(__doc__)
