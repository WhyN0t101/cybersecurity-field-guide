# 01 - Fundamental IT Skills

[Previous: 00 How to use this guide](./00-how-to-use-this-guide.md) · [Guide home](../README.md) · [Next: 02 Operating Systems & Virtualization](./02-operating-systems-and-virtualization.md)

> Topic: **Fundamental IT Skills**

This is the unglamorous layer that makes everything else possible. Most "advanced" security problems are actually a bad cable, a full disk, a stale DNS cache, or an account with the wrong group membership. The rest of this guide assumes you can answer three questions about any system: what it is made of, how it talks to the things around it, and what happens when that conversation fails. This chapter teaches you to answer them by hand, on real hardware, without a tool telling you the answer first.

---

## Why it matters

An attacker does not need exotic exploits when:

- a machine is unpatched because nobody owns patching,
- a shared folder is readable by "Everyone",
- a laptop is plugged into a live network port in an unoccupied office,
- a macro-enabled spreadsheet is opened without a second thought.

You cannot defend a system you cannot inventory, troubleshoot, or describe. Concretely: an inventory lets you answer "are we affected?" in minutes instead of days. Troubleshooting skill lets you tell a compromised host from a misconfigured one, because from a ticket queue those look identical. Description lets you hand a problem to a colleague without starting over.

The asymmetry is the point. An attacker needs one unowned machine, one over-permissive share, one open port. You need to know about all of them.

---

<a id="hardware"></a>

## 1. Computer hardware components

A computer moves data between three places: **storage** (large, persistent, slow), **memory** (smaller, volatile, fast), and the **CPU** (tiny, fastest). Every component exists to close a gap in speed or distance between those three. Once you see the machine that way, each part's security properties follow from what it can reach.

| Component | What it does | Security relevance |
| --- | --- | --- |
| CPU | Executes instructions | Hardware features: TPM, Secure Boot, virtualization extensions (VT-x/AMD-V) |
| RAM | Working memory | Volatile evidence in forensics; memory dumping ([07](./07-defensive-security-part-3-incident-response-and-intel.md)) |
| Firmware (BIOS/UEFI) | Boots the machine, initializes hardware | Secure Boot, firmware passwords, firmware updates |
| Storage (SSD/HDD) | Persistent data | Encryption at rest (BitLocker/FileVault/LUKS), secure erase, imaging |
| NIC | Network interface | MAC address, link speed, promiscuous mode for packet capture |
| GPU | Graphics/parallel compute | Driver attack surface; hash cracking in labs |
| PSU / cooling | Power and thermals | Availability: thermal throttling and power loss are real outages |
| Peripherals | Keyboard, camera, microphone, USB | Physical attack surface, badge readers, HID devices |

### The CPU: fetch, decode, execute

The CPU runs a loop billions of times per second. A register called the **program counter** holds the address of the next instruction. The CPU fetches it from memory, decodes it into operations the arithmetic unit can perform, executes it, and writes back the result. Then it advances the counter and repeats. That is the whole machine; everything else is engineering to feed this loop.

Feeding it is the hard part. Main memory answers in roughly 80 to 100 nanoseconds, which at 3 GHz is hundreds of wasted cycles, so the CPU keeps small caches (L1, L2 (Layer 2), and L3 (Layer 3) cache levels) holding recently used data. A **cache hit** is the normal case; a miss stalls the pipeline. This is why clock speed alone predicts little.

Two security properties matter. First, x86 has privilege levels called **rings**. Ring 0 is kernel mode with unrestricted access to memory and devices; ring 3 is user mode, where your browser runs. A user program cannot touch another process's memory or a disk directly; it asks the kernel through a **system call**, a controlled gate that switches rings. That gate is why a browser bug is not automatically a compromised machine, and why a kernel bug is catastrophic. Virtualization extensions (Intel VT-x, AMD-V) add a level below ring 0 for the hypervisor, which is how chapter [02](./02-operating-systems-and-virtualization.md) runs several operating systems on one box.

Second, the optimizations that make the loop fast leak information. **Speculative execution** runs ahead on a guessed branch, and **shared caches** mean two processes compete for the same memory. Meltdown and Spectre, disclosed in January 2018, abused this: a program could not read kernel memory, but it could influence what the CPU speculatively cached and then time the cache to infer the value. Any optimization that makes state observable across a boundary is a potential side channel.

### RAM: the volatile workspace

**RAM** holds running programs and their data in cells that leak charge and must be refreshed thousands of times per second. Cut the power and the contents fade within seconds - usually. The charge does not vanish instantly, and cooling the chips slows the decay, which is the basis of the **cold boot attack**: chill the RAM, move it to another machine, read what is left. Treat "volatile" as "mostly gone, not reliably erased."

Two consequences. Memory is where credentials and keys live while in use, which is why capturing a running machine can matter more than imaging its disk ([07](./07-defensive-security-part-3-incident-response-and-intel.md)). And when RAM fills, the OS writes pages to a **pagefile** or swap partition, so secrets can land on disk. Full-disk encryption covers the pagefile too, which is one of the quieter reasons to enable it.

