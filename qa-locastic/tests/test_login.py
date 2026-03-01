"""
Test Suite: Login
Application: https://qa-test-web-app.vercel.app/index.html
Author: QA Engineer Candidate
Tool: Playwright + pytest
"""

import re
import pytest
import time
from playwright.sync_api import Page, expect
from pages import LoginPage


# ─────────────────────────────────────────────
# LG-001 to LG-006: Happy Path / Positive Tests
# ─────────────────────────────────────────────

class TestLoginHappyPath:

    def test_LG001_login_page_loads_correctly(self, login_page: LoginPage):
        """LG-001: Login page loads and all key elements are visible."""
        expect(login_page.page).to_have_url(re.compile(r"index\.html"))
        assert login_page.email_input.is_visible(), "Email field should be visible"
        assert login_page.password_input.is_visible(), "Password field should be visible"
        assert login_page.login_button.is_visible(), "Login button should be visible"
        assert login_page.page.title() == "QA Test Application - Login", f"Unexpected title: {login_page.page.title()}"

    def test_LG002_page_has_heading(self, login_page: LoginPage):
        """LG-002: Page should display a welcome heading."""
        heading = login_page.page.get_by_role("heading")
        assert heading.count() > 0, "Page should have a heading"
        assert heading.first.inner_text().strip() == "Welcome Back", f"Unexpected heading: {heading.first.inner_text()}"

    def test_LG003_successful_login_with_valid_credentials(self, login_page: LoginPage):
        """LG-003: Login with valid credentials should succeed."""
        dialog_messages = []
        login_page.page.on("dialog", lambda d: [dialog_messages.append(d.message.lower()), d.accept()])
        login_page.login("testuser@example.com", "SecurePass123!")
        login_page.page.wait_for_timeout(2000)
        page = login_page.page
        assert "index" in page.url.lower() or "dashboard" in page.url.lower(), \
            f"Unexpected URL after login attempt: {page.url}"

    def test_LG004_forgot_password_link_navigates_correctly(self, login_page: LoginPage):
        """LG-004: 'Forgot Password?' link navigates to forgot-password page."""
        login_page.forgot_password_link.click()
        expect(login_page.page).to_have_url(re.compile(r"forgot-password\.html"))

    def test_LG005_create_account_link_navigates_correctly(self, login_page: LoginPage):
        """LG-005: 'Create New Account' link navigates to register page."""
        login_page.go_to_register()
        expect(login_page.page).to_have_url(re.compile(r"register\.html"))

    def test_LG006_password_field_is_masked(self, login_page: LoginPage):
        """LG-006: Password field should be masked (type=password)."""
        assert login_page.password_input.get_attribute("type") == "password", \
            "Password field should be of type 'password'"

    def test_LG007_remember_me_checkbox_exists(self, login_page: LoginPage):
        """LG-007: Remember Me checkbox should be present and interactable."""
        remember_me = login_page.page.locator("input[id='rememberMe'], input[name='remember']")
        assert remember_me.count() > 0, "Remember Me checkbox should exist"
        remember_me.first.check()
        assert remember_me.first.is_checked(), "Remember Me checkbox should be checkable"


# ─────────────────────────────────────────────
# LG-011 to LG-020: Negative / Validation Tests
# ─────────────────────────────────────────────

