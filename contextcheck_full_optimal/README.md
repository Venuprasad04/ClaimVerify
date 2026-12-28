# ContextCheck AI — Full Optimal Hackathon Architecture

## What this version is

This is the clean, modular version of the media-literacy fact-checking exercise.

It keeps the demo fast while separating:
- UI
- retrieval/RAG
- AI agents
- deterministic evidence verification
- SQLite attempt storage
- educational scoring

## Architecture

Student
  ↓
Streamlit UI
  ↓
Pipeline Orchestrator
  ├── Claim Agent
  ├── Local RAG / Retrieval Layer
  ├── Evidence Agent
  ├── Context Agent
  ├── Deterministic Evidence Verifier
  └── Teacher Agent
  ↓
SQLite Learning History

The OpenAI Agents SDK is optional. Without an API key, the app uses deterministic fallback explanations. With an API key, real AI agents are used for claim/evidence/context/teaching summaries, while the deterministic verifier remains the final authority on the verdict.

## Run on Windows without activating a virtual environment

Open the terminal in this exact folder and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If `python` is not recognized, try:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

## Optional AI mode

PowerShell:

```powershell
$env:OPENAI_API_KEY="YOUR_KEY"
$env:OPENAI_MODEL="YOUR_MODEL"
python -m streamlit run app.py
```

## Folder structure

```text
contextcheck_full_optimal/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── core/
│   ├── engine.py
│   ├── retriever.py
│   └── verifier.py
├── ai_agents/
│   └── workflow.py
├── db/
│   └── store.py
└── data/
    └── exercises.py
```

## Demo story

1. Learner sees a fictional social-media claim.
2. Learner reads several evidence snippets.
3. Learner chooses a verdict and strongest source.
4. Retrieval ranks evidence.
5. Claim/Evidence/Context AI agents analyze the content.
6. A deterministic verifier decides the evidence-based verdict.
7. Teacher Agent explains the reasoning.
8. Learner gets a score out of 100.

## Phase 2 upgrades

- More exercises loaded from a database
- Real source ingestion / web search connector
- Document upload and PDF evidence
- Embedding-based vector DB
- Admin dashboard
- Learner accounts
- Analytics
- Human reviewer approval
