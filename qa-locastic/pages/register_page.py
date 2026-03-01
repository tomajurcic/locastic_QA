from playwright.sync_api import Page


class RegisterPage:
    URL = "https://qa-test-web-app.vercel.app/register.html"

    def __init__(self, page: Page):
        self.page = page

        # Form fields — based on actual HTML (11 inputs found via debug)
        self.first_name_input = page.locator("input[id='firstName']")
        self.last_name_input = page.locator("input[id='lastName']")
        self.email_input = page.locator("input[id='email']")
        self.phone_input = page.locator("input[id='phone']")
        self.address_input = page.locator("input[id='address']")
        self.city_input = page.locator("input[id='city']")
        self.zip_code_input = page.locator("input[id='zipCode']")
        self.password_input = page.locator("input[id='password']")
        self.confirm_password_input = page.locator("input[id='confirmPassword']")
        self.terms_checkbox = page.locator("input[id='terms']")
        self.newsletter_checkbox = page.locator("input[id='newsletter']")
        self.submit_button = page.locator("button[type='submit']")
        self.login_link = page.locator("a[href*='index']")

    def navigate(self):
        self.page.goto(self.URL)

    def fill_first_name(self, value: str):
        self.first_name_input.fill(value)

    def fill_last_name(self, value: str):
        self.last_name_input.fill(value)

    def fill_email(self, value: str):
        self.email_input.fill(value)

    def fill_phone(self, value: str):
        self.phone_input.fill(value)

    def fill_address(self, value: str):
        self.address_input.fill(value)

    def fill_city(self, value: str):
        self.city_input.fill(value)

    def fill_zip_code(self, value: str):
        self.zip_code_input.fill(value)

    def fill_password(self, value: str):
        self.password_input.fill(value)

    def fill_confirm_password(self, value: str):
        self.confirm_password_input.fill(value)

    def accept_terms(self):
        self.terms_checkbox.check()

    def submit(self):
        self.submit_button.click()

    def register(self, first_name: str, last_name: str, email: str,
                 password: str, confirm_password: str = None,
                 phone: str = "0911234567", address: str = "Test Street 1",
                 city: str = "Zagreb", zip_code: str = "10000",
                 accept_terms: bool = True):
        """Fill and submit the full registration form."""
        if confirm_password is None:
            confirm_password = password
        self.fill_first_name(first_name)
        self.fill_last_name(last_name)
        self.fill_email(email)
        self.fill_phone(phone)
        self.fill_address(address)
        self.fill_city(city)
        self.fill_zip_code(zip_code)
        self.fill_password(password)
        self.fill_confirm_password(confirm_password)
        if accept_terms:
            self.accept_terms()
        self.submit()

    def get_error_messages(self) -> list[str]:
        errors = self.page.locator(".error, .alert-danger, [class*='error'], [class*='invalid']")
        return errors.all_inner_texts()