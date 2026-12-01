"""Builds the project documentation as a PDF (HTML to Chrome) and as a Word file.

Run: ~/slides-venv/bin/python docs/working/src/build_project_documentation.py OUT_DIR
Needs python-docx and Pillow, poppler (pdftotext) and Chrome. LibreOffice (soffice) is optional.
The text lives in doc_content.py. This file only draws it.

The table of contents and the two lists need page numbers. The PDF is built twice: the first
build finds the page of every heading and caption, and the second build prints them.
The Word file gets real Word fields. The cached page numbers come from a LibreOffice copy.
"""
import html
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
IMG = os.path.join(HERE, 'doc_img')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out_documentation')
os.makedirs(OUT, exist_ok=True)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

DOC = os.environ.get('DOC', 'project')
TITLE = 'Smart University Website'
SUB = 'Project Documentation, Project I' if DOC == 'project' else 'Frontend Development Report, Project I'
NAME = 'Smart University Website - ' + ('Project Documentation' if DOC == 'project' else 'Frontend Development Report')
COURSE = 'IT Project I and II (BC362916 and BC362914), Krirk University'
INSTRUCTOR = 'Dr. Aftab Alam Janisar'
DATE = '3 November 2026' if DOC == 'project' else '24 November 2026'
VERSION = 'Version 1.0'
MEMBERS = [('Pyae Sone', '67111336'), ('Wai Yan Lynn', '67111411'),
           ('Myat Hsu Hnin', '68111423'), ('Nang Ying Noom Lao', '67111378')]
LINKS = [
    ('Presentation slides (Canva)', 'https://canva.link/m4d5yphk4qiojt4'),
    ('Clickable prototype (Figma)', 'https://www.figma.com/design/nDM8Bg8Or66Nk5j0d2CB4m/Thales-University-Prototype?node-id=0-1&t=krdn838rmwVghV5m-1'),
    ('Project repository (GitHub)', 'https://github.com/SaiWaiYanLynn/smart-university-website'),
]


# ================================================================ images
def prepare_images():
    """Copies and shrinks the pictures that the text uses. Safe to run again."""
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(IMG, exist_ok=True)
    if DOC == 'frontend':
        fl = os.path.join(HERE, 'frontend_flows')
        for src, dst in (('f1_book_room', 'flow_book_room'), ('f2_payment_slip', 'flow_payment_slip'), ('f3_fee_reminder', 'flow_fee_reminder')):
            shutil.copy(os.path.join(fl, src + '.png'), os.path.join(IMG, dst + '.png'))
        return
    rep = os.path.join(HERE, 'report_img')
    for f in ('channels_and_roles.png', 'er_overview.png'):
        shutil.copy(os.path.join(rep, f), os.path.join(IMG, f))
    dg = os.path.join(ROOT, 'design', 'diagrams')
    for f in sorted(os.listdir(dg)):
        m = re.match(r'(\d\d)_(.+)\.png$', f)
        if not m:
            continue
        im = Image.open(os.path.join(dg, f)).convert('RGB')
        if im.width > 2400:
            im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)
        im.save(os.path.join(IMG, f'd{m.group(1)}_{m.group(2)}.png'), optimize=True)
    # survey chart
    import doc_content as dc
    labels = ['C1  Submit a request online', 'C2  See the request state', 'C3  Book a room online', 'C4  Assistant or chat channel',
              'C5  Answers from own rules', 'C6  Completes a request in chat', 'C7  Services in one place']
    fdir = os.path.join(ROOT, 'design', 'slides', 'fonts')
    reg = ImageFont.truetype(os.path.join(fdir, 'Inter-Regular.ttf'), 30)
    bold = ImageFont.truetype(os.path.join(fdir, 'Inter-SemiBold.ttf'), 30)
    W, H = 1800, 960
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    left, right, top, rowh = 640, 1700, 60, 108
    scale = (right - left) / 17
    for i in range(0, 18, 5):
        x = left + i * scale
        d.line([(x, top - 10), (x, top + 7 * rowh)], fill='#DDDDDD', width=2)
        d.text((x, top + 7 * rowh + 14), str(i), font=reg, fill='#555555', anchor='mt')
    d.text(((left + right) / 2, H - 34), 'Universities out of 17', font=reg, fill='#555555', anchor='mm')
    for i, (lab, v) in enumerate(zip(labels, dc.TOT)):
        y = top + i * rowh
        d.text((left - 24, y + rowh / 2 - 8), lab, font=reg, fill='#1A1A1A', anchor='rm')
        col = '#0F766E' if i < 4 else '#C2410C'
        if v:
            d.rounded_rectangle([left, y + 14, left + v * scale, y + rowh - 34], radius=8, fill=col)
        d.text((left + v * scale + 16, y + rowh / 2 - 8), f'{v}', font=bold, fill=col, anchor='lm')
    im.save(os.path.join(IMG, 'chart_survey.png'), optimize=True)