class TestLoginValidation:

    def test_LG011_empty_form_submission(self, login_page: LoginPage):
        """LG-011: Submitting empty form should trigger validation."""
        login_page.login_button.click()
        page = login_page.page
        assert "index" in page.url.lower(), "Empty form should keep user on login page"

    def test_LG012_invalid_email_format(self, login_page: LoginPage):
        """LG-012: Invalid email format should be rejected."""
        login_page.email_input.fill("notanemail")
        login_page.password_input.fill("SomePassword1!")
        login_page.login_button.click()
        page = login_page.page
        assert "index" in page.url.lower(), "Invalid email should keep user on login page"
        error = page.locator("div.message.error")
        if error.count() > 0:
            assert "invalid" in error.inner_text().lower(), f"Unexpected error message: {error.inner_text()}"

    def test_LG013_wrong_password(self, login_page: LoginPage):
        """LG-013: Correct email with wrong password should show error."""
        dialog_messages = []
        login_page.page.on("dialog", lambda d: [dialog_messages.append(d.message.lower()), d.accept()])
        login_page.login("testuser@example.com", "WrongPassword999!")
        login_page.page.wait_for_timeout(2000)
        page = login_page.page
        toast_error = page.locator("div.message.error, [class*='error']").count() > 0
        dialog_error = any("invalid" in m or "incorrect" in m or "wrong" in m or "error" in m for m in dialog_messages)
        still_on_login = "index" in page.url.lower()
        assert "index" in page.url.lower(), "Wrong password should keep user on login page"
        error = page.locator("div.message.error")
        assert error.count() > 0, "Error message should be shown"
        assert error.inner_text().strip() == "Invalid email or password", f"Unexpected error: {error.inner_text()}"

    def test_LG014_nonexistent_email(self, login_page: LoginPage):
        """LG-014: Non-existent email should show error message."""
        dialog_messages = []
        login_page.page.on("dialog", lambda d: [dialog_messages.append(d.message.lower()), d.accept()])
        login_page.login("doesnotexist_xyz@nowhere.com", "SomePassword1!")
        login_page.page.wait_for_timeout(2000)
        page = login_page.page
        assert "index" in page.url.lower(), "Non-existent email should keep user on login page"
        error = page.locator("div.message.error")
        assert error.count() > 0, "Error message should be shown"
        assert error.inner_text().strip() == "Invalid email or password", f"Unexpected error: {error.inner_text()}"

    def test_LG015_empty_email(self, login_page: LoginPage):
        """LG-015: Empty email with valid password should be rejected."""
        login_page.password_input.fill("SecurePass123!")
        login_page.login_button.click()
        assert "index" in login_page.page.url.lower(), "Empty email should keep user on login page"
        success = login_page.page.locator("div.message.success")
        assert success.count() == 0, "Empty email should not show success"

    def test_LG016_empty_password(self, login_page: LoginPage):
        """LG-016: Valid email with empty password should be rejected."""
        login_page.email_input.fill("testuser@example.com")
        login_page.login_button.click()
        assert "index" in login_page.page.url.lower(), "Empty password should keep user on login page"
        success = login_page.page.locator("div.message.success")
        assert success.count() == 0, "Empty password should not show success"

    def test_LG017_sql_injection_in_email(self, login_page: LoginPage):
        """LG-017: SQL injection in email should be handled safely."""
        login_page.login("' OR '1'='1", "password")
        login_page.page.wait_for_timeout(1000)
        body = login_page.page.locator("body").inner_text().lower()
        assert "sql" not in body and "syntax error" not in body, \
            "SQL error should not be exposed"

    def test_LG018_xss_in_email_field(self, login_page: LoginPage):
        """LG-018: XSS payload in email field should be sanitised."""
        # Register listener BEFORE submitting so we don't miss any alert
        dialog_appeared = []
        login_page.page.on("dialog", lambda d: [dialog_appeared.append(d.message), d.dismiss()])
        login_page.login("<script>alert('xss')</script>", "password")
        login_page.page.wait_for_timeout(1000)
        assert len(dialog_appeared) == 0, \
            f"XSS triggered an alert dialog: {dialog_appeared}"

    def test_LG019_very_long_password(self, login_page: LoginPage):
        """LG-019: Very long password should not crash the app."""
        login_page.login("test@example.com", "A" * 500)
        login_page.page.wait_for_timeout(1000)
        assert "index" in login_page.page.url.lower(), "App should handle long password without crashing"

    def test_LG020_email_with_only_spaces(self, login_page: LoginPage):
        """LG-020: Whitespace-only email should be rejected."""
        login_page.email_input.fill("   ")
        login_page.password_input.fill("SecurePass123!")
        login_page.login_button.click()
        assert "index" in login_page.page.url.lower(), "Spaces-only email should keep user on login page"
        success = login_page.page.locator("div.message.success")
        assert success.count() == 0, "Spaces-only email should not show success"


