"""
test_login.py — quick manual test of dismiss_popups() and perform_login()
against a real site, using AgentCore Browser.
"""

from playwright.sync_api import sync_playwright, Playwright, BrowserType
from bedrock_agentcore.tools.browser_client import browser_session

from frontend_agent import dismiss_popups, perform_login


def run(playwright: Playwright):
    with browser_session("us-east-1") as client:
        ws_url, headers = client.generate_ws_headers()

        chromium: BrowserType = playwright.chromium
        browser = chromium.connect_over_cdp(ws_url, headers=headers)

        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()

        # Change this to a real test login page when ready —
        # for now just confirming dismiss_popups() runs without errors
        # on a page that has no login form (so perform_login should
        # safely print "No login form detected" rather than crashing).
        print("Navigating...")
        page.goto("https://playwright.dev")

        print("Dismissing popups (if any)...")
        dismiss_popups(page)

        print("Attempting login (expect 'no login form' on this page)...")
        perform_login(page, {"username": "test@example.com", "password": "testpass"})

        page.screenshot(path="test-login-screenshot.png")
        print("Done — saved test-login-screenshot.png")

        browser.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
