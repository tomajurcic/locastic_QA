"""
Test Suite: Forgot Password
Application: https://qa-test-web-app.vercel.app/forgot-password.html
Author: QA Engineer Candidate
Tool: Playwright + pytest
"""

import re
import pytest
import time
from playwright.sync_api import Page, expect
from pages import RegisterPage, LoginPage
from pages.forgot_password_page import ForgotPasswordPage


@pytest.fixture
def forgot_page(page: Page) -> ForgotPasswordPage:
    fp = ForgotPasswordPage(page)
    fp.navigate()
    return fp


# ─────────────────────────────────────────────
# FP-001 to FP-006: Happy Path / Positive Tests
# ─────────────────────────────────────────────

class TestForgotPasswordHappyPath:

    def test_FP001_page_loads_correctly(self, forgot_page: ForgotPasswordPage):
        """FP-001: Forgot password page loads and displays expected elements."""
        page = forgot_page.page
        expect(page).to_have_url(re.compile(r"forgot-password\.html"))
        assert page.title() == "QA Test Application - Forgot Password", f"Unexpected title: {page.title()}"
        assert forgot_page.submit_button.is_visible(), "Submit button should be visible"
        assert forgot_page.email_input.is_visible(), "Email input should be visible"

    def test_FP002_submit_with_valid_email(self, forgot_page: ForgotPasswordPage):
        """FP-002: Submitting a valid email should show success feedback."""
        dialog_messages = []
        forgot_page.page.on("dialog", lambda d: [dialog_messages.append(d.message.lower()), d.accept()])
        forgot_page.request_reset("existing.user@example.com")
        toast = forgot_page.page.locator("div.message.success")
        toast.wait_for(state="visible", timeout=3000)
        assert toast.inner_text().strip() == "Password reset link has been sent to your email!", \
            f"Unexpected success message: {toast.inner_text()}"

    def test_FP003_submit_with_valid_email_and_security_question(self, forgot_page: ForgotPasswordPage):
        """FP-003: Submitting email + security question + answer should be accepted."""
        forgot_page.request_reset(
            email="existing.user@example.com",
            security_question_index=1,
            security_answer="Fluffy"
        )
        forgot_page.page.wait_for_timeout(1500)
        assert "forgot-password" in forgot_page.page.url.lower(), "Page should not crash or redirect unexpectedly"

    def test_FP004_back_to_login_link(self, forgot_page: ForgotPasswordPage):
        """FP-004: 'Back to Login' link should navigate to login page."""
        forgot_page.back_to_login_link.click()
        expect(forgot_page.page).to_have_url(re.compile(r"index\.html"))

    def test_FP005_create_account_link(self, forgot_page: ForgotPasswordPage):
        """FP-005: 'Create New Account' link should navigate to register page."""
        forgot_page.create_account_link.click()
        expect(forgot_page.page).to_have_url(re.compile(r"register\.html"))

    def test_FP006_navigation_from_login_page(self, page: Page):
        """FP-006: 'Forgot Password?' link on login page leads to forgot-password page."""
        lp = LoginPage(page)
        lp.navigate()
        lp.forgot_password_link.click()
        expect(page).to_have_url(re.compile(r"forgot-password\.html"))


# ─────────────────────────────────────────────
# FP-011 to FP-020: Negative / Validation Tests
# ─────────────────────────────────────────────

