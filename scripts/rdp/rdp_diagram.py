#!/usr/bin/env python3
"""Draws the Research Design Plan's reference figure: the proposed design in layers and one training round, as an editable one-slide PowerPoint with a PNG preview, one new version per run.

The figure follows the guidelines of the PhD poster (scripts/poster/winter_poster_2026.py, whose drawing helpers it uses): native,
editable shapes in Source Sans Pro; one icon family in one colour (Phosphor duotone in navy, rendered by
scripts/poster/poster_icons.py); colour that carries meaning (blue the edge clients, green the validators and the check, gold the
ledger, red attacks); layers stacked with their names outside at the right, hollow block arrows between them labelled with what
goes up and what comes down, a mesh of nodes for the committee, and one red callout for the open element; one round as numbered
cards with chevrons. Labels use the plan's terms (from version 5: validation samples and accuracy, the author's words of 8 December 2026, in place of
probes and probe score; from version 6 the validators, not the ledger, aggregate, and no hash is drawn on the ledger, as in V24 of
the plan; commitment, zero-knowledge proof, validators, secret
shares), never the poster's analogies. Tags H1 to H3 mark the step each hypothesis tests. Text is 12 pt or larger on a canvas
8.5 inches wide, so 8.5 pt or larger when the figure is printed at the template's 15.4 cm text width.

From version 2 (the author: "it does not show any loops or arrows ... arrows that look like going in circular paths ... so that it
looks more like the actual process we will do with expeirmentation"): part (a) is one training round as a loop of six steps
(train, commit, challenge, prove, verify, aggregate) joined by clockwise curved arrows, repeated 50 times in every run, coloured by
who acts, with H1 to H3 beside the steps they test; part (b) the experimental process (baselines, build, pilot, run, analyse,
report) with a curved arrow back from analysis to building where a hypothesis is not supported. From version 3 the hypotheses are
numbered in the order of the round (the author: "can we reorder h2 and h3 so that the diagram makes sense?"): H1 at the challenge,
H2 (cost) at the proof, H3 (honest clients) at the verification. From version 4 part (b) counts runs per group, the plan's word
(it said "condition"). Version 1 drew the design in layers
and the round as cards (layers(), round_cards()). Everything runs in emulation inside the Gotham test-bed; no physical device is drawn.

Usage: python3 scripts/rdp/rdp_diagram.py <version>        e.g. 1
       writes phdproposal/RDP/figures/RDP-FIGURE-V<version>-<date>.pptx and its .png; an existing version is never overwritten
       python3 scripts/rdp/rdp_diagram.py --print <version>
       exports an existing version at 300 dpi (<stem>-300dpi.png, through PDF) for the Word plan, without redrawing it
"""
import datetime
import importlib.util
import os
import pathlib
import subprocess
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'phdproposal' / 'RDP' / 'figures'

spec = importlib.util.spec_from_file_location('poster', ROOT / 'scripts' / 'poster' / 'winter_poster_2026.py')
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
E, text, box, pic, connector, block_arrow, vlabel, disc = P.E, P.text, P.box, P.pic, P.connector, P.block_arrow, P.vlabel, P.disc
CENTER, MIDDLE = P.CENTER, P.MIDDLE

W, H = 8.5, 9.65                      # canvas, inches
X, IW = 0.3, 8.5 - 0.6                # content left edge and width


def tag(shapes, x, y, label):
    """a navy tag naming the hypothesis that tests a step"""
    box(shapes, x, y, 0.46, 0.27, fill=P.NAVY, radius=0.13)
    text(shapes, x, y, 0.46, 0.27, [[(label, {'bold': True, 'color': 'FFFFFF', 'size': 12})]], align=CENTER, anchor=MIDDLE)


def part_title(shapes, y, label):
    text(shapes, X, y, IW, 0.32, [[(label, {'bold': True, 'color': P.NAVY, 'size': 15})]])


