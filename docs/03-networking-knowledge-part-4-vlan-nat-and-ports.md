# 03 Networking Knowledge - Part 4 of 5: VLAN, NAT and ports

[03 Networking Knowledge hub](./03-networking-knowledge.md) · **Part 4 of 5: VLAN, NAT and ports** · [Part 5](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md)

> Covers sections 8-9: VLAN, DMZ, ARP, NAT, common protocols and ports.

## Learning outcomes

By the end of this part you should be able to:

- Explain how VLANs separate broadcast domains and how a trunk carries them.
- Describe ARP and why it is spoofable.
- Distinguish static NAT, dynamic NAT, and PAT, and read a NAT translation table.
- Recognize the common protocols and ports used throughout the guide.

---

<a id="vlan-dmz-arp-nat"></a>

## 8. VLAN, DMZ, ARP, NAT

### VLAN and 802.1Q

A **VLAN** is a broadcast domain implemented in software on a switch. Ports are assigned to VLANs, and frames only flood within their VLAN. Segmentation limits lateral movement: a compromised workstation on the user VLAN cannot reach the server VLAN without crossing a router or firewall, which is where policy lives.

A trunk carries multiple VLANs between switches by tagging frames with **802.1Q**. The tag is 4 bytes inserted after the source MAC:

| Field | Size | Meaning |
| --- | --- | --- |
| TPID | 2 bytes | `0x8100`, marks the frame as tagged |
| PCP | 3 bits | Priority for QoS (0-7) |
| DEI | 1 bit | Drop eligible indicator |
| VID | 12 bits | VLAN ID, 1-4094 usable (0 and 4095 reserved) |

**Access port:** belongs to one VLAN, sends and receives **untagged** frames. The switch adds the tag internally and strips it on egress. This is what an end device sees - your laptop never knows its VLAN ID.

**Trunk port:** carries many VLANs, tags every frame except those in the **native VLAN**. The native VLAN exists for backward compatibility with devices that do not understand tags; its frames cross the trunk untagged. Default native VLAN is 1 on most equipment, which is one of the reasons leaving it at 1 is a bad idea.

Inter-VLAN traffic must be routed, either by a router with subinterfaces ("router on a stick") or by a layer 3 switch with switched virtual interfaces. That routing point is your enforcement point, so an ACL or firewall rule between VLANs is what actually makes segmentation mean something. Two VLANs with a permissive router between them are a diagram, not a control.

### VLAN hopping, exactly

**VLAN hopping** is reaching a VLAN you are not assigned to. There are two mechanisms, and both depend on misconfiguration.

**1. Switch spoofing.** A port left in dynamic mode may negotiate a trunk using **DTP** (Dynamic Trunking Protocol). The attacker runs a tool that speaks DTP, the switch offers a trunk, and now the attacker's machine receives tagged frames from every VLAN on that link.

```text
attacker port (dynamic auto/desirable)
  -> sends DTP frames claiming to be a switch
  -> switch negotiates trunk
  -> attacker receives 802.1Q-tagged frames for all allowed VLANs
```

Defense: `switchport mode access` on every end-user port, `switchport nonegotiate` to disable DTP, and prune the allowed VLAN list on real trunks so a trunk only carries what it must.

**2. Double tagging.** This one needs no negotiation. The attacker is on the native VLAN and sends a frame with two tags: an outer tag for the native VLAN and an inner tag for the victim VLAN.

```text
[ dst MAC | src MAC | 0x8100 | VID=native | 0x8100 | VID=victim | payload ]
```

The first switch receives the frame on an access port, sees the outer tag matching the native VLAN, strips it, and forwards the frame onto the trunk - still carrying the inner tag. The second switch reads the inner tag and delivers the frame into the victim VLAN. The attack is one-directional (the reply cannot come back the same way), so it is used for injecting frames rather than for a full MITM, but injecting a frame into a server VLAN can be enough.

Defense: do not use VLAN 1 for anything, set the native VLAN to an unused ID on both ends of every trunk, and explicitly tag the native VLAN where the platform supports it.

**Gotcha:** VLANs are not a security boundary on their own. They are a separation mechanism whose boundary is enforced at the router or firewall. An attacker with switch management access, or with a trunk port, is past the boundary entirely - which is why switch and router management planes need their own out-of-band VLAN and strong authentication.

### DMZ

A **DMZ** (demilitarized zone, more precisely a screened subnet) is a segment that hosts services reachable from untrusted networks. The point is the policy around it: internet → DMZ is permitted on specific ports, DMZ → internal LAN is denied or tightly restricted, and internal → DMZ is permitted for administration.

