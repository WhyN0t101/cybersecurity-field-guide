# 06 - Offensive Security

[Previous: 05 Security Foundations](./05-security-foundations.md) · [Guide home](../README.md) · [Next: 07 Defensive Security](./07-defensive-security.md)

> Topics: **Common Distros for hacking**, **Attack Types and Differences**, **Common Attacks**, **Web Based Attacks and OWASP10**, and the offensive half of **Security Skills and Knowledge**

Offensive security is the discipline of thinking like an adversary **inside a legal, scoped engagement**. The goal is not "hacking" as spectacle; it is finding and proving risk before someone else does.

---

## Why it matters

You cannot defend what you cannot imagine. Understanding how an attack works at the packet, process, and application level makes your detections, hardening, and code reviews far sharper. This chapter is written for authorized labs and engagements only.

---

<a id="rules-of-engagement"></a>

## 1. Penetration testing rules of engagement

**Never test a system you do not own or have explicit written permission to test.** This is both an ethical and a legal boundary.

A rules-of-engagement (RoE) document should specify:

| Field | Example |
| --- | --- |
| Scope | `app.example.com`, `10.0.10.0/24`, staging only |
| Exclusions | Production DB, third-party payment provider, physical security |
| Window | 2026-12-01 09:00-17:00 UTC |
| Allowed techniques | OWASP testing, port scan, social engineering? (usually no) |
| Prohibited techniques | DoS, destructive payloads, ransomware, physical entry |
| Emergency contact | Name + phone, escalation path |
| Data handling | No real customer data; redact screenshots; delete artifacts |
| Deliverables | Report, retest, executive summary |

**Methodology:** recon → scanning/enumeration → exploitation → post-exploitation → reporting → retest. Document each step with timestamps.

---

<a id="hacking-distros-and-tools"></a>

## 2. Common distros and hacking tools

| Distro | Notes |
| --- | --- |
| **Kali Linux** | Debian-based, preloaded with hundreds of tools; industry default |
| **ParrotOS** | Debian-based, lighter, privacy-oriented tooling |

You do not need every tool. Learn one per job:

| Job | Tool | Chapter |
| --- | --- | --- |
| Network discovery | Nmap | [03](./03-networking-knowledge-part-3-handshakes-storage-troubleshooting.md#troubleshooting-tools) |
| Packet capture | Wireshark / tcpdump | [03](./03-networking-knowledge-part-3-handshakes-storage-troubleshooting.md#troubleshooting-tools) |
| Web proxy | Burp Suite / OWASP ZAP | [web attacks](#web-based-attacks-and-owasp10) |
| Exploitation | Metasploit Framework | [exploit frameworks](#exploit-frameworks) |
| Directory brute force | Feroxbuster / dirsearch | [web attacks](#web-based-attacks-and-owasp10) |
| Password attacks | Hashcat / John the Ripper | [password attacks](#password-attacks) |
| Reverse engineering | Ghidra / radare2 | [reverse engineering](#reverse-engineering) |
| Post-exploitation | Mimikatz (Windows), LinPEAS | [privilege escalation](#privilege-escalation) |

**Understand the tool category, not just the command.** When a tool is blocked, you should know what to reach for next.

---

<a id="threat-classification"></a>

## 3. Threat classification

| Term | Meaning |
| --- | --- |
| Zero day | Vulnerability unknown to the vendor; no patch exists |
| Known vulnerability | Published CVE with available patch/mitigation |
| APT | Advanced Persistent Threat: well-resourced, long-term actor |
| Known vs unknown | Known threats match signatures; unknown threats need behavior/anomaly detection |
| TTPs | Tactics, Techniques, and Procedures - how an actor operates |

See [05 - Frameworks](./05-security-foundations.md#frameworks) for ATT&CK and Diamond Model.

---

<a id="attack-types"></a>

### Known vs unknown

Detection splits on this question. **Signature** rules match known bytes, strings, or hashes: cheap, precise, and blind to anything new. **Behavior** rules match what a process or user does (a macro launching PowerShell, a service writing to `System32`): they catch unknown tools at the price of more false positives. Zero days and APT tooling are mostly unknown on first sight, which is why behavior detection and [threat hunting](./07-defensive-security-part-3-hunting-forensics-malware.md#threat-hunting) carry most of the weight against them. Mechanics are in [07 part 1, section 1](./07-defensive-security-part-1-detection-and-hardening.md#1-basics-of-ids-and-ips).

---

## 4. Attack types and differences

### Social engineering

| Attack | What happens |
| --- | --- |
| Phishing | Mass email luring clicks/credentials |
| Whaling | Phishing aimed at executives |
| Vishing | Voice phishing via phone. Some course material spells this "whishing"; the standard term is vishing |
| Smishing | SMS phishing |
| Spam vs spim | Unsolicited email vs instant-message spam |
| Impersonation | Attacker poses as trusted person/vendor |
| Pretexting | Fabricated scenario to obtain data/access |
| Baiting | Malicious USB/media left to be found |
| Tailgating | Following someone through a physical door |
| Dumpster diving | Recovering discarded documents/media |
| Shoulder surfing | Watching screens/keyboards |
| Watering hole | Compromise a site the target visits |
| Drive-by attack | Malware from visiting a page (often via browser exploit) |
| Typosquatting | Lookalike domains (`rn` vs `m`) |

**Reconnaissance** precedes most of these: passive (OSINT, WHOIS, search engines) or active (scanning, calls). See [OSINT](./07-defensive-security-part-2-incident-response-and-intel.md#threat-intelligence-and-osint).

### Delivery through websites and physical access

- **Drive-by download.** A visit alone runs code: an unpatched browser or plugin is exploited, or a fake update prompt persuades the user to run a file. Controls: patching, removing unneeded browser plugins, least-privilege accounts so a browser exploit lands in a restricted context.
- **Watering hole.** The attacker compromises sites a target group already visits (industry news, a vendor portal) and waits. Unlike a drive-by aimed at one person, the choice is driven by the audience. Detection: proxy logs showing a trusted site serving script from an unexpected host.
- **Tailgating.** Following an employee through a badge door. Controls: mantraps, a policy that challenges unknown people, and badge readers that log entry.
- **Dumpster diving.** Recovering printed or discarded media for credentials and network diagrams. Controls: cross-cut shredding and certified media destruction.
- **Typosquatting.** A lookalike domain (`exampel.com`) captures mistyped traffic or serves a copy of the login page. Controls: register brand variants, and alert on new domains that resemble your own.

### Password attacks

- **Brute force** - try many passwords against one account.
- **Password spray** - try one common password across many accounts (avoids lockouts).
- **Dictionary attack** - wordlist + rules.
- **Credential stuffing** - reuse credentials leaked from another site.
- **Pass-the-hash** - authenticate using an NTLM hash instead of the plaintext password.
- **Kerberoasting** - request service tickets and crack them offline.

Defense: MFA, rate limiting, lockout policy, password managers, detection of impossible travel and unusual logon types.

---

<a id="common-attacks"></a>

## 5. Common attacks across the stack

### Network & wireless

| Attack | Idea | Defense |
| --- | --- | --- |
| MITM | Attacker relays/intercepts traffic | TLS, HSTS, cert pinning, ARP inspection |
| Spoofing | Forge source identity (IP, ARP, DNS, email) | SPF/DKIM/DMARC, DNSSEC, DAI |
| DNS poisoning | Inject false DNS answers | DNSSEC, cache controls, encrypted DNS |
| DoS vs DDoS | One source vs distributed sources | Rate limiting, CDN, scrubbing, autoscaling |
| Replay attack | Reuse captured valid data | Nonces, timestamps, sequence numbers |
| Evil twin | Fake Wi-Fi AP with a trusted SSID | 802.1X/EAP, WPA3, VPN |
| Rogue access point | Unauthorized AP on the network | Wireless IDS, port controls |
| Deauth attack | Send 802.11 deauth frames | WPA3 management frame protection |
| VLAN hopping | Escape VLAN via trunk/tagging tricks | Disable DTP, prune trunks, tag native VLAN |
| IP spoofing | Fake source IP | ingress filtering (BCP 38), TTL analysis |

### Web & application

| Attack | Idea |
| --- | --- |
| SQL Injection (SQLi) | Inject SQL into a query through input |
| XSS | Inject script into a page viewed by others |
| CSRF | Force a logged-in user's browser to submit a request |
| Directory traversal | `../` to read files outside the web root |
| Buffer overflow | Write past a buffer to overwrite memory/control flow |
| Memory leak | Sensitive data remains in memory/logs/errors |
| Zero day | Unknown, unpatched flaw |

Detailed in [web attacks](#web-based-attacks-and-owasp10).

### Kerberos in one picture

```mermaid
sequenceDiagram
    participant U as Domain user
    participant K as KDC (domain controller)
    participant S as Service (SPN)
    U->>K: AS-REQ (proof from password)
    K-->>U: TGT, encrypted with the krbtgt key
    U->>K: TGS-REQ for the service SPN, presents TGT
    K-->>U: Service ticket, encrypted with the service account's key
    Note over U: Kerberoasting: ticket taken offline and cracked
    U->>S: AP-REQ with the service ticket
```

### Windows / identity

Almost every Windows domain compromise runs through identity, not malware. The core techniques, in the order an attacker usually reaches them:

- **Credential access (LSASS).** Windows keeps password-derived secrets for logged-in users in the LSASS process memory. Dumping that memory (for example with a tool that reads `lsass.exe`) yields NT hashes and sometimes Kerberos tickets. Requires local admin or SYSTEM.
- **Pass-the-hash.** NTLM authentication accepts the NT hash itself as proof of the password. With a stolen hash, an attacker authenticates to another host without ever knowing the password. Mitigations: Credential Guard, restricted NTLM, and tiered admin accounts.
- **Kerberoasting.** Any domain user can request a service ticket for an account with a Service Principal Name. Part of that ticket is encrypted with the service account's password hash, so it can be taken offline and cracked. Weak, old service-account passwords are the root cause; long random passwords or gMSAs make it impractical.
- **DCSync.** A principal with replication rights on the domain (commonly Domain Admins or an account given `DS-Replication-Get-Changes-All`) asks a domain controller to replicate secrets, including the `krbtgt` hash, as a legitimate DC would. No code runs on the DC.
- **Golden and silver tickets.** A forged Kerberos ticket. A golden ticket is signed with the `krbtgt` key, so it works for any service in the domain; a silver ticket is signed with a service account key and only works against that one service. Both survive password resets of the user they impersonate, which is why `krbtgt` must be rotated twice after a suspected compromise.
- **Token impersonation and LOLBAS.** Once local, an attacker can reuse another logged-on user's access token, or use built-in signed binaries (see [section 11](#unintended-purposes)) to avoid dropping new tools.

Defensive detections for each are in [07 - Detection engineering](./07-defensive-security-part-1-detection-and-hardening.md#detection-engineering). The lab exercise is in [Lab 6.4](#lab-64---privilege-escalation-practice).

---

<a id="web-based-attacks-and-owasp10"></a>

## 6. Web-based attacks and OWASP Top 10

The [OWASP Top 10](https://owasp.org/Top10/2025/) is the most widely referenced list of web application risks. This table shows the 2025 edition; the 2021 list it replaced is still common in older courses and job descriptions, so expect both.

| OWASP 2025 | Core idea |
| --- | --- |
| A01 Broken Access Control | Users act outside their permissions; IDOR/BOLA/BFLA; now includes SSRF |
| A02 Security Misconfiguration | Default credentials, verbose errors, open cloud storage, unneeded features |
| A03 Software Supply Chain Failures | Compromised or vulnerable dependencies, build systems and update channels (expands 2021's "Vulnerable and Outdated Components") |
| A04 Cryptographic Failures | Sensitive data exposed in transit or at rest, weak algorithms, bad key handling |
| A05 Injection | SQLi, NoSQLi, command injection, LDAP injection |
| A06 Insecure Design | Missing threat modeling and secure design patterns |
| A07 Authentication Failures | Weak sessions, credential stuffing, missing MFA |
| A08 Software or Data Integrity Failures | Unsigned updates, insecure deserialization |
| A09 Security Logging and Alerting Failures | No detection, no forensic trail |
| A10 Mishandling of Exceptional Conditions | Error paths that fail open, leak stack traces, or leave state half-changed |

Mapping from 2021 for orientation: SSRF moved from its own entry into A01; Injection and Cryptographic Failures kept their meaning; Security Misconfiguration moved up from A05 to A02.

### SQL injection - the mental model

Vulnerable code concatenates input into SQL:

```python
# VULNERABLE - do not use
sql = "SELECT * FROM users WHERE name = '" + user_input + "'"
```

Input `' OR '1'='1` turns the query into "return all users."

**Fix:** parameterized queries / prepared statements:

```python
cursor.execute("SELECT * FROM users WHERE name = %s", (user_input,))
```

Also: least-privilege DB accounts, input validation, WAF as defense in depth.

### XSS - the mental model

- **Reflected:** payload in request, reflected in response (phishing link).
- **Stored:** payload persisted in DB, hits every visitor (worse).
- **DOM-based:** client-side JS writes untrusted data into the DOM.

**Fix:** context-aware output encoding, CSP, HttpOnly cookies, modern frameworks that auto-escape.

### CSRF vs SSRF

- **CSRF:** attacker makes the *victim's browser* send a request. Fix: anti-CSRF tokens, SameSite cookies.
- **SSRF:** attacker makes the *server* send a request to internal resources. Fix: allowlists, block metadata endpoints, network egress controls.

### Directory traversal

The application joins a user-supplied name onto a base directory and reads the result. `../` steps up out of that directory:

```http
GET /download?file=../../../../etc/passwd HTTP/1.1
```

If the server builds `/var/www/files/` plus the parameter without checking the result, the request reads `/etc/passwd`. Windows variants use `..\` and encoded forms (`%2e%2e%2f`), so filters that search for `../` alone fail.

Fix: resolve the final path (`realpath` or `Path.resolve()`), then check it still starts with the allowed base directory. Better still, map user input to an ID and let the server choose the filename. Run the process with read access only to the files it needs.

### IDOR / BOLA

**Insecure direct object reference** (IDOR) and **broken object-level authorization** (BOLA, the OWASP API Top 10 name for the same flaw) happen when the server trusts an identifier from the request and never checks that the caller owns the object.

Mechanism: the app builds `SELECT * FROM invoices WHERE id = ?` from a path parameter and returns the row. Authentication passes because the request carries a valid session. Authorization never ran against the object.

```http
GET /api/invoices/4812 HTTP/1.1
Cookie: session=<your valid session>
```

Change `4812` to a neighbouring ID owned by another customer. A `200` with someone else's data is the finding. Test it with two accounts you control, never with real users' data.

Fix: check ownership or permission on the object in the handler (`if invoice.owner_id != current_user.id: deny`), on every read, write and delete. Hiding the ID in the UI or using UUIDs does not fix it; UUIDs only make guessing harder.

---

<a id="exploit-frameworks"></a>

## 7. Understand common exploit frameworks

| Framework | Role |
| --- | --- |
| Metasploit Framework | Exploit modules, payloads, post-exploitation, reporting |
| ExploitDB / searchsploit | Search public exploits and PoCs |
| Immunity Debugger / WinDbg | Debugging and exploit development |
| pwntools (Python) | Writing exploits and CTF pwn solutions |
| BeEF | Browser exploitation framework |
| Impacket | Python implementations of Windows network protocols (SMB, Kerberos, LDAP); basis of many pass-the-hash and DCSync tools |
| BloodHound | Maps Active Directory privilege paths as a graph, so you see the shortest route to Domain Admin |
| Responder | Poisons LLMNR/NBT-NS name resolution to capture NTLM challenge-responses on a local segment |
| Sliver, Mythic (open source), Cobalt Strike (commercial) | Command-and-control frameworks: implants, encrypted channels, and beaconing. Used by red teams and by real intrusion groups, so you study them mainly to recognize their traffic and artifacts |

Each of these is a lab tool for systems you own or are authorized to test. The defensive counterpart for each is in [07](./07-defensive-security-part-1-detection-and-hardening.md#detection-engineering).

**Understand what a framework abstracts:** exploit (the bug trigger), payload (what runs after), encoder (evade signatures), handler (catch the shell). Using Metasploit without understanding these produces fragile testers.

---

<a id="privilege-escalation"></a>

## 8. Privilege escalation

Goal: move from a low-privilege account to higher privileges.

**Linux common paths:**

- SUID/SGID binaries (`find / -perm -4000 -type f 2>/dev/null`)
- World-writable cron scripts and systemd units
- Misconfigured sudo rules (`sudo -l`)
- Kernel exploits, credential files, SSH keys
- Container escape (mounts, privileged mode)

**Windows common paths:**

- Token impersonation and local group membership
- Unquoted service paths, weak service ACLs
- AlwaysInstallElevated, scheduled tasks
- DLL hijacking, LOLBAS ([below](#unintended-purposes))
- Credential dumping from LSASS (defense: Credential Guard, LSA protection)

**Method:** enumerate the OS, users, processes, services, network, and installed software - then look for the misconfiguration, not a magic exploit.

---

<a id="malware"></a>

## 9. How malware works and its types

| Type | Behavior |
| --- | --- |
| Virus | Attaches to files, replicates when executed |
| Worm | Self-propagates over networks |
| Trojan | Legitimate-looking with hidden payload |
| Ransomware | Encrypts/locks data for payment |
| RAT | Remote access trojan, gives attacker control |
| Rootkit | Hides presence, often kernel-level |
| Botnet | Network of infected hosts under C2 |
| Spyware / keylogger | Collects information covertly |
| Fileless | Lives in memory/scripts, uses LOLBAS |

Malware lifecycle: delivery → execution → persistence → privilege escalation → C2 → actions → cleanup/cover tracks.

### Malware stages and where each one shows

| Stage | What the attacker does | Where it shows |
| --- | --- | --- |
| Delivery | Gets a payload onto the host: attachment, drive-by, edge exploit | Mail gateway, proxy logs, EDR file events |
| Execution | Runs the payload: macro, script, or binary | Process tree, command-line logging, script block logs |
| Persistence | Survives reboot: Run keys, tasks, services, cron, LaunchAgents | Autostart review, service and task creation events |
| C2 | Beacons to a server on a timer | Regular small outbound connections; DNS and TLS metadata |
| Actions | Credential theft, lateral movement, encryption, exfiltration | Identity logs, SMB or RDP between hosts, data-volume alerts |

### How the pieces actually work

- **Delivery.** Most intrusions start with a user action: a malicious attachment, a macro-enabled document, a link to a credential-harvesting page, or a trojanized installer. Exploit-based delivery (drive-by, unpatched edge devices) needs no user action but is harder to do at scale.
- **Persistence.** Malware survives reboot by writing to a place the OS runs automatically: `Run`/`RunOnce` registry keys, scheduled tasks, services, WMI event subscriptions, or on Linux `cron`, `systemd` units, and shell profiles. Each location is a detection point; checking autostart locations is a standard triage step.
- **C2 (command and control).** The implant calls home on a schedule, usually over HTTPS to a domain. This is **beaconing**: regular, small, outbound connections with jitter. The tell is timing and size regularity, not the protocol.
- **Ransomware.** Modern families steal data before encrypting it (**double extortion**), so backup restores alone do not end the incident; you also need to assess what left the network.
- **Fileless.** The payload lives in memory or is run from scripts and built-in tools, so disk scans find nothing. Detection relies on process trees, command-line logging, and script block logging.

Analysis is in [07 - Malware analysis](./07-defensive-security-part-3-hunting-forensics-malware.md#malware-analysis).

---

<a id="reverse-engineering"></a>

## 10. Basics of reverse engineering

Two approaches:

| Approach | What you do | Tools |
| --- | --- | --- |
| Static | Inspect without running: strings, imports, headers, disassembly | `strings`, PE/ELF headers, Ghidra, IDA |
| Dynamic | Run in a sandbox and observe behavior | Cuckoo, ANY.RUN, debugger, procmon |

Learn enough x86/x64 assembly to recognize: function prologues/epilogues, stack arguments, calls, comparisons, and jumps. You are not expected to be a compiler expert.

**Deliverable:** a short report stating what the sample does, indicators (hashes, IPs, domains, file paths), and detections you can write.

---

<a id="unintended-purposes"></a>

## 11. Using tools for unintended purposes (LOLBAS)

Attackers abuse legitimate admin tools to blend in:

| Resource | Meaning |
| --- | --- |
| [LOLBAS](https://lolbas-project.github.io/) | Living Off The Land Binaries and Scripts (Windows) |
| [GTFOBINS](https://gtfobins.github.io/) | Unix binaries abused for shell/transfer/privilege |
| WADCOMs | Catalogue of Windows commands and techniques abusable for unintended purposes, modeled on GTFOBins |

Examples: `certutil` to download files, `powershell -enc` for encoded commands, `bitsadmin` for transfers, `curl`/`wget` for exfiltration.

**Defensive takeaway:** blocking a binary is not enough. Monitor *how* it is used - unusual parent processes, encoded arguments, network connections from admin tools.

---

## Hands-on labs

All labs below are on **your own lab VMs** from [Appendix A](./appendix-a-lab-setup.md).

<a id="lab-61-nmap-and-service-enumeration"></a>

### Lab 6.1 - Nmap and service enumeration

```bash
nmap -sS -sV -O 192.168.56.0/24
nmap -sV --script safe 192.168.56.10
nmap -p 1-1000 -T3 192.168.56.10
```

Record open ports, versions, OS guess, and one possible CVE to research.

<a id="lab-62-web-attacks-in-dvwa--owasp-juice-shop"></a>

### Lab 6.2 - Web attacks in DVWA / OWASP Juice Shop

1. Deploy DVWA or Juice Shop in the lab.
2. Set security to low. Demonstrate:
   - SQLi that bypasses login,
   - reflected or stored XSS,
   - CSRF,
   - IDOR on an object ID.
3. For each: capture the request in Burp/ZAP, explain root cause, and write the secure fix.

<a id="lab-63-exploitation-with-metasploit"></a>

### Lab 6.3 - Exploitation with Metasploit

1. Start a deliberately vulnerable VM (Metasploitable 3 or VulnHub image).
2. Use `search`, `use`, `set RHOSTS`, `exploit` with a documented module.
3. Once you have a shell, run `sysinfo`, `getuid`, and enumerate users.
4. Restore from snapshot and write the report.

### Lab 6.4 - Privilege escalation practice

On a Linux lab VM: create a world-writable cron script or a misconfigured SUID binary, then find and exploit it with LinPEAS-style enumeration. Explain how to detect the same behavior in logs.

### Lab 6.5 - Report writing

Write a 2-3 page pentest report for one lab: executive summary, scope, methodology, findings with severity (CVSS), evidence, remediation, and retest result. This artifact feeds [11 - Capstone Projects](./11-capstone-projects.md).

---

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
- [ ] Using tools for Unintended Purposes: LOLBAS, GTFOBINS, WADCOMS

**Threat & attack taxonomy**

- [ ] Understand Threat Classification: Zero Day, Known vs Unknown, APT
- [ ] Attack Types and Differences: Phishing, Whaling, Whishing, Smishing, Spam vs Spim
- [ ] Social Engineering, Impersonation, Reconnaissance
- [ ] Shoulder Surfing, Tailgating, Dumpster Diving
- [ ] Watering Hole Attack, Drive by Attack, Typo Squatting
- [ ] Brute Force vs Password Spray
- [ ] Common Attacks: DoS vs DDoS, MITM, CSRF, Spoofing, SQL Injection, XSS
- [ ] Evil Twin, VLAN Hopping, Deauth Attack, DNS Poisoning, Replay Attack, Rogue Access Point
- [ ] Buffer Overflow, Memory Leak, Pass the Hash, Directory Traversal
- [ ] Zero day
- [ ] Web Based Attacks and OWASP10
- [ ] Privilege Escalation
- [ ] Learn how Malware works and Types
- [ ] Basics of Reverse Engineering

---

**Previous:** [05 Security Foundations](./05-security-foundations.md) · **Next:** [07 - Defensive Security](./07-defensive-security.md)
