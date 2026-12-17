import pytest
from pathlib import Path
from playwright.sync_api import Page, expect

ROOT = Path(__file__).parent
DEMO = (ROOT / "tests" / "fixtures" / "demo.html").resolve()


@pytest.fixture
def demo_page(page: Page) -> Page:
    """每条用例从练习页的干净状态开始，不依赖外网。"""
    page.goto(DEMO.as_uri())
    expect(page).to_have_title("订单练习页")
    return page
