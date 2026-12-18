import os
import re
import uuid
from pathlib import Path

import pytest
import requests

import report as report_render

# 后端地址：默认走 docker compose 起的服务端容器；本地裸跑（8000）时用环境变量覆盖。
BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8001")
ROOT = Path(__file__).parent
REPORT_DIR = ROOT / "reports"

RECORDS: list[dict] = []
MARKERS: dict[str, dict] = {}


class ApiClient:
    """薄封装 requests.Session：统一拼地址、挂 token，返回 Response。"""

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.email: str | None = None
        self.username: str | None = None

    def _url(self, path: str) -> str:
        return self.base_url + path

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        return self.session.request(method, self._url(path), timeout=10, **kwargs)

    def get(self, path: str, **kwargs) -> requests.Response:
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self._request("POST", path, **kwargs)

    def patch(self, path: str, **kwargs) -> requests.Response:
        return self._request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self._request("DELETE", path, **kwargs)

    def set_token(self, token: str) -> None:
        self.session.headers["Authorization"] = f"Bearer {token}"


@pytest.fixture(scope="session")
def api_base() -> str:
    return BASE_URL


@pytest.fixture
def client(api_base: str) -> ApiClient:
    """匿名客户端，不带 token。"""
    return ApiClient(api_base)


@pytest.fixture
def auth_client(api_base: str) -> ApiClient:
    """独立注册一个账号并挂上 token；与匿名客户端各自持有会话，不共享 token。"""
    client = ApiClient(api_base)
    suffix = uuid.uuid4().hex[:8]
    payload = {
        "username": f"api_{suffix}",
        "email": f"api_{suffix}@example.com",
        "password": "pass1234",
    }
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 201, resp.text
    data = resp.json()
    client.set_token(data["access_token"])
    client.email = payload["email"]
    client.username = data["user"]["username"]
    return client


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
