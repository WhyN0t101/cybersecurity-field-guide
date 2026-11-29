# Appendix A - Lab Setup

[Guide home](../README.md) · [Previous: 00 How to use this guide](./00-how-to-use-this-guide.md) · [Next: Appendix B - Toolkit](./appendix-b-toolkit.md)

Build this before chapter 02. A safe, repeatable lab is the single highest-leverage thing you can do for the rest of the guide: every technique in [06](./06-offensive-security.md), every detection in [07](./07-defensive-security.md), and every cloud scenario in [08](./08-cloud-security.md) assumes you have somewhere harmless to break things. The build takes an evening. Skipping it means you spend your study time debugging your environment instead of learning the material.

The lab has three parts: an attacker machine, one or more targets, and a private network connecting them that touches nothing you care about.

---

## 1. Design principles

1. **Isolation first.** Lab traffic must never touch your real LAN or production equipment.
2. **Snapshot before change.** Every VM gets a clean `baseline` snapshot.
3. **No shared credentials.** Do not reuse your real passwords, SSH keys, or browser profiles.
4. **No shared folders/clipboard** for malware or exploitation labs.
5. **Rebuild is cheap.** If a VM behaves strangely, restore the snapshot - do not "fix" it in place.

Each rule exists because someone learned it the expensive way.

**Isolation first.** You bridge a Windows VM to your home network so it can download updates, then run a sample that turns out to be real ransomware. It resolves your router, scans `192.168.1.0/24`, finds the NAS holding family photos, and encrypts the shares reachable with the credentials cached on that VM. Bridged mode gives the guest a real address on your real subnet, so from the malware's point of view it *is* a machine in your house. Isolation is not about the malware you expect; it is about the one you did not recognize.

**Snapshot before change.** Without one, a broken VM means reinstalling the OS, reapplying updates, reinstalling tools, and reconfiguring the network - two to four hours for a target, longer for a customized attacker box. A snapshot turns that into a thirty-second revert. Snapshot before the first change you might regret, which in practice means before you install anything.

**No shared credentials.** Credential reuse turns an exercise into an incident. When you crack a captured hash, it should be a throwaway `Password123`, not the password on your email. The same goes for SSH keys: a real key authorized on a compromised lab box is now in someone else's hands.

**No shared folders or clipboard.** Shared folders are a host service exposing a directory to the guest; shared clipboard is a two-way data channel. Both are paths from a compromised guest back to the host. For malware work, disable both and treat drag-and-drop as the same risk.

**Rebuild is cheap.** "Fixing" a strange VM teaches you nothing about the vulnerability and may leave attacker persistence in place. If a target misbehaves after an exploit, you cannot trust your observations: was that restart your exploit, or something that arrived earlier? Reverting gives you a known state. A monthly rebuild from scratch also proves your notes are good enough to reproduce the lab.

The cost of all five rules is twenty minutes of setup. The cost of skipping one is measured in lost weekends.

---

<a id="network-modes"></a>

## 2. Understand virtual network modes

The network mode is the most important lab setting and the one beginners get wrong. It decides what the VM's virtual adapter is plugged into.

| Mode | Guest sees | Internet | Host LAN | Use for |
| --- | --- | --- | --- | --- |
| NAT | `10.0.2.15`, gateway `10.0.2.2` (VirtualBox defaults) | Yes, via host | Outbound only, as the host | Updates, downloads |
| Bridged | A lease from your real LAN DHCP | Yes | Yes, both ways | Realistic network simulation - risky |
| Host-only | `192.168.56.x`, host at `192.168.56.1` | No | Host only | Attacker ↔ target labs |
| Internal network | Only peers on the same named network | No | No | Malware analysis, isolated clusters |

**Recommended layout:**

```text
Internet
   │ (NAT)
┌──┴──────┐   host-only / internal network "labnet"
│  Kali   │──────────────────┐
└─────────┘                  │
┌─────────────┐   ┌──────────┴──┐
│ Ubuntu target│  │ Windows eval│
└─────────────┘   └─────────────┘
```

Give each VM **two adapters** if needed: adapter 1 NAT (for updates), adapter 2 host-only/internal (for lab traffic). Disable adapter 1 during offensive/malware labs.

### What NAT actually does

