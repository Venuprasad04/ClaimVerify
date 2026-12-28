from __future__ import annotations

import os
from typing import Any, Dict, List

try:
    from agents import Agent, Runner
except Exception:
    Agent = None
    Runner = None


def _run_agent(name: str, instructions: str, prompt: str) -> str:
    if not Agent or not Runner:
        return ""
    try:
        agent = Agent(name=name, instructions=instructions, model=os.getenv("OPENAI_MODEL") or None)
        result = Runner.run_sync(agent, prompt)
        return str(result.final_output).strip()
    except Exception:
        return ""


def run_ai_agents(
    claim: str,
    evidence_facts: List[Dict[str, Any]],
    context_findings: Dict[str, Any],
    deterministic_verdict: str,
    enable_ai: bool = False,
) -> Dict[str, str]:
    evidence_text = "\n\n".join(
        f"Source: {x['title']}\nType: {x['source_type']}\nQuality: {x['quality_score']}\n{x['text']}"
        for x in evidence_facts
    )

    claim_prompt = f"""
Extract the central checkable proposition from this fictional post.
Claim: {claim}
Return one concise sentence.
"""
    evidence_prompt = f"""
Rank the evidence conceptually by provenance and directness. Do not invent facts.
Claim: {claim}

Evidence:
{evidence_text}
"""
    context_prompt = f"""
Compare the viral claim with the primary-source context.
Do not decide a new verdict; describe mismatches, missing qualifiers, and magnitude changes.
Claim: {claim}
Context findings: {context_findings}
"""
    teacher_prompt = f"""
You are a media-literacy teacher.
The final verdict has already been verified as: {deterministic_verdict}
Explain to a student, in 3-5 simple sentences, why the claim receives this verdict.
Point to the strongest source and emphasize checking the original context.
Do not contradict the verified verdict.

Claim: {claim}
Evidence:
{evidence_text}
Context findings:
{context_findings}
"""

    if enable_ai and os.getenv("OPENAI_API_KEY"):
        claim_summary = _run_agent(
            "Claim Agent",
            "Identify the exact checkable claim. Do not fact-check it yet.",
            claim_prompt,
        )
        evidence_summary = _run_agent(
            "Evidence Agent",
            "Assess source quality and directness. Never invent sources or facts.",
            evidence_prompt,
        )
        context_summary = _run_agent(
            "Context Agent",
            "Compare the claim with the original source context. Highlight missing caveats.",
            context_prompt,
        )
        teacher_explanation = _run_agent(
            "Teacher Agent",
            "Teach the learner clearly. Treat the supplied verified verdict as authoritative.",
            teacher_prompt,
        )
    else:
        claim_summary = ""
        evidence_summary = ""
        context_summary = ""
        teacher_explanation = ""

    claim_summary = claim_summary or (
        "Extracted one empirical claim with a specific numeric effect that can be checked against the primary evidence."
    )
    evidence_summary = evidence_summary or (
        f"The retrieval layer prioritizes the primary source and then ranks sources by provenance, reputation, and relevance."
    )
    context_summary = context_summary or context_findings["finding"]
    teacher_explanation = teacher_explanation or (
        "The claim is misleading because the original research only reported a modest attention effect in a small study; "
        "it did not establish the claimed 50% exam-score increase. The primary research is therefore stronger than the "
        "viral post or a blog that repeats it. The key lesson is to compare the exact wording of a claim with the original source."
    )

    return {
        "claim_summary": claim_summary,
        "evidence_summary": evidence_summary,
        "context_summary": context_summary,
        "teacher_summary": "Provides a learner-friendly explanation anchored to the verified verdict and strongest source.",
        "teacher_explanation": teacher_explanation,
    }