### Firmware and UEFI

**Firmware** is code in flash memory on the motherboard. It runs before any operating system, so it is the first thing the CPU executes and it decides what runs next. On older machines this was the **BIOS**; on anything recent it is **UEFI**.

The difference matters. A legacy BIOS reads the first 512 bytes of the boot disk - the master boot record - and jumps into it. UEFI reads a FAT32 **EFI (Extensible Firmware Interface) System Partition** and executes a signed `.efi` application. UEFI also carries drivers, a network stack, and a shell, which makes it a small operating system - convenient, and a real attack surface, because it parses files and sits below every security tool you own.

Two controls to know by name:

- A **firmware password** gates the setup utility and stops changes to boot order or Secure Boot. It is access control on a menu, not encryption, and on many laptops it can be cleared by a jumper or chip reset. Treat it as a delay, not a vault.
- **Secure Boot** makes the firmware verify the signature of the next stage against lists stored in NVRAM before running it. An unsigned or tampered bootloader simply does not run.

Firmware is the root of trust. If it is malicious, it can lie to the OS about everything above it, and it survives reinstalling the OS. That is why firmware updates are a security patch.

### What happens from power button to login prompt

Memorize this sequence. Every step is a place to insert code, and every step has a matching control.

1. **Power.** The supply stabilizes its rails and asserts "power good." The CPU leaves reset and executes from a fixed address that the chipset maps to firmware flash.
2. **Initialization.** UEFI trains the memory controller, enumerates PCIe, initializes the GPU so you get a display, and runs self-test. A beep code or diagnostic LED (Light-Emitting Diode) here means the machine failed before any OS was involved.
3. **Secure Boot check.** The firmware hashes the boot application and verifies its signature against the allowed database (`db`) and the revoked database (`dbx`). Failure means that boot entry does not run. This is the boundary that stops a bootkit from surviving a reinstall.
4. **Bootloader.** On Windows, `\EFI\Microsoft\Boot\bootmgfw.efi` reads the Boot Configuration Data and loads the kernel. On most Linux systems, `shimx64.efi` is signed by Microsoft, verifies `grubx64.efi` against the distribution's key, and hands off. "Signed thing verifies the next signed thing" is why Secure Boot works without Microsoft signing every kernel ever built.
5. **Kernel and disk unlock.** The kernel initializes drivers and mounts root. If the disk is encrypted, a key must arrive first: a passphrase typed into a pre-boot prompt, or a **TPM** that unseals the key only if the measurements from steps 1 to 4 match. BitLocker calls the failure case "recovery mode," and firmware updates, bootloader changes, and booting from removable media all trigger it - the control working as designed.
6. **Userland.** The init system starts services, then the display manager, then the login prompt. From here up, the OS security model applies ([02](./02-operating-systems-and-virtualization.md)).

| Step | Control | Stops | Does not stop |
| --- | --- | --- | --- |
| Firmware entry | Firmware password | Changing boot order, disabling Secure Boot | Someone who can open the case |
| Boot application | Secure Boot | Bootkits, unsigned USB boot | A signed but vulnerable bootloader |
| Disk | Full-disk encryption | Offline theft, recovery-mode reads | A running, unlocked machine |
| Login | Password, MFA | Remote and casual local access | DMA, cold boot, an evil maid with tools |

Each control answers a specific threat and none covers the one below it. Secure Boot protects the boot path but not the data on an unlocked disk. Disk encryption protects data at rest but not a machine that is already running.

### Measured boot: how the TPM decides

```mermaid
flowchart LR
    F["Firmware measures bootloader<br/>into a PCR"] --> B["Bootloader measures kernel<br/>into a PCR"]
    B --> K["Kernel measures drivers<br/>and config"]
    K --> T{"PCR values match<br/>the sealed policy?"}
    T -- yes --> U["TPM releases the disk key"]
    T -- no --> R["Recovery mode:<br/>key stays sealed"]
```

### The TPM

A **Trusted Platform Module** is a small chip, or a firmware implementation, with its own processor, storage, and crypto functions. State it precisely: a TPM is not a place to store files and not a disk encryption engine. It holds keys and measurements, and refuses to use a key unless the measurements match expectations.

The measurements live in **Platform Configuration Registers** (PCRs), which cannot be set arbitrarily. You **extend** one: the new value is a hash of the old value plus the new measurement. So the final value depends on every measurement, in order, since power-on. Change one boot component and the PCR changes, and the TPM will not release the key bound to it.

That is **measured boot**, and it complements Secure Boot rather than duplicating it. Secure Boot blocks an untrusted component. Measured boot records what ran and lets a later decision depend on it. BitLocker uses both: the volume key is sealed to the TPM and to PCRs covering the firmware, Secure Boot policy, and boot manager. Move the disk to another machine and the key does not unseal.

