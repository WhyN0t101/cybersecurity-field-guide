# Appendix C - Glossary

[Guide home](../README.md) · [Previous: Appendix B - Toolkit](./appendix-b-toolkit.md) · [Topic index](./topic-index.md)

Common terms and abbreviations used across the guide. Definitions are short on purpose; follow the links for the full explanation.

---

## A

- **ACL** - Access Control List; a set of allow/deny rules attached to an object or interface. [02](./02-operating-systems-and-virtualization.md), [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **APT** - Advanced Persistent Threat; a well-resourced, long-term attacker. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **ARP** - Address Resolution Protocol; maps IPv4 addresses to MAC addresses on a local network. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md)
- **ASLR** - Address Space Layout Randomization; randomizes where code and data load so an exploit cannot assume fixed addresses. [09](./09-programming-for-security-part-2-powershell-js-go-c.md)
- **ATT&CK** - MITRE Adversarial Tactics, Techniques, and Common Knowledge; a catalogue of attacker behavior. [05](./05-security-foundations-part-2-governance.md)
- **Attack surface** - All points where a system can be reached or attacked: open ports, users, APIs, and data stores. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **Availability** - Systems and data are usable when needed; one leg of CIA. [05](./05-security-foundations-part-1-principles-and-identity.md)

## B

- **BCP 38** - Best practice of filtering packets with forged source IPs at network ingress. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **BGP** - Border Gateway Protocol; the routing protocol that connects networks on the internet. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **Blue team** - Defenders: monitoring, hardening, incident response. [05](./05-security-foundations-part-2-governance.md)
- **Botnet** - Network of compromised machines under attacker control. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **Break-glass** - An emergency access account or process, locked and monitored, used when normal sign-in fails. [05](./05-security-foundations-part-2-governance.md)
- **BSS** - ELF section for zero-initialized global and static data. [09](./09-programming-for-security-part-2-powershell-js-go-c.md)
- **Buffer overflow** - Writing past a memory buffer, potentially altering control flow. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **BYOD** - Bring Your Own Device; a policy that increases endpoint and data risk.

## C

- **CAA** - Certification Authority Authorization; a DNS record that names which CAs may issue certificates for a domain. [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)
- **CCMP** - The AES-based cipher used by WPA2, replacing the broken TKIP. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **CIDR** - Classless Inter-Domain Routing; compact subnet notation such as `/24`. [03](./03-networking-knowledge-part-1-models-and-addressing.md)
- **CIA triad** - Confidentiality, Integrity, Availability. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **CIS Controls / Benchmarks** - Prioritized controls and product hardening guidance. [05](./05-security-foundations-part-2-governance.md)
- **C2 / C&C** - Command and control infrastructure used by attackers. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **Confused deputy** - A trusted component misuses its own authority on behalf of a less-trusted caller. [08](./08-cloud-security-part-2-serverless-and-deployment.md)
- **CSRF** - Cross-Site Request Forgery; forces a victim's browser to send an unwanted request. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **CVE / CVSS** - Identifier for a known vulnerability / score for its severity. [07](./07-defensive-security-part-4-hunting-forensics-malware.md)

## D

- **DAC** - Discretionary Access Control; owner decides permissions. [02](./02-operating-systems-and-virtualization.md)
- **DAI** - Dynamic ARP Inspection; a switch feature that drops forged ARP replies. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md)
- **DHCP** - Dynamically assigns IP configuration to clients (DORA flow). [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)
- **DMZ** - Isolated network segment for public-facing services. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **DNS** - Domain Name System; translates names to IP addresses. [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)
- **DNSSEC** - Cryptographic signing of DNS records; authenticates DNS data. [05](./05-security-foundations-part-4-protocols-audience-runbooks.md)
- **DLP** - Data Loss Prevention; controls sensitive data leaving the organization. [07](./07-defensive-security-part-1-detection-and-hardening.md)

## E

- **EAP / PEAP** - Authentication framework / protected EAP using a TLS tunnel. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **EDR** - Endpoint Detection and Response; telemetry, behavior detection, and isolation. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **Encapsulation** - Wrapping data with protocol headers as it moves down the OSI stack. [03](./03-networking-knowledge-part-1-models-and-addressing.md)
- **EPSS** - Exploit Prediction Scoring System; likelihood a CVE will be exploited in the wild. [07](./07-defensive-security-part-4-hunting-forensics-malware.md)
- **EPT** - Extended Page Tables; Intel hardware that translates guest memory addresses for virtual machines. [02](./02-operating-systems-and-virtualization.md)
- **evil twin** - Fake Wi-Fi access point impersonating a trusted SSID. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **Exfiltration** - Moving data out of an environment without permission. [07](./07-defensive-security-part-3-incident-response-and-intel.md)
- **Exploit** - Code or technique that takes advantage of a vulnerability. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)

