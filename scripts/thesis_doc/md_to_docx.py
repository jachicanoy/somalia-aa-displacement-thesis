"""Convert governance Markdown documents (docs/) into Word files for supervisor review.

Each Word file keeps the project's house style (reference.docx: Calibri, A4, navy headings),
shows the full Windows path of its Markdown source, applies the terminology agreed for the supervisors'
review (SUBS below: "familia de predictores" is presented as "grupo de predictores"), and
rewrites every repository-relative path written in backticks (for example `docs/16`) into the
explicit absolute path on the author's machine (C:\\ULoyola_PhD_Thesis\\docs\\16_D3_MATRIZ_DISENO.md).

Usage:
    python md_to_docx.py REPO_DIR WIN_ROOT REFERENCE_DOCX OUT_DIR doc1.md [doc2.md ...]
where every docN.md is given relative to REPO_DIR with forward slashes.
"""
import re                                   # regular expressions to find and rewrite paths
import subprocess                           # to call pandoc
import sys                                  # command-line arguments
from pathlib import Path                    # portable path handling
from docx import Document                   # python-docx, to post-process the Word file
from docx.shared import Pt, Cm, RGBColor    # units and colours used in the styling
from docx.enum.text import WD_ALIGN_PARAGRAPH  # paragraph alignment constants
from docx.oxml import OxmlElement           # low-level XML element creation
from docx.oxml.ns import qn                 # qualified XML names (w:...)

NAVY = RGBColor(0x19, 0x2A, 0x67)           # project navy used for headings and table headers
ROOTS = ("docs", "data", "src", "scripts", "config", "tests", "thesis")  # top-level repo folders

repo = Path(sys.argv[1])                    # local copy of the repository (container side)
win_root = sys.argv[2].rstrip("\\")         # absolute Windows root, e.g. C:\ULoyola_PhD_Thesis
reference = sys.argv[3]                     # pandoc reference document with the house style
out_dir = Path(sys.argv[4])                 # folder where the Word files are written
docs = sys.argv[5:]                         # Markdown files to convert, relative to repo

# Wording applied only to the Word review copies (the versioned Markdown keeps its original text).
# Keys are source file names; each value is a list of (exact text, replacement) pairs.
SUBS = {
    "06_PREREGISTRATION.md": [
        ("Selección de modelo, familias e hiperparámetros", "Selección de modelo, grupos de predictores e hiperparámetros"),
        ("| Familia | Variables |", "| Grupo | Variables |"),
        ("con el conjunto completo de familias F1–F4", "con el conjunto completo de grupos F1–F4"),
        ("modelo × familias × hiperparámetros", "modelo × grupos × hiperparámetros"),
        ("el que tenga menos familias", "el que tenga menos grupos"),
        ("Ablación por familias en V2", "Ablación por grupos en V2"),
    ],
    "ADR-0004-modelos-predictores.md": [
        ("¿Qué familia aporta?", "¿Qué grupo aporta?"),
        ("FSNAU y SWALIM, pendientes de tu consulta interna en FAO.", "FSNAU y SWALIM, pendientes de consulta interna en FAO (los precios de FSNAU se obtuvieron después por la API de FEWS NET; ver nota de implementación 2)."),
        ("### 1. Familias de predictores e inventario", "### 1. Grupos de predictores e inventario"),
        ("| Familia | Variable (distrito-mes)", "| Grupo | Variable (distrito-mes)"),
        ("+ familias F1–F4", "+ grupos F1–F4"),
        ("aporte de cada familia", "aporte de cada grupo"),
        ("el conjunto de familias con mejor", "el conjunto de grupos con mejor"),
        ("**Ablación por familias**", "**Ablación por grupos**"),
        ("**Familia F1 (clima observado) ampliada:**", "**Grupo F1 (clima observado) ampliado:**"),
        ("— familia F4 (vulnerabilidad)", "— grupo F4 (vulnerabilidad)"),
        ("cortes por familia y", "cortes por fuente y"),
    ],
    "16_D3_MATRIZ_DISENO.md": [
        ("`cut_<familia>`", "`cut_<fuente>`"),
        ("## 2. Corte de información por familia", "## 2. Corte de información por fuente"),
        ("| Familia | Corte en el origen t |", "| Fuente | Corte en el origen t |"),
        ("**Corte por familia:** 0 violaciones en las 9 familias", "**Corte por fuente:** 0 violaciones en las 9 fuentes"),
    ],
    "ADR-0001-variable-respuesta.md": [
        ("(regla 4 de `CLAUDE.md`)", "(regla 4 de las normas del proyecto: consistencia de instrumentos)"),
    ],
    "02_VERIFIED_SOURCES.md": [
        ("J. A. Achicanoy / Claude", "J. A. Achicanoy"),
    ],
}
out_dir.mkdir(parents=True, exist_ok=True)  # create the output folder if needed


