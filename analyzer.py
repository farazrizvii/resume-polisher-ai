from typing import Tuple, List

# Lazy load model only when needed
_model = None


def _get_model():
    """Load the SentenceTransformer model lazily and reuse it across calls."""
    global _model
    if _model is None:
        import os
        os.environ["USE_TORCH"] = "0"  # Disable GPU/torch auto-detection
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
    return _model


def _build_resume_snippet(parsed: dict) -> str:
    """Combine skills and experience into a searchable text snippet."""
    parts = parsed.get("skills", []) + [e.get("role", "") for e in parsed.get("experience", [])]
    return " ".join(parts)


def analyze_match(parsed: dict, jd_text: str) -> Tuple[float, List[str]]:
    """Compare resume and job description to compute semantic and keyword similarity."""
    from sentence_transformers import util
    from sklearn.feature_extraction.text import TfidfVectorizer

    model = _get_model()
    resume_snip = _build_resume_snippet(parsed)

    # Semantic similarity
    emb = model.encode([resume_snip, jd_text])
    semantic = float(util.cos_sim(emb[0], emb[1]).item()) * 100.0

    # TF-IDF keyword matching
    vec = TfidfVectorizer(stop_words='english', max_features=60)
    matrix = vec.fit_transform([jd_text, resume_snip])
    jd_keywords = vec.get_feature_names_out()
    resume_scores = matrix[1].toarray()[0]
    missing = [kw for kw, sc in zip(jd_keywords, resume_scores) if sc < 0.1]

    # Weighted combined score
    keyword_penalty = (len(missing) / max(len(jd_keywords), 1)) * 100.0
    score = semantic * 0.7 + (100.0 - keyword_penalty) * 0.3

    return score, missing[:5]


def suggest_keywords(missing: List[str], parsed: dict) -> List[str]:
    """Generate phrased suggestions for missing keywords."""
    return [
        f"Add '{kw}' to skills or a bullet point, e.g. 'Implemented {kw} improving X by Y%'"
        for kw in missing
    ]