## F

- **False negative** - Attack occurred but no alert fired. [05](./05-security-foundations-part-2-governance.md)
- **False positive** - Alert fired but nothing malicious happened. [05](./05-security-foundations-part-2-governance.md)
- **Firewall** - Enforces policy on network traffic; stateful, NGFW adds app awareness. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **Firmware** - Low-level software embedded in hardware; boot chain starts here. [01](./01-fundamental-it-skills.md)
- **Forward secrecy** - A session key stays secret even if the long-term key is stolen later. [05](./05-security-foundations-part-3-cryptography.md)

## G

- **GDPR** - General Data Protection Regulation; EU law on personal-data processing and breach notification. [05](./05-security-foundations-part-2-governance.md)
- **GOT** - Global Offset Table; ELF table holding resolved addresses of shared-library functions. [09](./09-programming-for-security-part-2-powershell-js-go-c.md)
- **GTFOBins** - Catalogue of Unix binaries abusable for unintended purposes. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **GRC** - Governance, Risk, and Compliance. [05](./05-security-foundations-part-2-governance.md)

## H

- **Hashing** - One-way function producing a fixed-length digest. [05](./05-security-foundations-part-3-cryptography.md)
- **HIDS / HIPS** - Host-based intrusion detection / prevention. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **HIPAA** - Health Insurance Portability and Accountability Act; US law protecting health information. [05](./05-security-foundations-part-2-governance.md)
- **HMAC** - Hash-based Message Authentication Code; a keyed hash that proves integrity and origin. [05](./05-security-foundations-part-3-cryptography.md)
- **Honeypot** - Decoy system designed to attract attackers and reveal techniques. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **Hypervisor** - Software that runs and isolates virtual machines on one host. [02](./02-operating-systems-and-virtualization.md)

## I

- **IAM** - Identity and Access Management; who can do what. [08](./08-cloud-security-part-2-serverless-and-deployment.md)
- **ICMP** - Internet Control Message Protocol; used by `ping`. [03](./03-networking-knowledge-part-1-models-and-addressing.md)
- **IDS / IPS** - Intrusion detection / prevention system. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **IDOR / BOLA** - Insecure Direct Object Reference / Broken Object Level Authorization. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **Immutability** - Backups that cannot be altered or deleted, even by admins. [05](./05-security-foundations-part-2-governance.md)
- **Integrity** - Data is accurate and unmodified; one leg of CIA. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **IoC** - Indicator of Compromise: hash, IP, domain, path. [07](./07-defensive-security-part-3-incident-response-and-intel.md)
- **IOMMU** - Input-Output Memory Management Unit; limits which memory a device can access by direct memory access. [01](./01-fundamental-it-skills.md)
- **IPsec** - Suite of protocols for encrypting/authenticating IP traffic. [05](./05-security-foundations-part-4-protocols-audience-runbooks.md)
- **ISO 27001** - International standard for an Information Security Management System. [05](./05-security-foundations-part-2-governance.md)

## K

- **KASLR** - Kernel Address Space Layout Randomization; randomizes the kernel's load address at boot. [02](./02-operating-systems-and-virtualization.md)
- **Kerberoasting** - Requesting service tickets for accounts with service principal names, then cracking them offline. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **Kerberos** - Ticket-based authentication protocol used in Windows domains. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **Key exchange** - Method for two parties to agree on a secret over an insecure channel. [05](./05-security-foundations-part-3-cryptography.md)

## L

- **LAN** - Local Area Network; a building or campus scope. [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)
- **LAPS** - Local Administrator Password Solution; gives each machine a unique, rotated local admin password. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **Lateral movement** - Moving from one compromised host to others inside the network. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **LDAP / LDAPS** - Directory access protocol / LDAP over TLS. [05](./05-security-foundations-part-4-protocols-audience-runbooks.md)
- **Least privilege** - Give only the access needed, for only as long as needed. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **LLMNR** - Link-Local Multicast Name Resolution; a fallback name lookup on the local network that attackers can poison. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **LOLBAS** - Living Off The Land Binaries and Scripts; abusing legitimate tools. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)