prepare_images()
import importlib  # noqa: E402
importlib.import_module('doc_content' if DOC == 'project' else 'doc_content_frontend')  # fills the blocks
from doc_core import B, LOT, LOF, TOC  # noqa: E402

# ================================================================ HTML
CSS = """
@page { size: A4; margin: 16mm 15mm 18mm 15mm; @bottom-center { content: counter(page); font: 9pt Helvetica, Arial, sans-serif; color: #666; } }
@page :first { @bottom-center { content: ''; } }
* { box-sizing: border-box; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 10.5pt; line-height: 1.45; color: #1a1a1a; margin: 0; }
h1 { font-family: Helvetica, Arial, sans-serif; font-size: 16pt; margin: 20pt 0 6pt; color: #0F766E; border-bottom: 1.5px solid #0F766E; padding-bottom: 3pt; break-after: avoid; }
h1.chapter { break-before: page; margin-top: 0; }
h2 { font-family: Helvetica, Arial, sans-serif; font-size: 12pt; margin: 14pt 0 4pt; color: #222; break-after: avoid; }
h3 { font-family: Helvetica, Arial, sans-serif; font-size: 10.5pt; margin: 10pt 0 3pt; color: #0F766E; break-after: avoid; }
p { margin: 0 0 7pt; text-align: left; }
ul, ol { margin: 0 0 7pt; padding-left: 18pt; } li { margin-bottom: 3pt; }
table { border-collapse: collapse; width: 100%; font-family: Helvetica, Arial, sans-serif; font-size: 9pt; margin: 0 0 9pt; }
table.small { font-size: 8.4pt; }
th { background: #0F766E; color: #fff; text-align: left; padding: 4pt 5pt; font-weight: 600; }
td { border-bottom: 1px solid #d8d8d8; padding: 4pt 5pt; vertical-align: top; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
tbody tr:nth-child(even) td { background: #f6f9f8; }
.cap { font-family: Helvetica, Arial, sans-serif; font-size: 8.8pt; color: #222; margin: 8pt 0 3pt; break-after: avoid; }
.cap b { color: #0F766E; }
.capwrap { break-inside: avoid-page; }
figure { margin: 8pt 0 10pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; }
figcaption { font-family: Helvetica, Arial, sans-serif; font-size: 8.8pt; color: #222; margin-top: 4pt; text-align: center; }
figcaption b { color: #0F766E; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; margin: 8pt 0 2pt; align-items: end; }
.grid .cell { text-align: center; } .grid img { border: 1px solid #ccc; max-width: 100%; max-height: 10.5cm; }
.grid .sub { font-family: Helvetica, Arial, sans-serif; font-size: 8pt; color: #444; margin-top: 2pt; }
.gridfig { break-inside: avoid; margin-bottom: 10pt; }
pre { font-family: Menlo, Courier, monospace; font-size: 6.6pt; line-height: 1.3; background: #f6f9f8; border: 1px solid #d8d8d8; padding: 6pt; white-space: pre-wrap; margin: 0 0 8pt; }
blockquote { margin: 6pt 0 9pt; padding: 6pt 12pt; border-left: 3px solid #A3E635; background: #f6f9f8; font-style: italic; }
.cover { height: 255mm; display: flex; flex-direction: column; justify-content: center; break-after: page; }
.cover .bar { width: 60pt; height: 6pt; background: #A3E635; margin-bottom: 18pt; }
.cover h1 { font-size: 32pt; border: 0; color: #0F766E; margin: 0 0 4pt; }
.cover .sub { font-family: Helvetica, Arial, sans-serif; font-size: 16pt; color: #333; margin-bottom: 26pt; }
.cover table { width: auto; font-size: 10.5pt; } .cover td { border: 0; padding: 3pt 14pt 3pt 0; background: none !important; vertical-align: top; }
.cover td.k { color: #666; width: 95pt; }
.front h1 { margin-top: 0; }
.toc a { display: flex; align-items: baseline; text-decoration: none; color: #1a1a1a; font-family: Helvetica, Arial, sans-serif; font-size: 9.6pt; padding: 2pt 0; }
.toc a i { flex: 1; border-bottom: 1px dotted #888; margin: 0 4pt; transform: translateY(-2pt); }
.toc a.l1 { font-weight: 600; margin-top: 5pt; }
.toc a.l2 { padding-left: 16pt; font-size: 9.2pt; }
.toc a.lc { font-size: 9.2pt; }
.toc a span.t { max-width: 88%; }
.refs p { padding-left: 24pt; text-indent: -24pt; font-size: 9.6pt; margin-bottom: 5pt; }
a { color: #0F766E; word-break: break-all; }
.toc a { word-break: normal; }
.pb { break-before: page; }
"""


