# 02 - Operating Systems & Virtualization

[Previous: 01 Fundamental IT Skills](./01-fundamental-it-skills.md) · [Guide home](../README.md) · [Next: 03 Networking Knowledge](./03-networking-knowledge.md)

> Topics: **Operating Systems**, **Basics of Virtualization**, **Common Virtualization Technologies**

Nearly every security tool runs on Linux, most corporate endpoints run Windows, and a meaningful share of developers use macOS. You need to be fluent enough in all three to move between them without hesitation - not because you will memorize every command, but because the same handful of ideas (privilege, identity, persistence, logging) appear in each under a different name.

---

## Why it matters

- Privilege escalation, persistence, and forensics are **OS-specific**. A technique that works on Linux has a Windows and a macOS cousin, and an investigator who knows only one misses evidence.
- Logs, permissions, processes, and scheduled tasks differ by OS, so "what does normal look like" is a per-platform question.
- A lab that is not isolated can damage your host or leak traffic to your real network.
- Understanding hypervisors is a prerequisite for [cloud security](./08-cloud-security.md) and [malware analysis](./07-defensive-security-part-4-hunting-forensics-malware.md). Every cloud instance is a VM, and every sandbox is a VM that you hope contains the sample.

---

<a id="operating-systems"></a>

## 1. Windows, Linux, macOS

### The shared model: what an operating system actually does

An operating system manages the CPU, memory, disks, and network, and decides who may ask for them. Those two jobs, multiplexing and authorization, are the core of its security model.

**Privilege separation.** The CPU runs kernel code in ring 0 and everything else in ring 3. User code cannot touch hardware or another process's memory; it asks the kernel through a **system call**, which validates every argument. A bug in a browser tab is a browser bug; a bug in the kernel is a machine compromise. `strace ls` prints the system calls a program makes.

**Processes and threads.** A process has an address space, open handles, and a security identity (a token on Windows, a UID/GID on Linux). Threads run inside it and share its memory. Children inherit credentials, so whoever controls what gets executed inherits its privileges.

**Virtual memory.** Each process sees its own address space. Page tables map it to physical frames, and permission bits are enforced on every access. Idle pages go to swap or `pagefile.sys`, so secrets held in memory can end up on disk.

**Filesystems and drivers.** A filesystem maps names to data and stores permissions, timestamps, and block locations (inodes on ext4, the Master File Table on NTFS). Deleting usually removes only the name, which is why disk imaging recovers data. Drivers run in kernel mode, so a driver bug is a full compromise.

**Boot.** Firmware, then bootloader, then kernel, then the first user process (`systemd`, `launchd`, or `smss.exe` then `wininit.exe`). Every stage is a target. [01](./01-fundamental-it-skills.md) covers the chain and its controls.

### Windows

| Concept | Where to look | Notes |
| --- | --- | --- |
| Users/groups | Local Users and Groups, `whoami /groups` | Administrators, Users, SYSTEM |
| Permissions | NTFS ACLs, `icacls` | Inheritance matters; check effective access (section 5 below) |
| Processes | Task Manager, `Get-Process` | Look for unusual parent/child relationships |
| Services | `services.msc`, `Get-Service` | Service accounts are privilege targets |
| Logs | Event Viewer, `Get-WinEvent` | Security, System, Application, Sysmon |
| Scheduled tasks | Task Scheduler, `schtasks` | Common persistence mechanism |
| Registry | `regedit`, `reg query` | Run keys, services, autostart |
| Firewall | Windows Defender Firewall | Profiles: Domain/Private/Public |

```powershell
Get-NetTCPConnection -State Listen
Get-LocalUser | Select Name, Enabled
icacls C:\Shared
Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4624} -MaxEvents 10
```

#### The registry

The registry is a set of **hives**, each backed by a file under `C:\Windows\System32\config`: `SYSTEM` (hardware, services, boot), `SOFTWARE`, `SAM` (local accounts and hashes), `SECURITY` (cached credentials), and `NTUSER.DAT` per user. `SAM` and `SECURITY` are locked while Windows runs, which is why credential dumping needs SYSTEM or offline copies.

It records **autostart** decisions that are easy to write and easy to miss:

```text
HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run
HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run
HKLM\SYSTEM\CurrentControlSet\Services\<name>   (Start = 2 means automatic)
HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon   (Shell, Userinit)
```

An `HKCU` Run entry needs no administrator rights and leaves no startup-folder file. A key that a standard user can write and a SYSTEM service reads at startup is a privilege escalation.

#### Services and tokens

A **service** is configured under `HKLM\SYSTEM\CurrentControlSet\Services\<name>` (`ImagePath` is the binary, `ObjectName` the account). Service accounts are targets because they often hold more rights than the users who can reconfigure them. The classic escalation is a service binary in a user-writable folder, or an unquoted path with spaces (`C:\Program Files\My App\svc.exe` tries `C:\Program.exe` first).

At logon Windows builds an **access token** (user SID (Security Identifier), group SIDs, privileges, integrity level). Access checks use the token, which is why group changes need a new logon. Integrity levels (Low, Medium, High, System) add a second gate with a no-write-up rule. UAC (User Account Control) gives an administrator a filtered Medium token by default; "Run as administrator" creates the High token.

