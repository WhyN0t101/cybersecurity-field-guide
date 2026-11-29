# 03 Networking Knowledge - Part 3 of 5: LAN, DHCP and DNS

[03 Networking Knowledge hub](./03-networking-knowledge.md) · **Part 3 of 5: LAN, DHCP and DNS** · [Part 4](./03-networking-knowledge-part-4-vlan-nat-and-ports.md)

> Covers sections 6-7: LAN, MAN, WAN, WLAN, DHCP, DNS, NTP, IPAM.

## Learning outcomes

By the end of this part you should be able to:

- Walk through the DHCP DORA exchange and say what each message carries.
- Describe the DNS resolution path and the role of the common record types.
- Explain why accurate time matters for logs, certificates, and authentication.
- Identify the main DHCP and DNS attacks and the controls that reduce them.

---

<a id="lan-wan"></a>

## 6. LAN, MAN, WAN, WLAN

| Scope | Range | Example |
| --- | --- | --- |
| LAN | Building / campus | Office network, home network |
| MAN | City | Metro Ethernet between offices |
| WAN | Country / global | ISP backbone, SD-WAN |
| WLAN | Wireless local area | Wi-Fi (802.11) |

The scope names describe ownership and trust more than distance. A LAN is a network you control end to end. A WAN crosses providers you do not control, so traffic on it must be encrypted or it is readable by the carrier. MAN sits in between: often a carrier-provided L2 (Layer 2) service connecting your own sites.

### Collision domains vs broadcast domains

These two get confused constantly, and the confusion produces bad network design.

A **collision domain** is the set of devices whose transmissions can collide. On a hub, every port is one collision domain. On a switch, each port is its own collision domain, and in full duplex there are no collisions at all. Collisions are a layer 1/2 phenomenon and are essentially gone from modern wired networks - if you see late collisions on a switch port, suspect a duplex mismatch.

A **broadcast domain** is the set of devices that receive each other's broadcast frames. Every port in the same VLAN is in the same broadcast domain. Broadcasts are normal (ARP, DHCP, NetBIOS name resolution) but they consume capacity on every port, so large flat networks get slow.

The rules: **switches extend a broadcast domain and split collision domains; routers split both.** A VLAN is a broadcast domain created inside a switch. This is why "segment the network" usually means "create VLANs and route between them", and why a flat `/16` with 4,000 hosts is both a performance and a security problem - one ARP storm or one infected host's broadcast traffic reaches everyone.

### Wi-Fi: bands, channels, identifiers

Wi-Fi is a shared, half-duplex medium, so it behaves like the old bus topology no matter how the access point is wired.

- **2.4 GHz** - longer range, better wall penetration, only three non-overlapping 20 MHz channels in most of the world (1, 6, 11). Crowded by microwaves, Bluetooth, and neighbors. Best treated as a compatibility band.
- **5 GHz** - more channels, shorter range, less interference. Includes DFS (Dynamic Frequency Selection) channels that must vacate when radar is detected, which causes unexplained disconnects.
- **6 GHz** (Wi-Fi 6E and later) - clean spectrum, many channels, short range. Requires newer clients.

A **channel** is the frequency slice; overlapping channels interfere, which is why 2.4 GHz planning means using 1, 6, and 11 and nothing else. **Channel width** (20/40/80/160 MHz) trades throughput for spectrum and interference - wider is not always better in dense deployments.

**SSID (Service Set Identifier)** is the network name. It is a label, not a security control: hiding it does nothing (it appears in probe requests and association frames). **BSSID (Basic Service Set Identifier)** is the MAC address of one specific access point radio. One SSID (Service Set Identifier) spread across many APs is an ESSID (Extended Service Set Identifier) with many BSSIDs, which is how roaming works - your client decides when to move, and that decision is attacker-controllable.

### WPA2, WPA3, and 802.1X

