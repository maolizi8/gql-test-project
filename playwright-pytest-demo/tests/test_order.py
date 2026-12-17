import pytest
from playwright.sync_api import expect

from pages.order_page import OrderPage


@pytest.mark.smoke
def test_title(demo_page):
    expect(demo_page).to_have_title("订单练习页")


@pytest.mark.smoke
def test_login_shows_welcome(demo_page):
    OrderPage(demo_page).login("demo", "secret")
    expect(demo_page.get_by_text("欢迎，demo")).to_be_visible()


def test_order_rows_and_total(demo_page):
    expect(demo_page.get_by_role("row")).to_have_count(4)      # 表头 1 + 数据 3
    expect(demo_page.get_by_test_id("order-total")).to_have_text("¥128.00")


@pytest.mark.parametrize("status", ["已支付", "已发货", "待付款"])
def test_filter_by_status(demo_page, status):
    expect(demo_page.get_by_role("cell").filter(has_text=status)).to_have_count(1)


def test_async_toast_waits_by_assertion(demo_page):
    OrderPage(demo_page).submit_order()
    expect(demo_page.get_by_text("下单成功")).to_be_visible()   # 300ms 后才出现，断言自带重试


def test_unknown_status_is_absent(demo_page):
    expect(demo_page.get_by_role("cell").filter(has_text="已取消")).to_have_count(0)
