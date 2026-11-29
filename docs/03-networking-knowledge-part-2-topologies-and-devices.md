# 03 Networking Knowledge - Part 2 of 5: Topologies and devices

[03 Networking Knowledge hub](./03-networking-knowledge.md) · **Part 2 of 5: Topologies and devices** · [Part 3](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)

> Covers sections 4-5: topologies, switches, routers, firewalls, VPNs.

## Learning outcomes

By the end of this part you should be able to:

- Compare star, mesh, and hub-and-spoke topologies and their failure modes.
- Explain what a switch, router, firewall, and VPN each decide, and at which layer.
- Trace the path of a packet through a simple network diagram.
- Choose the device or control that enforces a given segmentation goal.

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

### BGP basics

*Concept only: no lab. Read it once, then apply it in your own lab or project.*

The internet is a set of autonomous systems (AS), each run by one organisation. The **Border Gateway Protocol (BGP)** exchanges which address prefixes each AS can reach, and each router picks a path based on policy and path length. BGP (Border Gateway Protocol) trusts its neighbours: a network that announces someone else's prefix can redirect traffic. Defences are route filtering, prefix limits, and Resource Public Key Infrastructure (RPKI) origin validation. For a home lab you will only see BGP in your ISP's routers and in the public route data, so treat this as background, not a lab task.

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

Security consequences: the tunnel authenticates endpoints, not users, unless you add user authentication on top. Split tunneling (only some traffic goes through the tunnel) can leak traffic around your inspection. And a VPN concentrator exposed to the internet is a high-value target - it is internet-facing, it terminates authentication, and a vulnerability there bypasses the perimeter entirely. Common protocols: WireGuard, IPsec, OpenVPN, TLS-based SSL VPN. See [secure vs insecure protocols](./05-security-foundations-part-4-protocols-audience-runbooks.md).
