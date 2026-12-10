# Drawing helpers for the thesis deck: they reproduce the template's look (Montserrat, navy/teal/mint palette,
# white cards with a thin border, navy table headers) on top of the template's COVER/CONTENT/DIVIDER layouts.
import copy
from lxml import etree
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

NAVY, TEAL, MINT, GREEN = "063B6D", "207685", "4CDBB0", "41C0A6"
GRAY, DARK, LINE, ZEBRA = "5B6670", "1A2433", "D6E2E4", "EEF7F5"
LMINT, ORANGE, WHITE, PALE = "D4F5EE", "E8590C", "FFFFFF", "F4F8F9"
FONT = "Montserrat"


def rgb(h):
    """Hex string -> RGBColor."""
    return RGBColor.from_string(h)


def _font(run, size, bold=False, color=DARK, italic=False):
    """Apply size, weight, colour and the template font to one run."""
    f = run.font
    f.size = Pt(size); f.bold = bold; f.italic = italic; f.color.rgb = rgb(color); f.name = FONT
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):                      # East-Asian and complex-script slots, as in the template
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", FONT)


def _bullet(p, char="•", color=MINT, indent=0.22):
    """Turn a paragraph into a hanging-indent bullet with a coloured bullet character (no literal bullet in text)."""
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent)))); pPr.set("indent", str(-int(Inches(indent))))
    for t in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buClr", "a:buFont"):
        for el in pPr.findall(qn(t)):
            pPr.remove(el)
    clr = etree.SubElement(pPr, qn("a:buClr")); s = etree.SubElement(clr, qn("a:srgbClr")); s.set("val", color)
    bf = etree.SubElement(pPr, qn("a:buFont")); bf.set("typeface", "Arial")
    bc = etree.SubElement(pPr, qn("a:buChar")); bc.set("char", char)


def text(slide, x, y, w, h, paras, size=12, color=DARK, anchor="t", align="l", name=None, spacing=4, line=None):
    """Text box. paras: list of paragraphs; each is a str, or a dict
    {runs:[(txt, {opts})] | t:str, size, bold, color, italic, bullet, align, after}."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    first = True
    for para in paras:
        if isinstance(para, str):
            para = {"t": para}
        p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
        al = para.get("align", align)
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[al]
        p.space_after = Pt(para.get("after", spacing))
        if line or para.get("line"):
            p.line_spacing = para.get("line", line)
        runs = para.get("runs") or [(para.get("t", ""), {})]
        for txt, o in runs:
            r = p.add_run(); r.text = txt
            _font(r, o.get("size", para.get("size", size)), o.get("bold", para.get("bold", False)),
                  o.get("color", para.get("color", color)), o.get("italic", para.get("italic", False)))
        if para.get("bullet"):
            _bullet(p, para.get("char", "•"), para.get("bcolor", MINT))
    return box


def rect(slide, x, y, w, h, fill=WHITE, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.03, lw=0.75, name=None):
    """Filled shape (rounded rectangle by default) with an optional thin border."""
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
    else:
        s.line.fill.background()
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.shadow.inherit = False
    s.text_frame.text = ""
    return s


def card(slide, x, y, w, h, head=None, head_fill=NAVY, fill=WHITE, name=None):
    """White card with a thin border and an optional navy header strip; returns the y where content can start."""
    rect(slide, x, y, w, h, fill=fill, radius=0.02, name=name)
    if head:
        rect(slide, x, y, w, 0.45, fill=head_fill, line=None, radius=0.12)
        text(slide, x + 0.2, y, w - 0.4, 0.45, [{"t": head.upper(), "bold": True, "color": WHITE, "size": 12}], anchor="m")
        return y + 0.6
    return y + 0.2


def dot_items(slide, x, y, w, items, gap=0.08, size=12, dot=MINT, label_color=NAVY):
    """Mint dot + bold label + description rows; returns next y. items: (label, description, height)."""
    for label, desc, h in items:
        rect(slide, x, y + 0.07, 0.15, 0.15, fill=dot, line=None, shape=MSO_SHAPE.OVAL)
        text(slide, x + 0.3, y, w - 0.3, h,
             [{"runs": [(label, {"bold": True, "color": label_color}), ("  " + desc if desc else "", {"color": DARK})],
               "size": size}])
        y += h + gap
    return y


def number(slide, x, y, n, d=0.42, fill=ORANGE, size=14):
    """Orange numbered circle."""
    rect(slide, x, y, d, d, fill=fill, line=None, shape=MSO_SHAPE.OVAL)
    text(slide, x, y, d, d, [{"t": str(n), "bold": True, "color": WHITE, "size": size, "align": "c"}], anchor="m")


def _cell_border(cell, color=LINE):
    """Thin light border on all four sides of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for el in tcPr.findall(qn(tag)):
            tcPr.remove(el)
        ln = etree.SubElement(tcPr, qn(tag)); ln.set("w", "6350")
        sf = etree.SubElement(ln, qn("a:solidFill")); c = etree.SubElement(sf, qn("a:srgbClr")); c.set("val", color)
    # schema order: borders must precede the fill
    fill = tcPr.find(qn("a:solidFill"))
    if fill is not None:
        tcPr.remove(fill); tcPr.append(fill)


def table(slide, x, y, widths, rows, size=11, head_size=11, row_h=0.36, head_h=0.42, bold_first=True, colors=None):
    """Template-style table: navy header with white bold text, zebra rows, light borders.
    rows[0] is the header. colors: {(r, c): hex} to colour one cell's text."""
    nr, nc = len(rows), len(widths)
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(sum(widths)), Inches(head_h + row_h * (nr - 1)))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is not None:
        sid.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"   # "No Style, Table Grid": no theme banding underneath
    tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
    for i, w in enumerate(widths):
        tbl.columns[i].width = Inches(w)
    for r in range(nr):
        tbl.rows[r].height = Inches(head_h if r == 0 else row_h)
        for c in range(nc):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            val = rows[r][c]
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            runs = val if isinstance(val, list) else [(str(val), {})]
            for txt, o in runs:
                run = p.add_run(); run.text = txt
                if r == 0:
                    _font(run, head_size, True, WHITE)
                else:
                    col = (colors or {}).get((r, c), o.get("color", NAVY if (c == 0 and bold_first) else DARK))
                    _font(run, o.get("size", size), o.get("bold", c == 0 and bold_first), col, o.get("italic", False))
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(NAVY if r == 0 else (WHITE if r % 2 else ZEBRA))
            _cell_border(cell)
    return gt


def callout(slide, y, t, x=0.89, w=11.55, color=TEAL, size=13, h=0.45):
    """Key-message line under the content (teal, bold), like the template's bottom line."""
    return text(slide, x, y, w, h, [{"t": t, "bold": True, "color": color, "size": size}], anchor="m")


def siglas(slide, t):
    """Small grey line that expands every acronym used on the slide."""
    return text(slide, 0.89, 6.47, 11.55, 0.42, [{"t": "Siglas: " + t, "size": 10, "color": GRAY, "italic": True}],
                anchor="b", line=0.95)


def notes(slide, paragraphs):
    """Speaker notes: one paragraph per list item."""
    tf = slide.notes_slide.notes_text_frame
    tf.text = paragraphs[0]
    for t in paragraphs[1:]:
        tf.add_paragraph().text = t
