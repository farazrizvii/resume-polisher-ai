import os
import logging
import tempfile

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse

from parser import parse_resume
from analyzer import analyze_match, suggest_keywords
from polisher import generate_ats_resume

app = FastAPI(title="Resume Polisher API", version="1.0.0")

@app.get("/")
def root():
    return {"status": "ok", "service": "resume-polisher"}

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/polish")
async def polish_resume(
    resume: UploadFile = File(..., description="Upload resume PDF/DOCX"),
    jd_text: str = Form(..., description="Paste the job description text here")
):
    # Save uploaded file temporarily
    suffix = os.path.splitext(resume.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await resume.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        parsed = parse_resume(tmp_path)
        logger.info(f"Parsed resume for {parsed.get('name', 'Unknown')}")

        score, missing = analyze_match(parsed, jd_text)
        suggestions = suggest_keywords(missing, parsed)

        polished_path = generate_ats_resume(parsed, suggestions)

        return {
            "score": round(score, 2),
            "suggestions": suggestions,
            "download_url": f"/download/{os.path.basename(polished_path)}"
        }

    except Exception as e:
        logger.error(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        os.unlink(tmp_path)

@app.get("/download/{filename}")
async def download_file(filename: str):
    path = os.path.join("output", filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=filename
    )

if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
