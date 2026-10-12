"""Reference docx: Calibri 12 pt, interlineado 1,5, A4, márgenes 2 cm (+0,5 cm interior), capítulos en página nueva."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_LINE_SPACING, WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d = Document("ref_default.docx")
NAVY = RGBColor(0x19, 0x2A, 0x67)
def font(st, size=None, bold=None, color=None, italic=None):
    st.font.name = "Calibri"
    rpr = st.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None: rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "Calibri")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    if size: st.font.size = Pt(size)
    if bold is not None: st.font.bold = bold
    if italic is not None: st.font.italic = italic
    if color is not None: st.font.color.rgb = color
S0 = d.styles
class _S:
    def __getitem__(self, n):
        for st in S0:
            if st.name == n: return st
        raise KeyError(n)
    def __iter__(self): return iter(S0)
S = _S()
for name in ["Normal", "Body Text", "First Paragraph", "Compact"]:
    if name in [s.name for s in S]:
        st = S[name]; font(st, 12)
        pf = st.paragraph_format; pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        pf.space_after = Pt(6); pf.space_before = Pt(0)
        if name in ("Body Text", "First Paragraph"): pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for name, size in [("Heading 1", 18), ("Heading 2", 14), ("Heading 3", 12)]:
    st = S[name]; font(st, size, True, NAVY, False)
    st.paragraph_format.space_before = Pt(18 if name == "Heading 1" else 12); st.paragraph_format.space_after = Pt(8)
    st.paragraph_format.keep_with_next = True
S["Heading 1"].paragraph_format.page_break_before = True
for name in ["Title", "Subtitle", "Author", "Date", "Abstract", "Block Text", "Footnote Text", "Caption", "Table Caption", "Image Caption", "Bibliography", "Compact"]:
    if name in [s.name for s in S]: font(S[name])
font(S["Title"], 24, True, NAVY); font(S["Subtitle"], 16, False, NAVY)
for name in ["Caption", "Table Caption", "Image Caption"]:
    if name in [s.name for s in S]:
        font(S[name], 10, False, RGBColor(0x33, 0x33, 0x33), True)
        S[name].paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
if "Footnote Text" in [s.name for s in S]:
    font(S["Footnote Text"], 9); S["Footnote Text"].paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
if "Block Text" in [s.name for s in S]:
    font(S["Block Text"], 11, italic=True)
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2); sec.left_margin = Cm(2.5); sec.right_margin = Cm(2)
sec.gutter = Cm(0)
d.core_properties.author = "Jerson A. Achicanoy"; d.core_properties.last_modified_by = "Jerson A. Achicanoy"
d.core_properties.comments = ""; d.core_properties.title = ""
d.save("reference.docx"); print("ok")