def expand(rel: str) -> str:
    """Turn a repository-relative path (possibly abbreviated) into an explicit Windows path."""
    rel = rel.rstrip("/.,;:")                               # drop trailing punctuation
    m = re.fullmatch(r"docs/(\d{2})", rel)                  # abbreviated form such as docs/16
    if m:                                                   # resolve it to the real file name
        hits = sorted((repo / "docs").glob(f"{m.group(1)}_*.md"))  # e.g. 16_D3_MATRIZ_DISENO.md
        if hits:                                            # only if exactly such a file exists
            rel = f"docs/{hits[0].name}"                    # replace by the full file name
    m = re.fullmatch(r"(?:docs/decisions/)?(ADR-\d{4})", rel)  # abbreviated ADR reference
    if m and rel.startswith("docs/"):                       # only when written as a path
        hits = sorted((repo / "docs/decisions").glob(f"{m.group(1)}-*.md"))  # find ADR file
        if hits:                                            # replace by its full file name
            rel = f"docs/decisions/{hits[0].name}"
    return win_root + "\\" + rel.replace("/", "\\")         # join to the Windows root


def rewrite_paths(text: str) -> str:
    """Rewrite every backticked repository path into its explicit Windows path."""
    pattern = re.compile(r"`((?:%s)/[^`\s]*)`" % "|".join(ROOTS))  # `docs/...`, `data/...`, etc.
    return pattern.sub(lambda m: "`" + expand(m.group(1)) + "`", text)  # keep the code style


def front_matter(text: str):
    """Split an optional YAML front matter block; return (dict of simple keys, body)."""
    if not text.startswith("---\n"):                        # no front matter at all
        return {}, text
    end = text.find("\n---\n", 4)                           # closing delimiter
    meta = {}                                               # simple key: value pairs
    for line in text[4:end].splitlines():                   # read each front-matter line
        if ":" in line:                                     # key: value
            k, v = line.split(":", 1)                       # split on the first colon only
            meta[k.strip()] = v.strip()                     # store trimmed key and value
    return meta, text[end + 5:]                             # body starts after the delimiter


