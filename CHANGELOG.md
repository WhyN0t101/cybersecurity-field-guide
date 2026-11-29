# Changelog

All notable changes to the guide. Dates are when the change was made.

## Unreleased

### Open items

- Lab steps have not been run on Windows 11 25H2 or Kali 2026.x.
- Mermaid diagrams (21 blocks) have been checked for syntax by reading only; not rendered in a mermaid viewer.
- Topic index not yet checked line by line: each mapped section may not fully teach its topic.
- Appendix C (glossary) checked for accuracy but not every term.
- Chapters 10 and 11 read once; rubric wording and tool names not all verified.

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
