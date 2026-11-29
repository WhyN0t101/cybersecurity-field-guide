# 10 - Specializations & Career

[Previous: 09 Programming for Security](./09-programming-for-security.md) · [Guide home](../README.md) · [Next: 11 Capstone Projects](./11-capstone-projects.md)

You have now seen the whole map. This chapter turns that map into a job target, a portfolio, and interview readiness.

---

## Why it matters

"Cyber security" is not one job. Hiring teams hire for a lane: SOC analyst, penetration tester, cloud security engineer, AppSec engineer, incident responder, GRC analyst. Your preparation should look like that lane.

---

<a id="role-tracks"></a>

## 1. Choose a specialization

| Role | Day-to-day | Core chapters | First cert | Portfolio proof |
| --- | --- | --- | --- | --- |
| SOC Analyst | Alerts, triage, escalation, reports | [05](./05-security-foundations.md), [07](./07-defensive-security.md) | Security+; then BTL1, PSAA or CDSA for practical proof (see [04](./04-certifications-and-deliberate-practice.md#practical-blue-team-certifications-soc-and-detection)) | Home SOC dashboard + IR report |
| Incident Responder | Scoping, containment, forensics | [03](./03-networking-knowledge.md), [07](./07-defensive-security.md) | Security+, GCFA later | Tabletop + memory/disk report |
| Penetration Tester | Scoped assessments, exploitation, reporting | [06](./06-offensive-security.md), [09](./09-programming-for-security.md) | OSCP (later), Security+ | Pentest report + 10 writeups |
| Application Security Engineer | Code review, SAST/DAST, threat modeling | [09](./09-programming-for-security.md), [06](./06-offensive-security.md) | GWAPT later | Secure code review + pipeline |
| Cloud Security Engineer | IAM, misconfiguration, logging, IaC | [08](./08-cloud-security.md), [09](./09-programming-for-security.md) | AWS Security Specialty later | Cloud audit report + IaC scans |
| Malware Analyst / Forensics | Static/dynamic analysis, RE, evidence | [07](./07-defensive-security.md), [06](./06-offensive-security.md) | GCFA/GREM later | Malware analysis report + YARA rules |
| GRC / Risk / Audit | Policies, controls, evidence, audits | [05](./05-security-foundations.md) | Security+, CISA later | Risk register + control mapping |

**Not sure?** Start with SOC or general security analyst. It gives the broadest view and the most entry-level openings, and you can specialize after 12-18 months.

---

<a id="skill-matrix"></a>

## 2. Self-assessment matrix

Rate each 0-3 (0 = never heard of it, 1 = can define, 2 = have done a lab, 3 = can teach it).

| Skill | Why it matters |
| --- | --- |
| TCP/IP and subnetting | Every incident and every rule depends on it |
| Linux CLI | Most tools and targets are Linux |
| Windows administration | Most corporate endpoints are Windows |
| Logs and SIEM | Detection and forensics |
| Web vulnerabilities (OWASP) | Most apps are web apps |
| IAM and least privilege | Identity is the modern perimeter |
| Scripting (Python + Bash/PowerShell) | Automation multiplier |
| Cloud fundamentals | Where new systems live |
| Risk and compliance | How security gets funded and measured |
| Communication | How findings become changes |

Re-rate monthly. Targets for a first role: mostly 2s, with 3s in your chosen lane.

---

<a id="resume"></a>

## 3. Resume and portfolio

A security resume should lead with **evidence**.

**Structure:**

1. Summary: "Security analyst with a home SOC, 15 CTF writeups, and experience in log analysis and incident response."
2. Skills: grouped by domain (Networking, Systems, Offensive, Defensive, Cloud, Scripting).
3. Projects: 3-5 with links and one-line outcomes.
4. Experience (any IT/helpdesk counts - frame it in security terms).
5. Certifications (only what you have, with dates).
6. Education/training.

**Project bullet formula:** *Verb + what + how + result*, e.g. "Built a Wazuh home lab ingesting 3 hosts; wrote 8 detections for SSH/RDP brute force and reduced noise by filtering known scanners."

**Portfolio repo layout:**

```text
portfolio/
  README.md              # index with links
  writeups/              # CTF and lab writeups
  reports/               # pentest, IR, cloud audit reports
  tools/                 # scripts from chapter 09
  detections/            # Sigma/YARA rules
  notes/                 # chapter notes
```

Every artifact should have a date, an environment section, and what you learned. See [11 - Capstone Projects](./11-capstone-projects.md).

---

<a id="interview-questions"></a>

## 4. Interview question bank

### Technical - foundations

1. Explain the CIA triad with an example of a trade-off between two properties.
2. Walk through what happens from typing a URL to seeing the page (DNS → TCP → TLS → HTTP).
3. What is the difference between authentication and authorization? Give an example of broken authorization.
4. Explain a TCP three-way handshake. How is UDP different?
5. Subnet `192.168.1.0/24` into four equal networks.
6. What does ARP do, and why is it insecure?
7. How does TLS authenticate a server? What can go wrong with certificates?
8. Why do we salt password hashes? Why use Argon2id over SHA-256?
9. What is the difference between IDS and IPS? NIDS and HIDS?
10. What is the shared responsibility model in cloud?

### Technical - offensive

1. Explain SQL injection from discovery to data extraction. What is the fix?
2. Reflected vs stored vs DOM XSS - give an example of each.
3. CSRF vs SSRF: how do the defenses differ?
4. What is IDOR/BOLA and how do you test for it safely?
5. Walk through a Linux privilege escalation methodology.
6. What is pass-the-hash and how would you detect it?
7. What is a zero-day? How does it differ from an unpatched known CVE?
8. What belongs in a rules-of-engagement document?

### Technical - defensive

1. Which Windows Event IDs would you alert on for suspicious logons?
2. How would you detect Kerberoasting in a SIEM?
3. Write a Sigma-style rule for LSASS access.
4. What is the IR lifecycle? What do you do first when a host is compromised?
5. True/false positives and negatives - how do they affect alert tuning?
6. Explain the 3-2-1 backup rule and why immutability matters.
7. What artifacts would you examine for Windows execution evidence?
8. How do you prioritize vulnerabilities: CVSS, EPSS, asset criticality?

### Scenario questions

1. "Users report the internet is slow and one PC is sending unusual traffic. Walk me through your first hour."
2. "You find a public S3 bucket belonging to your company. What do you do?"
3. "A phishing email reached 200 people and 3 clicked. Scope and respond."
4. "An exec asks you to disable MFA for one login. How do you handle it?"
5. "You are on a pentest and find a critical vulnerability in production. What now?"

**Answer structure:** state assumptions → list steps in order → explain *why* each step → mention what you would document → state what you would do differently next time.

**What a strong answer contains, per scenario:**

| Scenario | Strong answer covers | Weak answer does |
| --- | --- | --- |
| Slow internet, unusual PC traffic | Isolate the host from the network or move it to a quarantine VLAN; capture its connections and processes before reboot; check DNS and proxy logs for C2; preserve memory; escalate per runbook | Reboots the PC or wipes it immediately |
| Public S3 bucket | Confirm the bucket and its contents; check access logs for reads by unknown principals; block public access; assess whether data was exposed and whether notification duties apply; fix the IaC or policy that allowed it | Deletes the bucket without preserving evidence |
| Phishing to 200 people, 3 clicks | Pull the message from mailboxes; block sender and URL; reset the 3 credentials and revoke sessions; check sign-in logs for those accounts; search for further logins; brief users; review mail gateway rules | Only tells the 3 people to change passwords |
| Exec wants MFA disabled | Refuse to disable it on request alone; route through the change process with a documented risk acceptance and an owner; offer a time-boxed alternative such as a hardware key | Complies because the requester is senior |
| Critical vulnerability on a production pentest | Stop and notify the client contact named in the rules of engagement; document the finding with evidence; do not pivot further without approval; agree a remediation path | Keeps exploiting to prove impact |

### Behavioral

- Tell me about a time you broke something and how you fixed it.
- How do you explain a technical risk to a non-technical stakeholder?
- How do you keep up with new vulnerabilities?
- Describe a disagreement with a developer about a security finding.

Use your lab notes from [00](./00-how-to-use-this-guide.md#note-template) as STAR stories (Situation, Task, Action, Result).

---

<a id="job-search-plan"></a>

## 5. A practical 30-day job search plan

| Week | Actions |
| --- | --- |
| 1 | Finalize portfolio and resume; pick 3 target role titles; set up LinkedIn; rewrite 5 lab notes as articles |
| 2 | Apply to 20 roles/week; do 5 technical interviews/week (even practice ones); join 2 communities |
| 3 | Double down on the most common gap in feedback; add one capstone polish; ask for referrals |
| 4 | Reapply to best-fit roles; do mock interviews; negotiate using evidence (portfolio + certs) |

Keep a spreadsheet: company, role, date applied, contact, status, feedback, follow-up date.

---

## Common mistakes

- Applying to "cybersecurity" as if it were one role.
- Listing tools without projects that used them.
- Memorizing interview answers instead of being able to reason through scenarios.
- Ignoring soft skills - communication is a large part of the job.
- Never asking for feedback after a rejection.

---

## Checklist

This chapter is a career layer rather than a topic block. Your completion check:

- [ ] Picked a target role and lane.
- [ ] Scored yourself on the skill matrix and set monthly targets.
- [ ] Built a portfolio repo with at least 5 artifacts.
- [ ] Can answer 10 technical and 3 scenario questions without notes.
- [ ] Have a 30-day application plan.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [ISC2 Code of Ethics](https://www.isc2.org/Ethics)
- [CompTIA certifications](https://www.comptia.org/certifications)

---

---

**Previous:** [09 Programming for Security](./09-programming-for-security.md) · **Next:** [11 - Capstone Projects](./11-capstone-projects.md)
