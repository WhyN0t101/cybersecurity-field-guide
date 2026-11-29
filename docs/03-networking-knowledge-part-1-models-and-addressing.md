# 03 - Networking Knowledge - Part 1 of 3: Models and addressing

[03 - Networking Knowledge hub](./03-networking-knowledge.md) · **Part 1 of 3: Models and addressing** · [Part 2](./03-networking-knowledge-part-2-services-and-protocols.md)

> Covers sections 1-5: OSI, IP addressing, subnetting, topologies, switch/router/VPN.

---

<a id="osi-model"></a>

## 1. Understand the OSI model

OSI is a **reference model**: a way of splitting "send data to another machine" into seven separate jobs, so you can talk about one job without dragging in the other six. TCP/IP is the model actually implemented in every operating system; OSI is the vocabulary people use to describe it.

Think of shipping a parcel. You write the contents (application), pack it so it survives transit (presentation), track the shipment (session), choose a courier service level (transport), write the street address (network), hand it to the local depot that knows the next hop (data link), and put it on a truck (physical). The analogy breaks at the boundaries: real stacks do not have a clean "session" layer, TLS straddles layers 4 through 7, and ARP is a layer 2 protocol that carries layer 3 addresses. Treat OSI as a debugging checklist, not a wiring diagram.

| Layer | OSI name | Unit | Protocols / devices | What an attacker changes |
| --- | --- | --- | --- | --- |
| 7 | Application | Data | HTTP, DNS, SMTP, SSH | Requests, credentials, payloads |
| 6 | Presentation | Data | TLS, JPEG, JSON | Encoding, encryption |
| 5 | Session | Data | TLS session, NetBIOS | Session IDs, tokens |
| 4 | Transport | Segment / datagram | TCP, UDP, ports | Ports, sequence numbers |
| 3 | Network | Packet | IP, ICMP, IPsec, routers | Source IP, routing |
| 2 | Data Link | Frame | Ethernet, ARP, VLAN, MAC, switches | MAC, VLAN tags |
| 1 | Physical | Bits | Cable, fiber, radio, hubs | Signal, jamming |

### What each layer actually solves

**Layer 7, application.** The problem: two programs need a shared vocabulary for a task ("fetch this page", "resolve this name"). Layer 7 is that vocabulary plus its data. A concrete header field: the `Host:` header in an HTTP request, which tells a server hosting many sites which one you want. Attacks live here because this is where meaning exists - an injection payload is valid HTTP.

**Layer 6, presentation.** The problem: both ends must agree on how bytes represent information - character encoding, compression, serialization, encryption. A concrete field: the TLS record `content_type` byte, where `0x16` means handshake and `0x17` means application data. If the two sides disagree about this layer, you get garbled data rather than an error, which is why encoding bugs are so confusing to debug.

**Layer 5, session.** The problem: a conversation has state - who started it, how to resume it, when it ends. A concrete field: the TLS session ID or session ticket, which lets a client resume a previous encrypted session without a full handshake. Session handling is where token theft and session fixation live.

**Layer 4, transport.** The problem: many programs share one IP address, and some data must arrive complete and in order while other data must arrive fast. Layer 4 solves both with ports and with two protocols: TCP for ordered, retransmitted streams; UDP for fire-and-forget datagrams. A concrete field: the TCP destination port, 16 bits, which selects the receiving process. This layer is where port scanning, SYN floods, and most firewall rules operate.

**Layer 3, network.** The problem: deliver a packet across many independent networks that do not share a link technology, using an address that is globally meaningful. A concrete field: the IPv4 **TTL** (time to live), 8 bits, decremented by every router; when it hits zero the packet is dropped and an ICMP Time Exceeded is returned - which is exactly how `traceroute` works. Source IP spoofing is a layer 3 attack.

