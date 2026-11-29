<p align="center">
  <img src="./assets/banner.svg" alt="Cyber Security Expert - Field Guide" width="100%">
</p>

<p align="center">
  <img alt="Chapters" src="https://img.shields.io/badge/chapters-12%20%2B%20appendices-22d3ee?style=flat-square">
  <img alt="Labs" src="https://img.shields.io/badge/labs-optional-4ade80?style=flat-square">
  <img alt="Status" src="https://img.shields.io/badge/status-draft%20for%20review-f59e0b?style=flat-square">
</p>

<p align="center">
  <b>A self-study field guide to cyber security.</b><br>
  It explains <i>how things work</i>, how they fail, and what stops the failure.
</p>

<p align="center">
  <a href="./docs/00-how-to-use-this-guide.md">Start here</a> ·
  <a href="./docs/topic-index.md">Topic index</a> ·
  <a href="./docs/appendix-c-glossary.md">Glossary</a> ·
  <a href="./docs/appendix-e-acronyms.md">Acronyms</a> ·
  <a href="./docs/appendix-g-self-test.md">Self-test</a> ·
  <a href="./CONTRIBUTING.md">Contribute</a>
</p>

---

## Why this guide

Most study lists tell you *which topics exist*. This guide explains them.

| A typical topic list | This guide |
| --- | --- |
| A node that says "Understand the OSI model" | A chapter that explains encapsulation, shows a request layer by layer, and checks each claim with a worked example |
| A list of attacks | The mechanism of each attack, the packet or request it produces, and the control that stops it |
| "Learn cryptography" | Hash properties, salt and KDF arithmetic, modes of operation, Diffie-Hellman with numbers, certificate chain validation |
| Links to other resources | Explanations that stand on their own, with diagrams, tables, and labs for those who want them |

Labs are **optional**. A topic counts as understood when you can explain it in your own words. Labs are there for hands-on reps and portfolio evidence.

---

## Learning path

<p align="center">
  <img src="./assets/learning-path.svg" alt="Learning path: foundations 00 to 05, then offensive, defensive, cloud, programming, career, capstones" width="100%">
</p>

| If you are… | Read first | Then |
| --- | --- | --- |
| New to IT | [00](./docs/00-how-to-use-this-guide.md) → [01](./docs/01-fundamental-it-skills.md) | [02](./docs/02-operating-systems-and-virtualization.md), [03](./docs/03-networking-knowledge.md) |
| Comfortable with PCs and networks | [03](./docs/03-networking-knowledge.md) | [05](./docs/05-security-foundations.md) |
| A developer moving into security | [09](./docs/09-programming-for-security.md) | [06](./docs/06-offensive-security.md) |
| Preparing for interviews | [10](./docs/10-specializations-and-career.md) | [11](./docs/11-capstone-projects.md) |
| Looking for one specific topic | [Topic index](./docs/topic-index.md) | the chapter it links to |

---

## Chapters

| # | Chapter | Covers |
| --- | --- | --- |
| 00 | [How to use this guide](./docs/00-how-to-use-this-guide.md) | Study loop, 12-week plan, note template |
| 01 | [Fundamental IT skills](./docs/01-fundamental-it-skills.md) | Hardware, boot chain, cabling, troubleshooting, document threats |
| 02 | [Operating systems & virtualization](./docs/02-operating-systems-and-virtualization.md) | Windows, Linux, macOS internals, permissions, VMs, network modes |
| 03 | [Networking](./docs/03-networking-knowledge.md) | OSI, IP and subnetting, DNS/DHCP/NAT, protocols, TLS, troubleshooting |
| 04 | [Certifications & practice](./docs/04-certifications-and-deliberate-practice.md) | Cert paths, CTFs, deliberate practice |
| 05 | [Security foundations](./docs/05-security-foundations.md) | CIA, authentication, zero trust, risk, backups, frameworks, metrics |
| 06 | [Offensive security](./docs/06-offensive-security.md) | Rules of engagement, attack types, web attacks, privilege escalation, malware |
| 07 | [Defensive security](./docs/07-defensive-security.md) | Detection, logs, SIEM, incident response, forensics, threat intel |
| 08 | [Cloud security](./docs/08-cloud-security.md) | Shared responsibility, IAM, storage, IaC, AWS / Azure / GCP |
| 09 | [Programming for security](./docs/09-programming-for-security.md) | Python, Bash, PowerShell, JavaScript, Go, C/C++, secure coding |
| 10 | [Specializations & career](./docs/10-specializations-and-career.md) | Role tracks, resume, interview bank, job-search plan |
| 11 | [Capstone projects](./docs/11-capstone-projects.md) | Five portfolio projects with rubrics |
| A | [Lab setup](./docs/appendix-a-lab-setup.md) | Home lab, network modes, target apps |
| B | [Toolkit](./docs/appendix-b-toolkit.md) | Tools by job |
| C | [Glossary](./docs/appendix-c-glossary.md) | Terms with short definitions |
| D | [Detection query syntax](./docs/appendix-d-query-syntax.md) | SPL and KQL side by side |
| E | [Acronyms](./docs/appendix-e-acronyms.md) | Every acronym in the guide, expanded |
| F | [Lab ladder](./docs/appendix-f-lab-ladder.md) | Labs in three levels, by track |
| G | [Self-test](./docs/appendix-g-self-test.md) | 60 questions with answers, by chapter |
| – | [Topic index](./docs/topic-index.md) | Every subtopic, mapped to its section |

