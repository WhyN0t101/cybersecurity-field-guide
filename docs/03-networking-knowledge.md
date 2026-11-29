# 03 - Networking Knowledge

[Previous: 02 Operating Systems & Virtualization](./02-operating-systems-and-virtualization.md) · [Guide home](../README.md) · [Next: 04 Certifications & Practice](./04-certifications-and-deliberate-practice.md)

> Topic: **Networking Knowledge**

If you understand packets, most security becomes obvious: spoofing is a forged header, MITM is a redirected conversation, scanning is asking questions of ports, and exfiltration is traffic you did not expect. This is the most important technical chapter in the guide.

Read it twice. The first pass gives you vocabulary. The second pass, with a packet capture open beside it, gives you understanding. Every section in the parts follows the same shape: what the thing is, how it actually works with real numbers, why an attacker cares, and the misconception that trips people up.

---

## Why it matters

You cannot:

- read a Wireshark capture without the OSI model,
- write a firewall rule without understanding ports and protocols,
- investigate an incident without DNS, ARP, and flow logs,
- exploit or defend a web app without HTTP and TLS.

Spend more time here than anywhere else in the first pass.

---

## Parts

This chapter is split into 5 parts. Read them in order. The hands-on labs, common mistakes and checklist stay on this page.

| Part | Covers |
| --- | --- |
| [Part 1 - Models and addressing](./03-networking-knowledge-part-1-models-and-addressing.md) | sections 1-3: OSI model, IP terminology, subnetting |
| [Part 2 - Topologies and devices](./03-networking-knowledge-part-2-topologies-and-devices.md) | sections 4-5: topologies, switches, routers, firewalls, VPNs |
| [Part 3 - LAN, DHCP and DNS](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md) | sections 6-7: LAN, MAN, WAN, WLAN, DHCP, DNS, NTP, IPAM |
| [Part 4 - VLAN, NAT and ports](./03-networking-knowledge-part-4-vlan-nat-and-ports.md) | sections 8-9: VLAN, DMZ, ARP, NAT, common protocols and ports |
| [Part 5 - Handshakes, storage and troubleshooting](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md) | sections 10-13: TCP and TLS handshakes, SSL and TLS, NAS and SAN, troubleshooting tools |

---

## Hands-on labs

### Lab 3.1 - See the layers

*Status: untested. Steps are written from the docs and have not been run.*

1. In Kali, start Wireshark on the lab interface.
2. On the Ubuntu VM, run `python3 -m http.server 8000`. From Kali, run `curl -I http://<your-ubuntu-vm-ip>:8000`.
3. Stop capture and expand one packet in each of: Ethernet II, IPv4, TCP, HTTP.
4. Write down source/destination MAC, IP, ports, and the HTTP method.

**Deliverable:** annotated screenshot with each OSI layer labeled.

**What good looks like:** you can point at the destination MAC and explain why it is the gateway's address rather than the server's, and you can state the header overhead in bytes.

### Lab 3.2 - DNS resolution chain

*Status: untested. Steps are written from the docs and have not been run.*

```bash
dig example.com
dig +trace example.com
dig A example.com @1.1.1.1
nslookup example.com 8.8.8.8
```

Compare answers. Clear your local DNS cache and repeat. Note TTL values.

**What good looks like:** you can name the four servers involved in the lookup and say which query was recursive and which were iterative.

### Lab 3.3 - Subnetting drill

*Status: untested. Steps are written from the docs and have not been run.*