**WPA2-PSK** derives a **PMK** from the passphrase with PBKDF2 (Password-Based Key Derivation Function 2) over the SSID (4096 iterations, 32 bytes). The **4-way handshake** then proves both sides know the PMK without sending it:

1. AP → client: **ANonce** (a random value).
2. Client → AP: **SNonce** plus a MIC over the messages so far.
3. AP → client: the **GTK (Group Temporal Key)** (group key, encrypted), plus a MIC.
4. Client → AP: acknowledgement with a MIC.

Both sides derive the **PTK** from PMK, ANonce, SNonce, and the MAC addresses. The PTK encrypts unicast; the GTK (Group Temporal Key) encrypts broadcast and multicast.

The weakness: everything needed for an offline guess is on the wire. An attacker captures one handshake and brute-forces the passphrase offline at whatever rate their GPU allows. A weak or shared passphrase falls quickly, and there is no rate limit because the guessing happens on the attacker's machine. Related: a deauthentication frame forces a client to reconnect so the attacker can capture a fresh handshake, and management frames are unauthenticated in WPA2.

**WPA3-SAE** replaces the PSK handshake with **SAE (Simultaneous Authentication of Equals)** (Simultaneous Authentication of Equals, based on Dragonfly), a password-authenticated key exchange. Each guess must be tested against a live session, so offline cracking does not work, and the session gets forward secrecy: capturing the handshake plus the passphrase later does not decrypt past traffic. WPA3 also mandates **PMF (Protected Management Frames)** (protected management frames), which blocks the deauth-forcing trick.

**802.1X/EAP** is the enterprise model, and it removes the shared passphrase entirely. Three roles: the **supplicant** (client), the **authenticator** (access point or switch), and the **authentication server** (usually RADIUS (Remote Authentication Dial-In User Service)). The AP tunnels EAP messages between client and server; the server decides, then tells the AP to open the port and can push per-user keys. Common methods: **EAP-TLS** (certificates both ways, strongest), **PEAP** (server certificate, then a tunneled inner method such as MSCHAPv2), **EAP-TTLS**.

The attack each weakness enables:

| Weakness | Attack it enables | Defense |
| --- | --- | --- |
| Weak WPA2 passphrase | Offline dictionary attack on a captured 4-way handshake | Long random passphrase, or WPA3/802.1X |
| Unauthenticated management frames (WPA2) | Deauth to force reconnects and capture handshakes | WPA3 with PMF, or 802.11w |
| Client does not validate the RADIUS certificate | Evil twin with a rogue AP and rogue RADIUS captures the inner credential hash | Enforce certificate validation, pin the CA, prefer EAP-TLS |
| Open or WPS-enabled network | WPS PIN brute force, or plaintext capture | Disable WPS, never use open Wi-Fi for credentials |
| Rogue AP with the same SSID | Credential capture, traffic interception | WIPS, 802.1X, client certificate validation |

An attacker can run an [evil twin, deauth, and rogue AP attacks](./06-offensive-security-part-1-attacks-and-web.md). The pattern to remember: the wireless layer authenticates the *device to the network*, and only 802.1X with server certificate validation also authenticates the *network to the device*. Without that second direction, an evil twin is always possible.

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

Renewal is not a full DORA. At T1 the client unicasts a DHCPREQUEST (DHCP Request message) to the server that gave it the lease; at T2 (rebinding timer, 87.5% of the lease) it broadcasts, and if the lease expires it starts over with DISCOVER. A DHCPNAK (DHCP Negative Acknowledgement message) means "your address is wrong, start over". A DHCPRELEASE (DHCP Release message) gives the address back early. DHCPDECLINE (DHCP Decline message) means the client found the address already in use (via ARP or duplicate address detection).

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
    Root->>R: referral to .com nameservers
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
| `SRV` | Service location: host and port | used by Kerberos (login protocol, see [chapter 05](./05-security-foundations-part-1-principles-and-identity.md)), LDAP, SIP |
| `CAA` | Which CAs may issue for the domain | `example.com. CAA 0 issue "letsencrypt.org"` |

