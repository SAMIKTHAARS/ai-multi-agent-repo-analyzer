# test.py — Phase 1 equivalent in Python.
# Based on AWS's official documented pattern using
# bedrock_agentcore.tools.browser_client + Playwright directly.

from playwright.sync_api import sync_playwright, Playwright, BrowserType
from bedrock_agentcore.tools.browser_client import browser_session


def run(playwright: Playwright):
    print("Starting AgentCore browser session (us-east-1)...")

    with browser_session("us-east-1") as client:
        ws_url, headers = client.generate_ws_headers()
        print("Got WebSocket URL, connecting Playwright...")

        chromium: BrowserType = playwright.chromium
        browser = chromium.connect_over_cdp(ws_url, headers=headers)
        print("Connected to AWS-managed Chromium.")

        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()

        print("Navigating to playwright.dev...")
        page.goto("https://playwright.dev")

        title = page.title()
        print(f"Page title: {title}")

        print("Taking screenshot...")
        page.screenshot(path="agentcore-test-screenshot.png")

        print("SUCCESS — saved agentcore-test-screenshot.png")

        browser.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)