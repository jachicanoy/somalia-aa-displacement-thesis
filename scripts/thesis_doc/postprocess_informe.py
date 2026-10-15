"""Portada, numeración centrada, estilo de tablas y metadatos del documento de tesis."""
import copy, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
NAVY = RGBColor(0x19, 0x2A, 0x67)
src, out = sys.argv[1], sys.argv[2]
d = Document(src)
body = d.element.body

# 1. quitar el bloque de título de pandoc
for p in list(d.paragraphs[:6]):
    if p.style.name in ("Title", "Subtitle", "Author", "Date"):
        p._element.getparent().remove(p._element)

# 2. portada
first = body[0]
def para(text="", size=12, bold=False, color=None, italic=False, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER):
    p = d.add_paragraph(); p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic; r.font.name = "Calibri"
        if color: r.font.color.rgb = color
    first.addprevious(p._element); return p
p = para(space_after=24); p.add_run().add_picture("logo_loyola.png", width=Cm(7))
para("Universidad Loyola Andalucía", 12, color=NAVY, space_after=2)
para("Programa de Doctorado en Ciencia de Datos", 12, color=NAVY, space_after=60)
para("INFORME DE AVANCES DE LA TESIS DOCTORAL", 14, True, NAVY, space_after=24)
para("Modelos predictivos del desplazamiento interno asociado a shocks climáticos y emergencias", 22, True, NAVY, space_after=10)
para("El caso de Somalia", 16, color=NAVY, italic=True, space_after=24)
para("Avances desde el último seguimiento", 16, True, NAVY, space_after=60)
para("Jerson A. Achicanoy", 14, True, space_after=4)
para("Doctorando", 11, italic=True, space_after=24)
para("Dirección: [nombre del director o directora]", 11, space_after=2)
para("Tutoría: [nombre del tutor o tutora, si es distinto]", 11, space_after=60)
para("Documento de apoyo para la reunión de seguimiento", 11, italic=True, space_after=2)
pb = para("Octubre de 2026", 11, space_after=0)
pb.add_run().add_break(WD_BREAK.PAGE)

for p_ in d.paragraphs:
    if p_.style.name=="Heading 1":
        p_.paragraph_format.page_break_before=False
for st_ in d.styles:
    if st_.name=="Heading 1": st_.paragraph_format.page_break_before=False
# 3. numeración de página centrada
sec = d.sections[0]
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt in (("begin", None), (None, " PAGE "), ("end", None)):
    if tag:
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag); r._r.append(fc)
    else:
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r._r.append(it)
sec.different_first_page_header_footer = True   # sin número en la portada
sec.header_distance = Cm(1.25); sec.footer_distance = Cm(1.25); sec.left_margin = Cm(2.5); sec.right_margin = Cm(2); sec.top_margin = sec.bottom_margin = Cm(2)

# 4. tablas: cabecera sombreada, bordes finos, fuente 10 pt, interlineado simple
def set_cell_shading(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor)
    after = [qn(f"w:{t}") for t in ("noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark")]
    nxt = next((c for c in tcPr if c.tag in after), None)
    (nxt.addprevious(sh) if nxt is not None else tcPr.append(sh))
for t in d.tables:
    tblPr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        if edge in ("top", "bottom", "insideH"):
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "9AA0A6")
        else:
            e.set(qn("w:val"), "nil")
        borders.append(e)
    for old in tblPr.findall(qn("w:tblBorders")): tblPr.remove(old)
    after = [qn(f"w:{t}") for t in ("shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription")]
    nxt = next((c for c in tblPr if c.tag in after), None)
    (nxt.addprevious(borders) if nxt is not None else tblPr.append(borders))
    for i, row in enumerate(t.rows):
        for c in row.cells:
            if i == 0: set_cell_shading(c, "E8ECF4")
            for p in c.paragraphs:
                p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(2)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    r.font.size = Pt(10)
                    if i == 0: r.bold = True; r.font.color.rgb = NAVY

# 5. metadatos sin rastros de herramientas
cp = d.core_properties
cp.author = "Jerson A. Achicanoy"; cp.last_modified_by = "Jerson A. Achicanoy"
cp.title = "Modelos predictivos del desplazamiento interno asociado a shocks climáticos y emergencias: el caso de Somalia"
cp.subject = "Informe de avances desde el último seguimiento"; cp.keywords = "desplazamiento interno; acción anticipatoria; Somalia"
cp.comments = ""; cp.category = ""; cp.language = "es-ES"
st = d.settings.element
uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true")
fn = st.find(qn("w:footnotePr"))
(fn.addprevious(uf) if fn is not None else st.append(uf))
z = st.find(qn("w:zoom"))
if z is not None: st.remove(z); st.insert(0, z)
d.save(out); print("ok")
