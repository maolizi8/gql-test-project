class CartPage:
    """购物车页：条目行、数量、合计、提交订单。"""

    def __init__(self, page):
        self.page = page
        self.rows = page.locator(".ant-table-row")
        self.summary = page.locator(".cart-summary")
        self.checkout_button = page.get_by_role("button", name="提交订单")

    def open(self) -> "CartPage":
        self.page.goto("/cart")
        return self

    def set_quantity(self, row_index: int, quantity: int) -> "CartPage":
        row = self.rows.nth(row_index)
        row.locator(".ant-input-number input").fill(str(quantity))
        return self

    def checkout(self) -> "CartPage":
        self.checkout_button.click()
        return self
