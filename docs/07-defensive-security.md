# 07 - Defensive Security

[Previous: 06 Offensive Security](./06-offensive-security.md) · [Guide home](../README.md) · [Next: 08 Cloud Security](./08-cloud-security.md)

> Topics: **Basics of IDS and IPS**, **Understanding Hardening Concepts**, **Endpoint Security**, **SIEM/SOAR**, **Incident Response**, **Threat Hunting**, **Forensics**, **Vulnerability Management**, and the defensive half of **Security Skills and Knowledge**

Defensive security is about reducing the chance of compromise, noticing when it happens, and limiting the damage. Most entry-level security jobs are on this side of the line.

---

## Why it matters

The offensive chapter showed you how attacks work. Now you learn to answer:

- What normal looks like on this network?
- Which log would show this behavior?
- How do I contain it without destroying evidence?
- What do I tell management while it is still happening?

Those four questions are the whole discipline. Every tool in this chapter exists to answer one of them, and a defender who cannot answer them is just running software. The hard part is not buying a SIEM; it is knowing what a normal Tuesday looks like on your network, so that Wednesday's anomaly stands out.

A second theme runs through everything here: **you are making trade-offs, not eliminating risk**. Every control costs money, latency, or analyst attention. Every containment action destroys some visibility. Every detection rule that catches more also wakes someone up at 3 a.m. more often. Good defenders can explain the trade-off they chose and why.

---

## Parts

This chapter is split into 4 parts. Read them in order. The hands-on labs, common mistakes and checklist stay on this page.

| Part | Covers |
| --- | --- |
| [Part 1 - Hardening and IDS/IPS](./07-defensive-security-part-1-detection-and-hardening.md) | sections 1-2: IDS and IPS, hardening concepts, email authentication |
| [Part 2 - Logs, SIEM and detection](./07-defensive-security-part-2-logs-siem-and-detection.md) | sections 3-5: logs, SIEM and SOAR, detection engineering |
| [Part 3 - Incident response and intelligence](./07-defensive-security-part-3-incident-response-and-intel.md) | sections 6-9: incident response, tools, triage, threat intel |
| [Part 4 - Hunting, forensics, malware and vulnerabilities](./07-defensive-security-part-4-hunting-forensics-malware.md) | sections 10-14: threat hunting, forensics, malware, vulnerabilities, runbooks |

---

## Hands-on labs

<a id="lab-71-log-analysis-in-splunk--wazuh"></a>

### Lab 7.1 - Log analysis in Splunk / Wazuh

*Status: untested. Steps are written from the docs and have not been run.*

1. Install Splunk Free or Wazuh in the lab.
2. Ingest Linux auth logs and Windows Event logs from your VMs.
3. Write searches for: failed SSH logons, 4625 bursts, new user creation.
4. Build a dashboard with one panel per search.

**Deliverable:** saved searches + screenshot of the dashboard.

**What good looks like:** you can explain what each field in your search means, your searches are time-bounded, and one panel is a *correlation* rather than a single event count.

### Lab 7.2 - Sigma rule test

*Status: untested. Steps are written from the docs and have not been run.*

Take the LSASS rule from [07 part 2](./07-defensive-security-part-2-logs-siem-and-detection.md). Generate a matching event in a lab VM (e.g., a benign tool touching LSASS), confirm the log is produced, then tune the false-positive list. Document the query, the event, and the result.

**What good looks like:** you converted the rule to your backend's query language, and you can say which Sysmon event ID and which field made the difference between firing and not firing.

<a id="lab-73-incident-tabletop"></a>

### Lab 7.3 - Incident tabletop

*Status: untested. Steps are written from the docs and have not been run.*

Scenario: "A user clicked a phishing link; EDR shows a PowerShell child process connecting to an unknown IP."

Walk through all six IR phases. Write: timeline, scope, containment decision, evidence to collect, stakeholder updates, and lessons learned. No tooling needed - the thinking is the deliverable.

**What good looks like:** your containment section states the trade-off you chose and why, and your evidence list names the specific log or artifact for each claim.

