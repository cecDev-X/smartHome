from fastapi.testclient import TestClient

from app.main import app
from app.repositories.device_repository import DeviceRepository


client = TestClient(app)


def test_devices_endpoints(db_session):
    response = client.get("/api/devices")
    assert response.status_code == 200
    assert len(response.json()) == 4

    device = client.get("/api/devices/luz_sala")
    assert device.status_code == 200
    assert device.json()["state_label"] == "APAGADA"

    missing = client.get("/api/devices/no_existe")
    assert missing.status_code == 404


def test_execute_returns_ast_ir_results_and_confirmed_devices(db_session):
    response = client.post(
        "/api/execute",
        json={"source": "ENCENDER luz_sala\nCONSULTAR luz_sala"},
    )
    body = response.json()

    assert response.status_code == 200
    assert body["ok"] is True
    assert body["ast"]["type"] == "Program"
    assert [item["operation"] for item in body["ir"]] == ["SET_STATE", "GET_STATE", "HALT"]
    assert body["results"][1]["new_state"] == "ENCENDIDA"
    light = next(device for device in body["devices"] if device["identifier"] == "luz_sala")
    assert light["current_state"] == "ON"


def test_semantic_error_is_http_200_and_atomic(db_session):
    response = client.post(
        "/api/execute",
        json={
            "source": "ENCENDER luz_sala\nACTIVAR alarma1\nENCENDER dispositivo99"
        },
    )
    body = response.json()

    assert response.status_code == 200
    assert body["ok"] is False
    assert body["ir"] == []
    assert body["results"] == []
    assert body["errors"][0]["category"] == "semantic"
    assert body["errors"][0]["code"] == "UNKNOWN_DEVICE"
    repository = DeviceRepository(db_session)
    db_session.expire_all()
    assert repository.get_by_identifier("luz_sala").current_state == "OFF"
    assert repository.get_by_identifier("alarma1").current_state == "INACTIVE"


def test_compile_error_does_not_modify_state(db_session):
    response = client.post("/api/execute", json={"source": "ENCENDER luz_sala\nENCENDER luz@"})
    assert response.status_code == 200
    assert response.json()["ok"] is False

    db_session.expire_all()
    assert DeviceRepository(db_session).get_by_identifier("luz_sala").current_state == "OFF"


def test_notify_executes_and_persists_notification(db_session):
    response = client.post(
        "/api/execute",
        json={"source": 'ENCENDER luz_sala\nNOTIFICAR "Hola"'},
    )
    body = response.json()
    assert response.status_code == 200
    assert body["ok"] is True
    assert body["results"][1]["command"] == "NOTIFICAR"
    db_session.expire_all()
    assert DeviceRepository(db_session).get_by_identifier("luz_sala").current_state == "ON"
