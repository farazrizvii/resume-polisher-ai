# Resume Polisher

Python service that parses a resume, scores it against a job description, and outputs an ATS-friendly polished DOCX.

## Quick start (local)

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn main:app --reload
```

## Docker

```bash
docker build -t resume-polisher .
docker run -p 8000:8000 resume-polisher
```

## API usage

```bash
curl -X POST "http://localhost:8000/polish"   -F "resume=@my_resume.pdf"   -F 'request={"jd_text": "Looking for Python, FastAPI, spaCy expert..."}'
```

Response contains score, suggestions, and `download_url`.

Enjoy polishing resumes at scale!
