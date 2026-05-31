import os
import re
from pypdf import PdfReader
from docx import Document
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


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

    doc = SimpleDocTemplate(path)
    styles = getSampleStyleSheet()
    story = []

    for line in report_text.split("\n"):
        if line.strip():
            story.append(Paragraph(line, styles["Normal"]))
            story.append(Spacer(1, 8))

    doc.build(story)

    return path