# Appendix F - Lab Ladder

[Guide home](../README.md) · [Previous: Appendix E - Acronyms](./appendix-e-acronyms.md)

Labs in this guide get harder in three levels. Start at level 1 in each track, and move up only when you can finish the level below without the steps.

| Level | What you get | What you do | You are done when |
| --- | --- | --- | --- |
| 1 Guided | Exact commands and expected output | Run the steps, record the output | You can explain each output line |
| 2 Checklist | Goal, constraints, and a checklist | Choose the commands yourself | You finish without the steps and the checklist shows no gaps |
| 3 Scenario | A story with a deadline and a report requirement | Investigate, contain, and write it up | Your report passes the rubric in the matching capstone |

## Tracks

| Track | Level 1 (guided) | Level 2 (checklist) | Level 3 (scenario) |
| --- | --- | --- | --- |
| Networking | [03 Lab 3.1](./03-networking-knowledge.md#lab-31---see-the-layers) layers in Wireshark | Find a service that is reachable only from one subnet, with a written firewall rule | Triage a "the app is slow" ticket from a packet capture and name the layer at fault |
| Web | [06 Lab 6.2](./06-offensive-security.md#lab-62---web-attacks-in-dvwa--owasp-juice-shop) DVWA and Juice Shop | Find one IDOR and one SQL injection in a target app without a walkthrough | Full web assessment with a report: [Capstone 2](./11-capstone-projects.md#capstone-2---web-application-penetration-test) |
| Detection | [07 Lab 7.1](./07-defensive-security.md#lab-71---log-analysis-in-splunk--wazuh) log analysis | Write a Sigma rule for failed logons followed by success, test it on recorded events | Build the rule set and dashboard in [Capstone 1](./11-capstone-projects.md#capstone-1---home-soc) and tune it against a week of benign traffic |
| Malware | [07 Lab 7.4](./07-defensive-security.md#lab-74---disk-image-and-timeline) disk image and timeline | Write a YARA rule from observed strings; test it against a clean corpus | Analyze a sample and produce rules: [Capstone 3](./11-capstone-projects.md#capstone-3---malware-analysis-report) |
| Active Directory | Enumerate a lab domain with BloodHound | Find one path to Domain Admins and remove it | Assess a lab domain end to end and produce a tiering plan |
| Cloud | Read a CloudTrail sample and list the actions of one identity | Reproduce the AWS scenario in chapter 08 in your own account and write the detection | Run one incident response scenario per provider (AWS, Azure, GCP) with timeline and containment |
| AppSec | Run a SAST scanner on a deliberately vulnerable app | Fix a finding and add a regression test that fails before the fix | Add SAST and dependency scanning to a CI pipeline and triage its output |

## Rules for every lab

- Use only lab systems you own, or systems you have written permission to test.
- Snapshot before you start and note the snapshot name in your notes.
- A level is complete when your notes say what you expected, what happened, and why.

---

**Guide home:** [README](../README.md) · **Previous:** [Appendix E](./appendix-e-acronyms.md)