<a id="lab-74-disk-image-and-timeline"></a>

### Lab 7.4 - Disk image and timeline

*Status: untested. Steps are written from the docs and have not been run.*

1. Create a small VM, perform actions (create file, delete file, browse a site).
2. Image the disk with `dd` or FTK Imager; hash it.
3. Open the image in Autopsy and find the created/deleted file.
4. Write a one-page forensic report with the hash and chain of custody.

**What good looks like:** the hash of your image matches the hash of the source, your report states UTC times, and you can point to the artifact that proves each action happened.

<a id="lab-75-vulnerability-scan-and-prioritization"></a>

### Lab 7.5 - Vulnerability scan and prioritization

*Status: untested. Steps are written from the docs and have not been run.*

Scan your lab subnet with OpenVAS/Nessus. Take the top 10 findings and rank them using CVSS + exploitability + asset criticality. Write a remediation plan with owners and deadlines.

**What good looks like:** your ranking differs from the scanner's default order, and you can justify each reordering with a business reason rather than a score.

---

## Common mistakes

- Enabling every log and never searching any of them.
- Rebooting a compromised host before capturing memory.
- Treating every alert as critical; no triage framework.
- Blocking IOCs without understanding the TTP behind them.
- Sending customer data to a public sandbox.
- Writing detections with no playbook or owner.
- Deploying application allowlisting straight to enforcement, with no audit phase.
- Suppressing a noisy rule instead of fixing why it is noisy.
- Treating a CVSS 9.8 as an emergency without checking exposure or exploitation.
- Automating containment before the process is defined and tested.

---

## Checklist

- [ ] Basics of IDS and IPS
- [ ] NIDS / NIPS / HIPS / Host Based Firewall
- [ ] Honeypots
- [ ] Understand Hardening Concepts: MAC-based, NAC-based, Port Blocking, Group Policy, Sinkholes, ACLs, Patching, Jump Server, Endpoint Security
- [ ] EAP vs PEAP, WPS, WPA vs WPA2 vs WPA3 vs WEP
- [ ] Understand the following Terms: Antivirus, Antimalware, EDR, DLP, Firewall & Nextgen Firewall, Sandboxing
- [ ] Learn how to find and use these logs: Event Logs, syslogs, netflow, Packet Captures, Firewall Logs
- [ ] Understand the following (SIEM, SOAR)
- [ ] Understand the Incident Response Process: Preparation, Identification, Containment, Eradication, Recovery, Lessons Learned
- [ ] Understand Concept of Runbooks
- [ ] Tools for Incident Response and Discovery: dig, nmap, ping, arp, cat, dd, tail, hping, head, grep, nslookup, tracert, winhex, autopsy, memdump, ipconfig, curl, wireshark, FTK Imager
- [ ] Understand Common Tools: VirusTotal, urlscan, urlvoid, any.run, Joe Sandbox, WHOIS
- [ ] Basics and Concepts of Threat Hunting
- [ ] Understand Basics of Forensics
- [ ] Basics of Threat Intel, OSINT
- [ ] Basics of Vulnerability Management
- [ ] Operating System Hardening (see [02](./02-operating-systems-and-virtualization.md))
- [ ] Learn how Malware works and Types (see [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md))

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- [CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
- [FIRST (Forum of Incident Response and Security Teams) EPSS](https://www.first.org/epss)
- [FIRST (Forum of Incident Response and Security Teams) CVSS](https://www.first.org/cvss/)
- [Sigma rules](https://github.com/SigmaHQ/sigma)
- [Sysmon (Microsoft Learn)](https://learn.microsoft.com/sysinternals/downloads/sysmon)
- [YARA documentation](https://virustotal.github.io/yara/)
- [RFC 7208, SPF](https://www.rfc-editor.org/rfc/rfc7208)
- [RFC 6376, DKIM](https://www.rfc-editor.org/rfc/rfc6376)
- [RFC 7489, DMARC](https://www.rfc-editor.org/rfc/rfc7489)
- [MITRE (MITRE Corporation) ATT&CK](https://attack.mitre.org)

---