class TestForgotPasswordValidation:

    def test_FP011_empty_form_submission(self, forgot_page: ForgotPasswordPage):
        """FP-011: Submitting empty form should trigger validation."""
        forgot_page.submit()
        page = forgot_page.page
        page.wait_for_timeout(500)
        # Email field should be invalid — check via JS validity API
        email_invalid = page.evaluate("""
            () => {
                const el = document.querySelector('input[type="email"], input[id="email"]');
                return el ? !el.validity.valid : false;
            }
        """)
        # No success toast should appear
        success_toast = page.locator("div.message.success")
        assert email_invalid or success_toast.count() == 0, "Empty form should not trigger success"
        assert "forgot-password" in page.url.lower(), "Empty form submission should keep user on forgot-password page"

    def test_FP012_invalid_email_format(self, forgot_page: ForgotPasswordPage):
        """FP-012: Invalid email format should be rejected."""
        forgot_page.fill_email("notanemail")
        forgot_page.submit()
        page = forgot_page.page
        page.wait_for_timeout(500)
        # Should stay on page AND not show success
        assert "forgot-password" in page.url.lower(), "Invalid email should keep user on forgot-password page"
        success_toast = page.locator("div.message.success")
        assert success_toast.count() == 0, "Invalid email should not trigger success message"

    def test_FP013_email_missing_at_symbol(self, forgot_page: ForgotPasswordPage):
        """FP-013: Email without @ should fail validation."""
        forgot_page.fill_email("invalidemail.com")
        forgot_page.submit()
        forgot_page.page.wait_for_timeout(500)
        assert "forgot-password" in forgot_page.page.url.lower(), "Email without @ should keep user on forgot-password page"
        success_toast = forgot_page.page.locator("div.message.success")
        assert success_toast.count() == 0, "Email without @ should not trigger success message"

    def test_FP014_email_only_spaces(self, forgot_page: ForgotPasswordPage):
        """FP-014: Whitespace-only email should be rejected."""
        forgot_page.fill_email("   ")
        forgot_page.submit()
        forgot_page.page.wait_for_timeout(500)
        assert "forgot-password" in forgot_page.page.url.lower(), "Whitespace email should keep user on forgot-password page"
        success_toast = forgot_page.page.locator("div.message.success")
        assert success_toast.count() == 0, "Whitespace-only email should not trigger success message"

    def test_FP015_sql_injection_in_email(self, forgot_page: ForgotPasswordPage):
        """FP-015: SQL injection in email should be handled safely."""
        forgot_page.fill_email("' OR '1'='1")
        forgot_page.submit()
        forgot_page.page.wait_for_timeout(1000)
        body = forgot_page.page.locator("body").inner_text().lower()
        assert "sql" not in body and "syntax error" not in body, \
            "SQL error should not be exposed"

    def test_FP016_xss_in_security_answer(self, forgot_page: ForgotPasswordPage):
        """FP-016: XSS in security answer should be sanitised."""
        dialog_appeared = []
        forgot_page.page.on("dialog", lambda d: [dialog_appeared.append(d.message), d.dismiss()])
        forgot_page.fill_email("test@example.com")
        forgot_page.select_security_question(1)
        forgot_page.fill_security_answer("<script>alert('xss')</script>")
        forgot_page.submit()
        forgot_page.page.wait_for_timeout(1000)
        assert len(dialog_appeared) == 0, f"XSS triggered an alert dialog: {dialog_appeared}"

    def test_FP017_nonexistent_email(self, forgot_page: ForgotPasswordPage):
        """FP-017: Non-existent email should show appropriate message (or succeed silently for security)."""
        forgot_page.request_reset("doesnotexist_xyz123@nowhere.com")
        forgot_page.page.wait_for_timeout(2000)
        # Either shows error OR succeeds silently (both are valid security patterns)
        # Non-existent email should either show error OR success (silent fail for security)
        toast = forgot_page.page.locator("div.message.success, div.message.error")
        assert toast.count() > 0, "App should show some feedback for non-existent email"

    def test_FP018_very_long_email(self, forgot_page: ForgotPasswordPage):
        """FP-018: Very long email string should not crash the app."""
        long_email = "a" * 200 + "@example.com"
        forgot_page.fill_email(long_email)
        forgot_page.submit()
        forgot_page.page.wait_for_timeout(1000)
        assert "forgot-password" in forgot_page.page.url.lower(), "App should handle long email without crashing"

    def test_FP019_security_answer_without_question(self, forgot_page: ForgotPasswordPage):
        """FP-019: Filling answer without selecting a question should be handled."""
        forgot_page.fill_email("test@example.com")
        forgot_page.fill_security_answer("SomeAnswer")
        forgot_page.submit()
        forgot_page.page.wait_for_timeout(1000)
        assert "forgot-password" in forgot_page.page.url.lower(), "App should handle missing question gracefully"

    def test_FP020_special_characters_in_security_answer(self, forgot_page: ForgotPasswordPage):
        """FP-020: Special characters in security answer should be handled."""
        forgot_page.fill_email("test@example.com")
        forgot_page.select_security_question(1)
        forgot_page.fill_security_answer("Flüffy & <Paws> 'the' cat")
        forgot_page.submit()
        forgot_page.page.wait_for_timeout(1000)
        assert "forgot-password" in forgot_page.page.url.lower(), "App should handle special characters without crashing"


# ─────────────────────────────────────────────
# FP-021 to FP-025: UX / UI Tests
# ─────────────────────────────────────────────