The gotcha: a TPM does nothing once the OS is running and the volume is unlocked. It defends against offline attacks, not malware running as you.

### Storage, NIC, and the rest

**Hard disks** store bits magnetically on spinning platters, with an arm that seeks; sequential throughput is roughly 100 to 200 MB/s, but random access costs milliseconds of movement. **SSDs** store charge in NAND (NAND flash memory) flash with no moving parts: about 550 MB/s over SATA and several GB/s over NVMe, with **wear leveling** spreading writes and **TRIM** marking freed blocks.

For security, deleting a file does not erase it. The filesystem drops a pointer; the blocks remain until overwritten, and an SSD decides when to erase. This is why **crypto erase** is the clean answer: with the disk encrypted, destroying the key makes the ciphertext worthless instantly. It is also why a hibernation file deserves attention - it is RAM copied to disk.

The **NIC** has a physical layer that drives the signal, a controller that assembles frames, and a DMA engine that writes into host memory. Its **MAC address** is 48 bits, usually burned in, with the first 24 identifying the vendor. Virtual machines get software-assigned MACs and any driver can be told to use a different one, so a MAC is an identifier, not an identity. **Promiscuous mode** delivers frames not addressed to the NIC, which capture needs; **monitor mode** on wireless captures raw 802.11 frames including management traffic. Both are legitimate tools and both are what an attacker with access would use.

The **GPU** has a large kernel-mode driver, which is attack surface, and is also why hash cracking is fast ([06](./06-offensive-security.md)). **Power and cooling** are availability controls: a machine that throttles or reboots under load is an outage. **Peripherals** are the physical attack surface - a keyboard that is also a computer, a camera that is always on, a badge reader that trusts a cloned card.

### DMA attacks

**Direct memory access** lets a device read and write host memory without the CPU. That is how a NIC achieves throughput, and it is a way around every privilege ring: the device does not need ring 0, it just asks the memory controller.

Plug a malicious device into Thunderbolt or PCIe and it can, in principle, read memory while the screen is locked. The mitigations are hardware and firmware: an **IOMMU (Input-Output Memory Management Unit)** (Intel VT-d, AMD-Vi) restricts which memory a device may touch, exposed in Windows as **Kernel DMA Protection**, which blocks new DMA devices while locked. Thunderbolt security levels can require approval before authorizing a device. Physical controls still matter: disable or epoxy unused ports on machines holding secrets, and do not treat a lock screen as a boundary against someone with a screwdriver.

---

<a id="connection-types"></a>

## 2. Connection types and their functions

For any cable or port, ask three questions: what does it carry, how fast and how far, and what does the connector look like. You should be able to answer all three by looking.

| Connection | Carries | Typical use |
| --- | --- | --- |
| RJ45 / Ethernet (Cat5e/6/6a) | Twisted-pair copper, up to 100 m | Access layer networking |
| Fiber (LC/SC, single/multi-mode) | Light, long distance/high bandwidth | Datacenter uplinks, ISP handoff |
| USB-A / USB-C | Power + data | Peripherals; also a physical attack vector |
| HDMI / DisplayPort | Video/audio | Displays |
| RJ11 | Telephone | POTS, some alarms |
| SATA / NVMe | Storage | Disks |
| Wi-Fi (2.4/5/6 GHz) | Radio | Wireless access |
| Bluetooth | Short-range radio | Headsets, keyboards, IoT |
| NFC | Very short-range radio | Badges, payments |
| Infrared | Line-of-sight light | Legacy remotes, some sensors |

### Copper Ethernet

Four pairs of copper, each twisted at a different rate so the fields of the two wires cancel interference. The category printed on the jacket is the tested performance:

| Category | Speed and distance | Notes |
| --- | --- | --- |
| Cat5e | 1 Gbps to 100 m | Common in walls; fine for endpoints |
| Cat6 | 10 Gbps to 55 m, 1 Gbps to 100 m | The 55 m limit is real |
| Cat6a | 10 Gbps to 100 m | Thicker, harder to bend, standard for new cabling |
| Cat8 | 25 or 40 Gbps to 30 m | Datacenter patch runs |

The limits exist because signal attenuates with length and adjacent pairs induce **crosstalk**. Higher categories use tighter twists, better insulation, and sometimes shielding. **Shielded** cable needs grounding at both ends; an ungrounded shield acts as an antenna. **Solid** conductor is for permanent runs, **stranded** for patch cables that flex. Most failures are mechanical: a crushed cable, a broken clip, a run pulled around a corner.

**Power over Ethernet** carries DC on the same pairs, which is how ceiling access points, cameras, and desk phones get power. Standards run from 802.3af (about 15 W) through 802.3at (about 30 W) to 802.3bt (up to 90 W at the source). Every such device is a small computer on your network with firmware to patch, and a camera in a ceiling is not somewhere you want to crawl.

### Fiber