def layers(shapes, y0):
    """(a) the design in layers: ledger, validators, edge clients"""
    part_title(shapes, y0, '(a) The design: who holds what')
    lw = IW - 0.62
    nx = X + lw + 0.12
    spec_ = [('Ledger', P.GOLD, P.GOLD_TINT, 0.95), ('Validators', P.GREEN, P.GREEN_TINT, 1.16),
             ('Edge clients', P.BLUE, P.BLUE_TINT, 1.08)]
    gap = 0.66
    tops, y = [], y0 + 0.42
    for name, col, tint, hh in spec_:
        box(shapes, X, y, lw, hh, fill=tint, line=col, lw=1.75, radius=0.12, name=f'layer {name}')
        vlabel(shapes, nx, y, 0.5, hh, name, col)
        tops.append(y)
        y += hh + gap
    tx, tw = X + 2.05, lw - 2.15
    # ledger: a chain of blocks
    ly = tops[0]
    for k in range(3):
        bx = X + 0.16 + k * 0.6
        if k:
            connector(shapes, bx - 0.11, ly + 0.5, bx + 0.03, ly + 0.5, P.GOLD, 2.0, head=False)
        pic(shapes, 'block', bx, ly + 0.27, 0.46)
    text(shapes, tx, ly, tw, 0.95, [[('Records commitments, proofs, verdicts and model hashes', {'bold': True, 'color': P.GOLD, 'size': 13})],
                                  [('The probe pool is committed here in advance; nothing personal is stored', {'size': 12})]],
         anchor=MIDDLE, line=0.95)
    # validators: a committee, a mesh
    vy = tops[1]
    pts = [(X + 0.22, vy + 0.14), (X + 1.2, vy + 0.14), (X + 0.22, vy + 0.7), (X + 1.2, vy + 0.7)]
    nd = 0.42
    for i in range(4):
        for j in range(i + 1, 4):
            connector(shapes, pts[i][0] + nd / 2, pts[i][1] + nd / 2, pts[j][0] + nd / 2, pts[j][1] + nd / 2, '8FB9A0', 1.5,
                      head=False)
    for px, py in pts:
        box(shapes, px - 0.03, py - 0.03, nd + 0.06, nd + 0.06, fill='FFFFFF', line=P.GREEN, lw=1.25, radius=0.08)
        pic(shapes, 'validator', px + 0.02, py + 0.02, nd - 0.04)
    text(shapes, tx, vy, tw, 1.16, [[('Reveal fresh probes, verify every proof, reject low scores', {'bold': True, 'color': P.GREEN, 'size': 13})],
                                  [('Sum the accepted updates on secret shares, so that no validator sees an update', {'size': 12})]],
         anchor=MIDDLE, line=0.95)
    # edge clients: three train; one is malicious
    gy = tops[2]
    for k in range(3):
        box(shapes, X + 0.12 + k * 0.56, gy + 0.4, 0.48, 0.48, fill='FFFFFF', line=P.BLUE, lw=1.0, radius=0.08)
        pic(shapes, 'gateway', X + 0.14 + k * 0.56, gy + 0.42, 0.44)
    ax, ay = X + 0.14 + 2 * 0.56 + 0.3, gy + 0.1
    pic(shapes, 'attacker', ax, ay, 0.34)
    text(shapes, tx, gy, tw, 1.08, [[('Train on local data; commit, then prove the probe score', {'bold': True, 'color': P.BLUE, 'size': 13})],
                                  [('Emulated in the Gotham test-bed, behind a simulated 5G edge or wired edges', {'size': 12})]],
         anchor=MIDDLE, line=0.95)
    # what goes up and comes down between the layers
    flows = [('commitments, proofs, verdicts, model hashes', 'probe-pool root, challenge seed'),
             ('commitment, zero-knowledge proof, secret shares of the update', 'fresh probes, the new model')]
    for k, (up, down) in enumerate(flows):
        top = tops[k] + spec_[k][3]
        block_arrow(shapes, X + 0.36, top + 0.1, 0.34, gap - 0.2, True, P.INK)
        block_arrow(shapes, X + 0.82, top + 0.1, 0.34, gap - 0.2, False, P.NAVY)
        text(shapes, X + 1.32, top + 0.04, lw - 1.4, gap - 0.08,
             [[('up: ' + up, {'size': 12, 'italic': True})], [('down: ' + down, {'size': 12, 'italic': True, 'color': P.NAVY})]],
             anchor=MIDDLE, line=0.95)
    # the open element, called out from the malicious client
    cy = y - gap + 0.2
    box(shapes, X, cy, lw, 0.56, fill=P.RED_TINT, line=P.RED, lw=1.75, radius=0.1, name='callout open element')
    pic(shapes, 'open_issue', X + 0.12, cy + 0.08, 0.4)
    text(shapes, X + 0.62, cy, lw - 0.7, 0.56, [[('Open: ', {'bold': True, 'color': P.RED}),
                                               ('a clean-label backdoor passes the probe check', {'bold': True})]],
         size=13, anchor=MIDDLE)
    connector(shapes, ax + 0.17, ay + 0.34, ax + 0.17, cy, P.RED, 1.5, head=False, dash=True)
    return cy + 0.56


