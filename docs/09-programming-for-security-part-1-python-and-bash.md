# 09 - Programming for Security - Part 1 of 3: Language choice, Python and Bash

[09 - Programming for Security hub](./09-programming-for-security.md) · **Part 1 of 3: Language choice, Python and Bash** · [Part 2](./09-programming-for-security-part-2-powershell-js-go-c.md)

> Covers sections 1-3: Choosing a language, Python, Bash.

## Learning outcomes

By the end of this part you should be able to:

- Choose a language based on the task and the target environment.
- Write a Python script that parses input, handles errors, and sets an exit status.
- Write a Bash script with strict mode and safe quoting.
- Explain why a shell pipeline can fail silently and how to detect it.

---

<a id="which-language"></a>

## 1. Which language, when

| Language | Security use cases | Why |
| --- | --- | --- |
| **Python** | Automation, log parsing, PoCs, API clients, CTF tooling | Fast to write, huge library ecosystem |
| **Bash** | Quick automation on Linux, glue between CLI tools | Present everywhere, ideal for pipelines |
| **PowerShell** | Windows enumeration, AD tasks, incident response | Deep Windows/.NET integration |
| **JavaScript / TypeScript** | Web security, Node tooling, browser extension work, AppSec labs | The language of the web |
| **Go** | Security tools, CLIs, cloud-native tooling, concurrency | Static binaries, fast, simple |
| **C / C++** | Exploit dev, memory corruption, malware/reverse engineering, performance tools | Direct memory control |

**Advice:** learn Python + Bash/PowerShell first. Add JavaScript if you do AppSec, Go if you do cloud/tooling, C++ if you do exploit development or malware analysis.

### The trade-offs behind the table

**Startup time.** A Python script takes roughly 20 to 50 ms before its first useful line, because the interpreter starts and imports modules. A Go or C binary starts in about a millisecond. Invisible interactively; decisive when your code runs once per file, per alert, or per packet.

**Libraries.** Python has the deepest security ecosystem: `requests` for HTTP, `scapy` for packets, `pwntools` for exploitation, `impacket` for Windows protocols. Go's standard library covers HTTP, TLS, and JSON well but has fewer parsers for odd formats. C has almost nothing, which is why C tools vendor dependencies.

**Deployment.** A Go binary is static by default: copy one file to a host and it runs. Python needs an interpreter, a virtual environment, and pinned packages on the target. Bash and PowerShell win because they are already installed everywhere they matter.

**Readability.** Python reads like pseudocode and stays readable at 2,000 lines. Bash stops being readable at roughly 100 lines. C forces you to track memory ownership in your head. Readability is a security property: code reviewers cannot follow hides bugs.

**Performance.** Relevant for packet capture, fuzzing, and millions of records. A Python loop over a log is fine; a Python loop per packet is not. This is why mature tools get rewritten in Go or Rust once the prototype proves useful.

### A learning path that works

1. **Python first.** Fastest path from idea to working tool, and the language of most published PoCs. A month of consistent practice makes you useful.
2. **Bash and PowerShell next.** Not as programming languages but as the native interface of the systems you defend. You need to read them fluently and write 50-line scripts safely.
3. **Then exactly one of JavaScript, Go, or C**, by track. AppSec: JavaScript and TypeScript. Cloud and tooling: Go. Exploit development and malware: C, then enough C++ to read what compilers emit.

**Gotcha:** learning all six at once produces six shallow vocabularies and no working tools. Depth in one language transfers, because types, scope, error handling, and concurrency reappear everywhere.

---

<a id="python"></a>

## 2. Python

Focus on: files, regex, JSON/CSV, `requests`, subprocess, sockets, argparse, logging, virtual environments.

Python is the default language of security scripting because the distance from idea to working script is short. The cost is that it is easy to write code that works on your machine and fails everywhere else, or quietly does something dangerous.

### The fundamentals, in security terms

**Data types.** The distinction that bites hardest is `str` versus `bytes`. `str` is text (Unicode code points); `bytes` is raw octets. Network data, binary file contents, and hashes are `bytes`. A one-character `str` can be several bytes once encoded. Convert explicitly with `.encode("utf-8")` and `.decode("utf-8", errors="replace")`. Other types you use daily: `int` (arbitrary precision, so no integer overflow), `float` (never for money or hash comparison), `list` (ordered), `tuple` (immutable), `dict` (insertion-ordered), `set` (unique, O(1) membership - which is why "have I seen this IP" belongs in a set).

