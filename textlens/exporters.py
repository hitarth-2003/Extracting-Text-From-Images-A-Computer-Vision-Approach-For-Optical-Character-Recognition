"""Export OCR results to TXT, DOCX, PDF and JSON."""
import io
import json
from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from xml.sax.saxutils import escape


def to_txt(text: str) -> bytes:
    return text.encode("utf-8")


def to_json(result: dict) -> bytes:
    slim = {k: result[k] for k in ("text", "lines", "stats", "steps") if k in result}
    return json.dumps(slim, indent=2, ensure_ascii=False).encode("utf-8")


def to_docx(text: str) -> bytes:
    doc = Document()
    doc.add_heading("Extracted Text", level=1)
    for line in text.split("\n"):
        p = doc.add_paragraph(line)
        for r in p.runs:
            r.font.size = Pt(11)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def to_pdf(text: str) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="Extracted Text")
    styles = getSampleStyleSheet()
    story = [Paragraph("Extracted Text", styles["Title"]), Spacer(1, 12)]
    for line in text.split("\n"):
        story.append(Paragraph(escape(line) or "&nbsp;", styles["BodyText"]))
    doc.build(story)
    return buf.getvalue()
