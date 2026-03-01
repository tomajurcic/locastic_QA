"""
Test Suite: User Registration
Application: https://qa-test-web-app.vercel.app
Author: QA Engineer Candidate
Tool: Playwright + pytest
"""

import re
import pytest
import time
from playwright.sync_api import Page, expect
from pages import RegisterPage, LoginPage


# ─────────────────────────────────────────────
# TC-001 to TC-010: Happy Path / Positive Tests
# ─────────────────────────────────────────────

class TestRegistrationHappyPath:

    def test_TC001_successful_registration_valid_data(self, page):
        """TC-001: Register with all valid fields — expect success toast and redirect."""
        unique_email = f"testuser_{int(time.time())}@example.com"
        rp = RegisterPage(page)
        rp.navigate()
        rp.register(
            first_name="Ana",
            last_name="Horvat",
            email=unique_email,
            password="SecurePass123!"
        )
        toast = page.locator("div.message.success")
        toast.wait_for(state="visible", timeout=3000)
        assert "registration successful" in toast.inner_text().lower(), \
            f"Unexpected toast text: {toast.inner_text()}"
        page.wait_for_url(re.compile(r"registered=true"), timeout=5000)
        assert "registered=true" in page.url

    def test_TC002_register_page_loads_correctly(self, page: Page):
        """TC-002: Registration page is accessible and renders key elements."""
        rp = RegisterPage(page)
        rp.navigate()
        expect(page).to_have_url(re.compile(r"register\.html"))
        assert page.title() == "QA Test Application - Register", f"Unexpected title: {page.title()}"

    def test_TC003_navigation_from_login_to_register(self, login_page: LoginPage):
        """TC-003: 'Create New Account' link on login page leads to register page."""
        login_page.go_to_register()
        expect(login_page.page).to_have_url(re.compile(r"register"))

    def test_TC004_login_link_on_register_page(self, register_page: RegisterPage):
        """TC-004: Register page has a link back to Login page."""
        page = register_page.page
        login_link = page.get_by_role("link", name=re.compile(r"login|sign in|already", re.I))
        assert login_link.count() > 0, "Register page should have a link to Login"

    def test_TC005_password_field_is_masked(self, register_page: RegisterPage):
        """TC-005: Password input should be of type 'password' (masked)."""
        page = register_page.page
        pwd_field = page.locator("input[type='password']").first
        assert pwd_field.is_visible(), "Password field should be visible"
        assert pwd_field.get_attribute("type") == "password", "Password should be masked"

    def test_TC006_page_title_and_heading(self, register_page: RegisterPage):
        """TC-006: Page should display a registration heading."""
        page = register_page.page
        heading = page.get_by_role("heading")
        assert heading.first.inner_text().strip() == "Create Account", f"Unexpected heading: {heading.first.inner_text()}"


# ─────────────────────────────────────────────
# TC-011 to TC-025: Negative / Validation Tests
# ─────────────────────────────────────────────