Chapters 03, 05, 06, 07, 08 and 09 are split into parts. Each chapter page lists its parts.

---

## Role paths

| Target role | Read | Then build |
| --- | --- | --- |
| SOC analyst / incident responder | [07](./docs/07-defensive-security.md), [05](./docs/05-security-foundations.md) | Home SOC and an IR report ([Capstone 1](./docs/11-capstone-projects.md)) |
| Penetration tester / red team | [06](./docs/06-offensive-security.md), [09](./docs/09-programming-for-security.md) | Web app pentest report ([Capstone 2](./docs/11-capstone-projects.md)) |
| Application security | [09](./docs/09-programming-for-security.md), [06](./docs/06-offensive-security.md) | Secure code review and a SAST pipeline |
| Cloud security | [08](./docs/08-cloud-security.md), [09](./docs/09-programming-for-security.md) | Cloud misconfiguration audit ([Capstone 4](./docs/11-capstone-projects.md)) |
| Malware analyst / forensics | [07](./docs/07-defensive-security.md), [06](./docs/06-offensive-security.md) | Malware analysis report ([Capstone 3](./docs/11-capstone-projects.md)) |
| GRC / risk / audit | [05](./docs/05-security-foundations.md) | Risk register and control mapping |

---

## How a chapter works

Every core chapter follows the same shape:

1. **Why it matters**: what breaks if you skip it.
2. **Concepts**: the explanation, with diagrams and tables where they help.
3. **Optional labs**: concrete steps, 15 to 60 minutes each.
4. **Common mistakes**: the traps that waste time.
5. **Checklist**: the topic labels, for tracking.

Read one section at a time. Explain it back in two sentences. Write a five-minute note.

---

## Progress model

- `- [ ]` not started
- `- [x]` you can explain the concept in your own words, including how it works and why it matters
- Add a `📓` note next to items you have written a note or writeup for

Labs are optional practice. A topic counts as understood once you can explain it; you do not need a lab to tick a box. The [topic index](./docs/topic-index.md) is the flattened checklist (about 337 checkboxes, including group headings).

---

## Repository layout

```text
.
├── README.md              this page
├── CONTRIBUTING.md        how to change or add content
├── CHANGELOG.md           what changed, and when
├── LICENSE                CC BY-SA 4.0, for the prose
├── LICENSE-MIT            MIT, for tools/
├── assets/                SVG graphics used by this page
├── docs/                  the guide: chapters, parts, appendices, topic index
├── tools/
│   ├── check_links.py     checks internal links, anchors, and images
│   ├── check_terms.py     checks acronym and glossary coverage
│   └── term-allowlist.txt deliberate exceptions for the term checker
```

Check the links and terms before you commit:

```bash
python tools/check_links.py
python tools/check_terms.py
```

---

## Ethics and scope

Everything here assumes **authorized lab environments or systems you own**. The offensive chapters state rules of engagement on purpose: see [06 - Rules of engagement](./docs/06-offensive-security-part-1-attacks-and-web.md). Never scan, probe, or exploit systems you do not own or have written permission to test.

---

## Status and maintenance

- **Checked:** internal links, anchors, and images (`tools/check_links.py`); acronym and glossary coverage (`tools/check_terms.py`); Markdown lint (`markdownlint-cli2`). Vendor-sourced figures (prices, exam codes, dates, licence terms) are tracked in [the fact register](./docs/facts.md) with a status and a check date; rows marked `unverified` or `blocked` have not been re-checked.
- **Not yet checked:** lab steps on current OS builds, and the mermaid diagrams in every renderer. The open list is in [CHANGELOG](./CHANGELOG.md).

To update: review each chapter against current products and standards, fix what changed, run the link checker, and add a CHANGELOG entry.

---

## Contributing

Corrections, outdated versions, and clearer explanations are welcome. Read [CONTRIBUTING.md](./CONTRIBUTING.md) first.

## License

The prose in `docs/` and the root Markdown files is licensed under [CC BY-SA 4.0](./LICENSE). The scripts in `tools/` are licensed under the [MIT License](./LICENSE-MIT). You may reuse and adapt the text with attribution and share-alike; you may reuse the code with attribution.

**Next:** [00 - How to use this guide](./docs/00-how-to-use-this-guide.md)
