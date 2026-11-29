# 07 - Defensive Security - Part 2 of 3: Incident response and intelligence

[07 - Defensive Security hub](./07-defensive-security.md) · **Part 2 of 3: Incident response and intelligence** · [Part 3](./07-defensive-security-part-3-hunting-forensics-malware.md)

> Covers sections 6-9: IR process, IR tools, triage tools, threat intel and OSINT.

---

<a id="incident-response-process"></a>

## 6. Understand the incident response process

An incident is an event that has actually harmed, or is about to harm, confidentiality, integrity, or availability. Response is the organized attempt to limit that harm and learn from it.

The six-phase model below is the **SANS** breakdown, which is what most operational teams use. NIST SP 800-61 Rev. 2 groups the same work into four phases (Preparation; Detection and Analysis; Containment, Eradication and Recovery; Post-Incident Activity). Rev. 3 (2025) moves incident response onto the CSF 2.0 functions. The phases are the same work; only the grouping differs. Know both, because interviewers ask.

```mermaid
flowchart LR
    A[1 Preparation] --> B[2 Identification]
    B --> C[3 Containment]
    C --> D[4 Eradication]
    D --> E[5 Recovery]
    E --> F[6 Lessons Learned]
    F --> A
```

| Phase | Key actions | Decisions | Artifacts produced |
| --- | --- | --- | --- |
| Preparation | Playbooks, tooling, contacts, training, logging enabled *before* the incident | Who is on call, what authority does the on-call have, what is pre-approved | Playbooks, contact tree, asset inventory, log retention policy |
| Identification | Triage alerts, scope the incident, preserve evidence, assign severity | Is this an incident or an event? How bad? Who declares? | Incident ticket, initial timeline, severity rating, scope statement |
| Containment | Short-term (isolate host) and long-term (block C2, rotate creds) | Isolate or monitor? How much business disruption is acceptable? | Containment log with timestamps, blocked indicators, preserved images |
| Eradication | Remove malware, patch the entry point, revoke access | Is the host cleanable or must it be rebuilt? | Root cause note, removed persistence list, patch record |
| Recovery | Restore from clean backups, monitor for recurrence, resume service | When is it safe to restore? What is the verification? | Restore log, monitoring plan, service resumption record |
| Lessons learned | Timeline, root cause, control gaps, action items with owners | Which controls failed, what gets funded | After-action report, action items with owners and dates |

**Preserve evidence first:** capture memory and network logs before rebooting or wiping. Order of volatility: CPU/registers → memory → network connections → disk → backups.

### The response lifecycle

```mermaid
flowchart LR
    P["Preparation"] --> D["Detection and analysis"]
    D --> C["Containment"]
    C --> E["Eradication"]
    E --> R["Recovery"]
    R --> L["Lessons learned"]
    L -.->|update playbooks and detections| P
```

### Evidence volatility

| Rank | Evidence | Lifetime | Why it sits here |
| --- | --- | --- | --- |
| 1 | CPU registers and cache | Until the next instruction | Changes continuously |
| 2 | RAM and running processes | Until shutdown or reboot | Decrypted keys and injected code live here |
| 3 | Network connections | Seconds to minutes | Sessions close and sockets get reused |
| 4 | Pagefile and hibernation file | Until overwritten | Copies of memory pages |
| 5 | Disk and filesystem | Until overwritten | Persists, but deletion leaves traces |
| 6 | Logs and backups | Until rotated | Kept longest, but attackers clear logs |

### Order of volatility, and why memory goes first

**Order of volatility** (from RFC 3227) ranks evidence by how quickly it disappears:

1. CPU registers and cache - gone in nanoseconds
2. RAM and running processes - gone on power loss
3. Swap and page files - overwritten as the system runs
4. Network state: connections, ARP cache, routing table - changes constantly
5. Running system state: logged-in users, open files
6. Disk - persists until overwritten
7. Remote logs and monitoring data - persists, but may rotate
8. Backups and archival media - the most persistent

