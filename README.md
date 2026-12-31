# CAPTCHA solver for Python - CapBypass SDK

[![PyPI version](https://img.shields.io/pypi/v/capbypass-sdk.svg)](https://pypi.org/project/capbypass-sdk/)
[![Python versions](https://img.shields.io/pypi/pyversions/capbypass-sdk.svg)](https://pypi.org/project/capbypass-sdk/)
[![Downloads](https://pepy.tech/badge/capbypass-sdk)](https://pepy.tech/project/capbypass-sdk)
[![GitHub stars](https://img.shields.io/github/stars/CapBypass-Development/capbypass-sdk-python.svg)](https://github.com/CapBypass-Development/capbypass-sdk-python)

Python captcha solver for Cloudflare Turnstile, reCAPTCHA v3, reCAPTCHA v3 Enterprise, AWS WAF, GeeTest and CaptchaFox. Official SDK of the [CapBypass captcha solver API](https://capbypass.pro). It works with Requests, Playwright, Selenium and Scrapy.

## Features

- ✨ Simple `solve()` method with auto-polling (first poll after 1 s, then every 1-3 s)
- 🎯 Advanced `createTask()` + `getTaskResult()` for granular control
- 💰 `getBalance()` to check account balance
- 🔄 Automatic retry logic for network failures
- 🛡️ Comprehensive error handling
- 📝 Type hints for better IDE support
- 🧪 100% test coverage

## Supported CAPTCHA Types

| CAPTCHA | Task type | Guide |
|---------|-----------|-------|
| Cloudflare Turnstile | `TurnstileTaskProxyLess` | [Turnstile solver](https://capbypass.pro/turnstile-solver) |
| reCAPTCHA v3 | `ReCaptchaV3TaskProxyLess` | [reCAPTCHA solver](https://capbypass.pro/recaptcha-solver) |
| reCAPTCHA v3 Enterprise | `ReCaptchaV3EnterpriseTaskProxyLess` | [reCAPTCHA solver](https://capbypass.pro/recaptcha-solver) |
| AWS WAF | `AntiAwsWafTaskProxyLess` | [AWS WAF solver](https://capbypass.pro/aws-waf-solver) |
| GeeTest v3 and v4 | `GeetestTaskProxyLess` | [GeeTest solver](https://capbypass.pro/geetest-solver) |
| CaptchaFox | `CaptchaFoxTaskProxyLess` | [CaptchaFox solver](https://capbypass.pro/captchafox-solver) |

## Installation

```bash
pip install capbypass-sdk
```

## Quick Start

```python
from capbypass import CapBypass

# Initialize client
client = CapBypass(api_key="your-api-key")
# Or use environment variable: export CAPBYPASS_API_KEY="your-key"

# Solve Cloudflare Turnstile (auto-polling)
solution = client.solve({
    "type": "TurnstileTaskProxyLess",
    "websiteURL": "https://example.com/login",
    "websiteKey": "0x4AAAAAAAxxxxxxxxxxxxxx",
})

print(solution["token"])
```

## Advanced Usage

### Granular Control

```python
# Create task
task_id = client.createTask({
    "type": "ReCaptchaV3TaskProxyLess",
    "websiteURL": "https://example.com",
    "websiteKey": "site-key",
    "pageAction": "login",
})

# Poll for result. getTaskResult does not wait by itself: wait 1 second after
# createTask, then 1 to 3 seconds between calls (not faster), until the task is
# ready or failed, and give up after your own deadline.
import time
deadline = time.monotonic() + 120
time.sleep(1)
while True:
    result = client.getTaskResult(task_id)
    if result["status"] == "ready":
        print(result["solution"])
        break
    if result["status"] == "failed":
        raise RuntimeError(result.get("errorDescription", "Task failed"))
    if time.monotonic() > deadline:
        raise TimeoutError("Task not ready in time")
    time.sleep(2)
```

### Check Balance

```python
balance = client.getBalance()
print(f"Balance: ${balance:.4f}")
```

### Cloudflare Turnstile

`websiteURL` and `websiteKey` are required. `action` (1 to 32 characters of `A-Z a-z 0-9 _ -`) and `cData` (1 to 255 characters of the same set) are optional and replace the page's `data-action` / `data-cdata`. The solution holds `token` (the `cf-turnstile-response` value) and `timing.solveMs`; Turnstile returns no `userAgent`.

```python
solution = client.solve({
    "type": "TurnstileTaskProxyLess",
    "websiteURL": "https://example.com/login",
    "websiteKey": "0x4AAAAAAAxxxxxxxxxxxxxx",
})
token = solution["token"]
```

With your own proxy (`TurnstileTask` requires one): a single `http(s)` URL in the `proxy` field, no `socks`:

```python
solution = client.solve({
    "type": "TurnstileTask",
    "websiteURL": "https://example.com/login",
    "websiteKey": "0x4AAAAAAAxxxxxxxxxxxxxx",
    "action": "login",
    "cData": "session-42",
    "proxy": "http://user:pass@host:port",
})
```

### With Proxy

Every task type with a proxy (the non-ProxyLess variants) takes it as one string in the `proxy` field. The SDK sends it unchanged; the API validates it when the task is created, before anything is billed. Supported protocols: `http`, `https`, `socks4`, `socks5` (`http` when omitted). Some task types accept `http(s)` proxies only, as their page says (Turnstile and Cloudflare, for example).

| Form | Pattern |
|------|---------|
| URL | `protocol://user:pass@host:port` |
| Colon | `host:port:user:pass` or `host:port` |
| Protocol + colon | `protocol:host:port:user:pass` or `protocol:host:port` |

Send only the proxy itself: no spaces or other text (a whole line copied from a proxy list is refused), a port from 1 to 65535, and percent-encode any `@`, `/`, `:`, `#` or `?` in the user or password of the URL form. The host must be public. A malformed proxy is refused with `ERROR_PROXY_FORMAT` (`ValidationError`) and an internal or reserved address with `ERROR_BLOCKED_TARGET` (`ValidationError`). See [Proxy Format](https://capbypass.pro/docs/api-reference#proxy-format) in the API reference.

```python
solution = client.solve({
    "type": "ReCaptchaV3Task",
    "websiteURL": "https://example.com",
    "websiteKey": "site-key",
    "pageAction": "login",
    "proxy": "http://username:password@proxy.example.com:8080",
})
```

### Error Handling

```python
from capbypass import CapBypass
from capbypass.errors import (
    AuthenticationError,
    InsufficientBalanceError,
    TimeoutError,
)

try:
    solution = client.solve(task)
except AuthenticationError:
    print("Invalid API key")
except InsufficientBalanceError:
    print("Insufficient balance")
except TimeoutError:
    print("Task timed out")
```

## Documentation

- [Python SDK guide](https://capbypass.pro/docs/sdks/python)
- [API reference](https://capbypass.pro/docs/api-reference)
- [Errors and retries](https://capbypass.pro/docs/errors)
- [Limits and queueing](https://capbypass.pro/docs/limits)
- [Move from 2Captcha](https://capbypass.pro/2captcha-alternatives#migrate)
- [Move from CapSolver](https://capbypass.pro/capsolver-alternatives#switch)

## Examples

Set `CAPBYPASS_API_KEY`, then run any file in [examples/](examples/):

- [turnstile_requests.py](examples/turnstile_requests.py) - Turnstile solver with Requests: find the sitekey, solve, submit the form
- [turnstile_playwright.py](examples/turnstile_playwright.py) - Turnstile solver with Playwright
- [turnstile.py](examples/turnstile.py) - Turnstile solver, shortest version
- [recaptcha_v3.py](examples/recaptcha_v3.py) - reCAPTCHA v3 solver
- [aws_waf.py](examples/aws_waf.py) - AWS WAF solver

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linter
ruff check .

# Run type checker
mypy src/
```

## License

MIT

## Support

- [Website](https://capbypass.pro)
- [Documentation](https://capbypass.pro/docs/sdks/python)
- [Dashboard / Sign up](https://capbypass.pro/signup)
- [Pricing](https://capbypass.pro/pricing)
- [Discord](https://discord.gg/8WJsPKCGXN)
- Issues: https://github.com/CapBypass-Development/capbypass-sdk-python/issues
