# 09 - Programming for Security - Part 3 of 3: Secure coding habits

[09 - Programming for Security hub](./09-programming-for-security.md) · **Part 3 of 3: Secure coding habits** · [Chapter labs and checklist](./09-programming-for-security.md)

> Covers sections 8: Secure coding habits for security tooling.

## Learning outcomes

By the end of this part you should be able to:

- Apply input validation, least privilege, and safe defaults in security tooling.
- Read unfamiliar code and locate its trust boundary.
- Add tests for the security-relevant behavior you changed.
- Place security checks at the right stage of the development lifecycle.

---

<a id="secure-coding-habits"></a>

## 8. Secure coding habits

Whatever the language:

1. **Validate input at boundaries** - never trust user/client data.
2. **Use parameterized queries** - no string-built SQL.
3. **Encode output for its context** - HTML, JS, URL, shell differ.
4. **Avoid secrets in source** - use env vars/secret managers.
5. **Handle errors explicitly** - no silent catch/ignore.
6. **Pin dependencies and scan them** - SCA (Software Composition Analysis) tools.
7. **Log security events, not sensitive data**.
8. **Keep functions small and testable**.

These habits directly prevent the OWASP issues in [06](./06-offensive-security-part-1-attacks-and-web.md).

### Three defenses people confuse

Input validation, output encoding, and parameterization solve different problems, and substituting one for another is how bugs survive review.

| Defense | Acts on | Stops | Does not stop |
| --- | --- | --- | --- |
| **Input validation** | Data entering | Values outside the allowed shape | Injection that uses a valid value |
| **Output encoding** | Data leaving for a sink | Markup or syntax injection | Logic and authorization flaws |
| **Parameterization** | Query or command structure | Data being parsed as code | Bad data that is valid but unauthorized |

Validation asks "is this a plausible value?". Encoding asks "can this value break out of its context?". Parameterization asks "can this value ever be treated as syntax?". A digits-only phone field is validation; it does nothing for a name rendered into HTML, which needs encoding, and nothing for a query, which needs a placeholder.

### Each habit, with the failure it prevents

**1. Validate at boundaries.** The boundary is where data crosses from untrusted to trusted: an HTTP handler, a file parser, a message consumer. Validate once, then pass typed values inward.

```python
# Vulnerable: any integer, including negative
count = int(request.args["count"])

# Fixed: explicit range
count = int(request.args.get("count", 25))
if not 1 <= count <= 100:
    abort(400, "count must be between 1 and 100")
```

**2. Use parameterized queries.** The failure story: a login form concatenates `username` into SQL, and `' OR '1'='1' --` turns the WHERE clause into a tautology, logging in as the first user. Placeholders send structure and data separately, so the database never parses the data as SQL.

```python
# Vulnerable
cursor.execute(f"SELECT * FROM users WHERE name = '{name}'")

# Fixed
cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
```

The placeholder style is driver-specific: `?` for SQLite and MySQL, `%s` for psycopg, `:name` for Oracle. The rule is the same - never build the string.

**3. Encode output for its context.** The same value needs different treatment in an HTML body (`&lt;`), an HTML attribute (quoted and escaped), a JavaScript string (JSON-encoded), and a URL (`urllib.parse.quote`). Section 5's `textContent` example is this habit applied to the DOM.

**4. Avoid secrets in source.** A key committed to a public repository is compromised within minutes; scanners watch for exactly this. Use environment variables or a secret manager, and rotate on exposure rather than deleting the commit.

**5. Handle errors explicitly.** A `try/except: pass` around an authorization check is a vulnerability: the exception path continues as if the check passed. Fail closed.

```python
# Vulnerable: any error means "allowed"
try:
    allowed = acl.check(user, resource)
except Exception:
    allowed = True

# Fixed: errors deny
try:
    allowed = acl.check(user, resource)
except Exception:
    log.exception("ACL check failed for %s", user)
    allowed = False
```

**6. Pin dependencies and scan them.** Exact versions plus a lockfile make builds reproducible; `pip-audit`, `npm audit`, and `govulncheck` compare your tree against advisory databases. A scanner that reports nothing because it could not resolve your dependencies is worse than no scanner.

**7. Log security events, not sensitive data.** Log the event, actor, resource, result, and a correlation ID. Never log passwords, session tokens, full card numbers, or complete request bodies. Logs are widely readable, shipped to third parties, and retained for years.

**8. Keep functions small and testable.** A 300-line function that parses, validates, authorizes, and writes cannot be tested in pieces, so nobody tests it. Pure functions with explicit inputs and outputs are the ones that get covered, and covered code is where bugs are caught before deployment.

---

## Reading code you did not write

*Concept only: no lab. Read it once, then apply it in your own lab or project.*

Before you run a script, a package, or a snippet from the internet, read it. Look first for these:

- commands that download and run something (`curl ... | sh`, `Invoke-Expression`, `eval`),
- writes outside the project folder, and changes to startup files, cron, or the registry,
- network calls to hosts the README does not mention,
- encoded or base64 blobs that decode to code,
- requests for elevated rights (`sudo`, "run as administrator").

Run unknown code in a disposable VM with a snapshot, not on your daily machine. Read the lock file and check the publisher before adding a dependency. A short reading checklist beats trusting a star count.

## Secure development lifecycle and testing

### Secure SDLC

Security is a set of gates in the development flow, not a final review. The gates that pay off most: a threat model at design time (see [05, threat modeling](./05-security-foundations-part-1-principles-and-identity.md)), security requirements written as testable acceptance criteria, code review with a security checklist, automated scanning in CI, and a release decision that records any accepted risk and its owner. The OWASP Application Security Verification Standard (ASVS) gives the test requirements to write those criteria against.

### Static analysis (SAST)

SAST reads source code (or compiled code) without running it. It finds patterns: string-built SQL, `shell=True` with user input, unchecked deserialization. Strengths: early, fast, points at a line. Limits: it cannot see runtime configuration or business logic, and it reports false positives that teams stop reading unless triage is fast. Run it on every pull request, track each rule's false-positive rate, and suppress only with a recorded reason.

### Dynamic analysis (DAST)

DAST (Dynamic Application Security Testing) tests the running application from outside, as an attacker would: it sends crafted requests and checks responses. It sees configuration, headers, and real routing that SAST misses, but only finds what its probes reach. Run it against a staging environment with authenticated scans enabled, because most interesting endpoints sit behind login.

### Dependency security

Most application code is third-party. Use a software composition analysis tool (or the ecosystem's audit command) on every build, pin versions with a lockfile, review new direct dependencies before adding them, and prefer packages with a maintained release history. A vulnerability in a transitive dependency is still your vulnerability; the SBOM (Software Bill of Materials) from [08 part 3](./08-cloud-security-part-3-storage-iac-and-cloud-native.md) tells you where it sits.

### Secret scanning in practice

Run a secret scanner (gitleaks or trufflehog are common) as a pre-commit hook and in CI, and scan existing history once to find past leaks. The design and rotation rules for secrets are in [08 part 3](./08-cloud-security-part-3-storage-iac-and-cloud-native.md).

---

**Previous:** [Part 2](./09-programming-for-security-part-2-powershell-js-go-c.md) · **Next:** [Chapter labs and checklist](./09-programming-for-security.md)