The hypervisor runs a small router between the guest and your host's network stack. The guest is configured with a private address (`10.0.2.15`), a default gateway (`10.0.2.2`), and a DNS proxy (`10.0.2.3`). None of those exist on your real LAN.

When the guest connects to `example.com`, it sends a packet from `10.0.2.15:49152`. The NAT engine rewrites the source to your host's address and a chosen port, say `192.168.1.50:51000`, records the mapping in a translation table, and forwards it. The reply arrives at `192.168.1.50:51000`, the engine looks up the table, rewrites the destination back to `10.0.2.15:49152`, and delivers it. That is why NAT "just works" outbound: the guest starts every conversation, so a mapping always exists.

The security property follows. With no mapping, nothing on your LAN can initiate a connection to the guest, and the guest's address is unroutable outside the hypervisor. NAT is not a firewall - the guest can still reach LAN hosts outbound, and those hosts see your machine - but it removes the guest from your home network's inbound attack surface.

### Why host-only cannot reach the internet

Host-only mode creates a virtual switch with two kinds of ports: the host's virtual adapter and the guests'. There is no port to a physical NIC, so there is no path off the machine. The host adapter gets an address such as `192.168.56.1/24`, guests get addresses in the same range, and no default gateway is supplied because there is nowhere for a default route to point.

If you add a default route pointing at the host and configure the host to forward and translate those packets, you have rebuilt NAT by hand and removed the isolation. Do not. If a lab VM needs a package, download it on the host, or enable the NAT adapter, install, then disable it again.

### What "internal network" means

An **internal network** is host-only mode with the host's adapter unplugged. In VirtualBox you name it, for example `intnet`, and only VMs using the same name see each other. The host cannot reach them either. This is the right mode for malware analysis, where you do not want the sample to have any path to your machine. The trade-off is convenience: you cannot copy files in over the network, so you stage them on an ISO or a temporarily attached adapter.

### Bridged mode: the one to avoid

Bridged mode attaches the VM's adapter to a physical adapter, so the VM sends and receives frames on your real LAN. It gets a DHCP lease from your router, appears in the client list, answers ARP, and can be reached by every device on the network. From the network's perspective it is a new computer in your house. That is what you want when studying how a host behaves on a corporate subnet, and exactly what you do not want when the VM runs exploit code: a bridged VM running a vulnerable service is a vulnerable service on your home network, and a bridged VM running malware is malware with a route to your NAS, printer, and family laptops. Bridged traffic is forwarded at layer 2, so it can also bypass host firewall rules. Use it deliberately, on a network you control, and never for malware.

### Verifying isolation

Do not assume the mode did what you asked. Check from inside the guest.

```bash
ip -br a                 # addresses and which interfaces are up
ip route                 # default route, and via which gateway
ping -c 2 192.168.1.1    # your real gateway - must fail with NAT off
dig example.com          # must fail if no resolver is reachable
traceroute 8.8.8.8       # first hop that answers, or nothing
```

On Windows use `ipconfig /all`, `route print`, `Resolve-DnsName`, and `tracert`. Two cautions. A failed ping is not proof of isolation, because ICMP is often blocked while TCP works, so also try `nc -vz <ip> 445` or `curl -m 3 http://<ip>`. And a default route on the NAT adapter is normal; isolation means the lab interface has no route out.

---

## 3. Hardware and software

| Item | Minimum | Recommended |
| --- | --- | --- |
| CPU | 4 cores with VT-x/AMD-V | 8+ cores |
| RAM | 8 GB | 16-32 GB |
| Disk | 80 GB free SSD | 200 GB+ NVMe |
| Hypervisor | VirtualBox (free) | VMware Workstation Pro or Proxmox VE |
| Attacker OS | Kali Linux (or ParrotOS) | Kali + a separate clean Linux |
| Targets | Ubuntu Server, Windows evaluation | + Metasploitable 3, DVWA/Juice Shop |
| Analysis tools | Wireshark, text editor, Git | Ghidra, Autopsy, FTK Imager |

**RAM is the binding constraint, not CPU.** The host needs 4-8 GB for itself and every running VM reserves its full allocation. Three VMs at 4 GB on a 16 GB host is already the limit; the machine swaps and every exercise feels broken. Plan the number of VMs running at once, not the number you create.

