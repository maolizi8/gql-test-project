# playwright-pytest-demo

用 `pytest + pytest-playwright` 对仓库内 `ecommerce-demo` 电商靶场跑的一组 UI 自动化示例，覆盖商品列表、搜索、登录拦截、注册、购物车改量、下单链路。

## 前置

先把靶场起起来（仓库根目录）：

```bash
docker compose up -d --build
```

默认靶场前端地址 `http://127.0.0.1:5173`。对接本地前端 dev 或其他地址时，用环境变量覆盖：

```bash
export ECOMMERCE_BASE_URL=http://127.0.0.1:5173
```

## 环境

- Python 3.14（venv 在 `.venv/`）
- playwright 1.65.2 / pytest 8.4.2 / pytest-playwright 0.10.0
- 浏览器复用本机缓存的 chromium（`~/Library/Caches/ms-playwright`）

重装环境：

```bash
/opt/homebrew/bin/python3.14 -m venv .venv
.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
PLAYWRIGHT_DOWNLOAD_HOST=https://registry.npmmirror.com/-/binary/playwright .venv/bin/playwright install chromium
```

## 常用命令

```bash
.venv/bin/python -m pytest                 # 全部
.venv/bin/python -m pytest -m smoke        # 冒烟集
.venv/bin/python -m pytest --headed        # 有头看操作
.venv/bin/python -m pytest -k checkout     # 按名字挑
```

失败自动留现场（`pytest.ini` 已配 `--tracing=retain-on-failure`）：

```bash
.venv/bin/playwright show-trace test-results/*/trace.zip
```

## 测试报告

每次运行结束，`conftest.py` 会在收尾阶段把结果写成自包含 HTML 报告：

- 运行产物：`reports/report.html`（浏览器直接打开即可，内联样式，无外部依赖），内容随每次运行重写；`reports/` 已进 `.gitignore`，不进版本库
- 仓库内保留一份演示快照：`example-report/report.html`，仅供查看报告样式与结构，不代表最新运行结果
- 内容：用例总数 / 通过 / 失败 / 预期失败 / 跳过、总耗时、逐条用例状态、标记、耗时与失败摘要

## 目录

```
playwright-pytest-demo/
├── conftest.py            # base_url 注入、独立账号 fixture、结果收集钩子
├── report.py               # 运行结果渲染成自包含 HTML 报告
├── example-report/         # 演示用报告快照（提交进版本库）
├── pytest.ini              # testpaths、失败留 trace、smoke marker
├── requirements.txt
├── pages/
│   ├── auth.py            # 登录 / 注册页面对象
│   ├── catalog.py         # 商品列表、详情页面对象
│   ├── cart.py            # 购物车页面对象
│   └── orders.py          # 订单页面对象
├── tests/
│   └── test_shop.py       # 6 条 UI 用例
└── reports/                # 运行产物：report.html（不进版本库）
```

## 用例清单

| 用例 | 覆盖点 |
| --- | --- |
| `test_product_list_loads_catalog` | 首页商品目录加载、卡片数量、价格展示 |
| `test_search_filters_products` | 关键词过滤、无匹配空态 |
| `test_cart_redirects_anonymous_to_login` | 未登录访问购物车被拦截到登录页 |
| `test_register_auto_login_shows_username` | 注册后自动登录，右上角显示昵称 |
| `test_add_to_cart_summary_updates` | 加购条目、改数量后件数与合计同步 |
| `test_checkout_creates_pending_order` | 提交订单生成待支付订单；含库存扣减观察点 |

## 数据隔离

每条用例通过 `unique_user` fixture 注册一个独立账号（UUID 后缀），购物车、订单不会在用户之间串数据；用例之间浏览器上下文相互独立。

## 已知缺陷（xfail）

靶场保留了一处已知缺陷：**创建订单后没有扣减商品库存**。`test_checkout_creates_pending_order` 末尾的库存断言用 `@pytest.mark.xfail` 标注，当前按预期失败（记为 `xfailed`），整组用例不被红灯打断；靶场修复后去掉该标记即可转为正常断言。

## 后续可扩展

- 登录态复用：`context.storage_state(path="auth.json")`，`auth.json` 进 `.gitignore`，避免每条用例都走注册
- 支付链路：对待支付订单发起 mock 支付，覆盖成功 / 失败 / 超时三态
- 并行：`pip install pytest-xdist`，`-n 4` 跑；当前账号已做唯一前缀，可直接并行
