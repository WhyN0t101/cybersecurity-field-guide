# 06 - Offensive Security

[Previous: 05 Security Foundations](./05-security-foundations.md) · [Guide home](../README.md) · [Next: 07 Defensive Security](./07-defensive-security.md)

> Topics: **Common Distros for hacking**, **Attack Types and Differences**, **Common Attacks**, **Web Based Attacks and OWASP Top 10**, and the offensive half of **Security Skills and Knowledge**

Offensive security is the discipline of thinking like an adversary **inside a legal, scoped engagement**. The goal is not "hacking" as spectacle; it is finding and proving risk before someone else does.

---

## Why it matters

You cannot defend what you cannot imagine. Understanding how an attack works at the packet, process, and application level makes your detections, hardening, and code reviews far sharper. This chapter is written for authorized labs and engagements only.

---

## Parts

This chapter is split into 2 parts. Read them in order. The hands-on labs, common mistakes and checklist stay on this page.

| Part | Covers | Sections |
| --- | --- | --- |
| [Part 1 - Attacks and web](./06-offensive-security-part-1-attacks-and-web.md) | sections 1-6: rules of engagement, tools, threat classification, attack types, web and API attacks | |
| [Part 2 - Exploitation, malware and AI](./06-offensive-security-part-2-exploitation-malware-and-ai.md) | sections 7-13: frameworks, privilege escalation, malware, reverse engineering, LOLBAS, AI, Active Directory | |

---

## Hands-on labs

All labs below are on **your own lab VMs** from [Appendix A](./appendix-a-lab-setup.md).

<a id="lab-61-nmap-and-service-enumeration"></a>

### Lab 6.1 - Nmap and service enumeration

*Status: untested. Steps are written from the docs and have not been run.*

```bash
nmap -sS -sV -O 192.168.56.0/24
nmap -sV --script safe 192.168.56.20
nmap -p 1-1000 -T3 192.168.56.20
```

Record open ports, versions, OS guess, and one possible CVE to research.

<a id="lab-62-web-attacks-in-dvwa--owasp-juice-shop"></a>

### Lab 6.2 - Web attacks in DVWA / OWASP Juice Shop

*Status: untested. Steps are written from the docs and have not been run.*

1. Deploy DVWA (Damn Vulnerable Web Application) or Juice Shop in the lab.
2. Set security to low. Demonstrate:
   - SQLi that bypasses login,
   - reflected or stored XSS,
   - CSRF,
   - IDOR on an object ID.
3. For each: capture the request in Burp/ZAP, explain root cause, and write the secure fix.

<a id="lab-63-exploitation-with-metasploit"></a>

### Lab 6.3 - Exploitation with Metasploit

*Status: untested. Steps are written from the docs and have not been run.*

1. Start a deliberately vulnerable VM (Metasploitable 3 or VulnHub image).
2. Use `search`, `use`, `set RHOSTS`, `exploit` with a documented module.
3. Once you have a shell, run `sysinfo`, `getuid`, and enumerate users.
4. Restore from snapshot and write the report.

### Lab 6.4 - Privilege escalation practice

*Status: untested. Steps are written from the docs and have not been run.*

On a Linux lab VM: create a world-writable cron script or a misconfigured SUID binary, then find and exploit it with LinPEAS-style enumeration. Explain how to detect the same behavior in logs.

### Lab 6.5 - Report writing

*Status: untested. Steps are written from the docs and have not been run.*

Write a 2-3 page pentest report for one lab: executive summary, scope, methodology, findings with severity (CVSS), evidence, remediation, and retest result. This artifact feeds [11 - Capstone Projects](./11-capstone-projects.md).

---

### Lab 6.5 - Active Directory enumeration and one fix (own lab only)

*Status: untested. Steps are written from the docs and have not been run.*

Requirements: a Windows Server VM set up as a domain controller, one Windows client joined to the domain, and a test user with an unnecessary group membership. All on your host-only network, from [Appendix A](./appendix-a-lab-setup.md).

1. Snapshot both VMs.
2. From the client, collect domain data with a read-only collector (for example SharpHound from BloodHound) and load it into BloodHound.
3. Find the shortest path from your test user to Domain Admins. Write it down.
4. Remove one link in that path (the group membership or the excess permission), collect again, and confirm the path is gone.
5. Write the detection: which event IDs show the group change, and which show a new admin logon.

**What good looks like:** you can explain why the path existed, which single change removed it, and what an alert for the same change would look like.

## Common mistakes

- Skipping scope and authorization.
- Running destructive modules on shared machines.
- Treating `nmap -A` as "the scan" instead of learning what each probe does.
- Memorizing payloads without understanding the underlying flaw.
- Never writing the report - the report is the deliverable employers read.
- Ignoring the defensive view; see [07](./07-defensive-security.md) immediately after this chapter.

---

## Checklist

**Tools & methodology**

- [ ] Kali Linux
- [ ] ParrotOS
- [ ] Understand Common Hacking Tools
- [ ] Understand Common Exploit Frameworks
- [ ] Penetration Testing Rules of Engagement
- [ ] Using tools for Unintended Purposes: LOLBAS, GTFOBins, WADComs

**Threat & attack taxonomy**

- [ ] Understand Threat Classification: Zero Day, Known vs Unknown, APT
- [ ] Attack Types and Differences: Phishing, Whaling, Vishing, Smishing, Spam vs Spim
- [ ] Social Engineering, Impersonation, Reconnaissance
- [ ] Shoulder Surfing, Tailgating, Dumpster Diving
- [ ] Watering Hole Attack, Drive by Attack, Typo Squatting
- [ ] Brute Force vs Password Spray
- [ ] Common Attacks: DoS vs DDoS, MITM, CSRF, Spoofing, SQL Injection, XSS
- [ ] Evil Twin, VLAN Hopping, Deauth Attack, DNS Poisoning, Replay Attack, Rogue Access Point
- [ ] Buffer Overflow, Memory Leak, Pass the Hash, Directory Traversal
- [ ] Zero day
- [ ] Web Based Attacks and OWASP Top 10
- [ ] Privilege Escalation
- [ ] Learn how Malware works and Types
- [ ] Basics of Reverse Engineering

**Self-test:** [Appendix G](./appendix-g-self-test.md) has questions for this chapter.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [OWASP Top 10:2025](https://owasp.org/Top10/2025/)
- [OWASP API Security Top 10](https://owasp.org/API-Security/)
- [OWASP Top 10 for LLM (Large Language Model) Applications](https://genai.owasp.org/llm-top-10/)
- [MITRE ATLAS (AI threats)](https://atlas.mitre.org)
- [MITRE ATT&CK](https://attack.mitre.org)
- [LOLBAS project](https://lolbas-project.github.io)
- [GTFOBins](https://gtfobins.github.io)
- [BloodHound documentation](https://bloodhound.specterops.io)
- [NIST SP 800-115, technical security testing guide](https://csrc.nist.gov/pubs/sp/800/115/final)

---
