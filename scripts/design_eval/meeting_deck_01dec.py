#!/usr/bin/env python3
"""Builds the slides for the supervision meeting of 1 December 2026: the Research Design Plan (V19) and the analysis of the 48 designs not carried forward, in the author's biweekly format.

The deck is meetings/1Dec2026/1Dec2026.pptx (10 x 6 in), copied from the last biweekly deck (17Nov2026.pptx): its two standing
opening slides (Project Brief, Proposed Solution) and its agenda slide are kept, every later slide is dropped, and the content
slides follow the deck's pattern (a 20-point title, an 11-point grey lead, a plain table, on the Blank layout). The author asked
for an agenda on the plan and the design analysis, two slides on the plan and three on the design analysis (slides 1 to 3 of
Docs/PHASE2-DESIGNS-NOT-CARRIED-FORWARD-V6-2026-12-01.html), "Dont add any garbage or confusing details", and then "the plan for
experimentation in the agenda and 1 slide in the end for it" (from design-evaluation/study/FRAMEWORK.md, the plan's method and
the study README), followed by two slides on the datasets and on the nodes and hardware of the six designs against ours ("this
mac is the hardware"), from each design's study record (reader.json), datasets/CREDIBILITY.json and the Phase 2 report. The plan's text is
taken from phdproposal/RDP/RDP-V19-2026-12-01.md; the design slides read the same records as the document (CARDS.json and
CARRY-OVER-V7-2026-12-01.json, counts computed by carry_over_report.stats; slide 6 says what each group offers, from the
record's groups, each checked to cover its group exactly), so slides and document agree. The six ideas are
on one slide in full, as in the document; the slides carry no speaker notes (the author: "i told you to put the slide3 in 1
slide"). The build is repeatable: run on its own output it gives the same deck. Writes the deck in place.

Usage: python3 scripts/design_eval/meeting_deck_01dec.py [deck.pptx]
"""
import collections, copy, pathlib, re, sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from carry_over_report import STUDY, load, stats   # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
MEET = ROOT / 'meetings' / '1Dec2026'
DECK = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else MEET / '1Dec2026.pptx'
FIGURE = ROOT / 'phdproposal' / 'RDP' / 'figures' / 'RDP-FIGURE-V3-2026-12-01-300dpi.png'
RECORD = STUDY / 'CARRY-OVER-V7-2026-12-01.json'
KEEP = 3                                   # Project Brief, Proposed Solution, agenda
AGENDA = ['Research Design Plan (V19)', 'Analysis of the 48 designs not carried forward', 'Plan for experimentation']
GREY, INK, TINT = RGBColor(0x7F, 0x7F, 0x7F), RGBColor(0x1D, 0x23, 0x30), RGBColor(0xF2, 0xF2, 0xF2)
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'

prs = Presentation(str(DECK))
BLANK = next(lay for lay in prs.slide_layouts if lay.name == 'Blank')


# ------------------------------------------------------------------------------------------------ the deck's own pattern
def drop_after(keep):
    ids = prs.slides._sldIdLst
    for sid in list(ids)[keep:]:
        prs.part.drop_rel(sid.rId)
        ids.remove(sid)


def set_agenda(lines):
    """The agenda slide keeps its 'Agenda' heading and the blank line under it; the item lines after them are replaced by
    `lines`, each in the style of the first old item (or of the heading, if no item is left)."""
    body = next(sh for sh in prs.slides[KEEP - 1].shapes if sh.has_text_frame).text_frame._txBody
    paras = body.findall(A + 'p')
    text = lambda p: ''.join(t.text or '' for t in p.iter(A + 't')).strip()
    head = next(i for i, p in enumerate(paras) if text(p) == 'Agenda')
    items = [p for p in paras[head + 1:] if p.find(A + 'r') is not None]
    model = copy.deepcopy(items[0] if items else paras[head])
    for p in items:
        body.remove(p)
    last = body.findall(A + 'p')[-1]
    for line in lines:
        p = copy.deepcopy(model)
        for r in p.findall(A + 'r')[1:]:
            p.remove(r)
        p.find(A + 'r').find(A + 't').text = line
        last.addnext(p)
        last = p


