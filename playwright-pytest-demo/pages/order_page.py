class OrderPage:
    """页面对象只放"动作和查询"，断言留在用例里。"""

    def __init__(self, page):
        self.page = page
        self.account = page.get_by_label("账号")
        self.password = page.get_by_label("密码")
        self.login_button = page.get_by_role("button", name="登录")
        self.welcome = page.get_by_text("欢迎，")
        self.order_total = page.get_by_test_id("order-total")
        self.submit = page.get_by_role("button", name="提交订单")
        self.toast = page.get_by_text("下单成功")

    def login(self, account: str, password: str):
        self.account.fill(account)
        self.password.fill(password)
        self.login_button.click()
        return self

    def submit_order(self):
        self.submit.click()
        return self
