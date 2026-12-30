#!/usr/bin/env python3
"""Check one or more URLs and exit with 1 if any of them is unhealthy.

Healthy = HTTP status below 400 within the timeout. Standard library only.
"""
import argparse
import sys
import time
import urllib.error
import urllib.request


def check(url: str, timeout: float):
    """Return (ok, detail) for one URL."""
    started = time.monotonic()
    request = urllib.request.Request(url, headers={"User-Agent": "health-check/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            elapsed_ms = (time.monotonic() - started) * 1000
            return response.status < 400, f"HTTP {response.status} in {elapsed_ms:.0f} ms"
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        return False, f"failed: {reason}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("urls", nargs="+", help="URLs to check")
    parser.add_argument("--timeout", type=float, default=5.0, help="seconds per request")
    args = parser.parse_args()

    failures = 0
    for url in args.urls:
        ok, detail = check(url, args.timeout)
        print(f"{'OK  ' if ok else 'FAIL'} {url}  {detail}")
        failures += 0 if ok else 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