def content_slide(title, lead):
    """Title and grey lead line at the deck's positions."""
    sl = prs.slides.add_slide(BLANK)
    t = sl.shapes.add_textbox(Inches(0.34), Inches(0.22), Inches(9.33), Inches(0.44)).text_frame
    t.word_wrap = True
    r = t.paragraphs[0].add_run(); r.text = title; r.font.size = Pt(20); r.font.bold = True
    if lead:
        tf = sl.shapes.add_textbox(Inches(0.34), Inches(0.72), Inches(9.33), Inches(0.47)).text_frame
        tf.word_wrap = True
        r = tf.paragraphs[0].add_run(); r.text = lead; r.font.size = Pt(11); r.font.color.rgb = GREY
    return sl


def fill(cell, value, size, bold=False):
    """A cell's text; a tuple (bold part, rest) sets only its first part in bold."""
    tf = cell.text_frame
    tf.text = ''
    parts = value if isinstance(value, tuple) else (str(value), '') if bold else ('', str(value))
    for k, part in enumerate(parts):
        if part:
            r = tf.paragraphs[0].add_run(); r.text = part; r.font.size = Pt(size); r.font.bold = (k == 0)


def table(sl, head, rows, widths, top, size=10, row_h=0.36, left=0.34):
    """The deck's plain table (No Style, Table Grid): bold header, bold first column."""
    n, m = len(rows) + 1, len(head)
    shp = sl.shapes.add_table(n, m, Inches(left), Inches(top), Inches(sum(widths)), Inches(row_h * n))
    tblPr = shp._element.graphic.graphicData.tbl.tblPr
    for attr in ('firstRow', 'bandRow'):
        tblPr.set(attr, '0')
    sid = tblPr.find(A + 'tableStyleId')
    if sid is not None:
        sid.text = '{5940675A-B579-460E-94D1-54222C63F5DA}'
    tb = shp.table
    for j, w in enumerate(widths):
        tb.columns[j].width = Inches(w)
    tb.rows[0].height = Inches(0.32)
    for j, h in enumerate(head):
        fill(tb.cell(0, j), h, size, bold=True)
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            fill(tb.cell(i, j), v, size, bold=(j == 0 and not isinstance(v, tuple)))
    return tb


def text_box(sl, x, y, w, h, runs_by_para, size=11):
    """A plain text box; each paragraph is a list of (text, bold, colour or None)."""
    tf = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    for i, runs in enumerate(runs_by_para):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(3)
        for text, bold, colour in runs:
            r = p.add_run(); r.text = text; r.font.size = Pt(size); r.font.bold = bold
            if colour is not None:
                r.font.color.rgb = colour
    return tf


def tiles(sl, items, top, height=1.45, left=0.34, width=9.32, gap=0.15):
    """Number tiles: a large count over a short label, on a light grey card; an optional third item is a line on what it
    means for the proposed design, set under the label."""
    w = (width - gap * (len(items) - 1)) / len(items)
    for k, (num, label, *why) in enumerate(items):
        x = left + k * (w + gap)
        card = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(top), Inches(w), Inches(height))
        card.adjustments[0] = 0.08
        card.fill.solid(); card.fill.fore_color.rgb = TINT; card.line.fill.background(); card.shadow.inherit = False
        tf = card.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = tf.margin_right = Inches(0.14); tf.margin_top = Inches(0.14)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        r = p.add_run(); r.text = str(num); r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = INK
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.LEFT
        r = p2.add_run(); r.text = label; r.font.size = Pt(11); r.font.color.rgb = INK
        if why:
            p3 = tf.add_paragraph(); p3.alignment = PP_ALIGN.LEFT; p3.space_before = Pt(8)
            r = p3.add_run(); r.text = why[0]; r.font.size = Pt(10); r.font.italic = True; r.font.color.rgb = INK


# ------------------------------------------------------------------------------------------------ the records
nc, rec = load(RECORD)
s, _ = stats(nc)
tiers = collections.Counter(d['tier'] for d in rec['designs'].values())
assert s['n_all'] == 48 and tiers['anchor'] == 1, (s['n_all'], tiers)


