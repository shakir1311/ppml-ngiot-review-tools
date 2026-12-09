#!/usr/bin/env python3
"""Draws the Research Design Plan's problem figure: why updates in federated learning cannot simply be hidden or simply be checked, as an editable one-slide PowerPoint with a PNG preview, one new version per run.

From version 3 (the author, of version 2: "the diagram does not correctly depict the problem. it just place two similar
diagrams side by side"), one picture: edge clients, one of them malicious, send their updates over a network (version 5: any link, wired, wireless or 5G;
versions 3 and 4 named a 5G link) to a single server that
builds the global model; red notes mark where each part of the problem arises (the server can read an update and infer the client's
data; a poisoned update damages the global model; the single server must be trusted; every defence costs the edge clients computation
and network traffic); a strip under the picture states the server's dilemma (hiding the updates stops the check, checking them exposes
them); a bar states the research problem. Versions 1 and 2 drew two side-by-side panels, hide against check. The style is that of the
plan's other figure (scripts/rdp/rdp_diagram.py) and of the PhD poster, whose drawing helpers and icons it uses (Phosphor duotone in
navy; Source Sans Pro). Colour carries meaning: blue the honest clients, red the malicious client and the problems, navy the server,
the link and the model. Text is 12 pt or larger on a canvas 8.5 inches wide, so 8 pt or larger at the plan's 15 cm figure width.

Usage: python3 scripts/rdp/rdp_problem_diagram.py <version>        e.g. 1
       writes phdproposal/RDP/figures/RDP-PROBLEM-FIGURE-V<version>-<date>.pptx and its .png; an existing version is never overwritten
       python3 scripts/rdp/rdp_problem_diagram.py --print <version>
       exports an existing version at 300 dpi (<stem>-300dpi.png, through PDF) for the Word plan, without redrawing it
"""
import datetime
import importlib.util
import os
import pathlib
import subprocess
import sys

from pptx import Presentation

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'phdproposal' / 'RDP' / 'figures'
STEM = 'RDP-PROBLEM-FIGURE'

spec = importlib.util.spec_from_file_location('poster', ROOT / 'scripts' / 'poster' / 'winter_poster_2026.py')
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
E, text, box, pic, connector = P.E, P.text, P.box, P.pic, P.connector
CENTER, MIDDLE, OVAL = P.CENTER, P.MIDDLE, P.MSO_SHAPE.OVAL

W, H = 8.5, 5.35                      # canvas, inches
X, IW = 0.3, 8.5 - 0.6                # content left edge and width


def node(shapes, cx, cy, d, icon, col, tint, lw=2.0):
    """a circle with an icon in it, centred at (cx, cy)"""
    box(shapes, cx - d / 2, cy - d / 2, d, d, fill=tint, line=col, lw=lw, shape=OVAL)
    s = d * 0.6
    pic(shapes, icon, cx - s / 2, cy - s / 2, s)


def note(shapes, x, y, w, icon, lines, col=None, bold_first=False):
    """an icon with one or two short lines of text beside it"""
    col = col or P.RED
    pic(shapes, icon, x, y + 0.02, 0.32)
    paras = [[(ln, {'size': 12, 'color': col, 'bold': bold_first and k == 0})] for k, ln in enumerate(lines)]
    text(shapes, x + 0.38, y, w - 0.38, 0.22 * len(lines) + 0.1, paras, line=0.95)


