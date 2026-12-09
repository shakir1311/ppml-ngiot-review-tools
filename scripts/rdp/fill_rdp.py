#!/usr/bin/env python3
"""Fills the University's blank Research Design Plan template (RD03) from a Markdown source and writes a new Word file, never over an existing one.

The source (phdproposal/RDP/RDP-V<n>-<date>.md) holds the header rows as "- Label: value" lines before the first "## " heading,
then one "## " section per row of the template, in the template's order: Title, Introduction, Research Problem, Research question
or Hypothesis, Methods, Type of analysis. Inside a section: paragraphs, "- " bullets, **bold**, and a pipe table (set as a small
table inside the template's cell; "<br>" starts a new line in a table cell). The template's own labels, fonts and page set-up are
kept; only the empty cells are filled. Notes: a marker [^key] in the text becomes a Word footnote whose text is given on a line
"[^key]: text" anywhere in the source; footnotes are numbered in the order of their markers, and every marker needs its note.
A "## References" section, which the template lacks, is added as a heading row and a content row at the end of its table, in
the template's style; its entries are lines "[n] ..." set with a hanging indent. Since V28 of the plan a "## Definitions" section
(the terms, one paragraph each, in place of footnotes) is added in the same way, in the order of the source. *Italic* is kept as italic. A line
"![Figure n. caption](path)" places the image (path relative to the source file) across the cell's width, centred, with its caption
below, "Figure n." in bold. A line "{widths: 6.4, 6.4, 2.6}" just before a table sets its column widths in centimetres; a label
paragraph just before a table is kept on the same page as the table, and since V21 of the plan a table is kept on one page (every
row but the last keeps with the next; the header row repeats should a long table still break), so that no header row is left alone
at the foot of a page.

Usage: python3 scripts/rdp/fill_rdp.py <source.md> <output.docx> [--pt 10.5]
       --pt sets the size of the body text (11 pt unless given), for a plan that must stay on two pages.
       --after sets the space after each body paragraph (4 pt unless given).
"""
import copy
import pathlib
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.opc.constants import CONTENT_TYPE as CT, RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = pathlib.Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / 'phdproposal' / 'RDP' / 'Research Design Plan (blank template).docx'
FIELDS = ['Student Number', 'Degree', 'Supervisors', 'School', 'Department']
EXTRA_SECTIONS = ('Definitions', 'References')     # sections the template lacks, added after its last row (Definitions from V28)
BODY_PT, TABLE_PT = 11, 9.5
AFTER_PT = 4                                    # space after a body paragraph; --after changes it
NOTE_PT = 8                                     # size of the footnotes' text
NOTES, USED = {}, []                            # the source's notes by key; the keys in the order their markers appear
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
CELL_CM = 15.4                                  # the template's cell is 15.9 cm wide; its side margins take the rest
TABLE_WIDTHS_CM = {3: [7.2, 3.1, 5.1]}          # column widths by number of columns; any other number is split evenly


def parse(md):
    """The header fields and, per section, its blocks as (kind, lines): kind is 'para', 'bullet' or 'table'."""
    fields, sections, cur = {}, {}, None
    for line in md.splitlines():
        note = re.match(r'\[\^([\w-]+)\]:\s*(.+)', line.strip())
        if note:
            NOTES[note.group(1)] = note.group(2).strip()
            continue
        if line.startswith('## '):
            cur = line[3:].strip()
            sections[cur] = []
        elif cur is None:
            m = re.match(r'- ([^:]+):\s*(.+)', line)
            if m:
                fields[m.group(1).strip()] = m.group(2).strip()
        else:
            sections[cur].append(line)
    return fields, {name: blocks(lines) for name, lines in sections.items()}


def blocks(lines):
    out, buf, kind = [], [], None
    for line in lines + ['']:
        s = line.strip()
        k = None if not s else 'widths' if re.fullmatch(r'\{widths:[\d.,\s]+\}', s) else 'table' if s.startswith('|') else 'bullet' if s.startswith('- ') else 'ref' if re.match(r'\[\d+\] ', s) else 'figure' if s.startswith('![') else 'para'
        if (k != kind or k in ('ref', 'figure')) and buf:
            out.append((kind, buf))
            buf = []
        kind = k
        if k:
            buf.append(s)
    return out


