"""
Sprint 5 Handover Readiness & Gateway Contract Verification Tests.
Validates:
- CORS headers and preflight behavior
- Global request-size limit enforcement (6 MB max body -> 413)
- Consistent error response format across 4xx error cases
- /health and /api/v1/model/info (model version, feature count, stack list)
- Exported docs/openapi.json synchronization with live FastAPI app
"""

import json
from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
BASE_DIR = Path(__file__).resolve().parent.parent


def test_cors_headers_on_preflight_and_get():
    preflight = client.options(
        "/api/v1/model/info",
        headers={
            "Origin": "http://localhost:5000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Content-Type,Authorization",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == "*"

    resp = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == "*"


def test_request_size_limit_middleware_returns_413():
    oversized_json = '{"dummy":"' + ("x" * (6 * 1024 * 1024 + 512)) + '"}'
    resp = client.post(
        "/api/v1/recommend",
        content=oversized_json,
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 413
    data = resp.json()
    assert "detail" in data
    assert data["error"]["code"] == "FILE_TOO_LARGE"
    assert data["error"]["status"] == 413


def test_consistent_error_format_across_422_and_415():
    # 422 Pydantic validation error
    bad_rec = client.post("/api/v1/recommend", json={"semester": 99})
    assert bad_rec.status_code == 422
    body_422 = bad_rec.json()
    assert "detail" in body_422
    assert body_422["error"]["code"] == "VALIDATION_ERROR"
    assert body_422["error"]["status"] == 422

    # 415 Unsupported media type on resume extract
    bad_file = client.post(
        "/api/v1/resume/extract",
        files={"file": ("script.sh", b"#!/bin/sh", "text/x-sh")},
    )
    assert bad_file.status_code == 415
    body_415 = bad_file.json()
    assert "detail" in body_415
    assert body_415["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"
    assert body_415["error"]["status"] == 415


def test_gateway_health_and_model_info_endpoints():
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "service": "ai-service"}

    info = client.get("/api/v1/model/info")
    assert info.status_code == 200
    data = info.json()
    assert data["status"] == "ready"
    assert data["model_version"]
    assert data["feature_count"] == 48
    assert isinstance(data["stack_list"], list)
    assert len(data["stack_list"]) == 7
    stack_codes = {item["stack_code"] for item in data["stack_list"]}
    assert {
        "MERN_FULL_STACK",
        "AI_ML_ENGINEERING",
        "IOT_EMBEDDED_SYSTEMS",
        "CLOUD_DEVOPS",
        "MOBILE_APP_DEV",
        "DATA_ANALYTICS",
        "CYBERSECURITY",
    } == stack_codes


def test_exported_openapi_json_is_current():
    openapi_file = BASE_DIR / "docs" / "openapi.json"
    assert openapi_file.exists(), "docs/openapi.json is missing; run scripts/export_openapi.py"
    exported = json.loads(openapi_file.read_text(encoding="utf-8"))
    live = app.openapi()
    assert exported["info"]["title"] == live["info"]["title"]
    assert set(exported["paths"].keys()) == set(live["paths"].keys())
    for required_path in (
        "/health",
        "/api/v1/model/info",
        "/api/v1/recommend",
        "/api/v1/explain",
        "/api/v1/resume/extract",
        "/api/v1/recommend/from-resume",
    ):
        assert required_path in exported["paths"]
