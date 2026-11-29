# 07 - Defensive Security - Part 1 of 3: Detection and hardening

[07 - Defensive Security hub](./07-defensive-security.md) · **Part 1 of 3: Detection and hardening** · [Part 2](./07-defensive-security-part-2-incident-response-and-intel.md)

> Covers sections 1-5: IDS/IPS, hardening, logs, SIEM/SOAR, detection engineering.

**Why it matters.** Detection is only as good as the data behind it and the sensor that sees the traffic. This part explains what each control sees and misses, so you can read an alert critically rather than trust it.

**Before you start:** [03 part 1](./03-networking-knowledge-part-1-models-and-addressing.md) (addresses, ports) and [05 part 2](./05-security-foundations-part-2-cryptography.md) (TLS basics) make sections 1 and 3 easier.

---

<a id="ids-ips"></a>

## 1. Basics of IDS and IPS

An **IDS** (Intrusion Detection System) watches traffic or host activity and raises an alert. An **IPS** (Intrusion Prevention System) does the same inspection but sits in the path of the traffic and can drop what it dislikes. The difference is not the detection logic - it is whether packets still arrive when the sensor says no.

### Where a sensor sits, and what that costs you

| Placement | How it works | Sees | Cannot do |
| --- | --- | --- | --- |
| **SPAN port / TAP (out-of-band)** | Switch copies traffic to a monitoring port, or a physical tap splits the signal | A copy of everything that crosses that link | Block anything; drop under load |
| **Inline (in-band)** | Traffic physically flows through the device | The same traffic, in real time | Survive failure gracefully; keep up at line rate |
| **Host agent (HIDS)** | Software on the endpoint reads logs, file changes, process starts | Activity that never touches the network | See other hosts |

A **SPAN port** (Switched Port Analyzer, also called a mirror port) is the cheap option: configure the switch to copy traffic from a port or VLAN to the port where your sensor lives. It fails in three ways you should be able to name. First, a busy switch will drop mirrored frames under load, so the sensor misses traffic exactly when an attack is loudest. Second, a SPAN port only mirrors what the switch forwards - traffic between two virtual machines on the same hypervisor host may never reach a physical port. Third, misconfigured SPAN sessions silently mirror the wrong VLAN, and nobody notices until an incident.

An **inline** sensor sees everything because nothing gets past it, but it is now part of your availability chain. If it fails open you lose prevention; if it fails closed you lose the network. Production inline IPS deployments usually run in **fail-open** mode with a bypass NIC, and they are tuned conservatively because a false positive now means an outage, not a noisy ticket.

**What neither can see:** encrypted payload. If a user browses an HTTPS site, the sensor sees the destination IP, the port, the TLS handshake, and (unless Encrypted Client Hello is in use) the **SNI** hostname in the ClientHello. It does not see the URL path, the POST body, or the file that was downloaded. The same applies to any internal service using TLS. This is why "we have an IPS" is not a data-loss answer, and why **east-west** traffic (server to server inside the data center) matters: many organizations mirror only the perimeter, so lateral movement between internal hosts is invisible to the sensor.

### Sensor placement at a glance

```mermaid
flowchart LR
    I["Internet"] --> FW["Firewall"]
    FW --> IPS["Inline IPS<br/>sees and can block"]
    IPS --> SW["Core switch"]
    SW -. "SPAN or TAP copy" .-> IDS["IDS sensor<br/>sees and alerts only"]
    SW --> H["Hosts"]
```

### Signature, anomaly, and stateful detection

These are three different ways to decide that something is wrong. They fail in different ways.

**Signature-based** detection matches known bad patterns. A rule might look for the byte string `union select` in an HTTP query parameter, or a DNS query for a domain on a blocklist, or an SMB request with a specific malformed field. It is fast, cheap, explainable, and produces few false positives - and it is blind to anything it has not been told about. An attacker who changes one byte of a payload, or who uses a technique nobody has written a rule for, walks straight past.

Concrete example: a rule watches for an HTTP request whose URI contains `/wp-admin/admin-ajax.php` followed by a parameter containing `base64_decode`. A stock WordPress exploit trips it. The same attacker re-encoding the payload as `gzinflate` does not.

**Anomaly-based** detection builds a model of normal and flags deviation. The model can be statistical (this server normally sends 2 MB/hour outbound; today it sent 900 MB), behavioral (this user normally logs in from one country), or machine-learned. It can catch novel attacks, which is its whole appeal, and it generates false positives constantly because normal is not stationary - a backup job, a new hire, a product launch, a patch Tuesday all look like anomalies.

Concrete example: a workstation that has never initiated an SMB connection to another workstation starts doing so at 02:00. No signature exists for "SMB from workstation to workstation", but the baseline makes it stand out. The same alert fires the first time someone shares a folder with a colleague.

**Stateful protocol analysis** understands the protocol and checks whether the conversation obeys its own rules. It tracks TCP sequence numbers and connection state, parses HTTP and SMB and DNS, and flags things that are structurally impossible rather than merely unusual. A response arriving before its request, an HTTP body with a Content-Length that does not match, an SMB `Trans2` request with an oversized parameter count - these are protocol violations regardless of payload.

Concrete example: a TCP segment claiming to be part of an established session but carrying a sequence number far outside the window is either a broken stack or an injection attempt. Signature matching would need to know the exact bytes; stateful analysis just knows the math does not work.

| Method | Catches | Misses | False positive rate | Maintenance |
| --- | --- | --- | --- | --- |
| Signature | Known attacks, reliably | Anything new or slightly altered | Low | Constant rule updates |
| Anomaly | Novel behavior, insider drift | Attacks that look normal | High | Baseline retraining |
| Stateful | Evasion, protocol abuse | Anything protocol-legal | Low-medium | Parser updates |

