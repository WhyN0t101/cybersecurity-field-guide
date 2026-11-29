# Changelog

All notable changes to the guide. Dates are when the change was made.

## Unreleased

### Open items

- Lab steps have not been run on Windows 11 25H2 or Kali 2026.x.
- Mermaid diagrams (21 blocks) have been checked for syntax by reading only; not rendered in a mermaid viewer.
- Topic index not yet checked line by line: each mapped section may not fully teach its topic.
- Appendix C (glossary) checked for accuracy but not every term.
- Chapters 10 and 11 read once; rubric wording and tool names not all verified.

## 2026-11-29 (split round)

### Split

- `03` networking: five parts (models and addressing; topologies and devices; LAN, DHCP and DNS; VLAN, NAT and ports; handshakes, storage and troubleshooting).
- `05` security foundations: four parts plus cryptography (principles and identity; governance and operations; cryptography; protocols, audience and runbooks).
- `07` defensive security: four parts (hardening and IDS/IPS, now including email authentication; logs, SIEM and detection; incident response and intelligence; hunting, forensics, malware and vulnerabilities).
- `08` cloud security: three parts (services and models; serverless and deployment; storage, IaC, containers, supply chain, secrets, scenarios).

### Fixed

- Anchors, file links, and topic index remapped to the new part files; link check reports 0 broken.
- A section lost during the `08` split (AWS, Azure, GCP scenarios) was restored from the original text.
- Azure and GCP commands verified against vendor docs; `iam.managed.disableServiceAccountKeyCreation` added as the managed successor.
- Dead reference (PTES) removed.

## 2026-11-29 (depth round)

### Added

- Detection: Sysmon event guide (`07` part 1); YARA rules with tuning (`07` part 3).
- Cloud: AWS, Azure, and GCP attack and incident scenarios with detection and response (`08` part 2).
- AppSec: secure SDLC, SAST, DAST, dependency security (`09` part 3).
- Identity: Active Directory and Entra ID attack paths and defenses (`06` part 2, section 13); enterprise network layout.
- Practice: appendix F, lab ladder in three levels across seven tracks.
- Validation: a References section on every chapter hub, linking RFCs, NIST, OWASP, MITRE, and vendor documentation.

### Fixed

- Forward references: EPSS and BOLA defined before use.
- Runbook definition kept in one place (`07` part 3, section 14).
- Topic index: entries placed in chapter sections; checkbox count corrected.

### Open items

- External reference URLs were chosen from memory and are not checked by `tools/check_links.py`; check them before publishing.
- Word-count guideline still exceeded in 05 main, 07 part 1, 08 part 1, 03 parts 1-2.
- Email authentication still sits under "Common tools" in `07` part 2.

## 2026-11-29 (second round)

### Added

- `05`: threat modeling (STRIDE, LINDDUN); OAuth 2.0 and OIDC token theft; third-party and vendor risk; post-quantum transition (part 2).
- `06`: API security; AI and LLM application security (new section 12, OWASP LLM Top 10 2025).
- `07`: email authentication (SPF, DKIM, DMARC); communicating during an incident; prioritizing vulnerabilities (CVSS, EPSS, KEV, SSVC); detection as code and coverage; Linux forensic artifacts.
- `08`: containers and Kubernetes; software supply chain (SBOM, SLSA, signing); secrets lifecycle.
- `09`: secret scanning pointer.
- `03`: industrial networks (Purdue model, Modbus).
- `appendix B`: mobile and IoT pointers.

### Split

- `06` offensive security into two parts; `08` cloud security into two parts.

### Fixed

- Malware group in topic index now points at the correct sections; "Whishing" aligned to "Vishing".
- dd imaging: removed `conv=noerror,sync` advice (pads bad sectors); use ddrescue with a log.
- iptables example: allow rules now precede the DROP policy (SSH lockout).
- Windows client servicing: 24 months (Home/Pro), 36 months (Enterprise/Education).
- NIST SP 800-61 Rev. 3 noted alongside Rev. 2.
- Lab VM sizing aligned with Appendix A.

### Open items

- 05 main (8.7k words), 07 part 1 (8.3k), 08 part 1 (5.1k), and 03 parts 1-2 (5.3k, 5.0k) are above the 4,000-word split guideline.
- Verified by search: OWASP LLM Top 10 2025 names, SLSA v1.0 build levels, FIPS 203/204/205. Verified from memory only: SEC and regulator timelines (deliberately left vague), Volatility plugin names, kubectl flags.

## 2026-11-29

### Added

- Chapter 05 cryptography moved to its own part file (`05-security-foundations-part-2-cryptography.md`).
- Appendix D: SPL and KQL side-by-side walkthrough, moved out of chapter 07.
- Appendix E: acronym list.
- Diagrams and tables in chapters 01, 03, 04, 05, 06, 07, 08.
- `tools/check_links.py`: internal link and anchor checker.
- `CONTRIBUTING.md`, this changelog, and an SVG banner and learning-path graphic for the README.

### Changed

- Chapter 02: Windows, Linux, and macOS sections condensed; duplicate ACL example removed.
- Chapter 05: IDOR/BOLA moved to chapter 06 with a pointer; risk register commentary condensed.
- Chapter 06: Windows identity techniques expanded; OWASP Top 10 table moved to the 2025 edition; malware lifecycle expanded.
- Chapter 08: IAM and attack-pattern sections condensed; CloudTrail retention and lab cost wording corrected.
- Chapter 10: scenario answer table added.
- Chapter 11: sample-hash and cloud-lab safety notes added.
- Chapter 04: certification costs replaced by a cost model; Security+ status corrected; lab notebook points to the note template.
- Appendix A: Metasploitable 3 built from source; Juice Shop tag pinned; Windows VM disk raised to 80 GB; Proxmox section condensed.
- Appendix C: GTFOBins casing, MTU wording, and new terms (Sigma, STRIDE, YARA, rules of engagement).

### Fixed

- Argon2 cost example: contradictory guess rate now explained as an assumption.
- Topic index: false completion claims removed; counts corrected.
- Lab network-mode contradiction in the note template.
