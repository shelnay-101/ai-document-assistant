from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200

    assert response.json()["message"] == (
        "Welcome to AI Document Assistant"
    )


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_invalid_file():
    response = client.post(
        "/upload",
        files={
            "file": (
                "example.txt",
                b"Hello World",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400


def test_invalid_document_id():
    response = client.get(
        "/documents/invalid-id/text"
    )

    assert response.status_code == 422