Real deployments use all three, and the mature ones layer them: stateful analysis reassembles the stream, signatures run against the reassembled stream, and anomaly scoring adjusts the alert priority.

### How attackers evade a network sensor

Knowing the evasions tells you what your sensor's blind spots actually are.

- **Fragmentation and overlap.** Split the attack string across IP fragments or TCP segments. A naive sensor that inspects each packet independently sees harmless halves; a good sensor reassembles first. Overlapping fragments with conflicting data are the classic IDS evasion, because the sensor and the target may choose different bytes to trust.
- **Encryption.** Put the payload in TLS. The sensor is reduced to metadata. Defenders answer with TLS inspection (a man-in-the-middle proxy with its own certificate authority, which breaks certificate pinning and creates its own privacy problem), or with endpoint telemetry instead of network telemetry.
- **Living off the land.** Use tools that already exist: `powershell.exe`, `certutil.exe`, `wmic.exe` (deprecated since Windows 10 21H1 and being removed by Microsoft, so expect attackers to shift to PowerShell CIM cmdlets for the same job), `rundll32.exe`, `bitsadmin.exe`. There is no malicious binary to signature, only a legitimate one with unusual arguments.
- **Protocol tunneling.** DNS, ICMP, and HTTPS are almost always allowed outbound. Command and control over DNS TXT records looks like DNS.
- **Slow and low.** One connection every ten minutes, one host per day. Threshold-based rules never trip.
- **Polymorphic payloads.** Re-encode the same exploit each time so the byte signature changes.

### Tuning: a real workflow

The gap between "we installed Snort" and "we run an IDS" is tuning. A workflow that works:

1. **Measure before you change anything.** Pull the top 20 firing rules by volume over 30 days. In most environments a handful of rules produce most of the noise.
2. **Classify each one.** For the top rule, sample 20 alerts and label them: true positive, benign but expected (a vulnerability scanner), or true false positive (the rule is wrong).
3. **Fix the rule before you suppress it.** If a rule fires on your own scanner, the correct fix is often a rule condition excluding the scanner's source IP, not disabling the rule globally. Suppression by source is narrow; disabling is permanent blindness.
4. **Write the exception with an expiry.** `suppress gen_id 1, sig_id 1000001, track by_src, ip 10.20.9.15` with a ticket that says "re-evaluate in 90 days". Exceptions without expiry become permanent.
5. **Test against replay.** Keep a pcap library of known-malicious and known-benign traffic. After tuning, replay both. The malicious set must still alert; the benign set must be quieter. This is the step people skip, and it is why tuned sensors quietly stop detecting.
6. **Watch the detection rate, not just the alert rate.** If a rule's volume drops to zero, ask whether it was tuned or broken.

The failure mode to avoid is **alert fatigue by accumulation**: every week someone suppresses the loudest rule, and after a year the sensor is quiet and nobody remembers why.

### Honeypots

A **honeypot** is a decoy system with no legitimate purpose. Anything that touches it is, by definition, unexpected - which gives you an extremely low false-positive signal. A **honeynet** is a small network of them.

| Type | Interaction | What it gives you |
| --- | --- | --- |
| **Low-interaction** | Emulates a few services, no real OS | Cheap, safe, catches scanning and automated worms |
| **High-interaction** | A real OS with real vulnerabilities | Full attacker behavior, but now you must contain a real compromised host |
| **Honeytoken** | A fake credential, file, or AWS key | Fires when stolen data is *used*, which is the earliest reliable sign of credential theft |

The value is in the alert, not the trap: a login attempt against a service account that exists only as a decoy is a high-confidence signal that someone is credential-stuffing or already inside. The risk is legal and operational - a high-interaction honeypot is an attractive pivot point, so it must be segmented and monitored like a hostile network, and you must be sure it cannot be used to attack third parties.

---

<a id="hardening-concepts"></a>

## 2. Understand hardening concepts

**Hardening** means reducing attack surface and fixing insecure defaults. The mental model: every service, port, account, and permission is a door. Hardening is closing the ones nobody uses, locking the ones that stay open, and putting an alarm on the ones that matter.