def linkify(t):
    t = html.escape(t)
    return re.sub(r'(https?://[^\s<]+)', r'<a href="\1">\1</a>', t)


def cap_html(cap, cls='cap'):
    label, text, a = cap
    ida = f' id="{a}"' if a else ''
    return f'<div class="{cls}"{ida}><b>{html.escape(label)}.</b> {html.escape(text)}</div>'


def short(text):
    return text.split('. ')[0].rstrip('.')


def toc_lines(pages, kind):
    o = []
    if kind == 'toc':
        for lvl, text, a in TOC:
            o.append(f'<a class="l{lvl}" href="#{a}"><span class="t">{html.escape(text)}</span><i></i><b>{pages.get(a, 99)}</b></a>')
    else:
        for label, text, a in (LOT if kind == 'lot' else LOF):
            o.append(f'<a class="lc" href="#{a}"><span class="t">{html.escape(label)}.&nbsp; {html.escape(short(text))}</span><i></i><b>{pages.get(a, 99)}</b></a>')
    return ''.join(o)


def render_html(pages):
    o = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>' + TITLE + ' - ' + SUB + '</title><style>' + CSS + '</style></head><body>']
    o.append('<div class="cover"><div class="bar"></div><h1>' + TITLE + '</h1><div class="sub">' + SUB + '</div><table>')
    o.append('<tr><td class="k">Course</td><td>' + html.escape(COURSE) + '</td></tr>')
    o.append('<tr><td class="k">Instructor</td><td>' + html.escape(INSTRUCTOR) + '</td></tr>')
    o.append('<tr><td class="k">Group</td><td>Group S</td></tr>')
    o.append('<tr><td class="k">Members</td><td>' + '<br>'.join(f'{n}, {i}' for n, i in MEMBERS) + '</td></tr>')
    o.append('<tr><td class="k">Date</td><td>' + DATE + ', ' + VERSION + '</td></tr>')
    for a, b in LINKS:
        o.append('<tr><td class="k">' + html.escape(a.split(' (')[0]) + '</td><td>' + linkify(b) + '</td></tr>')
    o.append('</table></div>')
    o.append('<div class="front"><h1>Table of Contents</h1><div class="toc">' + toc_lines(pages, 'toc') + '</div></div>')
    o.append('<div class="front pb"><h1>List of Tables</h1><div class="toc">' + toc_lines(pages, 'lot') + '</div></div>')
    o.append('<div class="front pb"><h1>List of Figures</h1><div class="toc">' + toc_lines(pages, 'lof') + '</div></div>')
    first = True
    for b in B:
        k = b[0]
        if k == 'h1':
            o.append(f'<h1 class="chapter" id="{b[2]}">' + html.escape(b[1]) + '</h1>')
        elif k == 'h2': o.append(f'<h2 id="{b[2]}">' + html.escape(b[1]) + '</h2>')
        elif k == 'h3': o.append('<h3>' + html.escape(b[1]) + '</h3>')
        elif k == 'p': o.append('<p>' + linkify(b[1]) + '</p>')
        elif k == 'quote': o.append('<blockquote>' + html.escape(b[1]) + '</blockquote>')
        elif k == 'ul': o.append('<ul>' + ''.join('<li>' + html.escape(x) + '</li>' for x in b[1]) + '</ul>')
        elif k == 'ol': o.append('<ol>' + ''.join('<li>' + html.escape(x) + '</li>' for x in b[1]) + '</ol>')
        elif k == 'pb': o.append('<div class="pb"></div>')
        elif k == 'refs': o.append('<div class="refs">' + ''.join('<p>' + linkify(x) + '</p>' for x in b[1]) + '</div>')
        elif k == 'code':
            o.append(cap_html(b[2]) + '<pre>' + html.escape(b[1]) + '</pre>')
        elif k == 'table':
            cap, d = b[1], b[2]
            cg = ''.join(f'<col style="width:{w}%">' for w in d['w']) if d['w'] else ''
            o.append(cap_html(cap))
            o.append(f'<table class="{"small" if d["small"] else ""}"><colgroup>{cg}</colgroup><thead><tr>' + ''.join('<th>' + html.escape(h) + '</th>' for h in d['head']) + '</tr></thead><tbody>')
            for r in d['rows']:
                o.append('<tr>' + ''.join('<td>' + linkify(c) + '</td>' for c in r) + '</tr>')
            o.append('</tbody></table>')
        elif k == 'img':
            label, text, a = b[3]
            o.append(f'<figure id="{a}"><img src="file://{IMG}/{b[1]}" style="width:{b[2]}cm"><figcaption><b>{html.escape(label)}.</b> {html.escape(text)}</figcaption></figure>')
        elif k == 'grid':
            label, text, a = b[1]
            cells = ''.join(f'<div class="cell"><img src="file://{IMG}/{f}"><div class="sub">{html.escape(c)}</div></div>' for f, c in b[2])
            o.append(f'<div class="gridfig" id="{a}"><div class="grid">{cells}</div><figcaption><b>{html.escape(label)}.</b> {html.escape(text)}</figcaption></div>')
    o.append('</body></html>')
    return '\n'.join(o)