Solve on paper first, then verify with `ipcalc` or [subnet calculators](https://www.calculator.net/ip-subnet-calculator.html):

1. Split `172.16.0.0/16` into 8 equal subnets. List network, broadcast, first/last host.
2. Given `192.168.5.130/27`, what subnet is it in? How many usable hosts?
3. You need 50 hosts. What is the smallest CIDR?
4. `10.1.1.1/30` - why is this common on router links?

**What good looks like:** you get the same answers on paper and in `ipcalc`, and you can explain the /27 answer without the calculator.

### Lab 3.4 - ARP and MITM observation (lab only)

*Status: untested. Steps are written from the docs and have not been run.*

A host-only network has no real gateway, so use two lab VMs as the pair: the **victim** (Windows, `192.168.56.30`) and a **stand-in gateway** (Ubuntu, `192.168.56.20`).

1. On Kali, enable forwarding so spoofed traffic still reaches its destination: `sudo sysctl -w net.ipv4.ip_forward=1`. Note the MAC of `192.168.56.20` with `arp -a` from the victim.
2. On Kali, run `sudo arpspoof -i eth0 -t 192.168.56.30 192.168.56.20` and, in a second terminal, `sudo arpspoof -i eth0 -t 192.168.56.20 192.168.56.30`. Ettercap works too.
3. From the victim, ping `192.168.56.20` and check `arp -a`: the MAC for `192.168.56.20` now matches Kali. The ping still succeeds because Kali forwards it.
4. Stop both spoofers, set `net.ipv4.ip_forward=0`, and clear the victim's ARP cache (`arp -d *` on Linux, `netsh interface ip delete arpcache` on Windows). Document what you saw, and link it to [ARP spoofing](./06-offensive-security-part-1-attacks-and-web.md).

> Only on your host-only lab network. Never on a shared/network you do not own.

**What good looks like:** you can show the exact two ARP replies that created the MITM and explain why the victim's traffic still worked.

### Lab 3.5 - TLS inspection

*Status: untested. Steps are written from the docs and have not been run.*

1. Capture with Wireshark: `curl https://example.com`.
2. Filter `tls.handshake`.
3. Identify ClientHello, ServerHello, Certificate, and the negotiated cipher suite.
4. Explain why the payload is unreadable but the SNI hostname may be visible.

**What good looks like:** you can name the negotiated version and key exchange group, and you can point to the exact field that leaks the hostname.

---

## Common mistakes

- Confusing a switch's MAC learning with a router's IP routing.
- Forgetting that `/24` has 256 addresses but only 254 usable hosts.
- Assuming DNS "resolves" means the service is reachable (ports/firewall still matter).
- Reading Wireshark bottom-up without thinking about layers.
- Using your real network interface for spoofing labs.
- Treating TLS as "the website is safe."
- Reading an IP address without its prefix, then assuming two addresses are on the same subnet.
- Believing NAT is a firewall, or that a VLAN is a security boundary without a policy at the router.
- Assuming a port number identifies a service, or that "closed" means "not there" rather than "filtered".
- Forgetting that a stateful firewall only permits return traffic for connections it already saw.
- Trusting a certificate because the padlock is present, without checking the name and chain.

---

## Checklist

- [ ] Understand the OSI Model
- [ ] Common Protocols and their Uses
- [ ] Common Ports and their Uses
- [ ] SSL and TLS Basics
- [ ] Basics of NAS and SAN
- [ ] IP Terminology: localhost, loopback, subnet mask, CIDR, default gateway
- [ ] Public vs Private IP Addresses
- [ ] Basics of Subnetting
- [ ] Understand the Terminology: VLAN, DMZ, ARP, DHCP, DNS, NAT
- [ ] Router
- [ ] Switch
- [ ] VPN
- [ ] LAN / MAN / WAN / WLAN
- [ ] Functions of each: DHCP, DNS, NTP, IPAM
- [ ] Network Topologies: Star, Ring, Mesh, Bus
- [ ] Understand these (network protocols): SSH, RDP, FTP, SFTP (SSH File Transfer Protocol), HTTP/HTTPS, SSL/TLS
- [ ] Understand Handshakes (TCP/TLS)
- [ ] Packet Sniffers
- [ ] Port Scanners
- [ ] Protocol Analyzers
- [ ] Troubleshooting Tools
- [ ] Common Commands

**Self-test:** [Appendix G](./appendix-g-self-test.md) has questions for this chapter.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [RFC 791, Internet Protocol](https://www.rfc-editor.org/rfc/rfc791)
- [RFC 793, TCP](https://www.rfc-editor.org/rfc/rfc793)
- [RFC 1035, DNS](https://www.rfc-editor.org/rfc/rfc1035)
- [RFC 4632, CIDR](https://www.rfc-editor.org/rfc/rfc4632)
- [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446)

---