def split_idea(bullet):
    """'**Name** (source). First sentence. The rest.' -> name, source, first sentence, the rest."""
    m = re.match(r'\*\*(.+?)\*\* \((.+?)\)\. (.+)$', bullet)
    name, source, rest = m.groups()
    parts = re.split(r'(?<!al)\. ', rest, maxsplit=1)
    first = parts[0] + ('.' if not parts[0].endswith('.') else '')
    return name, source, first, (parts[1] if len(parts) > 1 else '')


IDEAS = [split_idea(b) for b in rec['slides'][2]['bullets']]
assert len(IDEAS) == 6

# ------------------------------------------------------------------------------------------------ the deck
drop_after(KEEP)
set_agenda(AGENDA)

# 1. the plan: questions and hypotheses
sl = content_slide('Research Design Plan — questions and hypotheses',
                   'The plan (V19) tests one proposed design. Each null hypothesis is that the two groups do not differ.')
text_box(sl, 0.34, 1.2, 9.33, 0.75, [
    [('RQ1. ', True, None), ('Can a probe check proved in zero knowledge on a permissioned ledger protect FL against poisoning '
                             'without revealing client updates?', False, None)],
    [('RQ2. ', True, None), ('What does checking with a zero-knowledge proof cost an edge client, compared with checking by '
                             'secret sharing?', False, None)]], size=11)
table(sl, ['Hypothesis', 'Compares (independent)', 'Measures (dependent)'], [
    [('H1 (RQ1). ', 'Probes revealed only after clients commit their models let fewer poisoned updates through than a fixed set of '
      'probes known in advance.'), 'probes revealed after commitment / fixed in advance', 'percentage of poisoned updates let through'],
    [('H2 (RQ2). ', 'On emulated edge clients, checking a model by secret sharing takes less time per round than checking it with a '
      'zero-knowledge proof.'), 'secret sharing / zero-knowledge proof', 'seconds per round spent on checking'],
    [('H3 (RQ1). ', 'With non-IID data, the probe check wrongly rejects fewer honest clients than FoolsGold.'),
     'probe check / FoolsGold', 'percentage of honest clients rejected']],
    [5.0, 2.2, 2.13], top=2.05, size=10.5, row_h=0.62)

# 2. the plan: how the hypotheses are tested
sl = content_slide('Research Design Plan — how the hypotheses are tested',
                   'Each hypothesis compares two groups of runs that differ in one thing only.')
table(sl, ['Item', 'Choice'], [
    ['Data', 'MNIST, a public dataset; no data are collected. The small model FedTemporal used on MNIST.'],
    ['Set-up', '20 clients, 50 rounds, 20% malicious clients (label flipping), in the Gotham test-bed; some clients behind a '
               'simulated 5G edge; each client capped, for example at 2 cores and 2 GB.'],
    ['Sample', 'One run is one sample. A pilot of 5 runs per group, then at least 10 runs per group.'],
    ['Analysis', "A t-test (Welch's version) at the 5% level, made stricter for three tests. Each hypothesis is reported as "
                 'supported or not supported.'],
    ['Before', 'Stage 2: the six published designs with runnable code are rerun in the same test-bed as baselines.'],
    ['Ethics', 'No human participants. Approval EMS11288.']],
    [0.95, 4.15], top=1.25, size=10, row_h=0.55)
fig_h = 4.6
fig_w = fig_h * 2550 / 2895
sl.shapes.add_picture(str(FIGURE), Inches(10 - 0.34 - fig_w), Inches(1.25), Inches(fig_w), Inches(fig_h))

# 3. the 48 at a glance
sl = content_slide('The 48 designs not carried forward — at a glance',
                   'Read on their design alone, from their verified records, so that missing code would not hide a useful idea.')
text_box(sl, 0.34, 1.25, 9.33, 0.9, [
    [(f'{s["n_all"]} blockchain-based federated learning designs: {s["n_review"]} from the review, {s["n_new"]} from the new search.', False, None)],
    [(f'Not carried forward because their code was missing ({s["n_nocode"]}), had no licence ({s["n_nolicence"]}) or was not '
      f'declared in the paper ({s["n_undeclared"]}).', False, None)]], size=12)
