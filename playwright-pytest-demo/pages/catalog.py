import re


class ProductListPage:
    """商品列表页：卡片、搜索框、空态。"""

    def __init__(self, page):
        self.page = page
        self.cards = page.locator(".product-card")
        self.search_input = page.get_by_placeholder("搜索商品名称或描述")
        self.empty = page.locator(".ant-empty-description")
        self.summary_hint = page.locator("text=件商品，每页")

    def open(self) -> "ProductListPage":
        self.page.goto("/")
        return self

    def search(self, keyword: str) -> "ProductListPage":
        self.search_input.fill(keyword)
        self.page.keyboard.press("Enter")
        return self

    def open_detail(self, product_id: int) -> "ProductDetailPage":
        self.page.goto(f"/products/{product_id}")
        return ProductDetailPage(self.page)


class ProductDetailPage:
    """商品详情页：价格、库存标签、数量、加入购物车。"""

    def __init__(self, page):
        self.page = page
        self.price = page.locator(".detail-price")
        self.qty_input = page.locator(".detail-card .ant-input-number input")
        self.add_button = page.get_by_role("button", name="加入购物车")
        self.stock_tag = page.locator(".ant-tag", has_text="库存")

    def stock_count(self) -> int:
        text = self.stock_tag.inner_text()
        return int(re.search(r"库存 (\d+) 件", text).group(1))

    def add_to_cart(self, quantity: int | None = None) -> "ProductDetailPage":
        if quantity is not None:
            self.qty_input.fill(str(quantity))
        self.add_button.click()
        self.page.wait_for_selector(".ant-message")
        return self
