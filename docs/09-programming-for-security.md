# 09 - Programming for Security

[Previous: 08 Cloud Security](./08-cloud-security.md) · [Guide home](../README.md) · [Next: 10 Specializations & Career](./10-specializations-and-career.md)

> Topic: **Programming Skills**

You do not need to be a software engineer to work in security, but you do need to automate, parse, and reason about code. Every chapter before this one ended with "now check it by hand"; this one is about making the machine check it for you. The guide covers six languages - here is what each is actually for, and what you need to know to read and write real code in each.

---

## Why it matters

- The difference between a SOC analyst who copies commands and one who scales is a script.
- Exploit development, fuzzing, and reverse engineering require reading code.
- Cloud and DevSecOps roles expect IaC and tooling in Go/Python/TypeScript.
- Understanding vulnerable code is how you find vulnerabilities without a scanner.

There is a second reason that rarely gets written down: most security work is reading, not writing. You read an application's authorization check to see whether it can be bypassed, read a PowerShell one-liner from an alert to decide whether it is malicious, and read a dependency's install script to see what it does on your machine. Expect several minutes of reading for every minute of typing.

---

## Parts

This chapter is split into 3 parts. Read them in order. The hands-on labs, common mistakes and checklist stay on this page.

| Part | Covers | Sections |
| --- | --- | --- |
| [Part 1 - Language choice, Python and Bash](./09-programming-for-security-part-1-python-and-bash.md) | Choosing a language, Python, Bash | 1-3 |
| [Part 2 - PowerShell, JavaScript, Go and C/C++](./09-programming-for-security-part-2-powershell-js-go-c.md) | PowerShell, JavaScript/TypeScript, Go, C/C++ | 4-7 |
| [Part 3 - Secure coding habits](./09-programming-for-security-part-3-secure-coding-habits.md) | Secure coding habits for security tooling | 8 |

---

## Hands-on labs

### Lab 9.1 - Python log triage

*Status: untested. Steps are written from the docs and have not been run.*

Build a script that reads an auth log, counts failed logins per IP, and prints the top 10 with counts. Extend it to JSON output for ingestion into the SIEM from [07](./07-defensive-security.md).

What good looks like: the path is an argument, a missing file produces a clear message, and at least three `pytest` cases cover the parsing function.

### Lab 9.2 - Bash automation

*Status: untested. Steps are written from the docs and have not been run.*

Write a script that takes a subnet, pings each host, and writes live hosts to `alive.txt`. Add usage output, error handling, and a `--timeout` flag.

What good looks like: `set -euo pipefail`, quoted expansions, a `trap` that cleans up, and two consecutive runs that produce the same `alive.txt`.

### Lab 9.3 - PowerShell enumeration

*Status: untested. Steps are written from the docs and have not been run.*

On the Windows lab VM, write a script that lists: local users, listening ports, scheduled tasks, and installed software. Save as CSV. Explain which of these an attacker would also enumerate.

What good looks like: `Export-Csv` receives objects, not formatted text, and you can name the event IDs that would record your own script running.

### Lab 9.4 - JavaScript XSS demo

*Status: untested. Steps are written from the docs and have not been run.*

In DVWA/Juice Shop, create a page where user input is inserted via `innerHTML`; demonstrate XSS, then change to `textContent` and confirm it is fixed. Document the difference.

What good looks like: you can explain why `<script>alert(1)</script>` does nothing through `innerHTML` while `<img src=x onerror=alert(1)>` works.

### Lab 9.5 - Go or C++ tool

*Status: untested. Steps are written from the docs and have not been run.*

Choose one:

- Go: a CLI that reads a CSV of IPs and prints sorted unique values.
- C++: a program with a deliberate buffer overflow, compiled with stack protector off in a lab VM; show the crash, then enable protections.

What good looks like: for Go, one static binary and a test for the deduplication function. For C++, `checksec` output before and after, and one sentence on which byte overwrote what.

### Lab 9.6 - Personal toolkit repo

*Status: untested. Steps are written from the docs and have not been run.*

Put all scripts in a Git repo with a README, examples, and tests. This becomes evidence for [11 - Capstone 5](./11-capstone-projects.md).

---

## Common mistakes

- Learning syntax without building anything.
- Copying code without understanding each line.
- Ignoring error handling and input validation.
- Hardcoding credentials in scripts.
- Trying to learn all six languages at once.
- Using `shell=True` or `os.system` with data you did not validate.
- Trusting `innerHTML` because "the input is only a name".
- Assuming execution policy, a lockfile, or a type annotation is a security control.
- Parsing JSON, CSV, or HTML with regex or `split`.

---

## Checklist

- [ ] Python
- [ ] Go
- [ ] JavaScript
- [ ] C++
- [ ] Bash
- [ ] Power Shell

**Self-test:** [Appendix G](./appendix-g-self-test.md) has questions for this chapter.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org)
- [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html)
- [PowerShell documentation (Microsoft Learn)](https://learn.microsoft.com/powershell/)
- [Go security policy and reporting](https://go.dev/security)
- [GNU (GNU's Not Unix) Bash manual](https://www.gnu.org/software/bash/manual/)

---
