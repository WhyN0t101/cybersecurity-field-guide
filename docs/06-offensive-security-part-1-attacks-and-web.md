# 06 Offensive Security - Part 1 of 2: Attacks and web

[06 Offensive Security hub](./06-offensive-security.md) · **Part 1 of 2: Attacks and web** · [Part 2](./06-offensive-security-part-2-exploitation-malware-and-ai.md)

> Covers sections 1-6: rules of engagement, tools, threat classification, attack types, web and API attacks.

## Learning outcomes

By the end of this part you should be able to:

- State the authorization, scope, and limits a penetration test requires.
- Classify a threat by actor, motivation, and capability.
- Match a finding to an OWASP Top 10 category.
- Describe BOLA, injection, XSS, and SSRF, and the control that stops each.

---

<a id="rules-of-engagement"></a>

## 1. Penetration testing rules of engagement

**Never test a system you do not own or have explicit written permission to test.** This is both an ethical and a legal boundary.

A rules-of-engagement (RoE) document should specify:

| Field | Example |
| --- | --- |
| Scope | `app.example.com`, `10.0.10.0/24`, staging only |
| Exclusions | Production DB, third-party payment provider, physical security |
| Window | 2026-12-01 09:00-17:00 UTC |
| Allowed techniques | OWASP testing, port scan, social engineering? (usually no) |
| Prohibited techniques | DoS, destructive payloads, ransomware, physical entry |
| Emergency contact | Name + phone, escalation path |
| Data handling | No real customer data; redact screenshots; delete artifacts |
| Deliverables | Report, retest, executive summary |

**Methodology:** recon → scanning/enumeration → exploitation → post-exploitation → reporting → retest. Document each step with timestamps.

---

<a id="hacking-distros-and-tools"></a>

## 2. Common distros and hacking tools

| Distro | Notes |
| --- | --- |
| **Kali Linux** | Debian-based, preloaded with hundreds of tools; industry default |
| **ParrotOS** | Debian-based, lighter, privacy-oriented tooling |

You do not need every tool. Learn one per job:

| Job | Tool | Chapter |
| --- | --- | --- |
| Network discovery | Nmap | [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md) |
| Packet capture | Wireshark / tcpdump | [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md) |
| Web proxy | Burp Suite / OWASP ZAP | web attacks |
| Exploitation | Metasploit Framework | [exploit frameworks](./06-offensive-security-part-2-exploitation-malware-and-ai.md) |
| Directory brute force | Feroxbuster / dirsearch | web attacks |
| Password attacks | Hashcat / John the Ripper | password attacks |
| Reverse engineering | Ghidra / radare2 | [reverse engineering](./06-offensive-security-part-2-exploitation-malware-and-ai.md) |
| Post-exploitation | Mimikatz (Windows), LinPEAS | [privilege escalation](./06-offensive-security-part-2-exploitation-malware-and-ai.md) |

**Understand the tool category, not just the command.** When a tool is blocked, you should know what to reach for next.

---

<a id="threat-classification"></a>

## 3. Threat classification

| Term | Meaning |
| --- | --- |
| Zero day | Vulnerability unknown to the vendor; no patch exists |
| Known vulnerability | Published CVE with available patch/mitigation |
| APT | Advanced Persistent Threat: well-resourced, long-term actor |
| Known vs unknown | Known threats match signatures; unknown threats need behavior/anomaly detection |
| TTPs | Tactics, Techniques, and Procedures - how an actor operates |

See [05 - Frameworks](./05-security-foundations-part-2-governance.md) for ATT&CK and Diamond Model.

---

<a id="attack-types"></a>

### Known vs unknown

Detection splits on this question. **Signature** rules match known bytes, strings, or hashes: cheap, precise, and blind to anything new. **Behavior** rules match what a process or user does (a macro launching PowerShell, a service writing to `System32`): they catch unknown tools at the price of more false positives. Zero days and APT tooling are mostly unknown on first sight, which is why behavior detection and [threat hunting](./07-defensive-security-part-4-hunting-forensics-malware.md) carry most of the weight against them. Mechanics are in [07 part 1, section 1](./07-defensive-security-part-1-detection-and-hardening.md).

---

## 4. Attack types and differences

### Social engineering

