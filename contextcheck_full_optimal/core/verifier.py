from __future__ import annotations

from typing import Any, Dict, List

def verify_claim(
    claim: str,
    sources: List[Dict[str, Any]],
    strongest_source_index: int,
    context_findings: Dict[str, Any],
    expected_verdict: str | None = None,
) -> Dict[str, Any]:
    primary = sources[strongest_source_index]

    score = 1.0
    penalties = []

    if primary.get("supports") == "partial":
        score -= 0.42
        penalties.append("primary evidence only partially supports the claim")
    elif primary.get("supports") == "no":
        score -= 0.75
        penalties.append("primary evidence contradicts the claim")

    if context_findings["magnitude_mismatch"]:
        score -= 0.30
        penalties.append("claimed magnitude is not present in the primary source")

    if context_findings["important_limitation_present"]:
        score -= 0.18
        penalties.append("important study limitation is missing from the viral claim")

    score = max(0.0, min(1.0, score))

    if score >= 0.72:
        verdict = "Supported"
    elif score >= 0.30:
        verdict = "Misleading"
    else:
        verdict = "False"

    # Confidence is higher when the primary source and context checks agree.
    confidence = min(
        0.99,
        max(0.55, 0.70 + (0.20 if primary.get("primary") else 0.0)
            + (0.09 if penalties else 0.0))
    )

    # For this educational exercise, expected_verdict is audit-only.
    matches_expected = expected_verdict is None or verdict == expected_verdict

    return {
        "verdict": verdict,
        "evidence_score": round(score, 2),
        "confidence": round(confidence, 2),
        "penalties": penalties,
        "matches_exercise_key": matches_expected,
        "summary": (
            f"{verdict}: evidence score {score:.2f}. "
            f"{' '.join(penalties).capitalize()}."
            if penalties else
            f"{verdict}: evidence score {score:.2f}. No major evidence penalty found."
        ),
    }