## M

- **MAB** - MAC Authentication Bypass; network access by MAC address for devices that cannot do 802.1X. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **MAC address** - Hardware address used on a local network link. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md)
- **Macro** - A script embedded in an office document that runs when the file opens. [01](./01-fundamental-it-skills.md)
- **Malware** - Software designed to harm, spy, or gain unauthorized control. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **MBR** - Master Boot Record; the old partition table and boot code at the start of a disk. [02](./02-operating-systems-and-virtualization.md)
- **MDM** - Mobile Device Management; central control of mobile devices, apps, and policy. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **MFA / 2FA** - Multi-factor / two-factor authentication. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **MITM** - Man-in-the-Middle; attacker relays or intercepts communications. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **MTU** - Maximum transmission unit; IPv4 routers fragment packets above it, and IPv6 routers drop them instead. [03](./03-networking-knowledge-part-1-models-and-addressing.md)

## N

- **NAS / SAN** - Network-attached storage (file-level) / storage area network (block-level). [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md)
- **NAT** - Network Address Translation; rewrites IP addresses, commonly private→public. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md)
- **NBT** - NetBIOS over TCP/IP; legacy Windows name service that attackers can poison. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **NIST CSF / RMF** - NIST Cybersecurity Framework / Risk Management Framework. [05](./05-security-foundations-part-2-governance.md)
- **Nmap** - Network discovery and security auditing tool. [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md)
- **Nonce** - A number used once, so a message or handshake cannot be replayed. [05](./05-security-foundations-part-3-cryptography.md)
- **NPT** - Nested Page Tables; AMD hardware that translates guest memory addresses for virtual machines. [02](./02-operating-systems-and-virtualization.md)

## O

- **OSI model** - Seven-layer reference model for network communication. [03](./03-networking-knowledge-part-1-models-and-addressing.md)
- **OSINT** - Open-Source Intelligence from public sources. [07](./07-defensive-security-part-3-incident-response-and-intel.md)

## P

- **Packet** - Unit of data at the network layer; frames at layer 2. [03](./03-networking-knowledge-part-1-models-and-addressing.md)
- **Pass-the-hash** - Authenticating with a password hash rather than plaintext. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **Patch management** - Process of discovering, testing, and deploying fixes. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **Penetration test** - Authorized simulation of an attack to find and prove risk. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **Persistence** - Techniques that keep an attacker's access across reboots or credential changes. [07](./07-defensive-security-part-4-hunting-forensics-malware.md)
- **PKCE** - Proof Key for Code Exchange; protects OAuth authorization codes from interception. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **PKI** - Public Key Infrastructure; CAs issue and manage certificates. [05](./05-security-foundations-part-3-cryptography.md)
- **PMF** - Protected Management Frames; signs Wi-Fi management frames so attackers cannot forge deauthentication. [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)
- **PMKID** - Pairwise Master Key Identifier; a Wi-Fi handshake value that can be captured and attacked offline. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **Privilege escalation** - Moving from lower to higher access rights. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **PXE** - Preboot Execution Environment; booting a host from the network. [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)

## R

- **RADIUS** - Remote Authentication Dial-In User Service; a network access protocol used for Wi-Fi and VPN login. [03](./03-networking-knowledge-part-3-lan-dhcp-and-dns.md)
- **Ransomware** - Malware that encrypts or locks data for payment. [06](./06-offensive-security-part-2-exploitation-malware-and-ai.md)
- **RBAC / ABAC** - Role-based / attribute-based access control. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **Recon** - Reconnaissance; gathering information before an attack. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **Rules of engagement** - Written scope, limits, and authorization for a penetration test. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **Residual risk** - Risk remaining after controls are applied. [05](./05-security-foundations-part-2-governance.md)
- **RPKI** - Resource Public Key Infrastructure; signs statements about which AS owns which IP prefixes. [03](./03-networking-knowledge-part-2-topologies-and-devices.md)
- **RPO / RTO** - Recovery Point Objective / Recovery Time Objective. [05](./05-security-foundations-part-2-governance.md)
- **Router** - Layer 3 device that forwards packets between networks. [03](./03-networking-knowledge-part-2-topologies-and-devices.md)

## S

