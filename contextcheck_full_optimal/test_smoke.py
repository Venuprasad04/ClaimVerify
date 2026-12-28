from core.engine import run_pipeline
from data.exercises import DEMO_EXERCISE

res = run_pipeline(
    DEMO_EXERCISE,
    learner_verdict="Misleading",
    learner_source_index=0,
    enable_ai=False,
)
assert res["final_verdict"] == "Misleading"
assert res["strongest_source_index"] == 0
assert res["learning_score"] == 100
assert 0 <= res["confidence"] <= 1
print("Full architecture smoke test passed.")
