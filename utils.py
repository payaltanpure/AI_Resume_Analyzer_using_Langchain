import os
import re
from pypdf import PdfReader
from docx import Document

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable


def extract_pdf_text(uploaded_file):
    text = ""
    reader = PdfReader(uploaded_file)

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text


def extract_docx_text(uploaded_file):
    text = ""
    document = Document(uploaded_file)

    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"

    return text


def extract_txt_text(uploaded_file):
    return uploaded_file.read().decode("utf-8")


def extract_resume_text(uploaded_file):
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        return extract_pdf_text(uploaded_file)

    elif filename.endswith(".docx"):
        return extract_docx_text(uploaded_file)

    elif filename.endswith(".txt"):
        return extract_txt_text(uploaded_file)

    return ""


def local_ats_score(resume_text, job_description):
    resume_words = set(re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.]*\b", resume_text.lower()))
    job_words = set(re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.]*\b", job_description.lower()))

    stopwords = {
        "and", "or", "the", "a", "an", "to", "for", "with", "of", "in", "on",
        "is", "are", "be", "as", "by", "this", "that", "from", "we", "you",
        "candidate", "job", "role", "responsibilities", "skills", "required",
        "good", "must", "should", "will", "have", "has", "about"
    }

    job_keywords = job_words - stopwords

    if not job_keywords:
        return 0, [], []

    matched = sorted(list(job_keywords.intersection(resume_words)))
    missing = sorted(list(job_keywords.difference(resume_words)))
    score = int((len(matched) / len(job_keywords)) * 100)

    return score, matched[:30], missing[:30]


def generate_pdf_report(report_text, filename):
    os.makedirs("reports", exist_ok=True)
    path = os.path.join("reports", filename)

    doc = SimpleDocTemplate(
        path,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.HexColor("#1E3A8A"),
        alignment=1,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "HeadingStyle",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=10,
        spaceAfter=5
    )

    normal_style = ParagraphStyle(
        "NormalStyle",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#111827")
    )

    story = []

    for line in report_text.split("\n"):
        line = line.strip()

        if not line:
            story.append(Spacer(1, 6))
            continue

        if "AI RESUME ANALYSIS REPORT" in line or "ATS-FRIENDLY RESUME" in line:
            story.append(Paragraph(line, title_style))

        elif line.isupper() or line.endswith(":"):
            story.append(Paragraph(line, heading_style))
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#CBD5E1")))

        else:
            story.append(Paragraph(line, normal_style))

    doc.build(story)
    return path