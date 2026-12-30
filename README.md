# python-notes

Python for operations work: small, readable scripts and the habits that make them safe to run. Standard library only, so they run on any server with Python 3.8+.

## Contents

| File | What it does |
|---|---|
| [log_summary.py](log_summary.py) | Counts log levels and the most frequent error messages in a log file |
| [http_health_check.py](http_health_check.py) | Checks a list of URLs and exits non-zero if any fail (usable in cron or CI) |

## Run them

~~~bash
python3 log_summary.py /var/log/app/app.log --top 5
python3 http_health_check.py https://example.com https://example.org/health --timeout 5
echo $?     # 0 = all healthy, 1 = at least one failed
~~~

## Notes to self

**Project setup**

~~~bash
python3 -m venv .venv && source .venv/bin/activate
pip install requests
pip freeze > requirements.txt
~~~

**Patterns I use often**

~~~python
# Read a big file line by line (does not load it all into memory)
with open("app.log", encoding="utf-8", errors="replace") as f:
    for line in f:
        ...

# Count things
from collections import Counter
counts = Counter(level for level in levels)
print(counts.most_common(5))

# Run a command and capture the output
import subprocess
result = subprocess.run(["df", "-h"], capture_output=True, text=True, check=True)
print(result.stdout)

# Read config from the environment, not from the code
import os
timeout = int(os.environ.get("TIMEOUT", "10"))
~~~

**Script habits**

- Use `argparse` so the script documents itself with `--help`.
- Return a meaningful exit code (`sys.exit(1)` on failure) so cron, CI and monitoring can react.
- Use the `logging` module instead of `print` for anything that runs unattended.
- Set timeouts on every network call. The default is to wait forever.
- Never hard-code passwords or tokens. Read them from environment variables or a secret store.
- Use `pathlib` for paths and `with` for files and connections.

## Learning list

- [ ] `requests` and `httpx` with retries
- [ ] `pytest` for small scripts
- [ ] Parsing JSON and YAML configuration
- [ ] Talking to REST APIs, pagination and rate limits