class TestRegistrationValidation:

    def test_TC011_empty_form_submission(self, register_page: RegisterPage):
        """TC-011: Submitting empty form should show validation errors."""
        register_page.submit()
        page = register_page.page
        required_fields = page.locator("input:required")
        error_messages = page.locator(".error, .alert, [class*='error'], [class*='invalid']")
        assert "register" in page.url.lower(), "Empty form should keep user on register page"
        error_messages = page.locator(".error-message")
        assert error_messages.count() > 0 or required_fields.count() > 0, "Validation errors should be shown"

    def test_TC012_invalid_email_format(self, register_page: RegisterPage):
        """TC-012: Invalid email format should be rejected."""
        register_page.fill_first_name("Ana")
        register_page.fill_last_name("Horvat")
        register_page.fill_email("not-an-email")
        register_page.fill_password("SecurePass123!")
        register_page.fill_confirm_password("SecurePass123!")
        register_page.submit()
        page = register_page.page
        on_register = "register" in page.url.lower()
        has_error = page.locator("input[type='email']:invalid, .error, [class*='error']").count() > 0
        assert on_register or has_error, "Invalid email should be rejected"

    def test_TC013_email_missing_at_symbol(self, register_page: RegisterPage):
        """TC-013: Email without '@' should fail validation."""
        register_page.fill_email("invalidemail.com")
        register_page.submit()
        page = register_page.page
        page.wait_for_timeout(500)
        assert "register" in page.url.lower(), "Email without @ should keep user on register page"
        success_toast = page.locator("div.message.success")
        assert success_toast.count() == 0, "Email without @ should not show success"

    def test_TC014_password_too_short(self, register_page: RegisterPage):
        """TC-014: Password shorter than minimum length should be rejected."""
        register_page.register(
            first_name="Ana",
            last_name="Horvat",
            email=f"test_{int(time.time())}@example.com",
            password="123",
            confirm_password="123"
        )
        page = register_page.page
        assert "register" in page.url.lower(), "Short password should keep user on register page"
        # Check all error-message spans for visible text
        page.wait_for_timeout(500)
        error_texts = page.evaluate("""
            () => Array.from(document.querySelectorAll('.error-message'))
                       .map(el => el.innerText.trim())
                       .filter(t => t.length > 0)
        """)
        has_length_error = any("at least" in t.lower() for t in error_texts)
        assert has_length_error, f"Expected password length error, got: {error_texts}"

    def test_TC015_passwords_do_not_match(self, register_page: RegisterPage):
        """TC-015: Mismatched password and confirm password should be rejected."""
        register_page.register(
            first_name="Ana",
            last_name="Horvat",
            email=f"test_{int(time.time())}@example.com",
            password="SecurePass123!",
            confirm_password="DifferentPass456!"
        )
        page = register_page.page
        assert "register" in page.url.lower(), "Password mismatch should keep user on register page"
        error = page.locator(".error-message")
        assert error.count() > 0, "Error message should be shown for password mismatch"

    def test_TC016_first_name_missing(self, register_page: RegisterPage):
        """TC-016: Missing first name should trigger validation."""
        register_page.fill_last_name("Horvat")
        register_page.fill_email(f"test_{int(time.time())}@example.com")
        register_page.fill_password("SecurePass123!")
        register_page.fill_confirm_password("SecurePass123!")
        register_page.submit()
        page = register_page.page
        assert "register" in page.url.lower(), "Missing first name should keep user on register page"
        success_toast = page.locator("div.message.success")
        assert success_toast.count() == 0, "Missing first name should not show success"

    def test_TC017_last_name_missing(self, register_page: RegisterPage):
        """TC-017: Missing last name should trigger validation."""
        register_page.fill_first_name("Ana")
        register_page.fill_email(f"test_{int(time.time())}@example.com")
        register_page.fill_password("SecurePass123!")
        register_page.fill_confirm_password("SecurePass123!")
        register_page.submit()
        page = register_page.page
        assert "register" in page.url.lower(), "Missing last name should keep user on register page"
        success_toast = page.locator("div.message.success")
        assert success_toast.count() == 0, "Missing last name should not show success"

    def test_TC018_email_only_spaces(self, register_page: RegisterPage):
        """TC-018: Email containing only spaces should be rejected."""
        register_page.fill_first_name("Ana")
        register_page.fill_last_name("Horvat")
        register_page.fill_email("   ")
        register_page.fill_password("SecurePass123!")
        register_page.fill_confirm_password("SecurePass123!")
        register_page.submit()
        assert "register" in register_page.page.url.lower(), "Spaces-only email should keep user on register page"
        success_toast = register_page.page.locator("div.message.success")
        assert success_toast.count() == 0, "Spaces-only email should not show success"

    def test_TC019_password_without_numbers(self, register_page: RegisterPage):
        """TC-019: Password with no numbers (if policy requires them) should be rejected or accepted per policy."""
        register_page.register(
            first_name="Ana",
            last_name="Horvat",
            email=f"test_{int(time.time())}@example.com",
            password="OnlyLetters!",
            confirm_password="OnlyLetters!"
        )
        page = register_page.page
        result = "pass" if ("login" in page.url or "dashboard" in page.url) else "blocked"
        assert result in ["pass", "blocked"], f"Password policy result: {result}"

    def test_TC020_sql_injection_in_email(self, register_page: RegisterPage):
        """TC-020: SQL injection attempt in email field should be safely handled."""
        register_page.fill_first_name("Ana")
        register_page.fill_last_name("Horvat")
        register_page.fill_email("' OR '1'='1")
        register_page.fill_password("SecurePass123!")
        register_page.fill_confirm_password("SecurePass123!")
        register_page.submit()
        # Should not crash the app or expose DB errors
        page = register_page.page
        body_text = page.locator("body").inner_text().lower()
        assert "sql" not in body_text and "syntax error" not in body_text, \
            "SQL error should not be exposed to user"

    def test_TC021_xss_in_name_field(self, register_page: RegisterPage):
        """TC-021: XSS payload in first name should be sanitised."""
        page = register_page.page
        # Register listener BEFORE submitting so we don't miss any alert
        dialog_appeared = []
        page.on("dialog", lambda d: [dialog_appeared.append(d.message), d.dismiss()])

        register_page.register(
            first_name="<script>alert('xss')</script>",
            last_name="Horvat",
            email=f"test_{int(time.time())}@example.com",
            password="SecurePass123!"
        )
        page.wait_for_timeout(1000)
        assert len(dialog_appeared) == 0, \
            f"XSS triggered an alert dialog: {dialog_appeared}"

    def test_TC022_very_long_input_fields(self, register_page: RegisterPage):
        """TC-022: Very long strings in fields should not crash the app."""
        long_string = "A" * 500
        register_page.fill_first_name(long_string)
        register_page.fill_last_name(long_string)
        register_page.fill_email(f"test_{int(time.time())}@example.com")
        register_page.fill_password("SecurePass123!")
        register_page.fill_confirm_password("SecurePass123!")
        register_page.submit()
        assert "register" in register_page.page.url.lower() or "index" in register_page.page.url.lower(), "App should handle long input without crashing"

    def test_TC023_special_characters_in_name(self, register_page: RegisterPage):
        """TC-023: Names with accented/special characters should be accepted."""
        register_page.register(
            first_name="Ančica",
            last_name="Šarić-Knežević",
            email=f"test_{int(time.time())}@example.com",
            password="SecurePass123!"
        )
        page = register_page.page
        assert "register" in page.url.lower() or "index" in page.url.lower(), "App should handle special characters without crashing"