def add_runs(par, text, size):
    """The text into the paragraph, **bold** kept and [^key] markers set as footnote references."""
    for i, piece in enumerate(re.split(r'\*\*(.+?)\*\*', text)):
        for j, bit in enumerate(re.split(r'\[\^([\w-]+)\]', piece)):
            if j % 2:
                add_note_reference(par, bit, size)
                continue
            for k, part in enumerate(re.split(r'\*(.+?)\*', bit)):
                if part:
                    run = par.add_run(part)
                    run.bold = bool(i % 2)
                    run.italic = bool(k % 2)
                    run.font.size = Pt(size)


def add_note_reference(par, key, size):
    if key not in NOTES:
        sys.exit(f'the marker [^{key}] has no note "[^{key}]: ..." in the source')
    if key in USED:
        sys.exit(f'the marker [^{key}] is used twice; a note is referenced once, at the first use of its term')
    USED.append(key)
    run = par.add_run()
    run.font.size = Pt(size)
    run.font.superscript = True
    ref = OxmlElement('w:footnoteReference')
    ref.set(qn('w:id'), str(len(USED)))
    run._r.append(ref)


def note_runs(text):
    """The XML runs of a note's text, **bold** kept."""
    from xml.sax.saxutils import escape
    out = []
    for i, piece in enumerate(re.split(r'\*\*(.+?)\*\*', text)):
        if piece:
            bold = '<w:b/>' if i % 2 else ''
            out.append(f'<w:r><w:rPr>{bold}<w:sz w:val="{int(NOTE_PT * 2)}"/></w:rPr><w:t xml:space="preserve">{escape(piece)}</w:t></w:r>')
    return ''.join(out)


def add_footnotes(doc):
    """The footnotes part, with Word's two separators and one footnote per marker, and the settings that name the separators."""
    size = int(NOTE_PT * 2)
    sep = ('<w:footnote w:type="separator" w:id="-1"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
           '<w:r><w:separator/></w:r></w:p></w:footnote>'
           '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
           '<w:r><w:continuationSeparator/></w:r></w:p></w:footnote>')
    notes = ''.join(
        f'<w:footnote w:id="{n}"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
        f'<w:r><w:rPr><w:vertAlign w:val="superscript"/><w:sz w:val="{size}"/></w:rPr><w:footnoteRef/></w:r>'
        f'<w:r><w:rPr><w:sz w:val="{size}"/></w:rPr><w:t xml:space="preserve"> </w:t></w:r>{note_runs(NOTES[key])}</w:p></w:footnote>'
        for n, key in enumerate(USED, start=1))
    xml = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:footnotes xmlns:w="{W_NS}" '
           f'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">{sep}{notes}</w:footnotes>')
    part = Part(PackURI('/word/footnotes.xml'), CT.WML_FOOTNOTES, xml.encode('utf-8'), doc.part.package)
    doc.part.relate_to(part, RT.FOOTNOTES)
    settings = doc.settings.element
    pr = OxmlElement('w:footnotePr')
    for i in ('-1', '0'):
        fn = OxmlElement('w:footnote')
        fn.set(qn('w:id'), i)
        pr.append(fn)
    later = ['endnotePr', 'compat', 'docVars', 'rsids', 'mathPr', 'attachedSchema', 'themeFontLang', 'clrSchemeMapping',
             'doNotIncludeSubdocsInStats', 'doNotAutoCompressPictures', 'forceUpgrade', 'captions', 'readModeInkLockDown',
             'smartTagType', 'schemaLibrary', 'shapeDefaults', 'doNotEmbedSmartTags', 'decimalSymbol', 'listSeparator']
    anchor = next((ch for ch in settings if ch.tag.split('}')[1] in later), None)
    if anchor is not None:
        anchor.addprevious(pr)
    else:
        settings.append(pr)


def style(par, after=None, align=WD_ALIGN_PARAGRAPH.LEFT):
    after = AFTER_PT if after is None else after
    par.alignment = align
    par.paragraph_format.space_after = Pt(after)
    par.paragraph_format.space_before = Pt(0)
    par.paragraph_format.line_spacing = 1.0


def empty(cell):
    """The cell with one empty paragraph left, which is returned."""
    for extra in cell.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)
    first = cell.paragraphs[0]
    for run in first.runs:
        run._element.getparent().remove(run._element)
    return first