def problem(shapes):
    """the picture: clients over a 5G link to a single server and the global model, with the problems marked where they arise"""
    cy = 1.55                                            # the row of the flow
    # the edge clients: two honest, one malicious
    ccx, d = 0.85, 0.56
    text(shapes, 0.25, 0.12, 1.2, 0.28, [[('Edge clients', {'bold': True, 'size': 12, 'color': P.BLUE})]], align=CENTER)
    tower = (2.45, cy)
    for k, yy in enumerate([cy - 0.78, cy, cy + 0.78]):
        bad = k == 2
        col, tint, icon = (P.RED, P.RED_TINT, 'attacker') if bad else (P.BLUE, P.BLUE_TINT, 'device_phone')
        node(shapes, ccx, yy, d, icon, col, tint)
        connector(shapes, ccx + d / 2 + 0.03, yy, tower[0] - 0.55, tower[1] + (yy - cy) * 0.2, col, 2.0)
    text(shapes, ccx + 0.32, cy + 0.78 + 0.05, 1.2, 0.26, [[('malicious', {'size': 12, 'color': P.RED})]])
    # the network: any link, wired, wireless or 5G (from version 5; the author: "5g is a prt but not the centrel theme")
    box(shapes, tower[0] - 0.52, cy - 0.25, 1.04, 0.5, fill=P.NAVY_TINT, line=P.NAVY, lw=2.0, radius=0.25)
    text(shapes, tower[0] - 0.52, cy - 0.25, 1.04, 0.5, [[('Network', {'bold': True, 'size': 12, 'color': P.NAVY})]], align=CENTER, anchor=MIDDLE)
    # the single server
    sx = 4.55
    connector(shapes, tower[0] + 0.55, cy, sx - 0.45, cy, P.NAVY, 2.0)
    node(shapes, sx, cy, 0.8, 'server', P.NAVY, P.NAVY_TINT)
    text(shapes, sx - 1.1, cy + 0.44, 2.2, 0.5, [[('Single server', {'bold': True, 'size': 12, 'color': P.NAVY})],
                                                [('must be trusted', {'size': 12, 'color': P.RED})]], align=CENTER, line=0.95)
    # the global model
    mx = 6.75
    connector(shapes, sx + 0.43, cy, mx - 0.38, cy, P.NAVY, 2.0)
    node(shapes, mx, cy, 0.7, 'learn', P.NAVY, P.NAVY_TINT)
    text(shapes, mx - 1.0, cy + 0.39, 2.0, 0.26, [[('Global model', {'bold': True, 'size': 12, 'color': P.NAVY})]], align=CENTER)
    # the problems, where they arise
    note(shapes, 3.05, 0.12, 2.75, 'leaking', ['The server sees each update', "and can infer the client's data"])
    connector(shapes, 4.35, 0.66, sx - 0.12, cy - 0.42, P.RED, 1.25, head=False, dash=True)     # the note to the server
    note(shapes, 5.95, 0.12, 2.3, 'poisoning', ['A poisoned update', 'damages the global model'])
    connector(shapes, 6.85, 0.66, mx, cy - 0.37, P.RED, 1.25, head=False, dash=True)            # the note to the model
    note(shapes, 0.3, 2.72, 3.6, 'measured', ['Every defence costs edge clients', 'computation and network traffic'])
    # the server's dilemma, under the server
    dy = 3.45
    connector(shapes, sx, cy + 0.98, sx, dy - 0.04, P.RED, 2.0)
    text(shapes, sx + 0.1, 2.78, 2.2, 0.28, [[("the server's dilemma", {'italic': True, 'bold': True, 'size': 12, 'color': P.RED})]])
    box(shapes, X, dy, IW, 1.0, fill=P.RED_TINT, line=P.RED, lw=1.5, radius=0.1)
    half = IW / 2
    note(shapes, X + 0.35, dy + 0.15, half - 0.7, 'data_locked',
         ['Hide the updates:', 'the data stay private,', 'but poisoning goes unseen'], col=P.INK, bold_first=True)
    box(shapes, X + half - 0.24, dy + 0.26, 0.48, 0.48, fill='FFFFFF', line=P.RED, lw=1.5, shape=OVAL)
    text(shapes, X + half - 0.3, dy + 0.26, 0.6, 0.48, [[('vs', {'bold': True, 'size': 13, 'color': P.RED})]], align=CENTER, anchor=MIDDLE)
    note(shapes, X + half + 0.5, dy + 0.15, half - 0.7, 'security',
         ['Check the updates:', 'poisoning is caught,', 'but every update is seen'], col=P.INK, bold_first=True)
    return dy + 1.0


def build(version):
    OUT.mkdir(parents=True, exist_ok=True)
    stem = f'{STEM}-V{version}-{datetime.date.today().isoformat()}'
    pptx_path = OUT / f'{stem}.pptx'
    if any(OUT.glob(f'{STEM}-V{version}-*.pptx')):
        sys.exit(f'version {version} exists: every change is a new version')
    prs = Presentation()
    prs.slide_width, prs.slide_height = E(W), E(H)
    shapes = prs.slides.add_slide(prs.slide_layouts[6]).shapes
    bottom = problem(shapes)
    by = bottom + 0.2
    box(shapes, X, by, IW, 0.62, fill=P.NAVY_TINT, line=P.NAVY, lw=1.5, radius=0.1)
    text(shapes, X + 0.2, by, IW - 0.4, 0.62, [[('Research problem: ', {'bold': True, 'size': 13, 'color': P.NAVY}),
                                    ('verify every update without anyone seeing it, without a central server, at a cost edge clients can afford',
                                     {'size': 13, 'color': P.NAVY})]], align=CENTER, anchor=MIDDLE)
    prs.save(str(pptx_path))
    subprocess.run(['soffice', '--headless', '--convert-to', 'png', '--outdir', str(OUT), str(pptx_path)], env=fonts_env(),
                   check=True, capture_output=True)
    print(f'{pptx_path.relative_to(ROOT)} and .png written; content ends at {by + 0.62:.2f} of {H} in')


def fonts_env():
    """LibreOffice with a font configuration that includes the user's fonts (Source Sans Pro), as for the plan's other figure"""
    conf = OUT / '.fonts.conf'
    if not conf.exists():
        conf.write_text('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                        f'<include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>{pathlib.Path.home() / "Library" / "Fonts"}</dir>'
                        '<dir>/Library/Fonts</dir><dir>/System/Library/Fonts</dir></fontconfig>')
    return dict(os.environ, FONTCONFIG_FILE=str(conf))


def print_png(version):
    """an existing version at 300 dpi, for the Word plan: PowerPoint to PDF (LibreOffice), PDF to PNG (pdftoppm)"""
    found = sorted(OUT.glob(f'{STEM}-V{version}-*.pptx'))
    if not found:
        sys.exit(f'no version {version}')
    pptx_path = found[0]
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', str(OUT), str(pptx_path)], env=fonts_env(),
                   check=True, capture_output=True)
    out = OUT / f'{pptx_path.stem}-300dpi'
    subprocess.run(['pdftoppm', '-r', '300', '-png', '-singlefile', str(pptx_path.with_suffix('.pdf')), str(out)], check=True)
    print(f'{out.relative_to(ROOT)}.png written (300 dpi)')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--print' and sys.argv[2].isdigit():
        print_png(int(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1].isdigit():
        build(int(sys.argv[1]))
    else:
        sys.exit(__doc__)