Light travels through a glass core surrounded by cladding with a lower refractive index, reflecting internally instead of escaping. No electrical signal means no electromagnetic interference.

- **Single-mode** has a core near 9 micrometers and one propagation path. It uses a laser and reaches kilometers to tens of kilometers with the right optics. Jacket is usually yellow.
- **Multi-mode** has a 50 or 62.5 micrometer core and several paths that arrive at slightly different times, limiting distance to a few hundred meters at 10 Gbps. Jacket is usually aqua (OM3/OM4) or orange (older OM1/OM2).

**LC** is the small connector with a 1.25 mm ferrule and a latch, common on transceivers. **SC** is the square push-pull one with a 2.5 mm ferrule, common on older patch panels. Fiber runs in duplex pairs and transmit must cross to receive, which is why a link can be dead when both cables look fine.

Fiber is often called more secure than copper. It is harder to tap without disturbing the signal, and a bend tight enough to leak light also causes measurable loss. But bend coupling is a real technique and the endpoints are still computers. Fiber raises the cost of a passive tap; it does not prevent one.

### USB

USB carries power and data on one connector, and the connector name does not tell you the speed:

| Standard | Rate | Common label |
| --- | --- | --- |
| USB 1.1 | 12 Mbps | Full speed |
| USB 2.0 | 480 Mbps | High speed |
| USB 3.2 Gen 1 | 5 Gbps | formerly USB 3.0 |
| USB 3.2 Gen 2 | 10 Gbps | SuperSpeed 10G |
| USB 3.2 Gen 2x2 | 20 Gbps | two lanes, USB-C only |
| USB4 | 20 or 40 Gbps | tunnels PCIe and DisplayPort |

Power scales too: 2.5 W on USB 2.0, 4.5 W on USB 3, up to 100 W over USB-C Power Delivery and higher in later revisions. Hence the confusion: **USB-C is a connector shape, not a protocol.** The same oval port can carry USB 2, USB4 (Universal Serial Bus, version 4), DisplayPort, Thunderbolt, and 240 W, or some subset. A cable that charges your phone may have no high-speed pairs at all.

USB is an attack surface for a structural reason. The host trusts the device to describe itself, then loads a driver to match. A device that declares itself a keyboard is a keyboard, and it can type a command in the time it takes you to look away. That is **HID injection**; the "BadUSB" family generalizes it to devices that reprogram their own firmware. Variants include a charging cable with an embedded radio, a hub with a hidden device inside, and the dropped drive in a parking lot. No patch fixes a device that lies about what it is. The defenses are policy and hardware: allow only known devices by vendor and product ID, block mass storage where it is not needed, and use charge-only ports or data blockers in public spaces.

### Display, storage, and radio

**HDMI** carries video, audio, and control data: 18 Gbps at version 2.0, 48 Gbps at 2.1. It also carries **CEC (Consumer Electronics Control)**, a control channel that lets one device turn on another or switch its input - convenient, and a way for an untrusted device to act on your display. **DisplayPort** provides 32.4 Gbps at 1.4 and 80 Gbps at 2.0, supports daisy-chained monitors, and usually has a latch. Both carry an I2C (Inter-Integrated Circuit bus) channel used to read the monitor's identification, a bidirectional path to a device most people assume is passive. Identify them by shape: HDMI is an asymmetric trapezoid with a notch; DisplayPort is rectangular with one clipped corner.

**SATA** runs at 6 Gbps signaling, roughly 550 MB/s of real throughput, with a single command queue; the data cable is flat and narrow with an L-shaped key, and power is a wider 15-pin block. **NVMe** is a protocol over PCIe lanes with thousands of queues, reaching several GB/s, and is usually an **M.2** stick about 22 mm wide screwed flat to the board. The security-relevant operations are encryption, **secure erase** (ATA Secure Erase, or an NVMe format that destroys the internal key), and forensics - you attach a disk to a write blocker and copy it, never boot it.

| Band | Behavior | Practical note |
| --- | --- | --- |
| 2.4 GHz | Longest range, best wall penetration | Only three non-overlapping channels (1, 6, 11); crowded with Bluetooth and microwaves |
| 5 GHz | More channels, less interference | Shorter range; most client traffic lives here |
| 6 GHz | Clean spectrum, many channels | Wi-Fi 6E and later; shortest range, newer hardware needed |

Encryption generation matters more than band. **WPA2-PSK** derives a key from a shared passphrase, and a captured handshake can be attacked offline with a GPU. **WPA3-SAE** resists offline guessing, so attempts must go against the live access point. **WPA2/WPA3 Enterprise** uses 802.1X so each user has their own credentials, which is what lets you revoke one person without changing everyone's password.

Two misconceptions. An open network with a captive portal is not encrypted, and the portal is not authentication of the network. A hidden SSID (Service Set Identifier) is not a control: the name still appears in probe requests and association frames.

