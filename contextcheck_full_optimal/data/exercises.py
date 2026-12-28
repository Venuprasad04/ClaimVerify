DEMO_EXERCISE = {
    "id": "coffee_context_001",
    "claim": "Scientists proved that drinking coffee before an exam increases students' scores by 50%.",
    "correct_verdict": "Misleading",
    "sources": [
        {
            "title": "Original research excerpt",
            "publisher": "Fictional University Sleep & Cognition Lab",
            "source_type": "Primary research",
            "primary": True,
            "reputation": 1.0,
            "supports": "partial",
            "quality_label": "Very high",
            "text": (
                "A small controlled study of 24 university students observed a modest improvement "
                "in attention after caffeine consumption. The researchers did not measure a 50% "
                "exam-score increase and noted that the sample was small."
            ),
            "why_strongest": (
                "It is the primary source and tells us what was actually measured, including the study limitation."
            ),
        },
        {
            "title": "Campus news summary",
            "publisher": "Campus Daily",
            "source_type": "News",
            "primary": False,
            "reputation": 0.78,
            "supports": "partial",
            "quality_label": "High",
            "text": (
                "A university study reported better attention after caffeine use. The study was small, "
                "and the researchers did not claim that coffee raises exam scores by 50%."
            ),
            "why_strongest": (
                "It is a useful secondary source, but it is still one step removed from the research itself."
            ),
        },
        {
            "title": "Viral student blog",
            "publisher": "StudyHack Blog",
            "source_type": "Blog",
            "primary": False,
            "reputation": 0.35,
            "supports": "yes",
            "quality_label": "Low",
            "text": (
                "Coffee is a secret study weapon! Scientists proved students can score 50% higher "
                "after drinking coffee before an exam."
            ),
            "why_strongest": (
                "It repeats the viral claim without showing the original research or its limitations."
            ),
        },
        {
            "title": "Original social post",
            "publisher": "CampusBuzz",
            "source_type": "Social media",
            "primary": False,
            "reputation": 0.15,
            "supports": "yes",
            "quality_label": "Very low",
            "text": (
                "BREAKING: Scientists prove coffee gives students 50% better exam scores!"
            ),
            "why_strongest": (
                "This is the claim being checked, not independent evidence."
            ),
        },
    ],
}
