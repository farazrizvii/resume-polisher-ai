import re
import nltk
import docx2txt
from PyPDF2 import PdfReader
from typing import Dict, Any

# Download stopwords quietly
nltk.download('stopwords', quiet=True)
nltk.download('punkt', quiet=True)
STOP_WORDS = set(nltk.corpus.stopwords.words('english'))

def _extract_text(path: str) -> str:
    ext = path.lower().split('.')[-1]
    if ext == 'pdf':
        with open(path, 'rb') as f:
            reader = PdfReader(f)
            return ''.join(p.extract_text() or "" for p in reader.pages)
    if ext in ('docx', 'doc'):
        return docx2txt.process(path)
    raise ValueError("Unsupported file type")

def parse_resume(file_path: str) -> Dict[str, Any]:
    import spacy  # Load lazily to avoid slow torch init
    nlp = spacy.load("en_core_web_sm")

    text = _extract_text(file_path)
    doc = nlp(text)

    # Extract person name
    person = next((ent.text for ent in doc.ents if ent.label_ == "PERSON"), "Unknown")

    # Contact info
    email = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
    phone = re.search(r'(\d{3}[-\.\s]?\d{3}[-\.\s]?\d{4}|\(\d{3}\)\s*\d{3}[-\.\s]?\d{4})', text)

    # Skills (noun chunks)
    skills = {
        chunk.text.strip()
        for chunk in doc.noun_chunks
        if chunk.text.lower() not in STOP_WORDS and len(chunk.text) > 2
    }

    # Education heuristic
    edu = re.findall(r'(Bachelor|Master|PhD).*?(University|College)', text, re.I | re.S)

    # Experience heuristic
    exp = re.findall(r'(\d{4})\s*[-–]\s*(\d{4}|Present)\s*(.*?)(?=\d{4}|$)', text, re.S)

    return {
        "name": person,
        "email": email.group() if email else None,
        "phone": phone.group() if phone else None,
        "skills": list(skills)[:12],
        "education": [f"{deg} at {uni}" for deg, uni in edu],
        "experience": [{"period": f"{s}-{e}", "role": r.strip()} for s, e, r in exp],
        "full_text": text
    }
