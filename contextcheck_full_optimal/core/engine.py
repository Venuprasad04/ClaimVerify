from __future__ import annotations

from typing import Any, Dict, List

from core.retriever import retrieve_sources
from core.verifier import verify_claim
from ai_agents.workflow import run_ai_agents

def run_pipeline(
    exercise: Dict[str, Any],
    learner_verdict: str,
    learner_source_index: int,
    enable_ai: bool = False,
) -> Dict[str, Any]:
    claim = exercise["claim"]
    sources = exercise["sources"]

    retrieval = retrieve_sources(claim, sources, top_k=min(4, len(sources)))
    ranked_sources = retrieval["ranked_sources"]

    evidence_facts = [
        {
            "title": s["title"],
            "source_type": s["source_type"],
            "quality_score": s["quality_score"],
            "text": s["text"],
        }
        for s in ranked_sources
    ]

    strongest_source_index = retrieval["strongest_source_index"]
    context_findings = retrieval["context_findings"]

    verifier = verify_claim(
        claim=claim,
        sources=sources,
        strongest_source_index=strongest_source_index,
        context_findings=context_findings,
        expected_verdict=exercise["correct_verdict"],
    )

    ai = run_ai_agents(
        claim=claim,
        evidence_facts=evidence_facts,
        context_findings=context_findings,
        deterministic_verdict=verifier["verdict"],
        enable_ai=enable_ai,
    )

    final_verdict = verifier["verdict"]
    confidence = verifier["confidence"]

    # Primary rule: verifier owns the truth label.
    explanation = ai["teacher_explanation"]

    learning_score = 0
    if learner_verdict == final_verdict:
        learning_score += 60
    if learner_source_index == strongest_source_index:
        learning_score += 40

    return {
        "final_verdict": final_verdict,
        "confidence": confidence,
        "learning_score": learning_score,
        "strongest_source_index": strongest_source_index,
        "explanation": explanation,
        "retrieval": retrieval["audit"],
        "evidence_facts": evidence_facts,
        "context_findings": context_findings,
        "verifier": verifier,
        "agent_cards": {
            "claim": ai["claim_summary"],
            "evidence": ai["evidence_summary"],
            "context": ai["context_summary"],
            "verifier": verifier["summary"],
            "teacher": ai["teacher_summary"],
        },
    }