**Bluetooth** is a short-range radio, classic for audio and **BLE** for low-power sensors; pairing is trust on first use, so whoever pairs first is trusted. **NFC** works at 13.56 MHz over centimeters, which suits badges and payments, and is why unauthenticated badge formats can be cloned. **Infrared** needs line of sight and offers no confidentiality. **RJ11** is the phone connector: narrower than RJ45, four or six contacts instead of eight, still on fax lines, alarm panels, and DSL (Digital Subscriber Line).

### Identifying a cable and reading a link light

| Connector | Looks like | Usually carries |
| --- | --- | --- |
| RJ45 (8P8C) | Wide plastic clip, 8 gold contacts | Ethernet |
| RJ11 (6P4C) | Same shape, visibly narrower, 4 contacts | Phone, DSL |
| LC fiber | Small square latch, two tiny ferrules | Fiber |
| SC fiber | Larger square body, push-pull | Fiber patch panels |
| USB-C | Small oval, reversible | Anything from power to PCIe |
| M.2 | Bare circuit stick with a keyed notch | NVMe or SATA SSD |

A **link light** means one thing: the physical layer negotiated a signal with the device at the other end. It confirms continuity and compatible speed and duplex. It does not confirm the cable is healthy (a damaged pair can still link, often slower), does not confirm you have an IP address, does not confirm the switch port is in the right VLAN, and says nothing about layers above. A steady link light with no connectivity is normal when the problem is DHCP, DNS, or a firewall.

The activity light blinks as frames pass; permanently solid usually means saturation or a switching loop. Speed indicators are vendor-specific - often green for 1 Gbps and amber for 100 Mbps - so read the datasheet instead of guessing from color. **No link light at all** narrows the problem to four things: cable, port, NIC, or the far end shut down administratively. Stop looking at DNS.

**Duplex mismatch** deserves its own line: one side autonegotiates and the other is hard-coded. The link comes up, so everything looks fine, but throughput collapses and counters show late collisions. It is why "the light is on but it's slow" is a real symptom.

---

<a id="troubleshooting"></a>

## 3. OS-independent troubleshooting

Troubleshooting is a loop with a fixed order, and the order is what makes it reliable across Windows, Linux, and macOS.

1. **Identify the problem.** Ask: what changed? Who is affected? Since when?
2. **Establish a theory.** Pick the most likely cause, not the scariest one.
3. **Test the theory.** One variable at a time.
4. **Plan a fix.** Include rollback and approval if production.
5. **Verify.** Confirm the symptom is gone *and* nothing new broke.
6. **Document.** Symptom, cause, fix, prevention.

### Why the order matters

Step 1 comes first because most outages are changes, and a change is cheaper to find than a cause. "It worked yesterday" plus "we patched the VPN client last night" beats any amount of staring at a packet capture. "Who is affected" gives you scope, which decides whether you are debugging one machine or a shared dependency - different investigations.

Step 2 is a discipline against panic. The scariest explanation is rarely the most probable, and chasing it burns the window in which the user still remembers what they did.

Step 3 is where most people go wrong. **One variable at a time** is not tidiness; it is the only way to learn anything. Reseat the cable, flush DNS, and reboot, and if it works you do not know which action mattered, so you cannot prevent a recurrence. Worse, one action may have masked the real cause.

Step 4 exists because a fix without a rollback gambles with someone else's service. Step 5 exists because "the ping works" is not "the user can do their job" - test the actual task. Step 6 exists because the next person to see this will be you, in six months, with no memory of it.

### A decision tree you can follow

```mermaid
flowchart TD
    A[Symptom reported] --> B{Link light on, or Wi-Fi associated?}
    B -- No --> B1[Layer 1: cable, port, NIC, radio]
    B -- Yes --> C{Valid IP address and gateway?}
    C -- No --> C1[Layer 2/3: DHCP, VLAN, ARP]
    C -- Yes --> D{Gateway reachable?}
    D -- No --> D1[Local segment, gateway, or filtering]
    D -- Yes --> E{Name resolves to an address?}
    E -- No --> E1[DNS resolver or record]
    E -- Yes --> F{TCP port opens?}
    F -- No --> F1[Firewall, proxy, routing]
    F -- Yes --> G{HTTP or TLS error?}
    G -- Yes --> G1[Certificate, proxy, application config]
    G -- No --> H[Application layer]
```

Each answer eliminates a whole layer. You are not guessing; you are bisecting.

### Layered triage cheat sheet

| Symptom | First check | Command example |
| --- | --- | --- |
| No link light | Cable, port, NIC | Physical inspection |
| No IP address | DHCP | `ipconfig` / `ip a` |
| IP but no gateway | Default gateway config | `route -n` / `ip route` |
| Can ping IP, not name | DNS | `nslookup` / `dig` |
| Name resolves, page fails | Port/firewall/TLS | `curl -v`, `Test-NetConnection` |
| Slow transfer | Duplex/speed, congestion | `netstat`, interface counters, Wireshark |

Those commands are introduced in [02](./02-operating-systems-and-virtualization.md) and used seriously in [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md).

