# 05 Security Foundations - Part 4 of 4: Protocols, audience and runbooks

[05 Security Foundations hub](./05-security-foundations.md) · **Part 4 of 4: Protocols, audience and runbooks** · [Chapter labs and checklist](./05-security-foundations.md)

> Covers sections 13-15: secure protocols, audience, runbooks.

## Learning outcomes

By the end of this part you should be able to:

- Name the secure replacement for a plaintext protocol.
- Tailor the same finding for an engineer, an executive, and a regulator.
- Write a runbook with preconditions, steps, verification, and rollback.
- Explain why a runbook is tested, dated, and owned.

---

<a id="secure-vs-unsecure-protocols"></a>

## 13. Secure vs unsecure protocols

"Secure" is a property of the whole path, not a word in the protocol name. For each replacement, know what it adds and what stays exposed.

| Insecure | Secure replacement | What it adds | Still exposed |
| --- | --- | --- | --- |
| FTP | SFTP / FTPS | Encrypted credentials and data; SFTP is an SSH subsystem on one port, FTPS is FTP plus TLS on two channels | Long-lived credentials, host key trust on first use, data at rest |
| SSL | TLS 1.2/1.3 | Fixes protocol flaws; TLS 1.3 drops RSA key transport and CBC, one round trip | Trust model; SNI and IP metadata unless ECH is used |
| HTTP | HTTPS | Confidentiality and integrity of requests and responses; HSTS prevents downgrade | Domain and IP visible; traffic analysis; server-side logs |
| Telnet | SSH | Encrypted session, host authentication, key-based login | Password auth if keys are not enforced; TOFU host keys |
| LDAP | LDAPS / StartTLS | Encrypted bind and queries | Anonymous bind if misconfigured; per-entry ACLs still decide access |
| DNS | DNSSEC | Signs records so a resolver can detect forgery (origin and integrity) | Queries not encrypted. DoH/DoT encrypt in transit, but the resolver still sees them |
| SMTP (implicit) | SMTPS / STARTTLS | Hop-by-hop encryption | Opportunistic by default, so downgrade is possible; sender identity needs SPF/DKIM/DMARC |
| RDP | RDP over TLS / VPN | Encrypted session, network-level authentication | RDP stays a high-value target for credential attacks and pre-auth bugs; use a gateway and MFA |
| SIP/RTP plaintext | SRTP | Encrypted media with integrity; TLS for signaling | Metadata; SDES key exchange is weak - prefer DTLS-SRTP |
| Email attachments | S/MIME / PGP | End-to-end content encryption and signatures | Subject and metadata visible; key distribution and revocation are hard; no forward secrecy |
| IP plaintext | IPsec (ESP/AH) | ESP encrypts and authenticates at layer 3; AH authenticates only | Endpoints, traffic analysis, over-broad tunnel policies |
| SMBv1 | SMBv2/3 with signing | Removes an obsolete protocol with serious flaws; adds signing and SMB 3.x encryption | NTLM relay if signing is not required; share ACLs still decide access |

**Key distinction:** DNSSEC authenticates DNS data; DoH/DoT encrypt DNS queries. A site can have DNSSEC and still leak every query to its resolver, or use DoH and still accept forged records if it does not validate.

The pattern: encryption fixes *confidentiality in transit*. It does not fix endpoint authentication, authorization, replay, or what happens to the data at the other end. That is why "we use TLS" is not an answer to "is this secure?"

---

<a id="audience"></a>

## 14. Understand your audience

Security is a communication job as much as a technical one.

| Audience | What they care about | How to talk to them |
| --- | --- | --- |
| Stakeholders / executives | Business impact, cost, reputation | Risk in business terms, no jargon |
| Management | Timelines, ownership, resourcing | Clear decisions and asks |
| Legal / Privacy | Regulatory obligations, liability | Cite specific requirements |
| Compliance / Audit | Evidence, controls, process | Show artifacts, not opinions |
| HR | People, policy, training, offboarding | Procedures and consistent enforcement |
| Engineers | Feasibility, impact on delivery | Concrete fixes, automation, PRs |
| SOC analysts | Alerts, context, severity | IOCs, detections, playbooks |

### A worked translation

The finding: "SQL injection in the `username` parameter of `/login`, exploitable without authentication; the query returns rows from `customers`, including email and password hash."

**For an executive:**

> Anyone on the internet can read our customer table without logging in, including email addresses and password hashes. The fix is about two engineer-days. If we do not fix it, we face a likely breach-notification obligation and public disclosure. I recommend shipping it this week and delaying the reporting dashboard by two days.

**For an engineer:**

> `login.php:42` concatenates `$_POST['username']` into the query. Replace it with a parameterized statement and add a regression test that posts `' OR 1=1 --`. The same file has six other concatenated queries; fix them in the same PR. The `customers` table has no rate limiting in front of it, so add that to the backlog.

**For legal and compliance:**

> This is an unauthenticated path to personal data - email addresses and password hashes - which falls under our privacy obligations. If it has been exploited, notification duties may apply. We need the remediation date and whether access logs show the endpoint being probed before the fix.

Same finding, three units: money and reputation, file and line number, obligation and evidence. Lead with impact, then the ask, then the evidence. Do not lead with CVE-style vocabulary, do not claim a breach without evidence, and never give an executive a fix they cannot fund or a date engineering has not agreed to.

---

<a id="runbooks"></a>

## 15. Runbooks and standard procedures

Runbooks and playbooks are defined, with an example, in [07 part 4, section 14](./07-defensive-security-part-4-hunting-forensics-malware.md). This section covers how they fit governance: owners, review dates, and links from alerts.

```text
Runbook: renew an expiring TLS certificate
  1. Confirm expiry: openssl s_client -connect app.example.com:443 | openssl x509 -noout -dates
  2. Issue a new certificate from the internal CA with the same SAN list.
  3. Deploy to the load balancer; keep the old certificate loaded until validation passes.
  4. Verify chain and hostname, then remove the old certificate after 24 hours.
  Rollback: reattach the previous certificate. Escalate after 30 minutes.

Playbook: suspected ransomware on a workstation
  1. Isolate the host (EDR containment, not shutdown - preserve memory).
  2. Determine scope: which shares, accounts, and backup jobs ran in the last 24 hours.
  3. Decide: contain and investigate, or invoke recovery. Criteria and approver are named.
  4. Communications: who tells legal, who tells the customer, who speaks publicly.
```

A runbook reduces variance and makes on-call survivable at 03:00. A playbook keeps a team coordinated when facts are incomplete. Both are audit evidence, and both go stale - put a review date on them, link them from the alert that triggers them, and delete steps nobody has run in a year. See [07 - Runbooks & playbooks](./07-defensive-security-part-4-hunting-forensics-malware.md).

---

**Previous:** [Part 3](./05-security-foundations-part-3-cryptography.md) · **Next:** [Chapter labs and checklist](./05-security-foundations.md)
