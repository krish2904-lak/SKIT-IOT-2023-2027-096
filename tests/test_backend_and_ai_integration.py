"""
Comprehensive Backend & AI/ML Integration Test Suite for F-096.
Covers:
- SQLite relational database persistence, constraints, and health check
- JWT authentication (register, login, /me, unauthorized/conflict handling)
- Student profile, skill normalization, interests, and AI readiness/TF-IDF analysis
- College ERP mock adapter, course score mapping, and profile synchronization
- End-to-end authenticated recommendation + history lifecycle
- TF-IDF cosine similarity, matched/missing skill analysis, next_to_learn, and .txt resume upload
"""

import os
import pytest
from fastapi.testclient import TestClient

from app.db import check_db_health, init_db, set_database_path
from app.main import app
from model.preprocessing.preprocessor import StudentDataPreprocessor
from model.recommendation.analyzer import StackSimilarityScorer, analyze_stack_fit, analyze_student_profile
from model.resume.extractor import LLMExtractor


@pytest.fixture()
def isolated_client(tmp_path):
    """Provides a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_f096_backend.db"
    set_database_path(str(db_file))
    init_db()
    with TestClient(app) as c:
        yield c
    set_database_path(None)


def _register_and_auth(client: TestClient, email: str = "student1@skit.test", student_id: str = "STU-2023-096"):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "StrongPassword123",
            "full_name": "Test Student",
            "student_id": student_id,
            "branch": "CSE (IoT)",
            "semester": 6,
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    token = data["access_token"]
    return data, {"Authorization": f"Bearer {token}"}


def test_health_includes_database_and_erp_status(isolated_client):
    assert check_db_health() is True
    resp = isolated_client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "service": "ai-service"}

    details = isolated_client.get("/api/v1/health/details")
    assert details.status_code == 200
    body = details.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"
    assert body["erp_mode"] == "mock"


def test_auth_register_login_me_and_errors(isolated_client):
    reg_data, headers = _register_and_auth(isolated_client, "auth_user@skit.test", "SKIT/TEST/AUTH1")
    assert reg_data["token_type"] == "bearer"
    assert reg_data["user"]["email"] == "auth_user@skit.test"

    # Duplicate email/student_id rejected with 409
    dup = isolated_client.post(
        "/api/v1/auth/register",
        json={
            "email": "auth_user@skit.test",
            "password": "StrongPassword123",
            "full_name": "Duplicate",
            "student_id": "SKIT/TEST/AUTH1",
        },
    )
    assert dup.status_code == 409

    # Wrong password rejected with 401
    bad_login = isolated_client.post(
        "/api/v1/auth/login",
        json={"email": "auth_user@skit.test", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # Valid login succeeds
    good_login = isolated_client.post(
        "/api/v1/auth/login",
        json={"email": "auth_user@skit.test", "password": "StrongPassword123"},
    )
    assert good_login.status_code == 200
    assert "access_token" in good_login.json()

    # /me requires valid token
    unauth = isolated_client.get("/api/v1/auth/me")
    assert unauth.status_code == 401

    me = isolated_client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["student_id"] == "SKIT/TEST/AUTH1"


def test_profile_skills_interests_erp_sync_and_history_workflow(isolated_client):
    _, headers = _register_and_auth(isolated_client, "flow@skit.test", "STU-2023-096")

    # 1. Fetch initial profile
    prof_resp = isolated_client.get("/api/v1/profiles/me", headers=headers)
    assert prof_resp.status_code == 200
    assert prof_resp.json()["student_id"] == "STU-2023-096"

    # 2. Update profile metadata
    upd_resp = isolated_client.put(
        "/api/v1/profiles/me",
        headers=headers,
        json={"projects_completed": 4, "certifications_count": 2, "career_goal": "Cloud Architect"},
    )
    assert upd_resp.status_code == 200
    assert upd_resp.json()["projects_completed"] == 4
    assert upd_resp.json()["career_goal"] == "Cloud Architect"

    # 3. Update skills with colloquial aliases and expert level
    sk_resp = isolated_client.put(
        "/api/v1/profiles/me/skills",
        headers=headers,
        json={
            "skills": [
                {"name": "k8s", "level": "expert"},
                {"name": "node.js", "level": "advanced"},
                {"name": "py", "level": "intermediate"},
            ]
        },
    )
    assert sk_resp.status_code == 200
    canonical_names = {s["canonical_name"] for s in sk_resp.json()["skills"]}
    assert canonical_names == {"kubernetes", "nodejs", "python"}

    # 4. Update interests
    int_resp = isolated_client.put(
        "/api/v1/profiles/me/interests",
        headers=headers,
        json={"interests": [{"domain": "Cloud & DevOps", "priority": 1}]},
    )
    assert int_resp.status_code == 200
    assert int_resp.json()["interests"][0]["domain"] == "cloud_devops"

    # 5. Inspect mock ERP endpoint + sync ERP record
    erp_get = isolated_client.get("/api/v1/erp/students/STU-2023-096")
    assert erp_get.status_code == 200
    assert erp_get.json()["is_mock"] is True
    assert "MOCK_ERP_DATA" in erp_get.json()["disclaimer"]

    erp_sync = isolated_client.post("/api/v1/erp/sync", headers=headers, json={"external_student_id": "STU-2023-096"})
    assert erp_sync.status_code == 200
    assert erp_sync.json()["is_mock"] is True
    assert erp_sync.json()["academic_scores"]["web_technologies"] == 91.0

    # 6. Profile analysis (readiness + TF-IDF cosine similarity)
    analysis_resp = isolated_client.get("/api/v1/profiles/me/analysis", headers=headers)
    assert analysis_resp.status_code == 200
    analysis = analysis_resp.json()
    assert analysis["erp_synced"] is True
    assert analysis["active_skills_count"] == 3
    assert 0.0 <= analysis["profile_readiness_score"] <= 100.0
    assert "CLOUD_DEVOPS" in analysis["tfidf_stack_similarities"]

    # 7. Authenticated recommendation + history persistence
    rec_resp = isolated_client.post("/api/v1/recommend/me?explain=true&top_k=3", headers=headers)
    assert rec_resp.status_code == 200
    rec_data = rec_resp.json()
    history_id = rec_data.get("history_id")
    assert history_id is not None
    primary = rec_data["primary_recommendation"]
    assert "matched_skills" in primary
    assert "missing_skills" in primary
    assert "next_to_learn" in primary
    assert primary["similarity_score"] is not None
    assert primary["explanation"] is not None
    assert len(primary["explanation"]["learning_prerequisites"]) >= 1
    assert "explanation_note" in primary["explanation"]["top_features"][0]

    # 8. List, inspect, and delete recommendation history
    list_resp = isolated_client.get("/api/v1/recommendations/history", headers=headers)
    assert list_resp.status_code == 200
    assert list_resp.json()["count"] == 1
    assert list_resp.json()["history"][0]["id"] == history_id

    item_resp = isolated_client.get(f"/api/v1/recommendations/history/{history_id}", headers=headers)
    assert item_resp.status_code == 200
    assert item_resp.json()["primary_stack_code"] == primary["stack_code"]

    del_resp = isolated_client.delete(f"/api/v1/recommendations/history/{history_id}", headers=headers)
    assert del_resp.status_code == 200
    assert del_resp.json()["deleted"] is True

    after_del = isolated_client.get(f"/api/v1/recommendations/history/{history_id}", headers=headers)
    assert after_del.status_code == 404


def test_txt_resume_upload_bugfix_on_extract_and_recommend_from_resume(isolated_client):
    """Verifies .txt uploads work cleanly on /api/v1/resume/extract and /api/v1/recommend/from-resume."""
    txt_content = (
        b"Synthetic Candidate\n"
        b"CGPA: 8.6\n"
        b"Skills: Python, PyTorch, FastAPI, Docker\n"
        b"Projects: Neural Network Inference Engine\n"
        b"Interests: AI/ML\n"
    )
    resp_extract = isolated_client.post(
        "/api/v1/resume/extract",
        files={"file": ("resume.txt", txt_content, "text/plain")},
    )
    assert resp_extract.status_code == 200
    extracted_names = {s["name"] for s in resp_extract.json()["extracted_skills"]}
    assert {"python", "pytorch", "fastapi", "docker"}.issubset(extracted_names)

    resp_rec = isolated_client.post(
        "/api/v1/recommend/from-resume?explain=true",
        files={"file": ("resume.txt", txt_content, "text/plain")},
    )
    assert resp_rec.status_code == 200
    assert resp_rec.json()["primary_recommendation"]["stack_code"] == "AI_ML_ENGINEERING"


def test_expert_skill_level_and_resume_features_blending_and_tfidf():
    prep = StudentDataPreprocessor()
    vec = prep.transform_single({
        "skills": [{"name": "python", "level": "expert"}],
        "resume_features": {"skill_docker": 0.67},
    })
    fdict = dict(zip(prep.get_feature_names(), vec))
    assert fdict["skill_python"] == pytest.approx(1.0, abs=1e-4)
    assert fdict["skill_docker"] == pytest.approx(0.67, abs=1e-4)

    scorer = StackSimilarityScorer.get_instance()
    sims = scorer.compute_similarities({
        "skills": [{"name": "esp32", "level": "advanced"}, {"name": "mqtt", "level": "advanced"}],
        "interests": ["iot_embedded"],
    })
    assert max(sims, key=sims.get) == "IOT_EMBEDDED_SYSTEMS"

    fit = analyze_stack_fit({"skills": [{"name": "react", "level": "advanced"}]}, "MERN_FULL_STACK")
    assert "react" in fit["matched_skills"]
    assert "javascript" in fit["missing_skills"]
    assert len(fit["next_to_learn"]) >= 1

    profile_summary = analyze_student_profile({
        "cgpa": 8.5,
        "skills": [{"name": "python", "level": "advanced"}],
        "interests": ["ai_ml"],
    })
    assert profile_summary["active_skills_count"] == 1
    assert profile_summary["readiness_tier"] in ("Foundational", "Developing", "Production Ready")


def test_llm_extractor_gemini_defaults_and_fallback(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-gemini-key")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    monkeypatch.delenv("LLM_MODEL_NAME", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)

    ext = LLMExtractor()
    assert "generativelanguage.googleapis.com" in ext.base_url
    assert "gemini" in ext.model_name
