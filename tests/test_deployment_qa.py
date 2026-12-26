"""
Automated QA & Readiness Suite for Deployment Configuration, Containers & CI/CD
Author: Saloni Jain (Data, Testing & Deployment Lead)
Project: AI-Based Tech-Stack Recommendation with ERP Integration (SKIT-IOT-2023-2027-096)
Sprint: Sprint 4 / Week 12 Deliverable
"""

import json
import re
from pathlib import Path
from typing import Dict, Set

try:
    import pytest
except ImportError:
    pytest = None


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _parse_requirements(path: Path) -> Dict[str, str]:
    """Parses pinned requirement lines into a normalized {pkg_name: spec} dictionary."""
    entries: Dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("-r "):
            continue
        pkg = re.split(r"[=<>!~]", line, maxsplit=1)[0].strip().lower()
        entries[pkg] = line
    return entries


def _parse_env_keys(path: Path) -> Dict[str, str]:
    """Parses active key=value lines from an env example template."""
    env_map: Dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env_map[key.strip()] = value.strip()
    return env_map


class TestDeploymentQA:
    """
    Quality assurance checks verifying containerization, environment hygiene,
    service dependency parity, CI/CD pipelines, and runtime model artifacts.
    """

    def setup_method(self):
        self.setUp()

    def setUp(self):
        self.root = PROJECT_ROOT

    def test_ai_service_requirements_parity(self):
        """Ensures ai-service/requirements.txt stays synchronized with root runtime dependencies."""
        root_reqs = _parse_requirements(self.root / "requirements.txt")
        ai_reqs = _parse_requirements(self.root / "ai-service" / "requirements.txt")
        dev_reqs_text = (self.root / "requirements-dev.txt").read_text(encoding="utf-8")

        missing_in_ai: Set[str] = set(root_reqs.keys()) - set(ai_reqs.keys())
        assert not missing_in_ai, (
            f"ai-service/requirements.txt is missing runtime dependencies: {sorted(missing_in_ai)}"
        )

        for pkg, root_spec in root_reqs.items():
            assert ai_reqs[pkg] == root_spec, (
                f"Version mismatch for '{pkg}': root has '{root_spec}', ai-service has '{ai_reqs[pkg]}'"
            )

        assert "-r requirements.txt" in dev_reqs_text
        assert "pytest" in dev_reqs_text
        assert "reportlab" in dev_reqs_text

    def test_env_templates_and_secret_hygiene(self):
        """Verifies .env templates expose required keys without embedded secrets and .gitignore protects .env."""
        root_env = _parse_env_keys(self.root / ".env.example")
        backend_env = _parse_env_keys(self.root / "backend" / ".env.example")
        gitignore_text = (self.root / ".gitignore").read_text(encoding="utf-8")

        required_root_keys = {
            "PORT",
            "NODE_ENV",
            "MONGODB_URI",
            "AI_SERVICE_URL",
            "FRONTEND_PORT",
            "LLM_API_KEY",
            "LLM_MODEL_NAME",
            "LLM_BASE_URL",
            "AI_SERVICE_PORT",
            "AI_SERVICE_HOST",
            "AI_SERVICE_ENV",
        }
        missing_root = required_root_keys - set(root_env.keys())
        assert not missing_root, f".env.example missing keys: {sorted(missing_root)}"

        assert root_env["LLM_API_KEY"] == "", "LLM_API_KEY must remain blank in .env.example"
        assert {"PORT", "NODE_ENV", "MONGODB_URI"}.issubset(set(backend_env.keys()))
        assert ".env" in gitignore_text and "!.env.example" in gitignore_text

    def test_dockerfiles_and_nginx_directives(self):
        """Validates Dockerfiles, .dockerignore, and Nginx SPA/API proxy configuration."""
        dockerignore = self.root / ".dockerignore"
        assert dockerignore.exists(), ".dockerignore must exist at repository root"
        ignore_text = dockerignore.read_text(encoding="utf-8")
        for pattern in [".git", ".venv", "**/node_modules", ".env"]:
            assert pattern in ignore_text, f".dockerignore missing '{pattern}'"

        ai_df = (self.root / "ai-service" / "Dockerfile").read_text(encoding="utf-8")
        assert "FROM python:" in ai_df
        assert "EXPOSE 8000" in ai_df
        assert "HEALTHCHECK" in ai_df
        assert "USER appuser" in ai_df
        assert "uvicorn" in ai_df

        be_df = (self.root / "backend" / "Dockerfile").read_text(encoding="utf-8")
        assert "FROM node:" in be_df
        assert "EXPOSE 5000" in be_df
        assert "HEALTHCHECK" in be_df
        assert "USER node" in be_df
        assert "src/server.js" in be_df

        fe_df = (self.root / "frontend" / "Dockerfile").read_text(encoding="utf-8")
        assert "AS builder" in fe_df
        assert "FROM nginx:" in fe_df
        assert "EXPOSE 80" in fe_df
        assert "HEALTHCHECK" in fe_df

        nginx_conf = (self.root / "frontend" / "nginx.conf").read_text(encoding="utf-8")
        assert "client_max_body_size 6m;" in nginx_conf
        assert "X-Content-Type-Options" in nginx_conf
        assert "location = /nginx-health" in nginx_conf
        assert "location /api/" in nginx_conf
        assert "proxy_pass http://backend:5000/api/;" in nginx_conf
        assert "location /ai/" in nginx_conf
        assert "proxy_pass http://ai-service:8000/;" in nginx_conf
        assert "try_files $uri $uri/ /index.html;" in nginx_conf

    def test_docker_compose_topology_and_healthchecks(self):
        """Verifies multi-service orchestration, health dependencies, ports, and persistence."""
        compose_path = self.root / "docker-compose.yml"
        assert compose_path.exists(), "docker-compose.yml must exist at repository root"
        compose_text = compose_path.read_text(encoding="utf-8")

        for service in ["mongodb:", "ai-service:", "backend:", "frontend:"]:
            assert service in compose_text, f"docker-compose.yml missing service '{service}'"

        assert compose_text.count("healthcheck:") >= 4, "All 4 services must define healthcheck"
        assert "condition: service_healthy" in compose_text
        assert "mongodb_data:" in compose_text
        assert "f096-network:" in compose_text
        assert "27017:27017" in compose_text
        assert ":8000" in compose_text
        assert ":5000" in compose_text
        assert ":80" in compose_text

    def test_ci_workflow_and_runtime_artifacts(self):
        """Audits CI pipeline jobs and verifies ML/taxonomy runtime artifacts for deployment."""
        ci_path = self.root / ".github" / "workflows" / "ci.yml"
        assert ci_path.exists(), ".github/workflows/ci.yml must exist"
        ci_text = ci_path.read_text(encoding="utf-8")

        for expected in [
            "python-qa:",
            "backend-tests:",
            "frontend-check:",
            "docker-and-smoke:",
            "python tests/run_all_qa_tests.py",
            "pytest tests/",
            "npm test",
            "npm run lint",
            "npm run build",
            "docker compose config -q",
            "docker compose build",
            "python scripts/verify_deployment.py --mode=inprocess",
        ]:
            assert expected in ci_text, f"ci.yml missing '{expected}'"

        smoke_script = self.root / "scripts" / "verify_deployment.py"
        assert smoke_script.exists() and smoke_script.stat().st_size > 0

        fe_pkg = json.loads((self.root / "frontend" / "package.json").read_text(encoding="utf-8"))
        assert "test" in fe_pkg.get("scripts", {}), "frontend/package.json must define a test script"
        assert (self.root / "frontend" / "tests" / "skillMatchUtils.test.ts").exists()

        metadata_path = self.root / "model" / "saved_models" / "model_metadata.json"
        dataset_path = self.root / "model" / "data" / "student_tech_stack_dataset.csv"
        taxonomy_path = self.root / "model" / "resume" / "skills_taxonomy.json"

        assert metadata_path.exists() and metadata_path.stat().st_size > 0
        assert dataset_path.exists() and dataset_path.stat().st_size > 0
        assert taxonomy_path.exists() and taxonomy_path.stat().st_size > 0

        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        assert metadata.get("model_type") == "RandomForestClassifier"
        assert metadata.get("num_features") == 48
        assert len(metadata.get("target_classes", [])) == 7
