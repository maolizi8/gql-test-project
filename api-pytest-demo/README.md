# api-pytest-demo

用 `pytest + requests` 对仓库内 `ecommerce-demo` 后端跑的一组接口自动化示例，覆盖认证、商品、购物车、订单、Mock 支付五条链路。

## 前置

先把靶场起起来（仓库根目录）：

```bash
docker compose up -d --build
```

默认后端地址 `http://127.0.0.1:8001`（compose 容器）；对接本地裸跑（端口 8000）或其他地址时，用环境变量覆盖：

```bash
export API_BASE_URL=http://127.0.0.1:8000
```

## 环境

- Python 3.14（venv 在 `.venv/`）
- pytest 8.4.2 / requests 2.32.3

重装环境：

```bash
/opt/homebrew/bin/python3.14 -m venv .venv
.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

## 常用命令

```bash
.venv/bin/python -m pytest                 # 全部
.venv/bin/python -m pytest -m smoke        # 冒烟集
.venv/bin/python -m pytest tests/test_cart.py   # 按模块挑
.venv/bin/python -m pytest -k order       # 按名字挑
```

## 测试报告

每次运行结束，`conftest.py` 会在收尾阶段把结果写成自包含 HTML 报告：

- 运行产物：`reports/report.html`（浏览器直接打开，内联样式，无外部依赖），内容随每次运行重写；`reports/` 已进 `.gitignore`，不进版本库
- 仓库内保留一份演示快照：`example-report/report.html`，仅供查看报告样式与结构，不代表最新运行结果
- 内容：用例总数 / 通过 / 失败 / 预期失败 / 跳过、总耗时、逐条用例状态、标记、耗时与失败摘要

## 目录

```
api-pytest-demo/
├── conftest.py            # ApiClient 封装、匿名/登录 fixture、结果收集钩子
├── report.py              # 运行结果渲染成自包含 HTML 报告
├── example-report/        # 演示用报告快照（提交进版本库）
├── pytest.ini             # testpaths、short traceback、smoke marker
├── requirements.txt
└── tests/
    ├── test_products.py   # 健康检查、分页、详情、404、搜索
    ├── test_auth.py       # 注册、重复邮箱、登录、token 鉴权
    ├── test_cart.py       # 未登录 401、加购累加、改量、删除
    ├── test_orders.py     # 空车下单拦截、生成待支付订单、库存观察点
    └── test_payment.py    # Mock 支付成功 / 失败 / 超时三态契约
```

## 用例清单

| 模块 | 用例 | 覆盖点 |
| --- | --- | --- |
| 商品 | `test_health_check` | 健康检查返回 ok |
| 商品 | `test_product_list_pagination` | 分页结构、总数与条数 |
| 商品 | `test_product_detail_and_not_found` | 详情字段、不存在 404 |
| 商品 | `test_product_search_by_keyword` | 关键词过滤 |
| 认证 | `test_register_returns_token_and_user` | 注册返回 token 与用户信息 |
| 认证 | `test_register_duplicate_email_conflict` | 重复邮箱 409 |
| 认证 | `test_login_success_and_wrong_password` | 登录成功 / 密码错误 401 |
| 认证 | `test_me_requires_and_accepts_token` | 无 token 401、带 token 200 |
| 购物车 | `test_cart_requires_auth` | 未登录访问购物车 401 |
| 购物车 | `test_add_to_cart_accumulates_quantity` | 同商品累加、件数与合计 |
| 购物车 | `test_update_and_remove_cart_item` | 改数量、删除条目 |
| 订单 | `test_empty_cart_order_rejected` | 空车下单 400 |
| 订单 | `test_create_order_pending_and_clears_cart` | 生成待支付订单、清空购物车 |
| 订单 | `test_order_deducts_stock` | 下单扣减库存（已知缺陷，xfail） |
| 支付 | `test_mock_payment_contract` | 支付三态响应结构契约 |

## 数据隔离

`auth_client` fixture 每条用例独立注册一个账号（UUID 后缀），购物车、订单互不干扰；匿名客户端与登录客户端各自持有会话，不共享 token。

## 已知缺陷（xfail）

靶场保留了一处已知缺陷：**创建订单后没有扣减商品库存**。`test_order_deducts_stock` 用 `@pytest.mark.xfail` 标注，当前按预期失败（记为 `xfailed`），整组用例不被红灯打断；靶场修复后去掉该标记即可转为正常断言。

## 后续可扩展

- 鉴权边界：过期 / 伪造 token、越权访问他人订单
- 数据校验：入参边界（数量 1–99、邮箱格式、最短密码）对应的 422 / 400
- 链路断言：下单后库存、订单状态与购物车清空的一致性校验
- CI：接入 Jenkins 流水线，跑完上传 `reports/report.html`