### Worked example: "the internet is down"

A user on a docked Windows laptop says nothing loads. Scope first: if the whole floor is affected, look at the switch, uplink, or DHCP, not the laptop. Then walk the layers and read each output.

**Step 1 - physical.** `Get-NetAdapter` shows the adapter state. `Disconnected` with a link light is contradictory and usually means the port is administratively down or in another VLAN.

```powershell
Get-NetAdapter
```

**Step 2 - address.** Read the full configuration. `169.254.x.x` is **APIPA**: the machine asked for DHCP and no server answered. Try `ipconfig /release` then `ipconfig /renew`. Still APIPA means the DHCP server is unreachable or out of addresses, or port security blocks the MAC.

```powershell
ipconfig /all
```

**Step 3 - gateway.** Ping the gateway, then check ARP. An ARP entry for the gateway means frames reach it, and a failed ping is probably ICMP filtering. No ARP entry means the gateway is not answering. A failed ping alone is never proof of a broken path.

```powershell
ping 192.168.1.1
arp -a
```

**Step 4 - name resolution.** Test by address and by name. If the numeric ping works and the name fails, DNS is the fault. A stale answer is a cache problem (`ipconfig /flushdns`). A name resolving to an unexpected address is a possible hijack: check the resolver and the hosts file.

```powershell
ping 1.1.1.1
nslookup example.com
```

**Step 5 - port and TLS.** `TcpTestSucceeded : True` means the port is reachable. `False` with a timeout points at egress filtering or a proxy; `False` with a refusal means something answered and said no. A certificate error the browser hides often means a TLS inspection proxy.

```powershell
Test-NetConnection example.com -Port 443
curl.exe -v https://example.com
```

**Step 6 - application.** If all of the above pass, retry in a private window, another browser, and check the hosts file at `C:\Windows\System32\drivers\etc\hosts` and whether the VPN client changed the route table.

| Observation | Conclusion | Next action |
| --- | --- | --- |
| No link light | Layer 1 | Cable, port, NIC |
| Link up, `169.254.x.x` | DHCP not answering | Scope, VLAN, relay, port security |
| Gateway ping fails, no ARP entry | Local segment | VLAN, port security, gateway |
| Gateway ping fails, ARP resolves | ICMP filtered | Test a real port instead |
| IP reachable, name fails | DNS | Resolver config, cache, record |
| Name resolves, 443 times out | Filtering or proxy | Egress rule, proxy settings |
| Port opens, TLS error | Certificate or interception | Proxy certificate, trust store |
| All pass, browser fails | Application | Extensions, profile, hosts file |

### Writing a ticket someone can act on

A ticket is the unit of institutional memory. "Checked network, still broken" is not information; the output that made you conclude something is.

Weak: `Internet not working. Restarted. Still broken.`

Usable:

```text
Title: No internet on LAP-0421 (floor 3) since 09:10, wired dock

Impact: one user, no sites or internal apps. Neighbor on the same switch
is working, so scope is this laptop or its port.

09:12 Get-NetAdapter: Ethernet 2 Up, 1 Gbps.
09:14 ipconfig /all: IPv4 169.254.18.4, no default gateway (APIPA).
09:16 release/renew: still APIPA after 30 s.
09:20 Switch port Gi1/0/14 err-disabled, port-security violation,
      MAC 3c:52:82:xx:xx:xx.
09:25 Port re-enabled by network team, renewed to 10.20.4.88.

Cause: port security disabled the port after an unapproved device was
plugged into the same wall port earlier.
Next: confirm who accessed the office; review port-security aging.
```

What makes it work: a title with symptom, asset, and time; scope in one line; timestamps; exact commands and results; a stated cause; a next action. Anyone can continue without redoing the work.

### The same method on other systems

| Purpose | Windows | Linux | macOS |
| --- | --- | --- | --- |
| Interface state | `Get-NetAdapter` | `ip a` | `ifconfig` |
| Address and gateway | `ipconfig /all` | `ip route` | `netstat -rn` |
| DNS resolver | `Resolve-DnsName` | `resolvectl status` | `scutil --dns` |
| Listening ports | `Get-NetTCPConnection` | `ss -tulpn` | `lsof -iTCP -sTCP:LISTEN` |
| Path test | `tracert` | `traceroute` | `traceroute` |
| HTTP detail | `curl.exe -v` | `curl -v` | `curl -v` |

The commands differ; the layers and the order do not. That is what "OS-independent" means.

---

<a id="suites"></a>

## 4. Productivity suites

Most phishing payloads arrive as documents. A modern document is a small program: XML (Extensible Markup Language), scripts, embedded objects, and remote references, opened by an application that may run some of them. Each row below is an attack path and the control that removes it.

