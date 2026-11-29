# Appendix B - Toolkit

[Guide home](../README.md) · [Previous: Appendix A - Lab Setup](./appendix-a-lab-setup.md) · [Next: Appendix C - Glossary](./appendix-c-glossary.md)

A catalogue of the tools referenced in the guide, grouped by job. Learn **one tool per job** before adding another. Links point to the chapter where the tool is used.

---

## 1. Networking and packet analysis

| Tool | Purpose | Where |
| --- | --- | --- |
| Wireshark | GUI protocol analyzer | [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md), [07](./07-defensive-security-part-3-incident-response-and-intel.md) |
| tcpdump | CLI packet capture | [02](./02-operating-systems-and-virtualization.md) |
| `dig` / `nslookup` | DNS queries | [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md) |
| `ping` / `traceroute` | Reachability and path | [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md) |
| `netstat` / `ss` | Connections and listeners | [02](./02-operating-systems-and-virtualization.md) |
| `arp` | IP ↔ MAC mapping | [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md) |
| `curl` | HTTP requests | [02](./02-operating-systems-and-virtualization.md) |
| Nmap | Host discovery and port scanning | [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md), [06](./06-offensive-security.md) |
| ipcalc / subnet calculator | Subnetting verification | [03](./03-networking-knowledge-part-1-models-and-addressing.md) |

---

## 2. Systems and administration

| Tool | Purpose | Where |
| --- | --- | --- |
| PowerShell | Windows automation and enumeration | [09](./09-programming-for-security-part-2-powershell-js-go-c.md) |
| `icacls`, `Get-Acl` | Windows permissions | [02](./02-operating-systems-and-virtualization.md) |
| Event Viewer / `Get-WinEvent` | Windows logs | [07](./07-defensive-security-part-1-detection-and-hardening.md) |
| `systemctl`, `journalctl` | Linux services and logs | [02](./02-operating-systems-and-virtualization.md) |
| `find`, `grep`, `awk`, `sed` | Linux text/file work | [02](./02-operating-systems-and-virtualization.md) |
| `iptables` / `nft` | Linux firewall | [02](./02-operating-systems-and-virtualization.md) |
| VirtualBox / VMware / Proxmox | Virtualization | [02](./02-operating-systems-and-virtualization.md), [Appendix A](./appendix-a-lab-setup.md) |

---

## 3. Offensive security

| Tool | Purpose | Where |
| --- | --- | --- |
| Kali Linux / ParrotOS | Attacker distro | [06](./06-offensive-security-part-1-attacks-and-web.md) |
| Burp Suite / OWASP ZAP | Web proxy and request manipulation | [06](./06-offensive-security.md) |
| Metasploit Framework | Exploitation framework | [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md) |
| searchsploit / ExploitDB | Public exploit lookup | [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md) |
| Hashcat / John the Ripper | Password cracking (lab only) | [06](./06-offensive-security-part-1-attacks-and-web.md) |
| LinPEAS / WinPEAS | Privilege escalation enumeration | [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md) |
| sqlmap | SQL injection automation | [06](./06-offensive-security-part-1-attacks-and-web.md) |
| Feroxbuster / dirsearch | Content discovery | [06](./06-offensive-security-part-1-attacks-and-web.md) |
| pwntools | Exploit development in Python | [09](./09-programming-for-security-part-1-python-and-bash.md) |
| DVWA / Juice Shop / Metasploitable | Vulnerable targets | [Appendix A](./appendix-a-lab-setup.md) |

---

## 4. Defensive security and monitoring

| Tool | Purpose | Where |
| --- | --- | --- |
| Splunk Free / Microsoft Sentinel / Wazuh | SIEM | [07](./07-defensive-security-part-2-logs-siem-and-detection.md) |
| Sigma | Generic detection rule format | [07](./07-defensive-security-part-2-logs-siem-and-detection.md) |
| Sysmon | Detailed Windows telemetry | [07](./07-defensive-security-part-1-detection-and-hardening.md) |
| YARA | Malware pattern matching | [07](./07-defensive-security-part-4-hunting-forensics-malware.md) |
| Snort / Suricata | IDS/IPS | [07](./07-defensive-security-part-1-detection-and-hardening.md) |
| OSSEC / Wazuh agent | HIDS | [07](./07-defensive-security-part-1-detection-and-hardening.md) |
| Autopsy | Disk forensics | [07](./07-defensive-security.md) |
| FTK Imager / `dd` | Forensic imaging | [07](./07-defensive-security-part-3-incident-response-and-intel.md) |
| WinPmem / `memdump` | Memory acquisition | [07](./07-defensive-security-part-3-incident-response-and-intel.md) |
| OpenVAS / Nessus | Vulnerability scanning | [07](./07-defensive-security.md) |
| VirusTotal / urlscan / any.run / Joe Sandbox | Enrichment and sandboxing | [07](./07-defensive-security-part-3-incident-response-and-intel.md) |

