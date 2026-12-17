# ecommerce-web · 测试靶场前端

AI 测试练手靶场的被测前端（React 18 + TypeScript + Ant Design 5 + Vite）。

## 启动

```bash
npm install
npm run dev   # http://localhost:5173，已配置 /api 代理到 127.0.0.1:8001
```

构建验证：`npm run build`（tsc 类型检查 + vite 打包）

## 页面

| 路由 | 页面 | 功能 |
|---|---|---|
| /login | 登录/注册 | 双 Tab 表单，注册后自动登录 |
| / | 商品列表 | 卡片流，显示价格与库存标签 |
| /products/:id | 商品详情 | 加购（数量选择、缺货禁用） |
| /cart | 购物车 | 改数量、删除、合计、提交订单 |
| /orders | 我的订单 | 订单列表（展开看明细）、去支付（Mock 支付弹窗，可选固定成功/失败/超时） |

## 可测试点

- 未登录访问购物车/订单页 → 跳登录
- 401 时自动清 token 并跳登录页（见 `src/api/client.ts` 拦截器）
- 支付弹窗可固定选择 success / fail / timeout，timeout 会在 5 秒后返回 408，可测按钮 loading 与错误提示
- 库存边界、数量上限 99、表单校验规则（用户名 ≥3、密码 ≥6）