def style_tables(d):
    """Thin horizontal borders, shaded bold navy header, 10 pt text: same as the progress report."""
    for t in d.tables:                                      # every table in the document
        tblPr = t._tbl.tblPr                                # table properties element
        borders = OxmlElement("w:tblBorders")               # new border definition
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}")                    # one element per edge
            if edge in ("top", "bottom", "insideH"):        # horizontal rules only
                e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
                e.set(qn("w:space"), "0"); e.set(qn("w:color"), "9AA0A6")
            else:                                           # no vertical rules
                e.set(qn("w:val"), "nil")
            borders.append(e)                               # add the edge definition
        for old in tblPr.findall(qn("w:tblBorders")):       # drop any previous borders
            tblPr.remove(old)
        after = [qn(f"w:{x}") for x in ("shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription")]
        nxt = next((c for c in tblPr if c.tag in after), None)  # schema order: borders before these
        (nxt.addprevious(borders) if nxt is not None else tblPr.append(borders))
        for i, row in enumerate(t.rows):                    # walk rows; row 0 is the header
            for c in row.cells:                             # every cell of the row
                if i == 0:                                  # header shading
                    tcPr = c._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
                    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "E8ECF4")
                    tail = [qn(f"w:{x}") for x in ("noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark")]
                    n2 = next((x for x in tcPr if x.tag in tail), None)  # schema order inside tcPr
                    (n2.addprevious(sh) if n2 is not None else tcPr.append(sh))
                for p in c.paragraphs:                      # compact single spacing in cells
                    p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(2)
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT   # left-aligned, never justified
                    for r in p.runs:                        # 10 pt text; bold navy header
                        r.font.size = Pt(10)
                        if i == 0:
                            r.bold = True; r.font.color.rgb = NAVY


def page_numbers(d):
    """Centred PAGE field in the footer and the project's margins."""
    sec = d.sections[0]                                     # single-section documents
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run()                                        # run that will hold the field
    for tag, txt in (("begin", None), (None, " PAGE "), ("end", None)):
        if tag:                                             # field begin / end markers
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag); r._r.append(fc)
        else:                                               # field instruction
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r._r.append(it)
    sec.left_margin = Cm(2.5); sec.right_margin = Cm(2)     # same margins as the report
    sec.top_margin = sec.bottom_margin = Cm(2)


for rel in docs:                                            # convert each requested document
    src = repo / rel                                        # container path of the Markdown
    meta, body = front_matter(src.read_text(encoding="utf-8"))  # separate YAML metadata
    for old, new in SUBS.get(src.name, []):                 # agreed wording for the review copy
        if old not in body:                                 # fail loudly if the source text changed
            raise SystemExit(f"{src.name}: text not found: {old}")
        body = body.replace(old, new)
    body = rewrite_paths(body)                              # explicit Windows paths in the text
    h1 = re.search(r"^# (.+)$", body, flags=re.M)           # first level-1 heading = title
    title = h1.group(1).strip() if h1 else src.stem         # fall back to the file name
    win_src = win_root + "\\" + rel.replace("/", "\\")      # explicit path of the source file
    ficha = [f"> **Documento fuente:** `{win_src}`"]        # provenance block under the title
    if meta.get("status"):                                  # pre-registration status line
        ficha.append(f"> **Estado:** {meta['status']} · versión {meta.get('version', '—')}")
    ficha.append("> Copia en Word para revisión.")
    if h1:                                                  # insert provenance after the title
        body = body[:h1.end()] + "\n\n" + "\\\n".join(ficha) + "\n" + body[h1.end():]
    md = Path(out_dir) / (src.stem + ".tmp.md")             # temporary Markdown with rewrites
    md.write_text("---\nlang: es-ES\n---\n\n" + body, encoding="utf-8")  # Spanish proofing language
    out = Path(out_dir) / (src.stem + ".docx")              # Word file named as its source
    subprocess.run(["pandoc", str(md), "-o", str(out), "--reference-doc", reference], check=True)
    md.unlink()                                             # remove the temporary file
    d = Document(str(out))                                  # reopen for styling
    style_tables(d); page_numbers(d)                        # house style
    for p in d.paragraphs:                                  # quoted blocks (provenance, notes)
        if p.style.name == "Block Text":                    # pandoc's style for "> ..." blocks
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT           # avoid stretched justified lines
    cp = d.core_properties                                  # document metadata
    cp.author = cp.last_modified_by = "Jerson A. Achicanoy" # author only, no tool traces
    cp.title = title; cp.subject = "Documento para revisión de la dirección de tesis"
    cp.comments = ""; cp.language = "es-ES"
    d.save(str(out))                                        # write the final Word file
    print("ok", out.name)                                   # progress message
