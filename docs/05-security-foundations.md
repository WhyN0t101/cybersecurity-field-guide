# 05 - Security Foundations

[Previous: 04 Certifications & Practice](./04-certifications-and-deliberate-practice.md) · [Guide home](../README.md) · [Next: 06 Offensive Security](./06-offensive-security.md)

> Topic: **Security Skills and Knowledge** (foundation half)

This chapter gives you the vocabulary and mental models that every other chapter uses. If you only remember five things from the guide, make them: CIA, least privilege, defense in depth, risk, and logs.

---

## Why it matters

Tools change. Frameworks get renamed. The principles below have survived for decades because they describe how systems actually fail.

A control is only as good as your model of the failure it prevents. Someone who knows "MFA stops credential stuffing" deploys SMS codes and is surprised when a phisher relays them in real time. Someone who knows *why* FIDO2 works - the signature is bound to the site's origin - picks the control that survives the attack they actually face. The difference is mechanism, not vocabulary.

---

## Parts

This chapter is split into 4 parts. Read them in order. The hands-on labs, common mistakes and checklist stay on this page.

| Part | Covers |
| --- | --- |
| [Part 1 - Principles and identity](./05-security-foundations-part-1-principles-and-identity.md) | sections 1-5: CIA, authentication, MFA, zero trust, defense in depth |
| [Part 2 - Governance and operations](./05-security-foundations-part-2-governance.md) | sections 6-11: risk, backups, teams, frameworks, standards, detection metrics |
| [Part 3 - Cryptography](./05-security-foundations-part-3-cryptography.md) | section 12: hashing, encryption, key exchange, signatures, certificates, post-quantum |
| [Part 4 - Protocols, audience and runbooks](./05-security-foundations-part-4-protocols-audience-runbooks.md) | sections 13-15: secure protocols, audience, runbooks |

---

## Hands-on labs

### Lab 5.1 - Threat model a personal app

*Status: untested. Steps are written from the docs and have not been run.*

Pick one app you use (or a small lab app). Write:

1. Assets (data, credentials, uptime).
2. Trust boundaries (browser, API, database, third parties).
3. Top five threats using STRIDE (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege).
4. One control per threat, mapped to CIA.

### Lab 5.2 - Risk register

*Status: untested. Steps are written from the docs and have not been run.*

Use the table in [section 6](./05-security-foundations-part-2-governance.md). Add three risks for your home lab. Score likelihood/impact 1-5, pick controls, calculate residual risk.

### Lab 5.3 - Password hashing demo

*Status: untested. Steps are written from the docs and have not been run.*

```bash
printf "password" | sha256sum
printf "password" | openssl passwd -6 -salt abc123 -stdin
printf "password" | openssl passwd -6 -salt xyz789 -stdin
```

Compare outputs. Same password + different salt → different hash. Then read the manual for Argon2id in your language of choice ([09](./09-programming-for-security.md)).

### Lab 5.4 - Certificate chain inspection

*Status: untested. Steps are written from the docs and have not been run.*

In a browser, click the padlock → certificate details. Record subject, issuer, SAN, validity, signature algorithm, and chain. Compare with `openssl s_client -connect example.com:443 -showcerts`.

### Lab 5.5 - Control mapping

*Status: untested. Steps are written from the docs and have not been run.*

Map five controls from your lab to NIST CSF functions (Identify/Protect/Detect/Respond/Recover) and CIS Controls v8. Put it in a table in your notes.

---

## Common mistakes

- Treating CIA as memorization instead of a decision tool.
- Thinking compliance equals security.
- Believing MFA via SMS is sufficient for privileged accounts.
- Storing fast unsalted hashes for passwords.
- Confusing zero trust with a single product purchase.
- Writing detections without considering false positives.
- Trusting a role claim in a token that outlives the role change.
- Calling a snapshot or a replication target a backup.
- Assuming TLS means the endpoint is trustworthy.

---

## Checklist

**Foundations**

- [ ] Understand CIA Triad
- [ ] Authentication vs Authorization
- [ ] MFA & 2FA
- [ ] Core Concepts of Zero Trust
- [ ] Understand Concept of Defense in Depth
- [ ] Perimiter vs DMZ vs Segmentation
- [ ] Understand Concept of Isolation
- [ ] Understand the Definition of Risk
- [ ] Roles of Compliance and Auditors
- [ ] Understand Backups and Resiliency
- [ ] Blue / Red / Purple Teams
- [ ] True Negative / True Positive
- [ ] False Negative / False Positive
- [ ] Understand Frameworks: Diamond Model, Kill Chain, ATT&CK
- [ ] Cyber Kill Chain
- [ ] Understand Common Standards: ISO, RMF, NIST, CIS, CSF
- [ ] Basics of Cryptography: Hashing, Salting, Key Exchange
- [ ] Private vs Public Keys, PKI, Obfuscation
- [ ] Secure vs Unsecure Protocols: FTP vs SFTP (SSH File Transfer Protocol), SSL vs TLS, IPSEC, DNSSEC, LDAPS, SRTP, S/MIME
- [ ] Understand Audience: Stakeholders, HR, Legal, Compliance, Management
- [ ] Understand Concept of Runbooks

**Deep dives live in the next two chapters**

- Offensive topics → [06](./06-offensive-security.md)
- Defensive topics → [07](./07-defensive-security.md)
- Handshakes → [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md)

**Self-test:** [Appendix G](./appendix-g-self-test.md) has questions for this chapter.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework)
- [FIPS (Federal Information Processing Standards) 203, ML-KEM](https://csrc.nist.gov/pubs/fips/203/final)
- [RFC 6238, TOTP](https://www.rfc-editor.org/rfc/rfc6238)
- [RFC 6749, OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749)
- [RFC 7636, PKCE (Proof Key for Code Exchange)](https://www.rfc-editor.org/rfc/rfc7636)
- [RFC 5280, X.509 certificates](https://www.rfc-editor.org/rfc/rfc5280)
- [MITRE ATT&CK](https://attack.mitre.org)
- [ISO/IEC 27001 (overview)](https://www.iso.org/standard/27001)
- [Microsoft Security Development Lifecycle](https://www.microsoft.com/en-us/securityengineering/sdl)

---
