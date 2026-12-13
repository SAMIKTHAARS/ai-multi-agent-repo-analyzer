"""
frontend_agent.py — Phase 2: porting agent.js's helper functions to Python,
using AgentCore Browser (via Playwright's sync API) instead of local Chromium.

This file currently contains just the two self-contained pieces:
  - dismiss_popups()
  - perform_login()

The AI decision loop and S3 upload logic will be added next.
"""

from playwright.sync_api import Page


# ===============================
# CLOSE POPUPS
# ===============================
def dismiss_popups(page: Page) -> bool:
    """
    Mirrors agent.js's dismissPopups(): looks for common
    cookie/consent banner buttons and clicks the first one found.
    """
    selectors = ['text="Accept"', 'text="Accept All"', 'text="Close"']

    for selector in selectors:
        try:
            element = page.locator(selector).first
            if element.is_visible():
                element.click()
                return True
        except Exception:
            pass

    return False


# ===============================
# LOGIN
# ===============================
def perform_login(page: Page, credentials: dict) -> None:
    """
    Mirrors agent.js's performLogin(): finds a username/email field
    and password field using broad selectors, fills them, and submits.

    credentials: { "username": "...", "password": "..." }
    """
    username = credentials.get("username", "")
    password = credentials.get("password", "")

    print("Username:", username)
    print("Password exists:", bool(password))

    if not username or not password:
        print("No credentials provided")
        return

    print("Checking for login form...")

    user_field = page.locator(
        'input[type="email"], '
        'input[name*="email"], '
        'input[name*="user"], '
        'input[id*="user"], '
        'input[id*="email"], '
        'input[type="text"]'
    ).first

    pass_field = page.locator('input[type="password"]').first

    has_user = _safe_is_visible(user_field)
    has_pass = _safe_is_visible(pass_field)

    if not has_user or not has_pass:
        print("No login form detected")
        return

    print("Login form detected")

    user_field.fill(username)
    pass_field.fill(password)

    login_button = page.locator(
        'button[type="submit"], '
        'input[type="submit"], '
        'button:has-text("Sign in"), '
        'button:has-text("Login"), '
        'button:has-text("Log in")'
    ).first

    if _safe_is_visible(login_button):
        login_button.click()
        page.wait_for_timeout(5000)

        print("URL after submit:", page.url)

        try:
            page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        print("Login submitted")


def _safe_is_visible(locator) -> bool:
    """Helper: is_visible() that returns False instead of raising
    if the element doesn't exist at all (mirrors agent.js's
    `.catch(() => false)` pattern)."""
    try:
        return locator.is_visible()
    except Exception:
        return False