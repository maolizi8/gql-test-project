# ecommerce-web · 测试靶场前端

React 19 + TypeScript + AntD 6 + Vite，测试练习靶场的被测前端。

## 启动

```bash
npm install
npm run dev   # http://localhost:5173，/api 代理到 127.0.0.1:8000
```

构建验证：`npm run build`（tsc 类型检查 + vite 打包）。

## 页面

| 路由 | 页面 | 功能 |
| --- | --- | --- |
| `/` | 商品列表 | 卡片流，显示价格与库存 |
| `/products/:id` | 商品详情 | 查看详情、加入购物车 |
| `/cart` | 购物车 | 改数量、删除、合计、提交订单 |
| `/orders` | 我的订单 | 订单列表与明细、去支付 |
| `/login` `/register` | 登录 / 注册 | 注册后自动登录 |

## 可测试点

- 未登录访问购物车 / 订单页 → 跳登录。
- 401 时清除 token 并触发登录过期事件（见 `src/api/client.ts`）。
- 数量边界 1–99；表单校验：邮箱格式、密码 6–64 位。
