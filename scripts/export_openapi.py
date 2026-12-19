"""
Exports the FastAPI OpenAPI 3.x specification for the F-096 AI Service
to docs/openapi.json for Node.js Gateway and Frontend contract synchronization.

Usage (from repository root):
    python scripts/export_openapi.py
"""

import json
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
AI_SERVICE_DIR = BASE_DIR / "ai-service"
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
if str(AI_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_SERVICE_DIR))

from app.main import app  # noqa: E402

OUTPUT_PATH = BASE_DIR / "docs" / "openapi.json"


def export_openapi(output_path: Path = OUTPUT_PATH) -> Path:
    schema = app.openapi()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
    return output_path


if __name__ == "__main__":
    written = export_openapi()
    print(f"OpenAPI schema exported to {written} ({len(app.openapi().get('paths', {}))} paths)")