Without a DMZ, a public web server sits inside the LAN, and its compromise is a foothold with direct access to file shares and domain controllers. With a DMZ, the same compromise gets an attacker a host that can reach almost nothing. This is the practical application of least privilege at the network layer. Related: [perimeter vs DMZ vs segmentation](./05-security-foundations-part-1-principles-and-identity.md).

A DMZ is not a guarantee. Attacks that pivot through the DMZ usually exploit a second service (a management interface, a database link, an outbound connection the DMZ host is allowed to make). Restrict egress from the DMZ as carefully as ingress - most real pivots are outbound.

### ARP: request, reply, and spoofing

**ARP** (Address Resolution Protocol) maps an IPv4 address to a MAC address on the local link. It is the glue between layer 3 and layer 2.

```text
Request (broadcast, EtherType 0x0806, opcode 1):
  "Who has 192.168.1.1? Tell 192.168.1.20"
  dst MAC ff:ff:ff:ff:ff:ff

Reply (unicast, opcode 2):
  "192.168.1.1 is at 00:11:22:33:44:55"
```

Every host on the segment receives the request; only the owner of the address replies. The reply is cached in the **ARP table** for a few minutes (Linux reachable time is around 30 seconds, Windows typically longer), and the cache is refreshed by new replies - including unsolicited ones. A **gratuitous ARP** is a reply nobody asked for, used legitimately to announce a changed MAC after failover.

ARP has no authentication field and no concept of "did I ask for this". Any host can send a reply claiming any IP, and receivers overwrite their cache. That is the whole vulnerability.

**Two-host MITM example.** Victim `192.168.1.20`, gateway `192.168.1.1`, attacker `192.168.1.99`:

```text
1. Attacker -> victim:    "192.168.1.1 is at <attacker MAC>"     (unsolicited reply)
2. Attacker -> gateway:   "192.168.1.20 is at <attacker MAC>"    (unsolicited reply)
3. Victim's cache now maps the gateway to the attacker.
   Gateway's cache now maps the victim to the attacker.
4. Victim sends to the gateway -> frame goes to attacker.
   Attacker forwards it (IP forwarding on) -> gateway sees traffic from attacker's MAC.
5. Return traffic does the same in reverse.
```

Both directions now pass through the attacker, who can read, modify, or drop. With IP forwarding enabled the victim notices nothing except perhaps slightly higher latency. If forwarding is off, it becomes a denial of service instead.

Defenses: **dynamic ARP inspection** (DAI) validates ARP packets against the DHCP snooping binding table, so a reply claiming an IP that does not match the port's binding is dropped; **port security** limits MACs per port; **static ARP entries** for critical gateways on sensitive hosts; **ARP monitoring** tools that alert on MAC/IP changes. Encryption (TLS, SSH) protects confidentiality against this attack but not availability, and it does nothing for the ARP layer itself.

### NAT and PAT

**NAT** (Network Address Translation) rewrites addresses in flight. **PAT** (port address translation, also called NAT overload or masquerade) also rewrites the source port so many internal hosts can share one public address.

A PAT translation table on the edge router:

```text
Inside local          Inside global         Outside              Timeout
192.168.1.20:51514    203.0.113.7:40001     198.51.100.25:443    842s
192.168.1.21:51515    203.0.113.7:40002     198.51.100.25:443    811s
192.168.1.20:51516    203.0.113.7:40003     198.51.100.25:443    798s
```

Both internal hosts talk to the same server on port 443. On the wire, the server sees three connections from `203.0.113.7` on three different source ports. The router keeps the mapping and reverses it on the return path, also fixing the IP and TCP checksums.

Types: **static NAT** (one-to-one, permanent, used for servers), **dynamic NAT** (pool of public addresses, one-to-one while active), **PAT** (many-to-one, the home router case).

Two consequences you must be able to explain:

1. **Inbound connections break.** There is no table entry for an unsolicited inbound packet, so the router has nowhere to send it. Making a service reachable requires a **port forward** (static mapping), which exposes it to the internet and is frequently misconfigured. **UPnP** lets applications create mappings automatically, which is convenient and a real attack surface - malware has used it to open inbound ports. **Hairpinning** (reaching an internal server via its public address from inside) is a related quirk that many routers handle badly.
2. **Log attribution breaks.** Your firewall log shows `203.0.113.7:40001`, not `192.168.1.20:51514`. To identify the internal host you must correlate the NAT translation log with the firewall log by timestamp and translated port. If NAT logging is off, the internal host is unrecoverable - a common and painful gap in incident response. **CGNAT (Carrier-Grade Network Address Translation)** makes this worse because the carrier holds the mapping, not you, and many subscribers share one address. IPv6 removes the need for NAT and restores end-to-end addressability, which helps attribution but removes the accidental privacy that NAT provided.

