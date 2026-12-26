"""Development API boundary for ESG360 Online Studio.

This scaffold stores only local development data. It is not production-ready:
authentication, private object storage, malware scanning, retention and the
official EFRAG conversion worker must be configured before customer use.
"""

from __future__ import annotations

import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from flask import Flask, jsonify, request
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024


@app.before_request
def block_customer_data():
    # Only the Flask test client may use this unfinished storage boundary.
    if request.path.startswith("/api/projects") and not app.testing:
        return jsonify({"error": "project_api_not_enabled"}), 503
    return None

DATA_ROOT = Path(os.environ.get("ESG360_DATA_ROOT", "./.data")).resolve()
PROJECTS_ROOT = DATA_ROOT / "projects"
ALLOWED_EVIDENCE_EXTENSIONS = {"pdf", "docx", "xlsx", "xls", "png", "jpg", "jpeg"}
ALLOWED_STANDARDS = {"VS", "VSME"}


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _project_path(project_id: str) -> Path:
    if not re.fullmatch(r"[a-f0-9-]{36}", project_id):
        raise ValueError("Invalid project id")
    return PROJECTS_ROOT / project_id / "project.json"


def _read_project(project_id: str) -> dict:
    path = _project_path(project_id)
    if not path.exists():
        raise FileNotFoundError(project_id)
    return json.loads(path.read_text(encoding="utf-8"))


def _write_project(project: dict) -> None:
    path = _project_path(project["id"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(project, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "payload_too_large"}), 413


@app.get("/api/health")
def health():
    return jsonify(
        {
            "service": "esg360-efrag-online-studio",
            "status": "scaffold",
            "production": False,
            "conversion_enabled": False,
            "projects_enabled": False,
            "storage": "local-development-only",
        }
    )


@app.post("/api/projects")
def create_project():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "json_object_required"}), 400
    company_name = str(body.get("company_name", "")).strip()
    standard = str(body.get("standard", "VS")).strip().upper()
    reporting_period = str(body.get("reporting_period", "")).strip()

    if not company_name:
        return jsonify({"error": "company_name_required"}), 400
    if standard not in ALLOWED_STANDARDS:
        return jsonify({"error": "unsupported_standard"}), 400
    if not re.fullmatch(r"\d{4}", reporting_period):
        return jsonify({"error": "reporting_period_must_be_year"}), 400

    project = {
        "id": str(uuid4()),
        "company_name": company_name[:200],
        "standard": standard,
        "reporting_period": reporting_period,
        "created_at": _utc_now(),
        "updated_at": _utc_now(),
        "status": "draft",
        "disclosures": {},
        "evidence": [],
    }
    _write_project(project)
    return jsonify(project), 201


@app.get("/api/projects/<project_id>")
def get_project(project_id: str):
    try:
        return jsonify(_read_project(project_id))
    except (ValueError, FileNotFoundError):
        return jsonify({"error": "project_not_found"}), 404


@app.post("/api/projects/<project_id>/disclosures")
def save_disclosures(project_id: str):
    try:
        project = _read_project(project_id)
    except (ValueError, FileNotFoundError):
        return jsonify({"error": "project_not_found"}), 404

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "json_object_required"}), 400

    project["disclosures"] = body
    project["updated_at"] = _utc_now()
    _write_project(project)
    return jsonify({"project_id": project_id, "status": "saved"})


@app.post("/api/projects/<project_id>/evidence")
def upload_evidence(project_id: str):
    try:
        project = _read_project(project_id)
    except (ValueError, FileNotFoundError):
        return jsonify({"error": "project_not_found"}), 404

    upload = request.files.get("file")
    if upload is None or not upload.filename:
        return jsonify({"error": "file_required"}), 400

    filename = secure_filename(upload.filename)
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if not filename or extension not in ALLOWED_EVIDENCE_EXTENSIONS:
        return jsonify({"error": "unsupported_evidence_type"}), 400

    evidence_id = str(uuid4())
    evidence_dir = PROJECTS_ROOT / project_id / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{evidence_id}.{extension}"
    upload.save(evidence_dir / stored_name)

    item = {
        "id": evidence_id,
        "original_name": filename[:255],
        "stored_name": stored_name,
        "uploaded_at": _utc_now(),
        "scan_status": "pending",
    }
    project["evidence"].append(item)
    project["updated_at"] = _utc_now()
    _write_project(project)
    return jsonify(item), 201


@app.post("/api/projects/<project_id>/convert")
def conversion_not_enabled(project_id: str):
    try:
        _read_project(project_id)
    except (ValueError, FileNotFoundError):
        return jsonify({"error": "project_not_found"}), 404
    return (
        jsonify(
            {
                "error": "conversion_not_enabled",
                "project_id": project_id,
                "message": "The EFRAG conversion worker is not deployed.",
            }
        ),
        503,
    )


if __name__ == "__main__":
    app.run()
