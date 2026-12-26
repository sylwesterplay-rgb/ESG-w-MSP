"""Tests for the non-production API scaffold.

Run from the backend directory after installing requirements:
    pytest -q
"""

import importlib.util
import sys
from pathlib import Path

import pytest

APP_PATH = Path(__file__).with_name("app.py")
SPEC = importlib.util.spec_from_file_location("esg360_backend_app", APP_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(MODULE, "DATA_ROOT", tmp_path)
    monkeypatch.setattr(MODULE, "PROJECTS_ROOT", tmp_path / "projects")
    MODULE.app.config.update(TESTING=True)
    return MODULE.app.test_client()


def test_health_is_explicitly_non_production(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json["production"] is False
    assert response.json["conversion_enabled"] is False


def test_project_requires_four_digit_reporting_year(client):
    response = client.post(
        "/api/projects",
        json={"company_name": "Test Sp. z o.o.", "standard": "VS", "reporting_period": "26"},
    )
    assert response.status_code == 400
    assert response.json["error"] == "reporting_period_must_be_year"


def test_project_can_be_created_and_read(client):
    response = client.post(
        "/api/projects",
        json={"company_name": "Test Sp. z o.o.", "standard": "VS", "reporting_period": "2026"},
    )
    assert response.status_code == 201
    project_id = response.json["id"]

    readback = client.get(f"/api/projects/{project_id}")
    assert readback.status_code == 200
    assert readback.json["company_name"] == "Test Sp. z o.o."


def test_conversion_remains_fail_closed(client):
    response = client.post(
        "/api/projects",
        json={"company_name": "Test Sp. z o.o.", "standard": "VS", "reporting_period": "2026"},
    )
    project_id = response.json["id"]

    conversion = client.post(f"/api/projects/{project_id}/convert")
    assert conversion.status_code == 503
    assert conversion.json["error"] == "conversion_not_enabled"


def test_public_project_api_is_closed(tmp_path, monkeypatch):
    monkeypatch.setattr(MODULE, "PROJECTS_ROOT", tmp_path / "projects")
    monkeypatch.setitem(MODULE.app.config, "TESTING", False)
    response = MODULE.app.test_client().post("/api/projects", json={"company_name": "Test", "standard": "VS", "reporting_period": "2026"})
    assert response.status_code == 503
    assert not (tmp_path / "projects").exists()
