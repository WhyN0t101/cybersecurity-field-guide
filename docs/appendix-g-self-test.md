# Appendix G - Self-test

Sixty questions, grouped by chapter. Answer each one in your own words before you open the answer. If you can answer most of a chapter's questions without notes, you know the chapter well enough to move on.

The questions test mechanism, not trivia. A date or a product version belongs in [the fact register](./facts.md), not in your memory.

---

## 00 - How to use this guide

**1. What are the steps of the study loop?**

<details>
<summary>Answer</summary>

Read one section, explain it back without the page, do the optional lab if you want practice, then write a five-minute note. Optionally break something on purpose to see how failure looks. Repeat for the next section.

</details>

**2. Why does the guide ask you to explain a topic instead of re-reading it?**

<details>
<summary>Answer</summary>

Recalling an idea without the source is retrieval practice. It strengthens the memory and exposes the gaps that re-reading hides. Re-reading feels productive because the material becomes familiar, but familiarity is not the same as being able to reconstruct it.

</details>

**3. What is the 12-week first pass for?**

<details>
<summary>Answer</summary>

Seeing the whole map before specializing. It is a first pass, not mastery: read each chapter once, do optional practice where it helps, then choose a lane and go deep.

</details>

---

## 01 - Fundamental IT skills

**4. What happens between pressing the power button and the operating system starting?**

<details>
<summary>Answer</summary>

Firmware runs a power-on self-test, selects a boot device, and loads a bootloader. The bootloader loads the kernel, the kernel initializes hardware and drivers, and then starts user space and the login service.

</details>

**5. What is the practical difference between UEFI and legacy BIOS?**

<details>
<summary>Answer</summary>

UEFI supports GPT disks larger than 2 TB, faster boot, and Secure Boot signature checks. Legacy BIOS uses the MBR partition scheme and has no standard boot-time signature verification.

</details>

**6. How do HDD, SATA SSD, and NVMe storage differ?**

<details>
<summary>Answer</summary>

An HDD stores data on spinning magnetic platters, so it has seek latency. A SATA SSD uses flash through the SATA interface. NVMe uses flash over PCIe, with much higher queue depth and throughput than SATA.

</details>

**7. A machine has no network access. What do you check first?**

<details>
<summary>Answer</summary>

Work up from the physical layer: link light and cable, then adapter state, then an IP address and default gateway, then DNS, then the remote service. Confirm each layer before blaming the provider.

</details>

---

## 02 - Operating systems and virtualization

**8. What is the difference between a process and a thread?**

<details>
<summary>Answer</summary>

A process has its own virtual address space and resources. Threads run inside a process and share its address space, so a bug in one thread can corrupt data visible to the others.

</details>

**9. What do the `r`, `w`, and `x` permission bits mean for a file and for a directory?**

<details>
<summary>Answer</summary>

On a file: read the contents, write or change the contents, and execute it. On a directory: list its entries, create or delete entries, and traverse it to reach files inside.

</details>

**10. What does `chmod 640 file` grant?**

<details>
<summary>Answer</summary>

Owner read and write (`6`), group read (`4`), others nothing (`0`). In symbolic form: `rw-r-----`.

</details>

**11. What is the difference between a virtual machine and a container?**

<details>
<summary>Answer</summary>

A VM runs a full guest operating system on virtual hardware and has its own kernel. A container shares the host kernel and isolates processes with namespaces and cgroups, so it starts faster but the kernel is a shared boundary.

</details>

**12. What are the common virtual-machine network modes?**

<details>
<summary>Answer</summary>

NAT (the VM reaches out through the host, but inbound access needs port forwarding), bridged (the VM appears on the physical LAN), host-only (host and VMs communicate, no external network), and internal (VMs communicate only with each other).

</details>

---

## 03 - Networking knowledge

**13. Name the seven OSI layers from bottom to top.**

<details>
<summary>Answer</summary>

Physical, data link, network, transport, session, presentation, application.

</details>

**14. How many usable host addresses are in a `/24` and in a `/30`?**

<details>
<summary>Answer</summary>

A `/24` has 256 addresses, minus the network and broadcast addresses, so 254 usable hosts. A `/30` has 4 addresses and 2 usable hosts, which is why it is used for point-to-point links.