**Disk is cheap until snapshots arrive.** Virtual disks are thin-provisioned and grow as the guest writes. Snapshots store changed blocks, but a chain of ten on a busy VM can exceed the original disk. Keep 20-30 percent free and prune chains you no longer need.

**Enable virtualization in firmware.** VT-x (Intel) or AMD-V must be on in BIOS/UEFI. If a 64-bit guest refuses to boot or crawls, check this and any Hyper-V conflict first.

**Wireless testing needs a physical adapter.** Monitor mode and packet injection require a USB Wi-Fi adapter passed through to the VM; the host's built-in card is managed by the host OS.

**Host OS notes:**

- Windows: enable Hyper-V/Windows Hypervisor Platform if your hypervisor needs it, but be aware it may conflict with VirtualBox.
- macOS: UTM or Parallels works well on Apple Silicon; x86 images need emulation or ARM builds.
- Linux: KVM/Proxmox gives the best performance.

---

<a id="build-virtualbox"></a>

## 4. Build with VirtualBox (simple path)

VirtualBox is the right first hypervisor: free, cross-platform, and its host-only networks and snapshots are easy to reason about. Menu names below are stable across recent 7.x releases.

**Step 1 - install.** Install VirtualBox and the Extension Pack from the same version. The Extension Pack is optional; it adds USB 2.0/3.0 and remote display, and it is extra code in the host's most privileged layer.

```powershell
VBoxManage --version
```

The version must match the Extension Pack in File → Preferences → Extensions. A mismatch causes strange failures later.

**Step 2 - create labnet.** File → Host Network Manager → Create. Set IPv4 `192.168.56.1`, mask `255.255.255.0`, DHCP off - you will use static addresses so notes and screenshots stay valid.

Verify on the host: `ipconfig` (Windows) or `ip a` shows "VirtualBox Host-Only Network" with `192.168.56.1`. If it is missing, the driver did not install; reinstall before continuing.

**Step 3 - create the VMs.**

| VM | RAM | Disk | Adapters |
| --- | --- | --- | --- |
| `kali` | 4096 MB | 50 GB | NAT + host-only labnet |
| `ubuntu-target` | 2048 MB | 25 GB | NAT + host-only labnet |
| `win-target` | 4096 MB | 80 GB | NAT + host-only labnet |

For each: New → name and type → RAM → VDI, dynamically allocated → size. Then in Settings check four things: System → Processor, at least two vCPUs and nested paging on; Display → 3D acceleration off; Network → Adapter 1 NAT, Adapter 2 host-only labnet; Shared Folders and Shared Clipboard disabled.

**Step 4 - install the OS.** Download ISOs only from the vendor and verify the checksum before booting.

```powershell
certutil -hashfile .\image.iso SHA256
```

Compare against the published value. During the Kali install, create a normal user (not just root) with a lab-only password. For Windows, use an evaluation image you are licensed to run and a local account with a lab-only password.

**Step 5 - confirm addressing.**

```bash
ip -br a            # Linux
ipconfig /all       # Windows
```

You should see two interfaces: the NAT adapter at `10.0.2.15` (or a lease in that range), and the labnet adapter in `192.168.56.0/24`.

**Step 6 - static addresses on labnet.** On Ubuntu, edit the file under `/etc/netplan/` (`ls /etc/netplan/` to find it) so the lab interface is fixed and has no default route:

```yaml
network:
  version: 2
  ethernets:
    enp0s8:
      dhcp4: false
      addresses:
        - 192.168.56.20/24
      optional: true
```

Use the interface name from `ip -br a` - the second adapter, not the NAT one. Do not add a gateway or default route here; the NAT adapter already provides the only route off the machine.

```bash
sudo netplan apply
ip -br a
ip route
```

On Windows, open `ncpa.cpl`, right-click the second adapter, Properties → IPv4 → Properties → "Use the following IP address": `192.168.56.30`, mask `255.255.255.0`, gateway and DNS blank. Verify with `ipconfig /all` and `route print`.

Use a plan you can remember: Kali `.10`, Ubuntu `.20`, Windows `.30`, host `.1`. Write it in `targets.md` immediately, because you will not remember it in three weeks.

