import re

import pytest
from playwright.sync_api import expect

from pages.auth import AuthPage
from pages.cart import CartPage
from pages.catalog import ProductListPage
from pages.orders import OrdersPage


def _header_username(page, username: str):
    return page.locator("header button").filter(has_text=username)


@pytest.mark.smoke
def test_product_list_loads_catalog(page):
    """首页加载商品目录：第一页 8 件，共 9 件，卡片展示价格。"""
    catalog = ProductListPage(page).open()
    expect(catalog.cards).to_have_count(8)
    expect(page.get_by_text("共 9 件商品")).to_be_visible()
    expect(catalog.cards.first.locator(".price")).to_contain_text("¥")


def test_search_filters_products(page):
    """按关键词过滤商品；无匹配时展示空态。"""
    catalog = ProductListPage(page).open()
    catalog.search("耳机")
    expect(catalog.cards).to_have_count(1)
    expect(catalog.cards.first.locator(".product-name")).to_contain_text("耳机")

    catalog.search("火星上不存在的商品")
    expect(catalog.empty).to_have_text("没有找到相关商品")


@pytest.mark.smoke
def test_cart_redirects_anonymous_to_login(page):
    """未登录访问购物车，被拦截到登录页。"""
    page.goto("/cart")
    expect(page).to_have_url(re.compile(r"/login"))
    expect(page.locator("h3")).to_have_text("登录")


@pytest.mark.smoke
def test_register_auto_login_shows_username(page, unique_user):
    """注册成功后自动登录，右上角显示昵称。"""
    AuthPage(page).open_register().register(**unique_user)
    expect(page).to_have_url("/")
    expect(_header_username(page, unique_user["username"])).to_be_visible()


def test_add_to_cart_summary_updates(page, unique_user):
    """加购后购物车出现条目，改数量后件数与合计同步更新。"""
    AuthPage(page).open_register().register(**unique_user)
    expect(_header_username(page, unique_user["username"])).to_be_visible()

    detail = ProductListPage(page).open_detail(3)
    expect(_header_username(page, unique_user["username"])).to_be_visible()
    detail.add_to_cart()

    cart = CartPage(page).open()
    expect(cart.rows).to_have_count(1)
    expect(cart.summary).to_contain_text("共 1 件")
    expect(cart.summary).to_contain_text("¥259.00")

    cart.set_quantity(0, 2)
    expect(cart.summary).to_contain_text("共 2 件")
    expect(cart.summary).to_contain_text("¥518.00")


@pytest.mark.xfail(reason="靶场已知缺陷：创建订单后未扣减库存", strict=False)
def test_checkout_creates_pending_order(page, unique_user):
    """提交订单后跳到订单页，生成一条待支付订单，库存同步扣减。"""
    AuthPage(page).open_register().register(**unique_user)
    expect(_header_username(page, unique_user["username"])).to_be_visible()

    detail = ProductListPage(page).open_detail(6)
    expect(_header_username(page, unique_user["username"])).to_be_visible()
    stock_before = detail.stock_count()
    detail.add_to_cart()

    CartPage(page).open().checkout()
    expect(page).to_have_url("/orders")

    orders = OrdersPage(page)
    expect(orders.cards).to_have_count(1)
    card = orders.first_card()
    expect(card.locator(".ant-tag").first).to_have_text("待支付")
    expect(card).to_contain_text(re.compile(r"订单号 EC\d+"))
    expect(card).to_contain_text("¥89.00")

    # 下单一件后，详情页库存应比下单前少 1
    after = ProductListPage(page).open_detail(6)
    expect(after.stock_tag).to_have_text(f"库存 {stock_before - 1} 件")
