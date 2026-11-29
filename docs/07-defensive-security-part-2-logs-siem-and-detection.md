# 07 Defensive Security - Part 2 of 4: Logs, SIEM and detection

[07 Defensive Security hub](./07-defensive-security.md) · **Part 2 of 4: Logs, SIEM and detection** · [Part 3](./07-defensive-security-part-3-incident-response-and-intel.md)

> Covers sections 3-5: logs, SIEM and SOAR, detection engineering.

## Learning outcomes

By the end of this part you should be able to:

- Identify which log source answers a given investigative question.
- Explain normalization, correlation, and the cost of ingestion.
- Write a detection rule and test it against known-good and known-bad data.
- Distinguish a detection rule from an automation playbook.

---

<a id="threat-intelligence-and-osint"></a>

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

The rule: **normalize everything to UTC at ingestion, and keep the original timestamp alongside it.** Then when a user says "it happened around 3", you know which 3 you are looking for. NTP matters for the same reason ([03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)): a host whose clock is four minutes off will place its events in the wrong order relative to every other host, and four minutes is enough to make a causal chain look impossible.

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

### Sysmon: endpoint telemetry

The Windows Security log records a lot, but not everything an attacker does. **Sysmon** (Microsoft Sysinternals) adds a driver and service that writes detailed events to `Microsoft-Windows-Sysmon/Operational`. The events that matter most for detection:

| Event ID | What it records | Used for |
| --- | --- | --- |
| 1 | Process creation, with hashes and parent | Execution, suspicious parent-child pairs |
| 3 | Network connection, with process | Beaconing, unexpected outbound traffic |
| 7 | Image (DLL) loaded | DLL hijacking, injection |
| 8 | CreateRemoteThread | Process injection |
| 10 | Process access | Credential access (reads of `lsass.exe`) |
| 11 | File created | Droppers, staging files |
| 13 | Registry value set | Persistence (Run keys) |
| 22 | DNS query, with process | Tunneling, C2 domains |

Configuration decides the volume. An empty configuration logs too little; a maximal one floods the SIEM. Start from a published configuration, then test each event type with a benign action (start a process, make a network connection) and confirm the event appears before writing a rule that depends on it.

---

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

**Normalization.** Different vendors name the same concept differently: `src_ip`, `source_address`, `client_ip`, `SourceIP`. Normalization maps them to one schema - Splunk's **Common Information Model (CIM)**, Elastic's **ECS (Elastic Common Schema)**, or the newer **OCSF (Open Cybersecurity Schema Framework)** - so a rule can be written once. This is the least glamorous and most important step in the pipeline.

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

**How Sigma becomes a backend query.** Sigma is a vendor-neutral format; a converter (pySigma, or the older `sigmac`) reads the YAML (YAML Ain't Markup Language) and emits a query for a specific backend. The `logsource` selects the target index, the field modifiers become backend syntax, and the condition becomes boolean logic:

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

Why the rule matches `-enc` plus a trailing space: PowerShell accepts any unambiguous prefix of `-EncodedCommand`, so `-enc`, `-enco`, and `-e` all work. Matching `-enc` without a space would also match `-EncodedCommand` (fine) but a bare `-e` would match far too much, so the trailing space bounds it. The known false positives are real: SCCM (System Center Configuration Manager), Intune, and several backup products routinely pass Base64 scripts, and an installer that calls PowerShell with encoded arguments is not an attack. The tuning path is to exclude the specific parent process (`Image|endswith: '\ccmexec.exe'`) rather than dropping the rule.

The general principle: **detections should describe behavior, not artifacts.** A rule for a specific file hash is dead the next time the malware is rebuilt. A rule for "Office spawns PowerShell which makes an outbound connection" survives because the behavior is the attack.

---

### Detection as code and coverage

Treat detection rules as software. Store them in git, review changes in pull requests, test each rule against recorded events (a known attack that must fire, and a benign sample that must not), and deploy through CI. Each release gate needs a false-positive note, a test, and a severity.

Coverage: tag each rule with its ATT&CK technique, then export the mapping as a layer for **ATT&CK Navigator** to see gaps. Rules are portable when written in Sigma and converted to each SIEM's query language at deploy time. Warning: a coverage percentage measures rules written, not attacks caught. Confirm coverage with purple-team tests.