---

## 5. Cloud and DevSecOps

| Tool | Purpose | Where |
| --- | --- | --- |
| Terraform | Infrastructure as Code | [08](./08-cloud-security-part-3-storage-iac-and-cloud-native.md) |
| Prowler / ScoutSuite | Cloud configuration auditing | [08](./08-cloud-security.md) |
| checkov / trivy config | IaC security scanning (tfsec is now part of Trivy) | [08](./08-cloud-security-part-3-storage-iac-and-cloud-native.md) |
| CloudGoat | Deliberately vulnerable AWS lab | [08](./08-cloud-security.md) |
| AWS CloudTrail / Azure Activity / GCP Audit Logs | Cloud audit logging | [08](./08-cloud-security.md) |
| GuardDuty / Defender for Cloud / SCC | Cloud threat detection | [08](./08-cloud-security-part-2-serverless-and-deployment.md) |
| Snyk / Dependabot | Dependency scanning | [09](./09-programming-for-security-part-3-secure-coding-habits.md) |

---

## 6. Programming and automation

| Tool | Purpose | Where |
| --- | --- | --- |
| Python + pip/venv | General security automation | [09](./09-programming-for-security-part-1-python-and-bash.md) |
| Bash | Linux glue scripting | [09](./09-programming-for-security-part-1-python-and-bash.md) |
| PowerShell | Windows scripting | [09](./09-programming-for-security-part-2-powershell-js-go-c.md) |
| Go | Static security CLIs | [09](./09-programming-for-security-part-2-powershell-js-go-c.md) |
| Node.js / TypeScript | Web and tooling | [09](./09-programming-for-security-part-2-powershell-js-go-c.md) |
| GCC / GDB | C/C++ build and debug | [09](./09-programming-for-security-part-2-powershell-js-go-c.md) |
| Git | Notes, scripts, portfolio | [00](./00-how-to-use-this-guide.md) |

---

## 7. Practice platforms

| Platform | Purpose | Where |
| --- | --- | --- |
| TryHackMe | Guided learning paths | [04](./04-certifications-and-deliberate-practice.md) |
| HackTheBox | Realistic machines and labs | [04](./04-certifications-and-deliberate-practice.md) |
| picoCTF | Beginner CTF | [04](./04-certifications-and-deliberate-practice.md) |
| VulnHub | Offline vulnerable VMs | [04](./04-certifications-and-deliberate-practice.md) |
| pwn.college | Low-level exploitation | [04](./04-certifications-and-deliberate-practice.md) |
| PortSwigger Web Security Academy | Free web security labs | [04](./04-certifications-and-deliberate-practice.md) |
| OverTheWire | CLI/CTF fundamentals | [04](./04-certifications-and-deliberate-practice.md) |

---

## Areas outside the core chapters

Mobile and embedded security get no full chapter here. Start with the standards and guides below:

- **OWASP MASVS and MASTG**: mobile app verification standard and testing guide.
- **Android** and **Apple platform** security documentation: the authoritative description of each OS's controls.
- **OWASP IoT Top 10**: common flaws in connected devices.

---

## Git basics for your portfolio

*Concept only: no lab. Read it once, then apply it in your own lab or project.*

Capstones and write-ups are easier to review when they live in Git. The minimum you need:

```bash
git init                      # start a repository in the current folder
git add notes/ labs/          # stage the files you want in the next commit
git commit -m "ADD: lab 3.4 ARP notes"
git log --oneline             # check the history
git status                    # see what is staged, changed, or untracked
```

Rules that keep a portfolio safe: never commit credentials, keys, or `.env` files (add them to `.gitignore` first); redact real IP addresses and customer data in screenshots; and do not rewrite history after you have shared a repository. If you accidentally commit a secret, treat it as leaked: rotate it, then remove it from history with the owner's agreement.

## Tool selection rule

For any new tool, write down:

1. What job does it do?
2. What concept does it rely on?
3. What is one manual way to do the same thing?
4. Where is it allowed to be used?

If you cannot answer all four, you are collecting tools, not learning security.

---

**Next:** [Appendix C - Glossary](./appendix-c-glossary.md)
