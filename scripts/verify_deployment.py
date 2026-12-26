"""
Deployment Smoke Verification Script for F-096 Stack.
Author: Saloni Jain (Data, Testing & Deployment Lead)
Project: AI-Based Tech-Stack Recommendation with ERP Integration (SKIT-IOT-2023-2027-096)

Supports two verification modes:
  1. --mode=inprocess (default): Boots FastAPI app with lifespan warm-up via TestClient
     and validates /health, /api/v1/model-info, /api/v1/tech-stacks, /api/v1/recommend?explain=true,
     /api/v1/explain, and /api/v1/resume/extract without binding external ports.
  2. --mode=live: Probes running Docker/local HTTP endpoints (--ai-url, --backend-url, --frontend-url).
"""

import argparse
import sys
from pathlib import Path
from typing import List

PROJECT_ROOT = Path(__file__).resolve().parent.parent
AI_SERVICE_DIR = PROJECT_ROOT / "ai-service"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(AI_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_SERVICE_DIR))


SAMPLE_PROFILE = {
    "student_id": "SMOKE-2023-096",
    "cgpa": 8.7,
    "academic_scores": {
        "web_technologies": 82.0,
        "dbms": 85.0,
        "dsa": 88.0,
        "iot_embedded": 70.0,
        "ml_math": 79.0,
        "cloud_computing": 91.0,
        "operating_systems": 84.0,
    },
    "interests": ["cloud_devops", "web_development"],
    "skills": [
        {"name": "docker", "level": "advanced"},
        {"name": "kubernetes", "level": "intermediate"},
        {"name": "linux", "level": "advanced"},
        {"name": "python", "level": "intermediate"},
        {"name": "aws", "level": "intermediate"},
    ],
    "projects_completed": 3,
    "certifications_count": 2,
    "top_k": 3,
}


def verify_inprocess() -> int:
    from fastapi.testclient import TestClient
    from app.main import app

    print("[SMOKE] Booting FastAPI ai-service with lifespan warm-up...")
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200, f"/health returned {health.status_code}"
        assert health.json().get("status") == "ok"
        print("[SMOKE] /health -> 200 OK")

        model_info = client.get("/api/v1/model-info")
        assert model_info.status_code == 200
        info_json = model_info.json()
        assert info_json.get("status") == "ready", f"Model not ready: {info_json}"
        assert info_json.get("num_features") == 48
        assert len(info_json.get("target_classes", [])) == 7
        print(f"[SMOKE] /api/v1/model-info -> ready ({info_json.get('model_version')})")

        stacks = client.get("/api/v1/tech-stacks")
        assert stacks.status_code == 200
        assert stacks.json().get("count") == 7
        print("[SMOKE] /api/v1/tech-stacks -> 7 stacks verified")

        rec = client.post("/api/v1/recommend?explain=true", json=SAMPLE_PROFILE)
        assert rec.status_code == 200, f"/api/v1/recommend returned {rec.status_code}: {rec.text}"
        rec_json = rec.json()
        primary = rec_json.get("primary_recommendation")
        assert primary and primary.get("stack_code")
        assert primary.get("explanation") is not None
        print(f"[SMOKE] /api/v1/recommend?explain=true -> {primary.get('stack_code')}")

        expl = client.post("/api/v1/explain", json={"profile": SAMPLE_PROFILE})
        assert expl.status_code == 200
        expl_json = expl.json()
        assert "baseConfidence" in expl_json and "summaryText" in expl_json
        print("[SMOKE] /api/v1/explain -> StackExplanation contract OK")

        resume_res = client.post(
            "/api/v1/resume/extract",
            data={"text": "Skills: Python, Docker, Kubernetes, AWS, Terraform. 2 projects."},
        )
        assert resume_res.status_code == 200, f"/api/v1/resume/extract returned {resume_res.status_code}"
        assert len(resume_res.json().get("extracted_skills", [])) >= 3
        print("[SMOKE] /api/v1/resume/extract -> competency extraction OK")

        global_imp = client.get("/api/v1/explain/global-importance?top_n=5")
        assert global_imp.status_code == 200, f"/api/v1/explain/global-importance returned {global_imp.status_code}"
        assert len(global_imp.json().get("global_feature_importance", [])) == 5
        print("[SMOKE] /api/v1/explain/global-importance -> top 5 global drivers OK")

        import io
        import json
        from docx import Document

        doc = Document()
        doc.add_paragraph("Skills: Python, Linux, AWS, Terraform. Built 3 cloud projects.")
        doc_buf = io.BytesIO()
        doc.save(doc_buf)
        from_resume = client.post(
            "/api/v1/recommend/from-resume?explain=true&top_k=3",
            files={
                "file": (
                    "smoke_resume.docx",
                    doc_buf.getvalue(),
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
            data={
                "manual_profile": json.dumps(
                    {
                        "cgpa": 9.0,
                        "interests": ["cloud_devops"],
                        "skills": [{"name": "docker", "level": "advanced", "source": "SELF_REPORTED"}],
                    }
                )
            },
        )
        assert from_resume.status_code == 200, f"/api/v1/recommend/from-resume returned {from_resume.status_code}"
        assert from_resume.json().get("primary_recommendation", {}).get("explanation") is not None
        print("[SMOKE] /api/v1/recommend/from-resume?explain=true -> DOCX + SHAP OK")

    print("[SMOKE] All in-process deployment smoke checks PASSED.")
    return 0


def verify_live(ai_url: str, backend_url: str, frontend_url: str) -> int:
    import httpx

    failures: List[str] = []
    with httpx.Client(timeout=5.0) as client:
        checks = [
            ("AI Service /health", f"{ai_url.rstrip('/')}/health", 200),
            ("AI Service /api/v1/model-info", f"{ai_url.rstrip('/')}/api/v1/model-info", 200),
            ("Backend /api/health", f"{backend_url.rstrip('/')}/api/health", 200),
            ("Frontend /nginx-health", f"{frontend_url.rstrip('/')}/nginx-health", 200),
        ]
        for label, url, expected_status in checks:
            try:
                resp = client.get(url)
                if resp.status_code != expected_status:
                    failures.append(f"{label} ({url}) returned HTTP {resp.status_code}")
                else:
                    print(f"[LIVE] {label} -> HTTP {resp.status_code} OK")
            except Exception as exc:
                failures.append(f"{label} ({url}) unreachable: {exc}")

    if failures:
        for msg in failures:
            print(f"[FAIL] {msg}", file=sys.stderr)
        return 1

    print("[LIVE] All live deployment endpoints are healthy.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="F-096 Deployment Smoke Verification")
    parser.add_argument(
        "--mode",
        choices=["inprocess", "live"],
        default="inprocess",
        help="Verification mode: inprocess (default) or live HTTP probe",
    )
    parser.add_argument("--ai-url", default="http://127.0.0.1:8000")
    parser.add_argument("--backend-url", default="http://127.0.0.1:5000")
    parser.add_argument("--frontend-url", default="http://127.0.0.1:3000")
    args = parser.parse_args()

    if args.mode == "live":
        return verify_live(args.ai_url, args.backend_url, args.frontend_url)
    return verify_inprocess()


if __name__ == "__main__":
    sys.exit(main())