def shade(cell, fill='EDEDED'):
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    cell._element.get_or_add_tcPr().append(shd)


def add_table(cell, rows, widths=None):
    """A pipe table as a small table inside the cell; returns the empty paragraph Word requires after it."""
    data = [[c.strip() for c in row.strip('|').split('|')] for row in rows if not re.fullmatch(r'[|\s:-]+', row)]
    table = cell.add_table(len(data), len(data[0]))
    if widths is None or len(widths) != len(data[0]):
        widths = TABLE_WIDTHS_CM.get(len(data[0]), [CELL_CM / len(data[0])] * len(data[0]))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    layout = OxmlElement('w:tblLayout')              # fixed widths: Word and LibreOffice otherwise even the columns out
    layout.set(qn('w:type'), 'fixed')
    table._tbl.tblPr.append(layout)
    for column, width in zip(table.columns, widths):
        column.width = Cm(width)
    for r, row in enumerate(data):
        trPr = table.rows[r]._tr.get_or_add_trPr()          # a row is never split across a page break
        cant = OxmlElement('w:cantSplit')
        trPr.append(cant)
        for c, text in enumerate(row):
            tc = table.cell(r, c)
            tc.width = Cm(widths[c])
            par = empty(tc)
            for n, line in enumerate(text.split('<br>')):
                par = par if n == 0 else tc.add_paragraph()
                style(par, after=2)
                add_runs(par, f'**{line.strip()}**' if r == 0 and line.strip() else line.strip(), TABLE_PT)
            if r == 0:
                shade(tc)
    for row in table.rows[:-1]:                         # the table kept on one page: every row but the last keeps with the next
        for tc in row.cells:
            for par in tc.paragraphs:
                par.paragraph_format.keep_with_next = True
    header = OxmlElement('w:tblHeader')                  # and, should it still break, its header row repeats
    table.rows[0]._tr.get_or_add_trPr().append(header)
    tail = cell.paragraphs[-1]
    style(tail, after=0)
    return tail


FIG_CM = 15.0                                   # width of a figure in the cell
SOURCE_DIR = None                               # the folder of the source file, for the figures' paths