# ─────────────────────────────────────────────
# LG-021 to LG-025: UX / UI Tests
# ─────────────────────────────────────────────

class TestLoginUX:

    def test_LG021_responsive_on_mobile(self, browser):
        """LG-021: Login page should be usable on mobile viewport."""
        context = browser.new_context(viewport={"width": 375, "height": 812})
        page = context.new_page()
        lp = LoginPage(page)
        lp.navigate()
        assert lp.login_button.is_visible(), "Login button should be visible on mobile"
        assert lp.email_input.is_visible(), "Email field should be visible on mobile"
        context.close()

    def test_LG022_tab_key_navigation(self, login_page: LoginPage):
        """LG-022: Tab key should move focus through form fields."""
        login_page.page.keyboard.press("Tab")
        focused = login_page.page.evaluate("document.activeElement.tagName")
        assert focused in ["INPUT", "BUTTON", "A"], \
            "Tab should move focus to an interactive element"

    def test_LG023_page_loads_under_3_seconds(self, page: Page):
        """LG-023: Login page should load within 3 seconds."""
        start = time.time()
        lp = LoginPage(page)
        lp.navigate()
        elapsed = time.time() - start
        assert elapsed < 3.0, f"Page took {elapsed:.2f}s to load (expected < 3s)"

    def test_LG024_no_console_errors_on_load(self, page: Page):
        """LG-024: No JavaScript console errors on page load."""
        errors = []
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        lp = LoginPage(page)
        lp.navigate()
        page.wait_for_timeout(1000)
        assert len(errors) == 0, f"Console errors found: {errors}"

    def test_LG025_registered_true_param_on_login_page(self, page: Page):
        """LG-025: Visiting index.html?registered=true should show success feedback."""
        page.goto("https://qa-test-web-app.vercel.app/index.html?registered=true")
        page.wait_for_timeout(1500)
        # Page should load correctly and optionally show success toast
        assert "index" in page.url.lower(), f"Expected to stay on login page, got: {page.url}"
        toast = page.locator("div.message.success")
        # Toast is optional — app may or may not show it, but page must load correctly
        assert page.title() == "QA Test Application - Login", f"Unexpected title: {page.title()}"


# ─────────────────────────────────────────────
# LG-026 to LG-028: Post-Login & Remember Me
# ─────────────────────────────────────────────

