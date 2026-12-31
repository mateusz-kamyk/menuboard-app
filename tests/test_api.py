import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        with db.connect() as connection:
            connection.execute("TRUNCATE menu_items RESTART IDENTITY")
        yield test_client


def test_health_reports_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_menu_is_empty_at_start(client):
    response = client.get("/api/menu")

    assert response.status_code == 200
    assert response.json() == []


def test_added_item_is_listed(client):
    response = client.post("/api/menu", json={"name": "Tomato soup", "price": "12.50"})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "name": "Tomato soup", "price": "12.50"}
    assert client.get("/api/menu").json() == [response.json()]


def test_added_item_is_shown_on_the_page(client):
    client.post("/api/menu", json={"name": "Pierogi", "price": "24.00"})

    page = client.get("/")

    assert page.status_code == 200
    assert "Pierogi" in page.text
    assert "24.00 PLN" in page.text


def test_deleted_item_disappears(client):
    item = client.post("/api/menu", json={"name": "Salad", "price": "18.00"}).json()

    response = client.delete(f"/api/menu/{item['id']}")

    assert response.status_code == 204
    assert client.get("/api/menu").json() == []


def test_deleting_unknown_item_returns_404(client):
    response = client.delete("/api/menu/999")

    assert response.status_code == 404


@pytest.mark.parametrize(
    "item",
    [
        {"name": "", "price": "10.00"},
        {"name": "Free lunch", "price": "0"},
        {"name": "Negative", "price": "-5.00"},
        {"name": "Too precise", "price": "9.999"},
    ],
)
def test_invalid_item_is_rejected(client, item):
    response = client.post("/api/menu", json=item)

    assert response.status_code == 422