**Control flow.** `if`/`elif`/`else`, `for` over any iterable, `while`, `break`/`continue`. Iterating a file object yields one line at a time without loading it into memory, which is how you process a 2 GB log on a laptop:

```python
for line in open("auth.log", encoding="utf-8", errors="replace"):
    if "Failed password" in line:
        print(line.rstrip())
```

**Functions.** Return with `return`; a function without one returns `None`. Default arguments are evaluated once at definition time, so never use a mutable default (`def add(item, bucket=[])` shares one list across every call; use `bucket=None` and create the list inside).

**Exceptions.** Catch the specific type and let everything else crash loudly. A bare `except:` also catches `KeyboardInterrupt` and hides the traceback you need.

```python
try:
    with open(path, encoding="utf-8") as handle:
        data = handle.read()
except FileNotFoundError:
    print(f"missing: {path}", file=sys.stderr)
```

**Files, `pathlib`, `re`, `json`, `csv`.** `pathlib.Path` replaces most `os.path` string juggling and works the same on Windows and Linux. Compile regexes once if you use them in a loop, use raw strings, and use `csv.DictReader` rather than `split(",")` - the parser handles quoting, your split does not.

```python
from pathlib import Path
import json, re, csv

logs = Path("/var/log")
for path in logs.glob("*.log"):
    print(path.name, path.stat().st_size)

IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
print(IPV4.findall("from 10.0.0.5 and 192.168.1.20"))

print(json.dumps({"hosts": ["10.0.0.5"]}))

with open("assets.csv", newline="", encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        print(row["hostname"])
```

Always pass `encoding="utf-8"`; the default depends on the platform. Use regex for extraction and matching, not for parsing HTML, JSON, or CSV - those have parsers.

**`subprocess`, and why `shell=True` is dangerous.** With `shell=True`, `subprocess` starts a shell and hands it a string, so any shell metacharacter is interpreted:

```python
# Dangerous: host comes from user input or a file
subprocess.run(f"ping -c 1 {host}", shell=True)

# Safe: no shell, arguments passed as a list
subprocess.run(["ping", "-c", "1", host], check=True, timeout=5)
```

With `host = "127.0.0.1; rm -rf ~"` the first form deletes your home directory. The list form passes the whole string as one argument and `ping` rejects it. Add `timeout=` so a hung child cannot hang your script, and `check=True` so a non-zero exit raises. An argument starting with `-` is still parsed as an option, so validate or use `--` where the tool supports it.

**`requests` with timeouts.** Not in the standard library, but the sane way to talk HTTP.

```python
try:
    resp = requests.get("https://example.com/health", timeout=(3.05, 10))
    resp.raise_for_status()
    print(resp.json())
except requests.Timeout:
    print("timed out")
```

`timeout` is mandatory in practice: without it, one unresponsive host hangs the script forever. A tuple sets connect and read timeouts separately. `raise_for_status()` turns 4xx and 5xx into exceptions so you cannot treat an error page as data. `verify=True` is the default; never turn it off to "make it work".

**Sockets, `argparse`, `logging`.** `socket` is the layer under `requests`; `connect_ex` returns an error code instead of raising, which suits scanning. `argparse` gives you `--help`, type conversion, and validation for free, so never parse `sys.argv` by hand. `logging` gives timestamps, levels, and destinations that `print` does not.

```python
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.settimeout(0.5)
    print(sock.connect_ex(("127.0.0.1", 22)))   # 0 means the port accepted

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("triage")
log.info("scanned %d ports", len(ports))
```

Use `%s` placeholders in log calls, not f-strings, so the message is only formatted if it is emitted. Never log credentials, tokens, or full request bodies.

**Virtual environments and pinning.** Install into a per-project environment so one project's upgrade cannot break another:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install requests
pip freeze > requirements.txt
```

`pip freeze` records exact versions including transitive dependencies. Commit `requirements.txt` and install with `pip install -r requirements.txt`. An unpinned dependency is a supply-chain risk you accepted without reading.

### A complete port checker

The tutorial version has no arguments, no timeout control, and prints a Python list. This is the version you would keep. Requires Python 3.11 or newer (3.9 reached end of life in October 2025; 3.10 in October 2026).

```python
#!/usr/bin/env python3
"""Check TCP ports on a single host. Lab use only."""