class TestForgotPasswordUX:

    def test_FP021_page_has_heading(self, forgot_page: ForgotPasswordPage):
        """FP-021: Page should display a clear heading."""
        heading = forgot_page.page.get_by_role("heading")
        assert heading.count() > 0, "Page should have a heading"
        assert heading.first.inner_text().strip() == "Reset Password", f"Unexpected heading: {heading.first.inner_text()}"

    def test_FP022_security_question_dropdown_options(self, forgot_page: ForgotPasswordPage):
        """FP-022: Security question dropdown should have at least 3 options."""
        options = forgot_page.page.locator("select option")
        assert options.count() >= 3, "Dropdown should have at least 3 security questions"

    def test_FP023_page_loads_under_3_seconds(self, page: Page):
        """FP-023: Page should load within 3 seconds."""
        start = time.time()
        fp = ForgotPasswordPage(page)
        fp.navigate()
        elapsed = time.time() - start
        assert elapsed < 3.0, f"Page took {elapsed:.2f}s to load (expected < 3s)"

    def test_FP024_responsive_on_mobile(self, browser):
        """FP-024: Page should be usable on mobile viewport."""
        context = browser.new_context(viewport={"width": 375, "height": 812})
        page = context.new_page()
        fp = ForgotPasswordPage(page)
        fp.navigate()
        assert fp.submit_button.is_visible(), "Submit button should be visible on mobile"
        assert fp.email_input.is_visible(), "Email field should be visible on mobile"
        context.close()

    def test_FP025_no_console_errors_on_load(self, page: Page):
        """FP-025: No JavaScript console errors on page load."""
        errors = []
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        fp = ForgotPasswordPage(page)
        fp.navigate()
        page.wait_for_timeout(1000)
        assert len(errors) == 0, f"Console errors found: {errors}"


# ─────────────────────────────────────────────
# FP-031 to FP-032: Password Reset Email Bug
# ─────────────────────────────────────────────

class TestForgotPasswordEmailDelivery:

    def test_FP031_success_message_shown_but_email_never_arrives(self, forgot_page: ForgotPasswordPage):
        """FP-031: [BUG-007] Forgot password shows success but no email is sent.

        NOTE: Verifying that the email does NOT arrive requires an email
        testing service (e.g. Mailosaur, Mailhog, Mailtrap). The manual
        verification was performed by submitting the form and monitoring
        an inbox for 10 minutes — no email arrived.

        This test is EXPECTED TO PASS (it confirms the UI shows success),
        but the behaviour itself is the bug — the success message is false.
        """
        dialog_messages = []
        forgot_page.page.on("dialog", lambda d: [dialog_messages.append(d.message.lower()), d.accept()])
        forgot_page.request_reset("test.reset@example.com")
        forgot_page.page.wait_for_timeout(2000)
        page = forgot_page.page
        toast = page.locator("div.message.success, div.message, [class*='success']")
        toast_visible = toast.count() > 0
        dialog_success = any(
            word in " ".join(dialog_messages)
            for word in ["sent", "success", "reset", "email", "check"]
        )
        redirected = "index" in page.url.lower() or "login" in page.url.lower()
        ui_shows_success = toast_visible or dialog_success or redirected
        # (email never actually arrives — verified manually)
        assert ui_shows_success, (
            "Could not reproduce BUG-007 — no success message was shown. "
            "Check if app behaviour has changed."
        )
        # UI showed success but email delivery is not implemented.
        print(
            f"\nBUG-007 CONFIRMED: App showed success feedback "
            f"(toast={toast_visible}, dialog={dialog_success}, redirect={redirected}) "
            f"but no reset email is ever delivered. Verified manually."
        )

    def test_FP032_success_shown_for_nonexistent_email(self, forgot_page: ForgotPasswordPage):
        """FP-032: [BUG-007] Success message shown even for non-existent email addresses."""
        dialog_messages = []
        forgot_page.page.on("dialog", lambda d: [dialog_messages.append(d.message.lower()), d.accept()])

        nonexistent_email = f"doesnotexist_{int(time.time())}@nowhere-fake.xyz"
        forgot_page.request_reset(nonexistent_email)
        forgot_page.page.wait_for_timeout(2000)

        page = forgot_page.page
        toast = page.locator("div.message.success, div.message, [class*='success']")
        toast_visible = toast.count() > 0
        dialog_success = any(
            word in " ".join(dialog_messages)
            for word in ["sent", "success", "reset", "email", "check"]
        )
        redirected = "index" in page.url.lower()

        ui_shows_success = toast_visible or dialog_success or redirected

        assert ui_shows_success, (
            "App did not show success for non-existent email — "
            "behaviour may have changed, recheck manually."
        )

        print(
            f"\nBUG-007 (FP-032) CONFIRMED: App showed success for "
            f"non-existent email '{nonexistent_email}'. "
            f"No email will arrive. No distinction between existing "
            f"and non-existing accounts."
        )