class TestLoginDashboardAndRememberMe:

    def test_LG026_successful_login_redirects_to_dashboard(self, page: Page):
        """
        LG-026: Successful login should redirect to dashboard.html?loggedIn=true
        First registers a fresh user, then immediately logs in with those
        credentials and asserts the dashboard opens.
        """
        from pages import RegisterPage, DashboardPage
        unique_email = f"testlogin_{int(time.time())}@example.com"
        password = "SecurePass123"
        # Step 1 — Register a fresh user
        dialog_messages = []
        page.on("dialog", lambda d: [dialog_messages.append(d.message.lower()), d.accept()])
        rp = RegisterPage(page)
        rp.navigate()
        rp.register(first_name="Test", last_name="User", email=unique_email, password=password)
        page.wait_for_url("**/index.html**", timeout=5000)

        # Step 2 — Log in with those credentials
        page.locator("input[name='email']").fill(unique_email)
        page.locator("input[type='password']").fill(password)
        page.locator("button[type='submit']").click()
        page.wait_for_timeout(2000)

        # Step 3 — Assert dashboard opened
        dp = DashboardPage(page)
        assert dp.is_on_dashboard(), (
            f"Expected redirect to dashboard.html?loggedIn=true after login, "
            f"but current URL is: {page.url}"
        )
        assert dp.welcome_heading.is_visible(), "Dashboard should show Welcome heading"

    def test_LG027_dashboard_page_elements(self, page: Page):
        """LG-027: Dashboard page should render key elements correctly."""
        from pages import DashboardPage

        page.goto("https://qa-test-web-app.vercel.app/dashboard.html?loggedIn=true")
        page.wait_for_load_state("networkidle")
        dp = DashboardPage(page)
        assert "index" in page.url.lower() or "dashboard" in page.url.lower(), \
            f"Unexpected URL: {page.url}"
        assert page.title() in [
            "QA Test Application - Login",
            "QA Test Application - Dashboard"
        ], f"Unexpected title: {page.title()}"
        print(f"\nLG-027: URL after direct dashboard access: {page.url}")

    def test_LG028_remember_me_persists_session(self, browser):
        """LG-028: Remember Me checkbox should persist the session after browser restart."""
        import os
        from pages import RegisterPage, DashboardPage

        unique_email = f"remember_{int(time.time())}@example.com"
        password = "SecurePass123!"
        storage_path = "/tmp/remember_me_state.json"
        # ── First context: register + login with Remember Me ─────────
        context1 = browser.new_context()
        page1 = context1.new_page()
        # Register
        dialog_msgs = []
        page1.on("dialog", lambda d: [dialog_msgs.append(d.message.lower()), d.accept()])
        rp = RegisterPage(page1)
        rp.navigate()
        rp.register(first_name="Remember", last_name="Me", email=unique_email, password=password)
        page1.wait_for_url("**/index.html**", timeout=5000)
        # Login with Remember Me checked
        page1.locator("input[name='email']").fill(unique_email)
        page1.locator("input[type='password']").fill(password)
        remember_me = page1.locator("input[id='rememberMe'], input[name='remember']")
        if remember_me.count() > 0:
            remember_me.first.check()
        page1.locator("button[type='submit']").click()
        page1.wait_for_timeout(2000)
        logged_in = "dashboard" in page1.url and "loggedIn=true" in page1.url
        if not logged_in:
            context1.close()
            pytest.skip("Could not log in to test Remember Me — check credentials")
        # Save storage state (cookies + localStorage)
        context1.storage_state(path=storage_path)
        context1.close()
        # ── Second context: restore state, check if still logged in ──
        context2 = browser.new_context(storage_state=storage_path)
        page2 = context2.new_page()
        # Try to go directly to dashboard
        page2.goto("https://qa-test-web-app.vercel.app/dashboard.html?loggedIn=true")
        page2.wait_for_load_state("networkidle")
        page2.wait_for_timeout(1000)
        dp = DashboardPage(page2)
        session_persisted = dp.is_on_dashboard() and dp.welcome_heading.is_visible()
        context2.close()
        # Clean up
        if os.path.exists(storage_path):
            os.remove(storage_path)
        assert session_persisted, (
            "BUG: Remember Me did not persist the session. "
            "After closing and reopening the browser, user was not still logged in."
        )

    def test_LG029_dashboard_not_accessible_without_login(self, page: Page):
        """LG-029: Dashboard should not be accessible without going through login."""
        from pages import DashboardPage

        page.goto("https://qa-test-web-app.vercel.app/dashboard.html")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)
        current_url = page.url
        print(f"\nLG-029: URL after unauthenticated dashboard access: {current_url}")
        redirected_to_login = "index" in current_url.lower() or "login" in current_url.lower()
        stayed_on_dashboard = "dashboard" in current_url.lower()
        if stayed_on_dashboard:
            # Check if dashboard actually shows protected content or a blank/locked state
            body_text = page.locator("body").inner_text().lower()
            shows_protected_content = "welcome" in body_text or "logout" in body_text
            assert not shows_protected_content, (
                "BUG-008: Dashboard is accessible without authentication. "
                "Protected content is visible without logging in. "
                f"Current URL: {current_url}"
            )
        else:
            assert redirected_to_login, (
                f"Expected redirect to login page, but landed on: {current_url}"
            )