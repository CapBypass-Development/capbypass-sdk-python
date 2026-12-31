"""Turnstile solver with Playwright: find the sitekey, solve, submit the form.

Setup: pip install playwright && playwright install chromium
Usage: CAPBYPASS_API_KEY=... python examples/turnstile_playwright.py https://your-site.com/login
"""

import sys

from playwright.sync_api import sync_playwright

from capbypass import CapBypass


def main(url: str) -> None:
    client = CapBypass()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url)

        solution = client.solve({
            "type": "TurnstileTaskProxyLess",
            "websiteURL": url,
            "websiteKey": page.locator("[data-sitekey]").first.get_attribute("data-sitekey"),
        })

        # Fill the hidden field the widget would have filled.
        page.locator('[name="cf-turnstile-response"]').first.evaluate(
            "(field, token) => { field.value = token }", solution["token"]
        )
        page.click("button[type=submit]")
        page.wait_for_load_state()
        print(f"Now on {page.url}")
        browser.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