def round_cards(shapes, y0):
    """(b) one training round as six numbered cards"""
    part_title(shapes, y0, '(b) One training round')
    cards = [('01', 'Train', 'learn', P.BLUE, P.BLUE_TINT, 'Each edge client trains on its local data.', None),
             ('02', 'Commit', 'commit', P.BLUE, P.BLUE_TINT, 'It posts a commitment to its model on the ledger.', None),
             ('03', 'Challenge', 'challenge', P.GREEN, P.GREEN_TINT, 'Validators reveal a fresh random subset of probes.', 'H1'),
             ('04', 'Prove', 'zk_proofs', P.BLUE, P.BLUE_TINT, 'The client proves its probe score in zero knowledge.', 'H3'),
             ('05', 'Verify', 'validator', P.GREEN, P.GREEN_TINT, 'Validators verify the proof and reject low scores.', 'H2'),
             ('06', 'Aggregate', 'add_up', P.GOLD, P.GOLD_TINT, 'Accepted updates are summed on secret shares; the hash is recorded.', None)]
    gap = 0.18
    cw = (IW - 5 * gap) / 6
    ct, ch = y0 + 0.72, 2.3
    for k, (num, title, ic, col, tint, line, hyp) in enumerate(cards):
        cx = X + k * (cw + gap)
        box(shapes, cx, ct, cw, ch, fill=tint, line=col, lw=1.75, radius=0.12)
        disc(shapes, cx + (cw - 0.46) / 2, ct - 0.23, 0.46, num, P.NAVY, line='FFFFFF', size=13)
        text(shapes, cx, ct + 0.27, cw, 0.3, [[(title, {'bold': True, 'size': 14, 'color': col})]], align=CENTER)
        pic(shapes, ic, cx + (cw - 0.42) / 2, ct + 0.6, 0.42)
        text(shapes, cx + 0.07, ct + 1.07, cw - 0.14, ch - 1.1, [[(line, {'size': 12})]], align=CENTER, line=0.95)
        if hyp:
            tag(shapes, cx + (cw - 0.46) / 2, ct + ch + 0.08, hyp)   # below its card: the hypothesis that tests the step
        if k < 5:
            sh = shapes.add_shape(MSO_SHAPE.CHEVRON, E(cx + cw + 0.04), E(ct + ch / 2 - 0.15), E(0.1), E(0.3))
            sh.fill.solid()
            sh.fill.fore_color.rgb = RGBColor.from_string(P.NAVY)
            sh.line.fill.background()
            sh.shadow.inherit = False
    return ct + ch + 0.35