| Attack | What happens |
| --- | --- |
| Phishing | Mass email luring clicks/credentials |
| Whaling | Phishing aimed at executives |
| Vishing | Voice phishing via phone. Some course material spells this "whishing"; the standard term is vishing |
| Smishing | SMS phishing |
| Spam vs spim | Unsolicited email vs instant-message spam |
| Impersonation | Attacker poses as trusted person/vendor |
| Pretexting | Fabricated scenario to obtain data/access |
| Baiting | Malicious USB/media left to be found |
| Tailgating | Following someone through a physical door |
| Dumpster diving | Recovering discarded documents/media |
| Shoulder surfing | Watching screens/keyboards |
| Watering hole | Compromise a site the target visits |
| Drive-by attack | Malware from visiting a page (often via browser exploit) |
| Typosquatting | Lookalike domains (`rn` vs `m`) |

**Reconnaissance** precedes most of these: passive (OSINT, WHOIS, search engines) or active (scanning, calls). See [OSINT](./07-defensive-security-part-2-logs-siem-and-detection.md).

### Delivery through websites and physical access

- **Drive-by download.** A visit alone runs code: an unpatched browser or plugin is exploited, or a fake update prompt persuades the user to run a file. Controls: patching, removing unneeded browser plugins, least-privilege accounts so a browser exploit lands in a restricted context.
- **Watering hole.** The attacker compromises sites a target group already visits (industry news, a vendor portal) and waits. Unlike a drive-by aimed at one person, the choice is driven by the audience. Detection: proxy logs showing a trusted site serving script from an unexpected host.
- **Tailgating.** Following an employee through a badge door. Controls: mantraps, a policy that challenges unknown people, and badge readers that log entry.
- **Dumpster diving.** Recovering printed or discarded media for credentials and network diagrams. Controls: cross-cut shredding and certified media destruction.
- **Typosquatting.** A lookalike domain (`exampel.com`) captures mistyped traffic or serves a copy of the login page. Controls: register brand variants, and alert on new domains that resemble your own.

### Password attacks

- **Brute force** - try many passwords against one account.
- **Password spray** - try one common password across many accounts (avoids lockouts).
- **Dictionary attack** - wordlist + rules.
- **Credential stuffing** - reuse credentials leaked from another site.
- **Pass-the-hash** - authenticate using an NTLM hash instead of the plaintext password.
- **Kerberoasting** - request service tickets and crack them offline.

Defense: MFA, rate limiting, lockout policy, password managers, detection of impossible travel and unusual logon types.

---

<a id="common-attacks"></a>

## 5. Common attacks across the stack

### Network & wireless

| Attack | Idea | Defense |
| --- | --- | --- |
| MITM | Attacker relays/intercepts traffic | TLS, HSTS, cert pinning, ARP inspection |
| Spoofing | Forge source identity (IP, ARP, DNS, email) | SPF/DKIM/DMARC, DNSSEC, DAI |
| DNS poisoning | Inject false DNS answers | DNSSEC, cache controls, encrypted DNS |
| DoS vs DDoS | One source vs distributed sources | Rate limiting, CDN, scrubbing, autoscaling |
| Replay attack | Reuse captured valid data | Nonces, timestamps, sequence numbers |
| Evil twin | Fake Wi-Fi AP with a trusted SSID | 802.1X/EAP, WPA3, VPN |
| Rogue access point | Unauthorized AP on the network | Wireless IDS, port controls |
| Deauth attack | Send 802.11 deauth frames | WPA3 management frame protection |
| VLAN hopping | Escape VLAN via trunk/tagging tricks | Disable DTP, prune trunks, tag native VLAN |
| IP spoofing | Fake source IP | ingress filtering (BCP 38), TTL analysis |

### Web & application

| Attack | Idea |
| --- | --- |
| SQL Injection (SQLi) | Inject SQL into a query through input |
| XSS | Inject script into a page viewed by others |
| CSRF | Force a logged-in user's browser to submit a request |
| Directory traversal | `../` to read files outside the web root |
| Buffer overflow | Write past a buffer to overwrite memory/control flow |
| Memory leak | Sensitive data remains in memory/logs/errors |
| Zero day | Unknown, unpatched flaw |

Detailed in web attacks.

### Kerberos in one picture

