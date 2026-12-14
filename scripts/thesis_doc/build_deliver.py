"""Render the cleaned annex Markdown (pre-registration, ADRs and state of the art) to Word in the house style, with no paths.

Usage: python build_deliver.py MD_DIR REFERENCE_DOCX MD_TO_DOCX_PY OUT_DIR
The table and page-number styling is taken from md_to_docx.py (its function definitions only).
"""
import ast, re, subprocess, sys
from pathlib import Path

md_dir, reference, helper, out_dir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
out_dir.mkdir(parents=True, exist_ok=True)

# load only imports and function definitions from md_to_docx.py (it runs a conversion loop at module level)
tree = ast.parse(helper.read_text(encoding="utf-8"))
keep = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("NAVY", "ROOTS") for t in n.targets))]
ns = {}
exec(compile(ast.Module(body=keep, type_ignores=[]), str(helper), "exec"), ns)
Document, WD_ALIGN_PARAGRAPH = ns["Document"], ns["WD_ALIGN_PARAGRAPH"]

LABEL = {  # file stem -> line shown under the title
    "Anexo_A_Preregistro": "Anexo A del informe de avances · Estado: listo para congelar · Versión 0.9",
    "Anexo_B_ADR-0001_Variable_respuesta": "Anexo B del informe de avances · Registro de decisión ADR-0001",
    "Anexo_C_ADR-0002_Ceros_y_distritos": "Anexo C del informe de avances · Registro de decisión ADR-0002",
    "Anexo_D_ADR-0003_Tarea_y_evaluacion": "Anexo D del informe de avances · Registro de decisión ADR-0003",
    "Anexo_E_ADR-0004_Predictores_y_modelos": "Anexo E del informe de avances · Registro de decisión ADR-0004",
    "Anexo_F_Estado_del_arte": "Anexo F del informe de avances · Estado del arte y posicionamiento",
}

for md in sorted(md_dir.glob("Anexo_*.md")):
    text = md.read_text(encoding="utf-8")
    if text.startswith("---\n"):                                   # drop the project's YAML front matter
        text = text.split("\n---\n", 1)[1]
    h1 = re.search(r"^# (.+)$", text, flags=re.M)                  # document title
    title = h1.group(1).strip()
    text = text[:h1.end()] + f"\n\n> **{LABEL[md.stem]}**\n" + text[h1.end():]
    tmp = out_dir / (md.stem + ".tmp.md")
    tmp.write_text("---\nlang: es-ES\n---\n\n" + text, encoding="utf-8")
    out = out_dir / (md.stem + ".docx")
    subprocess.run(["pandoc", str(tmp), "-o", str(out), "--reference-doc", reference], check=True)
    tmp.unlink()
    d = Document(str(out))
    ns["style_tables"](d); ns["page_numbers"](d)
    for p in d.paragraphs:                                          # quoted blocks left-aligned
        if p.style.name == "Block Text":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cp = d.core_properties
    cp.author = cp.last_modified_by = "Jerson A. Achicanoy"
    cp.title = title; cp.subject = "Anexo del informe de avances de la tesis doctoral"; cp.comments = ""
    d.save(str(out))
    print("ok", out.name)