def arc_path(shapes, points, color, width=2.25, head=True, dash=False):
    """an open curved path through the points (inches), with an arrowhead at its end"""
    fb = shapes.build_freeform(E(points[0][0]), E(points[0][1]), scale=1.0)
    fb.add_line_segments([(E(x), E(y)) for x, y in points[1:]], close=False)
    sh = fb.convert_to_shape()
    sh.fill.background()
    sh.line.color.rgb = RGBColor.from_string(color)
    sh.line.width = P.Pt(width)
    if dash:
        sh.line.dash_style = P.MSO_LINE_DASH_STYLE.DASH
    if head:
        ln = sh.line._get_or_add_ln()
        t = P.etree.SubElement(ln, P.qn('a:tailEnd'))
        t.set('type', 'triangle')
        t.set('w', 'med')
        t.set('len', 'med')
    sh.shadow.inherit = False
    return sh


def ring_arc(cx, cy, r, a0, a1, n=28):
    """points on a circle from angle a0 to a1 (degrees, clockwise on the page)"""
    import math
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def round_cycle(shapes, y0):
    """(a) one training round as a loop of six steps, repeated 50 times in a run"""
    import math
    part_title(shapes, y0, '(a) One training round, repeated 50 times in every run')
    steps = [('1', 'Train', 'learn', P.BLUE, P.BLUE_TINT, ['Each edge client trains', 'on its local data'], None),
             ('2', 'Commit', 'commit', P.BLUE, P.BLUE_TINT, ['It posts a commitment to', 'its model on the ledger'], None),
             ('3', 'Challenge', 'challenge', P.GREEN, P.GREEN_TINT, ['Validators draw fresh', 'validation samples'], 'H1'),
             ('4', 'Prove', 'zk_proofs', P.BLUE, P.BLUE_TINT, ['The client proves its', 'accuracy in zero knowledge'], 'H2'),
             ('5', 'Verify', 'validator', P.GREEN, P.GREEN_TINT, ['Validators verify the proof', 'and reject low accuracy'], 'H3'),
             ('6', 'Aggregate', 'add_up', P.GREEN, P.GREEN_TINT, ['Validators sum the accepted', 'updates on secret shares'], None)]
    R, d = 1.42, 0.74
    cx, cy = W / 2, y0 + 0.45 + 0.62 + d / 2 + R
    angles = [-90, -30, 30, 90, 150, 210]
    half = math.degrees(math.asin((d / 2 + 0.07) / R))
    for k in range(6):                                   # the loop: clockwise arcs from each step to the next
        a0, a1 = angles[k] + half, angles[(k + 1) % 6] - half
        if a1 < a0:
            a1 += 360
        arc_path(shapes, ring_arc(cx, cy, R, a0, a1), P.NAVY, 2.25)
    pic(shapes, 'repeat', cx - 0.27, cy - 0.5, 0.54)    # the centre: the round repeats
    text(shapes, cx - 1.0, cy + 0.06, 2.0, 0.5, [[('x 50 rounds', {'bold': True, 'size': 15, 'color': P.NAVY})],
                                                [('in every run', {'size': 12, 'color': P.NAVY})]], align=CENTER, line=0.95)
    tw = 2.15
    for k, (num, title, ic, col, tint, lines, hyp) in enumerate(steps):
        a = math.radians(angles[k])
        nx, ny = cx + R * math.cos(a), cy + R * math.sin(a)
        box(shapes, nx - d / 2, ny - d / 2, d, d, fill=tint, line=col, lw=2.0, shape=MSO_SHAPE.OVAL)
        pic(shapes, ic, nx - 0.21, ny - 0.21, 0.42)
        disc(shapes, nx - d / 2 - 0.06, ny - d / 2 - 0.06, 0.3, num, P.NAVY, line='FFFFFF', size=11)
        head = [(title, {'bold': True, 'size': 13, 'color': col})] + ([('   ' + hyp, {'bold': True, 'size': 13, 'color': P.NAVY})] if hyp else [])
        paras = [head] + [[(ln, {'size': 12})] for ln in lines]
        c = math.cos(a)
        if abs(c) < 0.2:                                 # top or bottom: text above or below, centred
            ty = ny - d / 2 - 0.66 if math.sin(a) < 0 else ny + d / 2 + 0.06
            text(shapes, nx - tw / 2, ty, tw, 0.62, paras, align=CENTER, line=0.95)
        elif c > 0:                                      # right: text to the right
            tx = nx + d / 2 + 0.12
            text(shapes, tx, ny - 0.31, tw, 0.62, paras, line=0.95)
        else:                                            # left: text to the left, right-aligned
            tx = nx - d / 2 - 0.12 - tw
            text(shapes, tx, ny - 0.31, tw, 0.62, paras, align=P.PP_ALIGN.RIGHT, line=0.95)
    # who acts: the colour key
    ky = cy + R + d / 2 + 0.72
    keys = [(P.BLUE, P.BLUE_TINT, 'edge client'), (P.GREEN, P.GREEN_TINT, 'validators')]   # from version 6 the validators aggregate
    kx = cx - 2.0
    text(shapes, kx - 0.95, ky, 0.9, 0.26, [[('Who acts:', {'bold': True, 'size': 12, 'color': P.NAVY})]], align=P.PP_ALIGN.RIGHT)
    for col, tint, label in keys:
        box(shapes, kx, ky + 0.03, 0.22, 0.22, fill=tint, line=col, lw=1.5, shape=MSO_SHAPE.OVAL)
        text(shapes, kx + 0.28, ky, 1.2, 0.26, [[(label, {'size': 12})]])
        kx += 1.45
    text(shapes, kx - 0.1, ky, 2.6, 0.26, [[('H1, H2, H3', {'bold': True, 'size': 12, 'color': P.NAVY}), (': tested at that step', {'size': 12, 'color': P.NAVY})]])
    return ky + 0.3