def add_figure(cell, free, line, body_pt):
    """the image across the cell, centred, then its caption; returns None (no paragraph left free)"""
    m = re.fullmatch(r'!\[(.+?)\]\((.+?)\)', line)
    if not m:
        sys.exit(f'not a figure line: {line[:60]}')
    caption, path = m.group(1), (SOURCE_DIR / m.group(2))
    if not path.exists():
        sys.exit(f'figure missing: {path}')
    par = free if free is not None else cell.add_paragraph()
    style(par, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    par.paragraph_format.space_before = Pt(4)
    par.paragraph_format.keep_with_next = True
    par.add_run().add_picture(str(path), width=Cm(FIG_CM))
    cap = cell.add_paragraph()
    style(cap, after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
    num = re.match(r'(Figure \d+\.)\s*(.*)', caption)
    add_runs(cap, f'**{num.group(1)}** {num.group(2)}' if num else caption, body_pt - 1)
    return None


def fill(cell, section_blocks, title=False, body_pt=BODY_PT):
    free = empty(cell)                                  # an empty paragraph waiting for text
    after_table = False                                 # the paragraph after a table keeps a little air above it
    widths, last = None, None                           # widths for the next table; the last paragraph written
    for kind, lines in section_blocks:
        if kind == 'widths':
            widths = [float(w) for w in re.findall(r'[\d.]+', lines[0])]
            continue
        if kind == 'figure':
            for line in lines:
                free = add_figure(cell, free, line, body_pt)
            continue
        if kind == 'table':
            if free is not None and free is cell.paragraphs[0]:
                style(free, after=0)
            if last is not None:                        # a label such as "Sample." stays with its table
                last.paragraph_format.keep_with_next = True
            free = add_table(cell, lines, widths)
            widths, last = None, None
            after_table = True
            continue
        for text in ([' '.join(lines)] if kind == 'para' else lines if kind == 'ref' else [line[2:] for line in lines]):
            par = free if free is not None else cell.add_paragraph()
            free = None
            style(par, align=WD_ALIGN_PARAGRAPH.CENTER if title else WD_ALIGN_PARAGRAPH.LEFT)
            if after_table:
                par.paragraph_format.space_before = Pt(4)
                after_table = False
            if kind == 'bullet':
                par.paragraph_format.left_indent = Cm(0.5)
                par.paragraph_format.first_line_indent = Cm(-0.35)
                text = '• ' + text
            if kind == 'ref':
                par.paragraph_format.left_indent = Cm(0.75)
                par.paragraph_format.first_line_indent = Cm(-0.75)
                par.paragraph_format.space_after = Pt(2)
            add_runs(par, f'**{text}**' if title else text, 12 if title else (body_pt - 1 if kind == 'ref' else body_pt))
            last = par


def main():
    args, body_pt = sys.argv[1:], BODY_PT
    global AFTER_PT
    if '--after' in args:
        at = args.index('--after')
        AFTER_PT = float(args[at + 1])
        del args[at:at + 2]
    if '--pt' in args:
        at = args.index('--pt')
        body_pt = float(args[at + 1])
        del args[at:at + 2]
    if len(args) != 2:
        sys.exit(__doc__)
    source, out = pathlib.Path(args[0]), pathlib.Path(args[1])
    if out.exists():
        sys.exit(f'{out} exists: every version is a new file; choose the next name')
    global SOURCE_DIR
    SOURCE_DIR = source.resolve().parent
    fields, sections = parse(source.read_text(encoding='utf-8'))
    doc = Document(str(TEMPLATE))
    table = doc.tables[0]
    template_heads = [table.rows[k].cells[0].text.strip().lower() for k in range(len(FIELDS), len(table.rows), 2)]
    extras = [s for s in sections if s in EXTRA_SECTIONS and not any(h.startswith(s.lower()) for h in template_heads)]
    last_heading, last_content = copy.deepcopy(table.rows[-2]._tr), copy.deepcopy(table.rows[-1]._tr)
    for name in extras:                                 # sections the template lacks: a heading row and a content row each, in the
        table._tbl.append(copy.deepcopy(last_heading))  # style of the template's last section, in the order of the source
        table._tbl.append(copy.deepcopy(last_content))
        head = table.rows[-2].cells[0].paragraphs[0]
        for run in head.runs[1:]:
            run._element.getparent().remove(run._element)
        head.runs[0].text = name
    rows = table.rows
    for row in rows[:len(FIELDS)]:
        label = row.cells[0].text.strip()
        if label not in fields:
            sys.exit(f'the source gives no value for the header row "{label}"')
        par = empty(row.cells[1])
        add_runs(par, fields[label], body_pt)
    filled = []
    for heading, content in zip(rows[len(FIELDS)::2], rows[len(FIELDS) + 1::2]):
        label = heading.cells[0].text.strip()
        name = next((s for s in sections if label.lower().startswith(s.lower())), None)
        if name is None:
            sys.exit(f'the source has no section for the template row "{label}"')
        fill(content.cells[0], sections[name], title=(name == 'Title'), body_pt=body_pt)
        for par in heading.cells[0].paragraphs:          # a section heading stays on the page of its text
            par.paragraph_format.keep_with_next = True
        heading._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        filled.append(name)
    unused = [s for s in sections if s not in filled]
    if unused:
        sys.exit(f'sections of the source with no row in the template: {unused}')
    unused_notes = [k for k in NOTES if k not in USED]
    if unused_notes:
        sys.exit(f'notes with no marker in the text: {unused_notes}')
    if USED:
        add_footnotes(doc)
    tail = doc.paragraphs[-1]                           # the template's empty paragraph after the table: kept, but 1 pt high,
    tail.paragraph_format.space_before = tail.paragraph_format.space_after = Pt(0)      # so that it cannot open a blank page
    tail.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    tail.paragraph_format.line_spacing = Pt(1)
    doc.save(str(out))
    words = sum(len(re.sub(r'[|*]|<br>|\[\^[\w-]+\]', ' ', ' '.join(lines)).split()) for blks in sections.values() for kind, lines in blks if kind not in ('figure', 'widths'))
    print(f'{out}: {len(filled)} sections, about {words} words, body text {body_pt:g} pt, {len(USED)} footnotes')


if __name__ == '__main__':
    main()
