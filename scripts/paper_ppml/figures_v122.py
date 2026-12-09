#!/usr/bin/env python3
"""Two figures of the review drawn in the manner of the Winter Conference poster, for V122: the problem (page one) and the
organisation of the paper with its research questions (no counts).

The author, 10 December 2026, after the problem figure taken from the Research Design Plan was judged unsuited to the paper:
"yes use poster icons and show me previews". The figures use the poster's icon family (Phosphor duotone, MIT, in the
poster's navy, fetched for the poster by scripts/poster/poster_icons.py; the SVGs drawn here are copied with their licence
into myliteraturereviewpaper/ppml2026/icons/phosphor/, so that the release package can redraw them), icons for parties, short labels in academic register, the threats as icon tiles and the
conflict as a contrast; thick arrows, curved where several lines converge. `problem` carries no counts. `roadmap` (the figure named organisation) draws Sections I to VII and the
four research questions with the subsections that answer them. Drawn with the SVG primitives of
scripts/review/figures_static.py; 20-px text on a 1,240-px canvas prints at 8 pt two columns wide (check_figures.py).
Called by data_v68.py (build()); python3 scripts/paper_ppml/figures_v122.py --preview <folder> writes previews to a folder.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import figures as FG                     # noqa: E402  (sets the paper's palette on figures_static)

F = FG.F
S20, S22, S26 = 20, 22, 26
NAVY = '#13365A'
BLUE_D, RED_D, GREEN_D = '#2C5A8C', '#9E3B37', '#3B7A3B'      # darker shades for text and icons on light fills
ICONS = ROOT / 'myliteraturereviewpaper' / 'ppml2026' / 'icons' / 'phosphor'     # the poster's icons, copied with their licence
BUILD = ROOT / 'myliteraturereviewpaper' / 'ppml2026' / 'build'


def icon(name, x, y, size=44, color=NAVY):
    """a Phosphor duotone icon (256-unit view box) placed with its top-left corner at x, y and drawn at size px"""
    svg = (ICONS / f'{name}-duotone.svg').read_text(encoding='utf-8')
    inner = re.sub(r'^.*?<svg[^>]*>|</svg>\s*$', '', svg.strip(), flags=re.S)
    return f'<g transform="translate({x},{y}) scale({size / 256:.4f})" fill="{color}" color="{color}">{inner}</g>'


def bold_arrow(x1, y1, x2, y2, color=NAVY, sw=3.2, head=15, dash=None):
    """a straight arrow with a thick shaft and a solid head (the author, 10 December 2026: the arrows were too thin)"""
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
    h1 = (bx + head * 0.55 * math.sin(ang), by - head * 0.55 * math.cos(ang))
    h2 = (bx - head * 0.55 * math.sin(ang), by + head * 0.55 * math.cos(ang))
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<line x1="{x1}" y1="{y1}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{d}/>'
            f'<polygon points="{x2},{y2} {h1[0]:.1f},{h1[1]:.1f} {h2[0]:.1f},{h2[1]:.1f}" fill="{color}" stroke="{color}" '
            f'stroke-width="1" stroke-linejoin="round"/>')


def curve_arrow(x1, y1, x2, y2, color=NAVY, sw=3.6, head=16):
    """a smooth S-curve leaving x1, y1 downwards and entering x2, y2 from above, with a solid head"""
    end = y2 - head
    k = (end - y1) * 0.6
    return (f'<path d="M {x1} {y1} C {x1} {y1 + k:.1f} {x2} {end - k:.1f} {x2} {end:.1f}" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round"/>'
            f'<polygon points="{x2},{y2} {x2 - head * 0.55:.1f},{end:.1f} {x2 + head * 0.55:.1f},{end:.1f}" fill="{color}" '
            f'stroke="{color}" stroke-width="1" stroke-linejoin="round"/>')


def tile(x, y, w, h, name, title, lines, fill, stroke, title_color=F.INK):
    """an icon tile: the icon at the left, a bold title and up to two lines of text beside it"""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>',
           icon(name, x + 14, y + (h - 48) / 2, 48)]
    tx = x + 78
    out.append(F.text(tx, y + 30, [title], S20, 'bold', 'start', title_color))
    out.append(F.text(tx, y + 30 + 26 * (len(lines) + 1) / 2, lines, S20, 'normal', 'start', F.INK))
    return ''.join(out)


def problem(fig_name='problem'):
    """federated learning with one aggregator, what can go wrong, and the conflict between privacy and security (no counts)"""
    W, H, b = 1240, 720, []
    b.append(F.text(320, 28, ['Federated learning with one aggregator'], S22, 'bold', 'middle', NAVY))
    for i, (name, label) in enumerate([('device-mobile', 'Device 1'), ('laptop', 'Device 2'), ('lightbulb', 'Device 3')]):
        y = 60 + i * 84
        b.append(f'<rect x="20" y="{y}" width="230" height="64" rx="8" fill="{F.BLUE_XL}" stroke="{F.BLUE}" stroke-width="1.3"/>')
        b.append(icon(name, 32, y + 10, 44))
        b.append(F.text(92, y + 32, [label], S20, 'normal', 'start'))
        b.append(icon('lock', 202, y + 14, 36))
    b.append(f'<path d="M 262 66 Q 276 66 276 80 L 276 254 Q 276 268 262 268" fill="none" stroke="{F.INK2}" stroke-width="2.6" stroke-linecap="round"/>')
    b.append(bold_arrow(284, 132, 418, 132, color=F.INK2))
    b.append(F.text(350, 112, ['updates'], S20, 'normal', 'middle', F.INK2))
    b.append(bold_arrow(418, 198, 284, 198, color=BLUE_D, dash='8 6'))
    b.append(F.text(350, 222, ['global model'], S20, 'normal', 'middle', BLUE_D))
    b.append(f'<rect x="420" y="90" width="190" height="150" rx="8" fill="{FG.PANEL}" stroke="{FG.SLATE}" stroke-width="1.3"/>')
    b.append(icon('cloud', 485, 102, 60))
    b.append(F.text(515, 196, ['Aggregator', '(server)'], S20, 'bold', 'middle'))
    b.append(F.text(20, 320, ['The raw data remain on each device'], S20, 'normal', 'start', GREEN_D, italic=True))
    b.append(f'<rect x="395" y="270" width="240" height="84" rx="8" fill="{F.RED_L}" stroke="{F.RED}" stroke-width="1.3"/>')
    b.append(icon('warning', 406, 290, 44, RED_D))
    b.append(F.text(460, 312, ['Must be trusted', 'by all participants'], S20, 'normal', 'start', F.INK))
    b.append(bold_arrow(515, 269, 515, 242, color=RED_D))
    b.append(F.text(940, 28, ['What can go wrong'], S22, 'bold', 'middle', RED_D))
    tiles = [('eye', 'Leakage', ['An update reveals', 'the training data']),
             ('skull', 'Poisoning', ['A corrupted update', 'damages the model']),
             ('mask-happy', 'Fake participants', ['One attacker with', 'many identities']),
             ('user-minus', 'Free riding', ['The model obtained', 'without training'])]
    for i, (name, title, lines) in enumerate(tiles):
        x, y = 660 + (i % 2) * 285, 56 + (i // 2) * 150
        b.append(f'<rect x="{x}" y="{y}" width="275" height="134" rx="8" fill="{F.RED_L}" stroke="{F.RED}" stroke-width="1.3"/>')
        b.append(icon(name, x + 12, y + 18, 42))
        b.append(F.text(x + 64, y + 40, [title], S20, 'bold', 'start', RED_D))
        b.append(F.text(x + 14, y + 96, lines, S20, 'normal', 'start', F.INK))
    b.append(f'<rect x="20" y="400" width="560" height="120" rx="8" fill="{F.AQUA_L}" stroke="{F.AQUA}" stroke-width="1.3"/>')
    b.append(icon('eye-slash', 36, 432, 56, GREEN_D))
    b.append(F.text(112, 434, ['PRIVACY REQUIRES'], S20, 'bold', 'start', GREEN_D))
    b.append(F.text(112, 478, ['No party observes an', 'individual update'], S20, 'normal', 'start'))
    b.append(f'<circle cx="620" cy="460" r="28" fill="#ffffff" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(F.text(620, 460, ['vs'], S22, 'bold', 'middle', NAVY))
    b.append(f'<rect x="660" y="400" width="560" height="120" rx="8" fill="{F.RED_L}" stroke="{F.RED}" stroke-width="1.3"/>')
    b.append(icon('magnifying-glass', 676, 432, 56, RED_D))
    b.append(F.text(752, 434, ['SECURITY REQUIRES'], S20, 'bold', 'start', RED_D))
    b.append(F.text(752, 478, ['Some party verifies', 'every update'], S20, 'normal', 'start'))
    b.append(f'<rect x="20" y="556" width="1200" height="124" rx="8" fill="{FG.GOLD}" stroke="{FG.GOLD_EDGE}" stroke-width="1.3"/>')
    b.append(icon('cube', 40, 586, 64))
    b.append(F.text(124, 596, ['BLOCKCHAIN-BASED PPML'], S20, 'bold', 'start', NAVY))
    b.append(F.text(124, 644, ['The nodes of a ledger replace the trusted aggregator and verify the updates,',
                               'while privacy-preserving techniques keep the updates confidential'], S20, 'normal', 'start'))
    return F.render(fig_name, W, H, ''.join(b))


def roadmap(fig_name='organisation'):
    """the organisation of the paper: Sections I to VII, with the four research questions and the subsections answering them"""
    W, H, b = 1240, 860, []
    top = [('book-open', 'I  Introduction', ['Related surveys and gaps', '(Table I); contributions']),
           ('brain', 'II  Background', ['NG-IoT, FL, techniques,', 'blockchain, threats']),
           ('list-checks', 'III  Methodology', ['Search, selection (Fig. 3),', 'extraction, quality'])]
    for i, (name, title, lines) in enumerate(top):
        x = 20 + i * 410
        b.append(tile(x, 20, 380, 120, name, title, lines, F.BLUE_XL, F.BLUE, NAVY))
        if i < 2:
            b.append(bold_arrow(x + 382, 80, x + 409, 80))
    b.append(bold_arrow(620, 142, 620, 175))
    b.append(f'<rect x="20" y="176" width="1200" height="44" rx="8" fill="{NAVY}"/>')
    b.append(F.text(620, 198, ['IV  Results: 45 designs, classified by the role of the blockchain (IV-A, IV-B)'], S20, 'bold', 'middle', '#ffffff'))
    rqs = [('lock', 'RQ1 (IV-C)', ['Which privacy-', 'preserving techniques', 'do the designs use?']),
           ('cube', 'RQ2 (IV-D)', ['What role does the', 'blockchain play in', 'the designs?']),
           ('skull', 'RQ3 (IV-E)', ['Which security threats', 'do the designs', 'address and test?']),
           ('timer', 'RQ4 (IV-F)', ['How are the designs', 'evaluated?'])]
    for i, (name, title, lines) in enumerate(rqs):
        x = 20 + i * 305
        b.append(f'<rect x="{x}" y="244" width="290" height="190" rx="8" fill="#ffffff" stroke="{NAVY}" stroke-width="1.4"/>')
        b.append(icon(name, x + 14, 258, 48))
        b.append(F.text(x + 76, 284, [title], S20, 'bold', 'start', NAVY))
        b.append(F.text(x + 145, 362, lines, S20, 'normal', 'middle'))
        b.append(curve_arrow(x + 145, 436, 380 + i * 160, 486))
    b.append(f'<rect x="220" y="486" width="800" height="90" rx="8" fill="{FG.GOLD}" stroke="{FG.GOLD_EDGE}" stroke-width="1.3"/>')
    b.append(icon('target', 240, 507, 48))
    b.append(F.text(304, 512, ['IV-G  Synthesis'], S20, 'bold', 'start', NAVY))
    b.append(F.text(304, 548, ['Every design against six properties of privacy and security (Table V)'], S20, 'normal', 'start'))
    b.append(bold_arrow(620, 578, 620, 611))
    end = [('warning', 'V  Discussion', ['Principal findings;', 'six open challenges']),
           ('scales', 'VI  Limitations', ['Search, screening', 'and scope']),
           ('seal-check', 'VII  Conclusion', ['Findings and', 'two directions'])]
    for i, (name, title, lines) in enumerate(end):
        x = 20 + i * 410
        b.append(tile(x, 612, 380, 120, name, title, lines, F.BLUE_XL, F.BLUE, NAVY))
        if i < 2:
            b.append(bold_arrow(x + 382, 672, x + 409, 672))
    return F.render(fig_name, W, H, ''.join(b))


def main(out):
    out = pathlib.Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    F.OUT = out
    print(problem('problem_v122'))
    print(roadmap('roadmap_v122'))


def build():
    """the two figures of the paper, written where the paper's figures are built (called by data_v68.py)"""
    problem()
    roadmap()


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--preview':
        main(sys.argv[2])
    else:
        sys.exit(__doc__)