def process_loop(shapes, y0):
    """(b) the experimental process: baselines, then the cycle of building, piloting, running and analysing"""
    part_title(shapes, y0, '(b) The experimental process')
    stages = [('Baselines', 'compared', ['Six published', 'designs run', 'in Gotham']),
              ('Build', 'learn', ['The design,', 'step by step']),
              ('Pilot', 'measured', ['5 runs per', 'group', 'set the count']),
              ('Run', 'repeat', ['10+ runs per', 'group;', '50 rounds', 'per run']),
              ('Analyse', 'mark', ['Welch t-test,', 'Holm', 'correction']),
              ('Report', 'record', ['H1 to H3:', 'supported or', 'not supported'])]
    gap = 0.16
    bw = (IW - 5 * gap) / 6
    top, bh = y0 + 1.32, 1.6
    xs = [X + k * (bw + gap) for k in range(6)]
    for k, (name, ic, lines) in enumerate(stages):
        fill, line = (P.NAVY_TINT, P.NAVY) if 0 < k < 5 else ('FFFFFF', P.NAVY)
        box(shapes, xs[k], top, bw, bh, fill=fill, line=line, lw=1.75, radius=0.1, dash=(k in (0, 5)))
        pic(shapes, ic, xs[k] + (bw - 0.36) / 2, top + 0.08, 0.36)
        text(shapes, xs[k], top + 0.46, bw, 0.28, [[(name, {'bold': True, 'size': 13, 'color': P.NAVY})]], align=CENTER)
        text(shapes, xs[k] + 0.04, top + 0.74, bw - 0.08, bh - 0.76, [[(ln, {'size': 12})] for ln in lines], align=CENTER, line=0.92)
        if k < 5:
            connector(shapes, xs[k] + bw + 0.02, top + bh / 2, xs[k + 1] - 0.02, top + bh / 2, P.NAVY, 2.0)
    # the loop back: from Analyse to Build, over the top
    x2, x5 = xs[1] + bw / 2, xs[4] + bw / 2
    import math
    a, b, xc = (x5 - x2) / 2, 0.55, (x2 + x5) / 2
    pts = [(xc + a * math.cos(math.pi * i / 30), top - 0.02 - b * math.sin(math.pi * i / 30)) for i in range(31)]
    arc_path(shapes, pts, P.RED, 2.25)
    text(shapes, xc - 2.2, top - b - 0.33, 4.4, 0.3, [[('not supported: revise the design and run again', {'italic': True, 'bold': True, 'size': 12, 'color': P.RED})]],
         align=CENTER)
    # the stages of the PhD under the boxes
    sy = top + bh + 0.1
    connector(shapes, xs[1], sy, xs[5] + bw, sy, P.MUTED, 1.25, head=False)
    text(shapes, xs[1], sy + 0.03, xs[5] + bw - xs[1], 0.26, [[('Stage 3: the design, tested by H1 to H3', {'size': 12, 'color': P.MUTED})]], align=CENTER)
    connector(shapes, xs[0], sy, xs[0] + bw, sy, P.MUTED, 1.25, head=False)
    text(shapes, xs[0] - 0.1, sy + 0.03, bw + 0.2, 0.26, [[('Stage 2', {'size': 12, 'color': P.MUTED})]], align=CENTER)
    return sy + 0.32