**Layer 2, data link.** The problem: move a frame across one physical link to the next device, using an address that is local to that link. A concrete field: the Ethernet **EtherType**, 2 bytes, where `0x0800` means "the payload is IPv4", `0x86DD` means IPv6, and `0x8100` means "there is an 802.1Q VLAN tag next". MAC spoofing and VLAN tag manipulation are layer 2 attacks.

**Layer 1, physical.** The problem: turn bits into a signal that survives the medium - voltage on copper, light in fiber, radio in air. There is no header here; the "field" is the line code, speed, and duplex setting. Cable taps, jamming, and bad optics are layer 1 problems, and a surprising number of "network outages" are a duplex mismatch or a failing cable.

### Encapsulation, shown as a real request

**Encapsulation** is each layer wrapping the layer above it in its own header. Here is one HTTP request from a laptop at `192.168.1.20` to a web server at `203.0.113.10`, shown as it exists on the wire:

```text
[ Ethernet II ]                                    14-byte header
  dst MAC   00:11:22:33:44:55   <- the default gateway, NOT the web server
  src MAC   aa:bb:cc:00:11:22   <- the laptop's NIC
  type      0x0800              <- payload is IPv4
  [ IPv4 ]                                         20-byte header
    version/IHL  4 / 5
    total length 77
    TTL          64              <- becomes 63 at the first router
    protocol     6               <- 6 = TCP, 17 = UDP, 1 = ICMP
    src          192.168.1.20
    dst          203.0.113.10
    [ TCP ]                                        20-byte header
      src port   51514           <- ephemeral port chosen by the OS
      dst port   80              <- the server's listening port
      seq        3226184930
      flags      PSH, ACK
      window     64240
      [ HTTP ]                                     37 bytes of payload
        GET / HTTP/1.1
        Host: example.com
```

Three things in that diagram are worth memorizing, because they explain most beginner confusion:

1. **The destination MAC is the gateway, not the server.** MAC addresses only have meaning on the local link. To reach a remote IP, the host addresses the frame to its router and the packet to the server.
2. **Each layer only reads its own header.** The switch reads Ethernet and stops. The router reads IP and stops. The server's kernel reads TCP, then hands the payload to the web server, which reads HTTP.
3. **Overhead is real.** 14 + 20 + 20 = 54 bytes of headers before any data. With a 1500-byte **MTU**, the largest TCP payload is 1460 bytes, which is why the SYN carries an MSS option of 1460.

**Decapsulation** is the reverse. The receiving NIC checks the frame check sequence, the kernel matches the destination MAC (or accepts it as broadcast), strips Ethernet, checks the IP header and confirms the destination IP is local, strips IP, matches the TCP port to a socket, strips TCP, and writes the 37 bytes into the web server's read buffer. If any check fails at a layer, the packet dies there and the failure is reported at that layer.

