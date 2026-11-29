# 03 - Networking Knowledge - Part 2 of 3: Services and protocols

[03 - Networking Knowledge hub](./03-networking-knowledge.md) · **Part 2 of 3: Services and protocols** · [Part 3](./03-networking-knowledge-part-3-handshakes-storage-troubleshooting.md)

> Covers sections 6-9: LAN/WAN, DHCP, DNS, NTP, IPAM, VLAN, NAT, common ports.

---

<a id="lan-wan"></a>

## 6. LAN, MAN, WAN, WLAN

| Scope | Range | Example |
| --- | --- | --- |
| LAN | Building / campus | Office network, home network |
| MAN | City | Metro Ethernet between offices |
| WAN | Country / global | ISP backbone, SD-WAN |
| WLAN | Wireless local area | Wi-Fi (802.11) |

The scope names describe ownership and trust more than distance. A LAN is a network you control end to end. A WAN crosses providers you do not control, so traffic on it must be encrypted or it is readable by the carrier. MAN sits in between: often a carrier-provided L2 service connecting your own sites.

### Collision domains vs broadcast domains

These two get confused constantly, and the confusion produces bad network design.

A **collision domain** is the set of devices whose transmissions can collide. On a hub, every port is one collision domain. On a switch, each port is its own collision domain, and in full duplex there are no collisions at all. Collisions are a layer 1/2 phenomenon and are essentially gone from modern wired networks - if you see late collisions on a switch port, suspect a duplex mismatch.

A **broadcast domain** is the set of devices that receive each other's broadcast frames. Every port in the same VLAN is in the same broadcast domain. Broadcasts are normal (ARP, DHCP, NetBIOS name resolution) but they consume capacity on every port, so large flat networks get slow.

The rules: **switches extend a broadcast domain and split collision domains; routers split both.** A VLAN is a broadcast domain created inside a switch. This is why "segment the network" usually means "create VLANs and route between them", and why a flat `/16` with 4,000 hosts is both a performance and a security problem - one ARP storm or one infected host's broadcast traffic reaches everyone.

### Wi-Fi: bands, channels, identifiers

Wi-Fi is a shared, half-duplex medium, so it behaves like the old bus topology no matter how the access point is wired.

- **2.4 GHz** - longer range, better wall penetration, only three non-overlapping 20 MHz channels in most of the world (1, 6, 11). Crowded by microwaves, Bluetooth, and neighbors. Best treated as a compatibility band.
- **5 GHz** - more channels, shorter range, less interference. Includes DFS channels that must vacate when radar is detected, which causes unexplained disconnects.
- **6 GHz** (Wi-Fi 6E and later) - clean spectrum, many channels, short range. Requires newer clients.

A **channel** is the frequency slice; overlapping channels interfere, which is why 2.4 GHz planning means using 1, 6, and 11 and nothing else. **Channel width** (20/40/80/160 MHz) trades throughput for spectrum and interference - wider is not always better in dense deployments.

**SSID** is the network name. It is a label, not a security control: hiding it does nothing (it appears in probe requests and association frames). **BSSID** is the MAC address of one specific access point radio. One SSID spread across many APs is an ESSID with many BSSIDs, which is how roaming works - your client decides when to move, and that decision is attacker-controllable.

### WPA2, WPA3, and 802.1X

**WPA2-PSK** derives a **PMK** from the passphrase with PBKDF2 over the SSID (4096 iterations, 32 bytes). The **4-way handshake** then proves both sides know the PMK without sending it:

1. AP → client: **ANonce** (a random value).
2. Client → AP: **SNonce** plus a MIC over the messages so far.
3. AP → client: the **GTK** (group key, encrypted), plus a MIC.
4. Client → AP: acknowledgement with a MIC.

Both sides derive the **PTK** from PMK, ANonce, SNonce, and the MAC addresses. The PTK encrypts unicast; the GTK encrypts broadcast and multicast.

