def test_mock_payment_contract(auth_client):
    """Mock 支付三态：成功 / 失败返回 200，超时返回 504；校验响应结构。"""
    auth_client.post("/api/cart", json={"product_id": 6, "quantity": 1})
    order = auth_client.post("/api/orders").json()
    order_id = order["id"]

    resp = auth_client.post("/api/payments/mock", json={"order_id": order_id})

    if resp.status_code == 504:
        assert "超时" in resp.json().get("detail", "")
        return

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] in ("success", "failure")
    assert data["transaction_no"]
    assert data["order_id"] == order_id
