# ContextCheck Architecture

## Flow
Learner → Streamlit UI (app.py) → run_pipeline (core/engine.py)
→ source ranking → deterministic verifier → result and explanation

## 1. Presentation layer (Streamlit)
Five steps: Claim → Sources → Your Choice → Result → Takeaway
- Fictional post and four source cards
- Learner picks the most trusted source and a verdict
- Context Lens: post and strongest source side by side, numbers highlighted
- Verdict, strongest-source explanation, confidence and learning score

## 2. Data layer
`data/exercises.py` holds the fictional claim and sources.

## 3. Orchestration layer
`core/engine.py` controls the workflow, separate from the UI.

## 4. Retrieval layer
`core/retriever.py` ranks sources by relevance, provenance and reputation,
with optional local TF-IDF similarity.

## 5. Verification layer
`core/verifier.py` applies explicit evidence rules to decide the verdict.

## 6. Optional AI agents (off in this demo)
`ai_agents/workflow.py` defines Claim, Evidence, Context and Teacher agents.
They do not control the final verdict.

## 7. Persistence
SQLite for learner attempts.

## 8. Future path
Next.js/React, FastAPI, PostgreSQL with pgvector, web-source ingestion,
background workers.