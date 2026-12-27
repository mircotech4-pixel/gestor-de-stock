from datetime import date, timedelta

import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite")})
    return app.test_client()


def add(client, **data):
    payload = {"name": "Producto", "quantity": 10, **data}
    return client.post("/api/products", json=payload)


def test_index_loads(client):
    assert client.get("/").status_code == 200


def test_create_and_list(client):
    res = add(client, name="Ibuprofeno", category="Medicamentos")
    assert res.status_code == 201
    assert res.get_json()["category"] == "Medicamentos"
    products = client.get("/api/products").get_json()
    assert [p["name"] for p in products] == ["Ibuprofeno"]


def test_validation_errors(client):
    res = client.post("/api/products", json={"name": "", "quantity": -1})
    assert res.status_code == 400
    errors = res.get_json()["errors"]
    assert "name" in errors and "quantity" in errors


def test_invalid_date(client):
    res = add(client, expiry_date="31/12/2027")
    assert res.status_code == 400


def test_status_rules(client):
    today = date.today()
    add(client, name="A vencido", expiry_date=(today - timedelta(days=1)).isoformat())
    add(client, name="B por vencer", expiry_date=(today + timedelta(days=10)).isoformat())
    add(client, name="C stock bajo", quantity=2, min_stock=5)
    add(client, name="D ok", quantity=50, expiry_date=(today + timedelta(days=200)).isoformat())
    statuses = {p["name"]: p["status"] for p in client.get("/api/products").get_json()}
    assert statuses == {
        "A vencido": "vencido",
        "B por vencer": "por_vencer",
        "C stock bajo": "stock_bajo",
        "D ok": "ok",
    }
    summary = client.get("/api/summary").get_json()
    assert summary["total"] == 4 and summary["vencido"] == 1


def test_filter_and_search(client):
    add(client, name="Alcohol en gel", category="Higiene", quantity=1)
    add(client, name="Vitamina C", category="Suplementos", quantity=30)
    assert len(client.get("/api/products?q=higiene").get_json()) == 1
    low = client.get("/api/products?status=stock_bajo").get_json()
    assert [p["name"] for p in low] == ["Alcohol en gel"]


def test_update_and_delete(client):
    pid = add(client).get_json()["id"]
    res = client.put(f"/api/products/{pid}", json={"quantity": 3})
    assert res.get_json()["quantity"] == 3
    assert client.delete(f"/api/products/{pid}").status_code == 204
    assert client.get(f"/api/products/{pid}").status_code == 404