The weakness: everything needed for an offline guess is on the wire. An attacker captures one handshake and brute-forces the passphrase offline at whatever rate their GPU allows. A weak or shared passphrase falls quickly, and there is no rate limit because the guessing happens on the attacker's machine. Related: a deauthentication frame forces a client to reconnect so the attacker can capture a fresh handshake, and management frames are unauthenticated in WPA2.

**WPA3-SAE** replaces the PSK handshake with **SAE** (Simultaneous Authentication of Equals, based on Dragonfly), a password-authenticated key exchange. Each guess must be tested against a live session, so offline cracking does not work, and the session gets forward secrecy: capturing the handshake plus the passphrase later does not decrypt past traffic. WPA3 also mandates **PMF** (protected management frames), which blocks the deauth-forcing trick.

**802.1X/EAP** is the enterprise model, and it removes the shared passphrase entirely. Three roles: the **supplicant** (client), the **authenticator** (access point or switch), and the **authentication server** (usually RADIUS). The AP tunnels EAP messages between client and server; the server decides, then tells the AP to open the port and can push per-user keys. Common methods: **EAP-TLS** (certificates both ways, strongest), **PEAP** (server certificate, then a tunneled inner method such as MSCHAPv2), **EAP-TTLS**.

The attack each weakness enables:

| Weakness | Attack it enables | Defense |
| --- | --- | --- |
| Weak WPA2 passphrase | Offline dictionary attack on a captured 4-way handshake | Long random passphrase, or WPA3/802.1X |
| Unauthenticated management frames (WPA2) | Deauth to force reconnects and capture handshakes | WPA3 with PMF, or 802.11w |
| Client does not validate the RADIUS certificate | Evil twin with a rogue AP and rogue RADIUS captures the inner credential hash | Enforce certificate validation, pin the CA, prefer EAP-TLS |
| Open or WPS-enabled network | WPS PIN brute force, or plaintext capture | Disable WPS, never use open Wi-Fi for credentials |
| Rogue AP with the same SSID | Credential capture, traffic interception | WIPS, 802.1X, client certificate validation |