import argparse
import json
import socket
import sys
from concurrent.futures import ThreadPoolExecutor

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check TCP ports on one host.")
    parser.add_argument("host", help="hostname or IP address")
    parser.add_argument("-p", "--ports", default="1-1024",
                        help="22,80,443 or 1-1024 (default: 1-1024)")
    parser.add_argument("-t", "--timeout", type=float, default=0.5,
                        help="connect timeout in seconds (default: 0.5)")
    parser.add_argument("-w", "--workers", type=int, default=100,
                        help="concurrent workers (default: 100)")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    return parser.parse_args()

def parse_ports(spec: str) -> list[int]:
    ports: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            ports.update(range(int(start), int(end) + 1))
        elif part:
            ports.add(int(part))
    invalid = sorted(p for p in ports if not 1 <= p <= 65535)
    if invalid:
        raise ValueError(f"port out of range: {invalid[0]}")
    return sorted(ports)

def check_port(host: str, port: int, timeout: float) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0

def main() -> int:
    args = parse_args()
    try:
        ports = parse_ports(args.ports)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = pool.map(
            lambda port: (port, check_port(args.host, port, args.timeout)),
            ports,
        )
        open_ports = sorted(port for port, is_open in results if is_open)

    if args.json:
        print(json.dumps({"host": args.host, "open_ports": open_ports}))
    else:
        for port in open_ports:
            print(f"{args.host}:{port} open")
        print(f"{len(open_ports)} open port(s)", file=sys.stderr)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

### How the port checker works

`parse_args` declares every input the script accepts. `type=float` and `type=int` mean a bad value produces a usage error instead of a `TypeError` deep in the scan. `--json` is a `store_true` flag, so it is `False` unless present.

`parse_ports` accepts `22,80,443` and `1-1024`. It builds a `set` so duplicates collapse, validates the range before sorting so `1-70000` fails with a clear message instead of a socket error, and raises `ValueError` that `main` catches - keeping the exit path in one place and the function testable.

`check_port` creates a TCP socket, sets a timeout, and calls `connect_ex`, which returns `0` on success and an error number otherwise. The `with` block closes the socket even if the call raises; leaked descriptors would kill the process long before 65,535 ports.

`ThreadPoolExecutor` is the important part. A failed connect costs the full timeout, so 1,024 ports serially at 0.5 s can take over eight minutes. With 100 workers it takes seconds. `pool.map` preserves input order, so `open_ports` comes out sorted. Threads are fine because the work is waiting on the network, which the global interpreter lock does not block.

`main` returns an exit code and `raise SystemExit(main())` applies it, so `2` for bad usage and `0` for success work in a pipeline or CI job.

### A log parser that survives bad input

```python
#!/usr/bin/env python3
"""Count failed SSH logins per source IP. Lab use only."""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

PATTERN = re.compile(
    r"Failed password for (?:invalid user )?(\S+) from (\S+) port \d+"
)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Top failed-login sources.")
    parser.add_argument("logfile", type=Path, help="auth.log or secure")
    parser.add_argument("-n", "--top", type=int, default=10,
                        help="rows to show (default: 10)")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    return parser.parse_args()

def main() -> int:
    args = parse_args()
    try:
        text = args.logfile.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        print(f"error: no such file: {args.logfile}", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: cannot read {args.logfile} (try sudo)", file=sys.stderr)
        return 2

    counts: Counter = Counter()
    for line in text.splitlines():
        match = PATTERN.search(line)
        if match:
            counts[match.group(2)] += 1

    top = counts.most_common(args.top)
    if args.json:
        print(json.dumps([{"src": ip, "count": n} for ip, n in top]))
    else:
        for ip, n in top:
            print(f"{n:6d}  {ip}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

`PATTERN` is compiled once at import, not once per line. The `(?:invalid user )?` group handles the second log format, where a failed login for a nonexistent account reads `Failed password for invalid user admin from ...`. Because it is non-capturing, `group(2)` is still the IP; without the `?:` the IP would be `group(3)` and the code would count the wrong field.

`read_text` with `errors="replace"` means a stray non-UTF-8 byte does not crash the run. `FileNotFoundError` and `PermissionError` get actionable messages; any other `OSError` is left to crash with a traceback, because that is a real problem you need to see.

`Counter` is a `dict` subclass built for this: `counts[ip] += 1` on a missing key starts from zero, and `most_common(n)` sorts by count descending. `f"{n:6d}  {ip}"` right-aligns counts so the column is readable, and `--json` emits an array a SIEM can ingest without re-parsing text.

### Testing with pytest

Tests are how you change a script six months later without breaking it. `pip install pytest`, then put this in `test_scan.py` next to the script:

```python
import pytest
from scan import parse_ports