</details>

**15. What does a switch use to forward a frame, and what does a router use to forward a packet?**

<details>
<summary>Answer</summary>

A switch forwards by destination MAC address using its MAC address table. A router forwards by destination IP address using its routing table.

</details>

**16. What is the DHCP DORA exchange?**

<details>
<summary>Answer</summary>

Discover (client broadcasts a request), Offer (server proposes an address and options), Request (client asks for that offer), Acknowledge (server confirms the lease). The client can then use the address for the lease duration.

</details>

**17. What is the difference between recursive and iterative DNS resolution?**

<details>
<summary>Answer</summary>

A recursive resolver does the full lookup and returns a final answer to the client. An iterative server returns the best referral it has, and the requester follows the next server itself.

</details>

**18. What is ARP, and why is ARP spoofing possible?**

<details>
<summary>Answer</summary>

ARP maps an IPv4 address to a MAC address on the local link. It has no authentication, so any host can claim an address and redirect traffic until the real owner corrects the cache.

</details>

**19. What is the difference between NAT and PAT?**

<details>
<summary>Answer</summary>

NAT translates one address to another, usually one-to-one. PAT (NAT overload) lets many internal hosts share one public address by translating the source port as well.

</details>

**20. Walk through the TCP three-way handshake.**

<details>
<summary>Answer</summary>

The client sends SYN with its initial sequence number. The server replies SYN-ACK with its own sequence number and an acknowledgement. The client sends ACK. Both sides now have synchronized sequence numbers and an established connection.

</details>

**21. What changed in TLS 1.3 compared with TLS 1.2?**

<details>
<summary>Answer</summary>

TLS 1.3 completes the handshake in one round trip, removes legacy ciphers and static RSA key exchange, encrypts more of the handshake, and requires forward secrecy through ephemeral key exchange.

</details>

---

## 04 - Certifications and deliberate practice

**22. What does a certification prove that a lab does not, and the reverse?**

<details>
<summary>Answer</summary>

A certification proves you met a vendor's or body's blueprint on exam day. A lab proves you can perform the work and gives you evidence to discuss in an interview. Neither replaces the other.

</details>

**23. Why is a home lab worth more than another certificate for a first security job?**

<details>
<summary>Answer</summary>

It produces artifacts: a working detection, a written report, a reproducible build. Those artifacts give an interviewer something concrete to question, and they show applied judgment that an exam score cannot.

</details>

**24. What should a lab writeup contain?**

<details>
<summary>Answer</summary>

Goal, environment, commands or steps, what you observed, what broke, what you would do differently, and the topics touched. The "what broke" section is usually the most useful part.

</details>

---

## 05 - Security foundations

**25. What are confidentiality, integrity, and availability?**

<details>
<summary>Answer</summary>

Confidentiality: only authorized parties can read the data. Integrity: data is accurate and has not been altered without detection. Availability: authorized users can reach the system when they need it.

</details>

**26. What is the difference between authentication and authorization?**

<details>
<summary>Answer</summary>

Authentication establishes who the subject is. Authorization decides what that subject may do. A system can authenticate you correctly and still authorize the wrong action.

</details>

**27. Why is FIDO2 more phishing-resistant than an SMS one-time code?**

<details>
<summary>Answer</summary>

A FIDO2 authenticator signs a challenge bound to the site's origin, so a look-alike domain gets a signature it cannot use. An SMS code can be relayed by a phishing page or intercepted through the mobile network.

</details>

**28. What does zero trust actually require?**

<details>
<summary>Answer</summary>

No implicit trust based on network location. Every request is authenticated and authorized explicitly, access is limited to the minimum needed, and the design assumes a breach rather than a trusted internal network.

</details>

**29. What is the difference between inherent and residual risk?**

<details>
<summary>Answer</summary>

Inherent risk is the exposure before controls are applied. Residual risk is what remains after the controls you chose are in place. A risk register that only records inherent risk hides the decisions you made.

</details>

**30. What is the 3-2-1 backup rule?**

<details>
<summary>Answer</summary>

Keep three copies of the data, on two different media, with one copy offsite. The point is to survive more than one failure at once, including ransomware that reaches the primary network.

</details>

**31. What is the difference between RPO and RTO?**

<details>
<summary>Answer</summary>

