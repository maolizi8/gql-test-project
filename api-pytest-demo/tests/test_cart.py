def test_cart_requires_auth(client):
    resp = client.get("/api/cart")
    assert resp.status_code == 401


def test_add_to_cart_accumulates_quantity(auth_client):
    first = auth_client.post("/api/cart", json={"product_id": 6, "quantity": 2})
    assert first.status_code == 200
    cart = first.json()
    assert cart["total_quantity"] == 2
    assert cart["total_cents"] == 17800

    second = auth_client.post("/api/cart", json={"product_id": 6, "quantity": 1})
    cart = second.json()
    assert cart["total_quantity"] == 3
    assert cart["total_cents"] == 26700
    item = cart["items"][0]
    assert item["subtotal_cents"] == 26700


def test_update_and_remove_cart_item(auth_client):
    added = auth_client.post("/api/cart", json={"product_id": 6, "quantity": 2})
    assert added.status_code == 200
    item_id = added.json()["items"][0]["id"]

    updated = auth_client.patch(f"/api/cart/{item_id}", json={"quantity": 10})
    assert updated.status_code == 200
    assert updated.json()["total_cents"] == 89000

    removed = auth_client.delete(f"/api/cart/{item_id}")
    assert removed.status_code == 200
    assert removed.json()["items"] == []
