from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # ── Page titles ──────────────────────────────────────────────
    for url, name in [
        ("https://qa-test-web-app.vercel.app/index.html", "Login"),
        ("https://qa-test-web-app.vercel.app/register.html", "Register"),
        ("https://qa-test-web-app.vercel.app/forgot-password.html", "Forgot Password"),
        ("https://qa-test-web-app.vercel.app/dashboard.html?loggedIn=true", "Dashboard"),
    ]:
        page.goto(url)
        page.wait_for_load_state("networkidle")
        print(f"{name} title: '{page.title()}'")
        h1 = page.locator("h1").first
        h2 = page.locator("h2").first
        if h1.count() > 0: print(f"  h1: '{h1.inner_text().strip()}'")
        if h2.count() > 0: print(f"  h2: '{h2.inner_text().strip()}'")

    print("\n── Registration error messages ──")
    # Submit empty form
    page.goto("https://qa-test-web-app.vercel.app/register.html")
    page.wait_for_load_state("networkidle")
    page.locator("button[type='submit']").click()
    page.wait_for_timeout(1000)
    errors = page.locator("[class*='error'], [class*='invalid'], [class*='message']")
    for i in range(errors.count()):
        el = errors.nth(i)
        txt = el.inner_text().strip()
        cls = el.get_attribute("class")
        if txt:
            print(f"  class='{cls}' text='{txt}'")

    print("\n── Registration: wrong passwords ──")
    page.goto("https://qa-test-web-app.vercel.app/register.html")
    page.wait_for_load_state("networkidle")
    page.locator("input[id='firstName']").fill("Ana")
    page.locator("input[id='lastName']").fill("Horvat")
    page.locator("input[id='email']").fill("test@example.com")
    page.locator("input[id='phone']").fill("091123456")
    page.locator("input[id='address']").fill("Test 1")
    page.locator("input[id='city']").fill("Zagreb")
    page.locator("input[id='zipCode']").fill("10000")
    page.locator("input[id='password']").fill("abc")
    page.locator("input[id='confirmPassword']").fill("xyz")
    page.locator("input[id='terms']").check()
    page.locator("button[type='submit']").click()
    page.wait_for_timeout(1000)
    errors = page.locator("[class*='error'], [class*='message']")
    for i in range(errors.count()):
        el = errors.nth(i)
        txt = el.inner_text().strip()
        cls = el.get_attribute("class")
        if txt:
            print(f"  class='{cls}' text='{txt}'")

    print("\n── Login error messages ──")
    page.goto("https://qa-test-web-app.vercel.app/index.html")
    page.wait_for_load_state("networkidle")

    # Wrong credentials
    dialog_msgs = []
    page.on("dialog", lambda d: [dialog_msgs.append(d.message), d.accept()])
    page.locator("input[name='email']").fill("wrong@example.com")
    page.locator("input[type='password']").fill("WrongPass123!")
    page.locator("button[type='submit']").click()
    page.wait_for_timeout(1500)
    errors = page.locator("[class*='error'], [class*='message'], div.message")
    for i in range(errors.count()):
        el = errors.nth(i)
        txt = el.inner_text().strip()
        cls = el.get_attribute("class")
        if txt:
            print(f"  class='{cls}' text='{txt}'")
    if dialog_msgs:
        print(f"  dialog: {dialog_msgs}")

    print("\n── Forgot password success message ──")
    page.goto("https://qa-test-web-app.vercel.app/forgot-password.html")
    page.wait_for_load_state("networkidle")
    page.locator("input").first.fill("test@example.com")
    page.locator("button[type='submit']").click()
    page.wait_for_timeout(1500)
    msgs = page.locator("div.message, [class*='message'], [class*='success']")
    for i in range(msgs.count()):
        el = msgs.nth(i)
        txt = el.inner_text().strip()
        cls = el.get_attribute("class")
        if txt:
            print(f"  class='{cls}' text='{txt}'")
    print(f"  URL after submit: {page.url}")

    browser.close()
    print("\nDone!")
