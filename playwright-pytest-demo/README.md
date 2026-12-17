# playwright-pytest-demo

Playwright 的 Python 版练习项目，用 `pytest + pytest-playwright`，和 Node 版共用同一张练习页。跑的是本机文件，不需要外网。

## 状态

- Python 3.14（venv 在 `.venv/`）
- playwright 1.65.2 / pytest 8.4.2 / pytest-playwright 0.10.0
- 浏览器复用 Node 项目装好的 chromium（版本号同为 1255，缓存在 `~/Library/Caches/ms-playwright`，不用重复下载）
- 8 条用例（6 个函数，其中 1 个参数化成 3 条），全过 4 秒；`-m smoke` 2 条 1.8 秒

## 常用命令

```bash
.venv/bin/python -m pytest                 # 全部
.venv/bin/python -m pytest -m smoke        # 冒烟集
.venv/bin/python -m pytest --headed        # 有头看操作
.venv/bin/python -m pytest -k table        # 按名字挑
```

失败自动留现场（`pytest.ini` 里已配 `--tracing=retain-on-failure`）：

```bash
.venv/bin/playwright show-trace test-results/*/trace.zip
```

重装环境：

```bash
/opt/homebrew/bin/python3.14 -m venv .venv
.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
PLAYWRIGHT_DOWNLOAD_HOST=https://registry.npmmirror.com/-/binary/playwright .venv/bin/playwright install chromium
```

## 目录

```
playwright-pytest-demo/
├── conftest.py              # demo_page fixture：打开本地练习页并校验标题
├── pytest.ini               # testpaths、失败留 trace、smoke marker
├── pages/order_page.py      # 页面对象：只放动作和查询，断言留在用例
└── tests/
    ├── test_order.py        # 6 个用例函数，覆盖断言、定位、参数化、异步等待
    └── fixtures/demo.html   # 与 Node 版同一张练习页
```

## 这 8 条演示了什么

| 用例 | 对应技能 |
| --- | --- |
| `test_title` | `expect(page).to_have_title()`，web-first 断言 |
| `test_login_shows_welcome` | PO 封装 + `get_by_label` + `get_by_role` |
| `test_order_rows_and_total` | `to_have_count`、`get_by_test_id`、金额用文本断言 |
| `test_filter_by_status`（3 条） | `parametrize` + `filter(has_text=...)` |
| `test_async_toast_waits_by_assertion` | 300ms 异步提示，靠断言重试而不是 sleep |
| `test_unknown_status_is_absent` | 反向断言（`count == 0`），确认没多出一行 |

## 和 Node 版的差别

同一个页面、同一批断言，换语言后要证明的是三件事：fixture 怎么造前置、`parametrize` 怎么替代循环、marker 怎么分层跑。这三样正好是面试里"你怎么组织用例"的答案。

## 下一步

- 接真实站点：在 `conftest.py` 里给 `browser_context_args` 加 `base_url`，用例写相对路径
- 登录态复用：`context.storage_state(path="auth.json")`，`auth.json` 进 `.gitignore`
- 并行：`pip install pytest-xdist`，`-n 4` 跑；并行前先把数据改成唯一前缀
