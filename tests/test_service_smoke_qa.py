"""
Automated QA Suite for Live FastAPI Service Startup, Lifespan & End-to-End Smoke Contracts
Author: Saloni Jain (Data, Testing & Deployment Lead)
Project: AI-Based Tech-Stack Recommendation with ERP Integration (SKIT-IOT-2023-2027-096)
Sprint: Sprint 4 / Week 13 Deliverable
"""

try:
    import pytest
except ImportError:
    pytest = None

from fastapi.testclient import TestClient
from app.main import app


SAMPLE_STUDENT_PAYLOAD = {
    "student_id": "QA-SMOKE-096",
    "cgpa": 8.6,
    "academic_scores": {
        "web_technologies": 84.0,
        "dbms": 82.0,
        "dsa": 88.0,
        "iot_embedded": 72.0,
        "ml_math": 80.0,
        "cloud_computing": 90.0,
        "operating_systems": 85.0,
    },
    "interests": ["cloud_devops", "web_development"],
    "skills": [
        {"name": "docker", "level": "advanced"},
        {"name": "kubernetes", "level": "intermediate"},
        {"name": "linux", "level": "advanced"},
        {"name": "python", "level": "intermediate"},
    ],
    "projects_completed": 3,
    "certifications_count": 2,
    "top_k": 3,
}


class TestServiceSmokeQA:
    """
    End-to-end service startup and cross-endpoint contract QA suite validating
    FastAPI lifespan warm-up, model readiness, SHAP explainability, and resume endpoints.
    """

    def setup_method(self):
        self.setUp()

    def setUp(self):
        self.payload = SAMPLE_STUDENT_PAYLOAD

    def test_lifespan_health_and_model_readiness(self):
        """Verifies FastAPI lifespan warms up predictor and reports 48-feature readiness."""
        with TestClient(app) as client:
            health = client.get("/health")
            assert health.status_code == 200
            assert health.json() == {"status": "ok", "service": "ai-service"}

            info = client.get("/api/v1/model-info")
            assert info.status_code == 200
            body = info.json()
            assert body["status"] == "ready"
            assert body["num_features"] == 48
            assert len(body["target_classes"]) == 7

    def test_tech_stack_catalog_completeness(self):
        """Ensures /api/v1/tech-stacks serves all 7 stacks with 3-phase roadmaps."""
        with TestClient(app) as client:
            resp = client.get("/api/v1/tech-stacks")
            assert resp.status_code == 200
            data = resp.json()
            assert data["count"] == 7
            assert len(data["stacks"]) == 7
            for stack in data["stacks"]:
                assert stack.get("stack_code")
                assert len(stack.get("roadmap", [])) == 3

    def test_recommend_with_shap_explanation_e2e(self):
        """Validates /api/v1/recommend?explain=true returns ranked stacks and SHAP attributions."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/recommend?explain=true", json=self.payload)
            assert resp.status_code == 200
            data = resp.json()
            primary = data.get("primary_recommendation")
            assert primary is not None
            assert primary["stack_code"]
            assert 0.0 <= primary["matchScore"] <= 100.0
            assert primary.get("explanation") is not None
            assert len(data.get("alternative_recommendations", [])) == 2

    def test_explain_endpoint_frontend_contract(self):
        """Validates /api/v1/explain matches the StackExplanation frontend contract."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/explain", json={"profile": self.payload})
            assert resp.status_code == 200
            data = resp.json()
            for key in [
                "recommendationId",
                "baseConfidence",
                "summaryText",
                "topPositiveFactors",
                "topNegativeFactors",
                "learningPrerequisites",
            ]:
                assert key in data, f"Missing key '{key}' in /api/v1/explain response"

    def test_resume_extract_and_unsupported_media_boundary(self):
        """Verifies /api/v1/resume/extract parses raw text and rejects unsupported file formats."""
        with TestClient(app) as client:
            ok_resp = client.post(
                "/api/v1/resume/extract",
                data={"text": "Built microservices using Python, Docker, Kubernetes, and AWS."},
            )
            assert ok_resp.status_code == 200
            extracted_names = {s["name"] for s in ok_resp.json().get("extracted_skills", [])}
            assert {"python", "docker", "kubernetes", "aws"}.issubset(extracted_names)

            bad_resp = client.post(
                "/api/v1/resume/extract",
                files={"file": ("malware.exe", b"MZ\x90\x00", "application/octet-stream")},
            )
            assert bad_resp.status_code == 415

    def test_recommend_from_resume_e2e_with_manual_override(self):
        """Validates end-to-end DOCX resume extraction + 'Manual Wins' merge + TreeSHAP recommendation."""
        import io
        import json
        from docx import Document

        doc = Document()
        doc.add_paragraph("Skills: Python, Linux, AWS, Terraform. Built 3 cloud projects.")
        buf = io.BytesIO()
        doc.save(buf)

        manual_override = {
            "cgpa": 9.1,
            "interests": ["cloud_devops"],
            "skills": [
                {"name": "docker", "level": "advanced", "source": "SELF_REPORTED"},
                {"name": "kubernetes", "level": "advanced", "source": "SELF_REPORTED"},
            ],
        }
        with TestClient(app) as client:
            resp = client.post(
                "/api/v1/recommend/from-resume?explain=true&top_k=3",
                files={
                    "file": (
                        "resume.docx",
                        buf.getvalue(),
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                },
                data={"manual_profile": json.dumps(manual_override)},
            )
            assert resp.status_code == 200, f"Unexpected {resp.status_code}: {resp.text}"
            data = resp.json()
            primary = data.get("primary_recommendation")
            assert primary is not None
            assert primary["stack_code"]
            assert primary.get("explanation") is not None
            assert len(data.get("alternative_recommendations", [])) == 2

    def test_global_shap_importance_endpoint(self):
        """Verifies /api/v1/explain/global-importance returns ranked non-negative global weights."""
        with TestClient(app) as client:
            resp = client.get("/api/v1/explain/global-importance?top_n=10")
            assert resp.status_code == 200
            data = resp.json()
            assert data["top_n"] == 10
            items = data.get("global_feature_importance", [])
            assert len(items) == 10
            importances = [
                item.get("mean_abs_shap", item.get("importance", 0.0)) for item in items
            ]
            assert all(val >= 0.0 for val in importances)
            assert importances == sorted(importances, reverse=True)
