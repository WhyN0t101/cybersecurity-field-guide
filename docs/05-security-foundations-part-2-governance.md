# 05 Security Foundations - Part 2 of 4: Governance and operations

[05 Security Foundations hub](./05-security-foundations.md) · **Part 2 of 4: Governance and operations** · [Part 3](./05-security-foundations-part-3-cryptography.md)

> Covers sections 6-11: risk, backups, teams, frameworks, standards, detection metrics.

## Learning outcomes

By the end of this part you should be able to:

- Describe a risk register and the difference between inherent and residual risk.
- Explain the 3-2-1 backup rule and the difference between RPO and RTO.
- Map a control to a framework without treating the map as proof of compliance.
- Compute and interpret true and false positive and negative rates.

---

<a id="risk-and-compliance"></a>

## 6. Risk, compliance, and auditors

**Risk = likelihood × impact.** More precisely: a threat exploits a vulnerability to cause harm to an asset.

| Term | Meaning |
| --- | --- |
| Asset | Anything with value: data, system, reputation |
| Threat | Potential cause of harm (actor, malware, storm) |
| Vulnerability | Weakness that a threat can exploit |
| Control / safeguard | Measure that reduces likelihood or impact |
| Residual risk | What remains after controls |

Each component gives a different lever: remove the asset, reduce the vulnerability (patch), reduce the opportunity (segmentation, MFA), or reduce the impact (backups, insurance). "Risk is high" without naming the component is not an analysis. Risk is also not an **issue**: an issue exists now, a risk is a possible future loss.

### Qualitative vs quantitative

**Qualitative** uses bands - High/Medium/Low in a 5x5 matrix. Fast, honest about being judgment, and useless for deciding whether to spend $10,000 or $1,000,000. **Quantitative** converts to money:

- **Asset value (AV)** - replacement, lost revenue, and response cost.
- **Exposure factor (EF)** - fraction of the asset lost in one incident.
- **Single loss expectancy (SLE)** = AV × EF.
- **Annualized rate of occurrence (ARO)** - expected incidents per year.
- **Annualized loss expectancy (ALE)** = SLE × ARO.

Worked example. A customer database is worth $200,000 including rebuild, lost sales, and response. A breach destroys about 40%:

```text
SLE = $200,000 × 0.40 = $80,000
ARO = 0.5   (once every two years)
ALE = $80,000 × 0.5  = $40,000 per year
```

A control costing $12,000 per year reduces the exposure factor to 0.10:

```text
SLE after control = $200,000 × 0.10 = $20,000
ALE after control = $20,000 × 0.5  = $10,000
Annual saving      = $40,000 - $10,000 = $30,000
Net benefit        = $30,000 - $12,000 = $18,000 per year
```

That is a defensible business case, and still an estimate: the ARO came from judgment, the EF from a workshop, and reputation damage is not on the invoice. **Gotcha:** multiplying two guesses produces a confident-looking number. Present the range.

### Risk appetite and tolerance

**Risk appetite** is how much risk the organization will take to pursue its goals - a board-level statement, expressed in categories and limits. **Risk tolerance** is acceptable variation around a specific metric: "patches within 14 days; up to 5% overdue before escalation." These are management's decisions, not the security team's preferences. The **risk owner** - who owns the asset and the budget - accepts the risk; security advises and records.

### Treatment options

| Option | What it means | Example |
| --- | --- | --- |
| **Mitigate** | Reduce likelihood or impact | MFA, patching, segmentation |
| **Transfer** | Move the financial consequence | Cyber insurance, contractual liability |
| **Avoid** | Stop the activity | Do not store card data; use a payment provider |
| **Accept** | Document it, with owner and review date | Legacy system isolated until retirement |

Transfer does not remove the risk, it moves the bill. Insurance will not restore your reputation. In practice there is a fifth option - **detect and respond** - for risks you cannot prevent but can catch quickly.

### The risk register

**Risk register example:**

