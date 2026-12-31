"""Turnstile solver with Requests: find the sitekey, solve, submit the form.

Usage: CAPBYPASS_API_KEY=... python examples/turnstile_requests.py https://your-site.com/login
"""

import re
import sys

import requests

from capbypass import CapBypass


def find_sitekey(html: str) -> str:
    match = re.search(r'data-sitekey="(0x[\w-]+)"', html)
    if not match:
        raise SystemExit("No data-sitekey in the HTML, look for turnstile.render() in the scripts")
    return match.group(1)


def main(url: str) -> None:
    client = CapBypass()
    session = requests.Session()
    sitekey = find_sitekey(session.get(url, timeout=30).text)

    solution = client.solve({
        "type": "TurnstileTaskProxyLess",
        "websiteURL": url,
        "websiteKey": sitekey,
    })

    # Replace with the fields of your own form.
    response = session.post(
        url,
        data={"email": "you@example.com", "cf-turnstile-response": solution["token"]},
        timeout=30,
    )
    print(f"Form answered HTTP {response.status_code}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