Between the laptop and the server, the frame is rebuilt at every hop. The router strips the Ethernet header, decrements TTL, consults its routing table, then builds a **new** Ethernet header for the next link with its own MAC as source. The IP addresses never change (unless NAT rewrites them - see [NAT](./03-networking-knowledge-part-2-services-and-protocols.md#vlan-dmz-arp-nat)). This is why `traceroute` can see each hop but a packet capture in the middle shows different MACs than the sender's capture.

**Gotcha:** people say "the packet has a MAC address". It does not. A packet has IP addresses; the frame carrying it has MAC addresses, and those change every hop.

### What changes per hop

| Field | Changes per hop? | Why |
| --- | --- | --- |
| Ethernet source and destination MAC | Yes, rewritten at every router | Link-local: each link needs its own frame |
| IP source and destination | No, unless NAT rewrites them | End-to-end identity of the conversation |
| TTL | Decremented at each router | Stops loops; each expiry reply reveals a hop to `traceroute` |
| TCP or UDP ports | No, unless NAT or PAT rewrites them | End-to-end session identifiers |

### Where switches, routers, and firewalls sit, and why

Each device can only enforce policy on fields it can see:

| Device | Layer | Decides using | Cannot see |
| --- | --- | --- | --- |
| Hub | 1 | Nothing - repeats every bit | Everything above the wire |
| Switch | 2 | Destination MAC + VLAN | IP addresses, ports, payload |
| Router | 3 | Destination IP + routing table | Ports (classic), payload |
| Stateful firewall | 3-4 | 5-tuple + connection state | Payload (classic) |
| NGFW / proxy | 3-7 | 5-tuple, state, application data | Encrypted payload without inspection |

That table is the whole argument for defense in depth. A switch cannot block "port 445" because it never reads ports. A router cannot tell a benign HTTP GET from an SQL injection. A firewall that only sees encrypted bytes cannot inspect the request inside TLS unless it terminates and re-originates the connection, which is a policy decision with its own risks.

When troubleshooting, ask "at which layer does the symptom first appear?" - that is the [OS-independent method](./01-fundamental-it-skills.md#troubleshooting) from chapter 01. Link light but no ping is layer 1 or 2. Ping works but the web page does not is layer 4 or 7. Everything works for small transfers but large ones hang is usually MTU.

**Mnemonic:** *Please Do Not Throw Sausage Pizza Away* (Physical, Data link, Network, Transport, Session, Presentation, Application).

---

<a id="ip-terminology"></a>

## 2. IP terminology

| Term | Meaning |
| --- | --- |
| IP address | Logical address for a host on an IP network (IPv4 32-bit, IPv6 128-bit) |
| Subnet mask | Splits address into network portion + host portion |
| CIDR | Compact mask notation: `/24` = 255.255.255.0 |
| Default gateway | Router that forwards traffic off the local network |
| Loopback | Interface that points to the local machine (`127.0.0.1`, `::1`) |
| localhost | Hostname resolving to loopback |
| MTU | Maximum transmission unit; fragmentation happens above it |
| TTL / hop limit | Decrements each router; prevents infinite loops |

### An address is just 32 bits

An IPv4 address is a 32-bit number written as four **octets** (8 bits each) in decimal, separated by dots. The decimal form is a convenience for humans; the network only ever sees bits.

```text
192        .168        .5          .130
11000000   .10101000   .00000101   .10000010
```

Reading bits left to right within an octet, the place values are 128, 64, 32, 16, 8, 4, 2, 1. So `11000000` is 128 + 64 = 192. `10000010` is 128 + 2 = 130. Practice converting a few addresses by hand once; every subnetting question becomes easy afterward, and you stop trusting calculators you cannot check.

### Network portion and host portion

A **subnet mask** is a 32-bit pattern of leading 1s followed by 0s. The 1s mark the **network portion**; the 0s mark the **host portion**. The prefix length after the slash is simply the count of 1s.

```text
address   192.168.5.130    11000000.10101000.00000101.10000010
mask      255.255.255.224  11111111.11111111.11111111.11100000   (/27, 27 ones)
network   192.168.5.128    11000000.10101000.00000101.10000000   (address AND mask)
```

The mask works because of a bitwise **AND**: a bit ANDed with 1 keeps its value, a bit ANDed with 0 becomes 0. So ANDing the address with the mask zeroes the host bits and leaves the network bits untouched. That single operation is what "is this address on my subnet?" means: the host ANDs its own address with its mask, ANDs the destination with the same mask, and compares the two results. Equal means local delivery (ARP for the destination). Different means send to the default gateway.

### Computing network, broadcast, first host, last host

Given an address and a prefix, there is a fixed procedure:

1. Write the mask in binary and find the **block size** for the octet that is split: `block = 256 - mask_octet`. For `/27`, the interesting octet is 224, so block = 32.
2. Find the largest multiple of the block size that is less than or equal to the address octet. That is the **network address**.
3. **Broadcast** = network + block - 1.
4. **First host** = network + 1. **Last host** = broadcast - 1.
5. Usable hosts = block - 2 (network and broadcast are reserved).

For `192.168.5.130/27`: block 32, multiples are 0, 32, 64, 96, 128, 160. 130 falls between 128 and 160, so the network is `192.168.5.128`, broadcast is `192.168.5.159`, usable hosts are `.129` through `.158`, and there are 30 of them.

If the prefix is shorter than /24, the split octet is earlier and the later octets go entirely to hosts. `10.20.30.40/16` has a block size of 1 in the second octet (mask 255.255.0.0), so the network is `10.20.0.0`, broadcast is `10.20.255.255`, and hosts run from `10.20.0.1` to `10.20.255.254`.

### The rest of the vocabulary

- **Default gateway** - the router a host sends to when the destination is not on its own subnet. It must be an address on the same subnet as the host; a gateway outside your subnet is unreachable, which is a common misconfiguration.
- **Loopback** - `127.0.0.0/8` on IPv4, `::1` on IPv6. Traffic to loopback never touches a NIC. Useful for testing a local service without exposing it, and useful to attackers because a service bound only to `127.0.0.1` is not reachable from the network.
- **MTU** - the largest frame payload a link will carry, 1500 bytes on standard Ethernet. Larger packets are fragmented (IPv4) or dropped with an ICMP "fragmentation needed" (IPv6, and IPv4 with the DF bit set). VPNs and tunnels lower the effective MTU, which is why "the site loads but file uploads hang" is often an MTU problem.
- **TTL** - starts at 64 (Linux), 128 (Windows), or 255 (network equipment), and drops by one per router. The initial value leaks the sender's OS, and unusual TTLs are a fingerprinting signal.

### Public, private, and the address you see when DHCP fails

| Range | CIDR | Use |
| --- | --- | --- |
| 10.0.0.0 - 10.255.255.255 | 10.0.0.0/8 | Large private networks |
| 172.16.0.0 - 172.31.255.255 | 172.16.0.0/12 | Medium private networks |
| 192.168.0.0 - 192.168.255.255 | 192.168.0.0/16 | Home/small office |
| 127.0.0.0 - 127.255.255.255 | 127.0.0.0/8 | Loopback |
| 169.254.0.0 - 169.254.255.255 | 169.254.0.0/16 | Link-local (DHCP failed) |

**Private** addresses (RFC 1918) are not routable on the internet. Every organization can reuse them because edge devices translate them to public addresses with [NAT](./03-networking-knowledge-part-2-services-and-protocols.md#vlan-dmz-arp-nat). That saves IPv4 space and gives a side benefit: internal addressing is invisible from outside, so an attacker cannot directly address an internal host. The cost is that NAT breaks end-to-end connectivity, which is a security and operational trade-off you will meet repeatedly.

A **169.254.x.x** address is **APIPA** (Automatic Private IP Addressing). It means the host sent DHCPDISCOVER, waited, and got no DHCPOFFER, so it self-assigned a link-local address and can only talk to other hosts on the same physical segment. It has no gateway, no DNS, and no route off the link. In practice: "connected, no internet", and the cause is a dead DHCP server, a VLAN mismatch, a blocked DHCP relay, or an exhausted scope. Do not treat it as a valid address in an incident - a host with a 169.254 address is a host that never joined the network.

Other ranges worth recognizing: `100.64.0.0/10` is carrier-grade NAT space (you will see it on mobile and some ISP links); `192.0.2.0/24`, `198.51.100.0/24`, and `203.0.113.0/24` are documentation ranges used in examples like this chapter; `224.0.0.0/4` is multicast; `255.255.255.255` is local broadcast.

**IPv6 in one paragraph:** 128 bits written as eight hex groups. There is no NAT requirement because the address space is large enough to give every device a globally unique address, though firewalls still filter. `fe80::/10` is link-local (the IPv6 equivalent of APIPA, but always present, not a failure). Hosts commonly get addresses by **SLAAC** (router advertisements) rather than DHCP. Security consequences: no NAT means no accidental hiding, so host firewalls and ingress filtering matter more; ICMPv6 is not optional (neighbor discovery depends on it), so blocking all ICMPv6 breaks the network.

**Gotcha:** a `10.x` or `192.168.x` address tells you nothing about where a host is. Two companies can use `10.0.0.0/8` identically. Location comes from routing and inventory, not from the number.

---

<a id="subnetting"></a>

## 3. Basics of subnetting

Subnetting is borrowing bits from the host portion to create more network portions. You do it to control broadcast scope, to create policy boundaries that map to firewall rules and VLANs, and to avoid wasting addresses.

```text
192.168.10.0/24  → 256 addresses (254 usable)
192.168.10.0/25  → 128 addresses (126 usable)
192.168.10.0/26  →  64 addresses ( 62 usable)
192.168.10.0/27  →  32 addresses ( 30 usable)
192.168.10.0/28  →  16 addresses ( 14 usable)
192.168.10.0/30  →   4 addresses (  2 usable, point-to-point)
192.168.10.0/32  →   1 address (host route)
```

**Quick table to memorize:**

| CIDR | Mask | Hosts | Block size in last octet |
| --- | --- | --- | --- |
| /8 | 255.0.0.0 | 16,777,214 | - |
| /16 | 255.255.0.0 | 65,534 | - |
| /24 | 255.255.255.0 | 254 | 256 |
| /25 | 255.255.255.128 | 126 | 128 |
| /26 | 255.255.255.192 | 62 | 64 |
| /27 | 255.255.255.224 | 30 | 32 |
| /28 | 255.255.255.240 | 14 | 16 |
| /29 | 255.255.255.248 | 6 | 8 |
| /30 | 255.255.255.252 | 2 | 4 |

### The procedure

1. **Decide the constraint.** Either "I need N subnets" or "I need H hosts per subnet". You cannot optimize both at once.
2. **Convert to bits.** Subnets: find the smallest `n` where `2^n >= N`. Hosts: find the smallest `h` where `2^h - 2 >= H`.
3. **Compute the new prefix.** New prefix = 32 - h, or old prefix + n.
4. **Compute the block size.** In the octet where the prefix ends, `block = 256 - mask_octet`.
5. **Lay out boundaries.** Subnets start at 0 and step by the block size: 0, 32, 64, 96, and so on, up to 256 - block.
6. **Fill in four numbers per subnet.** Network, first host, last host, broadcast.

If you can do step 4 quickly, you can subnet in your head. `/27` means mask 224 means block 32 means boundaries at 0, 32, 64, 96, 128, 160, 192, 224. Everything else follows.

### Worked example 1 - four equal subnets

Split `10.20.30.0/24` into 4 equal subnets.

- Need 4 subnets → `2^2 = 4` → borrow 2 bits → `/26`, block size 64.
- `10.20.30.0/26` (hosts .1-.62)
- `10.20.30.64/26` (hosts .65-.126)
- `10.20.30.128/26` (hosts .129-.190)
- `10.20.30.192/26` (hosts .193-.254)

First and last address of each subnet are network and broadcast, unusable by hosts. Check: 4 subnets x 64 addresses = 256, which is the original /24. If your subnets do not add back up to the parent, you made an arithmetic error.

### Worked example 2 - an address that is not on a boundary

`192.168.5.130/27`. This is the case that trips people up, because `.130` is not a multiple of 32.

- Mask for `/27` is `255.255.255.224`, so the block size is `256 - 224 = 32`.
- Boundaries: 0, 32, 64, 96, 128, 160, 192, 224.
- `.130` sits between 128 and 160, so the network is **192.168.5.128**.
- Broadcast is `128 + 32 - 1 = 159`, so **192.168.5.159**.
- Usable range is **192.168.5.129 to 192.168.5.158** - 30 addresses.
- The next subnet is `192.168.5.160/27`, and `.160` is its network address, not a host.

Now compare with `192.168.5.130/26`: block size 64, boundaries 0, 64, 128, 192. The network becomes `192.168.5.128`, broadcast `192.168.5.191`, and the host sits in a 62-host subnet. Same address, different mask, completely different subnet. **The mask is half the address.** Never read an IP without its prefix.

### Worked example 3 - sizing from a host count

You need 50 usable hosts.

- `2^5 - 2 = 30`, too small. `2^6 - 2 = 62`, enough. So h = 6.
- Prefix = 32 - 6 = `/26`.
- On `172.16.4.0/24`, the first `/26` is `172.16.4.0/26`: network `.0`, hosts `.1-.62`, broadcast `.63`.

Two special cases: a point-to-point router link needs 2 addresses, so `/30` gives exactly 2 usable. A `/31` also works on modern point-to-point links (RFC 3021) because there is no need for a broadcast address, but some platforms still refuse it. A `/32` is a single host route, used for loopbacks and for firewall rules that must match one address.

### Worked example 4 - VLSM, splitting unevenly

**VLSM** (variable length subnet mask) means using different prefix lengths inside the same parent block, so a 100-host segment does not waste a /24 while a 2-host router link wastes a /24 too. The rule: **allocate largest first**, so the big blocks get aligned space and the small ones fill the gaps.

Parent: `172.16.10.0/24`. Requirements: 100 hosts, 50 hosts, 25 hosts, and one router link (2 hosts).

| Segment | Needed | Prefix | Network | Usable range | Broadcast |
| --- | --- | --- | --- | --- | --- |
| Users | 100 | /25 (126) | 172.16.10.0 | .1 - .126 | .127 |
| Servers | 50 | /26 (62) | 172.16.10.128 | .129 - .190 | .191 |
| Management | 25 | /27 (30) | 172.16.10.192 | .193 - .222 | .223 |
| Router link | 2 | /30 (2) | 172.16.10.224 | .225 - .226 | .227 |

`.228` through `.255` remains free - a /30 and a /29, or room for growth. Notice that each block starts exactly where the previous one ended plus one, because each block size is a power of two and the allocations are aligned to their own size.

VLSM is where subnetting stops being an exam exercise and becomes design. The segmentation you choose here becomes the VLAN list, the firewall rule set, and the incident scoping boundary later.

**Why security people care:** VLANs, firewall rules, scopes, and incident scoping all depend on knowing which addresses belong together. "Is `10.20.30.44` in the server VLAN or the user VLAN?" is a question you will ask at 2 a.m., and the answer comes from the mask.

**Gotcha:** a /24 has 256 addresses but 254 usable hosts, and the two unusable ones are not "reserved for the router". They are the network address (all host bits 0) and the broadcast (all host bits 1). The gateway is just one of the usable addresses that everyone agreed to point at.

---

<a id="network-topologies"></a>

## 4. Network topologies

| Topology | Shape | Trade-off |
| --- | --- | --- |
| Star | Devices → central switch | Most common; central point of failure |
| Ring | Devices in a loop | Deterministic path; one break affects all |
| Mesh | Every device connected to many | Resilient, expensive; full mesh = n(n-1)/2 links |
| Bus | Single shared backbone | Legacy; collisions, hard to troubleshoot |

The trade-off is not aesthetic. Three properties decide it: **failure domain** (how much breaks when one component dies), **collision domain** (how many devices compete for the same transmission medium), and **cost** (cabling, ports, and operational effort).

**Star.** Every device has a dedicated link to a central switch. A cable failure affects one host, and the switch port tells you which. The central switch is a single point of failure, which is why real networks use redundant switches and dual-homed servers. Collision domains are per-port, so a modern star is collision-free.

**Ring.** Each device connects to two neighbors. A single break can be survived if the ring wraps (a "ring protection" scheme), but a break in a simple ring splits it. Ring is still used in metro and industrial networks where deterministic failover time matters more than simplicity.

**Mesh.** Every node connects to several others. A full mesh is `n(n-1)/2` links, which becomes unaffordable quickly (10 nodes = 45 links, 100 nodes = 4,950). Partial mesh is the realistic version: core routers fully meshed, edge devices singly attached. Mesh minimizes failure domains and maximizes cost.

**Bus.** One shared cable with taps. Every transmission is heard by every device, so all devices share one collision domain, and a break or a missing terminator takes down the whole segment. Legacy, but worth knowing because the term "broadcast domain" comes from this world and because industrial and automotive networks still use bus variants.

**Modern Ethernet is physically star, logically switched.** The cabling looks like a star; the switch makes it behave like a set of independent point-to-point links.

### What spine-leaf solves

Traditional datacenter design was three tiers: access switches, aggregation, and core. It worked until east-west traffic (server to server) dominated. In a three-tier design, two servers on different access switches may be three hops apart, oversubscribed at the aggregation layer, and pinned to one path.

**Spine-leaf** is a two-tier folded Clos: every leaf switch connects to every spine switch, and servers connect only to leaves. Any server reaches any other server in exactly two hops (leaf → spine → leaf), and there are many equal-cost paths, so traffic spreads across all spines. Adding capacity means adding a spine or a leaf, not redesigning the core.

Security consequence: because every server-to-server flow crosses a spine, that is the natural place to insert firewalls and inspection, and because paths are equal-cost, a stateful device in the middle must see both directions or it will drop the return traffic. That is a recurring design constraint in cloud and datacenter security.

---

<a id="devices"></a>

## 5. Switch, router, VPN

| Device | Layer | Job |
| --- | --- | --- |
| Switch | 2 | Forwards frames by MAC address; separates collision domains |
| Router | 3 | Forwards packets by IP; separates broadcast domains |
| Firewall | 3-7 | Enforces policy on traffic flows |
| Access point | 1-2 | Connects wireless clients to wired network |
| VPN gateway | 2-7 | Encrypted tunnel over an untrusted network |

### Switch: MAC learning, flooding, and the CAM table

A switch is a self-configuring bridge. It maintains a **CAM table** (content-addressable memory; also called the MAC address table or forwarding table) mapping `MAC + VLAN → port`.

It learns from source addresses. When a frame arrives on port 7 with source `aa:bb:cc:00:11:22`, the switch records "this MAC is out port 7" and starts a 300-second aging timer. It forwards using the destination address:

- **Known unicast:** destination MAC is in the table → forward out that one port.
- **Unknown unicast:** destination MAC is not in the table → **flood** out every port in the VLAN except the ingress port. The reply teaches the switch where the destination lives.
- **Broadcast** (`ff:ff:ff:ff:ff:ff`) and **multicast** → flood within the VLAN.

That flooding behavior is the reason a switch is not a security boundary by itself: an attacker who can fill the CAM table (a **CAM table overflow**, sending thousands of frames with random source MACs) forces the switch into fail-open flooding, and then the attacker sees traffic that was not addressed to them. Port security (limiting learned MACs per port) and dynamic ARP inspection are the defenses. A switch also never changes the frame's MAC addresses or IP header - it only decides which port to use.

### Router: routing table and longest-prefix match

A router receives a packet, checks the destination IP against its **routing table**, and forwards out the matching interface toward the next hop. It decrements TTL and rewrites the layer 2 header for the next link.

```text
$ ip route
default via 192.168.1.1 dev eth0 proto dhcp metric 100
192.168.1.0/24 dev eth0 proto kernel scope link src 192.168.1.20
10.20.0.0/16 via 192.168.1.254 dev eth0
10.20.30.0/24 via 192.168.1.253 dev eth0
```

For a packet to `10.20.30.5`, three routes match: `default` (/0), `10.20.0.0/16`, and `10.20.30.0/24`. The router uses **longest-prefix match**: the most specific route wins, so `/24` is chosen and the packet goes to `192.168.1.253`, even though a shorter route also covers the address.

Longest-prefix match is a security-relevant rule. A more specific route can silently redirect traffic - adding `10.20.30.0/24` pointing at an attacker-controlled next hop beats the legitimate `/16` every time. Route injection, whether via a routing protocol or a misconfigured static route, is a traffic-interception technique that leaves no ARP anomaly to find.

If no route matches and there is no default, the router drops the packet and returns ICMP "destination network unreachable". If a route points out an interface but the next hop is unresolvable, you get "host unreachable". Those two ICMP messages tell you which lookup failed.

### Firewall: state, not just rules

A **stateless** ACL filters each packet independently, so it needs an explicit rule for return traffic. A **stateful** firewall builds a **connection table** from the first packet it permits and then allows the return traffic automatically.

```text
Proto  Source              Destination         State        Timeout
TCP    192.168.1.20:51514  203.0.113.10:443    ESTABLISHED  3580s
TCP    192.168.1.21:51515  198.51.100.25:22    ESTABLISHED  3402s
UDP    192.168.1.20:53001  192.168.1.1:53      UNREPLIED    18s
```

The table entry is keyed on the 5-tuple (protocol, source IP, source port, destination IP, destination port), and the firewall tracks TCP sequence numbers so it can reject packets that do not fit the expected stream. Three consequences follow:

1. **No entry, no passage.** Inbound connections from the internet are dropped because no table entry exists and no rule permits them. This is why NAT and firewalls together block unsolicited inbound traffic.
2. **UDP and ICMP get pseudo-state.** There is no handshake, so the firewall invents a timer. A UDP reply arriving after the timer expires is dropped, which is why some protocols need longer timeouts.
3. **Asymmetric routing breaks it.** If the reply takes a different path and never reaches the firewall, the connection fails even though both directions are permitted. This is the classic "it works when I test from the server but not from the client" bug.

**Gotcha:** "the firewall allows port 443" does not mean "the firewall allows your connection". A stateful firewall allows the *response* to an outbound connection, not an unsolicited inbound one. Reading the rule base without the state table leads to wrong conclusions during incidents.

### VPN: what the tunnel actually wraps

A **VPN** gives you a private path over a public network using three ingredients: **encapsulation** (wrap the original packet in a new one), **encryption** (hide the contents), and **authentication** (prove who is on each end).

What gets wrapped depends on the protocol:

```text
WireGuard (tunnel mode, conceptually):
[ outer IP | UDP 51820 | WireGuard header | encrypted( [ inner IP | inner TCP/UDP | payload ] ) ]

IPsec ESP (tunnel mode):
[ outer IP | ESP header (SPI, seq) | encrypted( [ inner IP | payload ] ) | ESP trailer | ICV ]

TLS VPN:
[ outer IP | TCP 443 | TLS record | inner protocol frames ]
```

The **inner** packet keeps its original private addresses. That is the point: the two VPN endpoints behave as if they were on the same network, and the outer network only sees encrypted bytes between two public IPs. A site-to-site VPN connects two gateways; a remote-access VPN terminates on a concentrator and gives each client an address from a pool.

Security consequences: the tunnel authenticates endpoints, not users, unless you add user authentication on top. Split tunneling (only some traffic goes through the tunnel) can leak traffic around your inspection. And a VPN concentrator exposed to the internet is a high-value target - it is internet-facing, it terminates authentication, and a vulnerability there bypasses the perimeter entirely. Common protocols: WireGuard, IPsec, OpenVPN, TLS-based SSL VPN. See [secure vs insecure protocols](./05-security-foundations.md#secure-vs-unsecure-protocols).

---

**Previous:** [Chapter hub](./03-networking-knowledge.md) · **Next:** [Part 2](./03-networking-knowledge-part-2-services-and-protocols.md)