**Step 7 - DNS.** An isolated network has no resolver, so name resolution fails - and that is correct. Do not point labnet at `8.8.8.8`; you will only create timeouts that look like a broken lab. Put entries in `/etc/hosts` on each VM (`192.168.56.20 dvwa.lab`), or run `dnsmasq` on Kali. For a lab, `/etc/hosts` is enough and teaches you what DNS does.

**Step 8 - test both directions.** From Kali:

```bash
ping -c 3 192.168.56.20
ping -c 3 192.168.56.30
nc -vz 192.168.56.20 22
```

From each target, ping `192.168.56.10` and confirm replies. Then test the boundary: with the NAT adapter disabled, `ping 8.8.8.8` and `ping 192.168.1.1` from a target must both fail. If either succeeds, check adapter attachments before running anything. `arp -a` on Kali should list the targets by MAC address, which proves layer 2 connectivity rather than a cached name.

**Step 9 - snapshot.** With the VM powered off, take a snapshot named `baseline` and describe the date and what is installed. Powering off first keeps the snapshot free of memory state and makes restores deterministic. Do this for all three VMs before installing a single tool.

---

<a id="build-proxmox"></a>

## 5. Build with Proxmox VE (homelab path)

Proxmox VE is a Type 1 hypervisor with a web interface on port 8006. It teaches bridges, storage, and snapshots that VirtualBox hides.

**Use a separate machine.** On a laptop, the hypervisor shares a kernel and filesystem with your email and documents. A dedicated box can be wiped freely and kept off your main network. Separate is not isolated, though: if it is on your home switch, it is on your home network.

**Use an isolated bridge.** A Proxmox bridge is a virtual switch. `vmbr0` is the uplink (physical NIC, host management address, gateway). `vmbr1` is the lab switch with no physical port:

```text
auto vmbr1
iface vmbr1 inet static
    address 10.10.10.1/24
    bridge-ports none
    bridge-stp off
    bridge-fd 0
```

`bridge-ports none` is the key line: no physical interface means no path out. Apply with `ifreload -a`, then check `ip -br a` and `bridge link`.

**Build order.**

1. Install Proxmox VE from the official ISO with a strong root password and a LAN management address.
2. Create `vmbr1` on a subnet that does not overlap your home LAN.
3. Create VMs with two NICs: `net0` on `vmbr0` for updates, `net1` on `vmbr1` for lab traffic, static addresses in `10.10.10.0/24`.
4. Verify from a guest: `ping 10.10.10.1` works, and `ping 8.8.8.8` fails once `net0` is disconnected.
5. Snapshot before installing anything: `qm snapshot <vmid> baseline --description "clean install"`. Restore with `qm rollback <vmid> baseline`.

