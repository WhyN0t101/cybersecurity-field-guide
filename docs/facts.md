# Fact register

This file tracks the claims in the guide that go stale: exam codes and dates, certification rules, product versions, prices, and standard editions. Prose can be reviewed once; these claims need a date and a source.

**Status values**

- **verified**: checked against the named source on the date shown.
- **unverified**: carried from the previous revision; check before relying on it.
- **blocked**: the vendor page refused an automated fetch (403) or is paywalled; check in a browser.

Add a row when you add a volatile claim. Update the date when you re-check. A claim without a row is a claim nobody owns.

| Claim | Where | Status | Source | Checked |
| --- | --- | --- | --- | --- |
| CompTIA Security+ V8 uses exam code SY0-801, launches 17 November 2026, 90 questions, 90 minutes, passing score 750, recommends two years of experience | `04-certifications-and-deliberate-practice.md` | verified | [CompTIA Security+ V8](https://www.comptia.org/en-us/certifications/security/v8/) | 2026-11-29 |
| SY0-701 retires 11 June 2027 for English-language exams | `04-certifications-and-deliberate-practice.md` | unverified | CompTIA exam page (retirement date not shown on the V8 page) | 2026-11-29 |
| CompTIA certifications renew on a three-year cycle with about 50 CEUs | `04-certifications-and-deliberate-practice.md` | unverified | CompTIA renewal policy | 2026-11-29 |
| CISSP requires five years of paid experience and moves to a new exam outline on 15 April 2027 | `04-certifications-and-deliberate-practice.md` | verified | [ISC2 CISSP](https://www.isc2.org/certifications/cissp) | 2026-11-29 |
| CISSP renews with 120 CPEs every three years plus a US$135 annual maintenance fee | `04-certifications-and-deliberate-practice.md` | unverified | ISC2 certification maintenance page | 2026-11-29 |
| ISACA CISA and CISM renew with 120 CPEs every three years | `04-certifications-and-deliberate-practice.md` | unverified | ISACA certification maintenance | 2026-11-29 |
| GIAC certifications renew with 36 CPEs every four years | `04-certifications-and-deliberate-practice.md` | unverified | GIAC certification maintenance | 2026-11-29 |
| CEH renews every three years with 120 ECE credits and an annual fee of about US$80 | `04-certifications-and-deliberate-practice.md` | unverified | EC-Council renewal policy | 2026-11-29 |
| OSCP+ is valid for three years; older OSCP certifications do not expire | `04-certifications-and-deliberate-practice.md` | unverified | OffSec certification policy | 2026-11-29 |
| BTL1 is provided by Security Blue Team, renamed Centri in June 2026, and does not expire | `04-certifications-and-deliberate-practice.md` | unverified | Security Blue Team / Centri | 2026-11-29 |
| PSAA exam vouchers are valid for 12 months | `04-certifications-and-deliberate-practice.md` | unverified | TCM Security | 2026-11-29 |
| CDSA is a seven-day practical that requires the HTB Academy SOC Analyst path | `04-certifications-and-deliberate-practice.md` | unverified | Hack The Box | 2026-11-29 |
| Python 3.9 reached end of life on 31 October 2025; 3.10 reaches it on 1 October 2026 | `09-programming-for-security-part-1-python-and-bash.md` | verified | [endoflife.date/python](https://endoflife.date/python) | 2026-11-29 |
| NIST published FIPS 203, 204 and 205 as final standards in August 2024 | `05-security-foundations-part-3-cryptography.md` | verified (pages exist; publication month from the standard) | [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final), [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) | 2026-11-29 |
| NIST SP 800-61 Rev. 3 is the current incident-response guidance | `07-defensive-security-part-3-incident-response-and-intel.md` | verified (page exists) | [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | 2026-11-29 |
| OWASP Top 10 2025 is the current edition and lists A01-A10 as described | `06-offensive-security-part-1-attacks-and-web.md` | verified (page exists) | [OWASP Top 10 2025](https://owasp.org/Top10/2025/) | 2026-11-29 |
| ISO/IEC 27001:2022 Annex A contains 93 controls in four themes | `05-security-foundations-part-2-governance.md` | blocked | [ISO/IEC 27001](https://www.iso.org/standard/27001) returns 403 to automated fetches | 2026-11-29 |
| MITRE ATT&CK Enterprise has 15 tactics in v19 (April 2026) and v20 (October 2026) | `05-security-foundations-part-2-governance.md` | unverified | [ATT&CK updates](https://attack.mitre.org/resources/updates/) | 2026-11-29 |
| CVSS v4.0 was released in 2023 and changes the base metrics as described | `07-defensive-security-part-4-hunting-forensics-malware.md` | unverified | [FIRST CVSS](https://www.first.org/cvss/) | 2026-11-29 |
| Splunk Free indexes up to 500 MB per day | `11-capstone-projects.md` | unverified | Splunk licensing page | 2026-11-29 |
| Windows 11 25H2 uses build 26200 | `02-operating-systems-and-virtualization.md` | unverified | [Windows 11 release information](https://learn.microsoft.com/en-us/windows/release-health/windows11-release-information) | 2026-11-29 |
| A GDPR personal-data breach must be reported to the supervisory authority within 72 hours | `05-security-foundations-part-2-governance.md` | verified | GDPR Article 33 | 2026-11-29 |
| TLS 1.3 is specified in RFC 8446 | `03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md` | verified (page exists) | [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446) | 2026-11-29 |

## What is not tracked here

- Definitions and mechanisms (how TLS works, what a hash does). These change slowly and are reviewed with the chapter.
- Lab steps and screenshots. These are marked untested in the chapter and are outside this register.
- Tool installation instructions. Pin the version in the lab note instead.

## Review cadence

- Re-check every `unverified` row before a release.
- Re-check `verified` rows every six months, or when a vendor announces a change.
- When a claim changes, update the prose, this row, and `CHANGELOG.md` in the same commit.
