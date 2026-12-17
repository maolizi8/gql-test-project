# ecommerce-example · 电商测试靶场

一套前后端分离的示例商城，用于测试练习：功能用例设计、接口自动化、UI 自动化都可以在这套靶场上跑。仅用于练习，不含真实业务数据。

## 结构

| 子目录 | 角色 | 技术栈 | 详见 |
| --- | --- | --- | --- |
| `ecommerce-server/` | 被测服务端：认证、商品、购物车、订单、Mock 支付 | FastAPI + SQLAlchemy + SQLite + JWT | [README](ecommerce-server/README.md) |
| `ecommerce-web/` | 被测前端：登录注册、商品列表、详情、购物车、订单 | React 18 + TypeScript + AntD 5 + Vite | [README](ecommerce-web/README.md) |

## 启动

1. 服务端：见 `ecommerce-server/README.md`，默认端口 8001，接口文档 `http://127.0.0.1:8001/docs`。
2. 前端：见 `ecommerce-web/README.md`，默认端口 5173，`/api` 代理到 8001。

## 可测试点（汇总）

- **认证**：注册参数校验（用户名 3–50、密码 6–64）、用户名唯一性；JWT 24 小时有效期，过期返回 401。
- **商品与库存**：库存不足下单返回 400；可并发下单制造超卖场景；数量上限 99。
- **购物车**：加购、改数量、删除、合计；未登录访问购物车 / 订单页跳登录。
- **订单**：从购物车下单，校验并扣库存、清空购物车；订单列表与详情。
- **Mock 支付**：`mock_result` 不传时随机成功 60% / 失败 30% / 超时 10%；可固定 `success` / `fail` / `timeout` 稳定复现；超时挂起 5 秒返回 408，用于测按钮 loading 与重试提示。
- **前端拦截**：401 自动清 token 并跳登录（见 `src/api/client.ts`）。

## 冒烟

服务端自带可重复执行的冒烟脚本：

```bash
cd ecommerce-server
.venv/bin/python smoke_test.py
```

20 项断言，覆盖注册 / 登录 / 购物车 / 下单 / 支付三态。
