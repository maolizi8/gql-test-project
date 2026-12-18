class AuthPage:
    """登录 / 注册页：只放动作和查询，断言留在用例里。"""

    def __init__(self, page):
        self.page = page
        self.username = page.get_by_placeholder("怎么称呼你")
        self.email = page.get_by_placeholder("you@example.com")
        self.password = page.get_by_placeholder("至少 6 位")
        self.confirm = page.get_by_placeholder("再次输入密码")
        self.submit = page.locator("button[type=submit]")

    def open_login(self) -> "AuthPage":
        self.page.goto("/login")
        return self

    def open_register(self) -> "AuthPage":
        self.page.goto("/register")
        return self

    def login(self, email: str, password: str) -> "AuthPage":
        self.email.fill(email)
        self.password.fill(password)
        self.submit.click()
        return self

    def register(self, username: str, email: str, password: str, confirm: str | None = None) -> "AuthPage":
        self.username.fill(username)
        self.email.fill(email)
        self.password.fill(password)
        self.confirm.fill(confirm or password)
        self.submit.click()
        return self