An attacker can run an [evil twin, deauth, and rogue AP attacks](./06-offensive-security-part-1-attacks-and-web.md#common-attacks). The pattern to remember: the wireless layer authenticates the *device to the network*, and only 802.1X with server certificate validation also authenticates the *network to the device*. Without that second direction, an evil twin is always possible.

---

<a id="functions-of-each"></a>

## 7. DHCP, DNS, NTP, IPAM

### DHCP: the DORA exchange

**DHCP** (Dynamic Host Configuration Protocol) hands out IP configuration so humans do not have to. It runs over UDP: client port 68, server port 67.

The exchange is **DORA**:

| Step | Packet | Direction | What it carries |
| --- | --- | --- | --- |
| 1 | DHCPDISCOVER | client → broadcast (255.255.255.255) | "Is there a DHCP server?" plus the client MAC and a random transaction ID (`xid`) |
| 2 | DHCPOFFER | server → client | A proposed address and options, echoing the `xid` |
| 3 | DHCPREQUEST | client → broadcast | "I accept this offer" - broadcast so other servers know to withdraw theirs |
| 4 | DHCPACK | server → client | Confirmation plus the final lease and options |

The offer is where the useful information lives. The important fields:

```text
op      = 2 (BOOTREPLY)
xid     = 0x3d1e4f2a          matches the client's DISCOVER
yiaddr  = 192.168.1.57        "your IP address"
siaddr  = 192.168.1.1         next server (PXE boot)
chaddr  = aa:bb:cc:00:11:22   client hardware address
options:
  option 53 = 2               DHCPOFFER
  option 1  = 255.255.255.0   subnet mask
  option 3  = 192.168.1.1     default gateway (router)
  option 6  = 192.168.1.1, 1.1.1.1   DNS servers
  option 51 = 86400           lease time in seconds
  option 58 = 43200           T1, renewal timer (50% of lease)
  option 59 = 75600           T2, rebinding timer (87.5% of lease)
  option 15 = corp.example    domain name
```

Renewal is not a full DORA. At T1 the client unicasts a DHCPREQUEST to the server that gave it the lease; at T2 it broadcasts, and if the lease expires it starts over with DISCOVER. A DHCPNAK means "your address is wrong, start over". A DHCPRELEASE gives the address back early. DHCPDECLINE means the client found the address already in use (via ARP or duplicate address detection).

**Attacks.** A **rogue DHCP server** answers faster than the real one and sets option 3 to itself, so every client routes through the attacker - a one-packet MITM with no ARP spoofing needed. **DHCP starvation** exhausts the pool with thousands of fake MACs so the real server has nothing left, which makes the rogue server the only option. **DHCP snooping** is the defense: switch ports are marked trusted (toward the real server) or untrusted (toward clients), untrusted ports cannot send server-type messages, and the switch builds a binding table of MAC, IP, port, and VLAN that dynamic ARP inspection later uses.

**Gotcha:** DHCP does not authenticate the server, and the client accepts the first offer. "The network gave me the wrong gateway" is a real incident, not a user error.

### DNS: a recursive lookup, step by step

**DNS** (Domain Name System) translates names to addresses and, more generally, is a distributed database of records. Two roles matter: the **stub resolver** on your machine (a small library that asks one question and waits) and the **recursive resolver** (your ISP's, or `1.1.1.1`, or an internal one) that does the walking.

```mermaid
sequenceDiagram
    participant App as Browser (stub resolver)
    participant R as Recursive resolver
    participant Root as Root server
    participant TLD as .com TLD server
    participant Auth as Authoritative NS
    App->>R: query A example.com
    R->>R: check cache (miss)
    R->>Root: query A example.com
    Root->>R: referral to .sh nameservers
    R->>TLD: query A example.com
    TLD->>R: referral to example.com nameservers
    R->>Auth: query A example.com
    Auth->>R: A record, TTL 300
    R->>App: A record, TTL 300
```

The steps in words:

1. The application calls `getaddrinfo("example.com")`. The stub resolver checks its local cache and the hosts file, then sends a query to the configured recursive resolver. That query is **recursive**: "give me the final answer".
2. The recursive resolver checks its cache. On a miss, it queries a root server. Root servers do not know `example.com`; they return a **referral** to the `.com` TLD nameservers. This is an **iterative** query: "I do not know, ask them".
3. The resolver asks a `.com` TLD server, which returns a referral to the nameservers listed in example.com's NS records.
4. The resolver asks the **authoritative** server, which returns the actual `A` record with a TTL.
5. The resolver caches the answer for the TTL, decrements the TTL as it serves it, and returns it to the stub.

Caching happens at every level: browser, OS, resolver, and sometimes the ISP. TTL is the only thing that bounds staleness. A 300-second TTL means a change propagates in about five minutes; a 86400-second TTL means a change takes a day, which is why migrations lower TTLs in advance.

**Records you will actually query:**

| Type | Meaning | Example answer |
| --- | --- | --- |
| `A` | IPv4 address | `example.com. 300 IN A 203.0.113.10` |
| `AAAA` | IPv6 address | `example.com. 300 IN AAAA 2001:db8::10` |
| `CNAME` | Alias to another name | `www.example.com. 3600 IN CNAME example.com.` |
| `MX` | Mail exchanger, with preference | `example.com. 3600 IN MX 10 mail.example.com.` |
| `TXT` | Arbitrary text; used for SPF, DKIM, DMARC, verification | `example.com. 3600 IN TXT "v=spf1 include:_spf.example.net -all"` |
| `NS` | Authoritative nameservers for the zone | `example.com. 86400 IN NS ns1.example.com.` |
| `SOA` | Zone authority: primary NS, admin, serial, timers | also sets negative-cache TTL |
| `PTR` | Reverse lookup, IP → name, under `in-addr.arpa` | `10.113.0.203.in-addr.arpa. PTR host.example.com.` |
| `SRV` | Service location: host and port | used by Kerberos, LDAP, SIP |
| `CAA` | Which CAs may issue for the domain | `example.com. CAA 0 issue "letsencrypt.org"` |

```text
$ dig example.com A
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 41287
;; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 0
;; ANSWER SECTION:
example.com.        300     IN      A       203.0.113.10
```

(That address is from a documentation range, used for illustration.) Read the header: `rd` means recursion desired, `ra` means recursion available, `status: NOERROR` means the name exists. `NXDOMAIN` means it does not. An empty answer with `NOERROR` means the name exists but has no record of that type.

**Attacks.** DNS has no built-in authentication, so an on-path attacker who can guess the transaction ID and source port can inject a forged answer before the real one arrives - **cache poisoning**. **DNS tunneling** encodes data in query names (long random labels, TXT or NULL records) to exfiltrate or to reach a command-and-control server; the tell is unusual query volume and label length, not a blocked port. **Typosquatting** registers names one keystroke away. **DNSSEC** signs records so a resolver can verify them, but it does not encrypt anything and is far from universally deployed. **DoH/DoT** encrypt the query in transit, which protects privacy and simultaneously defeats DNS-based monitoring - a genuine trade-off, not a free win. See [attacks](./06-offensive-security-part-1-attacks-and-web.md#common-attacks) and [DNSSEC](./05-security-foundations.md#secure-vs-unsecure-protocols).

### NTP: why time is a security dependency

**NTP** (Network Time Protocol) synchronizes clocks over UDP 123. Servers are organized in **strata**: stratum 0 is the reference clock, stratum 1 is directly attached, stratum 2 syncs from stratum 1, and so on. A client measures round-trip delay and offset over several samples, then slews or steps its clock.

Time is not housekeeping. It is an input to authentication and to evidence:

- **Kerberos** rejects tickets whose timestamp differs from the domain controller's by more than the allowed skew, five minutes by default. A five-minute skew means users cannot log in, and the error (`KRB_AP_ERR_SKEW`) looks nothing like a clock problem.
- **Certificates** are only valid between `notBefore` and `notAfter`. A clock far enough off makes every TLS connection fail, and a clock slightly off makes expiry checks unreliable.
- **Log correlation** assumes a shared clock. With a five-minute skew between a firewall and a domain controller, your timeline puts the login before the connection that caused it, and the incident narrative is wrong.
- **TOTP and other time-based tokens** use 30-second windows, so skew breaks MFA.
- **JWT and signed assertions** carry `exp` and `nbf` claims validated against local time.
- **Forensics** depends on file timestamps, and a skewed clock silently corrupts the timeline you will present.

**Attacks.** NTP amplification used to be a major DDoS vector because a small spoofed request could trigger a large response from the `monlist` command; that command is disabled by default in modern versions, but the pattern (spoofed UDP source plus a large reply) recurs. Time spoofing is subtler: shift a host's clock to push a Kerberos ticket outside its validity window, to make a certificate appear expired, or to break a signature check. The defense is authenticated time - **NTS** (Network Time Security) - plus internal stratum-2 servers that sync from a small set of trusted upstreams, with monitoring for drift. Critical for [incident response](./07-defensive-security-part-2-incident-response-and-intel.md#incident-response-process).

### IPAM: IP address management

**IPAM** is the process and tooling that tracks which addresses, subnets, and ranges are allocated to what. It integrates with DHCP and DNS so a lease, a name, and a record agree.

Without IPAM you cannot answer "what is `10.20.30.44`?" during an incident, you cannot tell whether a scanner's target range is production or a lab, and you accumulate overlapping ranges after every merger. The minimum viable version is a maintained spreadsheet with an owner per subnet; the mature version is a system that reconciles DHCP leases, DNS records, and switch ARP tables automatically. Attackers benefit from IPAM gaps directly: an unregistered address is an unmonitored address, and a stale DNS record pointing at a decommissioned host is a subdomain takeover waiting to happen.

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

Without a DMZ, a public web server sits inside the LAN, and its compromise is a foothold with direct access to file shares and domain controllers. With a DMZ, the same compromise gets an attacker a host that can reach almost nothing. This is the practical application of least privilege at the network layer. Related: [perimeter vs DMZ vs segmentation](./05-security-foundations.md#defense-in-depth).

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
2. **Log attribution breaks.** Your firewall log shows `203.0.113.7:40001`, not `192.168.1.20:51514`. To identify the internal host you must correlate the NAT translation log with the firewall log by timestamp and translated port. If NAT logging is off, the internal host is unrecoverable - a common and painful gap in incident response. **CGNAT** makes this worse because the carrier holds the mapping, not you, and many subscribers share one address. IPv6 removes the need for NAT and restores end-to-end addressability, which helps attribution but removes the accidental privacy that NAT provided.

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

Client ports come from the **ephemeral** (short-lived) range. IANA divides ports into 0-1023 (system, require privilege to bind on Unix), 1024-49151 (user/registered), and 49152-65535 (dynamic/private). Linux typically allocates from `32768-60999` (check `sysctl net.ipv4.ip_local_port_range`); Windows from `49152-65535` since Vista. Seeing a source port in the high 40,000s to 60,000s is normal client behavior, and a scan that uses those ports is trying to look like normal client traffic.

This matters for detection: `dst port 443` is a server, `src port 443` is a client. A host making thousands of connections *to* port 445 across the subnet is scanning; a host *serving* on 445 is a file server.

### A port is a convention, not a guarantee

Nothing enforces that HTTP is on 80. Services run wherever an administrator puts them: SSH on 2222, a web app on 8443, a database on 13306 to dodge a scanner. TLS on 443 could be HTTPS, or it could be any protocol wrapped in TLS. Malware picks ports that are usually allowed outbound (443, 53, 80) precisely because blocking them breaks the business.

So a port number is a *hint*, and service identification requires evidence: a banner, a TLS certificate, a protocol-specific response, or behavioral matching. `nmap -sV` does exactly this - it sends probes and compares responses against a signature database. Wireshark's "Decode As" exists because the port was wrong and the dissector needs to be told the truth.

### How to look up any port

You do not need to memorize hundreds of ports. Three sources, in order of authority:

1. **IANA service name registry** - `https://www.iana.org/assignments/service-names-port-numbers/` is the canonical assignment list.
2. **Your system's services file** - `/etc/services` on Linux and macOS, `%SystemRoot%\System32\drivers\etc\services` on Windows. `getent services 443` prints the mapping. It can be stale or edited, so treat it as a hint.
3. **Nmap's `nmap-services`** - frequency data ("how often is this port open in the wild"), which is more useful than the official assignment when you are prioritizing a scan.

If a port is not in any list, it is unassigned, which does not mean unused - it means the assignment is unofficial.

---

### Industrial networks (OT and ICS) in one picture

Industrial control systems drive physical processes through controllers (PLCs), supervised by HMIs and SCADA servers. The Purdue model separates them by level:

| Level | What lives there | Boundary to the level above |
| --- | --- | --- |
| 0 | Sensors and actuators | Field wiring |
| 1 | PLCs and controllers | Control network |
| 2 | HMI and SCADA supervision | OT DMZ |
| 3 | Site operations, historians | Firewall to enterprise |
| 3.5 | DMZ between IT and OT | Strict rules both ways |
| 4-5 | Enterprise IT | Internet edge |

**Modbus** (TCP port 502) has no authentication and no encryption: any client that can reach it can read and write coils and registers. Controls: segment at each boundary, use a DMZ and unidirectional gateways where data should only leave the plant, allowlist function codes, and never expose port 502 to the internet (internet scans find these routinely). Availability outranks confidentiality here: a running process cannot be patched on a whim, so compensating controls and maintenance windows carry the load.

---

**Previous:** [Part 1](./03-networking-knowledge-part-1-models-and-addressing.md) · **Next:** [Part 3](./03-networking-knowledge-part-3-handshakes-storage-troubleshooting.md)
