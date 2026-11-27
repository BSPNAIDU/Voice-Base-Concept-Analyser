from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from pathlib import Path
from xml.sax.saxutils import escape
import re

REPORT_FOLDER = Path(__file__).resolve().parent / "reports"
REPORT_FOLDER.mkdir(parents=True, exist_ok=True)


def safe_text(value):
    if value is None or value == "":
        return "Not available"
    if isinstance(value, (list, tuple)):
        return "<br/>".join(
            "&#8226; " + escape(str(item)) for item in value
        ) or "No major missing concepts identified."
    return escape(str(value)).replace("\n", "<br/>")


def generate_pdf(result):
    topic = str(result.get("topic", "Analysis"))
    safe_topic = re.sub(r"[^A-Za-z0-9_-]+", "_", topic).strip("_")
    filepath = REPORT_FOLDER / f"{safe_topic or 'Analysis'}_Report.pdf"

    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "VBCUATitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=12,
    )
    heading_style = ParagraphStyle(
        "VBCUAHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#174A7E"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "VBCUABody",
        parent=styles["BodyText"],
        leading=15,
        spaceAfter=7,
    )

    story = []

    def heading(text):
        story.append(Paragraph(text, heading_style))

    def paragraph(label, value):
        story.append(
            Paragraph(
                f"<b>{label}:</b> {safe_text(value)}",
                body_style,
            )
        )

    story.append(
        Paragraph(
            "Voice-Based Concept Understanding Analyser",
            title_style,
        )
    )
    story.append(
        Paragraph("Personalized Learning Evaluation Report", styles["Heading2"])
    )
    story.append(HRFlowable(width="100%", color=colors.grey))
    story.append(Spacer(1, 10))

    heading("1. Analysis Information")
    paragraph("Topic", topic)
    paragraph("Understanding Level", result.get("understanding_level"))
    paragraph("Gemini Evaluation Status", result.get("llm_status"))

    heading("2. Student Speech Transcript")
    paragraph("Transcript", result.get("transcript"))

    heading("3. Performance Scores")
    paragraph("Semantic Similarity", f"{result.get('similarity_score', 0)}%")
    paragraph("Fluency Score", f"{result.get('fluency_score', 0)}%")
    paragraph("Final Score", f"{result.get('final_score', 0)}%")
    paragraph("Gemini Evaluation Score", f"{result.get('llm_score', 0)}%")

    heading("4. Reference Answer")
    paragraph("Correct / Reference Answer", result.get("correct_answer"))

    heading("5. AI Evaluation Explanation")
    paragraph("Explanation", result.get("explanation"))

    heading("6. Concepts to Improve")
    missing = result.get("missing_points") or []
    if isinstance(missing, str):
        missing = [missing] if missing.strip() else []

    if missing:
        story.append(Paragraph(safe_text(missing), body_style))
    else:
        story.append(
            Paragraph(
                "No major missing concepts were identified.",
                body_style,
            )
        )

    heading("7. Personalized Learning Guidance")
    status = str(result.get("llm_status", "")).lower()
    unavailable = any(
        term in status for term in ("unavailable", "not configured", "error")
    )

    if unavailable:
        story.append(
            Paragraph(
                "Personalized guidance could not be generated because "
                "AI evaluation was unavailable. Please retry the analysis.",
                body_style,
            )
        )
    elif missing:
        story.append(
            Paragraph(
                "Review the concepts listed above, understand them, "
                "and explain the topic again in your own words.",
                body_style,
            )
        )
    else:
        story.append(
            Paragraph(
                "Practise another example and explain the topic again "
                "in your own words.",
                body_style,
            )
        )

    heading("8. AI Feedback")
    paragraph("AI Feedback", result.get("llm_feedback"))
    paragraph("Overall Feedback", result.get("feedback"))

    doc.build(story)
    return str(filepath)
