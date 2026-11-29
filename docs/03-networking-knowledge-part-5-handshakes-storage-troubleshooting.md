# 03 Networking Knowledge - Part 5 of 5: Handshakes, storage and troubleshooting

[03 Networking Knowledge hub](./03-networking-knowledge.md) · **Part 5 of 5: Handshakes, storage and troubleshooting** · [Chapter labs and checklist](./03-networking-knowledge.md)

> Covers sections 10-13: TCP and TLS handshakes, SSL and TLS, NAS and SAN, troubleshooting tools.

---

<a id="tcp-handshake"></a>

## 10. Handshakes: TCP and TLS

### TCP three-way handshake

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: SYN (seq=x)
    S->>C: SYN-ACK (seq=y, ack=x+1)
    C->>S: ACK (ack=y+1)
    C->>S: HTTP GET / (data flows)
```

In detail, with real fields:

```text
1. Client -> Server   SYN
   flags: SYN
   seq:   3226184930        (random initial sequence number, ISN)
   options: MSS 1460, SACK permitted, window scale 8, timestamps

2. Server -> Client   SYN-ACK
   flags: SYN, ACK
   seq:   1180473921        (server's own ISN, independent)
   ack:   3226184931        (client's seq + 1)

3. Client -> Server   ACK
   flags: ACK
   seq:   3226184931
   ack:   1180473922        (server's seq + 1)
```

Each side picks a random **ISN** so an off-path attacker cannot guess sequence numbers and inject data. The **acknowledgement number** is always "the next byte I expect", which is why it is the peer's sequence plus one for a SYN (a SYN consumes one sequence number even though it carries no data). The **window** advertises how much data the receiver can buffer. The options negotiate MSS (maximum segment size), selective acknowledgement, window scaling, and timestamps.

State on each side: the client goes `SYN-SENT → ESTABLISHED`; the server goes `LISTEN → SYN-RECEIVED → ESTABLISHED`. A server that receives many SYNs and never completes the third step accumulates half-open connections - that is the **SYN flood**, mitigated by SYN cookies, which encode the connection state in the sequence number so no table entry is needed.

UDP has no handshake - that is why DNS is fast and why UDP amplification is possible. With no handshake, the source address is unverified, so a spoofed request produces a reply aimed at the victim.

### Teardown, resets, and what they tell you

A clean close takes four packets because TCP is full duplex:

```text
Client -> Server   FIN, ACK     "I have no more data"
Server -> Client   ACK          "noted"
Server -> Client   FIN, ACK     "I have no more data either"
Client -> Server   ACK          "noted"
```

The side that sends the first FIN enters `TIME_WAIT` for twice the maximum segment lifetime (typically 60 seconds) so a delayed duplicate cannot be mistaken for a new connection. A busy server with thousands of `TIME_WAIT` sockets is normal; a host with `TIME_WAIT` to thousands of destinations is a scan or a connection flood.

A **RST** ends a connection immediately, and where it comes from tells you what happened:

- RST in response to a SYN: nothing is listening on that port (or a firewall is rejecting rather than dropping).
- RST in the middle of an established connection: the application crashed, the firewall or an IPS reset it, or a middlebox lost state.
- No response at all: a firewall is dropping silently. "Filtered" in nmap terms.

### What a half-open scan looks like on the wire

A **SYN scan** (`nmap -sS`, the default when running as root) never completes the handshake:

```text
Probe:   Client -> Target   SYN, seq=random, dst port 22
Open:    Target -> Client   SYN, ACK          <- port is open
         Client -> Target   RST               <- tear down before it completes
Closed:  Target -> Client   RST, ACK          <- nothing listening
Filtered: no response (or ICMP unreachable)
```

Because the handshake never completes, the application never sees a connection and often never logs one - only the kernel's SYN handling is involved. That is why it is called "half-open" or "stealth". It is not invisible: firewalls, IDS, and NetFlow all see the SYN, and a host receiving thousands of SYNs from one source is obvious. Modern defenders detect scans by breadth (many destinations, few ports or many ports, few destinations) rather than by packet flags.

A **TCP connect scan** (`-sT`) uses the operating system's `connect()`, so it completes the handshake and appears in application logs. Use it when you do not have raw socket privileges; accept that it is noisier.

### TLS 1.3 handshake, in order

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: ClientHello (key_share, supported groups, SNI)
    S-->>C: ServerHello (key_share)
    Note over C,S: Everything below is encrypted with handshake keys
    S-->>C: EncryptedExtensions, Certificate, CertificateVerify, Finished
    C->>S: Finished
    Note over C,S: Application data, encrypted
```

### TLS 1.2 vs TLS 1.3

TLS wraps an application protocol in an authenticated, encrypted channel. The handshake establishes keys and proves identity.

**TLS 1.2** takes two round trips:

```text
Client -> Server: ClientHello        versions, cipher suites, SNI, random, supported groups
Server -> Client: ServerHello        chosen suite, random
                  Certificate        server cert chain
                  ServerKeyExchange  ECDHE public value, signed with the cert key
                  ServerHelloDone
Client -> Server: ClientKeyExchange  client ECDHE public value
                  ChangeCipherSpec
                  Finished           MAC over the handshake transcript
Server -> Client: ChangeCipherSpec
                  Finished
--- application data (AEAD: AES-GCM or ChaCha20-Poly1305) ---
```

**TLS 1.3** takes one round trip:

```text
Client -> Server: ClientHello        + key_share (guesses the group), supported_versions
Server -> Client: ServerHello        + key_share
                  {EncryptedExtensions, Certificate, CertificateVerify, Finished}
Client -> Server: {Finished}
--- application data ---
```

The differences that matter:

| Property | TLS 1.2 | TLS 1.3 |
| --- | --- | --- |
| Round trips | 2 | 1 (0-RTT on resumption) |
| Key exchange | ECDHE or RSA key transport | ECDHE/DHE only |
| Certificate | Sent in the clear | Encrypted |
| Cipher suites | Separate auth, key exchange, encryption choices | AEAD only, suites are just (AEAD, hash) |
| Legacy algorithms | RC4, 3DES, CBC, SHA-1 possible | Removed |
| Renegotiation | Possible | Removed |
| Forward secrecy | Optional | Effectively mandatory |

TLS 1.3's 0-RTT resumption sends data with the first flight, which is fast and **replayable** - an attacker who captures a 0-RTT flight can replay it. Servers should only allow 0-RTT for idempotent requests, and many disable it.

### What the certificate proves, and what ECDHE buys you

A certificate proves one thing cryptographically: **the holder of the private key corresponding to this public key is authorized by the signing CA to use this name**. It does not prove the site is honest, well configured, or the one you intended to visit. It proves the name-to-key binding, and only as far as you trust the CA.

In the handshake, the server signs its ephemeral key exchange parameters with the certificate's private key. That signature is what ties the certificate to *this* session - without it, an attacker could substitute their own key exchange.

**ECDHE** (Elliptic Curve Diffie-Hellman Ephemeral) generates a fresh key pair per session on each side, combines the public values into a shared secret, and then **discards the private values**. The session keys cannot be recovered from the long-term certificate key, because the certificate key was only used to sign.

That is **forward secrecy**: an attacker who records traffic today and steals the server's private key next year still cannot decrypt the recorded sessions, because the ephemeral secrets are gone. Contrast old TLS with **RSA key transport**, where the client encrypted the premaster secret with the server's long-term public key - anyone who later obtained that key could decrypt every recorded session. This is why "we will rotate the key if it leaks" is not a mitigation for recorded traffic.

### SNI: the name you cannot hide

**SNI** (Server Name Indication) is a field in the ClientHello carrying the hostname the client wants. It exists because one IP address hosts many sites, and the server must pick a certificate before it can decrypt anything.

In TLS 1.2, both SNI and the certificate are in the clear. In TLS 1.3 the certificate is encrypted, so SNI remains the plaintext name leak: a passive observer sees which site you visited even though the content is opaque. This is why network monitoring can still produce a useful domain list from encrypted traffic, and why **ECH** (Encrypted Client Hello) exists - it encrypts SNI by publishing the server's public key in DNS. ECH deployment is still limited, so assume SNI is visible.

**What to be able to explain:** the difference between symmetric and asymmetric encryption, why ephemeral key exchange gives forward secrecy, and what a certificate authority actually attests to. More in [05 - Basics of cryptography](./05-security-foundations-part-3-cryptography.md).

---

<a id="ssl-tls-basics"></a>

## 11. SSL and TLS basics

- **SSL** is deprecated (SSLv2/v3); **TLS 1.2/1.3** is current. People still say "SSL" colloquially.
- TLS provides confidentiality, integrity, and server authentication (plus optional client auth).
- A **certificate** binds a public key to a name, signed by a CA.
- Chain: leaf cert → intermediate CA → root CA in the trust store.
- Failure modes: expired cert, wrong hostname, self-signed, weak cipher, downgrade, misissued cert.
- TLS does **not** protect you from a malicious site with a valid cert, nor from a compromised endpoint.

### Chain of trust, and the validation steps in order

A **certificate authority** is an entity whose public key is already in your trust store, either because the operating system or browser vendor put it there after an audit. Everything else is derived from that decision.

The chain is: **root CA** (self-signed, in the trust store, rarely used directly) → **intermediate CA** (signed by the root, kept online, issues certificates) → **leaf/server certificate** (signed by the intermediate, presented by the server). The server sends the leaf and usually the intermediate; the client is expected to already have the root.

When a client connects, it validates in this order:

1. **Build the chain.** Start from the leaf, follow the issuer links (and the Authority Information Access extension) up to a certificate whose issuer is in the trust store.
2. **Verify every signature.** Each certificate's signature must verify with the public key of its issuer. A break anywhere invalidates the chain.
3. **Check validity dates** on every certificate in the chain, not just the leaf.
4. **Check the name.** The requested hostname must match a `subjectAltName` entry (wildcards cover one label only; the legacy `CN` is ignored by modern clients). `*.example.com` matches `www.example.com` but not `example.com` and not `a.b.example.com`.
5. **Check the constraints.** Intermediates must have `basicConstraints CA:TRUE`, respect path length limits, and the leaf must allow `serverAuth` in extended key usage.
6. **Check revocation** (CRL, OCSP, or a stapled response) - see below, and note that this step often soft-fails.
7. **Check the algorithm policy.** No SHA-1 signatures, no 512-bit RSA keys, no deprecated curves.
8. **Check Certificate Transparency** in browsers - the certificate should have signed timestamps from public logs, so a misissued certificate is detectable.

Only after all of that does the client accept the server's signature over the key exchange.

**Chain at a glance:**

```mermaid
flowchart LR
    L["Leaf certificate<br/>for the hostname"] -->|signed by| I["Intermediate CA"]
    I -->|signed by| R["Root CA<br/>in the trust store"]
    R --> OK{"Signatures, dates,<br/>name, usage, revocation<br/>all pass?"}
    OK -- yes --> T["Trusted"]
    OK -- no --> F["Reject"]
```

### Revocation and its weaknesses

A certificate can be compromised or misissued before it expires. **Revocation** is how the issuer says "stop trusting this one".

- **CRL** (Certificate Revocation List) - a signed list of revoked serial numbers published periodically. Weaknesses: it grows large, it is stale between publications, and clients cache it, so a certificate revoked an hour ago may still be accepted.
- **OCSP** (Online Certificate Status Protocol) - the client asks the CA about one certificate and gets a signed "good", "revoked", or "unknown". Weaknesses: it leaks the sites you visit to the CA, it adds latency, and it fails when the CA is unreachable.
- **OCSP stapling** - the server fetches the OCSP response and staples it to the handshake, removing the client's privacy leak and the extra connection. Weakness: the stapled response can be stale, and not all servers implement it.

The systemic weakness is **soft-fail**: most clients treat "cannot reach the revocation service" as "accept". An attacker who can block OCSP traffic therefore defeats revocation entirely. Hard-fail would break too much of the internet, so the industry is moving toward short-lived certificates (hours to days) and aggregated revocation data instead of real-time checks. When you assess a TLS setup, ask whether revocation is actually enforced or merely attempted.

### Common misconfigurations

| Misconfiguration | Consequence | Fix |
| --- | --- | --- |
| Expired or soon-to-expire certificate | Outage, and users trained to click through warnings | Monitoring with alerting before expiry, automated renewal |
| Hostname mismatch | Browser warning, broken API clients | Correct SAN entries, check all names the service answers on |
| Self-signed certificate on a public service | No identity assurance; users bypass warnings | Public CA, or a private CA distributed to clients |
| TLS 1.0/1.1 or SSLv3 enabled | Weak crypto, compliance failure | Disable; require TLS 1.2+ |
| CBC-mode or RC4 cipher suites | Padding oracle and related attacks | AEAD only (AES-GCM, ChaCha20-Poly1305) |
| No HSTS | Downgrade to HTTP on first visit, cookie theft | `Strict-Transport-Security` with a long max-age |
| Mixed content | Page is "HTTPS" but loads HTTP assets | Load everything over HTTPS, use CSP |
| Wildcard certificate shared across services | One key compromise affects every subdomain | Per-service certificates, or tightly scoped wildcards |
| Private key readable by the web user | Any file-read bug becomes a key theft | Restrict permissions, use an HSM or key store |
| TLS terminated at the load balancer, plaintext behind it | Internal traffic readable, no end-to-end integrity | Re-encrypt to the backend, or mTLS inside |
| No certificate pinning in mobile apps | Any trusted CA can impersonate the API | Pin the key or the CA, with a rotation plan |

### What TLS does not do

TLS does not make a site trustworthy, does not protect against a compromised server, does not hide the destination IP, and in TLS 1.2 does not hide the hostname. It does not stop an attacker who controls the endpoint from reading the plaintext after decryption. It also does not protect you from yourself: a phishing site with a valid certificate is still a phishing site. The padlock means "this connection is encrypted to a party that proved control of this name", nothing more.

---

<a id="nas-san"></a>

## 12. Basics of NAS and SAN

| Storage | Interface | Access | Use |
| --- | --- | --- | --- |
| NAS | Network (NFS/SMB) | File-level | Shared folders, backups |
| SAN | Block (iSCSI/Fibre Channel) | Block-level | Databases, VM datastores |

### File vs block, and why it changes the threat model

**NAS** exports a filesystem. The client says "open `/reports/q3.pdf`, read 4 KB at offset 1024", and the NAS server translates that into operations on its own disk. The server owns the filesystem, the permissions model, and the snapshots. Protocols: **NFS** (v3, v4) on Unix, **SMB** (2, 3) on Windows.

**SAN** exports raw blocks. The client says "read block 88213 from LUN 4", and the client's own operating system runs its own filesystem on top. The storage device has no idea what a file is. Protocols: **iSCSI** (SCSI over TCP, port 3260), **Fibre Channel** (dedicated fabric, not IP), **FCoE**.

The security consequence is the important part. With NAS, the server enforces file permissions, so a compromised client sees only what its credentials allow. With SAN, anyone who can reach the LUN sees the raw blocks - there is no per-file permission at the storage layer, only "can this initiator see this LUN". If an attacker gains access to the block device, they can read the filesystem directly, bypassing every file permission on it. That is why SAN access control is about **zoning** (which initiator ports may talk to which target ports) and **LUN masking** (which initiators may see which LUNs), not about users.

### Hardening

- **SMB:** require signing (blocks relay attacks), require SMB 3 encryption for sensitive shares, disable SMBv1, restrict 445 at the perimeter. SMB relay is the classic attack: an attacker coerces authentication and relays it to another server - signing is what stops it.
- **NFS:** restrict exports by host or subnet, use `root_squash` so a remote root is not treated as local root, prefer `sec=krb5p` (Kerberos with privacy) over `sec=sys`, and never export to `*`.
- **iSCSI:** enable **CHAP (Challenge-Handshake Authentication Protocol)** authentication (it is optional and often off), isolate the storage network, and prefer IPsec where the fabric crosses untrusted links. An unauthenticated iSCSI target on a flat network is a disk anyone can mount.
- **Encryption at rest** on the storage array protects against physical disk theft, not against a compromised host that has the key mounted.
- **Ransomware** targets backups specifically. Immutable snapshots, offline copies, and a tested restore procedure are the control - a mounted NAS share is reachable by the same credentials the ransomware already stole. See [backups and resiliency](./05-security-foundations-part-2-governance.md).

---

<a id="troubleshooting-tools"></a>

## Reverse proxies and TLS termination

A **reverse proxy** (nginx, HAProxy, a cloud load balancer) accepts client connections for a backend service and forwards them on. TLS termination means the proxy performs the TLS handshake and then talks to the backend, often over plain HTTP inside the network.

Three consequences matter for security:

- The certificate the client sees belongs to the proxy, so check the name on the proxy, not the backend.
- The backend sees the proxy's address unless the proxy adds headers such as `X-Forwarded-For`. Trust those headers only from the proxy's own address, or clients can forge them.
- Traffic between the proxy and the backend is unencrypted unless you re-encrypt it. On a shared network, that segment is part of your attack surface.

Check it with `curl -vI https://service.example` (the certificate and its chain) and by requesting the backend directly from inside the network.

## 13. Troubleshooting tools

### Reading tcpdump output

```text
$ sudo tcpdump -nn -i eth0 'tcp port 80'
14:32:07.418922 IP 192.168.1.20.51514 > 203.0.113.10.80: Flags [S], seq 3226184930, win 64240, options [mss 1460,sackOK,TS val 3312902 ecr 0,nop,wscale 8], length 0
14:32:07.431005 IP 203.0.113.10.80 > 192.168.1.20.51514: Flags [S.], seq 1180473921, ack 3226184931, win 65160, options [mss 1460,sackOK,TS val 998211 ecr 3312902,nop,wscale 7], length 0
14:32:07.431122 IP 192.168.1.20.51514 > 203.0.113.10.80: Flags [.], ack 1, win 502, options [nop,nop,TS val 3312903 ecr 998211], length 0
```

Read it left to right:

| Part | Value | Meaning |
| --- | --- | --- |
| Timestamp | `14:32:07.418922` | Capture time, microsecond resolution |
| Protocol | `IP` | Top-level protocol; could be `ARP`, `IP6`, `ICMP` |
| Source | `192.168.1.20.51514` | Source IP and port |
| Direction | `>` | Source to destination |
| Destination | `203.0.113.10.80` | Destination IP and port |
| Flags | `[S]`, `[S.]`, `[.]`, `[P.]`, `[F.]`, `[R]` | SYN, SYN-ACK, ACK, PSH-ACK, FIN-ACK, RST |
| Sequence | `seq 3226184930` | Relative or absolute depending on `-S` |
| Window | `win 64240` | Receive buffer advertised |
| Options | `mss 1460`, `wscale 8` | Negotiated parameters |
| Length | `length 0` | Payload bytes; 0 means pure header |

That trace is a clean handshake: SYN, SYN-ACK, ACK, and the connection is established. Useful flags: `-nn` (do not resolve names or ports - faster and unambiguous), `-e` (print MAC addresses), `-A` (print payload as ASCII (American Standard Code for Information Interchange)), `-X` (hex and ASCII (American Standard Code for Information Interchange)), `-s 0` (capture full packets; modern tcpdump defaults to a large snaplen), `-w file.pcap` (write for Wireshark), `-r file.pcap` (read).

A retransmission shows the same sequence number sent twice. A zero window (`win 0`) means the receiver's buffer is full and the sender must wait. Repeated SYNs with no SYN-ACK mean the server is unreachable or filtering. Those three patterns solve most "the app is slow" tickets.

### Wireshark display filters

Display filters are applied after capture, to what you already have. They are not the same syntax as capture filters.

```text
ip.addr == 192.168.1.20 && tcp.port == 443      all traffic to or from that host on 443
tcp.flags.syn == 1 && tcp.flags.ack == 0        SYN packets only (scan or connection start)
dns.qry.name contains "example"                 DNS queries for a name fragment
http.request.method == "POST"                   HTTP POSTs
tls.handshake.extensions_server_name            packets carrying SNI
arp.opcode == 2                                 ARP replies (spoofing candidates)
icmp.type == 3                                  destination unreachable
!(arp || dns || icmp)                           everything except noise
frame contains "password"                       byte search across the frame
tcp.analysis.retransmission                     retransmissions Wireshark detected
```

Notes: `&&`, `||`, `!` work, as do `and`, `or`, `not`; `==` and `eq` are equivalent; `tcp.port` matches either side, so use `tcp.dstport` when you mean one direction. Filters are case-sensitive for field names.

### Capture filters vs display filters

| | Capture filter | Display filter |
| --- | --- | --- |
| Syntax | BPF (`tcp port 80`) | Wireshark (`tcp.port == 80`) |
| Applied | Before capture, in the kernel | After capture, on the file |
| Effect | Discards packets permanently | Hides packets, keeps them |
| Use when | Traffic volume is high and you know the target | You are exploring or need everything |

A capture filter that is too narrow is the most common capture mistake: you realize the interesting traffic was on port 8080 after the file is closed, and it is gone.

### Scan types by packet and expected response

| Scan | Packet sent | Response if open | Response if closed | Notes |
| --- | --- | --- | --- | --- |
| TCP connect (`-sT`) | Full SYN, completes handshake | SYN-ACK, then ACK | RST | Uses `connect()`; appears in app logs |
| TCP SYN (`-sS`) | SYN only | SYN-ACK | RST-ACK | Half-open; needs root; default |
| UDP (`-sU`) | Empty UDP datagram | Application reply | ICMP port unreachable | "open\|filtered" ambiguity is common |
| ACK (`-sA`) | ACK | RST | RST | Maps firewall rules, not open ports |
| FIN/NULL/Xmas (`-sF/-sN/-sX`) | Odd flag combinations | No reply | RST | Works on some Unix stacks, not Windows |
| Version (`-sV`) | Protocol probes | Banner or protocol response | Varies | Service identification, not just state |
| Ping sweep (`-sn`) | ICMP echo or ARP | Echo reply | None | Host discovery before port scanning |

The ACK scan deserves a note because it confuses people: it never reports open ports. It reports whether a firewall is **stateful** (RST comes back, meaning the packet was not filtered) or **stateless with a drop rule** (no response). Use it to map a ruleset, not to find services.

```bash
nmap -sS -p- --min-rate 1000 192.168.56.10      # all TCP ports, fast
nmap -sU --top-ports 50 192.168.56.10           # common UDP services
nmap -sV -sC -p 22,80,443 192.168.56.10         # version detection + default scripts
nmap -sn 192.168.56.0/24                        # host discovery
```

Add `-Pn` when ICMP is blocked (otherwise nmap may declare the host down), `--reason` to see why a port got its state, and `-oA scan` to save normal, XML (Extensible Markup Language), and grepable output. Only scan your lab or systems with written permission.

### Other utilities

`ping`, `traceroute`, `dig`, `nslookup`, `netstat`/`ss`, `arp`, `route`, `curl`, `iptables`. Full table in [02](./02-operating-systems-and-virtualization.md); forensic use in [07](./07-defensive-security-part-3-incident-response-and-intel.md).

A quick triage order that works from the bottom up: `ip addr` (do I have an address?), `ip route` (do I have a gateway?), `ping <gateway>` (is the local link alive?), `ping 1.1.1.1` (is routing and NAT working?), `dig example.com` (is DNS working?), `curl -v https://example.com` (is the application working?). Each step isolates one layer, which is the OSI model doing real work.

---

**Previous:** [Part 4](./03-networking-knowledge-part-4-vlan-nat-and-ports.md) · **Next:** [Chapter labs and checklist](./03-networking-knowledge.md)