#### Event Log channels

Windows writes structured events to `.evtx` files under `C:\Windows\System32\winevt\Logs`.

| Channel | Contains | Events worth knowing |
| --- | --- | --- |
| Security | Logons, privilege use, account changes | 4624 logon, 4625 failed logon, 4672 special privileges, 4688 process creation |
| System | Kernel, drivers, services, shutdowns | 7036 service state change, 6008 unexpected shutdown |
| Application | Application crashes and errors | 1000 application fault |
| PowerShell/Operational | Engine and pipeline events | 4104 script block, only if enabled |

For 4624, the **logon type** matters: 2 console, 3 network, 5 service, 10 Remote Desktop. A type 10 at 03:00 from an unexpected address tells a different story than a type 3 from the file server. Command lines in 4688 are recorded only if "Include command line in process creation events" is enabled, a common reason investigations come up short.

#### PowerShell versus cmd

`cmd.exe` passes text. **PowerShell** passes .NET objects, so `Get-Process | Where-Object CPU -gt 100` filters a number. Use real cmdlet names in scripts, not aliases. PowerShell is also the most common attacker tool, so defend by logging: **Script Block Logging** (event 4104) records code after de-obfuscation, and **AMSI** lets antivirus inspect scripts before they run. Execution policy is a guardrail, not a boundary; `-ExecutionPolicy Bypass` defeats it.

### Linux

| Concept | Where to look | Notes |
| --- | --- | --- |
| Users/groups | `/etc/passwd`, `/etc/group`, `id` | `root`, `sudo`, wheel group |
| Permissions | `ls -l`, `chmod`, `chown`, `setfacl` | User/group/other + r/w/x |
| Processes | `ps`, `top`, `htop`, `/proc` | Every process has a PID and an owner |
| Services | `systemctl`, `/etc/systemd/system` | Units, timers, enable vs start |
| Logs | `/var/log`, `journalctl` | auth.log / secure is your friend |
| Cron | `crontab -l`, `/etc/cron*` | Common persistence mechanism |
| Network | `ip`, `ss`, `iptables`/`nft` | Replaces older ifconfig/netstat tools |
| Packages | `apt`, `dnf`, `pacman` | Repos, signed packages, updates |

```bash
id
sudo systemctl status ssh
ss -tulpn
journalctl -u ssh --since "1 hour ago"
find / -perm -4000 -type f 2>/dev/null   # SUID files
```

**Where things live.** Configuration drift shows in `/etc`, persistence in `/etc` and `/var`, evidence in `/var/log`, user data in `/home`. `/tmp` is world-writable with the sticky bit.

**Everything is a file, and `/proc` is the kernel's window.** Each PID directory exposes `cmdline`, `environ`, `exe`, `cwd`, `fd/`, `maps`, and `status`. A `/proc/<pid>/exe` link ending in `(deleted)` means the binary was unlinked while running, a common malware trick. `maps` shows injected shared objects that `ls` never lists.

**Processes and signals.** `fork()` copies a process and `execve()` replaces its program. Look at PPID (Parent Process ID) chains, not just names: an `sshd` whose parent is a web server is not sshd. `SIGTERM` asks politely; `SIGKILL` cannot be caught.

**systemd.** PID 1 reads **units**: `.service` (daemon), `.socket`, `.timer` (cron replacement), `.target` (runlevel-like group). Overrides in `/etc/systemd/system` win over package units. `systemctl enable` only symlinks a unit to start at boot; `start` runs it now. A running but not enabled malicious unit dies at reboot; an enabled one waits. Systemd persists easily: a file write plus one `enable`.

```ini
# /etc/systemd/system/backup.timer
[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true
```

`Persistent=true` runs a missed job at the next opportunity. `systemctl list-timers` shows schedules.

**Packages.** `apt`, `dnf`, and `pacman` verify a signed repository index, then each package hash. That gives authenticity and integrity, not safety: a signed package from a compromised repository is still malicious, and `dpkg -i` skips the check. `dpkg -S <file>` names the owning package; an unowned binary is worth explaining.

**How `sudo` works.** `/usr/bin/sudo` is owned by root with the SUID bit (`4755`), so it starts as root and decides whether to keep that power using `/etc/sudoers`. `sudo -l` prints what your identity may run, the first command to run on an unfamiliar box. Anything that lets a user influence what sudo executes (a writable script in a rule, or an editor that spawns a shell) becomes root. `sudoers` files must be `0440` and root-owned.

### macOS

| Concept | Where to look | Notes |
| --- | --- | --- |
| Users/groups | System Settings → Users & Groups, `dscl` | Admin vs standard |
| Permissions | POSIX + ACLs, `ls -le` | TCC privacy permissions are separate |
| Processes | Activity Monitor, `ps` | LaunchAgents/LaunchDaemons for persistence |
| Logs | Console app, `log show` | Unified logging |
| Security | Keychain, FileVault, Gatekeeper, SIP | Hardware-backed Secure Enclave on Apple Silicon |

```bash
sw_vers
log show --last 1h --predicate 'eventMessage contains "sudo"'
ls -la ~/Library/LaunchAgents
```

