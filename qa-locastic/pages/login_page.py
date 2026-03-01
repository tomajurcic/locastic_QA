from playwright.sync_api import Page


class LoginPage:
    URL = "https://qa-test-web-app.vercel.app/index.html"

    def __init__(self, page: Page):
        self.page = page
        self.email_input = page.locator("input[name='email']")
        self.password_input = page.locator("input[type='password']")
        self.login_button = page.locator("button[type='submit']")
        self.register_link = page.locator("a[href*='register']")
        self.forgot_password_link = page.locator("a[href*='forgot-password']")

    def navigate(self):
        self.page.goto(self.URL)

    def go_to_register(self):
        self.register_link.click()

    def login(self, email: str, password: str):
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.login_button.click()