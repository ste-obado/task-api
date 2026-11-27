from fastapi.testclient import TestClient
from tasksbackend.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200


def test_docs():
    response = client.get("/docs")

    assert response.status_code == 200


def test_invalid_endpoint():
    response = client.get("/something-that-does-not-exist")

    assert response.status_code == 404