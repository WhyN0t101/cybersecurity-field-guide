# 11 - Capstone Projects

[Previous: 10 Specializations & Career](./10-specializations-and-career.md) · [Guide home](../README.md) · [Topic index](./topic-index.md)

Capstones turn the topics into evidence. Pick **one** to do properly, not five superficially. Each has a defined deliverable and a rubric you can use to judge yourself honestly.

## Learning outcomes

By the end of this chapter you should be able to:

- Choose the capstone that matches your target role.
- Scope a project so it fits the time you actually have.
- Produce evidence that another person can check and reproduce.
- Present the project in five minutes and defend the decisions behind it.
- Separate what you observed from what you inferred.

---

## How to choose

| If your target is… | Build |
| --- | --- |
| SOC / Incident Responder | Capstone 1 - Home SOC |
| Penetration Tester | Capstone 2 - Web App Pentest |
| Cloud Security | Capstone 4 - Cloud Audit |
| Malware Analyst / Forensics | Capstone 3 - Malware Analysis |
| Security Engineer / Automation | Capstone 5 - Toolkit |

Every capstone lives in your [portfolio repo](./10-specializations-and-career.md) with a README, dated notes, and a final report in Markdown or PDF.

---

<a id="capstone-1-home-soc"></a>

## Capstone 1 - Home SOC

**Goal:** detect and investigate attacks in your own lab using a SIEM.

**Build on:** [02](./02-operating-systems-and-virtualization.md), [03](./03-networking-knowledge.md), [07](./07-defensive-security.md).

**Steps:**

1. Deploy Wazuh or Splunk Free (500 MB/day indexing cap) and ingest logs from Kali, Ubuntu, and Windows lab VMs.
2. Generate real events: failed SSH logins, failed RDP logons, new user creation, suspicious PowerShell.
3. Write 8 detections (Sigma-style or native queries), e.g.:
   - 5+ failed SSH logons from one IP in 5 minutes,
   - Windows Event ID 4720 (user created),
   - RDP brute force (4625 burst),
   - LSASS access (from [07](./07-defensive-security-part-2-logs-siem-and-detection.md)).
4. Build a dashboard with: events over time, top source IPs, top alerts, affected hosts.
5. Run the phishing tabletop from [07](./07-defensive-security.md) and write an incident report.

**Deliverables:** architecture diagram, saved searches/rules, dashboard screenshot, IR report, lessons learned.

**Rubric:**

- [ ] Logs from at least 3 hosts are actually arriving (show raw events).
- [ ] Detections have severity, false-positive notes, and a linked playbook.
- [ ] IR report has a timeline with UTC timestamps.
- [ ] You can explain one detection end-to-end: log → rule → alert → action.

---

<a id="capstone-2-web-application-penetration-test"></a>

## Capstone 2 - Web Application Penetration Test

**Goal:** perform a complete, scoped assessment of a deliberately vulnerable app and write a professional report.

**Build on:** [06](./06-offensive-security.md), [09](./09-programming-for-security.md).

**Steps:**

1. Write a rules-of-engagement document for your own app ([06](./06-offensive-security-part-1-attacks-and-web.md)).
2. Deploy OWASP Juice Shop or DVWA (Damn Vulnerable Web Application) in an isolated VM.
3. Recon: enumerate endpoints, parameters, technologies, and headers.
4. Test at least 6 vulnerability classes: SQLi, XSS, CSRF, IDOR, SSRF (if available), broken auth.
5. For each: capture the request/response, prove impact, rate severity (CVSS), and write the fix.
6. Write an executive summary and a technical appendix.
7. Retest one finding after fixing it.

**Deliverables:** RoE, evidence screenshots, findings table, report PDF/Markdown, retest note.

**Rubric:**

- [ ] Scope and exclusions are explicit.
- [ ] Every finding has evidence, impact, severity, and remediation.
- [ ] No testing occurred outside scope.
- [ ] You can explain the root cause of each finding in code terms.

---

<a id="capstone-3-malware-analysis-report"></a>

## Capstone 3 - Malware Analysis Report

**Goal:** analyze a sample safely and produce actionable detections.

