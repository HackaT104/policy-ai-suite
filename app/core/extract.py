from pathlib import Path
from docx import Document
from pdfminer.high_level import extract_text

def extract_text_any(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".docx":
        doc = Document(path)
        return "\n".join(para.text for para in doc.paragraphs)
    if p.suffix.lower() == ".pdf":
        return extract_text(path)
    return Path(path).read_text(encoding="utf-8", errors="ignore")