```mermaid
sequenceDiagram
    participant U as Domain user
    participant K as KDC (domain controller)
    participant S as Service (SPN)
    U->>K: AS-REQ (proof from password)
    K-->>U: TGT, encrypted with the krbtgt key
    U->>K: TGS-REQ for the service SPN, presents TGT
    K-->>U: Service ticket, encrypted with the service account's key
    Note over U: Kerberoasting: ticket taken offline and cracked
    U->>S: AP-REQ with the service ticket
```

### Windows / identity

Almost every Windows domain compromise runs through identity, not malware. The core techniques, in the order an attacker usually reaches them:

- **Credential access (LSASS).** Windows keeps password-derived secrets for logged-in users in the LSASS process memory. Dumping that memory (for example with a tool that reads `lsass.exe`) yields NT hashes and sometimes Kerberos tickets. Requires local admin or SYSTEM.
- **Pass-the-hash.** NTLM authentication accepts the NT hash itself as proof of the password. With a stolen hash, an attacker authenticates to another host without ever knowing the password. Mitigations: Credential Guard, restricted NTLM, and tiered admin accounts.
- **Kerberoasting.** Any domain user can request a service ticket for an account with a Service Principal Name. Part of that ticket is encrypted with the service account's password hash, so it can be taken offline and cracked. Weak, old service-account passwords are the root cause; long random passwords or gMSAs make it impractical.
- **DCSync.** A principal with replication rights on the domain (commonly Domain Admins or an account given `DS-Replication-Get-Changes-All`) asks a domain controller to replicate secrets, including the `krbtgt` hash, as a legitimate DC would. No code runs on the DC.
- **Golden and silver tickets.** A forged Kerberos ticket. A golden ticket is signed with the `krbtgt` key, so it works for any service in the domain; a silver ticket is signed with a service account key and only works against that one service. Both survive password resets of the user they impersonate, which is why `krbtgt` must be rotated twice after a suspected compromise.
- **Token impersonation and LOLBAS.** Once local, an attacker can reuse another logged-on user's access token, or use built-in signed binaries (see [section 11](./06-offensive-security-part-2-exploitation-malware-and-ai.md)) to avoid dropping new tools.

Defensive detections for each are in [07 - Detection engineering](./07-defensive-security-part-2-logs-siem-and-detection.md). There is no lab for these yet. [Lab 6.4](./06-offensive-security.md) covers Linux privilege escalation, not Windows identity.

---

<a id="web-based-attacks-and-owasp10"></a>

## 6. Web-based attacks and OWASP Top 10