**Build on:** [07](./07-defensive-security-part-4-hunting-forensics-malware.md), [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md).

**Steps:**

1. Build a dedicated analysis VM: no shared folders, internal-only network (no host adapter), snapshot ready ([Appendix A](./appendix-a-lab-setup.md)).
2. Choose a sample from a reputable repository such as MalwareBazaar and follow its terms of use, or write a benign "simulant" that mimics behavior. Handle samples as live malware: password-protected archives, never executed on your host.
3. Static analysis: hash, strings, imports, packer detection, PE/ELF headers.
4. Dynamic analysis: run in sandbox, capture process tree, network connections, file/registry changes.
5. Extract IOCs: hashes, IPs, domains, mutexes, paths.
6. Write a YARA rule and a Sigma rule for observed behavior.
7. Write the report with a MITRE ATT&CK mapping.

**Deliverables:** sample hash, behavior timeline, IOC table, YARA/Sigma rules, ATT&CK mapping, report.

**Rubric:**

- [ ] Analysis was performed in an isolated VM (document network mode).
- [ ] IOCs are specific enough to be useful.
- [ ] Detections were tested against the sample (or a benign simulant).
- [ ] Report distinguishes observed facts from hypotheses.

---

<a id="capstone-4-cloud-misconfiguration-audit"></a>

## Capstone 4 - Cloud Misconfiguration Audit

**Goal:** find and fix real misconfigurations in your own cloud account.

**Build on:** [08](./08-cloud-security.md), [09](./09-programming-for-security.md).

**Steps:**

1. Create a dedicated free-tier account with billing alarms. Use this account only; never introduce these misconfigurations into an account that holds real data.
2. Deploy a small environment with Terraform: VPC/VNet, VM, object storage, IAM roles.
3. Intentionally introduce 5 misconfigurations: public bucket (empty, with no real data), wildcard IAM policy, open security group, hardcoded key in a repo, audit logging disabled. For the hardcoded key, use a throwaway credential, keep the repo private, and revoke the key immediately after the exercise.
4. Scan with Prowler/ScoutSuite/checkov and confirm the tools find them.
5. Remediate each via IaC (not console clicks) and re-scan.
6. Optionally run one CloudGoat scenario to practice exploitation. CloudGoat deploys deliberately vulnerable infrastructure: run it in a separate throwaway account and tear it down with its destroy command when finished.
7. Write the audit report: finding, risk, evidence, fix, verification.

**Deliverables:** Terraform code, scan output before/after, IAM policy examples, audit report.

**Rubric:**

- [ ] Each finding maps to a concrete control (CIS AWS/Azure/GCP benchmark).
- [ ] Fixes are reproducible from code.
- [ ] Audit logging was enabled and evidence drawn from it.
- [ ] You can explain the shared-responsibility boundary for each service.

---

<a id="capstone-5-security-automation-toolkit"></a>

## Capstone 5 - Security Automation Toolkit

**Goal:** ship a small but polished set of tools that solves problems you actually hit in earlier labs.

**Build on:** [09](./09-programming-for-security.md).

**Steps:**

1. Pick 4-5 utilities from your labs, e.g.:
   - auth-log failed-login summarizer (Python),
   - subnet calculator / IP sorter (Python or Go),
   - Windows enumeration to CSV (PowerShell),
   - alive-host scanner (Bash),
   - XSS-safe demo page (JavaScript).
2. Put them in one Git repo with a clear README, install steps, and example output.
3. Add tests (even simple ones) and a `LICENSE`.
4. Add CI that runs tests and a linter on every commit.
5. Write one page per tool: problem, design, usage, limitations.

**Deliverables:** repo URL, README, tests, CI badge, one-page design notes.

**Rubric:**

- [ ] Someone else can clone and run the tools with only the README.
- [ ] Inputs are validated; errors are handled explicitly.
- [ ] No secrets are committed.
- [ ] Every tool solved a real lab problem you can describe.

---

<a id="scope-time-and-evidence"></a>

## Scope, time, and evidence

A capstone fails in one of two ways: it is too large to finish, or it is finished but nobody can check it. Scope for the time you have, and collect evidence while you work rather than reconstructing it afterward.