def test_range_expands():
    assert parse_ports("22,80,8000-8002") == [22, 80, 8000, 8001, 8002]

def test_duplicates_collapse():
    assert parse_ports("22,22,22") == [22]

def test_out_of_range_rejected():
    with pytest.raises(ValueError):
        parse_ports("70000")
```

Run `pytest -q`. The value comes from testing the pure function rather than the scan: no network, no timeout, deterministic in milliseconds. Keep I/O at the edges and logic in functions that take values and return values, and most of your code becomes testable without mocks.

### Never hardcode secrets

A credential in source code is a credential in your shell history, your Git history, every clone, and every backup. Assume it is public the moment it is committed.

```python
API_KEY = os.environ["SCAN_API_KEY"]   # KeyError if unset: fail fast
```

Use environment variables locally and a secret manager for anything shared. If a secret is committed, rotate it first and clean history second; rewriting history does not un-leak a key that has already been scraped.

---

<a id="bash"></a>

## 3. Bash

Learn: variables, loops, pipes, redirects, `grep`/`sed`/`awk`, quoting, exit codes, traps, `find`, `xargs`.

Bash is not a general-purpose language. It is a thin, portable way to start other programs and connect their input and output. Used that way it is excellent; used as an application language it produces unmaintainable scripts. The practical rule: Bash for glue, Python once logic appears.

### The shell model

Every command forks the shell to create a child, the child **execs** the program (replacing its memory image), and the parent waits and records the exit status. Builtins like `cd` and `export` do not fork, because a child cannot change its parent's state. That model explains the confusing parts:

- A **pipe** (`a | b`) connects `a`'s stdout to `b`'s stdin through a kernel buffer, with both running concurrently. If `b` exits early, `a` gets `SIGPIPE` and dies - which is why `yes | head -1` terminates.
- **Redirection** rewires file descriptors before the program starts. `> file` truncates at the moment the shell opens it, so `cmd > file` destroys the file even if `cmd` then fails.
- **Exit codes** are the contract: `0` is success, anything else is a failure defined by that program. `$?` holds the last one; `&&` runs the next command only on success, `||` only on failure.

### Safety rails: `set -euo pipefail`

`-e` exits when a command fails, `-u` makes an unset variable an error so `$HOSTNMAE` fails instead of expanding to nothing, and `-o pipefail` makes a pipeline return the first non-zero status in it rather than only the last command's. Without `pipefail`, `grep pattern huge.log | head` reports success even when `grep` failed - a broken script saying "no findings" instead of "I could not read the file".

`-e` has holes: it does not fire inside `if`, `while`, `&&`, `||`, or `!` conditions, and it misses some failures in command substitution. Write the explicit check when correctness matters.

### Quoting, word splitting, and globbing

After expansion the shell splits unquoted results on whitespace and expands `*`, `?`, and `[abc]`. That is the source of most Bash bugs.

```bash
file="my report.txt"
cat $file      # two arguments: "my" and "report.txt"
cat "$file"    # one argument
```

Quote every variable (`"$var"`), forward arguments with `"$@"` not `$*`, prefer `[[ ]]` to `[ ]`, and put `--` before user-supplied values that might start with `-`. `${var:-default}` supplies a default; `${var:?message}` aborts if unset.

### `grep`, `sed`, and `awk`

`grep` selects lines, `sed` edits a stream, `awk` splits each line into fields and computes.

**grep** - top source IPs of failed SSH logins:

```bash
grep -F "Failed password" /var/log/auth.log \
  | sed -E 's/.* from ([0-9.]+) port.*/\1/' \
  | sort | uniq -c | sort -rn | head -10