| Vector | How it works | Control |
| --- | --- | --- |
| Macros (`.docm`, `.xlsm`) | VBA runs on open once the user clicks "Enable Content" | Block macros by default; allow signed macros from trusted publishers only |
| Remote template | The file has no macro; it fetches a remote template that does | Block external content; filter egress |
| OLE object | An embedded object launches a local program on double-click | Block or disable OLE object activation by policy |
| Double extension | `Invoice.pdf.exe` shows as `Invoice.pdf`, with a PDF icon | Show file extensions |
| Container (ISO, IMG) | Patched Windows (November 2022 update, CVE-2022-41091, onward) applies the Mark of the Web to files inside; older builds did not | Block mounting of downloaded images |
| Script and shortcut (`.js`, `.wsf`, `.hta`, `.lnk`) | Run through Windows Script Host, `mshta`, or `cmd.exe` with no macro prompt | Restrict script hosts; attack surface reduction rules |
| Shared link | Anyone with the link is authorized; forwarded links disclose the file | Expiry, quarterly review of "anyone with the link" shares |
| OAuth consent | User approves a third-party app; its refresh token survives password resets | Restrict user consent to verified publishers; review grants; alert on `offline_access` with mail or file scopes |

**The rule behind the table.** Any format the shell will execute or resolve on double-click is a potential payload; the extension is a costume. Prefer controls that remove a capability (block macros, block child processes from Office) over ones that ask the user to judge.

**Inheritance hides exposure.** A restricted file inside a shared folder is still reachable through the parent. Audit the path, not only the file. Guest accounts outlive the project that invited them; give each an owner and a review date.

Backups are covered in [05 - Backups and resiliency](./05-security-foundations-part-2-governance.md).

---

<a id="networking-bridge"></a>

## 5. Basics of computer networking (first look)

Just enough to make chapter 03 land. A network is **devices + media + rules (protocols)**. The rules are layered so each layer can change without rewriting the others. [03](./03-networking-knowledge-part-1-models-and-addressing.md) makes the layering precise.

### Two kinds of address

A **MAC address** is 48 bits, written as six hex pairs such as `3c:52:82:1a:4b:7e`. It is assigned to the interface, it is flat (no structure saying where the device is), and it only means something on the local link. The first 24 bits identify the vendor. A MAC is an identifier, not an identity: virtual machines generate them and any driver can be told to use a different one.

An **IP address** is logical and hierarchical. IPv4 is 32 bits, written as four decimal octets, split into a network portion and a host portion by the **subnet mask**. Private ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) are not routed on the internet, which is why your laptop and your neighbor's can both be `192.168.1.10`.

The analogy: a MAC is your name in the room, an IP is your postal address. It breaks because names are supposed to be unique and MACs are not, and because many devices share one public IP through NAT.

### Switches, routers, and the default gateway

A **switch** connects devices within one local network. It learns which MAC lives on which port by watching source addresses, then forwards each frame only to the port where the destination was last seen, flooding broadcasts and unknown destinations. Each port is its own collision domain, which is why modern Ethernet is full-duplex. **VLANs** let one switch act as several separate broadcast domains, which is how a floor hosts staff and guest traffic without separate hardware.

A **router** connects different networks. It has an interface in each, forwards packets by destination IP, decrements the TTL, and rewrites the layer 2 header for the next hop.

The **default gateway** is the router you send to when the destination is not on your subnet. You decide that with the mask, not by guessing. For `192.168.1.50/24`: sending to `192.168.1.10` masks to the same network, so it is local and delivered directly after ARP finds the MAC. Sending to `8.8.8.8` masks to a different network, so the frame goes to the gateway's MAC while the packet keeps `8.8.8.8` as its destination. Two layers, two addresses, one journey.

**ARP** finds the MAC for an IP on the local link: a broadcast "who has this address," answered by the owner. Because the reply is trusted, anyone can claim an address that is not theirs - **ARP spoofing** - and sit in the path. The defenses are switch features such as dynamic ARP inspection and static entries for critical hosts.

### What happens when you type a URL

Hold this sequence in your head. Chapter [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md) turns each step into flags and fields.

1. **Parse.** The browser splits `https://example.com/login` into scheme, host, port (443 by default for HTTPS), and path.
2. **Check caches.** Browser cache, OS resolver cache, and the hosts file, in that order. A hit skips the next step, which is why a stale entry causes "the site moved but my laptop disagrees."
3. **Resolve.** Otherwise the OS asks a **recursive resolver**, which walks the hierarchy - root, then the `.com` servers, then example.com's authoritative servers - and returns an A record (IPv4) or AAAA record (IPv6).
4. **Connect.** TCP to the resolved address on port 443: SYN, SYN-ACK, ACK. Both sides now agree on sequence numbers and the connection exists.
5. **Secure.** TLS runs inside TCP. The client sends a ClientHello with the server name and supported ciphers; the server returns its certificate chain; the client validates the chain to a trusted root and checks the name and dates; both derive session keys. Everything after this is encrypted, including the HTTP request.
6. **Request.** `GET /login HTTP/1.1` with a `Host` header, cookies, and a user agent. The server returns a status, headers, and a body.
7. **Render.** The browser parses the HTML, fetches subresources, and runs JavaScript, which may issue further requests.
8. **Close or reuse.** The connection stays alive briefly and is reused, then closed.