RPO is the maximum tolerable data loss, measured backward from the failure. RTO is the maximum tolerable time to restore service, measured forward. A backup schedule sets RPO; the recovery process sets RTO.

</details>

**32. What does a false positive cost, and what does a false negative cost?**

<details>
<summary>Answer</summary>

A false positive spends analyst time and erodes trust in the alert stream. A false negative misses a real event, so the cost is the damage that goes undetected. Tuning moves the balance; it does not remove the trade-off.

</details>

**33. What is the difference between hashing and encryption, and why is a salt added to a password hash?**

<details>
<summary>Answer</summary>

A hash is one-way; encryption is reversible with the right key. A salt is unique random data added before hashing so identical passwords produce different digests and precomputed tables do not work. A slow key-derivation function is still needed to make guessing expensive.

</details>

---

## 06 - Offensive security

**34. What must exist before any penetration test begins?**

<details>
<summary>Answer</summary>

Written authorization, a defined scope and rules of engagement, a test window, an emergency contact, and a data-handling agreement. Probing without them is not a test.

</details>

**35. What is the difference between a vulnerability, an exploit, and a payload?**

<details>
<summary>Answer</summary>

A vulnerability is the weakness. An exploit is the method or code that triggers it. A payload is what runs after exploitation, such as a shell or a beacon.

</details>

**36. What is BOLA, and why is it common in APIs?**

<details>
<summary>Answer</summary>

Broken object-level authorization: the API checks that you are logged in but not that the object belongs to you, so changing an identifier exposes another user's data. APIs expose many object endpoints and often rely on the client to request only its own records.

</details>

**37. How does SQL injection work, and what stops it?**

<details>
<summary>Answer</summary>

Untrusted input is concatenated into a query, so the input changes the query's structure. Parameterized queries or prepared statements keep data separate from code. Input validation and least-privilege database accounts reduce the impact but do not replace parameterization.

</details>

**38. What is the difference between reflected, stored, and DOM-based XSS?**

<details>
<summary>Answer</summary>

Reflected XSS appears in the immediate response to a crafted request. Stored XSS is saved on the server and served to later visitors. DOM-based XSS is executed by client-side JavaScript that writes untrusted data into a sink without a server round trip.

</details>

**39. What is SSRF, and why is it more dangerous in cloud environments?**

<details>
<summary>Answer</summary>

Server-side request forgery makes the server fetch a URL the attacker chooses. In the cloud the server can often reach an instance metadata service or internal APIs that the attacker cannot reach directly, which can turn a request bug into credential theft.

</details>

**40. What is the difference between vertical and horizontal privilege escalation?**

<details>
<summary>Answer</summary>

Vertical escalation moves from lower privilege to higher, such as a user reaching administrator. Horizontal escalation stays at the same level but reaches another user's account or data.

</details>

**41. What is LOLBAS, and why is it hard to detect?**

<details>
<summary>Answer</summary>

Living Off the Land Binaries and Scripts: signed, legitimate system tools used to download, execute, or persist. They are hard to detect because the binary is expected on the host and the behavior can look like administration.

</details>

---

## 07 - Defensive security

**42. What is the difference between an IDS and an IPS?**

<details>
<summary>Answer</summary>

An IDS observes traffic and raises alerts. An IPS sits inline and can block or reset the traffic it detects. Blocking automatically raises the cost of a false positive.

</details>

**43. What is the difference between signature and anomaly detection?**

<details>
<summary>Answer</summary>

Signature detection matches known patterns, so it is precise for known threats and blind to new ones. Anomaly detection compares behavior with a baseline, so it can catch novel activity but needs tuning and produces more false positives.

</details>

**44. What is the difference between a log and a detection?**

<details>
<summary>Answer</summary>

A log is a raw event record. A detection is logic that evaluates events and decides whether they represent something worth alerting on. The same log can feed many detections.

</details>

**45. What are the phases of incident response?**

<details>
<summary>Answer</summary>

Prepare, identify, contain, eradicate, recover, and lessons learned. Containment and eradication are separate because stopping the spread and removing the cause are different jobs.

</details>

**46. Why is volatile evidence collected first?**

<details>
<summary>Answer</summary>