The [OWASP Top 10](https://owasp.org/Top10/2025/) is the most widely referenced list of web application risks. This table shows the 2025 edition; the 2021 list it replaced is still common in older courses and job descriptions, so expect both.

| OWASP 2025 | Core idea |
| --- | --- |
| A01 Broken Access Control | Users act outside their permissions; IDOR/BOLA/BFLA; now includes SSRF |
| A02 Security Misconfiguration | Default credentials, verbose errors, open cloud storage, unneeded features |
| A03 Software Supply Chain Failures | Compromised or vulnerable dependencies, build systems and update channels (expands 2021's "Vulnerable and Outdated Components") |
| A04 Cryptographic Failures | Sensitive data exposed in transit or at rest, weak algorithms, bad key handling |
| A05 Injection | SQLi, NoSQLi, command injection, LDAP injection |
| A06 Insecure Design | Missing threat modeling and secure design patterns |
| A07 Authentication Failures | Weak sessions, credential stuffing, missing MFA |
| A08 Software or Data Integrity Failures | Unsigned updates, insecure deserialization |
| A09 Security Logging and Alerting Failures | No detection, no forensic trail |
| A10 Mishandling of Exceptional Conditions | Error paths that fail open, leak stack traces, or leave state half-changed |

Mapping from 2021 for orientation: SSRF moved from its own entry into A01; Injection and Cryptographic Failures kept their meaning; Security Misconfiguration moved from A05 to A02.

### SQL injection - the mental model

Vulnerable code concatenates input into SQL:

```python
# VULNERABLE - do not use
sql = "SELECT * FROM users WHERE name = '" + user_input + "'"
```

Input `' OR '1'='1` turns the query into "return all users."

**Fix:** parameterized queries / prepared statements:

```python
cursor.execute("SELECT * FROM users WHERE name = %s", (user_input,))
```

Also: least-privilege DB accounts, input validation, WAF as defense in depth.

### XSS - the mental model

- **Reflected:** payload in request, reflected in response (phishing link).
- **Stored:** payload persisted in DB, hits every visitor (worse).
- **DOM-based:** client-side JS writes untrusted data into the DOM.

**Fix:** context-aware output encoding, CSP, HttpOnly cookies, modern frameworks that auto-escape.

### CSRF vs SSRF

- **CSRF:** attacker makes the *victim's browser* send a request. Fix: anti-CSRF tokens, SameSite cookies.
- **SSRF:** attacker makes the *server* send a request to internal resources. Fix: allowlists, block metadata endpoints, network egress controls.

### API security

APIs expose the same business logic as the web app, with fewer visual checks. Common risks:

- **Broken object-level authorization (BOLA):** the IDOR pattern in IDOR / BOLA, on every endpoint.
- **Broken function-level authorization:** administrative endpoints reachable by ordinary tokens.
- **Excessive data exposure:** the response includes fields the client should never see. Filter on the server; do not rely on the client to hide them.
- **Mass assignment:** the framework binds every JSON field, so a client sets `"role": "admin"` in a profile update.
- **No rate limits:** enables enumeration, scraping, and cost abuse.
- **GraphQL specifics:** introspection left enabled in production, and deep or batched queries that bypass per-request limits.

Testing: enumerate endpoints from the API specification (OpenAPI, GraphQL schema) and from client JavaScript; replay each request with a low-privilege token; compare responses against what that user should see. Controls: check authorization per object and per function in every handler, use explicit response fields, validate request schemas, rate-limit per identity, and cap GraphQL query depth and cost.

### Directory traversal

The application joins a user-supplied name onto a base directory and reads the result. `../` steps up out of that directory:

```http
GET /download?file=../../../../etc/passwd HTTP/1.1
```

If the server builds `/var/www/files/` plus the parameter without checking the result, the request reads `/etc/passwd`. Windows variants use `..\` and encoded forms (`%2e%2e%2f`), so filters that search for `../` alone fail.

Fix: resolve the final path (`realpath` or `Path.resolve()`), then check that the allowed base directory is a whole path-component prefix of it (compare path components, not raw strings, so `/var/www/files-old` does not pass a check for `/var/www/files`). Better still, map user input to an ID and let the server choose the filename. Run the process with read access only to the files it needs.

### IDOR / BOLA

**Insecure direct object reference** (IDOR) and **broken object-level authorization** (BOLA, the OWASP API Top 10 name for the same flaw) happen when the server trusts an identifier from the request and never checks that the caller owns the object.

Mechanism: the app builds `SELECT * FROM invoices WHERE id = ?` from a path parameter and returns the row. Authentication passes because the request carries a valid session. Authorization never ran against the object.

```http
GET /api/invoices/4812 HTTP/1.1
Cookie: session=<your valid session>
```

Change `4812` to a neighbouring ID owned by another customer. A `200` with someone else's data is the finding. Test it with two accounts you control, never with real users' data.

Fix: check ownership or permission on the object in the handler (`if invoice.owner_id != current_user.id: deny`), on every read, write and delete. Hiding the ID in the UI or using UUIDs does not fix it; UUIDs only make guessing harder.

### Defensive notes: SSRF, file upload, deserialization, JWT

*Concept only: no lab. Read it once, then apply it in your own lab or project.*

These flaws are common in lab targets and in real code. For each, the test is to confirm the flaw in your own lab app, then confirm the fix.

- **Server-side request forgery (SSRF).** The server fetches a URL that the user supplies. Fix: allow-list destinations, block link-local and metadata addresses (for example `169.254.169.254`), and do not return raw response bodies to the caller. OWASP lists SSRF under A01 in the 2025 Top 10.
- **Unrestricted file upload.** Fix: check type on the server by content, not only by extension; store uploads outside the web root with a random name; never execute them.
- **Insecure deserialization.** Fix: do not deserialize untrusted data into rich object graphs. Use data-only formats (JSON with a fixed schema) and verify integrity before parsing.
- **JSON Web Token (JWT) mistakes.** Fix: pin the accepted algorithm on the server, reject `alg: none`, verify the signature and the `exp` and `aud` claims, and never trust a token's header to choose the key.

Detection: log the rejected requests, watch for outbound connections from web servers to internal ranges (SSRF), and alert on uploads that are then requested as scripts.
