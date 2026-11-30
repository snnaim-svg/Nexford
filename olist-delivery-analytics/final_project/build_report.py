"""Render the final project Markdown report to a formatted Word document."""
from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "FINAL_PROJECT_REPORT.md"
OUTPUT = HERE / "Olist_Delivery_Risk_Final_Project_Report.docx"


def add_rich(paragraph, text):
    link_re = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
    pos = 0
    for match in link_re.finditer(text):
        add_emphasis(paragraph, text[pos:match.start()])
        part = paragraph.part
        rel_id = part.relate_to(match.group(2), "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        hyperlink = OxmlElement("w:hyperlink")
        hyperlink.set(qn("r:id"), rel_id)
        run = OxmlElement("w:r")
        run_properties = OxmlElement("w:rPr")
        color = OxmlElement("w:color")
        color.set(qn("w:val"), "1F4E79")
        run_properties.append(color)
        underline = OxmlElement("w:u")
        underline.set(qn("w:val"), "single")
        run_properties.append(underline)
        run.append(run_properties)
        label = OxmlElement("w:t")
        label.text = match.group(1)
        run.append(label)
        hyperlink.append(run)
        paragraph._p.append(hyperlink)
        pos = match.end()
    add_emphasis(paragraph, text[pos:])


def add_emphasis(paragraph, text):
    for token in re.split(r"(\*\*.*?\*\*|\*.*?\*|`.*?`)", text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**"):
            paragraph.add_run(token[2:-2]).bold = True
        elif token.startswith("*") and token.endswith("*"):
            paragraph.add_run(token[1:-1]).italic = True
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        else:
            paragraph.add_run(token)


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin = Inches(1)
section.right_margin = Inches(1)
for name in ["Normal", "Title", "Heading 1", "Heading 2", "Caption"]:
    doc.styles[name].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(12)
doc.styles["Normal"].paragraph_format.line_spacing = 1.1
doc.styles["Normal"].paragraph_format.space_after = Pt(6)
doc.styles["Title"].font.size = Pt(19)
doc.styles["Title"].font.bold = True
doc.styles["Title"].font.color.rgb = RGBColor(24, 55, 83)
doc.styles["Heading 1"].font.size = Pt(14)
doc.styles["Heading 1"].font.bold = True
doc.styles["Heading 1"].font.color.rgb = RGBColor(24, 55, 83)
doc.styles["Heading 2"].font.size = Pt(12)
doc.styles["Heading 2"].font.bold = True
title_style = doc.styles["Title"]
for border in title_style.element.xpath("./w:pPr/w:pBdr/w:bottom"):
    border.set(qn("w:val"), "nil")

first_title = True
for line in SOURCE.read_text(encoding="utf-8").splitlines():
    text = line.strip()
    if not text:
        continue
    if text.startswith("!["):
        image_match = re.search(r"\]\(([^)]+)\)", text)
        if image_match:
            image_path = (HERE / image_match.group(1)).resolve()
            if image_path.exists():
                paragraph = doc.add_paragraph()
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                paragraph.add_run().add_picture(str(image_path), width=Inches(6.1))
        continue
    if text.startswith("# "):
        paragraph = doc.add_paragraph(style="Title" if first_title else "Heading 1")
        first_title = False
        add_rich(paragraph, text[2:])
    elif text.startswith("## "):
        paragraph = doc.add_paragraph(style="Heading 1")
        add_rich(paragraph, text[3:])
    elif text.startswith("*Figure "):
        paragraph = doc.add_paragraph(style="Caption")
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_rich(paragraph, text)
    elif text.startswith("- "):
        paragraph = doc.add_paragraph(style="List Bullet")
        add_rich(paragraph, text[2:])
    else:
        paragraph = doc.add_paragraph()
        add_rich(paragraph, text)

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.add_run("BAN6800 Final Project, Sandra Nassif, Page ")
page_field = OxmlElement("w:fldSimple")
page_field.set(qn("w:instr"), "PAGE")
footer._p.append(page_field)
doc.core_properties.title = "Olist Delivery Risk Analytics Final Project Report"
doc.core_properties.author = "Sandra Nassif"
doc.core_properties.subject = "BAN6800 capstone final project report"
doc.save(OUTPUT)
print(OUTPUT)
