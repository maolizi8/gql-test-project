class OrdersPage:
    """我的订单页：订单卡片、状态标签、订单号。"""

    def __init__(self, page):
        self.page = page
        self.cards = page.locator(".order-card")

    def open(self) -> "OrdersPage":
        self.page.goto("/orders")
        return self

    def first_card(self):
        return self.cards.first
