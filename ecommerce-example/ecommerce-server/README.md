# ecommerce-server · 测试靶场服务端

AI 测试练手靶场的被测系统（FastAPI + SQLite）。仅用于测试练习，请勿使用真实业务数据。

## 启动

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8001
```

- 首次启动自动建库并预置 8 个商品（SQLite，文件为项目根目录的 `range.db`）
- 数据库已配置 `journal_mode=MEMORY`：不产生 journal 文件。若在本机安全软件报"disk I/O error"时可保持此配置；如需更高崩溃安全性，可改回 WAL 模式
- 接口文档（Swagger）：http://127.0.0.1:8001/docs
- 健康检查：GET http://127.0.0.1:8001/api/health
- 冒烟测试（可重复执行）：`.venv/bin/python smoke_test.py`（20 项断言，覆盖注册/登录/购物车/下单/支付三态）

## 接口一览

| 模块 | 方法与路径 | 说明 |
|---|---|---|
| 认证 | POST /api/auth/register | 注册（用户名 3-50，密码 6-64） |
| | POST /api/auth/login | 登录，返回 JWT |
| | GET /api/auth/me | 当前用户信息（需 Bearer Token） |
| 商品 | GET /api/products | 商品列表 |
| | GET /api/products/{id} | 商品详情 |
| 购物车 | GET /api/cart | 我的购物车（含合计） |
| | POST /api/cart | 加入购物车 {product_id, quantity} |
| | PUT /api/cart/{item_id} | 修改数量 {quantity} |
| | DELETE /api/cart/{item_id} | 删除条目 |
| 订单 | POST /api/orders | 从购物车下单（校验并扣库存、清空购物车） |
| | GET /api/orders | 订单列表 |
| | GET /api/orders/{id} | 订单详情 |
| 支付 | POST /api/payment/pay | Mock 支付（见下） |

## Mock 支付接口（测试重点）

`POST /api/payment/pay`，body：`{"order_id": 1, "mock_result": null}`

- `mock_result` 不传：随机结果 —— **success 60% / fail 30% / timeout 10%**
- `mock_result`: `"success"` / `"fail"` / `"timeout"` 强制指定，用于稳定复现测试用例
- timeout 行为：挂起 5 秒后返回 **HTTP 408**（测试前端超时/重试逻辑用）
- fail 行为：随机返回失败原因（余额不足/风控拦截/渠道繁忙/超限额）

## 给测试人的埋点提示

- 下单时若库存不足会返回 400「库存不足，下单失败」（可并发下单制造超卖场景）
- 商品有库存字段，可修改 `range.db` 或经购物车边界（99 上限）设计边界用例
- JWT 有效期 24 小时，过期返回 401（可测 token 过期续登场景）
- 注册有用户名唯一性、长度校验，可用于参数校验类用例