| Risk | Likelihood | Impact | Control | Owner | Residual |
| --- | --- | --- | --- | --- | --- |
| Phished admin account | High | Critical | FIDO2 MFA, admin workstation, alerting | IT lead | Medium |
| Unpatched internet-facing server | Medium | High | 14-day patch SLA, scanning | Ops | Low |
| Backup fails silently | Medium | Critical | Restore test monthly, alerts | Infra | Medium |

Each row is an argument: likelihood and impact justify the control, and the residual column records what the control still does not fix. Two examples: MFA with FIDO2 removes the phishable secret but not help-desk social engineering; a monthly restore test leaves up to a month unverified.

A real register also carries an ID, date raised, treatment decision, review date, and evidence link. It is used, not filed: weekly operations review, quarterly board summary, auditor sampling, backlog prioritization. A risk with no owner has no treatment.

**Auditors** independently check whether controls exist and operate effectively. They sample evidence: policies, logs, tickets, configs, training records. They test the *claim*, not the technology - an access review with 40 names and no reviewer signature is a finding even if the access is fine. Compliance is not security: you can be compliant and breached, or secure and non-compliant. Never fabricate evidence; the finding is cheaper than the fraud.

---

### Third-party and vendor risk

Your risk includes what your suppliers hold and run for you. Inventory every vendor that touches data or identity, then classify each by the data and access it has. Ask for evidence and check its dates and scope: a SOC 2 Type II report covers the scope and period it names, not how you configured the product. Put these in the contract: breach-notification window, right to audit, subprocessor list, and data return or deletion at exit. Re-assess when the vendor changes its product or its own subprocessors.

---

<a id="backups-and-resiliency"></a>

## 7. Backups and resiliency

The **3-2-1 rule**: 3 copies, 2 different media, 1 offsite/offline. The modern form is **3-2-1-1-0**:

- **3** copies - the original plus two backups.
- **2** different media, so one failure mode does not take both.
- **1** copy offsite, so a fire or regional outage is survivable.
- **1** copy offline or immutable, so ransomware cannot encrypt or delete it.
- **0** errors - verified restores, not assumed ones.

A backup that has never been restored is a hypothesis.

### RPO and RTO

- **Recovery point objective (RPO)** - how much data you can lose, in time. It sets backup frequency.
- **Recovery time objective (RTO)** - how long the service can be down. It sets recovery architecture.

An order system has an RPO of 15 minutes and an RTO of 4 hours:

```text
Backups run hourly          -> worst-case loss 60 min  -> RPO violated
Full restore of 8 TB: 6 h   -> downtime 6 h            -> RTO violated
```

The fix is not "try harder." For the RPO, ship transaction logs or use continuous archiving so the loss window is under 15 minutes. For the RTO, restore at the volume level or keep a warm standby. RPO and RTO are requirements that drive design; they are not descriptions of what the current tool happens to do.

### Snapshot vs backup vs replication

| Mechanism | What it is | Survives | Does not survive |
| --- | --- | --- | --- |
| **Snapshot** | Pointer to blocks at a point in time, same storage | A bad change, a deleted file | Array loss, credential theft, ransomware with admin rights |
| **Backup** | Independent copy on separate media or account | Deletion, encryption, media loss | A compromised backup plane without immutability |
| **Replication** | Continuous copy to another location | Site outage, hardware failure | Deletion and encryption, which replicate in seconds |

Replication is an availability control, not an integrity control: if ransomware encrypts the primary, replication faithfully copies the ciphertext. A snapshot is a rollback convenience, usually on the same array, deleted with the same hypervisor credentials. **Replication is not a backup, and a snapshot is not a backup.**

### How ransomware attacks backups

1. **Reconnaissance.** Find the backup server, console, and credentials in scripts and config files.
2. **Credential access.** Dump credentials or find the service account with backup rights - often the same account used everywhere.
3. **Destroy recovery.** Delete volume shadow copies, wipe the backup catalog, encrypt the backup server, delete snapshots, target any repository that is not immutable.
4. **Encrypt production.** Only now does the demand arrive, because there is no restore path.
5. **Exfiltrate and threaten.** Leak the data if payment does not come.

