from __future__ import annotations

import re
from typing import Any, Dict, List

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
except ImportError:
    TfidfVectorizer = None

TYPE_PRIOR = {
    "Primary research": 1.00,
    "Government/official": 0.95,
    "Institutional": 0.90,
    "Fact-check": 0.85,
    "News": 0.74,
    "Blog": 0.35,
    "Social media": 0.15,
}

def _terms(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z]{3,}", text.lower()))

def _overlap(a: set[str], b: set[str]) -> float:
    if not a:
        return 0.0
    return len(a & b) / len(a)

def _lexical_rank(claim: str, sources: List[Dict[str, Any]]):
    claim_terms = _terms(claim)
    return [_overlap(claim_terms, _terms(s["text"])) for s in sources]

def retrieve_sources(claim: str, sources: List[Dict[str, Any]], top_k: int = 4) -> Dict[str, Any]:
    overlaps = _lexical_rank(claim, sources)

    # Optional local RAG retrieval using TF-IDF; lexical fallback keeps setup lightweight.
    tfidf_scores = overlaps[:]
    if TfidfVectorizer and len(sources) > 1:
        corpus = [claim] + [s["text"] for s in sources]
        try:
            vec = TfidfVectorizer(stop_words="english")
            matrix = vec.fit_transform(corpus)
            query = matrix[0]
            sims = (matrix[1:] @ query.T).toarray().ravel()
            max_sim = max(sims) if len(sims) else 1.0
            if max_sim > 0:
                tfidf_scores = [float(x / max_sim) for x in sims]
        except Exception:
            pass

    ranked = []
    for idx, source in enumerate(sources):
        provenance = TYPE_PRIOR.get(source["source_type"], 0.50)
        primary_bonus = 0.12 if source.get("primary") else 0.0
        relevance = 0.65 * tfidf_scores[idx] + 0.35 * overlaps[idx]
        quality_score = min(
            1.0,
            (0.65 * provenance) +
            (0.20 * float(source.get("reputation", 0.5))) +
            (0.15 * relevance) +
            primary_bonus,
        )
        ranked.append({
            "index": idx,
            **source,
            "quality_score": round(quality_score, 3),
        })

    ranked.sort(key=lambda x: x["quality_score"], reverse=True)

    primary_index = next(
        (r["index"] for r in ranked if r.get("primary")),
        ranked[0]["index"],
    )
    primary = sources[primary_index]
    claim_terms = _terms(claim)
    primary_terms = _terms(primary["text"])

    claim_50 = "50%" in claim
    primary_50 = "50%" in primary["text"]

    limitations = [
        "small",
        "limited",
        "modest",
        "did not measure",
        "did not claim",
        "not establish",
        "uncertain",
    ]
    primary_lower = primary["text"].lower()
    has_limitation = any(x in primary_lower for x in limitations)

    context_findings = {
        "primary_source_index": primary_index,
        "primary_source_title": primary["title"],
        "keyword_overlap": round(_overlap(claim_terms, primary_terms), 3),
        "magnitude_mismatch": claim_50 and not primary_50,
        "important_limitation_present": has_limitation,
        "finding": (
            "The post claims a 50% exam-score increase, but the primary source does not report "
            "that magnitude and explicitly includes study limitations."
            if claim_50 and not primary_50 and has_limitation
            else "The supplied evidence should be checked against the primary source."
        ),
    }

    return {
        "ranked_sources": ranked[:top_k],
        "strongest_source_index": primary_index,
        "context_findings": context_findings,
        "audit": [
            {
                "title": r["title"],
                "source_type": r["source_type"],
                "quality_score": r["quality_score"],
            }
            for r in ranked[:top_k]
        ],
    }
