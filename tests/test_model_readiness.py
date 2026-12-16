import asyncio
import hashlib
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
AI_SERVICE_DIR = PROJECT_ROOT / "ai-service"
if str(AI_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_SERVICE_DIR))

from app import main as ai_main
from model.recommendation.predictor import TechStackPredictor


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


def test_artifact_files_without_owner_checksums_do_not_load(monkeypatch, tmp_path):
    artifact_paths = tuple(
        tmp_path / name
        for name in ("rf_tech_stack_model.joblib", "preprocessor.joblib", "model_metadata.json")
    )
    for path in artifact_paths:
        path.write_bytes(b"synthetic-untrusted-artifact")
    monkeypatch.setattr(ai_main, "REQUIRED_MODEL_ARTIFACTS", artifact_paths)
    for key in ai_main.MODEL_ARTIFACT_CHECKSUM_ENV:
        monkeypatch.delenv(key, raising=False)

    def unexpected_model_load():
        raise AssertionError("Missing or unapproved checksums must prevent deserialization")

    monkeypatch.setattr(ai_main.TechStackPredictor, "get_instance", unexpected_model_load)
    monkeypatch.setattr(ai_main.ShapExplainer, "get_instance", unexpected_model_load)

    with TestClient(ai_main.app) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "MODEL_NOT_READY"


@pytest.mark.parametrize("provided_checksum", [None, "0" * 64])
def test_missing_or_mismatched_artifact_checksum_prevents_loading(
    monkeypatch,
    tmp_path,
    provided_checksum,
):
    artifact_paths = tuple(
        tmp_path / name
        for name in ("rf_tech_stack_model.joblib", "preprocessor.joblib", "model_metadata.json")
    )
    for path in artifact_paths:
        path.write_bytes(b"synthetic-untrusted-artifact")
    monkeypatch.setattr(ai_main, "REQUIRED_MODEL_ARTIFACTS", artifact_paths)

    for key in ai_main.MODEL_ARTIFACT_CHECKSUM_ENV:
        if provided_checksum is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, provided_checksum)

    def unexpected_model_load():
        raise AssertionError("Mismatched checksums must prevent deserialization")

    monkeypatch.setattr(ai_main.TechStackPredictor, "get_instance", unexpected_model_load)
    monkeypatch.setattr(ai_main.ShapExplainer, "get_instance", unexpected_model_load)

    with TestClient(ai_main.app) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "MODEL_NOT_READY"


def test_owner_checksums_allow_model_initialization(monkeypatch, tmp_path):
    artifact_paths = tuple(
        tmp_path / name
        for name in ("rf_tech_stack_model.joblib", "preprocessor.joblib", "model_metadata.json")
    )
    for path in artifact_paths:
        path.write_bytes(b"synthetic-test-artifact")
    monkeypatch.setattr(ai_main, "REQUIRED_MODEL_ARTIFACTS", artifact_paths)
    for path, key in zip(artifact_paths, ai_main.MODEL_ARTIFACT_CHECKSUM_ENV):
        monkeypatch.setenv(key, hashlib.sha256(path.read_bytes()).hexdigest())

    monkeypatch.setattr(ai_main.TechStackPredictor, "get_instance", lambda: object())
    monkeypatch.setattr(ai_main.ShapExplainer, "get_instance", lambda: object())

    with TestClient(ai_main.app) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "service": "ai-service"}


def test_request_id_is_propagated_without_trusting_invalid_values():
    with TestClient(ai_main.app) as client:
        accepted = client.get("/health", headers={"x-request-id": "gateway-request-42"})
        replaced = client.get("/health", headers={"x-request-id": "invalid id"})

    assert accepted.headers["x-request-id"] == "gateway-request-42"
    assert replaced.headers["x-request-id"] != "invalid id"
    assert len(replaced.headers["x-request-id"]) == 36


def test_ai_cors_requires_exact_origins(monkeypatch):
    monkeypatch.delenv("AI_CORS_ORIGINS", raising=False)
    assert ai_main._configured_cors_origins() == []

    monkeypatch.setenv("AI_CORS_ORIGINS", "https://portal.example, http://localhost:5173/")
    assert ai_main._configured_cors_origins() == [
        "https://portal.example",
        "http://localhost:5173",
    ]

    monkeypatch.setenv("AI_CORS_ORIGINS", "https://portal.example/path")
    with pytest.raises(RuntimeError, match="exact HTTP\\(S\\) origins"):
        ai_main._configured_cors_origins()


def test_missing_model_artifact_does_not_trigger_training(tmp_path):
    with pytest.raises(FileNotFoundError, match="Trained model not found"):
        TechStackPredictor(model_dir=tmp_path)

    assert list(tmp_path.iterdir()) == []


def test_resume_endpoint_reads_at_most_one_byte_over_limit():
    class OversizedUpload:
        filename = "resume.pdf"

        def __init__(self):
            self.read_sizes = []

        async def read(self, size=-1):
            self.read_sizes.append(size)
            return b"x" * size

    upload = OversizedUpload()
    with pytest.raises(HTTPException) as error:
        asyncio.run(ai_main.parse_student_resume(upload))

    assert error.value.status_code == 413
    assert upload.read_sizes == [5 * 1024 * 1024 + 1]


def test_resume_endpoint_rejects_non_finite_manual_features(monkeypatch):
    monkeypatch.setattr(ai_main, "extract_text_from_file", lambda *_args: "A valid synthetic resume.")

    with TestClient(ai_main.app) as client:
        response = client.post(
            "/api/v1/resume/parse",
            files={"file": ("resume.pdf", b"synthetic-pdf", "application/pdf")},
            data={"manual_profile": '{"cgpa": NaN}'},
        )

    assert response.status_code == 400
    assert "student profile schema" in response.json()["detail"]