def build(version):
    OUT.mkdir(parents=True, exist_ok=True)
    stem = f'RDP-FIGURE-V{version}-{datetime.date.today().isoformat()}'
    pptx_path = OUT / f'{stem}.pptx'
    if pptx_path.exists() or any(OUT.glob(f'RDP-FIGURE-V{version}-*.pptx')):
        sys.exit(f'version {version} exists: every change is a new version')
    prs = Presentation()
    prs.slide_width, prs.slide_height = E(W), E(H)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes
    y = round_cycle(shapes, 0.2)          # version 1 drew layers() and round_cards(); version 2 on, the two loops
    bottom = process_loop(shapes, y + 0.3)
    prs.save(str(pptx_path))
    # preview: LibreOffice with a font configuration that includes the user's fonts (Source Sans Pro)
    conf = OUT / '.fonts.conf'
    conf.write_text('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                    f'<include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>{pathlib.Path.home() / "Library" / "Fonts"}</dir>'
                    '<dir>/Library/Fonts</dir><dir>/System/Library/Fonts</dir></fontconfig>')
    env = dict(os.environ, FONTCONFIG_FILE=str(conf))
    subprocess.run(['soffice', '--headless', '--convert-to', 'png', '--outdir', str(OUT), str(pptx_path)], env=env,
                   check=True, capture_output=True)
    print(f'{pptx_path.relative_to(ROOT)} and .png written; content ends at {bottom:.2f} of {H} in')


def fonts_env():
    conf = OUT / '.fonts.conf'
    return dict(os.environ, FONTCONFIG_FILE=str(conf))


def print_png(version):
    """an existing version at 300 dpi, for the Word plan: PowerPoint to PDF (LibreOffice), PDF to PNG (pdftoppm)"""
    found = sorted(OUT.glob(f'RDP-FIGURE-V{version}-*.pptx'))
    if not found:
        sys.exit(f'no version {version}')
    pptx_path = found[0]
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', str(OUT), str(pptx_path)], env=fonts_env(),
                   check=True, capture_output=True)
    pdf = pptx_path.with_suffix('.pdf')
    out = OUT / f'{pptx_path.stem}-300dpi'
    subprocess.run(['pdftoppm', '-r', '300', '-png', '-singlefile', str(pdf), str(out)], check=True)
    print(f'{out.relative_to(ROOT)}.png written (300 dpi)')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--print' and sys.argv[2].isdigit():
        print_png(int(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1].isdigit():
        build(int(sys.argv[1]))
    else:
        sys.exit(__doc__)