Defenses follow the attack: **immutable or object-locked retention** so a delete request fails even for an administrator; a **separate identity plane** so backup admin is not domain admin; **MFA on the backup console**; an **offline copy** connected only during the backup window; **alerting on mass deletion** and job failures; **restore tests** that prove the copy is usable.

Also cover what the mnemonic misses: **encryption and access control** (a backup is a copy of everything sensitive), **retention and delete protection** (insider and accidental deletion), and a **documented recovery order** (which service first, and what it depends on).

Resiliency is broader than backup: redundancy, failover, rate limiting, graceful degradation, capacity headroom, and an incident plan. Test dependencies too - if the identity provider is down, can anyone log in? That is what a break-glass account is for.

---

<a id="teams"></a>

## 8. Blue / Red / Purple teams

| Team | Goal | Typical work |
| --- | --- | --- |
| **Blue** | Defend and detect | Monitoring, hardening, IR, forensics |
| **Red** | Emulate adversary | Pentesting, adversary simulation, exploitation |
| **Purple** | Improve both via feedback | Joint exercises, detection engineering, gap closure |

Also: **White team** (exercise control/refereeing), **Green team** (sometimes vulnerability management or cloud security).

### How the teams interact in an engagement

1. **Scope and rules of engagement.** The white team writes what is in scope, what is forbidden (production data, denial of service, social engineering of named staff), the emergency stop contact, and the legal authorization. Red work without written authorization is a crime, not a test.
2. **Threat-informed planning.** Red picks techniques from intelligence about the organization's sector, not a generic checklist.
3. **Execution.** Red attempts the techniques; blue works normally and is not told the playbook, or you are testing the answer key.
4. **Detection review.** Purple puts the red action log and the blue alert log on one timeline. For each technique: did it fire, when, what did the analyst see, what would have caught it earlier?
5. **Fix.** Detection rules, log sources, hardening tickets, runbook updates, each with an owner.

Purple teaming produces artifacts, not a scoreboard: a **detection backlog** (technique, current coverage, proposed rule, data source, owner), an **ATT&CK coverage delta**, **measured time-to-detect** per technique, **hardening tickets** for what no detection can fix, and **updated runbooks**.

The point of purple teaming is not "red wins"; it is "did blue detect it, how fast, and what did we change?"

---

<a id="frameworks"></a>

## 9. Understand frameworks

| Framework | What it models | Use it for |
| --- | --- | --- |
| **Cyber Kill Chain** (Lockheed Martin) | Recon → Weaponize → Deliver → Exploit → Install → C2 → Actions | Thinking about where to break the chain |
| **MITRE ATT&CK** | Tactics & techniques used by adversaries | Mapping detections and gaps |
| **Diamond Model** | Adversary, infrastructure, capability, victim | Threat intel analysis and pivoting |
| **Unified Kill Chain** | Combines kill chain + ATT&CK | More granular adversary tracking |

The **Cyber Kill Chain** is seven linear stages. Its value is the question "where can I break this?" - block delivery at the mail gateway, break installation with application control, break command-and-control with egress filtering. Its weakness is linearity: an attacker using stolen credentials and cloud APIs never weaponizes or delivers a file, so stages 2 and 3 are empty.