| Area | Controls | Attack it prevents |
| --- | --- | --- |
| Network | MAC-based / NAC-based access control, port blocking, ACLs, sinkholes, DMZ, segmentation ([05](./05-security-foundations.md#defense-in-depth)) | Rogue devices, lateral movement, scanning, C2 callback |
| Identity | Group Policy, least privilege, remove local admin, MFA ([05](./05-security-foundations.md#mfa)) | Credential theft, privilege escalation, persistence |
| Patch | Patch management, vulnerability scanning ([below](./07-defensive-security-part-3-hunting-forensics-malware.md#vulnerability-management)) | Exploitation of known vulnerabilities |
| Endpoint | Endpoint security, EDR, DLP, firewall, application control | Malware execution, data theft, unapproved software |
| Wireless | WPA3, disable WPS, 802.1X/EAP, EAP vs PEAP, management frame protection | Rogue APs, handshake capture, credential theft |

Each row is worth understanding as an attack, not a checkbox.

### Network access control: MAC-based vs NAC-based

These two get confused because both are about "who can plug in".

**MAC-based access control** decides based on the device's MAC address. On a switch you configure port security; on a wireless controller you keep an allowlist of MACs. It prevents the casual case: a random laptop plugged into a wall jack in a conference room gets no network. It does not prevent a determined attacker, because a MAC address is trivially spoofed (`macchanger -m` on Linux, or a registry edit on Windows) and is broadcast in the clear on wireless. Treat MAC filtering as a speed bump and a way to keep honest people honest, not as a security boundary.

**NAC (Network Access Control)** decides based on *identity and posture*, usually via **802.1X**. The device runs a **supplicant** that authenticates to the switch or access point (the **authenticator**), which relays the credential to a **RADIUS server** (the authentication server). Until authentication succeeds, the port is in a quarantine VLAN with access to nothing but the remediation server.

The practical difference: with MAC-based control, a stolen laptop with a cloned MAC is inside. With 802.1X, the attacker needs the user's credential or certificate, and the RADIUS server can also check that the device is patched, running EDR, and domain-joined before granting the production VLAN. That posture check is the real value - it turns "is this device allowed?" into "is this device healthy?".

802.1X also has a fallback called **MAB (MAC Authentication Bypass)**, used for printers and cameras that cannot run a supplicant. It sends the MAC address to RADIUS as both username and password. This is convenient and it re-opens the spoofing hole, which is why MAB is normally restricted to specific ports in specific VLANs.

**Port security** on a switch limits how many MAC addresses may appear on a port and what happens on violation: `protect` (silently drop), `restrict` (drop and log), or `shutdown` (err-disable the port). It stops MAC flooding attacks, where an attacker fills the switch's CAM table so it fails open and behaves like a hub, and it stops a user from daisy-chaining an unauthorized switch. The usual setting is one or two MACs per access port with `restrict`, because `shutdown` on a user port means a support ticket every time someone docks a laptop.

**Sinkholes** are the opposite of blocking. A DNS sinkhole answers queries for known-malicious domains with an internal address you control, usually a logging server. The malware thinks it resolved its C2 domain and connects to you instead, which gives you an alert and a record of which hosts are infected - far more useful than a silent NXDOMAIN. A **BGP sinkhole** does the same at internet scale for IP ranges. The gotcha: a sinkholed host is still infected, and if you sinkhole a domain that a legitimate business process depends on, you break it.

**Group Policy Objects (GPOs)** are the mechanism Windows domains use to push configuration to every machine and user. From a hardening perspective a GPO is how you make a setting true everywhere at once, and how you prove it. Typical security GPOs:

- Disable SMBv1, LLMNR, and NBT-NS (kills the name-resolution poisoning that enables relay attacks).
- Remove local administrator rights from standard users; use **LAPS** so each machine has a unique local admin password instead of one shared password.
- Enforce Windows Defender Firewall on all profiles, with inbound deny by default.
- Set audit policy so 4624, 4625, 4688, and 4720 actually get logged (a huge amount of "we have no logs" is really "auditing was off").
- Restrict macros in Office documents downloaded from the internet.
- Configure BitLocker and require TPM.

The gotcha: GPO is powerful and blunt. A badly scoped GPO applied at the domain root can lock out every administrator at once, and `gpresult /h report.html` is how you find out which policy actually won.

**Jump servers** (bastion hosts) are hardened machines that are the only path into a restricted network segment. Administrators log in to the jump server, then connect onward from there. The point is twofold: you collapse hundreds of admin paths into one, and you put all administrative activity in one place where you can record sessions, require MFA, and alert on anything unusual. Direct RDP from a user workstation to a production server defeats the purpose, so the control only works if firewall rules make the jump server the *only* route.

**Application allowlisting** inverts the usual model: instead of blocking known-bad programs, you permit known-good ones and block everything else. Windows implements this with **AppLocker** or **Windows Defender Application Control (WDAC)**; Linux with SELinux or AppArmor policies. Rules can match a file path (weak, an attacker can write there), a file hash (precise, breaks on every update), or a publisher signature (the usual balance). Allowlisting is the single most effective control against ransomware and commodity malware, because a payload that cannot execute cannot encrypt anything - and it is also the control most likely to cause a business outage if you deploy it without a audit-only phase first.

**Patching cadence** is a risk-tiered schedule, not "monthly". A workable tiering:

| Tier | Examples | Target |
| --- | --- | --- |
| Emergency | Actively exploited, internet-facing, remote code execution | Hours to a few days |
| Critical | Internet-facing but not yet exploited | Days to two weeks |
| Standard | Internal servers and workstations | Monthly cycle |
| Deferred | Isolated lab, appliance with vendor constraint | Quarterly, with compensating control |

The cadence matters as much as the patch. A vulnerability that is exploited within days of disclosure is not fixed by a monthly cycle, and an appliance you cannot patch needs a compensating control (network restriction, WAF rule) written down and owned.

### Wireless: why the standards changed

Wireless security is a sequence of broken designs and the fixes for them, and the failures are instructive.

**WEP** used RC4 with a 24-bit initialization vector (IV) and a CRC32 integrity check. Three problems killed it. The IV space is tiny, so IVs repeat on a busy network within hours. The RC4 key schedule leaks information about the key when related IVs are used (the FMS attack), so collecting enough unique IVs lets you recover the key statistically. And the integrity check is a CRC, which is linear - an attacker can modify ciphertext and recompute a valid CRC without the key. WEP is broken in minutes with consumer tools; there is no configuration that makes it safe.

**WPA** was an interim fix that kept RC4 but added **TKIP**, which changes the key per packet and adds a stronger integrity check (MIC). It bought time and it is now deprecated; TKIP has its own weaknesses.

**WPA2** replaced RC4 with **AES-CCMP** and introduced the **4-way handshake**. Understanding this handshake explains most wireless attacks:

1. The access point sends a random value, **ANonce**.
2. The client generates its own random value, **SNonce**, and sends it with a message integrity code.
3. The AP sends the group key and a MIC.
4. The client confirms and both install the keys.

Both sides derive a **PTK** (pairwise transient key) from the **PMK** (derived from the passphrase in personal mode, or from the 802.1X authentication in enterprise mode), both nonces, and both MAC addresses. The session key itself never crosses the air.

That design is sound, but it means an attacker who captures the handshake can take it home and run an **offline dictionary attack**: guess a passphrase, derive the PMK, derive the PTK, check the MIC. The network is not touched during the guessing, so rate limiting does not help. The defense is passphrase entropy - a long random passphrase, not `CompanyWiFi2024`. A related attack captures a **PMKID** from a single frame, which skips the handshake capture entirely and makes the offline attack easier to start.

**KRACK** (Key Reinstallation Attacks) exploited the handshake's retransmission logic. Because 802.11 is lossy, the protocol allows retransmitting message 3, and a client that accepts a retransmitted message 3 will reinstall the same key and reset its packet number and nonce. Reusing a nonce with the same key breaks the stream cipher guarantees. The fix was a client and AP patch, not a new standard - which is the lesson: protocol state machines are attack surface, and "it uses AES" is not the same as "it is safe".

**WPA3** replaces the pre-shared key handshake with **SAE** (Simultaneous Authentication of Equals, the "Dragonfly" handshake). SAE is a password-authenticated key exchange: each guess requires an active exchange with the AP, so offline dictionary attacks against a captured handshake no longer work, and the session gets **forward secrecy** - a later passphrase compromise does not decrypt past traffic. WPA3 also mandates **management frame protection**, which brings us to the next point.

**Management frame protection (802.11w, MFP)** authenticates the control frames that manage a connection: deauthentication, disassociation, and action frames. Without it, anyone with a wireless card can send a spoofed deauth and knock every client off the network, which is the setup step for an **evil twin** attack - a rogue AP with the same SSID that clients then join. With MFP, forged deauths are rejected. This is why "why did everyone's Wi-Fi drop?" is a security question, not just an IT one.

**WPS** (Wi-Fi Protected Setup) was designed to let users join a network with an 8-digit PIN instead of a passphrase. The PIN is validated in two halves, so an attacker needs roughly 11,000 guesses rather than 100 million, and many implementations do not rate-limit properly. **Pixie Dust** attacks go further and recover the PIN offline from a single exchange on vulnerable chipsets. WPS bypasses the entire passphrase strength argument, so the correct setting is off.

**EAP, PEAP, and EAP-TLS** are the enterprise authentication options, and the distinctions matter because they are where evil twin attacks succeed.

- **EAP** is a framework, not a method. It defines the envelope that carries authentication messages between supplicant and RADIUS server; the specific method fills in the contents.
- **EAP-TLS** uses certificates on both sides: the client proves identity with a client certificate, and the server proves identity with a server certificate. There is no password to phish or crack. It is the strongest option and the most operationally expensive, because every device needs a certificate.
- **PEAP** wraps the inner authentication in a TLS tunnel. The server presents a certificate; inside the tunnel the client sends a username and password, classically **MSCHAPv2**. The tunnel protects the credential exchange from eavesdropping.
- The PEAP weakness: the client must *validate* the server certificate. If it does not, an attacker stands up a rogue AP with a self-signed certificate, the client connects anyway, and the MSCHAPv2 exchange inside the tunnel yields a challenge-response that can be cracked offline. Configuring clients to validate a specific CA and server name is not optional hardening - it is the control that makes PEAP safe. **EAP-TTLS** has the same shape with different inner methods.

### Host firewalls and OS hardening

A network firewall protects the edges. A **host firewall** protects each machine from the machines beside it, which is the path lateral movement takes once a network boundary is crossed. Its default for inbound traffic should be deny, with rules written per program or port and per network profile (domain, private, public). Check the effective rules, not only the rule names: a permissive rule on any profile is enough to expose a service.

**OS hardening** is the removal of everything the machine does not need: unused services, legacy protocols (SMBv1 and NTLMv1 should be disabled), guest and default accounts, unnecessary admin rights, and unpatched software. Start from a published baseline such as the CIS Benchmark for your OS, record the deviations you accept, and re-check after each major update, because updates can re-enable settings.

### Endpoint security terms

| Term | Meaning | What it actually does |
| --- | --- | --- |
| Antivirus | Signature-based malware detection | Scans files against known-bad patterns and hashes |
| Antimalware | Broader: behavior, heuristics, reputation | Adds runtime behavior monitoring and cloud reputation |
| EDR | Endpoint Detection & Response: telemetry, behavior detection, isolation, rollback | Records process/file/network events, detects patterns, allows remote response |
| DLP | Data Loss Prevention: block sensitive data leaving the org | Classifies content and enforces policy on movement |
| Firewall / Next-gen firewall | Stateful filtering + app awareness, IPS, threat intel | Tracks connections and inspects application identity |
| HIPS / NIDS / NIPS | Host/network prevention and detection (see [section 1](#ids-ips)) | - |
| Host-based firewall | Local firewall on the endpoint (iptables, Windows Defender Firewall) | Per-host allow/deny on inbound and outbound |
| Sandboxing | Run suspicious files in an isolated environment | Detonation with no risk to production |
| Jump server | Hardened single entry point to a restricted network | Centralized, recorded admin access |
| ACLs | Explicit allow/deny lists on objects and networks | The primitive every other control is built from |

**How antivirus signature scanning works, and why it fails.** A classic scanner holds a database of patterns: file hashes for known samples, byte sequences for known families, and sometimes heuristic rules for suspicious structure. On access or on schedule it reads the file, computes a hash, and compares. The whole model assumes the malware has been seen before and that its bytes are stable.

It fails against new malware for structural reasons. A unique hash only matches that exact file, so repacking or recompiling defeats it. Byte signatures are defeated by a single changed instruction, by encryption, or by a packer that unpacks only in memory. **Fileless** attacks never write a file at all - they run in memory via PowerShell, WMI, or a reflective loader - so there is nothing to scan. And the update window is a real gap: a sample seen at 09:00 is not in the database until the vendor publishes, which may be hours later. This is why AV is a baseline, not a strategy, and why the modern stack pairs it with behavior monitoring, allowlisting, and EDR.

**How EDR collects telemetry and what response actually does.** An EDR agent installs a kernel driver and user-mode components that hook process creation, image loads, file writes, registry changes, network connections, and script execution. It enriches each event with the process tree (who spawned whom, with what command line, under what user) and ships it to a console or cloud backend. Detection happens on the endpoint for known-bad behavior and in the backend for correlation across the fleet.

Two response actions get oversold, so know what they are:

- **Network isolation** pushes a host firewall rule that blocks all traffic except the EDR management channel. The machine stays powered on and keeps its memory, so the attacker loses command and control but you keep the evidence. This is why isolation is preferred over shutdown for a suspected compromise.
- **Rollback / remediation** reverts changes the EDR recorded: quarantines files it saw written, deletes registry keys, kills processes. It is not a time machine. It cannot undo a credential that was already used, data that was already exfiltrated, or a change made before the agent was installed or while it was bypassed. Treat rollback as cleanup, not recovery - reimage when you need certainty.

**How DLP classifies data.** DLP needs to know what "sensitive" means before it can stop it leaving. The common methods, in increasing sophistication:

- **Pattern matching** - regular expressions for credit card numbers, national ID formats, phone numbers, with checksum validation (a Luhn check on card numbers) to cut false positives.
- **Keywords and dictionaries** - "confidential", "acquisition", project codenames.
- **Document fingerprinting** - hash the sensitive documents, then detect any fragment of them leaving.
- **Exact data matching** - compare against a database of specific records, such as a customer list.
- **Labels and classification** - the document carries its own sensitivity label (Microsoft Purview, for example), and policy follows the label.
- **Machine learning** - trained classifiers for categories like source code or medical records.

Enforcement points are endpoint (block copy to USB), network (block upload to personal webmail), and cloud (block sharing a file externally). The gotcha is that DLP is a policy problem wearing a technology costume: if the business has not defined what is sensitive, the tool will either block too much and get switched off, or too little and provide false comfort.

**How a next-gen firewall differs from a stateful one.** A **stateful firewall** keeps a connection table: it allows the reply to an outbound connection because it saw the outbound connection start, and it filters on the five-tuple (source IP, destination IP, source port, destination port, protocol). That is genuinely useful and it is also blind to what the connection *is*. Port 443 is 443 whether it carries HTTPS, SSH over TLS, or a reverse shell.

A **next-gen firewall (NGFW)** adds identity and application awareness on top of that state. It identifies the application (this is not "port 443", it is "Google Drive upload" or "Tor"), associates traffic with a user via directory integration, decrypts TLS for inspection where policy allows, applies IPS signatures and URL categories, and can send unknown files to a sandbox. The practical consequence: you can write a rule that says "engineering may use Salesforce, nobody may use personal file-sharing, and no one may use remote-access tools except IT", and enforce it by application rather than by guessing ports. The cost is complexity, TLS inspection overhead, and the certificate-management problem that comes with breaking encryption.

---

<a id="logs"></a>

## 3. Learn how to find and use logs

A log is a record that something happened. Every investigation is really a search through records for the one that explains the others.

| Log source | What it tells you | Where |
| --- | --- | --- |
| Event Logs (Windows) | Logons, process creation, policy changes | Event Viewer, `Get-WinEvent` |
| Syslogs | Device and Unix application messages | `/var/log`, syslog server |
| Netflow / IPFIX | Who talked to whom, when, how much | Router/switch exports |
| Packet captures | Full traffic detail | Wireshark, tcpdump |
| Firewall logs | Allowed/denied flows, NAT translations | Firewall/SIEM |
| DNS logs | Name resolution requests | Resolver, AD DNS, passive DNS |
| Cloud audit logs | API calls, IAM changes | CloudTrail, Azure Activity, GCP Audit |
| EDR telemetry | Process trees, file/module events | EDR console |

### The anatomy of a log event

Almost every log line, in every format, carries the same five things:

1. **Timestamp** - when, ideally with a timezone and millisecond precision.
2. **Source** - which host, service, or application emitted it.
3. **Event identifier** - what kind of event (an ID number, a message code, a severity).
4. **Actor** - who or what caused it (user, process, IP).
5. **Fields** - the details specific to that event.

Everything else is formatting. Once you can decompose a line into those five, you can read an unfamiliar log format in about a minute.

**An annotated Windows 4624 (successful logon):**

```text
EventID              4624
UtcTime              2026-03-04 14:22:07.418
SubjectUserSid       S-1-5-18
SubjectUserName      WS-0421$
SubjectDomainName    CORP
TargetUserSid        S-1-5-21-8823-1147
TargetUserName       svc_backup
TargetDomainName     CORP
LogonType            3
LogonProcessName     NtLmSsp
AuthenticationPackage NTLM
WorkstationName      WS-0421
IpAddress            10.20.4.77
IpPort               51544
ProcessId            0x0
ProcessName          -
ImpersonationLevel   Impersonation
```

| Field | What it tells you | Why you care |
| --- | --- | --- |
| `EventID` 4624 | A logon succeeded | The event type |
| `UtcTime` | When, in UTC | Your only reliable correlation key |
| `SubjectUserName` | The account that *requested* the logon | `WS-0421$` is a machine account, so the request came from that computer |
| `TargetUserName` | The account that was *logged on as* | `svc_backup` - a service account being used interactively is a red flag |
| `LogonType` | 2 interactive, 3 network, 5 service, 10 RDP, 9 explicit credentials | Type 3 from a workstation is normal file share access; type 3 to a domain controller from a workstation may be credential theft |
| `LogonProcessName` | Which subsystem handled it (`NtLmSsp`, `Kerberos`, `Advapi`) | `NtLmSsp` means NTLM, not Kerberos |
| `AuthenticationPackage` | `NTLM` or `Kerberos` | NTLM in a Kerberos-only environment suggests a downgrade or a relay |
| `WorkstationName` / `IpAddress` / `IpPort` | Where the logon came from | The pivot point of your timeline |
| `ProcessId` / `ProcessName` | Which process requested it, when available | `-` and `0x0` mean the request came from the network stack, not a local process |
| `ImpersonationLevel` | How much the thread may act as the target | `Impersonation` is normal for network logons; `Delegation` is worth a second look |

Read together: a machine account on `WS-0421` authenticated with NTLM as `svc_backup` over the network to this host. If `svc_backup` is a backup service that should only run from a server, this is the event you build a detection on.

**An annotated Linux sshd line:**

```text
2026-03-04T14:31:52.117Z web01 sshd[28471]: Failed password for invalid user admin from 203.0.113.44 port 51224 ssh2
2026-03-04T14:32:09.402Z web01 sshd[28502]: Accepted publickey for deploy from 203.0.113.44 port 51230 ssh2: RSA SHA256:9xQ2...
```

| Token | Meaning | What it tells you |
| --- | --- | --- |
| `2026-03-04T14:31:52.117Z` | ISO 8601 UTC timestamp | The `Z` means UTC; without it you must know the host's timezone |
| `web01` | Hostname | Which machine, once you trust the syslog relay |
| `sshd[28471]` | Process and PID | Same PID across lines = same connection; changing PIDs = separate attempts |
| `Failed password` / `Accepted publickey` | Event type | The outcome |
| `for invalid user admin` | The username tried, and whether it exists | `invalid user` means the account is not real - this is guessing, not a valid credential |
| `for deploy` | A real account | `deploy` succeeding is the event that matters |
| `from 203.0.113.44` | Source IP | The actor's address, possibly a proxy |
| `port 51224` | Source port | Changes per connection; useful for grouping |
| `ssh2` / `RSA SHA256:...` | Protocol version and key fingerprint | Compare the fingerprint to the known key for that account |

Read together: the same source IP failed as a nonexistent user, then succeeded 17 seconds later with a public key as `deploy`. Either an administrator fat-fingered a username and then used the right key, or the failures were noise and the key is the real story. Either way, the key fingerprint is what you verify.

**Key Event IDs (Windows):** 4624 logon, 4625 failed logon, 4634 logoff, 4672 special privileges, 4688 process creation, 4720 user created, 4732 group membership change, 7045 service installed. With Sysmon add 1 (process), 3 (network), 11 (file create), 22 (DNS).

Two of these deserve emphasis. **4672** fires when an account is granted administrative privileges for a session - it is how you spot a normal user who somehow got admin. **7045** fires when a new service is installed, which is a favorite persistence mechanism, and it fires on the *installation*, before the service ever runs. **4688** is only useful if command-line auditing is enabled, because without the command line you know a process started but not what it was told to do.

### Flows, packets, and full captures

These three are often conflated and they answer different questions.

| Data type | Contains | Volume | Answers |
| --- | --- | --- | --- |
| **Netflow / IPFIX** | Connection metadata: 5-tuple, start/end time, bytes, packets, TCP flags | Very small | Who talked to whom, when, how much, how often |
| **Packet capture (headers)** | Full packet headers, no payload (snaplen truncated) | Medium | Protocol behavior, flags, retransmissions, timing |
| **Full packet capture** | Complete packets including payload | Very large | Exactly what was sent - credentials, files, commands |

**Netflow** is exported by routers and switches: for each connection they emit a record like "10.20.4.77:51544 → 10.20.9.30:445, TCP, 14:22:07 to 14:26:41, 4.2 MB, 3,110 packets". It is cheap enough to keep for months, which makes it the best tool for the question "did this host ever talk to that address, and when did it start?". It cannot tell you what was said.

**Packet capture** with a truncated snaplen (say 96 bytes) gives you headers only: enough for TCP analysis, TLS handshake metadata, and DNS questions, at a fraction of the storage. **Full packet capture** keeps everything and is the only way to recover a file that was downloaded or a password sent in cleartext - and it is also the data set most likely to contain regulated personal data, so retention and access need policy.

### Why UTC matters

Every log source has an opinion about time. Windows writes local time in the event viewer display but stores UTC internally. Linux syslog writes local time by default. Network devices often write local time with no offset at all. Cloud providers write UTC. Add daylight saving transitions and you get a one-hour hole where events appear out of order, and a two-hour hole across time zones.

The rule: **normalize everything to UTC at ingestion, and keep the original timestamp alongside it.** Then when a user says "it happened around 3", you know which 3 you are looking for. NTP matters for the same reason ([03](./03-networking-knowledge-part-2-services-and-protocols.md#functions-of-each)): a host whose clock is four minutes off will place its events in the wrong order relative to every other host, and four minutes is enough to make a causal chain look impossible.

### Building a timeline

A timeline is a sorted list of events from multiple sources, with enough context that a reader can follow the story. The method:

1. **Define the window.** Start slightly before the first suspicious event and end after the last known activity. Too wide and the signal drowns.
2. **Pick the pivot.** Usually one entity: a user, a host, an IP, or a file hash.
3. **Collect from every source that records that pivot.** EDR, Windows events, DNS, proxy, firewall, VPN, email gateway, cloud audit.
4. **Normalize** to UTC and to a common field set: timestamp, source, host, user, action, detail.
5. **Sort ascending** and read it as a narrative. Gaps are as informative as events - a fifteen-minute gap in EDR telemetry on a host that should be reporting constantly is a finding.
6. **Annotate** each entry with what it means and whether it is confirmed or inferred. The annotation is the analysis; the sort is just mechanics.
7. **State the confidence level** for each conclusion and the evidence that would change your mind.

**Correlation habit:** always align timestamps to UTC, then build a timeline: first suspicious event → lateral movement → exfiltration. The first event is rarely the first event - it is the first one you can see.

---

<a id="siem-soar"></a>

## 4. SIEM and SOAR

A **SIEM** (Security Information and Event Management) collects logs from everywhere, makes them searchable, and runs rules over them. A **SOAR** (Security Orchestration, Automation and Response) platform takes the resulting alerts and executes a workflow: enrich, decide, act, document.

| System | Role | Fails when |
| --- | --- | --- |
| **SIEM** | Collect, normalize, correlate, alert, retain logs for search/compliance | Nobody writes good rules, or nobody tunes them |
| **SOAR** | Run playbooks, enrich alerts, take automated actions | It automates a process nobody defined |

Common platforms: Splunk, Microsoft Sentinel, Elastic Security, Wazuh (open source), QRadar, Chronicle.

### The pipeline, concretely

```mermaid
flowchart LR
    A[Sources] --> B[Collector / agent]
    B --> C[Parsing]
    C --> D[Normalization]
    D --> E[Enrichment]
    E --> F[Correlation]
    F --> G[Alert]
    G --> H[Triage]
    H --> I[Case + response]
```

**Ingestion.** Data arrives by agent (forwarder on the host), by syslog (network devices push UDP 514 or TLS 6514), or by API pull (cloud audit logs, SaaS). This is where volume is decided, and volume is what you pay for. A single verbose firewall can out-produce every server in the estate.

**Parsing.** The raw line is split into fields. `"2026-03-04T14:31:52Z web01 sshd[28471]: Failed password for invalid user admin from 203.0.113.44 port 51224"` becomes `time`, `host`, `process`, `pid`, `action`, `user`, `src_ip`, `src_port`. Parsing failures are silent and expensive: an unparsed field means every rule that depends on it never fires, and the log still looks present in the console.

**Normalization.** Different vendors name the same concept differently: `src_ip`, `source_address`, `client_ip`, `SourceIP`. Normalization maps them to one schema - Splunk's **Common Information Model (CIM)**, Elastic's **ECS**, or the newer **OCSF** - so a rule can be written once. This is the least glamorous and most important step in the pipeline.

**Enrichment.** The event is joined with context: which asset is this IP, who owns it, is it internet-facing, is the hash on a threat feed, is the user in HR. Enrichment is what turns "connection to 198.51.100.9" into "connection from the CFO's laptop to a known C2 address".

**Correlation.** Rules combine events across time and sources: five failed logons then a success from the same IP; a process creation followed by an outbound connection within 30 seconds; a new local admin account followed by a logon. Correlation is where the SIEM earns its cost, and where badly written rules generate the noise that kills the program.

**Alerting.** The rule produces an alert with a severity, an owner, and a link to a playbook. An alert with no owner is a dashboard, not a detection.

**Retention.** Logs live in tiers: hot (searchable, expensive, weeks), warm (compressed, months), cold (archive, years, for compliance). Retention requirements usually come from legal or regulatory obligations, not from detection needs.

### One detection, in SPL

The detection: **five or more failed logons from one source IP, followed by a successful logon from that same IP.**

```spl
index=wineventlog (EventCode=4625 OR EventCode=4624) earliest=-1h
| eval outcome=if(EventCode=4625,"fail","success")
| sort 0 + _time
| streamstats window=20 global=f count(eval(outcome="fail")) as fails_by_ip by src_ip
| where outcome="success" AND fails_by_ip >= 5
| table _time, src_ip, user, fails_by_ip
```

The clause-by-clause walkthrough and the equivalent Microsoft Sentinel (KQL) query are in [Appendix D](./appendix-d-query-syntax.md).

Both queries answer the same question and both have the same weakness: a legitimate user who mistypes a password five times and then succeeds will match. That is why the rule needs either a higher threshold, an exclusion for known service accounts, or enrichment that checks whether the source IP is internal.

### What SOAR should and should not automate

SOAR is a workflow engine with integrations. The value is consistency and speed on the parts of triage that are mechanical.

**Good automation:**

- Enrich: look up the hash in VirusTotal, the IP in WHOIS and your asset database, the user in the directory. Assemble context before a human looks.
- Correlate: pull all events for the host for the last 24 hours and attach them to the case.
- Notify: open a ticket, page the on-call analyst, post to the incident channel.
- Contain the reversible: disable a compromised account, force a session revoke, isolate a host with EDR, block a domain at the proxy.
- Document: timestamp every action into the case so the timeline writes itself.

**Bad automation, and why:**

- **Destructive actions without approval.** Deleting a mailbox, wiping a host, or closing a case based on one signal. Automation has no judgment about context, and the cost of being wrong is unrecoverable.
- **Broad blocking.** Auto-blocking an IP that turns out to be a shared CDN or a cloud provider range takes down legitimate business traffic. Block at the narrowest scope that works, and prefer blocking a domain or a hash over a /16.
- **Auto-closing alerts.** "Closed as benign" by a rule that has never been validated teaches the organization to ignore the rule.
- **Automating the decision instead of the work.** The point of SOAR is to give the analyst more time to think, not to remove the thinking.

A good rule of thumb: automate anything you would be comfortable doing unattended at 3 a.m. on your own laptop, and require a human for anything you would want a second opinion on.

---

<a id="detection-engineering"></a>

## 5. Detection engineering (practical)

Detection engineering is the discipline of turning an idea about attacker behavior into a rule that fires reliably, rarely, and usefully. It is a lifecycle, not a one-time act.

**The lifecycle:**

1. **Hypothesis.** State the behavior precisely: "An attacker with a foothold may dump credentials from LSASS memory to move laterally."
2. **Data source.** Ask what would record it. LSASS access is recorded by Sysmon Event ID 10 (process access) with `TargetImage` and `GrantedAccess`. Is Sysmon deployed? Is that event type enabled? If the answer is no, the detection does not exist yet - the work is to enable the log, not to write the query.
3. **Query.** Write the logic against real field names.
4. **Test.** Generate the behavior in a lab and confirm the rule fires. Then run the rule against 30 days of production data and confirm it does not fire constantly.
5. **Tune.** Add exclusions for known-good tooling, tighten the logic, set the severity.
6. **Deploy.** Put it in the SIEM with an owner, a severity, and a linked playbook.
7. **Monitor.** Track volume and true-positive rate. A rule that never fires may be broken; a rule that fires 400 times a day is not a detection, it is background noise.

Example Sigma rule for suspicious LSASS access:

```yaml
title: LSASS Memory Access
id: 0f0d3c1a-1111-4a7f-9c00-000000000001
status: test
logsource:
  product: windows
  category: process_access
detection:
  selection:
    TargetImage|endswith: '\lsass.exe'
    GrantedAccess|contains:
      - '0x1010'
      - '0x1410'
  condition: selection
level: high
tags:
  - attack.credential-access
  - attack.t1003.001
falsepositives:
  - Legitimate security tooling
```

Field by field:

| Field | Meaning |
| --- | --- |
| `title` | Human-readable name, shown in the alert |
| `id` | A UUID that stays stable when the rule is edited, so you can track versions and map to a detection-as-code repository |
| `status` | Maturity: `test`, `experimental`, `stable`, `deprecated`. Tells a consumer whether to trust it |
| `logsource.product` | Which telemetry family. `windows` means Windows event data; a converter uses this to decide which index or table to query |
| `logsource.category` | The event class within that product. `process_access` maps to Sysmon Event ID 10. This is what makes the rule portable across backends |
| `detection.selection` | A named block of field matches. All conditions inside one block are ANDed together |
| `TargetImage\|endswith` | The field modifier. `endswith` matches the tail of the string, so it catches `C:\Windows\System32\lsass.exe` without hardcoding the path |
| `GrantedAccess\|contains` | `contains` does a substring match. The listed values are access masks that include `PROCESS_VM_READ` - the permission needed to read LSASS memory |
| `condition` | How the selection blocks combine: `selection`, `selection1 and not filter`, `1 of them` |
| `level` | Severity: `informational` through `critical` |
| `tags` | ATT&CK mapping. `attack.t1003.001` is OS Credential Dumping: LSASS Memory, which lets the rule appear in coverage reports |
| `falsepositives` | Documented known-benign causes. This is documentation for the analyst, not an exclusion mechanism |

**How Sigma becomes a backend query.** Sigma is a vendor-neutral format; a converter (pySigma, or the older `sigmac`) reads the YAML and emits a query for a specific backend. The `logsource` selects the target index, the field modifiers become backend syntax, and the condition becomes boolean logic:

```text
Splunk:   index=sysmon EventCode=10 TargetImage="*\\lsass.exe"
          (GrantedAccess="*0x1010*" OR GrantedAccess="*0x1410*")
KQL:      DeviceEvents | where ActionType == "ProcessAccess"
          | where FileName endswith "lsass.exe"
          | where AdditionalFields has_any ("0x1010","0x1410")
Elastic:  event.category:process and event.type:access and
          process.name:*lsass.exe and winlog.event_data.GrantedAccess:(*0x1010* or *0x1410*)
```

The important consequence: the same rule works on three SIEMs, but the *field names in the telemetry* still have to match what the converter expects. A rule is only as portable as the schema it is mapped to.

A second rule, for encoded PowerShell:

```yaml
title: PowerShell With Encoded Command
id: 0f0d3c1a-1111-4a7f-9c00-000000000002
status: experimental
logsource:
  product: windows
  category: process_creation
detection:
  selection_image:
    Image|endswith:
      - '\powershell.exe'
      - '\pwsh.exe'
  selection_flag:
    CommandLine|contains:
      - '-encodedcommand'
      - '-enc '
  condition: selection_image and selection_flag
level: medium
tags:
  - attack.execution
  - attack.t1059.001
falsepositives:
  - Software deployment tools that wrap scripts in Base64
  - Backup and monitoring agents with embedded PowerShell
  - Administrative scripts that avoid quoting problems by encoding
```

Why `-enc ` has a trailing space: PowerShell accepts any unambiguous prefix of `-EncodedCommand`, so `-enc`, `-enco`, and `-e` all work. Matching `-enc` without a space would also match `-EncodedCommand` (fine) but a bare `-e` would match far too much, so the trailing space bounds it. The known false positives are real: SCCM, Intune, and several backup products routinely pass Base64 scripts, and an installer that calls PowerShell with encoded arguments is not an attack. The tuning path is to exclude the specific parent process (`Image|endswith: '\ccmexec.exe'`) rather than dropping the rule.

The general principle: **detections should describe behavior, not artifacts.** A rule for a specific file hash is dead the next time the malware is rebuilt. A rule for "Office spawns PowerShell which makes an outbound connection" survives because the behavior is the attack.

---

### Detection as code and coverage

Treat detection rules as software. Store them in git, review changes in pull requests, test each rule against recorded events (a known attack that must fire, and a benign sample that must not), and deploy through CI. Each release gate needs a false-positive note, a test, and a severity.

Coverage: tag each rule with its ATT&CK technique, then export the mapping as a layer for **ATT&CK Navigator** to see gaps. Rules are portable when written in Sigma and converted to each SIEM's query language at deploy time. Warning: a coverage percentage measures rules written, not attacks caught. Confirm coverage with purple-team tests.

---

**Previous:** [Chapter hub](./07-defensive-security.md) · **Next:** [Part 2](./07-defensive-security-part-2-incident-response-and-intel.md)
