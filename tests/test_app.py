import pytest
from fastapi.testclient import TestClient
import app as app_module
@pytest.fixture
def client():
    app_module.shop = app_module.Shop({"A": 5})
    return TestClient(app_module.app)
def reserve(client, id, sku="A", quantity=1):
    return client.post("/reservations", json={"id": id, "sku": sku, "quantity": quantity})
def test_success(client):
    response = reserve(client, "r1", quantity=5)
    assert response.status_code == 201
    assert response.json() == {"id": "r1"}
    assert client.get("/state").json() == {"available": {"A": 0}, "active_ids": ["r1"]}
    response = client.delete("/reservations/r1")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/state").json() == {"available": {"A": 5}, "active_ids": []}
@pytest.mark.parametrize(
    "id, sku, quantity, status, code",
    [
        ("r1", "A", 1, 409, "duplicate_id"),
        ("r2", "B", 1, 404, "unknown_sku"),
        ("r2", "A", 0, 422, "invalid_quantity"),
        ("r2", "A", 10, 409, "insufficient_stock"),
    ],
)
def test_reserve_errors(client, id, sku, quantity, status, code):
    reserve(client, "r1")
    before = client.get("/state").json()
    response = reserve(client, id, sku, quantity)
    assert response.status_code == status
    assert response.json() == {"detail": code}
    assert client.get("/state").json() == before
def test_not_active(client):
    response = client.delete("/reservations/r1")
    assert response.status_code == 404
    assert response.json() == {"detail": "not_active"}
    assert client.get("/state").json() == {"available": {"A": 5}, "active_ids": []}
def test_missing_field(client):
    response = client.post("/reservations", json={"id": "r1", "sku": "A"})
    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "missing"
def test_scenario(client):
    assert reserve(client, "r1", quantity=5).status_code == 201
    response = reserve(client, "r2")
    assert response.status_code == 409
    assert response.json() == {"detail": "insufficient_stock"}
    assert client.get("/state").json() == {"available": {"A": 0}, "active_ids": ["r1"]}
    assert client.delete("/reservations/r1").status_code == 204
    assert reserve(client, "r2").status_code == 201
    assert client.get("/state").json() == {"available": {"A": 4}, "active_ids": ["r2"]}
def test_reuse_id(client):
    assert reserve(client, "r1").status_code == 201
    assert client.delete("/reservations/r1").status_code == 204
    assert reserve(client, "r1").status_code == 409
