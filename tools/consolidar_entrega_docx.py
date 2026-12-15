from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import re
import textwrap
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = ROOT / "PF-1665084-rafael.zip"
DEFAULT_OUTPUT = ROOT / "PF-1665084-rafael" / "ENTREGA_COMPLETA_CANVA.docx"
ORDERED_TEXT_FILES = [
    "entrega/RELATORIO_TECNICO.md",
    "entrega/00_identificacao.md",
    "entrega/01_dados_indicadores.md",
    "entrega/02_modelo_risco.md",
    "entrega/03_casos_ia/prompt_completo.txt",
    "entrega/03_casos_ia/resposta_bruta.txt",
    "entrega/03_casos_ia/casos.json",
    "entrega/03_casos_ia/revisao_humana.md",
    "entrega/04_cobertura_gate.md",
    "entrega/05_decisao_release.md",
    "entrega/06_ia_etica.md",
    "entrega/evidencias/LEIA-ME.md",
    "entrega/evidencias/evidencias.json",
    "entrega/evidencias/evidencias_pos_reset.json",
    "entrega/evidencias/historico_git.txt",
]


def set_cell_shading(cell, fill: str):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shading)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_page_field(paragraph):
    run = paragraph.add_run()
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run._r.addnext(field)


def setup_document(doc: Document):
    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = RGBColor(35, 48, 60)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.08
    for name, size, color in [("Title", 26, "17324D"), ("Heading 1", 17, "17324D"), ("Heading 2", 12, "22577A"), ("Heading 3", 10.5, "315C75")]:
        style = doc.styles[name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.keep_with_next = True

    header = section.header.paragraphs[0]
    header.text = "Projeto Final — Loja Qualidade | Matrícula 1665084"
    header.style = doc.styles["Caption"]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Dossiê consolidado · Página ")
    set_page_field(footer)


def add_inline(paragraph, text: str):
    # Convert the common inline Markdown subset into Word runs.
    pattern = re.compile(r"(`[^`]+`|\*\*.+?\*\*|(?<!\*)\*[^*]+\*(?!\*))")
    last = 0
    for match in pattern.finditer(text):
        if match.start() > last:
            paragraph.add_run(text[last:match.start()])
        token = match.group(0)
        if token.startswith("`"):
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor(39, 72, 99)
        elif token.startswith("**"):
            paragraph.add_run(token[2:-2]).bold = True
        else:
            paragraph.add_run(token[1:-1]).italic = True
        last = match.end()
    if last < len(text):
        paragraph.add_run(text[last:])


def add_code(doc: Document, source: str, title: str | None = None):
    if title:
        doc.add_heading(title, level=1)
    for original_line in source.replace("\r\n", "\n").strip("\n").split("\n"):
        # Preserve every source character while keeping very long evidence lines readable.
        indentation = len(original_line) - len(original_line.lstrip(" "))
        wrapped = textwrap.wrap(original_line, width=112, subsequent_indent=" " * min(indentation + 2, 12), break_long_words=True, break_on_hyphens=False) or [""]
        for line in wrapped:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.left_indent = Inches(0.08)
            p.paragraph_format.keep_together = True
            run = p.add_run(line)
            run.font.name = "Consolas"
            run.font.size = Pt(7.5)
            run.font.color.rgb = RGBColor(30, 42, 52)


def split_table_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def add_markdown(doc: Document, source: str, title: str | None = None):
    if title:
        doc.add_heading(title, level=1)
    lines = source.splitlines()
    i = 0
    paragraph_lines: list[str] = []

    def flush_paragraph():
        if paragraph_lines:
            p = doc.add_paragraph()
            add_inline(p, " ".join(part.strip() for part in paragraph_lines if part.strip()))
            paragraph_lines.clear()

    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            flush_paragraph()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            add_code(doc, "\n".join(code_lines))
            i += 1
            continue
        if line.startswith("|"):
            flush_paragraph()
            source_rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                source_rows.append(lines[i])
                i += 1
            rows = [split_table_row(row) for row in source_rows]
            rows = [row for row in rows if not all(re.fullmatch(r":?-{2,}:?", cell.replace(" ", "")) for cell in row)]
            if rows:
                columns = max(len(row) for row in rows)
                table = doc.add_table(rows=0, cols=columns)
                table.style = "Table Grid"
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                for row_index, cells in enumerate(rows):
                    cells += [""] * (columns - len(cells))
                    row = table.add_row()
                    if row_index == 0:
                        set_repeat_table_header(row)
                    for col_index, cell_text in enumerate(cells):
                        cell = row.cells[col_index]
                        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
                        p = cell.paragraphs[0]
                        p.paragraph_format.space_after = Pt(1)
                        for run in p.runs:
                            run.text = ""
                        add_inline(p, cell_text)
                        for run in p.runs:
                            run.font.size = Pt(7.2)
                        if row_index == 0:
                            set_cell_shading(cell, "DCEAF3")
                            for run in p.runs:
                                run.bold = True
                doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading:
            flush_paragraph()
            doc.add_heading(heading.group(2), level=len(heading.group(1)))
            i += 1
            continue
        bullet = re.match(r"^\s*[-*]\s+(.+)$", line)
        numbered = re.match(r"^\s*\d+[.)]\s+(.+)$", line)
        if bullet or numbered:
            flush_paragraph()
            p = doc.add_paragraph(style="List Bullet" if bullet else "List Number")
            add_inline(p, bullet.group(1) if bullet else numbered.group(1))
            i += 1
            continue
        if line.lstrip().startswith(">"):
            flush_paragraph()
            p = doc.add_paragraph(style="Quote")
            add_inline(p, line.lstrip()[1:].strip())
            i += 1
            continue
        if not line.strip() or re.fullmatch(r"\s*[-*_]{3,}\s*", line):
            flush_paragraph()
            i += 1
            continue
        paragraph_lines.append(line)
        i += 1
    flush_paragraph()


def xml_text(xml_bytes: bytes, kind: str) -> str:
    root = ET.fromstring(xml_bytes)
    if kind == "docx":
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        return "\n".join("".join(node.text or "" for node in p.findall(".//w:t", ns)) for p in root.findall(".//w:p", ns))
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    paras = ["".join(node.text or "" for node in p.findall(".//a:t", ns)) for p in root.findall(".//a:p", ns)]
    return "\n".join(text for text in paras if text.strip())


def add_plain_text(doc: Document, source: str, title: str):
    doc.add_heading(title, level=1)
    for line in source.splitlines():
        text = line.strip()
        if text:
            doc.add_paragraph(text)


def main():
    parser = argparse.ArgumentParser(description="Consolida os documentos do ZIP de entrega em um único DOCX.")
    parser.add_argument("--zip", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--saida", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    args.saida.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()
    setup_document(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(100)
    run = p.add_run("Projeto Final — Loja Qualidade")
    run.bold = True
    run.font.name = "Arial"
    run.font.size = Pt(26)
    run.font.color.rgb = RGBColor.from_string("17324D")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Dossiê consolidado da entrega")
    run.font.size = Pt(15)
    run.font.color.rgb = RGBColor.from_string("40566B")
    for text in ["Hulgo (prefere ser chamado de Hugo) · Matrícula 1665084", "Engenharia de Qualidade com IA e Análise de Dados", "Cenário oficial · Módulo cupons · Semente 20260615"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(text)
    doc.add_paragraph()
    doc.add_paragraph("Este DOCX reúne o conteúdo textual dos documentos e evidências presentes no arquivo PF-1665084-rafael.zip. A apresentação e o roteiro foram transcritos em apêndices; arquivos JSON são reproduzidos integralmente em formato legível.")
    doc.add_paragraph("O pacote original contém documentos e evidências da entrega, não o código-fonte da aplicação. Como não há arquivos de código-fonte dentro do ZIP, nenhum código foi omitido desta consolidação.")
    doc.add_page_break()

    with zipfile.ZipFile(args.zip) as archive:
        archive_files = {name: archive.read(name) for name in archive.namelist() if not name.endswith("/")}
        doc.add_heading("Conteúdo e critérios de consolidação", level=1)
        bullets = [
            "Arquivos incorporados como texto: relatório técnico, seções 00–06, prompt e resposta da IA, casos JSON, revisão humana, instruções de evidências, evidências JSON e histórico Git.",
            "Apresentação PPTX e roteiro DOCX: conteúdo textual extraído e organizado em apêndices; a formatação visual original pode diferir.",
            "RELATORIO_TECNICO.html e RELATORIO_TECNICO.pdf: formatos alternativos do relatório técnico; o conteúdo é representado pela fonte RELATORIO_TECNICO.md para evitar duplicação integral.",
        ]
        for item in bullets:
            doc.add_paragraph(item, style="List Bullet")
        doc.add_paragraph(f"Total de arquivos no ZIP: {len(archive_files)}. SHA-256 do arquivo ZIP: {hashlib.sha256(args.zip.read_bytes()).hexdigest()}.")
        doc.add_heading("Arquivos do pacote", level=2)
        for name in sorted(archive_files):
            doc.add_paragraph(name, style="List Bullet")

        for name in ORDERED_TEXT_FILES:
            if name not in archive_files:
                continue
            doc.add_page_break()
            payload = archive_files[name]
            title = name.replace("entrega/", "")
            if name.endswith(".json"):
                try:
                    parsed = json.loads(payload.decode("utf-8-sig"))
                    content = json.dumps(parsed, ensure_ascii=False, indent=2)
                except (UnicodeDecodeError, json.JSONDecodeError):
                    content = payload.decode("utf-8", errors="replace")
                add_code(doc, content, title)
            elif name.endswith(".txt"):
                add_code(doc, payload.decode("utf-8", errors="replace"), title)
            elif name.endswith(".md"):
                add_markdown(doc, payload.decode("utf-8", errors="replace"), title)

        pptx_name = "entrega/APRESENTACAO_PROJETO_FINAL.pptx"
        if pptx_name in archive_files:
            doc.add_page_break()
            doc.add_heading("Apêndice — Apresentação (conteúdo textual dos slides)", level=1)
            with zipfile.ZipFile(io.BytesIO(archive_files[pptx_name])) as deck:
                slides = [name for name in deck.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)]
                slides.sort(key=lambda name: int(re.search(r"slide(\d+)", name).group(1)))
                for slide_no, slide in enumerate(slides, 1):
                    doc.add_heading(f"Slide {slide_no}", level=2)
                    for line in xml_text(deck.read(slide), "pptx").splitlines():
                        if line.strip():
                            doc.add_paragraph(line, style="List Bullet")

        docx_name = "entrega/ROTEIRO_APRESENTACAO.docx"
        if docx_name in archive_files:
            doc.add_page_break()
            with zipfile.ZipFile(io.BytesIO(archive_files[docx_name])) as source_docx:
                roteiro = xml_text(source_docx.read("word/document.xml"), "docx")
            add_plain_text(doc, roteiro, "Apêndice — Roteiro de apresentação (extraído do DOCX)")

        html_name = "entrega/RELATORIO_TECNICO.html"
        if html_name in archive_files:
            from html.parser import HTMLParser

            class TextExtractor(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.parts = []
                def handle_data(self, data):
                    if data.strip():
                        self.parts.append(data.strip())

            extractor = TextExtractor()
            extractor.feed(archive_files[html_name].decode("utf-8", errors="replace"))
            doc.add_page_break()
            add_plain_text(doc, "\n".join(extractor.parts), "Apêndice — Texto visível da versão HTML do relatório técnico")

    doc.core_properties.title = "Projeto Final — Dossiê consolidado da entrega"
    doc.core_properties.author = "Hulgo — Matrícula 1665084"
    doc.core_properties.subject = "Consolidação do pacote PF-1665084-rafael"
    doc.save(args.saida)
    print(f"DOCX gerado: {args.saida}")
    print(f"Tamanho: {args.saida.stat().st_size:,} bytes")
    print(f"Arquivos do ZIP: {len(archive_files)}")


if __name__ == "__main__":
    main()