### The URL journey as messages

```mermaid
sequenceDiagram
    participant B as Browser
    participant O as OS resolver
    participant R as Recursive DNS
    participant W as example.com
    B->>O: Resolve example.com
    O->>R: Query for A record
    R-->>O: A record (IP address)
    B->>W: TCP SYN, SYN-ACK, ACK on port 443
    B->>W: TLS ClientHello, certificate validated
    B->>W: GET /login with Host header
    W-->>B: Response, then render
```

### Why this matters for security

Every step is an interception point with a matching defense.

| Step | Attack | Defense |
| --- | --- | --- |
| DNS | Spoofed or poisoned answer | DNSSEC, trusted resolvers, DNS filtering |
| TCP | Reset injection, port scanning | Firewall rules, monitoring |
| TLS | Interception proxy, stolen key | Certificate validation, pinning, HSTS |
| HTTP | Header injection, session theft | Secure and HttpOnly cookies, CSP |
| Application | Injection, XSS | Input handling, output encoding |

The padlock means one specific thing: the connection is encrypted to the holder of a certificate chaining to a trusted root, and the name matches. It does not mean the site is honest, well configured, or safe. Many malicious sites have valid certificates too, because free automated certificate authorities such as Let's Encrypt issue them to anyone who controls the domain.

Do not try to memorize port numbers yet. Learn the *conversation* each protocol has. Ports are labels on doors; the interesting part is what happens after the door opens.

---

## Hands-on labs

### Lab 1.1 - Hardware and port inventory

*Status: untested. Steps are written from the docs and have not been run.*

1. Open your machine's system information (Windows: **System Information**; Linux: `lscpu`, `lsblk`, `lspci`; macOS: **System Information**).
2. Record CPU, RAM, disk, NIC model, and firmware/BIOS version.
3. Photograph or sketch the physical ports you can see.
4. Note which component you would upgrade first and why.

**Deliverable:** a one-page inventory in your notes repo. Reuse it in [Appendix A](./appendix-a-lab-setup.md).

**What good looks like:** the inventory names the firmware version and whether Secure Boot is on, and the sketch identifies each connector by type rather than "USB thing." If you cannot say what a port is for, that is the gap to close.

### Lab 1.2 - Troubleshooting drill

*Status: untested. Steps are written from the docs and have not been run.*

Have a partner break one thing in a VM (wrong DNS, disabled NIC, blocked port). Without asking what they changed, run the layered triage above and document each check. Time yourself: under 15 minutes is a good first target.

**What good looks like:** your notes show the command you ran and the line of output that changed your mind at each layer, plus one sentence on what you ruled out. If you fixed it in two minutes by guessing, run it again and force yourself through the tree.

### Lab 1.3 - Document sharing audit

*Status: untested. Steps are written from the docs and have not been run.*

In your own cloud account, list every shared file and its link scope. Tighten anything set to "anyone with the link." Write down what you found. This is a tiny but genuine GRC exercise ([05](./05-security-foundations-part-2-governance.md)).

**What good looks like:** for each item you can state who can open it and why that is the right answer, including the ones you left shared.

### Lab 1.4 - Read a link light

*Status: untested. Steps are written from the docs and have not been run.*

Unplug your Ethernet cable, note the adapter status, plug it back in, and watch both the light and the OS state change. Capture the sequence in `Get-NetAdapter` or `ip a` from disconnect to a working address. Two minutes of observation, and the next "no link light" ticket stops being abstract.

---

## Common mistakes

- **Blaming the network first.** Start at the layer closest to the symptom and move outward.
- **Changing five things at once.** You will never learn which one fixed it.
- **Assuming "no link light" is a driver issue.** It is usually the cable or port.
- **Ignoring document security.** Files are the most common initial-access vehicle.
- **Treating a TPM as disk encryption.** It holds and releases keys; the OS does the encrypting.
- **Trusting a padlock as a trust signal.** It proves encryption and a certificate chain, not intent.
- **Closing a ticket on "it works now."** Without a cause, it will come back.

---

## Checklist

- [ ] Computer Hardware Components
- [ ] Connection Types and their function
- [ ] OS-Independent Troubleshooting
- [ ] Understand Basics of Popular Suites
- [ ] Basics of Computer Networking

Practice-platform topics, covered in [04](./04-certifications-and-deliberate-practice.md):

- [ ] CTFs (Capture the Flag)
- [ ] HackTheBox / TryHackMe / VulnHub / picoCTF / pwn.college

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [RFC 1918, private IPv4 address space](https://www.rfc-editor.org/rfc/rfc1918)
- [UEFI specifications](https://uefi.org/specifications)
- [TCG (Trusted Computing Group) TPM 2.0 library specification](https://trustedcomputinggroup.org)

---

