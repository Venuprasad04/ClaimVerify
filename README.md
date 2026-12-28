# ContextCheck

An interactive media-literacy exercise. Learners compare a fictional social media post with short sources, give a verdict and see why one source is stronger.

## How it works

1. **Claim:** read a fictional post
2. **Sources:** explore short sources on the same topic
3. **Your choice:** pick the most trusted source and a verdict (Supported, Misleading or False)
4. **Result:** see the verdict, a score and **Context Lens**, which shows the post beside the strongest source with numbers highlighted
5. **Takeaway:** learn a repeatable fact-checking method

## Architecture

Streamlit UI (`app.py`) → pipeline (`core/engine.py`) → source ranking → rule-based verifier → result

AI agents (`ai_agents/workflow.py`) are optional and switched off in this demo.

## Run

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Folder structure

```text
app.py
requirements.txt
README.md
core/        engine, retriever, verifier
ai_agents/   optional AI agents
db/          SQLite storage
data/        fictional exercise
```

## Next steps

More exercises, real source ingestion, PDF evidence, learner accounts and analytics.