- **Salting** - Adding random data before hashing, mainly for passwords. [05](./05-security-foundations-part-3-cryptography.md)
- **SAML** - Security Assertion Markup Language; XML-based single sign-on between identity provider and application. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **Sandboxing** - Running untrusted code in an isolated environment. [07](./07-defensive-security-part-4-hunting-forensics-malware.md)
- **SCADA** - Supervisory Control and Data Acquisition; control systems that run industrial processes. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md)
- **SIEM / SOAR** - Security Information & Event Management / Security Orchestration, Automation & Response. [07](./07-defensive-security-part-2-logs-siem-and-detection.md)
- **Sigma** - Vendor-neutral detection rule format, converted to each SIEM's query language. [07](./07-defensive-security-part-2-logs-siem-and-detection.md)
- **SMEP** - Supervisor Mode Execution Prevention; stops the kernel from running code in user-space memory. [02](./02-operating-systems-and-virtualization.md)
- **Social engineering** - Manipulating people to divulge information or perform actions. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **SPI** - Security Parameter Index (the IPsec identifier for a security association); also Stateful Packet Inspection. [03](./03-networking-knowledge-part-2-topologies-and-devices.md)
- **Spoofing** - Faking identity (IP, ARP, DNS, email). [06](./06-offensive-security-part-1-attacks-and-web.md)
- **SQLi** - SQL Injection; injecting SQL through untrusted input. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **SSRF** - Server-Side Request Forgery; attacker controls server-side destinations. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **STRIDE** - Threat-modeling categories: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege. [05](./05-security-foundations-part-1-principles-and-identity.md)
- **Subnetting** - Dividing an IP network into smaller networks. [03](./03-networking-knowledge-part-1-models-and-addressing.md)
- **Switch** - Layer 2 device that forwards frames by MAC address. [03](./03-networking-knowledge-part-2-topologies-and-devices.md)

## T

- **TCP/IP** - The protocol suite that powers the internet. [03](./03-networking-knowledge-part-1-models-and-addressing.md)
- **TKIP** - Temporal Key Integrity Protocol; an old WPA cipher that is broken and replaced by CCMP. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **TLS** - Transport Layer Security; successor to SSL. [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md)
- **TTPs** - Tactics, Techniques, and Procedures of threat actors. [06](./06-offensive-security-part-1-attacks-and-web.md)

## U

- **UAC** - User Account Control; the Windows mechanism that limits administrator rights until elevation. [02](./02-operating-systems-and-virtualization.md)
- **UDP** - Connectionless transport protocol; no handshake, no retransmission. [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md)
- **UTM** - Unified Threat Management; one appliance combining firewall, IDS/IPS, and related filters. [07](./07-defensive-security-part-1-detection-and-hardening.md)

## V

- **VLAN** - Virtual LAN; logical broadcast domain on a physical switch. [03](./03-networking-knowledge-part-4-vlan-nat-and-ports.md)
- **VMX** - Virtual Machine Extensions; the Intel VT-x instruction set that hypervisors use. [02](./02-operating-systems-and-virtualization.md)
- **VPN** - Encrypted tunnel over an untrusted network. [03](./03-networking-knowledge-part-2-topologies-and-devices.md)
- **Vulnerability** - A weakness that a threat can exploit. [05](./05-security-foundations-part-2-governance.md)
- **Vulnerability management** - Discover → scan → prioritize → remediate → verify cycle. [07](./07-defensive-security-part-4-hunting-forensics-malware.md)

## W

- **WAF** - Web Application Firewall; filters HTTP requests. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **WEP / WPA / WPA2 / WPA3** - Successive Wi-Fi security standards. [07](./07-defensive-security-part-1-detection-and-hardening.md)
- **WPS** - Wi-Fi Protected Setup; insecure PIN feature, usually disable it. [07](./07-defensive-security-part-1-detection-and-hardening.md)

## X

- **XSS** - Cross-Site Scripting; injecting script into pages viewed by others. [06](./06-offensive-security-part-1-attacks-and-web.md)

## Y

- **YARA** - Rule language for matching malware by strings and byte patterns. [07](./07-defensive-security-part-4-hunting-forensics-malware.md)

## Z

- **Zero day** - A vulnerability unknown to the vendor; no patch exists. [06](./06-offensive-security-part-1-attacks-and-web.md)
- **Zero trust** - Never trust, always verify; explicit verification, least privilege, assume breach. [05](./05-security-foundations-part-1-principles-and-identity.md)

---

**Guide home:** [README](../README.md) · **Topic index:** [topic-index.md](./topic-index.md)