**Differences from Linux.** macOS is Darwin: the XNU kernel (Mach plus BSD). Commands behave like FreeBSD, not GNU (GNU's Not Unix). There is no `/proc`; use `ps`, `lsof`, and `log`. `dscl` is the account source of truth, not `/etc/passwd`.

**launchd** replaces `init`, `cron`, and `inetd`. Where a job's plist lives decides what it can do:

| Location | Type | Runs as | Session |
| --- | --- | --- | --- |
| `/Library/LaunchDaemons` | Daemon | root (or `UserName`) | Before login, no GUI |
| `/Library/LaunchAgents` | Agent | Logged-in user | User session, GUI access |
| `~/Library/LaunchAgents` | Agent | That user | User session, no root needed |

A user LaunchAgent is the classic user-level persistence: no admin password, survives reboot, runs inside the session. Check `launchctl list`, and also System Settings → General → Login Items.

**Privacy and integrity controls.** **TCC** gates camera, microphone, screen recording, Full Disk Access, and Accessibility. It is separate from POSIX permissions, so running as your user does not grant access to Documents. **Accessibility** grants let an app send keystrokes, which is effective control of the session. **SIP** restricts even root from `/System`, `/usr` (except `/usr/local`), and unsigned kernel extensions, so "we got root" is a smaller win than on Linux. **Gatekeeper** checks signatures and notarization on first launch. A signature proves who built the app; notarization adds an automated malware scan. Neither proves the app is safe.

**Secure Enclave.** Apple Silicon (and T2 (Apple T2 security chip)) Macs hold the FileVault wrapping keys in hardware, so an SSD read elsewhere yields ciphertext. When the machine is running and unlocked, the lock screen is the protection.

```bash
csrutil status                                   # SIP enabled?
spctl --status                                   # Gatekeeper assessments on?
fdesetup status                                  # FileVault on?
systemextensionsctl list                         # third-party system extensions
launchctl list | grep -v com.apple               # non-Apple jobs
ls -la /Library/LaunchDaemons /Library/LaunchAgents
dscl . -read /Groups/admin GroupMembership       # who is an admin
```

**Study goal:** for any task ("find what is listening on port 443", "who logged in recently", "make a script run at boot"), know the Windows, Linux, and macOS answer.
---

<a id="installation-and-configuration"></a>

## 2. Installation and configuration

Install each OS at least once in a VM. The install is where you make the decisions everything later depends on.

### Partitioning and disk layout

Modern PCs use **GPT** rather than the old MBR (Master Boot Record): over 2 TB per disk, up to 128 partitions by default, and a backup copy of the table at the end of the disk. A typical UEFI layout is an **ESP** (100-512 MB, FAT32, holding bootloaders and shared by every OS), a 16 MB Microsoft Reserved partition, a 60+ GB NTFS Windows volume, a recovery partition, a Linux root of 20+ GB, an optional separate `/home`, and swap. A separate `/home` lets you reinstall without touching data and apply different mount options.

**Encryption** protects data at rest. **LUKS** encrypts a Linux block device with dm-crypt: a LUKS2 (Linux Unified Key Setup, version 2) header holds keyslots, your passphrase unlocks a master key, and that key decrypts the volume. Back up the header (`cryptsetup luksHeaderBackup`) - if it is destroyed, the data is unrecoverable even with the passphrase. **BitLocker** encrypts Windows volumes with AES-XTS and a key protector that can be TPM-only (transparent unlock), TPM+PIN (pre-boot secret), or a recovery password; save the recovery key before changing firmware or moving a disk. **FileVault** wraps the macOS volume key with the Secure Enclave and a user password. All three protect a powered-off machine and do nothing against malware running as your user.

### UEFI versus BIOS, and Secure Boot

**Legacy BIOS** reads the first 512 bytes of the disk and executes whatever is there, with no concept of signatures. **UEFI** is a small operating system that understands GPT, FAT32, network boot, and signature verification, and stores boot entries in NVRAM. **Secure Boot** verifies each boot component against a database before running it. The keys are **PK** (platform key, the root of trust), **KEK** (key exchange keys), **db** (allowed signatures), and **dbx** (revoked signatures). Firmware verifies the bootloader against `db`, the bootloader verifies the kernel, and so on. To boot a self-signed kernel or driver you either enroll your own key (`mokutil` on many distributions) or disable Secure Boot, and disabling it removes the boot-chain guarantee for every OS on the machine. Secure Boot stops bootkits and evil-maid attacks; it does not check your applications.

### Time synchronization

NTP looks like housekeeping and is load-bearing. **Log correlation** depends on comparable timestamps, and hosts that drift by minutes produce timelines that are quietly wrong. **Kerberos** (a ticket-based login protocol for Windows domains, explained in [05](./05-security-foundations-part-1-principles-and-identity.md)) rejects tickets whose clock skew exceeds policy (5 minutes by default), so a wrong clock is a login outage. **TLS** certificates have validity windows, so a clock set to 2019 makes everything look expired. And in **forensics**, file timestamps are evidence - an attacker who can set the clock can make events appear out of order. Check with `w32tm /query /status`, `timedatectl`, or `sntp -sS time.apple.com`.

### Writing a build baseline

A **baseline** records the exact state you built so you can reproduce it and later tell what changed. One page is enough:

```text
Host: lab-win01          Built: 2026-03-14
OS: Windows 11 Pro 25H2, build 26200.xxxx
Disk: 80 GB, GPT, BitLocker on (recovery key stored: <location>)
Accounts: Administrator (disabled), labadmin (admin), analyst (standard)
Network: NAT 10.0.2.15, host-only 192.168.56.20
Tools: Sysmon 15.x (config: sysmon-lab.xml), Firefox, 7-Zip
Snapshot: "baseline-clean"
```

That note becomes the input to hardening in [07](./07-defensive-security-part-1-detection-and-hardening.md), the reference for "known good" during incident response, and the difference list when something breaks.

---

<a id="versions-and-differences"></a>

## 3. Different versions and differences

You do not need to memorize release history. You do need to know:

- which versions are **still supported** (unsupported OS = unpatchable risk),
- which build you are testing against (write it in every report),
- feature differences that change security behavior, e.g. SMBv1 defaults, TLS versions, PowerShell versions, kernel features.

Support windows are where people get it wrong. a Windows client feature release gets 24 months of servicing on Home and Pro, and 36 months on Enterprise and Education; Windows Server gets five years mainstream plus five extended, Linux distributions range from 9 months to 5 years depending on release model, and macOS gets about three years of security updates. An out-of-support machine will never receive a fix for the next vulnerability, so the only remediation is replacement.

Version differences also change what you can test. SMBv1 disabled by default changes which exploits work. PowerShell 5.1 versus 7 changes logging. A kernel with KASLR (Kernel Address Space Layout Randomization) and SMEP (Supervisor Mode Execution Prevention) changes which privilege escalation techniques succeed. Recording `uname -a`, `sw_vers`, or `winver` in every lab note costs ten seconds and prevents a class of "it worked yesterday" confusion.

---

<a id="navigation"></a>

## 4. Navigating using GUI and CLI

The GUI teaches you *what* the system thinks is happening; the CLI scales it. A GUI shows one object at a time; a pipeline shows ten thousand.

| Task | Linux | Windows (PowerShell) |
| --- | --- | --- |
| List files | `ls -la` | `Get-ChildItem -Force` |
| Change directory | `cd` | `Set-Location` / `cd` |
| Copy/move | `cp`, `mv` | `Copy-Item`, `Move-Item` |
| Search text | `grep -R "x" .` | `Select-String -Path *.log -Pattern x` |
| Find files | `find / -name "*.conf"` | `Get-ChildItem -Recurse -Filter *.conf` |
| Edit text | `nano`, `vim` | `notepad`, `code` |
| Environment | `env` | `Get-ChildItem Env:` |

PowerShell tip: aliases (`ls`, `cat`, `cd`) exist, but learn the real cmdlet names - they matter in scripts, and an alias that behaves differently in `cmd.exe` and PowerShell is a common source of confusion. The habit worth building is **piping to a filter instead of scrolling**: `Get-ChildItem -Recurse | Where-Object Length -gt 100MB` and `find / -size +100M 2>/dev/null` answer the same question on two platforms.

---

<a id="permissions"></a>

## 5. Understand permissions

Permissions answer one question: **can this identity perform this operation on this object, and who granted it?** Every model below is a variation on that sentence.

### Linux: the octal math

Linux stores nine permission bits: read (4), write (2), and execute (1) for owner, group, and everyone else. Add the bits in each triple to get a digit from 0 to 7; three digits make an octal mode.

```text
-rwxr-xr--  1 alice devs  4096 file.sh
 │└┬┘└┬┘└┬┘
 │ │  │  └── other: r--  = 4
 │ │  └───── group: r-x  = 4+1 = 5
 │ └──────── owner: rwx  = 4+2+1 = 7
 └────────── file type: - file, d directory, l symlink
```

So `-rwxr-xr--` is **754**. Work the conversion both ways until it is automatic: `644` is `rw-`/`r--`/`r--`, the standard file mode; `755` is `rwx`/`r-x`/`r-x`, the standard directory and script mode; `600` is owner-only, correct for private keys; `777` is almost always a mistake. Symbolic form is easier for single changes: `chmod g+w,o-rwx file` adds group write and removes all other access, while `chmod u+x script.sh` adds owner execute.

### umask

A **umask** is a mask of bits to remove from the default mode. Files start at `666` (no execute by default), directories at `777`, and the kernel clears the bits in the mask:

```text
umask 022  →  files 666 & ~022 = 644   directories 777 & ~022 = 755
umask 077  →  files 666 & ~077 = 600   directories 777 & ~077 = 700
umask 027  →  files 666 & ~027 = 640   directories 777 & ~027 = 750
```

`umask` prints the current value; most systems set it in `/etc/profile` or `~/.bashrc`. `077` is the right default on a machine that handles credentials, because it makes every new file private without anyone remembering to run `chmod`.

### Directories: `r` and `x` are different

On a file, `r` reads and `x` executes. On a directory, `r` lets you **list** names, `x` lets you **traverse** - `cd` in and access entries whose names you already know - and `w` lets you create, delete, and rename entries. So `711` lets anyone who guesses a filename use it but hides the list, while `644` lets you list names and nothing else: every `cat` inside fails with "Permission denied". Deletion depends on the directory's write permission, not the file's. If `/tmp` were `777` without the sticky bit, any user could delete any other user's file, because deleting is an operation on the directory entry.

### Special bits: SUID, SGID, sticky

Three bits sit above the normal nine, written as a fourth octal digit.

**SUID (4)** on an executable makes the process run with the **file owner's** effective UID. `chmod u+s` turns `-rwxr-xr-x` into `-rwsr-xr-x`. This is how `passwd` lets a normal user update `/etc/shadow` and how `sudo` gets root. The exploit is concrete: if an administrator leaves a copy of `find` owned by root with SUID set, a normal user runs

```bash
find / -perm -4000 -type f 2>/dev/null    # enumerate SUID binaries
find . -exec /bin/sh -p \;                # if find itself is SUID root
```

and gets a root shell, because `/bin/sh -p` preserves the effective UID instead of dropping it. Any SUID binary that can run a command, write a file, or load a library becomes root. Enumerate SUID binaries, compare against a known list, and remove anything unexplained. Note that SUID on a shell script is ignored by the Linux kernel - the bit is set, but the interpreter runs as the invoking user, which is why scripts use `sudo` rules instead.

**SGID (2)** on a file runs the process with the file's group. On a directory it makes new files inherit the directory's group and new subdirectories inherit the bit, which is how shared team directories stay accessible (`chmod 2775 shared/`).

**Sticky (1)** on a directory means only the file's owner, the directory's owner, or root can delete or rename an entry. `/tmp` is `drwxrwxrwt` for exactly this reason: everyone can create files, nobody can delete yours.

### Windows: ACL ordering and effective access

Every Windows object has a security descriptor with a **DACL** of **ACEs**, each granting or denying rights (`Read`, `Write`, `Execute`, `Delete`, `ChangePermissions`, `TakeOwnership`, `FullControl`) to a SID. Evaluation order is explicit deny, explicit allow, inherited deny, inherited allow; the first matching ACE for a requested right decides it. Walk through a real `icacls` output:

```text
C:\Shared\payroll.txt CONTOSO\alice:(R)
                      BUILTIN\Administrators:(I)(F)
                      BUILTIN\Users:(I)(RX)
                      CONTOSO\bob:(DENY)(W)
```

Alice has explicit read. Administrators have inherited full control and can rewrite the ACL, so their effective access is total. `Users` can read and execute. Bob is denied write, and that deny is evaluated before the `Users` allow, so Bob is read-only. Effective access is the union of every group you belong to, minus every matching deny, which is why a deny on a parent folder or a broad group silently cancels a grant. `icacls` shows the ACL, not the answer; use the Effective Access tab or Sysinternals `AccessChk` for the answer. And `SeBackupPrivilege`/`SeRestorePrivilege` bypass the check entirely for administrators - a DACL is not a wall against a token holding them.

### Why root and SYSTEM bypass the checks

Linux root holds `CAP_DAC_OVERRIDE` and `CAP_DAC_READ_SEARCH`, and the kernel consults those capabilities before the mode bits, so root reads and writes anything. Two limits remain: root still needs one execute bit set to run a file, and a read-only mount or SELinux/AppArmor can still refuse. Windows has no single root bit but grants `SeTakeOwnershipPrivilege` and `SeRestorePrivilege` to SYSTEM and Administrators, who can take ownership of any object and rewrite its DACL. That is the recovery path, not a bug, but it means "protected by NTFS permissions" is only true against non-administrators.

This is why **mandatory access control** exists as a second layer: SELinux labels, AppArmor profiles, Windows integrity levels, and macOS SIP all restrict even a fully privileged account. When you read that an attacker "got root" or "got SYSTEM", the next question is which of those layers is still standing.

### macOS permissions

macOS uses POSIX permissions (the same octal math) plus NFSv4-style ACLs, which `ls -le` displays and `chmod -N` clears. On top sit **TCC** for privacy-sensitive resources and **SIP** for system integrity. A file can be readable under POSIX and still unreadable because TCC has not granted the app access - three layers, three different failure messages.

**Universal question:** "Can this identity read/write/execute this object, and who granted it?" On Linux the answer is mode bits plus capabilities. On Windows it is the token, the DACL, and the integrity level. On macOS it is POSIX plus ACLs plus TCC plus SIP.

---

<a id="installing-software"></a>

## 6. Installing software and applications

Every install is a trust decision: you hand code your privileges and your data.

- Prefer signed packages from official repositories (Linux), Microsoft Store or a vendor MSI (Windows), App Store or a signed and notarized `.pkg` (macOS).
- Verify checksums and signatures for downloads. A checksum on the same page proves only that the transfer was intact; a signature from a key you already trust proves origin.
- Pin versions in your lab and record where each tool came from, so a later "why is this here" question has an answer.
- Uninstall or revert to a snapshot after a lab. Leftover tools become invisible attack surface: an old vulnerable web server is harmless until that VM joins a network.

The mechanism explains the failure modes. A Linux repository signs an index of package hashes, and your package manager verifies the index, then each package against it. Windows uses Authenticode signatures checked against a trusted root. macOS uses code signatures plus notarization. In all three cases the signature answers "who produced this and has it been modified", not "is it safe" - supply chain attacks compromise the signer, not the cryptography.

---

<a id="crud-and-troubleshooting"></a>

## 7. CRUD files and troubleshooting from the shell

```bash
# Create, read, update, delete
touch note.txt
cat note.txt
echo " finding" >> note.txt
rm note.txt

# Safer variants
cp -i source dest
mv -i source dest
rm -i file
```

The `-i` variants prompt before overwriting or deleting, which matters because `rm` has no trash can and `mv` silently replaces the destination. Windows equivalents are `New-Item`, `Get-Content`, `Add-Content`, `Remove-Item`, and `Copy-Item`, with `-WhatIf` as the dry run.

Troubleshooting sequence on any OS: **identify → theory → test → fix → verify → document** (from [01](./01-fundamental-it-skills.md)). The shell makes each step repeatable. The OS-specific part is where you look: `dmesg` and `journalctl -xe` on Linux, the System channel on Windows, `log show` on macOS. In every case read the first error, not the last - later errors are usually consequences.

---

<a id="common-commands"></a>

## 8. Common commands

These appear again in [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md) and [07](./07-defensive-security-part-3-incident-response-and-intel.md), so learn them here once. For each, know what it asks the system, not just what it prints.

| Command | What it actually queries | Example |
| --- | --- | --- |
| `ipconfig` / `ip a` | The kernel's interface table: addresses, masks, MACs, link state | `ipconfig /all` |
| `ping` | Sends ICMP echo and times the reply; proves reachability, not that a service works | `ping -c 4 8.8.8.8` |
| `tracert` / `traceroute` | Increments TTL and reads the expiry replies to map each hop | `tracert example.com` |
| `nslookup` / `dig` | Queries a DNS resolver and prints answer, authority, and additional sections | `dig A example.com` |
| `netstat` / `ss` | Reads the kernel socket table: listeners, established connections, owning process | `ss -tulpn` |
| `arp` | The neighbor cache mapping IPs to MACs on the local segment | `arp -a` |
| `route` | The kernel routing table: destination, gateway, interface, metric | `route -n` |
| `curl` | Makes an HTTP request and prints the response; `-I` fetches headers only | `curl -I https://example.com` |
| `tcpdump` | Copies frames from an interface into user space | `sudo tcpdump -i eth0 -c 10` |
| `nmap` | Probes ports and interprets replies to infer state and service | `nmap -sV 192.168.56.10` |
| `iptables` / `nft` | Lists the netfilter rules the kernel applies to packets | `sudo iptables -L -n -v` |
| `grep` / `Select-String` | Matches a pattern line by line in a stream or file set | `grep -i error /var/log/syslog` |

How to read the ones people misread: in `ss -tulpn` the flags mean TCP, UDP, listening, process, numeric, and a listener on `0.0.0.0` accepts from any interface while `127.0.0.1` accepts only locally - often the whole finding. In `nmap`, "open" means a SYN-ACK came back and "filtered" means no reply or an ICMP prohibition, so absence of a reply is not proof of absence. The default route (`0.0.0.0`) is where everything unmatched goes, and the metric decides between two. `tcpdump -n` skips DNS lookups so you see addresses, and `-w file.pcap` writes the capture for a GUI tool later; capturing without `-w` loses packets under load. A duplicate MAC for two IPs in `arp -a` is a classic ARP spoofing symptom.

---

<a id="virtualization"></a>

## 9. Basics of virtualization

A **virtual machine** is a complete computer implemented in software: virtual CPU, RAM, disk, network card, and firmware. The program that creates and runs VMs is the **hypervisor**, also called the **virtual machine monitor (VMM)**.

```mermaid
flowchart TB
    HW[Physical hardware] --> HV[Hypervisor / VMM]
    HV --> H[HostOS - Type 2 only]
    HV --> G1[GuestOS: Kali]
    HV --> G2[GuestOS: Ubuntu target]
    HV --> G3[GuestOS: Windows eval]
```

| Term | Meaning |
| --- | --- |
| VM | Virtual machine: emulated computer running an OS |
| HostOS | OS running on the physical machine (Type 2 virtualization) |
| GuestOS | OS running inside the VM |
| Hypervisor / VMM | Software that creates and runs VMs |
| Type 1 | Bare metal: VMware ESXi, Proxmox VE, Hyper-V |
| Type 2 | Hosted: VirtualBox, VMware Workstation, UTM |

### How hardware-assisted virtualization works

Without hardware support a hypervisor had to **trap and emulate**: run the guest at reduced privilege and intercept every sensitive instruction in software, which was slow and incomplete. Intel VT-x and AMD-V added an execution mode below ring 0, often called **ring -1**. The hypervisor runs in **VMX root mode**; guests run in **VMX non-root mode** with their own rings 0-3 intact. The guest kernel still believes it is in ring 0, but a configured set of events causes a **VM exit** to the hypervisor, which emulates the operation and resumes the guest. Exits happen on operations the guest must not perform directly: writing certain control registers, executing `HLT`, accessing I/O ports, and interrupts or page faults the hypervisor wants to see.

Two accelerators make it practical. **Extended Page Tables (EPT)** on Intel and **Nested Page Tables (NPT)** on AMD translate guest-virtual to guest-physical to host-physical in hardware instead of through shadow page tables. **VT-d / AMD-Vi** (an IOMMU (Input-Output Memory Management Unit)) remaps DMA so devices can be assigned to a guest safely. The security consequence: the hypervisor is now part of the trusted computing base, and a hypervisor escape is worse than a guest compromise because it crosses the boundary that was supposed to contain the guest.

### Type 1 versus Type 2

| | Type 1 (bare metal) | Type 2 (hosted) |
| --- | --- | --- |
| Runs on | Hardware directly | A process on a host OS |
| Drivers | Hypervisor's own | Host OS drivers |
| Overhead | Lower, predictable | Higher, especially I/O |
| Management | Remote console, API, cluster | Desktop window |
| Typical use | Servers, VDI, production | Laptops, learning, testing |
| Attack surface | Hypervisor + firmware | Hypervisor + host OS + apps |

The trade-off is not just performance. In a Type 2 setup the host OS sits between guest and hardware, so an escape lands in a full desktop with your browser, SSH keys, and files. In a Type 1 setup an escape lands in a minimal hypervisor - a smaller target, but still a total compromise of every VM on it. Neither is safe by default; isolation is something you configure and verify.

### What a snapshot actually captures

A **snapshot** records the VM's disk state at a moment, and optionally memory and device configuration. The mechanism is usually copy-on-write: after the snapshot, writes go to a delta file and the original disk stays untouched.

It captures the virtual disk contents, optionally RAM (including running processes and decrypted keys), and the virtual hardware configuration. It does **not** capture packets already sent or state on other machines - an account created in a domain controller from inside the VM persists after you revert - files written to shared folders or the clipboard, the state of passed-through devices, time (a reverted VM's clock may be behind, breaking Kerberos until NTP catches up), or the snapshot chain itself if the disk fails. A snapshot on the same disk is not a backup. For malware analysis the memory snapshot is the interesting one: it holds the sample unpacked, which is often the only place the real payload exists.

### Virtual networking modes

This is where lab mistakes cause real damage.

| Mode | Guest address (typical) | Internet | LAN | LAN can reach guest |
| --- | --- | --- | --- | --- |
| NAT | `10.0.2.15`, gateway `10.0.2.2` | Via host | Through host only | No, unless port-forwarded |
| Bridged | `192.168.1.57` from your router | Yes | Yes, as a peer | Yes |
| Host-only | `192.168.56.10`, host `192.168.56.1` | No | No | Host only |
| Internal | Whatever you assign, e.g. `10.10.10.0/24` | No | No | Other guests only |

**NAT** hides the guest well. It sends from `10.0.2.15`, the hypervisor rewrites the source to your host's address and tracks the mapping, so replies return to the host and are forwarded in. On the LAN the traffic appears to come from your laptop, and nothing can initiate a connection to the guest unless you configure port forwarding. That is why NAT is the right default for a lab that needs updates but should not be attackable.

**Bridged** makes the guest a full participant: it gets a DHCP lease from your router, appears in the client list, receives ARP and broadcast traffic, and can be reached by any device. A bridged malware VM can attack your real network. **Host-only** creates a private virtual network between host and guests with no route out - the standard choice for an attacker/target pair, which is why the common layout uses two adapters: NAT for updates, host-only for attack traffic. **Internal** connects guests to each other with no host interface at all, right for detonating malware, but then the guest has no internet unless you add a second adapter.

Also check **promiscuous mode** (whether a guest can sniff traffic not addressed to it) and **MAC spoofing**; both change what an exercise can see, and both are disabled by default on some platforms.

**Why it matters:** snapshots let you revert a compromised machine in seconds; isolated networks keep lab traffic off your real LAN; multiple guests let you model attacker/victim/server scenarios.

---

<a id="virtualization-technologies"></a>

## 10. Common virtualization technologies

| Technology | Type | Best for |
| --- | --- | --- |
| VirtualBox | Type 2, free | Beginning lab, quick snapshots |
| VMware Workstation | Type 2, paid (Player free) | Better networking/performance |
| VMware ESXi | Type 1, free edition (single host, no vCenter management, no vMotion/HA; unsupported) | Homelab server, realistic enterprise |
| Proxmox VE | Type 1, free, Debian-based | Homelab with containers + VMs, clustering |
| Hyper-V | Type 1, built into Windows Pro | Windows-centric environments |
| UTM / Parallels | Type 2 | macOS hosts, Apple Silicon |

Hyper-V confuses people: it is a Type 1 hypervisor that ships with Windows and runs the host OS itself as a privileged guest (the "root partition"). Enabling it changes how other virtualization software behaves and enables virtualization-based security features such as Credential Guard and memory integrity.

### Containers are not small VMs

A **container** packages an application with its dependencies and runs it on the host kernel. There is no guest kernel, no virtual hardware, and no boot. Isolation comes from **namespaces** (separate views of PIDs, mounts, network, hostname, IPC (Inter-Process Communication), user IDs), **cgroups** (CPU, memory, and I/O limits that stop one container starving the host), and **capabilities, seccomp, and LSM (Linux Security Module) profiles** that restrict syscalls.

| | VM | Container |
| --- | --- | --- |
| Kernel | Its own | Shared with host |
| Boot time | Seconds to minutes | Milliseconds |
| Memory overhead | Full OS | Application only |
| Isolation | Hardware-enforced | Kernel-enforced configuration |
| Best for | Untrusted code, different OSes | Packaging, density, CI |

The security difference is the kernel. A container escape is a kernel vulnerability or a misconfiguration - a privileged container, a mounted Docker socket, a host path bind-mounted in, or `--cap-add SYS_ADMIN` - and once out, the attacker is on the host with whatever privileges the container had. That is why untrusted code (malware, hostile build jobs) belongs in a VM, and why "we use containers, so it is isolated" is a claim to test rather than accept.

See [Appendix A](./appendix-a-lab-setup.md) for a concrete build, including the [network mode](./appendix-a-lab-setup.md) choices.

---

## Hands-on labs

### Lab 2.1 - Three-VM lab

1. Install VirtualBox or Proxmox.
2. Create:
   - **Kali Linux** (attacker), 4 GB RAM, 50 GB disk.
   - **Ubuntu Server** (target), 2 GB RAM, 25 GB disk.
   - **Windows evaluation** (enterprise target), 4 GB RAM, 80 GB disk (Windows 11 requires at least 64 GB).
3. For each: enable NAT for internet, add a host-only/inner network for lab traffic.
4. Take a clean snapshot named `baseline`.

**Deliverable:** table of VM name, IP, OS version, network mode, snapshot name.

**What good looks like:** every VM has two adapters with clearly different addresses (`10.0.2.x` for NAT, `192.168.56.x` for host-only), the table matches what `ip a` and `ipconfig` report, and the snapshot exists before any tool is installed. If you cannot say which adapter carries your attack traffic, you are not ready to run one.

### Lab 2.2 - Permission experiment

On the Linux guest:

```bash
mkdir -p /tmp/lab && cd /tmp/lab
echo secret > secret.txt
chmod 600 secret.txt
sudo -u nobody cat secret.txt        # should fail
chmod 644 secret.txt
sudo -u nobody cat secret.txt        # should work
```

Then on Windows: create a folder, remove inheritance, deny a user, and verify with `whoami`.

**Deliverable:** explain why each result happened.

**What good looks like:** your explanation names the specific bits or ACEs involved ("other has no read bit, so the open fails with EACCES" rather than "permissions were wrong"), and on Windows you can predict the result before running the command.

### Lab 2.3 - Command relay

For each command in the table above, run the Linux and Windows variant (where it exists) and save the output. You will use this file as a personal cheat sheet.

**What good looks like:** each entry has the command, the output, and one line saying what the output proves and what it does not.

---

## Common mistakes

- Using bridged networking for malware labs - it exposes your real LAN.
- Forgetting snapshots, then spending hours rebuilding a VM.
- Running everything as root/Administrator; you lose the lesson of permissions.
- Mixing lab and personal browser profiles, credentials, or SSH keys.
- Assuming a VM is "safe by default" - check network mode, shared folders, and clipboard sharing.
- Treating a snapshot as a backup. It lives on the same disk and dies with it.
- Reading `icacls` output as a list of grants and forgetting that a deny earlier in the list overrides them.
- Assuming root or SYSTEM means unrestricted access, when SELinux, AppArmor, integrity levels, or SIP may still refuse.

---

## Checklist

**Operating Systems**

- [ ] Installation and Configuration
- [ ] Different Versions and Differences
- [ ] Navigating using GUI and CLI
- [ ] Understand Permissions
- [ ] Installing Software and Applications
- [ ] Performing CRUD on Files
- [ ] Troubleshooting
- [ ] Common Commands
- [ ] Windows
- [ ] Linux
- [ ] MacOS

**Basics of Virtualization**

- [ ] HostOS
- [ ] GuestOS
- [ ] Hypervisor
- [ ] VM

**Common Virtualization Technologies**

- [ ] VirtualBox
- [ ] VMWare
- [ ] esxi
- [ ] proxmox

**Troubleshooting tools (first pass; deep dive in [03](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md))**

- [ ] Packet Sniffers
- [ ] Port Scanners
- [ ] Protocol Analyzers
- [ ] Troubleshooting Tools

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [Linux man pages (man7.org)](https://man7.org/linux/man-pages/)
- [systemd manual pages](https://www.freedesktop.org/software/systemd/man/)
- [icacls command reference (Microsoft Learn)](https://learn.microsoft.com/windows-server/administration/windows-commands/icacls)
- [Apple Platform Security guide](https://support.apple.com/guide/security/welcome/web)
- [VirtualBox user manual](https://www.virtualbox.org/manual/)

---

---

**Previous:** [01 Fundamental IT Skills](./01-fundamental-it-skills.md) · **Next:** [03 - Networking Knowledge](./03-networking-knowledge.md)