Memory contents, running processes, network connections, and temporary files disappear on shutdown or reboot. Collect them before powering anything off, and document the order.

</details>

**47. What is chain of custody?**

<details>
<summary>Answer</summary>

A documented record of who collected each piece of evidence, when, where, and how it was stored and transferred. It is what makes the evidence defensible later.

</details>

**48. What is the difference between a vulnerability scan and a penetration test?**

<details>
<summary>Answer</summary>

A scan checks many hosts for known signatures and misconfigurations. A penetration test tries to exploit a scoped target and prove business impact. A scan is broad and shallow; a test is narrow and deep.

</details>

---

## 08 - Cloud security

**49. How does the shared responsibility boundary differ between IaaS and SaaS?**

<details>
<summary>Answer</summary>

In IaaS the provider owns the physical infrastructure and hypervisor, while the customer owns the guest OS, applications, identities, and data. In SaaS the provider owns the application and platform, but the customer still owns its data, identities, and configuration choices.

</details>

**50. What is the most common cause of cloud breaches?**

<details>
<summary>Answer</summary>

Identity and configuration failures: over-permissioned roles, leaked long-lived credentials, public storage, and exposed services. The attacker usually uses the same API calls the engineers use.

</details>

**51. What is infrastructure as code, and how does it change security review?**

<details>
<summary>Answer</summary>

Infrastructure defined in versioned files and applied by a tool. It makes configuration reviewable and repeatable, but it also means a mistake is deployed consistently, secrets can leak into state or history, and drift between code and reality must be detected.

</details>

**52. What is the difference between a security group and a network ACL?**

<details>
<summary>Answer</summary>

A security group is a stateful, instance-level firewall: return traffic is allowed automatically. A network ACL is a stateless, subnet-level filter, so both directions must be allowed explicitly.

</details>

**53. Why are long-lived cloud access keys a risk?**

<details>
<summary>Answer</summary>

They do not expire, so a leak stays useful until someone rotates or revokes it. Prefer roles and short-lived credentials that the platform issues and expires automatically.

</details>

---

## 09 - Programming for security

**54. Why does `set -euo pipefail` matter in a Bash script?**

<details>
<summary>Answer</summary>

`-e` exits on an unhandled command failure, `-u` treats an unset variable as an error, and `pipefail` makes a pipeline fail if any stage fails, not just the last one. Without them a script can continue after a failure and report success.

</details>

**55. Why should you set a timeout and check the error from an HTTP request in Go?**

<details>
<summary>Answer</summary>

The default client has no timeout, so a server that accepts the connection and never responds hangs the program. Ignoring the error means a failed request can be treated as a successful one with an empty body.

</details>

**56. What is the difference between input validation and output encoding?**

<details>
<summary>Answer</summary>

Input validation rejects or normalizes data at the boundary. Output encoding makes data safe for the context where it is used, such as HTML, SQL, or a shell. Encoding at the sink is what prevents injection when validation is incomplete.

</details>

**57. What is a stack overflow, and which protections reduce its impact?**

<details>
<summary>Answer</summary>

A write past a stack buffer overwrites saved data such as the return address, letting an attacker redirect execution. Stack canaries detect the overwrite, ASLR makes addresses unpredictable, NX/DEP blocks execution from writable memory, and memory-safe languages avoid the bug class.

</details>

---

## 10 - Specializations and career

**58. How should you choose a security specialization?**

<details>
<summary>Answer</summary>

Match interest, current skill, and actual demand, then test the choice with a small project before committing. A specialization you enjoy but cannot practice, or one you can practice but dislike, will not survive the first hard month.

</details>

**59. What belongs on a junior security resume?**

<details>
<summary>Answer</summary>

Evidence of work: labs, projects, writeups, tools you built, and the outcome of each. Certifications help, but they should not be the whole page. Describe what you did and what changed, not only what you studied.

</details>

---

## 11 - Capstone projects

**60. What makes a capstone project good?**

<details>
<summary>Answer</summary>

A scoped question, a reproducible environment, documented decisions and trade-offs, and evidence that someone else can check. A good capstone shows how you thought, not just that you finished.

</details>

---

**Guide home:** [README](../README.md) · **Topic index:** [Topic index](./topic-index.md) · **Glossary:** [Appendix C](./appendix-c-glossary.md)
