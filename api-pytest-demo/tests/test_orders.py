import pytest


def test_empty_cart_order_rejected(auth_client):
    resp = auth_client.post("/api/orders")
    assert resp.status_code == 400


def test_create_order_pending_and_clears_cart(auth_client):
    auth_client.post("/api/cart", json={"product_id": 6, "quantity": 2})

    resp = auth_client.post("/api/orders")
    assert resp.status_code == 201
    order = resp.json()
    assert order["status"] == "pending_payment"
    assert order["order_no"].startswith("EC")
    assert len(order["items"]) == 1

    cart = auth_client.get("/api/cart").json()
    assert cart["items"] == []


@pytest.mark.xfail(reason="靶场已知缺陷：创建订单后未扣减库存", strict=False)
def test_order_deducts_stock(auth_client, client):
    before = client.get("/api/products/6").json()["stock"]
    auth_client.post("/api/cart", json={"product_id": 6, "quantity": 1})
    auth_client.post("/api/orders")
    after = client.get("/api/products/6").json()["stock"]
    assert after == before - 1