Use ZFS for storage if you can (cheap checksummed snapshots); otherwise `local-lvm` snapshots are fine. Do not add VLAN-aware bridges until you are ready for [VLAN hopping](./06-offensive-security-part-1-attacks-and-web.md#common-attacks) exercises: a misconfigured trunk is a real path between segments.

---

<a id="install-the-target-applications"></a>

## 6. Install the target applications

| Target | Install | Used in |
| --- | --- | --- |
| DVWA | LAMP stack + DVWA source on Ubuntu | [06 Lab 6.2](./06-offensive-security.md#lab-62-web-attacks-in-dvwa--owasp-juice-shop) |
| OWASP Juice Shop | `docker run -p 3000:3000 bkimminich/juice-shop:v20.1.1` (pin the tag; check Docker Hub for newer) | [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10) |
| Metasploitable 3 | Built from Rapid7's GitHub repo with Vagrant (needs ~65 GB free disk, 4.5 GB RAM); Metasploitable 2 is a lighter fallback | [06 Lab 6.3](./06-offensive-security.md#lab-63-exploitation-with-metasploit) |
| VulnHub images | Download OVA, import, set network to labnet | [04](./04-certifications-and-deliberate-practice.md#ctf-platforms) |
| Splunk Free / Wazuh | Install on a fourth VM or host | [07 Lab 7.1](./07-defensive-security.md#lab-71-log-analysis-in-splunk--wazuh) |

**DVWA** is a PHP and MySQL application that ships with deliberately broken code. Each module - SQL injection, reflected and stored XSS, command injection, file inclusion, file upload, CSRF - has a security level (low, medium, high, impossible). At "low" there are no defenses; at "impossible" you see the fixed version. Exploit it, then read the source to see what changed. It runs on the Ubuntu target behind Apache and PHP ([Lab 6.2](./06-offensive-security.md#lab-62-web-attacks-in-dvwa--owasp-juice-shop)).

**OWASP Juice Shop** is a modern single-page application (Node.js backend, Angular frontend) built around the OWASP Top 10. A scoreboard tracks solved challenges, and it covers broken access control, injection, XSS, insecure deserialization, and JWT handling, with a real REST API to attack from `curl` or Burp. It is the better choice for practicing against something that looks like a current application rather than a 2010s one.

**Metasploitable 3** is a deliberately vulnerable VM built by Rapid7 with Packer and Vagrant, in Ubuntu and Windows variants. It runs outdated network services, which makes it a realistic target for Metasploit and manual work. It is heavier than DVWA and closer to a real host, which is why [Lab 6.3](./06-offensive-security.md#lab-63-exploitation-with-metasploit) uses it. Metasploitable 2, the older Linux image, is still useful for quick practice but very dated.

**VulnHub images** are community boot2root VMs distributed as OVAs, with wide variation in quality and difficulty. After importing one, always check the adapter - many default to bridged, and you must move them to labnet before booting.

**Splunk Free and Wazuh** are the SIEM options for [Lab 7.1](./07-defensive-security.md#lab-71-log-analysis-in-splunk--wazuh). Splunk Free is easy to start with, but its free license caps indexing at 500 MB per day. Repeated violations (3 in a rolling 30 days) disable search, so size log sources to fit before designing a log-heavy exercise. Wazuh is open source, ships agent, manager, indexer, and dashboard, and is closer to what a small SOC runs. Give either its own VM and disk, because indexing is I/O heavy.

### Pulling images safely

Container images are code you did not write, running on your kernel.

- **Pull from the official namespace** and read the image page. `bkimminich/juice-shop` is the maintainer's repository; a random fork is not.
- **Pin a version instead of `latest`.** Record the tag you used (`docker pull bkimminich/juice-shop:<tag>`) so a rebuild next month gives the same application. Check available tags on the registry rather than guessing.
- **Publish only where you need it.** `-p 3000:3000` binds all interfaces; `-p 192.168.56.20:3000:3000` binds only the lab address. Docker writes its own firewall rules, so a published port can be reachable even when the host firewall looks like it blocks it.

Run targets with `--rm`, and never add `--privileged` or mount the Docker socket into a deliberately vulnerable app. Treat an image with no signature or provenance information as untrusted and keep it on the isolated network.

Keep a `targets.md` file with: name, IP, OS, credentials, purpose, snapshot date. Add the image tag or ISO version. When a lab breaks six weeks later, this file is the difference between a ten-minute fix and an evening of guessing.

---

## 7. Hardening the lab host

The lab is a collection of deliberately vulnerable software. The host is the one machine that must not be.

**Full-disk encryption.** Enable BitLocker (Windows Pro), FileVault (macOS), or LUKS (Linux). The threat is physical: a stolen or resold laptop containing malware samples, credential dumps, and snapshots of compromised systems. Encryption at rest protects data when the machine is off; it does nothing against malware running while you are logged in, so it complements isolation rather than replacing it.

**Host firewall.** Enable it and deny inbound by default. On Proxmox, the web interface on 8006 is an administrative service - restrict it to your management network. VirtualBox host-only adapters are host interfaces too; check nothing is listening on them that you did not intend.

**Browser profile isolation.** Lab sites, exploit kits, and "download this proof of concept" links do not belong in the browser where you are logged into email and banking. Use a separate profile with no password manager, no synced bookmarks, and no authenticated sessions, or browse in a disposable VM. Profile isolation is weaker than a VM, but it costs one click.

**The hypervisor is attack surface.** VirtualBox, VMware, and Proxmox are large privileged codebases, and the convenience features are the risky parts: shared folders, clipboard, drag-and-drop, 3D acceleration, USB passthrough, remote display. Each is a channel between guest and host. Guest Additions and the Extension Pack add more privileged code. Patch the hypervisor, disable unused features, and do not install the Extension Pack "just in case".

**Snapshots are data.** A snapshot of a running VM can contain memory, including plaintext credentials and keys, and snapshot files are not encrypted unless you enabled VM encryption. Protect the snapshot directory like the disks.

**Everything else:**

- Do not store real personal files in lab VMs.
- Use a separate host user account for lab work if you can.
- Keep hypervisor and guest additions updated.
- For malware analysis: disconnect NAT adapter, disable shared folders and clipboard, take a fresh snapshot, and use a dedicated analysis VM ([07](./07-defensive-security-part-4-hunting-forensics-malware.md#malware-analysis)).
- Check whether the machine is employer-managed before installing a hypervisor. "It is only a lab" is not a defense in a policy investigation.

---

## 8. Maintenance routine

| Cadence | Task |
| --- | --- |
| Before each lab | Restore or verify clean snapshot |
| Weekly | Update Kali packages (`sudo apt update && sudo apt full-upgrade`) |
| Monthly | Rebuild one VM from scratch to practice recovery |
| Quarterly | Review lab network mode and target inventory |

The cadence matters more than any single task. Restoring before each lab guarantees your results come from this session's work. Weekly updates keep the attacker box current without leaving a half-finished upgrade in the middle of an exercise. The monthly rebuild is a drill: if you cannot rebuild a target from your notes, your notes are wrong, and you found out at a convenient time instead of during an incident.

Prune snapshot chains you no longer need, and check free space before disk images or packet captures. Running out of disk mid-exercise is a lesson in capacity planning, not forensics.

---

## 9. Troubleshooting the lab itself

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| VM has no network | Wrong adapter attached | Check VM settings and `ip a` |
| VM gets `169.254.x.x` | DHCP failed | Enable DHCP or set static IP on labnet |
| Cannot ping between VMs | Different networks / firewall | Confirm same subnet; check host firewall |
| Slow VM | Insufficient RAM / 3D acceleration | Increase RAM, disable 3D acceleration |
| Hypervisor conflict | Hyper-V/VirtualBox clash | Disable one, or use WSL2-compatible versions |
| Snapshot restore breaks networking | MAC address changed | Re-check adapter attachment and DHCP lease |

Work the problem in order. Most "the lab is broken" reports are an adapter that is not attached; most of the rest are an address on the wrong subnet.

```text
VM has no network
|-- 1. Adapter attached and connected?        ip link
|      `-- no  -> attach adapter, enable "Cable connected"
|-- 2. Interface has an address?              ip -br a
|      `-- 169.254.x.x -> DHCP failed: set a static address
|-- 3. Route to the peer exists?              ip route
|      `-- no  -> wrong subnet or missing address
|-- 4. Peer answers at layer 3?               ping <peer>
|      `-- no  -> host firewall or wrong network mode
|-- 5. Service answers on its port?           nc -vz <peer> <port>
|      `-- no  -> not listening: ss -lntp on the peer
`-- 6. Name resolution works?                 dig <name>
       `-- no  -> expected on an isolated net: use /etc/hosts
```

Read it as a sequence of eliminations, not a checklist to run all at once. Each step asks a narrower question: is there a link, an address, a path, a listener, a name. When you find the first "no", stop - everything after it is noise until it is fixed.

Three traps. A failed `ping` does not mean the network is down; Windows Firewall blocks ICMP by default, so test TCP too. A VM that pings but cannot browse usually has working routing and broken DNS. And after a snapshot restore the guest may come back with a different MAC address, which breaks DHCP reservations and static ARP entries.

---

## Completion check

- [ ] Three VMs built and reachable on the isolated network.
- [ ] `baseline` snapshots taken for every VM.
- [ ] NAT disconnected for any malware/exploitation lab.
- [ ] `targets.md` written with IPs and credentials.
- [ ] One target app (DVWA or Juice Shop) running.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [VirtualBox user manual](https://www.virtualbox.org/manual/)
- [Proxmox VE documentation](https://pve.proxmox.com/wiki/Main_Page)
- [Splunk documentation](https://help.splunk.com)

---

---

**Next:** [Appendix B - Toolkit](./appendix-b-toolkit.md)
