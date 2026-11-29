# Appendix C - Glossary

[Guide home](../README.md) · [Previous: Appendix B - Toolkit](./appendix-b-toolkit.md) · [Topic index](./topic-index.md)

Common terms and abbreviations used across the guide. Definitions are short on purpose; follow the links for the full explanation.

---

## A

- **ACL** - Access Control List; a set of allow/deny rules attached to an object or interface. [02](./02-operating-systems-and-virtualization.md#permissions), [07](./07-defensive-security-part-1-detection-and-hardening.md#hardening-concepts)
- **APT** - Advanced Persistent Threat; a well-resourced, long-term attacker. [06](./06-offensive-security-part-1-attacks-and-web.md#threat-classification)
- **ARP** - Address Resolution Protocol; maps IPv4 addresses to MAC addresses on a local network. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md#vlan-dmz-arp-nat)
- **ATT&CK** - MITRE Adversarial Tactics, Techniques, and Common Knowledge; a catalogue of attacker behavior. [05](./05-security-foundations-part-2-governance.md#frameworks)
- **Availability** - Systems and data are usable when needed; one leg of CIA. [05](./05-security-foundations-part-1-principles-and-identity.md#cia-triad)

## B

- **BCP 38** - Best practice of filtering packets with forged source IPs at network ingress. [06](./06-offensive-security-part-1-attacks-and-web.md#common-attacks)
- **Blue team** - Defenders: monitoring, hardening, incident response. [05](./05-security-foundations-part-2-governance.md#teams)
- **Botnet** - Network of compromised machines under attacker control. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#malware)
- **Buffer overflow** - Writing past a memory buffer, potentially altering control flow. [06](./06-offensive-security-part-1-attacks-and-web.md#common-attacks)
- **BYOD** - Bring Your Own Device; a policy that increases endpoint and data risk.

## C

- **CIDR** - Classless Inter-Domain Routing; compact subnet notation such as `/24`. [03](./03-networking-knowledge-part-1-models-and-addressing.md#ip-terminology)
- **CIA triad** - Confidentiality, Integrity, Availability. [05](./05-security-foundations-part-1-principles-and-identity.md#cia-triad)
- **CIS Controls / Benchmarks** - Prioritized controls and product hardening guidance. [05](./05-security-foundations-part-2-governance.md#standards)
- **C2 / C&C** - Command and control infrastructure used by attackers. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#malware)
- **CSRF** - Cross-Site Request Forgery; forces a victim's browser to send an unwanted request. [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10)
- **CVE / CVSS** - Identifier for a known vulnerability / score for its severity. [07](./07-defensive-security-part-4-hunting-forensics-malware.md#vulnerability-management)

## D

- **DAC** - Discretionary Access Control; owner decides permissions. [02](./02-operating-systems-and-virtualization.md#permissions)
- **DHCP** - Dynamically assigns IP configuration to clients (DORA flow). [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md#functions-of-each)
- **DMZ** - Isolated network segment for public-facing services. [05](./05-security-foundations-part-1-principles-and-identity.md#defense-in-depth)
- **DNS** - Domain Name System; translates names to IP addresses. [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md#functions-of-each)
- **DNSSEC** - Cryptographic signing of DNS records; authenticates DNS data. [05](./05-security-foundations-part-4-protocols-audience-runbooks.md#secure-vs-unsecure-protocols)
- **DLP** - Data Loss Prevention; controls sensitive data leaving the organization. [07](./07-defensive-security-part-1-detection-and-hardening.md#hardening-concepts)

## E

- **EAP / PEAP** - Authentication framework / protected EAP using a TLS tunnel. [07](./07-defensive-security-part-1-detection-and-hardening.md#hardening-concepts)
- **EDR** - Endpoint Detection and Response; telemetry, behavior detection, and isolation. [07](./07-defensive-security-part-1-detection-and-hardening.md#hardening-concepts)
- **Encapsulation** - Wrapping data with protocol headers as it moves down the OSI stack. [03](./03-networking-knowledge-part-1-models-and-addressing.md#osi-model)
- **EPSS** - Exploit Prediction Scoring System; likelihood a CVE will be exploited in the wild. [07](./07-defensive-security-part-4-hunting-forensics-malware.md#vulnerability-management)
- **evil twin** - Fake Wi-Fi access point impersonating a trusted SSID. [06](./06-offensive-security-part-1-attacks-and-web.md#common-attacks)
- **Exploit** - Code or technique that takes advantage of a vulnerability. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#exploit-frameworks)

## F

- **False negative** - Attack occurred but no alert fired. [05](./05-security-foundations-part-2-governance.md#metrics)
- **False positive** - Alert fired but nothing malicious happened. [05](./05-security-foundations-part-2-governance.md#metrics)
- **Firewall** - Enforces policy on network traffic; stateful, NGFW adds app awareness. [07](./07-defensive-security-part-1-detection-and-hardening.md#hardening-concepts)
- **Firmware** - Low-level software embedded in hardware; boot chain starts here. [01](./01-fundamental-it-skills.md#hardware)

## G

- **GTFOBins** - Catalogue of Unix binaries abusable for unintended purposes. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#unintended-purposes)
- **GRC** - Governance, Risk, and Compliance. [05](./05-security-foundations-part-2-governance.md#risk-and-compliance)

## H

- **Hashing** - One-way function producing a fixed-length digest. [05](./05-security-foundations-part-3-cryptography.md#cryptography-basics)
- **HIDS / HIPS** - Host-based intrusion detection / prevention. [07](./07-defensive-security-part-1-detection-and-hardening.md#ids-ips)
- **Honeypot** - Decoy system designed to attract attackers and reveal techniques. [07](./07-defensive-security-part-1-detection-and-hardening.md#ids-ips)

## I

- **IAM** - Identity and Access Management; who can do what. [08](./08-cloud-security-part-2-serverless-and-deployment.md#common-environments)
- **ICMP** - Internet Control Message Protocol; used by `ping`. [03](./03-networking-knowledge-part-1-models-and-addressing.md#osi-model)
- **IDS / IPS** - Intrusion detection / prevention system. [07](./07-defensive-security-part-1-detection-and-hardening.md#ids-ips)
- **IDOR / BOLA** - Insecure Direct Object Reference / Broken Object Level Authorization. [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10)
- **Immutability** - Backups that cannot be altered or deleted, even by admins. [05](./05-security-foundations-part-2-governance.md#backups-and-resiliency)
- **Integrity** - Data is accurate and unmodified; one leg of CIA. [05](./05-security-foundations-part-1-principles-and-identity.md#cia-triad)
- **IoC** - Indicator of Compromise: hash, IP, domain, path. [07](./07-defensive-security-part-2-logs-siem-and-detection.md#threat-intelligence-and-osint)
- **IPsec** - Suite of protocols for encrypting/authenticating IP traffic. [05](./05-security-foundations-part-4-protocols-audience-runbooks.md#secure-vs-unsecure-protocols)
- **ISO 27001** - International standard for an Information Security Management System. [05](./05-security-foundations-part-2-governance.md#standards)

## K

- **Kerberos** - Ticket-based authentication protocol used in Windows domains. [05](./05-security-foundations-part-1-principles-and-identity.md#authentication-vs-authorization)
- **Key exchange** - Method for two parties to agree on a secret over an insecure channel. [05](./05-security-foundations-part-3-cryptography.md#cryptography-basics)

## L

- **LAN** - Local Area Network; a building or campus scope. [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md#lan-wan)
- **LDAP / LDAPS** - Directory access protocol / LDAP over TLS. [05](./05-security-foundations-part-4-protocols-audience-runbooks.md#secure-vs-unsecure-protocols)
- **Least privilege** - Give only the access needed, for only as long as needed. [05](./05-security-foundations-part-1-principles-and-identity.md#zero-trust)
- **LOLBAS** - Living Off The Land Binaries and Scripts; abusing legitimate tools. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#unintended-purposes)

## M

- **MAC address** - Hardware address used on a local network link. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md#vlan-dmz-arp-nat)
- **Malware** - Software designed to harm, spy, or gain unauthorized control. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#malware)
- **MFA / 2FA** - Multi-factor / two-factor authentication. [05](./05-security-foundations-part-1-principles-and-identity.md#mfa)
- **MITM** - Man-in-the-Middle; attacker relays or intercepts communications. [06](./06-offensive-security-part-1-attacks-and-web.md#common-attacks)
- **MTU** - Maximum transmission unit; IPv4 routers fragment packets above it, and IPv6 routers drop them instead. [03](./03-networking-knowledge-part-1-models-and-addressing.md#ip-terminology)

## N

- **NAS / SAN** - Network-attached storage (file-level) / storage area network (block-level). [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md#nas-san)
- **NAT** - Network Address Translation; rewrites IP addresses, commonly private→public. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md#vlan-dmz-arp-nat)
- **NIST CSF / RMF** - NIST Cybersecurity Framework / Risk Management Framework. [05](./05-security-foundations-part-2-governance.md#standards)
- **Nmap** - Network discovery and security auditing tool. [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md#troubleshooting-tools)

## O

- **OSI model** - Seven-layer reference model for network communication. [03](./03-networking-knowledge-part-1-models-and-addressing.md#osi-model)
- **OSINT** - Open-Source Intelligence from public sources. [07](./07-defensive-security-part-2-logs-siem-and-detection.md#threat-intelligence-and-osint)

## P

- **Packet** - Unit of data at the network layer; frames at layer 2. [03](./03-networking-knowledge-part-1-models-and-addressing.md#osi-model)
- **Pass-the-hash** - Authenticating with a password hash rather than plaintext. [06](./06-offensive-security-part-1-attacks-and-web.md#attack-types)
- **Patch management** - Process of discovering, testing, and deploying fixes. [07](./07-defensive-security-part-1-detection-and-hardening.md#hardening-concepts)
- **Penetration test** - Authorized simulation of an attack to find and prove risk. [06](./06-offensive-security-part-1-attacks-and-web.md#rules-of-engagement)
- **PKI** - Public Key Infrastructure; CAs issue and manage certificates. [05](./05-security-foundations-part-3-cryptography.md#cryptography-basics)
- **Privilege escalation** - Moving from lower to higher access rights. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#privilege-escalation)

## R

- **Ransomware** - Malware that encrypts or locks data for payment. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md#malware)
- **RBAC / ABAC** - Role-based / attribute-based access control. [05](./05-security-foundations-part-1-principles-and-identity.md#authentication-vs-authorization)
- **Recon** - Reconnaissance; gathering information before an attack. [06](./06-offensive-security-part-1-attacks-and-web.md#attack-types)
- **Rules of engagement** - Written scope, limits, and authorization for a penetration test. [06](./06-offensive-security-part-1-attacks-and-web.md#rules-of-engagement)
- **Residual risk** - Risk remaining after controls are applied. [05](./05-security-foundations-part-2-governance.md#risk-and-compliance)
- **RPO / RTO** - Recovery Point Objective / Recovery Time Objective. [05](./05-security-foundations-part-2-governance.md#backups-and-resiliency)
- **Router** - Layer 3 device that forwards packets between networks. [03](./03-networking-knowledge-part-2-topologies-and-devices.md#devices)

## S

- **Salting** - Adding random data before hashing, mainly for passwords. [05](./05-security-foundations-part-3-cryptography.md#cryptography-basics)
- **Sandboxing** - Running untrusted code in an isolated environment. [07](./07-defensive-security-part-4-hunting-forensics-malware.md#malware-analysis)
- **SIEM / SOAR** - Security Information & Event Management / Security Orchestration, Automation & Response. [07](./07-defensive-security-part-2-logs-siem-and-detection.md#siem-soar)
- **Sigma** - Vendor-neutral detection rule format, converted to each SIEM's query language. [07](./07-defensive-security-part-2-logs-siem-and-detection.md#detection-engineering)
- **Social engineering** - Manipulating people to divulge information or perform actions. [06](./06-offensive-security-part-1-attacks-and-web.md#attack-types)
- **Spoofing** - Faking identity (IP, ARP, DNS, email). [06](./06-offensive-security-part-1-attacks-and-web.md#common-attacks)
- **SQLi** - SQL Injection; injecting SQL through untrusted input. [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10)
- **SSRF** - Server-Side Request Forgery; attacker controls server-side destinations. [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10)
- **STRIDE** - Threat-modeling categories: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege. [05](./05-security-foundations.md#lab-51---threat-model-a-personal-app)
- **Subnetting** - Dividing an IP network into smaller networks. [03](./03-networking-knowledge-part-1-models-and-addressing.md#subnetting)
- **Switch** - Layer 2 device that forwards frames by MAC address. [03](./03-networking-knowledge-part-2-topologies-and-devices.md#devices)

## T

- **TCP/IP** - The protocol suite that powers the internet. [03](./03-networking-knowledge-part-1-models-and-addressing.md#osi-model)
- **TLS** - Transport Layer Security; successor to SSL. [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md#ssl-tls-basics)
- **TTPs** - Tactics, Techniques, and Procedures of threat actors. [06](./06-offensive-security-part-1-attacks-and-web.md#threat-classification)

## U

- **UDP** - Connectionless transport protocol; no handshake, no retransmission. [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md#tcp-handshake)
- **VLAN** - Virtual LAN; logical broadcast domain on a physical switch. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md#vlan-dmz-arp-nat)
- **VPN** - Encrypted tunnel over an untrusted network. [03](./03-networking-knowledge-part-2-topologies-and-devices.md#devices)

## V

- **Vulnerability** - A weakness that a threat can exploit. [05](./05-security-foundations-part-2-governance.md#risk-and-compliance)
- **Vulnerability management** - Discover → scan → prioritize → remediate → verify cycle. [07](./07-defensive-security-part-4-hunting-forensics-malware.md#vulnerability-management)

## W

- **WAF** - Web Application Firewall; filters HTTP requests. [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10)
- **WEP / WPA / WPA2 / WPA3** - Successive Wi-Fi security standards. [07](./07-defensive-security-part-1-detection-and-hardening.md#hardening-concepts)
- **WPS** - Wi-Fi Protected Setup; insecure PIN feature, usually disable it. [07](./07-defensive-security-part-1-detection-and-hardening.md#hardening-concepts)

## X

- **XSS** - Cross-Site Scripting; injecting script into pages viewed by others. [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10)

## Y

- **YARA** - Rule language for matching malware by strings and byte patterns. [07](./07-defensive-security-part-4-hunting-forensics-malware.md#malware-analysis)

## Z

- **Zero day** - A vulnerability unknown to the vendor; no patch exists. [06](./06-offensive-security-part-1-attacks-and-web.md#threat-classification)
- **Zero trust** - Never trust, always verify; explicit verification, least privilege, assume breach. [05](./05-security-foundations-part-1-principles-and-identity.md#zero-trust)

---

**Guide home:** [README](../README.md) · **Topic index:** [topic-index.md](./topic-index.md)
