"""Testes de observabilidade: endpoint /health, correlacao X-Request-ID e logs JSON."""
import io
import json
import logging

from app.core.logging_config import JsonFormatter
from app.db.database import get_db
from app.main import app


def test_root_endpoint_returns_api_info(client):
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["service"] == "CheckMate API"
    assert "version" in body
    assert "message" in body


def test_health_endpoint_returns_ok_when_db_healthy(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"
    assert "version" in body
    assert "uptime_seconds" in body


def test_health_endpoint_returns_503_when_db_unavailable(client):
    class BrokenSession:
        def execute(self, *_args, **_kwargs):
            raise RuntimeError("Simulated database outage")

    def override_broken_db():
        yield BrokenSession()

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_broken_db
    try:
        response = client.get("/health")
    finally:
        if previous_override is not None:
            app.dependency_overrides[get_db] = previous_override
        else:
            app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "degraded"
    assert body["database"] == "unreachable"


def test_http_response_contains_request_id_header(client):
    response = client.get("/health", headers={"X-Request-ID": "req-checkmate-001"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "req-checkmate-001"


def test_request_middleware_emits_structured_json_log(client):
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())

    app_logger = logging.getLogger("checkmate")
    app_logger.addHandler(handler)
    try:
        response = client.get("/health")
    finally:
        app_logger.removeHandler(handler)

    assert response.status_code == 200
    lines = [line for line in stream.getvalue().strip().splitlines() if line]
    assert lines
    record = json.loads(lines[-1])
    assert record["level"] == "INFO"
    assert record["method"] == "GET"
    assert record["path"] == "/health"
    assert record["status_code"] == 200
    assert "request_id" in record
    assert "duration_ms" in record
