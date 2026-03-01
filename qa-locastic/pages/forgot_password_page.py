from playwright.sync_api import Page


class ForgotPasswordPage:
    URL = "https://qa-test-web-app.vercel.app/forgot-password.html"

    def __init__(self, page: Page):
        self.page = page
        self.email_input = page.locator("input[type='email'], input[name='email'], input[id='email']").first
        self.security_question_select = page.locator("select")
        self.security_answer_input = page.locator("input[name='securityAnswer'], input[id='securityAnswer'], input[type='text']").last
        self.submit_button = page.locator("button[type='submit']")
        self.back_to_login_link = page.locator("a[href*='index']")
        self.create_account_link = page.locator("a[href*='register']")
        self.message = page.locator("div.message, [class*='message'], [class*='success'], [class*='error']").first

    def navigate(self):
        self.page.goto(self.URL)

    def fill_email(self, value: str):
        self.email_input.fill(value)

    def select_security_question(self, index: int = 1):
        """Select a security question by index (1=pet, 2=city, 3=high school)."""
        self.security_question_select.select_option(index=index)

    def fill_security_answer(self, value: str):
        self.security_answer_input.fill(value)

    def submit(self):
        self.submit_button.click()

    def request_reset(self, email: str, security_question_index: int = None, security_answer: str = None):
        """Fill and submit the forgot password form."""
        self.fill_email(email)
        if security_question_index is not None:
            self.select_security_question(security_question_index)
        if security_answer is not None:
            self.fill_security_answer(security_answer)
        self.submit()
