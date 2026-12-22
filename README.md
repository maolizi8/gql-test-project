# gql-test-project

测试练习与评测示例工程集合。三个项目各自独立运行，均为示例（mock）口径：不含真实业务数据，不代表线上效果；真实密钥只走环境变量或 CI secrets，不写进代码。

## 目录



| 目录                        | 说明                                                             | 技术栈                                            | 详见                                         |
| ------------------------- | -------------------------------------------------------------- | ---------------------------------------------- | ------------------------------------------ |
| `ecommerce-demo/`        | 电商测试靶场：前后端分离的示例商城，供功能、接口、UI 自动化练习；内置 Mock 支付随机三态、库存与边界用例点        | FastAPI + SQLite；React 19 + TS + AntD 6 + Vite | [README](ecommerce-demo/README.md)       |
| `llm-eval-demo/`          | LLM 问答回归评测小工程：评测集分桶、三层判定、HTML 报告、冒烟门禁；默认 mock 可离线复跑，仅依赖标准库     | Python + pytest（可选）                            | [README](llm-eval-demo/README.md)          |
| `api-pytest-demo/`       | 接口自动化示例：对 `ecommerce-demo` 后端跑认证、商品、购物车、订单、Mock 支付链路；pytest + requests，自带 HTML 结果报告 | pytest + requests | [README](api-pytest-demo/README.md) |
| `playwright-pytest-demo/` | Playwright Python 版 UI 自动化示例：对 `ecommerce-demo` 靶场跑列表、搜索、登录拦截、加购下单链路；页面对象、fixture、marker 分层 | pytest + pytest-playwright | [README](playwright-pytest-demo/README.md) |
| `测试知识整理/`          | 测试与质量工程笔记：功能 / 接口自动化 / 性能 / 质量工程 / AI 评测的通用方法与口径 | Markdown 笔记 | [README](测试知识整理/README.md) |
| `docker-compose.yml` / `jenkins/` | 容器化练习环境：靶场前后端 + Jenkins，同一 Compose 网络内用服务名互通 | Docker Compose + Jenkins LTS | 见下文「容器化一键环境」 |

## 快速开始

### 容器化一键环境（推荐）

前置：装好 Docker Desktop（或 OrbStack），在仓库根目录执行：

```bash
docker compose up -d --build
```

| 服务 | 地址 | 说明 |
| --- | --- | --- |
| 靶场前端 | http://127.0.0.1:5173 | nginx 托管静态构建，`/api` 反代后端 |
| 靶场后端 | http://127.0.0.1:8001/docs | FastAPI；健康检查 `GET /api/health` |
| Jenkins | http://127.0.0.1:8080 | 初始密码：`docker exec gql-jenkins cat /var/jenkins_home/secrets/initialAdminPassword` |

常用命令：

```bash
docker compose logs -f ecommerce-server   # 看后端日志
docker compose stop                        # 停止容器，保留数据
docker compose down -v                      # 停止并清空数据卷（慎用）
```

要点：

- 容器之间用服务名互通：Jenkins 里的脚本访问 `http://ecommerce-server:8001`，不走 localhost；本地浏览器仍走 `127.0.0.1` 映射端口。
- 数据持久化：后端 SQLite 在 `ecommerce_server_data` 卷，Jenkins 配置在 `jenkins_home` 卷，都不进版本库。
- 端口口径：本地裸跑后端 uvicorn 监听 **8000**；docker compose 后端容器内监听 **8001**，宿主映射 `127.0.0.1:8001`；前端两种方式都是 **5173**。8000 与 8001 分别对应裸跑和容器两套环境，不是重复端口。
- 端口只绑 `127.0.0.1`，靶场是 mock 示例，不要暴露到局域网或公网。
- 编排文件：`docker-compose.yml`；后端 `ecommerce-demo/ecommerce-server/Dockerfile`，前端多阶段构建 `ecommerce-demo/ecommerce-web/Dockerfile`，Jenkins `jenkins/Dockerfile`。

### 镜像源说明（国内网络）

Docker Hub 直连不稳定、拉镜像报 `Bad Gateway` 或长时间无进度时，在守护进程配置里加 registry mirror。

OrbStack：编辑 `~/.orbstack/config/docker.json`，保存后执行 `orb restart docker`：

```json
{
  "registry-mirrors": [
    "https://docker.1ms.run",
    "https://docker.m.daocloud.io",
    "https://hub.rat.dev"
  ]
}
```

Docker Desktop：Settings → Docker Engine，在同一份 JSON 中加入 `registry-mirrors` 字段，Apply & Restart。

配置生效后用 `docker info` 查看，`Registry Mirrors` 一节出现上述地址即生效。

- `registry-mirrors` 只对 Docker Hub（docker.io）生效，其他仓库地址不走该配置。
- 镜像站可用性会随时间变化，某个源超时或 404 时，换列表里的另一个即可。
- 构建期的其他国内源已写在各自 Dockerfile 里，无需额外配置：后端 pip 走清华源，前端 npm 走 npmmirror；Jenkins 插件制品走清华镜像（`JENKINS_UC_DOWNLOAD`，见 `jenkins/Dockerfile`）。

### 本地裸跑（不开容器）

#### 电商靶场

服务端（端口 8000）：

```
cd ecommerce-demo/ecommerce-server
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8000
```

前端（端口 5173，`/api` 代理到 8000）：

```
cd ecommerce-demo/ecommerce-web
npm install
npm run dev
```

#### LLM 问答回归评测



```
cd llm-eval-demo
python3 run_eval.py                 # 60 条 × 3 版，约 30 秒，出 reports/report.html
python3 run_eval.py --limit 12      # 先跑一小撮看链路
python3 tests/test_eval.py          # 7 条用例，不需要 pytest
```

接真模型：在环境变量里配置 `EVAL_BASE_URL`、`EVAL_API_KEY`、`EVAL_MODEL`，`config.json` 的 provider 改为对应类型；未配置时走 mock。

#### 接口测试（pytest + requests）

先起好靶场（见上文容器化环境），再跑用例：

```
cd api-pytest-demo
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
```

后端地址默认 `http://127.0.0.1:8001`，对接其他地址用 `API_BASE_URL` 环境变量覆盖；运行结束自动生成 `api-pytest-demo/reports/report.html` 结果报告。

#### Playwright Python 版

先起好靶场（见上文容器化环境），再跑用例：

```
cd playwright-pytest-demo
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
PLAYWRIGHT_DOWNLOAD_HOST=https://registry.npmmirror.com/-/binary/playwright .venv/bin/playwright install chromium
.venv/bin/python -m pytest
```

靶场地址默认 `http://127.0.0.1:5173`，对接其他地址用 `ECOMMERCE_BASE_URL` 环境变量覆盖；运行结束自动生成 `playwright-pytest-demo/reports/report.html` 结果报告。

## 约定



* Python 项目各自建独立 venv，`.venv/` 不进版本库。

* Node 依赖不提交，`package-lock.json` 保留。

* 运行产物（SQLite 库、缓存、`reports/` 报告）可重建，已在根目录 `.gitignore` 排除；各工程 `example-report/` 仅保留一份演示报告快照。

* 密钥不写进代码：本地用环境变量，CI 用 secrets。

## 仓库地址

- Gitee：https://gitee.com/maolizi8/gql-test-project
- GitHub：https://github.com/maolizi8/gql-test-project

## 口径提醒

`llm-eval-demo` 默认走 mock provider，报告里的通过率与延迟证明的是评测链路，不是模型真实能力；接真模型之前，不要对外引用这些数字。