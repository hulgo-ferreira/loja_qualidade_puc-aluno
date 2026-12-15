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

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    PageBreak,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = ROOT / "PF-1665084-rafael.zip"
DEFAULT_OUTPUT = ROOT / "PF-1665084-rafael" / "ENTREGA_COMPLETA_CANVA.pdf"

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


def register_fonts() -> tuple[str, str]:
    candidates = [
        (Path("C:/Windows/Fonts/arial.ttf"), Path("C:/Windows/Fonts/arialbd.ttf"), Path("C:/Windows/Fonts/consola.ttf")),
        (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")),
    ]
    for regular, bold, mono in candidates:
        if regular.exists() and bold.exists() and mono.exists():
            pdfmetrics.registerFont(TTFont("EntregaSans", str(regular)))
            pdfmetrics.registerFont(TTFont("EntregaSans-Bold", str(bold)))
            pdfmetrics.registerFont(TTFont("EntregaMono", str(mono)))
            return "EntregaSans", "EntregaMono"
    return "Helvetica", "Courier"


FONT, MONO = register_fonts()
STYLES = getSampleStyleSheet()
STYLES.add(ParagraphStyle(name="CoverTitle", parent=STYLES["Title"], fontName=FONT, fontSize=25, leading=31, textColor=colors.HexColor("#17324d"), alignment=TA_CENTER, spaceAfter=12))
STYLES.add(ParagraphStyle(name="CoverSub", parent=STYLES["Normal"], fontName=FONT, fontSize=12, leading=18, textColor=colors.HexColor("#40566b"), alignment=TA_CENTER))
STYLES.add(ParagraphStyle(name="SectionTitle", parent=STYLES["Heading1"], fontName=FONT, fontSize=17, leading=21, textColor=colors.HexColor("#17324d"), spaceBefore=5, spaceAfter=10, keepWithNext=True))
STYLES.add(ParagraphStyle(name="SubTitle", parent=STYLES["Heading2"], fontName=FONT, fontSize=12, leading=15, textColor=colors.HexColor("#22577a"), spaceBefore=8, spaceAfter=5, keepWithNext=True))
STYLES.add(ParagraphStyle(name="SubSubTitle", parent=STYLES["Heading3"], fontName=FONT, fontSize=10.5, leading=13, textColor=colors.HexColor("#315c75"), spaceBefore=6, spaceAfter=4, keepWithNext=True))
STYLES.add(ParagraphStyle(name="BodyEntrega", parent=STYLES["BodyText"], fontName=FONT, fontSize=9, leading=13, alignment=TA_LEFT, spaceAfter=5, splitLongWords=True))
STYLES.add(ParagraphStyle(name="BulletEntrega", parent=STYLES["BodyEntrega"], leftIndent=13, firstLineIndent=-8, spaceAfter=3))
STYLES.add(ParagraphStyle(name="TableCellEntrega", parent=STYLES["BodyText"], fontName=FONT, fontSize=7.1, leading=9, spaceAfter=1, splitLongWords=True))
STYLES.add(ParagraphStyle(name="CodeEntrega", fontName=MONO, fontSize=6.7, leading=8.1, textColor=colors.HexColor("#17212b"), backColor=colors.HexColor("#f4f6f8"), borderPadding=2, splitLongWords=True))
STYLES.add(ParagraphStyle(name="SmallEntrega", parent=STYLES["BodyText"], fontName=FONT, fontSize=8, leading=11, textColor=colors.HexColor("#40566b"), spaceAfter=4))


def on_page(canvas, doc):
    canvas.saveState()
    width, height = A4
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#d9e2ec"))
        canvas.line(18 * mm, height - 14 * mm, width - 18 * mm, height - 14 * mm)
        canvas.setFont(FONT, 7.5)
        canvas.setFillColor(colors.HexColor("#657786"))
        canvas.drawString(18 * mm, height - 11 * mm, "Projeto Final — Loja Qualidade | Matrícula 1665084")
        canvas.drawRightString(width - 18 * mm, 10 * mm, f"Página {doc.page}")
    canvas.restoreState()


def inline_markup(text: str) -> str:
    # Escape arbitrary source text first, then restore only supported Markdown styles.
    pieces: list[str] = []

    def hold(match):
        pieces.append(f'<font name="{MONO}" size="7">{html.escape(match.group(1))}</font>')
        return f"@@CODE{len(pieces) - 1}@@"

    text = re.sub(r"`([^`]+)`", hold, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    for i, fragment in enumerate(pieces):
        text = text.replace(f"@@CODE{i}@@", fragment)
    return text


def split_table_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def append_markdown(story: list, source: str, title: str | None = None):
    if title:
        story.append(Paragraph(html.escape(title), STYLES["SectionTitle"]))
    lines = source.splitlines()
    paragraph: list[str] = []
    i = 0

    def flush_paragraph():
        if paragraph:
            text = " ".join(part.strip() for part in paragraph if part.strip())
            if text:
                story.append(Paragraph(inline_markup(text), STYLES["BodyEntrega"]))
            paragraph.clear()

    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            flush_paragraph()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            story.append(Preformatted("\n".join(code_lines), STYLES["CodeEntrega"], maxLineLength=105))
            story.append(Spacer(1, 4))
            i += 1
            continue
        if line.startswith("|"):
            flush_paragraph()
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            rows = [split_table_row(row) for row in table_lines]
            rows = [row for row in rows if not all(re.fullmatch(r":?-{2,}:?", cell.replace(" ", "")) for cell in row)]
            if rows:
                columns = max(len(row) for row in rows)
                data = []
                for row_index, row in enumerate(rows):
                    row += [""] * (columns - len(row))
                    data.append([Paragraph(inline_markup(cell), STYLES["TableCellEntrega"]) for cell in row])
                available = A4[0] - 36 * mm
                widths = [available / columns] * columns
                table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dceaf3")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#17324d")),
                    ("FONTNAME", (0, 0), (-1, -1), FONT),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#b9c9d6")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]))
                story.extend([table, Spacer(1, 7)])
            continue
        if not line.strip():
            flush_paragraph()
            i += 1
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            style = {1: STYLES["SectionTitle"], 2: STYLES["SubTitle"], 3: STYLES["SubSubTitle"]}[level]
            story.append(Paragraph(inline_markup(heading.group(2)), style))
            i += 1
            continue
        bullet = re.match(r"^\s*[-*]\s+(.+)$", line)
        number = re.match(r"^\s*\d+[.)]\s+(.+)$", line)
        if bullet or number:
            flush_paragraph()
            marker = "•" if bullet else number.group(0).strip().split()[0]
            text = bullet.group(1) if bullet else number.group(1)
            story.append(Paragraph(f"{html.escape(marker)}&nbsp;&nbsp;{inline_markup(text)}", STYLES["BulletEntrega"]))
            i += 1
            continue
        if line.lstrip().startswith(">"):
            flush_paragraph()
            story.append(Paragraph(inline_markup(line.lstrip()[1:].strip()), STYLES["SmallEntrega"]))
            i += 1
            continue
        if re.fullmatch(r"\s*[-*_]{3,}\s*", line):
            flush_paragraph()
            story.append(Spacer(1, 5))
            i += 1
            continue
        paragraph.append(line)
        i += 1
    flush_paragraph()


