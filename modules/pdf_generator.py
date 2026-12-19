"""Build a formatted PDF of questions and suggested answers with ReportLab."""
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (CondPageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

import config

PURPLE = colors.HexColor("#5B2BD9")
BLUE = colors.HexColor("#2563EB")

# The built-in PDF fonts cover only Western characters, so common symbols are replaced.
REPLACEMENTS = {"→": "->", "←": "<-", "⇒": "=>", "≥": ">=", "≤": "<=", "≠": "!=",
                "✓": "-", "−": "-", "‑": "-", "≈": "~"}


def _markup(text: str) -> str:
    """Make any text safe for a ReportLab Paragraph, keeping line breaks and indents."""
    for old, new in REPLACEMENTS.items():
        text = text.replace(old, new)
    text = text.encode("cp1252", errors="replace").decode("cp1252")
    lines = []
    for line in text.replace("```", "").expandtabs(4).split("\n"):
        indent = len(line) - len(line.lstrip(" "))
        lines.append("&nbsp;" * indent + escape(line.lstrip(" ")))
    return "<br/>".join(lines)


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(18 * mm, 10 * mm, "AI-Based Interview Question Generator")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def generate_pdf(job_role: str, difficulty: str, interview_type: str,
                 questions: list, experience: str = "", created_at: str | None = None) -> bytes:
    """Return the PDF as bytes. `questions` may hold QuestionItem objects or dicts."""
    if not questions:
        raise ValueError("There are no questions to export.")

    base = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=base["Title"], textColor=PURPLE, fontSize=18)
    heading = ParagraphStyle("h", parent=base["Heading3"], textColor=BLUE, fontSize=11.5,
                             leading=15, spaceBefore=10, spaceAfter=3)
    body = ParagraphStyle("b", parent=base["BodyText"], fontSize=10, leading=14)
    small = ParagraphStyle("s", parent=body, fontSize=8, textColor=colors.grey, leading=11)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=18 * mm,
                            title=f"Interview Questions - {job_role}")

    rows = [["Job role", job_role], ["Difficulty", difficulty],
            ["Interview category", interview_type]]
    if experience:
        rows.append(["Experience", experience])
    rows.append(["Generated on", created_at or datetime.now().strftime("%Y-%m-%d %H:%M")])
    info = Table([[Paragraph(f"<b>{_markup(k)}</b>", body), Paragraph(_markup(v), body)]
                  for k, v in rows], colWidths=[45 * mm, doc.width - 45 * mm])
    info.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEEAFE")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C9BDF7")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))

    story = [Paragraph("AI-Based Interview Question Generator", title), Spacer(1, 6), info,
             Spacer(1, 8), Paragraph(_markup(config.DISCLAIMER), small)]

    for number, item in enumerate(questions, 1):
        q = item if isinstance(item, dict) else item.model_dump()
        story.append(CondPageBreak(35 * mm))  # do not strand a heading at a page bottom
        story.append(Paragraph(f"Q{number}. {_markup(q['question'])}", heading))
        story.append(Paragraph(_markup(f"{q['category']} | {q['difficulty']} | {q['topic']}"),
                               small))
        story.append(Paragraph("<b>Suggested answer</b>", body))
        story.append(Paragraph(_markup(q["suggested_answer"]), body))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buffer.getvalue()
