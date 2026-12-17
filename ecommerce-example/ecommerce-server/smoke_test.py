"""靶场服务端冒烟测试：注册→登录→购物车→下单→Mock支付(成功/失败/超时)
可重复执行（用户名带时间戳）"""
import json
import time
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8001"
USER = f"smoke_{int(time.time())}"


def call(method, path, body=None, token=None, timeout=30):
    req = urllib.request.Request(BASE + path, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    data = json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req, data=data, timeout=timeout) as resp:
            raw = resp.read()
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, {"_raw": raw.decode(errors="replace")}
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, {"_raw": raw.decode(errors="replace")}


results = []


def check(name, cond, extra=""):
    results.append((name, "PASS" if cond else "FAIL", extra))
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {extra}")


# 1. 注册（重复用户名应 400）
s, r = call("POST", "/api/auth/register", {"username": USER, "password": "pass123", "nickname": "冒烟测试员"})
check("注册", s == 200, f"status={s}")
s2, _ = call("POST", "/api/auth/register", {"username": USER, "password": "pass123"})
check("重复注册返回400", s2 == 400, f"status={s2}")

# 2. 登录 + 错误密码
s, r = call("POST", "/api/auth/login", {"username": USER, "password": "pass123"})
token = r.get("access_token", "")
check("登录", s == 200 and token, f"status={s}")
s3, _ = call("POST", "/api/auth/login", {"username": USER, "password": "wrong!"})
check("错误密码返回400", s3 == 400, f"status={s3}")

# 3. 未登录访问购物车 → 401
s4, _ = call("GET", "/api/cart")
check("未登录访问购物车返回401", s4 == 401, f"status={s4}")

# 4. 商品
s, r = call("GET", "/api/products")
check("商品列表8条", s == 200 and len(r) == 8, f"n={len(r) if isinstance(r, list) else r}")
s, r = call("GET", "/api/products/1")
check("商品详情", s == 200 and r["id"] == 1)
s5, _ = call("GET", "/api/products/999")
check("不存在商品返回404", s5 == 404, f"status={s5}")

# 5. 购物车增改删
s, r = call("POST", "/api/cart", {"product_id": 1, "quantity": 2}, token)
check("加购", s == 200 and r["items"][0]["quantity"] == 2, f"total={r.get('total_amount')}")
item_id = r["items"][0]["id"]
s, r = call("PUT", f"/api/cart/{item_id}", {"quantity": 3}, token)
check("改数量", s == 200 and r["items"][0]["quantity"] == 3)
s, r = call("POST", "/api/cart", {"product_id": 2, "quantity": 1}, token)
check("再加一种商品", s == 200 and len(r["items"]) == 2, f"total={r.get('total_amount')}")
s, r = call("DELETE", f"/api/cart/{item_id}", None, token)
check("删除条目", s == 200 and len(r["items"]) == 1)

# 6. 下单
s, r = call("POST", "/api/orders", None, token)
order_id = r.get("id")
check("创建订单", s == 200 and r["status"] == "UNPAID", f"order={order_id}, total={r.get('total_amount')}")
s, r = call("GET", f"/api/orders/{order_id}", None, token)
check("查询订单详情", s == 200 and len(r["items"]) == 1)
s, r = call("POST", "/api/orders", None, token)
check("空购物车下单返回400", s == 400, f"status={s}")

# 7. Mock 支付：固定成功 / 固定失败 / 固定超时 / 重复支付
s, r = call("POST", "/api/payment/pay", {"order_id": order_id, "mock_result": "success"}, token)
check("支付成功", s == 200 and r["status"] == "success", f"order={order_id}")
s, r = call("POST", "/api/payment/pay", {"order_id": order_id}, token)
check("重复支付返回400", s == 400, f"status={s}")

# 再下两单用于失败/超时
call("POST", "/api/cart", {"product_id": 3, "quantity": 1}, token)
_, r = call("POST", "/api/orders", None, token)
oid2 = r["id"]
s, r = call("POST", "/api/payment/pay", {"order_id": oid2, "mock_result": "fail"}, token)
check("支付失败(固定)", s == 200 and r["status"] == "failed", f"reason={r.get('reason')}")

call("POST", "/api/cart", {"product_id": 4, "quantity": 1}, token)
_, r = call("POST", "/api/orders", None, token)
oid3 = r["id"]
s, r = call("POST", "/api/payment/pay", {"order_id": oid3, "mock_result": "timeout"}, token, timeout=15)
check("支付超时(固定,5秒后408)", s == 408, f"status={s}")

# 8. 随机支付 10 次验证分布非固定
import random
sResp = {"success": 0, "failed": 0, "timeout": 0}
prev_orders = []
for _ in range(6):
    call("POST", "/api/cart", {"product_id": 5, "quantity": 1}, token)
    _, r = call("POST", "/api/orders", None, token)
    prev_orders.append(r["id"])
for oid in prev_orders:
    s, r = call("POST", "/api/payment/pay", {"order_id": oid}, token, timeout=15)
    sResp[r.get("status", "timeout")] += 1
check("随机支付产生多种结果", sum(1 for v in sResp.values() if v > 0) >= 2, f"分布={sResp}")

print("\n===== 冒烟测试汇总 =====")
passed = sum(1 for _, s, _ in results if s == "PASS")
print(f"共 {len(results)} 项，通过 {passed}，失败 {len(results) - passed}")