| Capstone | Realistic effort | Minimum viable version | Stretch |
| --- | --- | --- | --- |
| Home SOC | 20-30 hours | One host, three detections, one IR report | Three hosts, eight detections, dashboard |
| Web pentest | 20-30 hours | Six findings with evidence and fixes | Retest, CVSS v4.0 scoring, executive briefing |
| Malware analysis | 15-25 hours | Static analysis, one dynamic run, two rules | Full IOC table, ATT&CK map, detection test |
| Cloud audit | 15-25 hours | Three misconfigurations found and fixed in IaC | Five findings, CIS mapping, logging evidence |
| Toolkit | 20-30 hours | Two tools, tests, README | Five tools, CI, design notes per tool |

**Evidence rules:**

- Date every artifact and state the environment (OS build, tool version, network mode).
- Keep raw output next to your summary. A screenshot without the command that produced it is a claim, not evidence.
- Redact secrets, tokens, personal data, and real customer information before publishing.
- Never publish live malware, real credentials, or a public link to an unpatched system.
- Write down what you tried that did not work. The dead ends show how you think.
- Make the project reproducible: a README, a setup script, and the exact commands.

**A four-week rhythm:**

| Week | Focus | Output |
| --- | --- | --- |
| 1 | Scope, environment, rules | One-page plan, working lab, success criteria |
| 2 | Build and collect | Raw data, logs, captures, notes |
| 3 | Analyze and write | Findings, detections, report draft |
| 4 | Review and publish | Redacted artifact, README, five-minute talk |

If you miss week 2, cut scope rather than skipping the write-up. An unfinished project with a clear report beats a finished project with no evidence.

---

<a id="presenting-a-capstone"></a>

## Presenting a capstone

You will be asked about this project in an interview. Prepare a five-minute version.

1. **Problem (30 seconds):** what question you set out to answer, and why it matters.
2. **Environment (30 seconds):** what you built, what was in scope, what was deliberately excluded.
3. **What you did (2 minutes):** the decisions, not every command. Name one trade-off you made.
4. **Evidence (1 minute):** the artifact, the result, and how someone else could check it.
5. **What you would change (1 minute):** the limitation you found and the next step.

Prepare for three follow-up questions: *What would you do with more time? What did you get wrong? How would this change in a real environment with a budget and a change process?*

**Common failure modes:**

| Failure | Fix |
| --- | --- |
| Scope creep | Write the success criteria before you start; cut features, not evidence |
| Screenshot-only evidence | Save the command, the raw output, and the date |
| No redaction | Review every artifact for secrets and personal data before publishing |
| Report with no decisions | Add a short "why I chose this" paragraph per major step |
| No retest | Retest at least one finding and record the result |

---

## Capstone comparison

| Capstone | Chapters | Primary artifact | Interview story |
| --- | --- | --- | --- |
| Home SOC | 02, 03, 07 | Detections + IR report | "I built detection for…" |
| Web pentest | 06, 09 | Pentest report | "I found and proved…" |
| Malware analysis | 06, 07 | YARA/Sigma + report | "I analyzed and detected…" |
| Cloud audit | 08, 09 | Terraform + audit report | "I fixed IAM and exposure…" |
| Toolkit | 09 | Git repo with CI | "I automated…" |

---

## Final checklist

- [ ] One capstone completed end-to-end.
- [ ] One artifact published publicly (with sensitive data removed).
- [ ] Three STAR stories written from lab notes.
- [ ] [Skill matrix](./10-specializations-and-career.md) re-rated.
- [ ] A README lets someone else reproduce the setup and the result.
- [ ] Every artifact is dated, scoped, and redacted.
- [ ] A five-minute talk is prepared and rehearsed once.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [NIST SP 800-115, technical security testing guide](https://csrc.nist.gov/pubs/sp/800/115/final)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [MITRE ATT&CK](https://attack.mitre.org)

---

**Previous:** [10 Specializations & Career](./10-specializations-and-career.md) · **Guide home:** [README](../README.md) · **Reference:** [Topic index](./topic-index.md)
