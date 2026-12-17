# gql-test-project

个人测试方向的练习与演示工程集合。三个项目各自独立运行，均为 demo / mock 口径：不含真实业务数据，不代表线上效果；真实密钥只走环境变量或 CI secrets，不写进代码。

## 目录

| 目录 | 说明 | 技术栈 | 详见 |
| --- | --- | --- | --- |
| `ecommerce-example/` | 电商测试靶场：前后端分离的示例商城，供功能、接口、UI 自动化练习；内置 Mock 支付三态、库存与边界用例点 | FastAPI + SQLite；React 18 + TS + AntD 5 + Vite | [README](ecommerce-example/README.md) |
| `llm-eval-demo/` | LLM 问答回归评测小工程：评测集分桶、三层判定、HTML 报告、冒烟门禁；默认 mock 可离线复跑，仅依赖标准库 | Python + pytest（可选） | [README](llm-eval-demo/README.md) |
| `playwright-pytest-demo/` | Playwright Python 版 UI 自动化练习：页面对象、fixture、参数化、marker，本地练习页离线可跑 | pytest-playwright | [README](playwright-pytest-demo/README.md) |

## 快速开始

### 电商靶场

服务端（端口 8001）：

```bash
cd ecommerce-example/ecommerce-server
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8001
```

冒烟测试（可重复执行）：`.venv/bin/python smoke_test.py`，20 项断言，覆盖注册 / 登录 / 购物车 / 下单 / 支付三态。

前端（端口 5173，`/api` 代理到 8001）：

```bash
cd ecommerce-example/ecommerce-web
npm install
npm run dev
```

### LLM 问答回归评测

```bash
cd llm-eval-demo
python3 run_eval.py                 # 60 条 × 3 版，约 30 秒，出 reports/report.html
python3 run_eval.py --limit 12      # 先跑一小撮看链路
python3 tests/test_eval.py          # 7 条用例，不需要 pytest
```

接真模型：在环境变量里配置 `EVAL_BASE_URL`、`EVAL_API_KEY`、`EVAL_MODEL`，`config.json` 的 provider 改为对应类型；未配置时走 mock。

### Playwright Python 版

```bash
cd playwright-pytest-demo
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
PLAYWRIGHT_DOWNLOAD_HOST=https://registry.npmmirror.com/-/binary/playwright .venv/bin/playwright install chromium
.venv/bin/python -m pytest
```

## 约定

- Python 项目各自建独立 venv，`.venv/` 不进版本库。
- Node 依赖不提交，`package-lock.json` 保留。
- 运行产物（SQLite 库、缓存、中间报告）可重建，已在根目录 `.gitignore` 排除。
- 密钥不写进代码：本地用环境变量，CI 用 secrets。

## 仓库同步

- Gitee 为主仓（origin 已配置）；GitHub 作镜像，大改动时再同步。
- 子项目 README 里若还有 `你的账号` 占位链接，推送前替换成实际仓库地址。

## 口径提醒

`llm-eval-demo` 默认走 mock provider，报告里的通过率与延迟证明的是评测链路，不是模型真实能力；接真模型之前，不要对外引用这些数字。
