import pdfplumber
from ..utils.text_clean import normalize_spaces

def extract_text(path: str) -> str:
    chunks = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            chunks.append(page.extract_text() or "")
    return normalize_spaces(" ".join(chunks))