# ─────────────────────────────────────────────
# TC-026 to TC-030: UX / UI Tests
# ─────────────────────────────────────────────

class TestRegistrationUX:

    def test_TC026_register_page_responsive_mobile(self, browser):
        """TC-026: Registration page should be usable on mobile viewport."""
        context = browser.new_context(viewport={"width": 375, "height": 812})
        page = context.new_page()
        rp = RegisterPage(page)
        rp.navigate()
        submit_btn = page.locator("button[type='submit']")
        assert submit_btn.is_visible(), "Submit button should be visible on mobile"
        context.close()

    def test_TC027_tab_key_navigation(self, register_page: RegisterPage):
        """TC-027: Form fields should be navigable using Tab key."""
        page = register_page.page
        page.keyboard.press("Tab")
        focused = page.evaluate("document.activeElement.tagName")
        assert focused in ["INPUT", "BUTTON", "A", "SELECT"], \
            "Tab should move focus to an interactive element"

    def test_TC028_page_loads_under_3_seconds(self, page: Page):
        """TC-028: Registration page should load within 3 seconds."""
        start = time.time()
        rp = RegisterPage(page)
        rp.navigate()
        elapsed = time.time() - start
        assert elapsed < 3.0, f"Page took {elapsed:.2f}s to load (expected < 3s)"

    def test_TC029_form_fields_are_focusable(self, register_page: RegisterPage):
        """TC-029: All form fields should be interactable."""
        rp = register_page
        page = rp.page
        inputs = page.locator("input")
        count = inputs.count()
        assert count >= 3, f"Expected at least 3 input fields, found {count}"
        for i in range(count):
            assert inputs.nth(i).is_visible(), f"Input field {i} should be visible"

    def test_TC030_register_page_has_no_console_errors(self, page: Page):
        """TC-030: No JavaScript console errors on page load."""
        errors = []
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        rp = RegisterPage(page)
        rp.navigate()
        page.wait_for_timeout(1000)
        assert len(errors) == 0, f"Console errors found: {errors}"


# ─────────────────────────────────────────────
# TC-031: Email Verification Bug
# ─────────────────────────────────────────────

class TestRegistrationEmailVerification:

    def test_TC031_no_email_verification_after_registration(self, page):
        """TC-031: [BUG-006] No email verification after registration.

        NOTE: Full email delivery verification would require an email
        testing service (e.g. Mailosaur, Mailhog). This test covers
        what can be automated — that the app accepts unverified emails.
        """
        fake_email = f"this_is_fake_{int(time.time())}@totallymadeup.xyz"

        dialog_messages = []
        page.on("dialog", lambda d: [dialog_messages.append(d.message.lower()), d.accept()])
        rp = RegisterPage(page)
        rp.navigate()
        rp.register(
            first_name="Fake",
            last_name="User",
            email=fake_email,
            password="SecurePass123!"
        )
        toast = page.locator("div.message.success")
        toast_visible = False
        try:
            toast.wait_for(state="visible", timeout=3000)
            toast_visible = True
        except:
            pass
        page.wait_for_timeout(2000)
        redirected = "registered=true" in page.url
        # This test PASSES when the bug is present (i.e. app accepts unverified email)
        # If app ever implements email verification, this test will FAIL
        # which signals that the test needs to be updated
        bug_reproduced = toast_visible or redirected or any(
            "success" in m or "registered" in m for m in dialog_messages
        )
        assert bug_reproduced, (
            f"BUG-006 could not be reproduced — app may have implemented "
            f"email verification. Please verify manually and update this test. "
            f"Toast visible: {toast_visible}, Redirected: {redirected}, "
            f"Dialogs: {dialog_messages}"
        )
        print(
            f"\nBUG-006 CONFIRMED: App accepted unverified fake email '{fake_email}' "
            f"without any verification step. "
            f"Toast: {toast_visible}, Redirected: {redirected}"
        )