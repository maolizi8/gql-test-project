import pytest


@pytest.mark.smoke
def test_health_check(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.smoke
def test_product_list_pagination(client):
    resp = client.get("/api/products", params={"page": 1, "page_size": 8})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 9
    assert len(data["items"]) == 8
    assert data["page"] == 1
    assert data["page_size"] == 8


def test_product_detail_and_not_found(client):
    resp = client.get("/api/products/1")
    assert resp.status_code == 200
    product = resp.json()
    assert product["id"] == 1
    assert product["price_cents"] > 0
    assert product["stock"] >= 0

    missing = client.get("/api/products/9999")
    assert missing.status_code == 404


def test_product_search_by_keyword(client):
    resp = client.get("/api/products", params={"keyword": "耳机"})
    data = resp.json()
    assert data["total"] == 1
    assert "耳机" in data["items"][0]["name"]
