# ecommerce-demo · 电商测试靶场

前后端分离的示例商城，供功能用例设计、接口自动化、UI 自动化练习。仅用于练习，不含真实业务数据。

## 结构

| 子目录 | 角色 | 技术栈 |
| --- | --- | --- |
| `ecommerce-server/` | 被测服务端：认证、商品、购物车、订单、Mock 支付 | FastAPI + SQLAlchemy + SQLite + JWT |
| `ecommerce-web/` | 被测前端：登录注册、商品列表与详情、购物车、订单 | React 19 + TypeScript + AntD 6 + Vite |

## 启动

端口口径：容器方式后端走 **8001**，本地裸跑后端走 **8000**；前端两种方式都是 **5173**。

### 容器方式（与 Jenkins 环境一致）

在仓库根目录执行，前后端一起起：

```bash
docker compose up -d --build ecommerce-server ecommerce-web
```

- 前端：http://127.0.0.1:5173（nginx 托管静态构建，`/api` 反代后端）
- 后端：http://127.0.0.1:8001/docs
- 后端 Dockerfile：`ecommerce-server/Dockerfile`；前端多阶段构建：`ecommerce-web/Dockerfile` + `ecommerce-web/nginx.conf`

### 本地裸跑

后端（端口 8000，前端 `/api` 代理到 8000）：

```bash
cd ecommerce-server
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8000
```

前端（端口 5173）：

```bash
cd ecommerce-web
npm install
npm run dev
```

## 可测试点

- **认证**：注册邮箱唯一（重复返回 409），用户名 2–30、密码 6–64；邮箱登录，凭据错误返回 401；token 缺失或过期返回 401。
- **商品**：分页列表、商品详情、不存在商品返回 404；预置 9 条商品。
- **购物车**：加购累加、改数量（1–99）、删除条目、清空；库存不足返回 400；未登录访问返回 401。
- **订单**：空购物车下单返回 400；库存不足返回 400；下单后清空购物车，生成待支付订单，订单列表与详情可查。已知缺陷：下单后未扣减商品库存（见 `playwright-pytest-demo` 的 xfail 用例）。
- **Mock 支付**：随机成功 60% / 失败 25% / 超时 15%；超时挂起 3 秒返回 504，用于测按钮 loading 与重试提示。
- **前端拦截**：401 清除 token 并触发登录过期事件（见 `src/api/client.ts`）。
