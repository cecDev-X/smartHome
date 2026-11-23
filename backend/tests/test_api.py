from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "smarthome-backend",
        "version": "1.0.0",
    }


def test_parse_success_returns_real_tokens_and_ast():
    response = client.post("/api/parse", json={"source": "ENCENDER luz_sala"})
    body = response.json()

    assert response.status_code == 200
    assert body["ok"] is True
    assert body["errors"] == []
    assert body["tokens"] == [
        {"type": "ENCENDER", "value": "ENCENDER", "line": 1, "column": 1},
        {"type": "IDENTIFIER", "value": "luz_sala", "line": 1, "column": 10},
        {"type": "EOF", "value": "", "line": 1, "column": 18},
    ]
    assert body["ast"]["body"][0]["target"] == "luz_sala"


def test_lexical_error_uses_http_200_and_structured_contract():
    response = client.post("/api/parse", json={"source": "ENCENDER luz@"})
    body = response.json()

    assert response.status_code == 200
    assert body["ok"] is False
    assert body["ast"] is None
    assert body["errors"][0] == {
        "category": "lexical",
        "code": "UNKNOWN_CHARACTER",
        "message": "carácter '@' no reconocido.",
        "line": 1,
        "column": 13,
    }
    assert [token["value"] for token in body["tokens"]] == ["ENCENDER", "luz"]


def test_syntax_error_uses_http_200_and_structured_contract():
    response = client.post("/api/parse", json={"source": "ENCENDER"})
    body = response.json()

    assert response.status_code == 200
    assert body["ok"] is False
    assert body["ast"] is None
    assert body["errors"][0]["category"] == "syntax"
    assert body["errors"][0]["code"] == "EXPECTED_DEVICE_IDENTIFIER"
    assert body["errors"][0]["line"] == 1
    assert body["errors"][0]["column"] == 9


def test_malformed_http_request_is_422():
    response = client.post("/api/parse", json={"wrong": "field"})
    assert response.status_code == 422


def test_multiline_program_through_api():
    source = '\nLISTAR DISPOSITIVOS\n\nNOTIFICAR "Todo listo"\n'
    body = client.post("/api/parse", json={"source": source}).json()

    assert body["ok"] is True
    assert [node["type"] for node in body["ast"]["body"]] == ["ListDevices", "Notify"]


def test_cors_allows_vite_development_origin():
    response = client.options(
        "/api/parse",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