```

`-F` matches a literal string: faster and free of regex surprises. `sed -E` replaces the whole line with the captured IP. `sort | uniq -c` counts adjacent duplicates, so the input must be sorted first - `uniq -c` without `sort` is a classic bug. The final `sort -rn` orders by the counts `uniq` prepended.

**sed** - redact credentials before sharing a config:

```bash
sed -E 's/(password|token|secret)=[^ ]+/\1=REDACTED/g' app.conf > app.conf.redacted
```

The `g` flag matters: without it only the first match per line is replaced. Note that GNU (GNU's Not Unix) `sed -i` and BSD/macOS `sed -i ''` take different arguments.

**awk** - failed logins per minute (hour and minute from the log timestamp), which is how you spot a brute-force burst:

```bash
awk '/Failed password/ { split($0, t, ":"); print t[1] ":" t[2] }' /var/log/auth.log \
  | sort | uniq -c
```

`awk` runs the block only on matching lines, `split` breaks the timestamp on colons, and `t[1] ":" t[2]` rebuilds the hour. For structured work, `awk -F, '{ print $3 }'` selects a CSV column, though `csv.DictReader` is safer once quoting is involved.

### Why `for x in $(cat file)` is wrong

```bash
# Wrong
for ip in $(cat targets.txt); do
  echo "$ip"
done
```

Three failures in one line. The shell splits the command substitution on whitespace, so a line with `10.0.0.1 10.0.0.2` becomes two items. Any `*` in the data is expanded against the current directory, so a filename in the file becomes a list of files. And the whole file is read into memory before the loop starts.

```bash
# Right
while IFS= read -r ip; do
  [[ -z "$ip" || "$ip" == \#* ]] && continue
  echo "$ip"
done < targets.txt
```

`IFS=` stops leading and trailing whitespace from being stripped, `-r` stops backslash interpretation, and the redirect reads lazily, one line at a time. This form also handles a final line with no trailing newline; a variant that misses it needs `|| [[ -n "$ip" ]]` on the `done` line.

### A ping script with guard rails

```bash
#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: $0 [-t timeout_seconds] <host> [host...]" >&2
  exit 2
}

timeout=1
while getopts ":t:h" opt; do
  case "$opt" in
    t) timeout="$OPTARG" ;;
    h) usage ;;
    *) usage ;;
  esac
done
shift $((OPTIND - 1))

[[ $# -gt 0 ]] || usage
[[ "$timeout" =~ ^[0-9]+$ ]] || { echo "error: timeout must be an integer" >&2; exit 2; }

alive=$(mktemp ./alive.XXXXXX)
trap 'rm -f "$alive"' EXIT

for host in "$@"; do
  if [[ ! "$host" =~ ^[A-Za-z0-9._:-]+$ ]]; then
    echo "skip: invalid host: $host" >&2
    continue
  fi
  if ping -c 1 -W "$timeout" -- "$host" >/dev/null 2>&1; then
    echo "UP: $host"
    echo "$host" >> "$alive"
  else
    echo "DOWN: $host" >&2
  fi
done

if [[ -s "$alive" ]]; then
  mv "$alive" alive.txt
  echo "wrote $(wc -l < alive.txt) host(s) to alive.txt" >&2
else
  echo "no hosts responded" >&2
fi
```

`getopts` parses `-t 2` and sends anything unknown to `usage`, which prints to stderr and exits `2`. `shift $((OPTIND - 1))` removes the parsed options so `"$@"` holds only hosts, and the `$#` check enforces at least one.

The hostname regex is input validation, not decoration: it rejects spaces, `;`, `$`, and newlines, so a line from a file cannot become shell syntax if the script is later extended. It is deliberately conservative and rejects some valid but unusual hostnames in exchange for a small, auditable rule.

`ping -c 1 -W "$timeout" -- "$host"` sends one probe. `--` stops a host beginning with `-` from being parsed as an option. Portability trap: on Linux `-W` is seconds, on macOS and BSD it is milliseconds, so check `man ping` before relying on the number.

`mktemp` creates a unique file and `trap 'rm -f "$alive"' EXIT` removes it whether the script finishes, fails, or is interrupted. Without the trap, every Ctrl-C leaves a file behind. The temp file is created in the current directory (`mktemp ./alive.XXXXXX`), so the final `mv` stays on one filesystem and is atomic: `alive.txt` is never half-written. A temp file in `/tmp` can sit on a different filesystem, and then `mv` becomes a copy that is not atomic.
