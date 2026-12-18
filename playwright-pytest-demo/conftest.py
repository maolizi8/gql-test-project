import os
import re
import uuid
from pathlib import Path

import pytest

import report as report_render

# 靶场地址：默认走 docker compose 起的前端容器；本地前端 dev 时可覆盖。
BASE_URL = os.getenv("ECOMMERCE_BASE_URL", "http://127.0.0.1:5173")
ROOT = Path(__file__).parent
REPORT_DIR = ROOT / "reports"

RECORDS: list[dict] = []
MARKERS: dict[str, dict] = {}


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(autouse=True)
def _apply_base_url(browser_context_args: dict, base_url: str) -> None:
    """把 base_url 注入每个浏览器上下文，用例里写相对路径即可。"""
    browser_context_args["base_url"] = base_url


@pytest.fixture
def unique_user() -> dict:
    """每条用例独立注册一个账号，避免购物车、订单在用户之间串数据。"""
    suffix = uuid.uuid4().hex[:8]
    return {
        "username": f"tester_{suffix}",
        "email": f"tester_{suffix}@example.com",
        "password": "pass1234",
    }


def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> None:
    """先按 nodeid 存好用例标记，状态摘要在 logreport 阶段补齐。"""
    if call.when != "call":
        return
    MARKERS[item.nodeid] = {
        "markers": [m.name for m in item.iter_markers() if m.name != "xfail"],
        "xfail": item.get_closest_marker("xfail") is not None,
    }


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    """call 阶段结束后收集结果，供收尾阶段生成 HTML 报告。"""
    if report.when != "call":
        return

    meta = MARKERS.get(report.nodeid, {"markers": [], "xfail": False})
    if meta["xfail"]:
        status = "xpassed" if report.passed else "xfailed"
    elif report.passed:
        status = "passed"
    elif report.failed:
        status = "failed"
    else:
        status = "skipped"

    file, _, name = report.nodeid.partition("::")
    name = re.sub(r"\[.*?\]$", "", name)
    RECORDS.append(
        {
            "name": name,
            "file": file,
            "status": status,
            "markers": meta["markers"],
            "duration": report.duration,
            "summary": report_render.excerpt(report.longreprtext),
        }
    )


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """测试收尾后，把结果写成自包含 HTML 报告。"""
    REPORT_DIR.mkdir(exist_ok=True)
    html = report_render.render(
        RECORDS,
        {"base_url": BASE_URL, "exit_status": int(exitstatus)},
    )
    (REPORT_DIR / "report.html").write_text(html, encoding="utf-8")