def xml_text(xml_bytes: bytes, tag: str) -> str:
    root = ET.fromstring(xml_bytes)
    if tag == "docx":
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        return "\n".join("".join(node.text or "" for node in p.findall(".//w:t", ns)) for p in root.findall(".//w:p", ns))
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    paras = ["".join(node.text or "" for node in p.findall(".//a:t", ns)) for p in root.findall(".//a:p", ns)]
    return "\n".join(text for text in paras if text.strip())


def append_code(story: list, source: str, title: str):
    story.append(Paragraph(html.escape(title), STYLES["SectionTitle"]))
    source = source.replace("\r\n", "\n").strip("\n")
    story.append(Preformatted(source, STYLES["CodeEntrega"], maxLineLength=105))


def main():
    parser = argparse.ArgumentParser(description="Consolida os documentos do ZIP de entrega em um único PDF.")
    parser.add_argument("--zip", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--saida", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    args.saida.parent.mkdir(parents=True, exist_ok=True)

    styles = STYLES
    story: list = [Spacer(1, 46 * mm), Paragraph("Projeto Final — Loja Qualidade", styles["CoverTitle"]), Spacer(1, 3 * mm), Paragraph("Dossiê consolidado da entrega", styles["CoverSub"]), Spacer(1, 12 * mm)]
    story.append(Paragraph("Hulgo (prefere ser chamado de Hugo) · Matrícula 1665084", styles["CoverSub"]))
    story.append(Paragraph("Engenharia de Qualidade com IA e Análise de Dados", styles["CoverSub"]))
    story.append(Paragraph("Cenário oficial · Módulo cupons · Semente 20260615", styles["CoverSub"]))
    story.append(Spacer(1, 14 * mm))
    story.append(Paragraph("Este PDF reúne o conteúdo textual dos documentos e evidências presentes no arquivo PF-1665084-rafael.zip. A apresentação e o roteiro foram transcritos em apêndices; arquivos JSON são reproduzidos integralmente em formato legível.", styles["BodyEntrega"]))
    story.append(Paragraph("O pacote original contém documentos e evidências da entrega, não o código-fonte da aplicação. Como não há arquivos de código-fonte dentro do ZIP, nenhum código foi omitido desta consolidação.", styles["BodyEntrega"]))
    story.append(PageBreak())

    with zipfile.ZipFile(args.zip) as archive:
        archive_files = {name: archive.read(name) for name in archive.namelist() if not name.endswith("/")}
        story.append(Paragraph("Conteúdo e critérios de consolidação", styles["SectionTitle"]))
        inventory = ["Arquivos incorporados como texto: relatório técnico, seções 00–06, prompt e resposta da IA, casos JSON, revisão humana, instruções de evidências, evidências JSON e histórico Git.", "Apresentação PPTX e roteiro DOCX: conteúdo textual extraído e organizado em apêndices; a formatação visual original pode diferir.", "RELATORIO_TECNICO.html e RELATORIO_TECNICO.pdf: formatos alternativos do relatório técnico; o conteúdo é representado pela fonte RELATORIO_TECNICO.md para evitar duplicação integral."]
        for item in inventory:
            story.append(Paragraph("•&nbsp;&nbsp;" + html.escape(item), styles["BulletEntrega"]))
        story.append(Paragraph(f"Total de arquivos no ZIP: {len(archive_files)}. SHA-256 do arquivo ZIP: {hashlib.sha256(args.zip.read_bytes()).hexdigest()}.", styles["SmallEntrega"]))
        story.append(Paragraph("Arquivos do pacote", styles["SubTitle"]))
        for name in sorted(archive_files):
            story.append(Paragraph("•&nbsp;&nbsp;" + html.escape(name), styles["SmallEntrega"]))
        story.append(PageBreak())

        for name in ORDERED_TEXT_FILES:
            if name not in archive_files:
                continue
            story.append(PageBreak())
            payload = archive_files[name]
            if name.endswith(".json"):
                title = name.replace("entrega/", "")
                try:
                    parsed = json.loads(payload.decode("utf-8-sig"))
                    formatted = json.dumps(parsed, ensure_ascii=False, indent=2)
                except (UnicodeDecodeError, json.JSONDecodeError):
                    formatted = payload.decode("utf-8", errors="replace")
                append_code(story, formatted, title)
            elif name.endswith(".txt") and name not in ("entrega/evidencias/historico_git.txt",):
                append_code(story, payload.decode("utf-8", errors="replace"), name.replace("entrega/", ""))
            elif name.endswith(".md"):
                source = payload.decode("utf-8", errors="replace")
                append_markdown(story, source, name.replace("entrega/", ""))
            elif name.endswith(".txt"):
                append_code(story, payload.decode("utf-8", errors="replace"), name.replace("entrega/", ""))

        # Convert the slide deck in its numerical slide order.
        pptx_name = "entrega/APRESENTACAO_PROJETO_FINAL.pptx"
        if pptx_name in archive_files:
            story.append(PageBreak())
            story.append(Paragraph("Apêndice — Apresentação (conteúdo textual dos slides)", styles["SectionTitle"]))
            with zipfile.ZipFile(io.BytesIO(archive_files[pptx_name])) as deck:
                slide_names = [n for n in deck.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
                slide_names.sort(key=lambda name: int(re.search(r"slide(\d+)", name).group(1)))
                for slide_no, slide_name in enumerate(slide_names, 1):
                    story.append(Paragraph(f"Slide {slide_no}", styles["SubTitle"]))
                    slide_text = xml_text(deck.read(slide_name), "pptx")
                    for line in slide_text.splitlines():
                        if line.strip():
                            story.append(Paragraph("•&nbsp;&nbsp;" + inline_markup(line), styles["BulletEntrega"]))

        docx_name = "entrega/ROTEIRO_APRESENTACAO.docx"
        if docx_name in archive_files:
            story.append(PageBreak())
            with zipfile.ZipFile(io.BytesIO(archive_files[docx_name])) as docx:
                roteiro = xml_text(docx.read("word/document.xml"), "docx")
            append_markdown(story, roteiro, "Apêndice — Roteiro de apresentação (extraído do DOCX)")

        # Include visible HTML text as an additional faithful text rendition.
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
            html_text = "\n".join(extractor.parts)
            story.append(PageBreak())
            append_markdown(story, html_text, "Apêndice — Texto visível da versão HTML do relatório técnico")

    doc = BaseDocTemplate(str(args.saida), pagesize=A4, title="Projeto Final — Dossiê consolidado", author="Hulgo — Matrícula 1665084", subject="Consolidação da entrega PF-1665084-rafael")
    frame = Frame(18 * mm, 17 * mm, A4[0] - 36 * mm, A4[1] - 36 * mm, leftPadding=0, rightPadding=0, topPadding=5 * mm, bottomPadding=4 * mm, id="normal")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=on_page)])
    doc.build(story)
    print(f"PDF gerado: {args.saida}")
    print(f"Tamanho: {args.saida.stat().st_size:,} bytes")
    print(f"Arquivos do ZIP: {len(archive_files)}")


if __name__ == "__main__":
    main()