def pdf_pages(pdf, n):
    out = []
    for i in range(1, n + 1):
        t = subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), '-layout', pdf, '-'], capture_output=True, text=True).stdout
        out.append([re.sub(r'\s+', ' ', ln).strip() for ln in t.splitlines()])
    return out


def find_pages(pdf):
    """Returns {anchor: page}. A heading is a line that equals its text. A caption is a line that starts with its label."""
    n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
    pg = pdf_pages(pdf, n)
    start = next(i for i, ls in enumerate(pg) if TOC[0][1] in ls)
    res = {}
    for lvl, text, a in TOC:
        norm = re.sub(r'\s+', ' ', text)
        for i in range(start, n):
            if norm in pg[i]:
                res[a] = i + 1
                break
    for label, text, a in LOT + LOF:
        for i in range(start, n):
            if any(ln.startswith(label + '.') for ln in pg[i]):
                res[a] = i + 1
                break
    return res, n


def build_pdf():
    pages = {}
    name = NAME
    path = os.path.join(OUT, name + '.pdf')
    htm = os.path.join(OUT, 'documentation.html')
    for rnd in range(3):
        open(htm, 'w').write(render_html(pages))
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={path}', 'file://' + htm],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        found, n = find_pages(path)
        missing = [a for _, _, a in TOC if a not in found] + [a for _, _, a in LOT + LOF if a not in found]
        if missing:
            raise SystemExit(f'page not found for anchors {missing}')
        if found == pages:
            break
        pages = found
    os.remove(htm)
    return path, pages, n