Memory goes first because it holds things nothing else does: decryption keys for ransomware and for TLS sessions, injected code that was never written to disk, the command-and-control socket that is open *right now*, and credentials in plaintext. A disk image taken after a reboot captures the malware's files but not the process that was running, and the encryption key may exist only in RAM. This is why "reboot it and see if it comes back" is the most expensive sentence in incident response.

### A worked incident: phishing to lateral movement

A realistic sequence, with the evidence each phase produces. Assume a mid-size company with EDR, a SIEM, and a mail gateway.

**Preparation (weeks before).** Sysmon is deployed with process creation and network events. 4688 command-line auditing is on. The mail gateway logs are forwarded to the SIEM. There is a phishing playbook and an on-call rotation. Without this, none of the following is visible.

**Identification.** A user reports a suspicious email. In parallel, EDR alerts on `winword.exe` spawning `powershell.exe` on `WS-0421`.

Evidence collected:

- The original email: full headers (`Received` chain, `Return-Path`, `Message-ID`), sender domain, attachment hash, the URL in the body.
- Mail gateway log: who else received it, who clicked (URL rewrite logs), delivery timestamps.
- EDR process tree: `OUTLOOK.EXE` → `WINWORD.EXE` → `powershell.exe -enc <base64>` → `rundll32.exe`.
- The decoded PowerShell: a download cradle fetching a second-stage binary from a newly registered domain.
- DNS log: the query for that domain at 14:19:44, resolved to a hosting IP.
- Proxy log: the HTTPS connection to that IP, 1.2 MB downloaded.
- Windows 4688: the command line for each process, which the process tree alone would not give.
- 4624 on the file server: `svc_backup` authenticated from `WS-0421` at 15:02, which is not where that account lives.

Severity is set high: execution plus credential access plus lateral movement.

**Containment.** Decision: isolate `WS-0421` at the EDR level rather than shutting it down, because memory still holds the decoded payload and the C2 socket. Block the domain at DNS and the proxy. Disable the user's account, revoke their refresh tokens, reset the password. Then the harder call: the file server was accessed with a service account, so contain that account too and check every host it touched.

**Eradication.** Memory capture is taken before anything is cleaned. The scheduled task the malware created is identified and removed. The payload hash is blocked. The entry point is closed: macros from the internet are disabled by GPO, and the mail gateway rule that missed the message is updated.

**Recovery.** `WS-0421` is reimaged rather than cleaned, because the implant had administrative rights and "cleaned" is a claim you cannot verify. The service account password is rotated and moved to a managed service account. Monitoring is increased on the file server for 30 days.

**Lessons learned.** Timeline assembled, root cause stated (macro-enabled document from an external sender reached a user; no attachment sandboxing on that file type). Control gaps: no LAPS, so the local admin password was shared across the fleet; the service account had interactive logon rights it did not need; the newly registered domain was not blocked by category. Action items with owners and dates.

### Containment trade-offs: isolate vs monitor

The most consequential decision in an incident is whether to cut the attacker off or watch them.

| Choice | Gains | Costs |
| --- | --- | --- |
| **Isolate now** | Stops spread and exfiltration immediately; simple to explain | Attacker knows they are burned and may detonate, wipe, or accelerate; you lose the ability to see their next move |
| **Monitor and contain quietly** | Reveals scope, tools, and intent; supports a fuller eradication | Every minute is exposure; requires mature monitoring and a decision-maker willing to accept risk |

The decision inputs: how sensitive the data is, how far the compromise has spread, whether the attacker appears to be a commodity criminal (who will just move on) or a targeted actor (who may have other access), the business impact of isolation, and any legal or regulatory obligation to preserve evidence.

A middle path is common: contain the *outbound* channel (block the C2 domain) while leaving the host running and watched, so the attacker loses their channel but you keep the endpoint telemetry. Document the decision and who made it - after-action reviews always ask.

---

<a id="incident-response-tools"></a>

### Communicating during an incident

Three audiences need three different messages from the same facts:
- **Responders:** timeline, indicators, actions taken, and the owner of each open action.
- **Executives:** impact, decisions needed from them, and the time of the next update.
- **External parties (customers, regulators, the public):** what is confirmed, what is not yet known, and what you are doing. Legal reviews these before release.

