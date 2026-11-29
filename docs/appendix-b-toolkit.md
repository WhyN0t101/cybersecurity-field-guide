# Appendix B - Toolkit

[Guide home](../README.md) · [Previous: Appendix A - Lab Setup](./appendix-a-lab-setup.md) · [Next: Appendix C - Glossary](./appendix-c-glossary.md)

A catalogue of the tools referenced in the guide, grouped by job. Learn **one tool per job** before adding another. Links point to the chapter where the tool is used.

---

## 1. Networking and packet analysis

| Tool | Purpose | Where |
| --- | --- | --- |
| Wireshark | GUI protocol analyzer | [03](./03-networking-knowledge-part-3-handshakes-storage-troubleshooting.md#troubleshooting-tools), [07](./07-defensive-security-part-2-incident-response-and-intel.md#incident-response-tools) |
| tcpdump | CLI packet capture | [02](./02-operating-systems-and-virtualization.md#common-commands) |
| `dig` / `nslookup` | DNS queries | [03](./03-networking-knowledge-part-2-services-and-protocols.md#functions-of-each) |
| `ping` / `traceroute` | Reachability and path | [03](./03-networking-knowledge-part-3-handshakes-storage-troubleshooting.md#troubleshooting-tools) |
| `netstat` / `ss` | Connections and listeners | [02](./02-operating-systems-and-virtualization.md#common-commands) |
| `arp` | IP ↔ MAC mapping | [03](./03-networking-knowledge-part-2-services-and-protocols.md#vlan-dmz-arp-nat) |
| `curl` | HTTP requests | [02](./02-operating-systems-and-virtualization.md#common-commands) |
| Nmap | Host discovery and port scanning | [03](./03-networking-knowledge-part-3-handshakes-storage-troubleshooting.md#troubleshooting-tools), [06](./06-offensive-security.md#lab-61-nmap-and-service-enumeration) |
| ipcalc / subnet calculator | Subnetting verification | [03](./03-networking-knowledge-part-1-models-and-addressing.md#subnetting) |

---

## 2. Systems and administration

| Tool | Purpose | Where |
| --- | --- | --- |
| PowerShell | Windows automation and enumeration | [09](./09-programming-for-security-part-2-powershell-js-go-c.md#powershell) |
| `icacls`, `Get-Acl` | Windows permissions | [02](./02-operating-systems-and-virtualization.md#permissions) |
| Event Viewer / `Get-WinEvent` | Windows logs | [07](./07-defensive-security-part-1-detection-and-hardening.md#logs) |
| `systemctl`, `journalctl` | Linux services and logs | [02](./02-operating-systems-and-virtualization.md#operating-systems) |
| `find`, `grep`, `awk`, `sed` | Linux text/file work | [02](./02-operating-systems-and-virtualization.md#navigation) |
| `iptables` / `nft` | Linux firewall | [02](./02-operating-systems-and-virtualization.md#common-commands) |
| VirtualBox / VMware / Proxmox | Virtualization | [02](./02-operating-systems-and-virtualization.md#virtualization-technologies), [Appendix A](./appendix-a-lab-setup.md) |

---

## 3. Offensive security

| Tool | Purpose | Where |
| --- | --- | --- |
| Kali Linux / ParrotOS | Attacker distro | [06](./06-offensive-security-part-1-attacks-and-web.md#hacking-distros-and-tools) |
| Burp Suite / OWASP ZAP | Web proxy and request manipulation | [06](./06-offensive-security.md#lab-62-web-attacks-in-dvwa--owasp-juice-shop) |
| Metasploit Framework | Exploitation framework | [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#exploit-frameworks) |
| searchsploit / ExploitDB | Public exploit lookup | [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#exploit-frameworks) |
| Hashcat / John the Ripper | Password cracking (lab only) | [06](./06-offensive-security-part-1-attacks-and-web.md#attack-types) |
| LinPEAS / WinPEAS | Privilege escalation enumeration | [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#privilege-escalation) |
| sqlmap | SQL injection automation | [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10) |
| Feroxbuster / dirsearch | Content discovery | [06](./06-offensive-security-part-1-attacks-and-web.md#hacking-distros-and-tools) |
| pwntools | Exploit development in Python | [09](./09-programming-for-security-part-1-python-and-bash.md#python) |
| DVWA / Juice Shop / Metasploitable | Vulnerable targets | [Appendix A](./appendix-a-lab-setup.md#install-the-target-applications) |

---

## 4. Defensive security and monitoring

| Tool | Purpose | Where |
| --- | --- | --- |
| Splunk Free / Microsoft Sentinel / Wazuh | SIEM | [07](./07-defensive-security-part-1-detection-and-hardening.md#siem-soar) |
| Sigma | Generic detection rule format | [07](./07-defensive-security-part-1-detection-and-hardening.md#detection-engineering) |
| Sysmon | Detailed Windows telemetry | [07](./07-defensive-security-part-1-detection-and-hardening.md#logs) |
| YARA | Malware pattern matching | [07](./07-defensive-security-part-3-hunting-forensics-malware.md#malware-analysis) |
| Snort / Suricata | IDS/IPS | [07](./07-defensive-security-part-1-detection-and-hardening.md#ids-ips) |
| OSSEC / Wazuh agent | HIDS | [07](./07-defensive-security-part-1-detection-and-hardening.md#ids-ips) |
| Autopsy | Disk forensics | [07](./07-defensive-security.md#lab-74-disk-image-and-timeline) |
| FTK Imager / `dd` | Forensic imaging | [07](./07-defensive-security-part-2-incident-response-and-intel.md#incident-response-tools) |
| WinPmem / `memdump` | Memory acquisition | [07](./07-defensive-security-part-2-incident-response-and-intel.md#incident-response-tools) |
| OpenVAS / Nessus | Vulnerability scanning | [07](./07-defensive-security.md#lab-75-vulnerability-scan-and-prioritization) |
| VirusTotal / urlscan / any.run / Joe Sandbox | Enrichment and sandboxing | [07](./07-defensive-security-part-2-incident-response-and-intel.md#common-tools) |

---

## 5. Cloud and DevSecOps

| Tool | Purpose | Where |
| --- | --- | --- |
| Terraform | Infrastructure as Code | [08](./08-cloud-security-part-2-storage-iac-and-cloud-native.md#infrastructure-as-code) |
| Prowler / ScoutSuite | Cloud configuration auditing | [08](./08-cloud-security.md#lab-82-public-bucket-audit) |
| checkov / trivy config | IaC security scanning (tfsec is now part of Trivy) | [08](./08-cloud-security-part-2-storage-iac-and-cloud-native.md#infrastructure-as-code) |
| CloudGoat | Deliberately vulnerable AWS lab | [08](./08-cloud-security.md#lab-85-cloudgoat-scenario) |
| AWS CloudTrail / Azure Activity / GCP Audit Logs | Cloud audit logging | [08](./08-cloud-security.md#lab-83-cloudtrail--audit-log-investigation) |
| GuardDuty / Defender for Cloud / SCC | Cloud threat detection | [08](./08-cloud-security-part-1-services-and-environments.md#common-environments) |
| Snyk / Dependabot | Dependency scanning | [09](./09-programming-for-security-part-3-secure-coding-habits.md#secure-coding-habits) |

---

## 6. Programming and automation

| Tool | Purpose | Where |
| --- | --- | --- |
| Python + pip/venv | General security automation | [09](./09-programming-for-security-part-1-python-and-bash.md#python) |
| Bash | Linux glue scripting | [09](./09-programming-for-security-part-1-python-and-bash.md#bash) |
| PowerShell | Windows scripting | [09](./09-programming-for-security-part-2-powershell-js-go-c.md#powershell) |
| Go | Static security CLIs | [09](./09-programming-for-security-part-2-powershell-js-go-c.md#go) |
| Node.js / TypeScript | Web and tooling | [09](./09-programming-for-security-part-2-powershell-js-go-c.md#javascript) |
| GCC / GDB | C/C++ build and debug | [09](./09-programming-for-security-part-2-powershell-js-go-c.md#cpp) |
| Git | Notes, scripts, portfolio | [00](./00-how-to-use-this-guide.md#note-template) |

---

## 7. Practice platforms

| Platform | Purpose | Where |
| --- | --- | --- |
| TryHackMe | Guided learning paths | [04](./04-certifications-and-deliberate-practice.md#ctf-platforms) |
| HackTheBox | Realistic machines and labs | [04](./04-certifications-and-deliberate-practice.md#ctf-platforms) |
| picoCTF | Beginner CTF | [04](./04-certifications-and-deliberate-practice.md#ctf-platforms) |
| VulnHub | Offline vulnerable VMs | [04](./04-certifications-and-deliberate-practice.md#ctf-platforms) |
| pwn.college | Low-level exploitation | [04](./04-certifications-and-deliberate-practice.md#ctf-platforms) |
| PortSwigger Web Security Academy | Free web security labs | [04](./04-certifications-and-deliberate-practice.md#ctf-platforms) |
| OverTheWire | CLI/CTF fundamentals | [04](./04-certifications-and-deliberate-practice.md#ctf-platforms) |

---

## Areas outside the core chapters

Mobile and embedded security get no full chapter here. Start with the standards and guides below:

- **OWASP MASVS and MASTG**: mobile app verification standard and testing guide.
- **Android** and **Apple platform** security documentation: the authoritative description of each OS's controls.
- **OWASP IoT Top 10**: common flaws in connected devices.

---

## Tool selection rule

For any new tool, write down:

1. What job does it do?
2. What concept does it rely on?
3. What is one manual way to do the same thing?
4. Where is it allowed to be used?

If you cannot answer all four, you are collecting tools, not learning security.

---

**Next:** [Appendix C - Glossary](./appendix-c-glossary.md)