# ================================================================ DOCX
def render_docx(path, pages):
    from docx import Document
    from docx.enum.style import WD_STYLE_TYPE
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    TEAL = RGBColor(0x0F, 0x76, 0x6E)
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)
    st = doc.styles['Normal']
    st.font.name = 'Calibri'
    st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
    st.paragraph_format.space_after = Pt(6)
    for name, size in (('Heading 1', 17), ('Heading 2', 13), ('Heading 3', 11)):
        s = doc.styles[name]
        s.font.name = 'Calibri'
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.color.rgb = TEAL if name != 'Heading 2' else RGBColor(0x22, 0x22, 0x22)
        s.paragraph_format.space_before = Pt({'Heading 1': 14, 'Heading 2': 11, 'Heading 3': 8}[name])
        s.paragraph_format.space_after = Pt(5)
        s.paragraph_format.keep_with_next = True
    doc.styles['Heading 1'].paragraph_format.page_break_before = True

    def new_style(name, size, bold=False, color=None, italic=False, keep_next=False, base='Normal'):
        s = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = doc.styles[base]
        s.font.size = Pt(size)
        s.font.bold = bold
        s.font.italic = italic
        if color:
            s.font.color.rgb = color
        s.paragraph_format.keep_with_next = keep_next
        s.paragraph_format.space_before = Pt(6)
        s.paragraph_format.space_after = Pt(3)
        return s
    new_style('Table Caption', 9.5, bold=True, keep_next=True)
    new_style('Figure Caption', 9.5, bold=True)
    new_style('Listing Caption', 9.5, bold=True, keep_next=True)
    fh = new_style('Front Heading', 17, bold=True, color=TEAL, keep_next=True)
    fh.paragraph_format.page_break_before = True
    fh.paragraph_format.space_after = Pt(8)

    def hyperlink(par, url, text, size=None):
        rid = par.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
        h = OxmlElement('w:hyperlink')
        h.set(qn('r:id'), rid)
        r = OxmlElement('w:r')
        rp = OxmlElement('w:rPr')
        c = OxmlElement('w:color'); c.set(qn('w:val'), '0F766E'); rp.append(c)
        u = OxmlElement('w:u'); u.set(qn('w:val'), 'single'); rp.append(u)
        if size:
            sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(int(size * 2))); rp.append(sz)
        r.append(rp)
        t = OxmlElement('w:t'); t.text = text; t.set(qn('xml:space'), 'preserve'); r.append(t)
        h.append(r)
        par._p.append(h)

    def add_text(par, text, size=None, bold=False):
        for x in re.split(r'(https?://\S+)', text):
            if not x:
                continue
            if x.startswith('http'):
                hyperlink(par, x, x, size)
            else:
                r = par.add_run(x)
                if size: r.font.size = Pt(size)
                r.bold = bold

    def shade(cell, hexcol):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcol)
        tcPr.append(shd)

    def set_widths(tbl, widths):
        tbl.autofit = False
        for row in tbl.rows:
            for i, c in enumerate(row.cells):
                c.width = Cm(17.0 * widths[i] / 100)

    def fld(par, kind, instr=None):
        r = par.add_run()
        if kind == 'instr':
            it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr; r._r.append(it)
        else:
            f = OxmlElement('w:fldChar'); f.set(qn('w:fldCharType'), kind); r._r.append(f)
        return r

    # footer page number
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld(fp, 'begin'); fld(fp, 'instr', 'PAGE'); fld(fp, 'end')
    sec.different_first_page_header_footer = True

    # cover
    for _ in range(5):
        doc.add_paragraph()
    pr = doc.add_paragraph(); r = pr.add_run(TITLE); r.font.size = Pt(32); r.bold = True; r.font.color.rgb = TEAL
    pr = doc.add_paragraph(); r = pr.add_run(SUB); r.font.size = Pt(16)
    doc.add_paragraph()
    rows = [('Course', COURSE), ('Instructor', INSTRUCTOR), ('Group', 'Group S'),
            ('Members', '\n'.join(f'{n}, {i}' for n, i in MEMBERS)), ('Date', DATE + ', ' + VERSION)]
    rows += [(a.split(' (')[0], b) for a, b in LINKS]
    t = doc.add_table(rows=0, cols=2)
    for k, v in rows:
        cells = t.add_row().cells
        cells[0].width, cells[1].width = Cm(3.2), Cm(13.8)
        rr = cells[0].paragraphs[0].add_run(k); rr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        add_text(cells[1].paragraphs[0], v)

    def caption(style, cap, center=False):
        label, text, _ = cap
        head = short(text)
        rest = text[len(head) + 1:].strip() if text.startswith(head + '.') else ''
        par = doc.add_paragraph(f'{label}. {head}', style=style)
        if center:
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if rest:
            rp = doc.add_paragraph()
            if center:
                rp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rr = rp.add_run(rest); rr.italic = True; rr.font.size = Pt(9)

    def field_list(title, instr, entries):
        """entries: list of (text, page, level). Writes one Word field that spans the paragraphs."""
        doc.add_paragraph(title, style='Front Heading')
        for i, (text, pg, lvl) in enumerate(entries):
            par = doc.add_paragraph()
            par.paragraph_format.space_after = Pt(2)
            par.paragraph_format.left_indent = Cm(0.6 * (lvl - 1))
            par.paragraph_format.tab_stops.add_tab_stop(Cm(17.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            if i == 0:
                fld(par, 'begin'); fld(par, 'instr', instr); fld(par, 'separate')
            r = par.add_run(text + '\t' + str(pg))
            r.font.size = Pt(10)
            if lvl == 1: r.bold = True
            if i == len(entries) - 1:
                fld(par, 'end')

    field_list('Table of Contents', 'TOC \\o "1-2" \\h \\z \\u', [(t_, pages.get(a, 0), lv) for lv, t_, a in TOC])
    field_list('List of Tables', 'TOC \\h \\z \\t "Table Caption,1"', [(f'{lb}. {short(tx)}', pages.get(a, 0), 1) for lb, tx, a in LOT])
    field_list('List of Figures', 'TOC \\h \\z \\t "Figure Caption,1"', [(f'{lb}. {short(tx)}', pages.get(a, 0), 1) for lb, tx, a in LOF])

    for b in B:
        k = b[0]
        if k == 'h1': doc.add_heading(b[1], level=1)
        elif k == 'h2': doc.add_heading(b[1], level=2)
        elif k == 'h3': doc.add_heading(b[1], level=3)
        elif k == 'p':
            par = doc.add_paragraph(); add_text(par, b[1])
        elif k == 'quote':
            par = doc.add_paragraph(); par.paragraph_format.left_indent = Cm(0.8)
            rr = par.add_run(b[1]); rr.italic = True
        elif k == 'ul':
            for x in b[1]:
                par = doc.add_paragraph(style='List Bullet'); add_text(par, x)
        elif k == 'ol':
            for i, x in enumerate(b[1], 1):
                par = doc.add_paragraph(); par.paragraph_format.left_indent = Cm(0.9); par.paragraph_format.first_line_indent = Cm(-0.6)
                par.add_run(f'{i}.  '); add_text(par, x)
        elif k == 'pb': doc.add_page_break()
        elif k == 'refs':
            for x in b[1]:
                par = doc.add_paragraph(); par.paragraph_format.left_indent = Cm(0.9); par.paragraph_format.first_line_indent = Cm(-0.9)
                add_text(par, x, size=10)
        elif k == 'code':
            caption('Listing Caption', b[2])
            for ln in b[1].split('\n'):
                par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(0)
                rr = par.add_run(ln if ln else ' '); rr.font.name = 'Courier New'; rr.font.size = Pt(7)
                rr._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Courier New')
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif k == 'table':
            cap, d = b[1], b[2]
            caption('Table Caption', cap)
            size = 9 if d['small'] else 10
            t = doc.add_table(rows=1, cols=len(d['head']))
            t.style = 'Table Grid'
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, h in enumerate(d['head']):
                c = t.rows[0].cells[i]
                shade(c, '0F766E')
                c.paragraphs[0].text = ''
                rr = c.paragraphs[0].add_run(h); rr.bold = True; rr.font.size = Pt(size); rr.font.color.rgb = RGBColor(255, 255, 255)
            for ri, r_ in enumerate(d['rows']):
                cells = t.add_row().cells
                for i, v in enumerate(r_):
                    add_text(cells[i].paragraphs[0], v, size=size)
                    cells[i].paragraphs[0].paragraph_format.space_after = Pt(2)
                    if ri % 2 == 1: shade(cells[i], 'F2F7F6')
            if d['w']: set_widths(t, d['w'])
            trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true'); trPr.append(th)
            for row in t.rows:
                cs = row._tr.get_or_add_trPr(); cant = OxmlElement('w:cantSplit'); cant.set(qn('w:val'), 'true'); cs.append(cant)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif k == 'img':
            par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.keep_with_next = True
            par.add_run().add_picture(os.path.join(IMG, b[1]), width=Cm(min(b[2], 16.5)))
            caption('Figure Caption', b[3], True)
        elif k == 'grid':
            items, w = b[2], min(b[3], 8.2)
            t = doc.add_table(rows=0, cols=2)
            for i in range(0, len(items), 2):
                cells = t.add_row().cells
                for j in range(2):
                    if i + j < len(items):
                        f, cap = items[i + j]
                        par = cells[j].paragraphs[0]; par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        par.add_run().add_picture(os.path.join(IMG, f), width=Cm(w))
                        cp = cells[j].add_paragraph(); cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        rr = cp.add_run(cap); rr.font.size = Pt(8.5); rr.italic = True
            caption('Figure Caption', b[1], True)
    # ask Word to refresh the fields when the file opens
    settings = doc.settings.element
    uf = OxmlElement('w:updateFields'); uf.set(qn('w:val'), 'true'); settings.append(uf)
    doc.core_properties.title = TITLE + ' - ' + SUB
    doc.core_properties.author = 'Group S'
    doc.save(path)


def lo_pages(docx_path, workdir):
    """Converts the Word file with LibreOffice and returns {anchor: page} found in that copy."""
    soffice = shutil.which('soffice') or '/opt/homebrew/bin/soffice'
    subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', workdir, docx_path],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=300)
    pdf = os.path.join(workdir, os.path.splitext(os.path.basename(docx_path))[0] + '.pdf')
    res, n = find_pages(pdf)
    return res, n, pdf


if __name__ == '__main__':
    pdf, pages, n = build_pdf()
    print('pdf', pdf, n, 'pages')
    name = NAME
    docx = os.path.join(OUT, name + '.docx')
    work = os.path.join(OUT, '_lo')
    os.makedirs(work, exist_ok=True)
    try:
        render_docx(docx, {})
        lo, ln, _ = lo_pages(docx, work)
        render_docx(docx, lo)
        print('docx', docx, ln, 'pages in the LibreOffice copy')
    except Exception as e:  # the PDF is the main output, so a Word problem must not hide it
        print('word step failed:', repr(e))
        render_docx(docx, pages)
    shutil.rmtree(work, ignore_errors=True)