```text
$ dig example.com A
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 41287
;; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 0
;; ANSWER SECTION:
example.com.        300     IN      A       203.0.113.10
```

(That address is from a documentation range, used for illustration.) Read the header: `rd` means recursion desired, `ra` means recursion available, `status: NOERROR` means the name exists. `NXDOMAIN` means it does not. An empty answer with `NOERROR` means the name exists but has no record of that type.

**Attacks.** DNS has no built-in authentication, so an on-path attacker who can guess the transaction ID and source port can inject a forged answer before the real one arrives - **cache poisoning**. **DNS tunneling** encodes data in query names (long random labels, TXT or NULL records) to exfiltrate or to reach a command-and-control server; the tell is unusual query volume and label length, not a blocked port. **Typosquatting** registers names one keystroke away. **DNSSEC** signs records so a resolver can verify them, but it does not encrypt anything and is far from universally deployed. **DoH/DoT** encrypt the query in transit, which protects privacy and simultaneously defeats DNS-based monitoring - a genuine trade-off, not a free win. See [attacks](./06-offensive-security-part-1-attacks-and-web.md) and [DNSSEC](./05-security-foundations-part-4-protocols-audience-runbooks.md).

### NTP: why time is a security dependency

**NTP** (Network Time Protocol) synchronizes clocks over UDP 123. Servers are organized in **strata**: stratum 0 is the reference clock, stratum 1 is directly attached, stratum 2 syncs from stratum 1, and so on. A client measures round-trip delay and offset over several samples, then slews or steps its clock.

Time is not housekeeping. It is an input to authentication and to evidence:

- **Kerberos** (a ticket-based login protocol for Windows domains, explained in [chapter 05](./05-security-foundations-part-1-principles-and-identity.md)) rejects tickets whose timestamp differs from the domain controller's by more than the allowed skew, five minutes by default. A five-minute skew means users cannot log in, and the error (`KRB_AP_ERR_SKEW`) looks nothing like a clock problem.
- **Certificates** are only valid between `notBefore` and `notAfter`. A clock far enough off makes every TLS connection fail, and a clock slightly off makes expiry checks unreliable.
- **Log correlation** assumes a shared clock. With a five-minute skew between a firewall and a domain controller, your timeline puts the login before the connection that caused it, and the incident narrative is wrong.
- **TOTP and other time-based tokens** use 30-second windows, so skew breaks MFA.
- **JWT and signed assertions** carry `exp` and `nbf` claims validated against local time.
- **Forensics** depends on file timestamps, and a skewed clock silently corrupts the timeline you will present.

**Attacks.** NTP amplification used to be a major DDoS vector because a small spoofed request could trigger a large response from the `monlist` command; that command is disabled by default in modern versions, but the pattern (spoofed UDP source plus a large reply) recurs. Time spoofing is subtler: shift a host's clock to push a Kerberos ticket outside its validity window, to make a certificate appear expired, or to break a signature check. The defense is authenticated time - **NTS (Network Time Security)** (Network Time Security) - plus internal stratum-2 servers that sync from a small set of trusted upstreams, with monitoring for drift. Critical for [incident response](./07-defensive-security-part-3-incident-response-and-intel.md).

### IPAM: IP address management

**IPAM** is the process and tooling that tracks which addresses, subnets, and ranges are allocated to what. It integrates with DHCP and DNS so a lease, a name, and a record agree.

Without IPAM you cannot answer "what is `10.20.30.44`?" during an incident, you cannot tell whether a scanner's target range is production or a lab, and you accumulate overlapping ranges after every merger. The minimum viable version is a maintained spreadsheet with an owner per subnet; the mature version is a system that reconciles DHCP leases, DNS records, and switch ARP tables automatically. Attackers benefit from IPAM gaps directly: an unregistered address is an unmonitored address, and a stale DNS record pointing at a decommissioned host is a subdomain takeover waiting to happen.
