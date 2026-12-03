import sys
from pathlib import Path

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
AI_SERVICE_DIR = PROJECT_ROOT / "ai-service"
if str(AI_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_SERVICE_DIR))

from app import main as ai_main


def test_missing_model_artifacts_never_trigger_training_or_report_ready(monkeypatch, tmp_path):
    monkeypatch.setattr(
        ai_main,
        "REQUIRED_MODEL_ARTIFACTS",
        (
            tmp_path / "rf_tech_stack_model.joblib",
            tmp_path / "preprocessor.joblib",
            tmp_path / "model_metadata.json",
        ),
    )

    def unexpected_model_load():
        raise AssertionError("Model loading must not run when required artifacts are missing")

    monkeypatch.setattr(ai_main.TechStackPredictor, "get_instance", unexpected_model_load)
    monkeypatch.setattr(ai_main.ShapExplainer, "get_instance", unexpected_model_load)

    with TestClient(ai_main.app) as client:
        assert client.get("/health").status_code == 200
        ready = client.get("/ready")
        model_info = client.get("/api/v1/model-info")
        recommendation = client.post("/api/v1/recommend", json={"student_id": "synthetic-test"})
        explanation = client.post("/api/v1/explain", json={})
        global_importance = client.get("/api/v1/explain/global-importance")

    assert ready.status_code == 503
    assert ready.json()["detail"]["code"] == "MODEL_NOT_READY"
    assert model_info.status_code == 503
    assert model_info.json()["detail"]["code"] == "MODEL_NOT_READY"
    assert recommendation.status_code == 503
    assert recommendation.json()["detail"]["code"] == "MODEL_NOT_READY"
    assert explanation.status_code == 503
    assert explanation.json()["detail"]["code"] == "MODEL_NOT_READY"
    assert global_importance.status_code == 503
    assert global_importance.json()["detail"]["code"] == "MODEL_NOT_READY"