G = rec['groups']
for t, g in G.items():   # each group covers its tier exactly
    ids = g.get('ids') or [i for part in g['parts'] for i in part['ids']]
    assert sorted(ids) == sorted(i for i, x in rec['designs'].items() if x['tier'] == t), t
know = '; '.join(f"{p['label']} ({len(p['ids'])}): {p['text']}" for p in G['know']['parts']) + '.'
none = '; '.join(f"{len(p['ids'])} {p['text']}" for p in G['none']['parts']) + '.'
table(sl, ['Group', 'Designs', 'What they offer'], [
    ['Already the anchor', str(tiers['anchor']), G['anchor']['text']],
    ['Ideas to take now', str(tiers['carry']), G['carry']['text']],
    ['Ideas for later', str(tiers['know']), know],
    ['Not used in the proposed design', str(tiers['none']), none[0].upper() + none[1:]]],
    [1.55, 0.75, 7.03], top=2.05, size=10, row_h=0.62)

# 4. where they fall short
sl = content_slide('The 48 designs — where they fall short', f'Counts out of the {s["n_all"]}.')
tiles(sl, [(s['n_trust_any'], 'rely on a trusted server or a central authority', 'The proposed design has no central server.'),
           (s['n_sees'], 'let the party that checks the updates see them', 'In the proposed design, no validator sees an update.'),
           (s['n_c3'], 'test poisoning, fake clients or free riding (one tests free riding)',
            'H1 and H3 test poisoning; free riding is measured.'),
           (s['n_c1'], 'measure cost on device-class hardware', 'H2 measures cost on emulated edge clients.'),
           (s['n_notviable'], 'cannot be built from the paper', 'Their ideas can be used, but they cannot be rerun as baselines.')],
      top=1.35, height=2.1)

# 5. what the proposed design can take
sl = content_slide('What the proposed design can take', None)
cw, ch, gx, gy, x0, y0 = 3.0, 2.42, 0.16, 0.14, 0.34, 0.8
for k, (name, source, first, rest) in enumerate(IDEAS):
    x, y = x0 + (k % 3) * (cw + gx), y0 + (k // 3) * (ch + gy)
    card = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(cw), Inches(ch))
    card.adjustments[0] = 0.05
    card.fill.solid(); card.fill.fore_color.rgb = TINT; card.line.fill.background(); card.shadow.inherit = False
    tf = card.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.1); tf.margin_top = Inches(0.08); tf.margin_bottom = Inches(0.04)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = name; r.font.size = Pt(11.5); r.font.bold = True; r.font.color.rgb = INK
    p = tf.add_paragraph(); p.alignment = PP_ALIGN.LEFT; p.space_after = Pt(3)
    r = p.add_run(); r.text = source; r.font.size = Pt(9); r.font.color.rgb = GREY
    p = tf.add_paragraph(); p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = f'{first} {rest}'.strip(); r.font.size = Pt(9.5); r.font.color.rgb = INK

# 6. the plan for experimentation
sl = content_slide('Plan for experimentation',
                   'All experiments run in emulation: clients and validators are containers in the Gotham test-bed with its simulated 5G edge.')
table(sl, ['Step', 'What happens'], [
    ['1. Baselines', 'The six published designs run as their papers describe, then in Gotham. A run matches when the paper\'s value '
                     'lies within our mean plus or minus two standard deviations over 5 runs; otherwise we set our own baseline from '
                     '10 runs (30 at most). zkPET and FL-BC-IDS ran in October; the other four have not run yet. PoL-BFL and RoFL '
                     'need a GPU (x86) machine at their papers\' scale.'],
    ['2. Build', 'The proposed design, with the five gaps from the design analysis closed.'],
    ['3. Pilot', '5 runs per group, to set how many runs are needed.'],
    ['4. Run', 'H1 to H3 on MNIST: 20 clients, 50 rounds, at least 10 runs per group.'],
    ['5. Analyse and report', 'A t-test at the 5% level; each hypothesis supported or not supported. If not supported, the design '
                              'is revised and run again.']],
    [1.7, 7.63], top=1.3, size=11, row_h=0.5)

# 7. datasets
sl = content_slide('Plan for experimentation — datasets',
                   'Each baseline uses its own paper\'s datasets; the hypotheses use MNIST.')
