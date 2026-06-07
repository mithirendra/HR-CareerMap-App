# cv_parser.py — Extracts raw text from uploaded CV files
# Supports PDF and Word (.docx) formats

import pdfplumber
from docx import Document

def extract_text(file_path, file_type):
    """
    Reads the CV file and returns plain text.
    file_path — where the file is saved on disk
    file_type — either 'pdf' or 'docx'
    """

    text = ""

    if file_type == "pdf":
        # Open PDF and extract text page by page
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

    elif file_type == "docx":
        # Open Word doc and extract text paragraph by paragraph
        doc = Document(file_path)
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"

    # Trim to 4000 words to avoid token limits
    words = text.split()
    if len(words) > 4000:
        text = " ".join(words[:4000])

    return text.strip()