**ATT&CK** is a knowledge base, not a process. It organizes behavior into **tactics** (the goal) and **techniques** (the method), with sub-techniques, real procedures, detections, mitigations, and tracked groups and software. Enterprise ATT&CK has 15 tactics as of v19 (April 2026), which split Defense Evasion into Stealth and Defense Impairment; v20 (October 2026) keeps the 15 tactics. Check [attack.mitre.org](https://attack.mitre.org/resources/updates/) for the current version. The list runs from Reconnaissance and Resource Development through Initial Access, Execution, Persistence, Privilege Escalation, Stealth, Defense Impairment, Credential Access, Discovery, Lateral Movement, Collection, Command and Control, Exfiltration, and Impact. Check attack.mitre.org for the current version before citing numbers. Use it to ask coverage questions: "which tactics have zero detections?"

The **Diamond Model** has four vertices - adversary, capability, infrastructure, victim - plus confidence and metadata. Its value is pivoting: from a sample to the infrastructure it called home to the actor behind it.

The **Unified Kill Chain** keeps the progression but expands to 18 phases grouped into "in," "through," and "out," giving ATT&CK-level granularity without losing narrative order.

### Walking one technique: T1110 Brute Force

- **Tactic:** Credential Access - the goal is usable credentials.
- **Technique:** T1110 (MITRE ATT&CK technique: Brute Force) Brute Force, with sub-techniques `.001` Password Guessing, `.003` Password Spraying (one password across many accounts, under lockout thresholds), `.004` Credential Stuffing (breached pairs replayed at scale).
- **Procedure:** a low-and-slow spray against the VPN portal from rotating addresses, one attempt per account per hour.
- **Data sources:** IdP sign-in logs, VPN authentication logs, Windows 4625 (failed logon) and 4624 (successful logon).
- **Detection logic:** many failures across many accounts from few or rotating sources, then a success; or a success from a new ASN (Autonomous System Number) right after a failure burst. Per-account thresholds miss spraying - that is the point of the technique, so you need a per-source and per-tenant view.
- **Mitigation:** MFA, password blocklists, smart lockout, contextual sign-in rules.
- **Output:** a Sigma-style rule with a tuning period, covered in [07](./07-defensive-security-part-2-logs-siem-and-detection.md).

That walk - tactic, technique, procedure, data source, logic, mitigation - is the whole skill. The IDs are shared vocabulary.

---

<a id="standards"></a>

## 10. Understand common standards

Four different things get called "a standard":

- A **standard** is a set of agreed requirements or specifications: ISO/IEC 27001, RFC 8446 (TLS 1.3), PCI DSS.
- A **framework** organizes work and communication: NIST CSF.
- A **control catalogue** is a list of controls to select from: ISO/IEC 27001 Annex A, NIST SP 800-53, CIS Controls.
- A **certification** is third-party attestation that an organization meets a standard, at a point in time, within a scope.

| Standard | Body | What it is |
| --- | --- | --- |
| **ISO/IEC 27001** | ISO | Requirements for an Information Security Management System (ISMS) |
| **ISO/IEC 27002** | ISO | Implementation guidance / control catalogue |
| **NIST CSF** | NIST | Framework: Govern, Identify, Protect, Detect, Respond, Recover (2.0) |
| **NIST RMF** | NIST | Risk Management Framework for systems (categorize → authorize) |
| **NIST SP 800-53** | NIST | Detailed control catalogue |
| **CIS Controls** | CIS | Prioritized, practical controls (v8) |
| **CIS Benchmarks** | CIS | Hardening settings per product |

Structure notes: **NIST CSF 2.0** added Govern to the five functions of 1.1 and is outcomes-based and technology-neutral. **NIST RMF** (SP 800-37 Rev. 2) has seven steps: Prepare, Categorize, Select, Implement, Assess, Authorize, Monitor. **CIS Controls v8** has 18 controls in implementation groups IG1 (CIS Controls Implementation Group 1), IG2 (CIS Controls Implementation Group 2), IG3 (CIS Controls Implementation Group 3), so a small organization can start at IG1. **CIS Benchmarks** are per-product configuration baselines - the "what setting" layer beneath the controls.

### How ISO/IEC 27001 certification actually works

27001 does not certify a product or a firewall. It certifies that you run a management system that identifies risk and treats it consistently.

1. **Define the scope** - business units, locations, systems. The certificate states it, and it is the first thing to read.
2. **Build the ISMS.** Clauses 4-10 cover context, leadership, planning, support, operation, performance evaluation, and improvement. In practice: a risk assessment method, a treatment plan, policies, roles, training, internal audit, management review.
3. **Select controls from Annex A.** ISO/IEC 27001:2022 Annex A has 93 controls in four themes - organizational, people, physical, technological. The **Statement of Applicability** lists every control, whether it applies, and why. Excluding a control is allowed; excluding it without a reason is a finding.
4. **Operate and collect evidence** - tickets, logs, access reviews, training records, incident reports. The audit tests whether the system runs, not whether documents exist.
5. **Stage 1 audit** - documentation and readiness: is the ISMS complete enough to audit?
6. **Stage 2 audit** - evidence that controls operate. Findings are major or minor nonconformities, which must be closed.
7. **Certification and surveillance** - a three-year cycle with surveillance audits, typically annual, and recertification at the end.

**Gotcha:** certification is a snapshot of a management system, not a guarantee against breach, and it does not mean the auditor tested your code. Read the scope statement and the Statement of Applicability before you trust the logo.

**Practical exercise:** take one control (e.g. "MFA for all privileged access") and map it to NIST CSF, CIS Controls v8, ISO 27001 Annex A, and a concrete technical implementation. That single exercise teaches more than memorizing acronyms.

---

<a id="metrics"></a>

### Privacy and breach notification

*Concept only: no lab. Read it once, then apply it in your own lab or project.*

Security controls and privacy law overlap but are not the same. Personal data needs a lawful basis, a stated purpose, and a retention limit. Three rules change the security work:

- **Minimise.** Collect and keep only what you need. Logs with personal data are personal data; set a retention period for them.
- **Know the clock.** Under GDPR, a personal-data breach must be reported to the supervisory authority within 72 hours of becoming aware of it, where feasible, and to affected people when the risk is high. US state laws and HIPAA set their own timelines. Your incident plan must name who decides and who calls the regulator.
- **Record the decision.** Write down what happened, what data was involved, the risk assessment, and why you did or did not notify. Regulators ask for this record first.

Check the current text of each law for your jurisdiction; this section explains the shape, not the legal advice.

## 11. Detection quality metrics

| | Actual positive | Actual negative |
| --- | --- | --- |
| **Alert says positive** | True Positive (TP) | False Positive (FP) |
| **Alert says negative** | False Negative (FN) | True Negative (TN) |

- **Precision** = TP / (TP + FP) - "when the alert fires, how often is it real?"
- **Recall** = TP / (TP + FN) - "of all real incidents, how many did we catch?"
- High FP → alert fatigue; high FN → undetected breaches. Tuning is a balancing act.

### Worked example

A SOC gets 100 alerts in a day. Eight are real malicious activity; 92 are benign events that alerted. Ten real incidents happened: the detector caught 8 and missed 2.

```text
TP = 8    FP = 92    FN = 2
Precision = 8 / (8 + 92)  = 8 / 100 = 0.08  -> 8%
Recall    = 8 / (8 + 2)   = 8 / 10  = 0.80  -> 80%
```

Eighty percent recall sounds respectable. Eight percent precision means 92 of every 100 alerts waste an analyst's time - and an analyst who dismisses 92 alerts a day will eventually dismiss the ninth. That is alert fatigue, and it is a security failure, not a morale problem.

### The base-rate fallacy

The ratio above is optimistic. Take 100,000 authentication events, 10 of them malicious. The detector catches 99% of malicious events with a 1% false positive rate:

```text
TP = 10 × 0.99        ≈ 10
FP = 99,990 × 0.01    ≈ 1,000
Precision = 10 / 1,010 ≈ 1%
```

A detector that is "99% accurate" is wrong about 99% of the time it fires. False positives scale with the enormous benign population, so a small error rate produces a flood. This is why a rule that looks great in a lab is unusable in production, and why prevention is often worth more than another detection.

Responses: aggregate related alerts into one incident, add context before paging a human, tune on real traffic, measure precision per rule rather than globally. Track **MTTD (Mean Time to Detect)** and **MTTR** separately - they measure speed, while precision and recall measure accuracy.

**Gotcha:** you can reach 100% precision by alerting on one known-bad hash. Your recall is then approximately zero. Metrics are read as a pair.
