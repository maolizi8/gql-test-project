# ecommerce-server · 测试靶场服务端

FastAPI + SQLAlchemy + SQLite + JWT 示例服务端，仅供测试练习，不使用真实业务数据。

## 启动

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8000
```

- 首次启动自动建库并预置 9 个商品；SQLite 默认文件为项目目录下的 `ecommerce.db`，可用环境变量 `DATABASE_URL` 覆盖。
- 接口文档（Swagger）：http://127.0.0.1:8000/docs
- 端口口径：本地裸跑监听 8000；docker compose 容器内监听 8001，宿主映射 `127.0.0.1:8001`（Swagger：http://127.0.0.1:8001/docs）。
- 健康检查：`GET /api/health`

## 接口一览

| 模块 | 方法与路径 | 说明 |
| --- | --- | --- |
| 认证 | POST /api/auth/register | 注册：用户名 2–30、邮箱唯一、密码 6–64；邮箱重复返回 409 |
|  | POST /api/auth/login | 邮箱登录，返回 JWT |
|  | GET /api/auth/me | 当前用户信息（需 Bearer Token） |
| 商品 | GET /api/products | 分页列表 `{items,total,page,page_size}`，支持 `keyword` 检索 |
|  | GET /api/products/{id} | 商品详情，不存在返回 404 |
| 购物车 | GET /api/cart | 我的购物车（含合计） |
|  | POST /api/cart | 加入购物车 `{product_id, quantity}`，数量 1–99，库存不足 400 |
|  | PATCH /api/cart/{item_id} | 修改数量 |
|  | DELETE /api/cart/{item_id} | 删除条目 |
|  | DELETE /api/cart | 清空购物车 |
| 订单 | POST /api/orders | 空车返回 400；库存不足 400；下单后清空购物车。已知缺陷：未扣减库存 |
|  | GET /api/orders | 订单列表 |
|  | GET /api/orders/{id} | 订单详情，不存在返回 404 |
| 支付 | POST /api/payments/mock | Mock 支付，随机结果（见下） |

## Mock 支付

`POST /api/payments/mock`，body：`{"order_id": 1}`

- 随机结果：成功 60% / 失败 25% / 超时 15%。
- 超时：挂起 3 秒后返回 **HTTP 504**，订单仍为待支付，可测按钮 loading 与重试提示。
- 失败：返回余额不足或风控拦截提示。
- 该接口不提供固定结果入参，结果由后端随机给出。
