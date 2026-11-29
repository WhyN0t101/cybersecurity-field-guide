# 07 Defensive Security - Part 1 of 4: Hardening and IDS/IPS

[07 Defensive Security hub](./07-defensive-security.md) · **Part 1 of 4: Hardening and IDS/IPS** · [Part 2](./07-defensive-security-part-2-logs-siem-and-detection.md)

> Covers sections 1-2: IDS and IPS, hardening concepts, email authentication.

## Learning outcomes

By the end of this part you should be able to:

- Distinguish signature from anomaly detection and the false-positive trade-off.
- Explain where a network sensor sees traffic and where it is blind.
- Apply a hardening baseline to an operating system and verify the result.
- Explain SPF, DKIM, and DMARC and the limits of each.

**Why it matters.** Detection is only as good as the data behind it and the sensor that sees the traffic. This part explains what each control sees and misses, so you can read an alert critically rather than trust it.
**Before you start:** [03 part 1](./03-networking-knowledge-part-1-models-and-addressing.md) (addresses, ports) and [03 part 5](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md) (TLS basics) make sections 1 and 3 easier.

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
| Network | MAC-based / NAC-based access control, port blocking, ACLs, sinkholes, DMZ, segmentation ([05](./05-security-foundations-part-1-principles-and-identity.md)) | Rogue devices, lateral movement, scanning, C2 callback |
| Identity | Group Policy, least privilege, remove local admin, MFA ([05](./05-security-foundations-part-1-principles-and-identity.md)) | Credential theft, privilege escalation, persistence |
| Patch | Patch management, vulnerability scanning ([below](./07-defensive-security-part-4-hunting-forensics-malware.md)) | Exploitation of known vulnerabilities |
| Endpoint | Endpoint security, EDR, DLP, firewall, application control | Malware execution, data theft, unapproved software |
| Wireless | WPA3, disable WPS, 802.1X/EAP, EAP vs PEAP, management frame protection | Rogue APs, handshake capture, credential theft |

Each row is worth understanding as an attack, not a checkbox.

### Network access control: MAC-based vs NAC-based

These two get confused because both are about "who can plug in".

**MAC-based access control** decides based on the device's MAC address. On a switch you configure port security; on a wireless controller you keep an allowlist of MACs. It prevents the casual case: a random laptop plugged into a wall jack in a conference room gets no network. It does not prevent a determined attacker, because a MAC address is trivially spoofed (`macchanger -m` on Linux, or a registry edit on Windows) and is broadcast in the clear on wireless. Treat MAC filtering as a speed bump and a way to keep honest people honest, not as a security boundary.

**NAC (Network Access Control)** decides based on *identity and posture*, usually via **802.1X**. The device runs a **supplicant** that authenticates to the switch or access point (the **authenticator**), which relays the credential to a **RADIUS (Remote Authentication Dial-In User Service) server** (the authentication server). Until authentication succeeds, the port is in a quarantine VLAN with access to nothing but the remediation server.

The practical difference: with MAC-based control, a stolen laptop with a cloned MAC is inside. With 802.1X, the attacker needs the user's credential or certificate, and the RADIUS (Remote Authentication Dial-In User Service) server can also check that the device is patched, running EDR, and domain-joined before granting the production VLAN. That posture check is the real value - it turns "is this device allowed?" into "is this device healthy?".

802.1X also has a fallback called **MAB (MAC Authentication Bypass)**, used for printers and cameras that cannot run a supplicant. It sends the MAC address to RADIUS as both username and password. This is convenient and it re-opens the spoofing hole, which is why MAB (MAC Authentication Bypass) is normally restricted to specific ports in specific VLANs.

**Port security** on a switch limits how many MAC addresses may appear on a port and what happens on violation: `protect` (silently drop), `restrict` (drop and log), or `shutdown` (err-disable the port). It stops MAC flooding attacks, where an attacker fills the switch's CAM table so it fails open and behaves like a hub, and it stops a user from daisy-chaining an unauthorized switch. The usual setting is one or two MACs per access port with `restrict`, because `shutdown` on a user port means a support ticket every time someone docks a laptop.

**Sinkholes** are the opposite of blocking. A DNS sinkhole answers queries for known-malicious domains with an internal address you control, usually a logging server. The malware thinks it resolved its C2 domain and connects to you instead, which gives you an alert and a record of which hosts are infected - far more useful than a silent NXDOMAIN. A **BGP (Border Gateway Protocol) sinkhole** does the same at internet scale for IP ranges. The gotcha: a sinkholed host is still infected, and if you sinkhole a domain that a legitimate business process depends on, you break it.

**Group Policy Objects (GPOs)** are the mechanism Windows domains use to push configuration to every machine and user. From a hardening perspective a GPO is how you make a setting true everywhere at once, and how you prove it. Typical security GPOs:

- Disable SMBv1, LLMNR (Link-Local Multicast Name Resolution), and NBT-NS (kills the name-resolution poisoning that enables relay attacks).
- Remove local administrator rights from standard users; use **LAPS (Local Administrator Password Solution)** so each machine has a unique local admin password instead of one shared password.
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

### Wireless: the controls that matter

The protocol history (WEP, WPA, WPA2, WPA3) and the handshake are in [03 part 3](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md) (WPA2, WPA3 and 802.1X). The defensive settings:

- Retire WEP, WPA and TKIP (Temporal Key Integrity Protocol). WPA2-AES is the floor; use WPA3 where every client supports it.
- On a personal network, use a long random passphrase. A captured handshake or PMKID can be attacked offline, so the passphrase is the only defence.
- Enable management frame protection (802.11w). WPA3 requires it. Without it, a spoofed deauthentication frame can drop every client, which is the setup step for an evil twin.
- Disable WPS. Its 8-digit PIN can be brute-forced, and some chipsets leak it offline.
- In an enterprise, use EAP-TLS. If you use PEAP, configure every client to validate one specific CA and server name. Without validation, a rogue AP with a self-signed certificate captures the inner credentials.
- Alert on duplicate SSIDs and on bursts of deauthentication frames.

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
| HIPS / NIDS / NIPS | Host/network prevention and detection (see section 1) | - |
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