**Gotcha:** NAT is not a firewall. It blocks inbound connections as a side effect of having no mapping, but it does not inspect, filter, or log by default. "We are behind NAT so we are safe" is wrong in both directions.

---

<a id="protocols-and-ports"></a>

## 9. Common protocols and ports

| Port | Protocol | Role | Typical risk |
| --- | --- | --- | --- |
| 20/21 | FTP | File transfer | Cleartext credentials |
| 22 | SSH | Remote shell | Key management, brute force |
| 23 | Telnet | Remote shell | Cleartext - avoid |
| 25/587 | SMTP | Mail | Relaying, spoofing |
| 53 | DNS | Name resolution | Poisoning, tunneling |
| 67/68 | DHCP | IP assignment | Rogue server |
| 80 | HTTP | Web | Injection, XSS, CSRF |
| 110/143 | POP3/IMAP | Mail retrieval | Cleartext if unencrypted |
| 123 | NTP | Time | Time spoofing |
| 135-139/445 | SMB / NetBIOS | Windows file sharing | Lateral movement, ransomware |
| 161/162 | SNMP | Device management | Default community strings |
| 389/636 | LDAP / LDAPS | Directory | Cleartext LDAP, enumeration |
| 443 | HTTPS | Web over TLS | Misconfig, cert issues |
| 3389 | RDP | Windows remote desktop | Brute force, exposed services |
| 3306/5432 | MySQL/PostgreSQL | Databases | Unauthenticated exposure |

### Client ports, server ports, and ephemeral ports

A TCP connection has **two** ports: the server's listening port (fixed by convention, e.g. 443) and the client's source port (chosen by the operating system, effectively random). The pair `(src IP, src port, dst IP, dst port)` identifies the connection, which is how one client can have 50 simultaneous connections to the same server port.

Client ports come from the **ephemeral** (short-lived) range. IANA (Internet Assigned Numbers Authority) divides ports into 0-1023 (system, require privilege to bind on Unix), 1024-49151 (user/registered), and 49152-65535 (dynamic/private). Linux typically allocates from `32768-60999` (check `sysctl net.ipv4.ip_local_port_range`); Windows from `49152-65535` since Vista. Seeing a source port in the high 40,000s to 60,000s is normal client behavior, and a scan that uses those ports is trying to look like normal client traffic.

This matters for detection: `dst port 443` means traffic toward a server, and `src port 443` means traffic from a server. A host making thousands of connections *to* port 445 across the subnet is scanning; a host *serving* on 445 is a file server.

### A port is a convention, not a guarantee

Nothing enforces that HTTP is on 80. Services run wherever an administrator puts them: SSH on 2222, a web app on 8443, a database on 13306 to dodge a scanner. TLS on 443 could be HTTPS, or it could be any protocol wrapped in TLS. Malware picks ports that are usually allowed outbound (443, 53, 80) precisely because blocking them breaks the business.

So a port number is a *hint*, and service identification requires evidence: a banner, a TLS certificate, a protocol-specific response, or behavioral matching. `nmap -sV` does exactly this - it sends probes and compares responses against a signature database. Wireshark's "Decode As" exists because the port was wrong and the dissector needs to be told the truth.

### How to look up any port

You do not need to memorize hundreds of ports. Three sources, in order of authority:

1. **IANA (Internet Assigned Numbers Authority) service name registry** - `https://www.iana.org/assignments/service-names-port-numbers/` is the canonical assignment list.
2. **Your system's services file** - `/etc/services` on Linux and macOS, `%SystemRoot%\System32\drivers\etc\services` on Windows. `getent services 443` prints the mapping. It can be stale or edited, so treat it as a hint.
3. **Nmap's `nmap-services`** - frequency data ("how often is this port open in the wild"), which is more useful than the official assignment when you are prioritizing a scan.

If a port is not in any list, it is unassigned, which does not mean unused - it means the assignment is unofficial.

---

### Industrial networks (OT and ICS) in one picture

Industrial control systems run physical processes through programmable logic controllers (PLCs), watched by human-machine interfaces (HMIs) and supervisory control and data acquisition (SCADA) servers. The Purdue model layers them from sensors (level 0) up to enterprise IT (levels 4-5), with firewalls and a DMZ between the IT and OT (Operational Technology) networks.

**Modbus** (TCP port 502) has no authentication and no encryption: any client that can reach it can read and write coils and registers. Controls: segment at each boundary, use a DMZ and unidirectional gateways where data should only leave the plant, allowlist function codes, and never expose port 502 to the internet (internet scans find these routinely). Availability outranks confidentiality here: a running process cannot be patched on a whim, so compensating controls and maintenance windows carry the load.