Rules that hold across incidents: one incident commander who makes the decisions; a fixed update cadence during active response (for example hourly); separate confirmed facts from hypotheses in every message; no public speculation about cause or attacker identity; and a dated log of decisions. Some regulators set disclosure deadlines measured in days, and the clock can start before the investigation finishes. Check which rules apply to you before the incident, not during it.

## 7. Tools for incident response and discovery

You should be comfortable with both the Linux/Windows CLI tools and the GUI tools listed in [02](./02-operating-systems-and-virtualization.md#common-commands).

| Tool | IR use | The exact question it answers |
| --- | --- | --- |
| `dig`, `nslookup` | Check DNS, find C2 domains, passive lookups | What does this name resolve to now, and did it resolve before? |
| `nmap` | Verify what is actually listening/exposed | Which ports are open on this host, versus which should be? |
| `ping`, `tracert` | Reachability and path | Can this host reach that one, and through which hops? |
| `arp` | Detect poisoned ARP tables | Is the MAC for the gateway the one we expect? |
| `netstat`, `ss` | Active connections and listening ports | What connections exist right now, and which process owns each? |
| `ipconfig`, `ip a`, `route` | Network config and routes | What is this host's identity and where does its traffic go? |
| `cat`, `head`, `tail`, `grep` | Read and filter logs | What do the logs say, and what is the last thing that happened? |
| `curl` | Fetch or test endpoints safely | What does this URL return, without a browser? |
| `tcpdump`, `wireshark` | Packet capture and analysis | What bytes actually crossed the wire? |
| `hping` | Craft packets for testing | Does a hand-built packet get through the filter? |
| `dd` | Forensic imaging of disks | Give me a bit-for-bit copy of this device. |
| `winhex`, `FTK Imager` | Disk inspection and imaging | What is on this media, and can I image it without altering it? |
| `memdump` / `winpmem` | Memory acquisition | What is in RAM right now? |
| `autopsy` | Disk forensics browser | What files existed, when, and what happened to them? |

**Evidence hygiene:** write-protect the source, hash the image (`sha256sum`), record who collected it and when, and keep a chain-of-custody log.

### Imaging with `dd`, and why you hash twice

```bash
# Identify the device, then image it to a file on separate, larger storage
lsblk
dd if=/dev/sdb of=/evidence/host01.dd bs=64K status=progress

# Failing media: use ddrescue, which keeps a log of bad sectors
ddrescue -n /dev/sdb /evidence/host01.dd /evidence/host01.log

# Hash the source and the image; they must match
sha256sum /dev/sdb
sha256sum /evidence/host01.dd
```

- `if=` and `of=` are input and output. The input is the *device*, not a mounted filesystem - never image a mounted volume, because the OS writes to it while you read.
- `bs=64K` sets the block size. Larger blocks are faster; the exact value does not affect correctness.
- Plain `dd` stops at the first read error. `conv=noerror,sync` looks like a fix, but `sync` pads failed reads with zeros, so the image silently differs from the source where sectors were unreadable. On failing media use `ddrescue` with a log file, and record every bad sector in your notes: a hash match then means something.
- `status=progress` prints throughput, which matters when you are imaging a terabyte under time pressure.

Hashing twice serves two purposes. The hash of the source proves what you copied; the hash of the image proves the copy is identical. Recording both, with timestamps, is what lets you say in court or in an audit that the evidence was not altered. A **write blocker** - a hardware bridge that permits reads and physically refuses writes - is what makes the first hash meaningful on a live device.

### Chain of custody

A chain-of-custody record is a log that answers, for every piece of evidence: what is it, where did it come from, who handled it, when, why, and what is its hash. Every transfer is signed and timestamped. The record is what makes evidence admissible and, more practically, what lets you prove six months later that the image you are analyzing is the one you took.

Minimum fields: evidence ID, description, source device and serial, collector, collection time (UTC), hash algorithm and value, storage location, and a transfer log with signatures. Store the original image read-only and analyze a working copy.

---

<a id="common-tools"></a>

## 8. Understand common tools (triage and enrichment)

| Tool | Use |
| --- | --- |
| VirusTotal | Multi-engine file/URL/domain reputation |
| urlscan | Sandboxed browser rendering of a URL |
| urlvoid | Website reputation checks |
| any.run | Interactive sandbox with live behavior. Public submissions are visible to others; use a private plan or an isolated analysis for samples from confidential incidents |
| Joe Sandbox | Detailed automated malware analysis |
| WHOIS | Domain registration and infrastructure data |

**What VirusTotal actually aggregates.** VT runs a submitted file, URL, domain, or IP against dozens of independent antivirus engines, several sandboxes, and a set of static analyzers, and shows each engine's verdict alongside relations: what domains the sample contacted, what files it dropped, what other samples share its infrastructure, and passive DNS history.

Its limits matter more than its features:

- **Engines share signatures and heuristics.** Forty detections is strong evidence; three detections out of seventy often means one vendor's heuristic fired. The detection *names* are more informative than the count, because they tell you which family the engines think it is.
- **Novel malware scores zero.** A fresh sample with no prior distribution is exactly the case where you most need an answer and least likely to get one. Zero detections is not a clean verdict.
- **Results are a snapshot.** A file clean today may be detected tomorrow; a domain clean today may be weaponized next week.
- **False positives are common** on legitimate installers, cracked software, and admin tools - and attackers know it, which is why "only 2 engines detect it" is a common social-engineering talking point.

**What a sandbox can miss.** A sandbox executes the sample in an instrumented VM and reports behavior. Good malware checks whether it is in one:

- **Environment detection** - looking for analysis tools, a low CPU count, a small disk, a VM-specific driver, or an uptime measured in seconds.
- **Delayed execution** - sleeping for ten minutes, or waiting for a reboot, so a sandbox with a two-minute budget sees nothing.
- **User interaction gates** - requiring a click, a scroll, or a specific window before the payload runs.
- **Staged delivery** - the first stage does nothing but check in; the real payload arrives only from a live C2 that the sandbox cannot reach.
- **Geofencing and time gates** - refusing to run outside a target country or business hours.

This is why "sandbox says clean" is a data point, not a clearance.

**The operational security risk of public submission.** Uploading a file to a public service is a disclosure. The file leaves your control, may contain customer data, credentials, or internal documents, and is typically shared with the service's partners and, depending on terms, other customers. It can also alert the attacker: a paid threat-intelligence account can configure rules that notify them when a matching sample appears, so submitting a unique implant can tell the adversary that you found it. Check your organization's policy, prefer a private scanning tier, strip what you can, and when in doubt, analyze in your own lab first.

**Caution:** submitting files or URLs to public services can leak sensitive data to a third party and notify the attacker (via VT "livehunt" signals). Check your organization's policy first.

---

### Email authentication: SPF, DKIM, DMARC

SMTP does not check who sends a message. Three DNS-published checks add that, and they answer different questions:

- **SPF** lists the hosts allowed to send for a domain. The receiver checks the connecting IP against the list. It checks the envelope sender (`MAIL FROM`), not the `From:` header a user sees. Limit: ten DNS lookups per evaluation.
- **DKIM** signs headers and body with a private key. The public key sits in DNS under a selector. A valid signature proves the content was not altered and which domain signed it. It survives forwarding better than SPF.
- **DMARC** ties the two to the visible `From:` domain. It requires SPF or DKIM to *align* with that domain, then applies a policy (`none`, `quarantine`, `reject`) and sends reports to `rua`. DMARC is the only one of the three that addresses the header the user reads.

```dns
example.com.                  TXT "v=spf1 include:_spf.mail.example -all"
mail._domainkey.example.com.  TXT "v=DKIM1; k=rsa; p=<public key>"
_dmarc.example.com.           TXT "v=DMARC1; p=reject; rua=mailto:dmarc@example.com"
```

Roll DMARC out in stages: `p=none` with reports for a few weeks, then `quarantine`, then `reject`, fixing legitimate senders at each step. Spoofed mail against your domain should fail DMARC; that failure is also your detection signal.

<a id="threat-intelligence-and-osint"></a>

## 9. Basics of threat intel and OSINT

**OSINT** = Open-Source Intelligence: information from public sources, collected and analyzed for a purpose. The "intelligence" part is the analysis; a list of IPs is data, not intelligence.

### The intelligence cycle

1. **Direction** - decide what question you are answering. "Which actors target our sector?" is a question; "collect everything" is not.
2. **Collection** - gather from feeds, vendor reports, government advisories, OSINT, and your own telemetry.
3. **Processing** - deduplicate, translate, convert to a usable format, tag with confidence and date.
4. **Analysis** - turn it into a judgment: what does this mean for us, how likely is it, what would change our mind.
5. **Dissemination** - deliver it to the person who can act, in the form they can use. A 40-page report to a SOC analyst is not dissemination.
6. **Feedback** - did it help? If nobody used it, the direction step was wrong.

### The four levels

| Level | Audience | Question | Example |
| --- | --- | --- | --- |
| **Strategic** | Leadership | What are the trends and risks to the business? | Ransomware targeting our industry is increasing |
| **Tactical** | Detection engineers | How do adversaries operate? | This actor uses signed binary proxy execution |
| **Operational** | Hunters, IR | What campaign is active, and what infrastructure does it use? | A phishing campaign using a specific domain pattern |
| **Technical** | SOC, tooling | What exact indicator can I block or search for? | A file hash, an IP, a URI path |

**IOCs decay quickly; TTPs are more durable.** An IP address may be live for days. A domain may be registered for a week. A file hash is dead the moment the sample is rebuilt. A technique - "the actor uses `certutil` to download a payload" - stays true for years. This is the **pyramid of pain**: the higher you climb, the more the defender costs the attacker.

| Level | Indicator type | Attacker's cost to change |
| --- | --- | --- |
| Trivial | File hash | Recompile |
| Easy | IP address | New VPS |
| Annoying | Domain name | New registration |
| Challenging | Network/host artifact (user agent, registry key) | Change tooling |
| Tough | Tool | Rebuild the tool |
| Painful | **TTP** | Retrain people, rebuild process |

The practical consequence: block the hash because it is free, but build your detections around TTPs, because that is where the durability is. Map intel to ATT&CK so it becomes actionable ([05](./05-security-foundations.md#frameworks)).

### Passive recon on your own domain

You should know what the internet knows about you. This is legitimate, non-intrusive reconnaissance against your own assets - no scanning of third parties.

1. **WHOIS.** Registrar, creation date, expiry, registrant organization, name servers, and abuse contact. A domain registered last week that impersonates your brand is a phishing indicator. Check for lookalike domains (character substitution, different TLD) before someone reports them.
2. **DNS records.** `dig example.com ANY` and specific queries for `A`, `MX`, `TXT`, `NS`, `CNAME`. The `TXT` records tell you about SPF, DKIM, and DMARC, which is how you judge whether your domain can be spoofed. `dig axfr` against your own name server tests whether zone transfers are accidentally allowed - a misconfiguration that hands an attacker your entire internal namespace.
3. **Certificate transparency.** Every publicly trusted TLS certificate is published to CT logs. Searching `crt.sh` for `%.example.com` reveals subdomains you may have forgotten: `dev-`, `staging-`, `vpn-`, `old-`. This is the single highest-yield passive step, because certificates are issued for names that never appear in DNS indexes.
4. **Shodan / Censys.** These index internet-facing services by banner. Querying your own IP ranges shows what the internet sees: exposed RDP, an old Jenkins, a printer admin page, a database on 3306. Compare against your asset inventory; every difference is either an unknown asset or an exposed one.
5. **Breach and paste data.** Check whether corporate credentials appear in public breach corpora, which tells you whether to force resets and enforce MFA.

The output is not a list, it is a comparison: **what the internet sees versus what you think you have.** The gap is your attack surface.

---

**Previous:** [Part 1](./07-defensive-security-part-1-detection-and-hardening.md) · **Next:** [Part 3](./07-defensive-security-part-3-hunting-forensics-malware.md)
