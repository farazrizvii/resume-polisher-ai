import os
from typing import List
from docx import Document

def generate_ats_resume(parsed: dict, suggestions: List[str], out_dir: str = "output") -> str:
    doc = Document()

    # Header
    doc.add_heading(parsed.get("name","Unknown"), 0)
    contact = f"Email: {parsed.get('email','N/A')} | Phone: {parsed.get('phone','N/A')}"
    doc.add_paragraph(contact)

    # Summary (inject top suggestions)
    skills = parsed.get("skills", [])
    top_skills = ", ".join(skills[:5]) if skills else "software engineering"
    top_sugg = ", ".join([s.split("'")[1] for s in suggestions[:2]]) if suggestions else "impact, reliability"
    summary = f"Results-driven professional with expertise in {top_skills}. Key strengths include {top_sugg}."
    doc.add_heading("Professional Summary", level=1)
    doc.add_paragraph(summary)

    # Skills
    doc.add_heading("Skills", level=1)
    doc.add_paragraph(", ".join(skills))

    # Experience
    doc.add_heading("Work Experience", level=1)
    for exp in parsed.get("experience", []):
        doc.add_paragraph(f"{exp.get('role','Role')} ({exp.get('period','Period')})")
        if suggestions:
            doc.add_paragraph(suggestions[0])   # demo integration

    # Education
    doc.add_heading("Education", level=1)
    for edu in parsed.get("education", []):
        doc.add_paragraph(edu)

    os.makedirs(out_dir, exist_ok=True)
    safe_name = (parsed.get("name","candidate") or "candidate").replace(" ", "_")
    out_path = os.path.join(out_dir, f"polished_{safe_name}.docx")
    doc.save(out_path)
    return out_path
