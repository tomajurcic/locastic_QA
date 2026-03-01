import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from pages import RegisterPage, LoginPage


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture(scope="function")
def context(browser: Browser):
    context = browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir="reports/videos/"
    )
    yield context
    context.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Page:
    page = context.new_page()
    yield page
    page.close()


@pytest.fixture(scope="function")
def register_page(page: Page) -> RegisterPage:
    rp = RegisterPage(page)
    rp.navigate()
    return rp


@pytest.fixture(scope="function")
def login_page(page: Page) -> LoginPage:
    lp = LoginPage(page)
    lp.navigate()
    return lp
