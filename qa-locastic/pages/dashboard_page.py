from playwright.sync_api import Page


class DashboardPage:
    URL = "https://qa-test-web-app.vercel.app/dashboard.html"

    def __init__(self, page: Page):
        self.page = page
        self.logout_button = page.locator("button", has_text="Logout").or_(
            page.locator("a", has_text="Logout")
        )
        self.welcome_heading = page.locator("h2, h1").filter(has_text="Welcome")

    def is_on_dashboard(self) -> bool:
        return "dashboard.html" in self.page.url and "loggedIn=true" in self.page.url