table(sl, ['Design', 'Datasets in its paper', 'Source'], [
    ['zkPET', 'Hourly electricity load of 321 households, 2012 to 2014', 'UCI Electricity Load Diagrams, 2011 to 2014 (Trindade, 2015)'],
    ['FL-BC-IDS', 'CICIoV2024 (attacks on a car\'s CAN bus); CSE-CIC-IDS2018 (network intrusions)',
     'Canadian Institute for Cybersecurity (the 2018 set with the Communications Security Establishment)'],
    ['PoL-BFL', 'CIFAR-10 and CIFAR-100 (small colour images); FEMNIST (handwritten characters)', 'Krizhevsky, 2009; the LEAF benchmark'],
    ['RoFL', 'Federated MNIST (handwritten digits, by writer); CIFAR-10; Shakespeare; two small image sets for backdoor tests',
     'TensorFlow Federated and LEAF; Krizhevsky, 2009; ARDIS and Wang et al., 2020'],
    ['zkPoT', 'None named: 262,144 random records of 1,024 features', 'Generated by its code'],
    ['zk-DEAP', 'None: small numbers that each participant encrypts', 'Not applicable']],
    [1.15, 4.4, 3.78], top=1.2, size=10, row_h=0.43)
text_box(sl, 0.34, 4.42, 9.33, 1.45, [
    [('Baselines: ', True, None), ('we run each of the six with the datasets of its own paper, so that our runs can be checked '
                                   'against its published results.', False, None)],
    [('Hypotheses H1 to H3, tested on our proposed design: MNIST ', True, None), ('(handwritten digits, 70,000 images). It is '
     'public, so no data are collected, and FLTrust, ByITFL, FedTemporal and FoolsGold used it, so our results can be set beside '
     'theirs.', False, None)],
    [('MNIST would not suit all six: ', True, None), ('it fits PoL-BFL and RoFL, but zkPET forecasts electricity use, FL-BC-IDS '
     'detects attacks in network and car-bus records, and zkPoT and zk-DEAP use no real dataset.', False, None)]], size=10.5)

# 8. nodes and hardware
sl = content_slide('Plan for experimentation — nodes and hardware',
                   'Our hardware for every run: this Mac (MacBook Pro, Apple M5 Max, 18 cores, 48 GB memory), with Gotham running on it.')
table(sl, ['Design', 'Nodes in its paper', 'Hardware in its paper', 'On this Mac'], [
    ['zkPET', '321 sites in 3 clusters; federated proofs on a cluster of 65', 'One cloud server: 8 virtual CPUs, 16 GB',
     'Runs here (ran in October)'],
    ['FL-BC-IDS', '4 vehicles (2 roadside units x 2); 20 in the stress test; 200 for scaling', 'A Windows PC (x86); processor and memory not stated',
     'Runs here with an arm64 build; a local chain replaces the public test network'],
    ['PoL-BFL', '50 clients (10 malicious); 100 and 200 for scaling', 'A workstation: 16-core Intel i7, 64 GB, two RTX 4090 GPUs',
     'Reduced: no CUDA GPU here, so a smaller run on the processor'],
    ['RoFL', '48 clients end to end; 100 and 3,383 in its analysis', 'Amazon cloud: five 36-core servers; a 2-core, 2 GB machine as the small client',
     'Not here as published: needs an x86 Linux machine'],
    ['zkPoT', 'One prover (512 parties simulated inside it)', 'A Google Cloud server with 512 GB memory, one thread',
     'Smaller sizes only (48 GB here)'],
    ['zk-DEAP', '5 to 500 participants', 'A laptop: Intel i7-1255U, 16 GB', 'Runs here (no GPU needed)']],
    [1.1, 2.75, 2.85, 2.63], top=1.2, size=9.5, row_h=0.45)
text_box(sl, 0.34, 4.75, 9.33, 1.1, [
    [('Ours, for H1 to H3: ', True, None), ('20 clients and the validators, as containers in Gotham on this Mac; each client capped, '
     'for example at 2 cores and 2 GB. The number of validators is set when the design is built.', False, None)]], size=11)

prs.save(str(DECK))
print(f'{DECK.relative_to(ROOT)}: {len(prs.slides)} slides')
