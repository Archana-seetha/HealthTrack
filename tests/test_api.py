import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
import database
import app as healthtrack_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for testing
    test_db = tmp_path / "test_healthtrack.db"

    monkeypatch.setattr(database, "DATABASE_NAME", str(test_db))

    database.create_table()

    healthtrack_app.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key"
    )

    with healthtrack_app.app.test_client() as test_client:
        yield test_client


def register_patient(client, name, email):
    return client.post("/register", data={
        "name": name,
        "email": email,
        "password": "Password123"
    })


def test_patient_registration(client):
    response = register_patient(
        client, "Archana", "archana@example.com"
    )

    assert response.status_code == 302


def test_add_symptom(client):
    register_patient(client, "Archana", "archana@example.com")

    response = client.post("/api/symptoms", json={
        "description": "Headache",
        "severity": 5
    })

    assert response.status_code == 201


def test_empty_description_rejected(client):
    register_patient(client, "Archana", "archana@example.com")

    response = client.post("/api/symptoms", json={
        "description": " ",
        "severity": 5
    })

    assert response.status_code == 400


@pytest.mark.parametrize("severity", [0, 11, -1, "5", True])
def test_invalid_severity_rejected(client, severity):
    register_patient(client, "Archana", "archana@example.com")

    response = client.post("/api/symptoms", json={
        "description": "Headache",
        "severity": severity
    })

    assert response.status_code == 400


def test_retrieve_symptoms(client):
    register_patient(client, "Archana", "archana@example.com")

    for i in range(5):
        response = client.post("/api/symptoms", json={
            "description": f"Symptom {i + 1}",
            "severity": 5
        })
        assert response.status_code == 201

    response = client.get("/api/symptoms")

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_logs"] == 5
    assert len(data["symptoms"]) == 5

    timestamps = [
        symptom["timestamp"] for symptom in data["symptoms"]
    ]

    assert timestamps == sorted(timestamps)
    assert len(set(timestamps)) == 5


def test_delete_symptom(client):
    register_patient(client, "Archana", "archana@example.com")

    client.post("/api/symptoms", json={
        "description": "Temporary headache",
        "severity": 4
    })

    logs = client.get("/api/symptoms").get_json()["symptoms"]
    symptom_id = logs[0]["id"]

    response = client.delete(f"/api/symptoms/{symptom_id}")

    assert response.status_code == 200

    remaining = client.get("/api/symptoms").get_json()

    assert remaining["total_logs"] == 0


def test_unauthenticated_access(client):
    response = client.get("/api/symptoms")

    assert response.status_code == 401


def test_patient_data_isolation(client):
    # Register Patient 1 and add a symptom
    register_patient(client, "Patient One", "one@example.com")

    client.post("/api/symptoms", json={
        "description": "Patient One headache",
        "severity": 5
    })

    logs = client.get("/api/symptoms").get_json()["symptoms"]
    symptom_id = logs[0]["id"]

    # Create a separate client for Patient 2
    second_client = healthtrack_app.app.test_client()

    register_patient(
        second_client, "Patient Two", "two@example.com"
    )

    # Patient 2 should not see Patient 1's records
    response = second_client.get("/api/symptoms")

    assert response.status_code == 200
    assert response.get_json()["total_logs"] == 0

    # Patient 2 must not delete Patient 1's record
    response = second_client.delete(
        f"/api/symptoms/{symptom_id}"
    )

    assert response.status_code == 404
