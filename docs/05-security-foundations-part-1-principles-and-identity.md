# 05 Security Foundations - Part 1 of 4: Principles and identity

[05 Security Foundations hub](./05-security-foundations.md) · **Part 1 of 4: Principles and identity** · [Part 2](./05-security-foundations-part-2-governance.md)

> Covers sections 1-5: CIA, authentication, MFA, zero trust, defense in depth.

## Learning outcomes

By the end of this part you should be able to:

- Define confidentiality, integrity, and availability with an example of each failure.
- Distinguish authentication from authorization and say where each is enforced.
- Compare authentication factor types and explain why FIDO2 resists phishing.
- Apply least privilege, defense in depth, and segmentation to a design.

---

<a id="cia-triad"></a>

## 1. Understand the CIA Triad

**Confidentiality, integrity, and availability** are the three properties a system can lose. They are not a slogan; they are the axes you use to justify a control.

| Property | Meaning | Failure example | Typical control |
| --- | --- | --- | --- |
| **Confidentiality** | Data visible only to authorized parties | Leaked customer database | Encryption, ACLs, MFA, DLP |
| **Integrity** | Data is accurate and unmodified | Tampered transaction, malicious update | Hashing, signatures, version control |
| **Availability** | Systems usable when needed | Ransomware, DDoS, bad deploy | Backups, redundancy, patching, rate limits |

**Confidentiality** fails when the wrong party reads data: an authorization bug, a stolen credential, a public bucket, a stolen disk. Note the limit of the usual control - encrypting a database protects the disk and the backup tape, but if the API returns any row to any caller, the data is plaintext at the only layer that matters.

**Integrity** fails when data changes without detection: an attacker editing a payroll batch, a malicious software update, silent corruption. Hashing detects change; a signature detects change *and* says who made it. Version control gives you the last good state, which is why it is an integrity control and not just a developer convenience.

**Availability** fails when the system is slow, full, or gone. Ransomware is the dramatic case; a bad deploy, a runaway query, and a full disk are the common ones. Availability controls often cost confidentiality: caching and redundancy copy data into more places.

### When two properties conflict

A hospital encrypts its records with a key held by one administrator, because "only one person should read patient data." The confidentiality reasoning is sound and the availability consequence is severe: if that administrator is in surgery or has left, clinicians cannot read records.

Reason in four steps:

1. **Name what you are optimizing.** Confidentiality of records at rest.
2. **Name what you are spending.** Availability, because one keyholder is one point of failure.
3. **Price the loss.** An hour of downtime in the emergency department outweighs the marginal gain over a two-custodian scheme.
4. **Find a control that decouples them.** Key material split between two custodians, an HSM with an audited break-glass account, envelope encryption that rotates without downtime.

The same analysis applies to logging. Full request bodies improve detection but store passwords and tokens. The resolution is redaction in the logging library, not abandoning the logs.

**Extensions you will hear:** **non-repudiation** (you cannot credibly deny an action), **authenticity** (data came from who it claims), **accountability** (actions map to a named identity). They are consequences of the three properties plus good identity, not a fourth pillar.

**Gotcha:** treating the triad as three independent boxes. Every real decision weights them, and the weights come from the business.

---

<a id="authentication-vs-authorization"></a>

## 2. Authentication vs Authorization

| Question | Term | Example |
| --- | --- | --- |
| Who are you? | **Authentication** | Password, MFA, certificate, biometric |
| What are you allowed to do? | **Authorization** | RBAC, ACL, ABAC, scopes |
| Prove it was you | **Non-repudiation** | Digital signature, audit log |

### The authentication flow

1. **Identification.** The user claims an identity: `alice@example.com`.
2. **Credential presentation.** The client sends a secret, a signature, or both.
3. **Verification.** The server compares against a stored **verifier** - never the password itself, but a salted, slow hash it recomputes. The comparison should be constant-time so latency does not leak how much matched.
4. **Session or token issuance.** On success the server issues something to present later.
5. **Authorization.** Every later request is checked separately. Authentication happens once; authorization happens every time.
6. **Termination.** Logout, expiry, revocation.

Step 3 proves *possession of a secret*, not *identity*. If the secret was phished, the proof is valid and the identity is wrong.

**The flow as messages:**

```mermaid
sequenceDiagram
    participant U as User
    participant C as Client
    participant S as Server
    U->>C: Identifies as alice@example.com
    C->>S: Credential (password, signature, or both)
    S->>S: Recompute hash from stored verifier, constant-time compare
    S-->>C: Session or token
    C->>S: Each later request, checked for authorization
```

### Session vs token vs certificate

| Mechanism | Where state lives | Revocation | Main failure mode |
| --- | --- | --- | --- |
| **Server-side session** | Random ID in a cookie, data in a store | Delete the record - immediate | Session fixation; missing `HttpOnly`/`Secure`/`SameSite` |
| **Bearer token** (JWT, OAuth) | Signed claims held by the client | Hard - short lifetime, refresh rotation, denylist | Long expiry; trusting a client-supplied `role`; `alg: none` bugs |
| **Client certificate** (mTLS) | Private key on device or HSM | CRL or OCSP, often unchecked | Key copied to disk; years-long validity |
| **Kerberos ticket** | Ticket-granting ticket cached on the host | Ticket lifetime; account disable | Ticket theft and replay |

A session is a *reference*: the server holds the truth. A token is a *claim*: the server trusts a signature instead of a lookup, which is why revocation is the hard part. A certificate is a *key pair*: the secret never crosses the wire, which is why it is strong and why losing the file loses the identity.

### Authorization at three layers

- **UI.** Hides the button. Cosmetic; `curl` ignores it.
- **API.** The real boundary. Every endpoint, method, and object must check the caller's permission.
- **Data.** Row-level security, per-tenant keys, ownership columns. The backstop for a handler that forgets.

Design rule: **deny by default at the API**, then add the specific allow.

### IDOR/BOLA and broken function-level authorization

IDOR and BOLA (one flaw, two names) are worked through in [06](./06-offensive-security-part-1-attacks-and-web.md): the handler checks authentication but not ownership, and the fix is an ownership predicate on the object query.

**Broken function-level authorization** is the same mistake one level up: the admin UI hides `POST /api/admin/users/42/role`, so nobody notices the route accepts a normal user's token. Test every privileged endpoint with a low-privilege token in CI, and make route groups deny-by-default.

**Gotchas:** a role stored in a token keeps working after the role is removed, until the token expires. And "the frontend only shows their own data" is a rendering choice, not a control.

Confusing identity with access is the common thread: a valid user is not automatically an authorized one. Attack patterns are in [06](./06-offensive-security-part-1-attacks-and-web.md).

### Kerberos, LDAP, SSO, RADIUS, local auth

**Local authentication** checks a credential against a file on the same machine - `/etc/shadow`, the Windows SAM. It works, it does not scale, and revocation means touching every host.

**LDAP** is a directory protocol, not an authentication protocol. A *bind* presents a distinguished name and password and the directory says yes or no; entries and groups then feed authorization. **LDAPS** or StartTLS wraps the bind so the password is not sent in clear.

**Kerberos** is ticket-based so the password never crosses the network. The client authenticates once to the **KDC** and gets a **ticket-granting ticket (TGT)**; to reach a service it presents the TGT and gets a **service ticket** for that service, which the service validates against the KDC's signature. Clock skew breaks it, and a stolen TGT or service ticket can be replayed - the reason credential dumping on Windows is so serious.

**RADIUS (Remote Authentication Dial-In User Service)** is AAA (Authentication, Authorization, and Accounting) for network access: 802.1X Wi-Fi, VPN, switch ports. It usually forwards the check to LDAP or Active Directory and returns attributes such as VLAN assignment. The shared secret between device and server is itself a credential.

**SSO** puts one **identity provider** in front of many applications using SAML (Security Assertion Markup Language) or OIDC. One place to enforce MFA, one place to revoke, one login to monitor. It also becomes the highest-value target, and a stolen session cookie after login bypasses the whole chain.

---

### OAuth 2.0 and OpenID Connect: delegated access and token theft

OAuth 2.0 lets an application act on a user's data without the user's password. The user approves **scopes** at the authorization server, the application receives an **authorization code**, and exchanges it for a short-lived **access token** and often a long-lived **refresh token**. OpenID Connect adds an **ID token** that states who the user is. OAuth alone answers "what may this app do?"; OIDC adds "who is this?".

Weak points:

- **Bearer tokens** work for whoever holds them. Nothing proves the presenter is the original client.
- **Refresh tokens** can outlive a password reset: many providers do not revoke them automatically, so a stolen one stays usable until someone revokes it.
- **Redirect URI** mismatches let an attacker receive the authorization code.
- **Consent phishing** tricks a user into granting broad scopes to a malicious app (see [01, section 4](./01-fundamental-it-skills.md)).

Controls: PKCE (Proof Key for Code Exchange) for every client, exact redirect URI matching, short access-token lifetimes, refresh-token rotation, sender-constrained tokens (DPoP or mTLS) where supported, restricted consent, and revocation at offboarding. Monitor token issuance for new grants to unknown applications.

---

<a id="mfa"></a>

## 3. MFA & 2FA

**2FA** = two factors. **MFA** = two or more.

| Factor | Example | Strength |
| --- | --- | --- |
| Something you know | Password, PIN | Weak alone (phishable, reusable) |
| Something you have | TOTP app, hardware key, smart card | Strong |
| Something you are | Fingerprint, face | Strong-ish; irrevocable if leaked |
| Somewhere you are | Geo/IP, network | Contextual signal |
| Something you do | Typing cadence, gesture | Behavioral |

A **factor** is a category, not a step. Password plus a security question is two prompts and one factor: both are knowledge, both are phishable, and "mother's maiden name" is often public. Password plus a second password is the same mistake. MFA needs two categories, which is why a hardware key (possession) plus a PIN (knowledge) counts and a password plus a hint does not.

### How TOTP works

TOTP (RFC 6238) is a shared secret plus a clock:

1. Enrollment generates a random secret (typically 160 bits, shown as Base32); the app stores it.
2. Both sides compute `counter = floor(unix_time / 30)`.
3. The code is `HMAC-SHA1(secret, counter)`, truncated to 6 digits.
4. The server recomputes and compares.

Clocks drift, so servers accept the previous, current, and next step - about 90 seconds. That tolerance is the attack surface: a code is valid more than once, so a real-time phishing proxy can ask for it, relay it, and log in inside the window. TOTP stops old codes and password-only attackers; it does not stop a relay.

### How FIDO2/WebAuthn resists phishing

1. **Registration.** The authenticator generates a key pair *for that site* (the relying party ID), keeps the private key, and gives the server the public key and a credential ID.
2. **Login.** The server sends a random **challenge**; the authenticator signs it together with the origin and flags.
3. **Verification.** The server checks the signature against the stored public key.

The origin is inside the signed data. A phishing site at `evil.example` can obtain a signature, but it is valid for `evil.example` and useless at `bank.example`. There is no code to relay, which is why this class is called phishing-resistant. Limits: it authenticates the login, not the session. Malware after login, or a help desk reset, bypasses it.

**The exchange as messages:**

```mermaid
sequenceDiagram
    participant U as User
    participant P as Lookalike site (evil.example)
    participant A as Authenticator
    participant R as Real site (bank.example)
    U->>P: Visits phishing page
    P->>A: Challenge relayed from the phishing page
    A-->>P: Signature bound to origin evil.example
    P->>R: Forwards signature
    Note over R: Rejects: origin does not match bank.example
```

### Push fatigue and SIM swapping

**Push fatigue** (MFA bombing) is repeated push prompts until the user taps approve to stop them. It works because the prompt says "approve" and not "new login from another country at 03:00." Mitigate with number matching, origin and location display, rate limits, and blocking after repeated denials.

**SIM swapping** is a carrier attack: the attacker convinces the mobile operator to port the victim's number to a SIM they control, then receives the SMS codes. SMS is a delivery channel, not a factor, and the carrier is outside your trust boundary.

### Recovery is the weak point

Every MFA deployment has an "I lost my phone" path, and it is usually weaker than the login it protects: a help desk reset after knowledge-based verification, an email reset landing in a mailbox protected by a password, recovery codes in a shared drive, or an IdP admin who can clear factors in one click. Design recovery with identity proofing at least as strong as enrollment, a delay before the reset applies, notification on the old channel, and an audit trail. Then test it - attackers read your help desk script too.

**Ordering:** hardware security keys (FIDO2/WebAuthn) > authenticator app (TOTP) > SMS > no MFA. SMS is vulnerable to SIM swapping and interception.

**Security questions are not MFA.** Neither is a second password.

---

<a id="zero-trust"></a>

## 4. Core concepts of zero trust

> "Never trust, always verify."

Zero trust is not a product. It is a design posture:

1. **Verify explicitly** - authenticate and authorize every request using identity, device, location, and context.
2. **Use least privilege** - just-in-time, just-enough access; no standing admin.
3. **Assume breach** - segment networks, encrypt everywhere, log everything, design for containment.

### Why perimeter trust fails

A contractor's laptop picks up an infostealer from a cracked tool. The malware lifts the saved session cookie and password. The attacker replays the cookie, reaches the VPN with a valid session, and is now "inside." SMB and RDP are reachable because the internal network assumed inside equals trusted. No alert fires: the credential is valid, the device is on the corporate range, the traffic looks like work.

The perimeter asked one question - *are you inside?* - and the attacker answered correctly. Zero trust asks on every request: *should this identity, on this device, in this context, perform this action on this resource, right now?*

### The architecture

```mermaid
flowchart LR
    S[Subject: user, device, workload] -->|1 request| PEP[Policy enforcement point]
    PEP -->|2 ask| PDP[Policy decision point]
    PDP -->|3 identity and groups| IDP[Identity provider]
    PDP -->|4 device posture| MDM[MDM / EDR]
    PDP -->|5 risk signals| SIG[Threat intel, location, behavior]
    PDP -->|6 allow, deny, or constrain| PEP
    PEP -->|7 scoped session| R[Resource]
```

- **Policy decision point (PDP)** evaluates rules and returns a decision. It needs current data.
- **Policy enforcement point (PEP)** sits in the path and applies it: a reverse proxy, gateway, service mesh sidecar, firewall, or host agent. A decision no PEP enforces is a document, not a control.
- **Identity provider** authenticates and supplies claims - group, role, tenant, authentication strength.
- **Device posture** answers whether the device is managed, encrypted, patched, and running a healthy EDR agent. An unmanaged laptop should get a different answer than a compliant one, for the same user.
- **Microsegmentation** replaces "inside the network" with per-workload rules: the payment service may reach its database on 5432 and nothing else.
- **Continuous evaluation** means the decision is not made once at login. A posture change, risky sign-in, or role change can revoke or downgrade a live session.

A policy reads like a sentence: *allow `role=finance` to reach `app=ledger` from a device that is managed, encrypted, and patched within 14 days, through a session that expires in one hour and cannot download files.* Each clause maps to a signal the PDP can query.

### What a realistic migration looks like

Nobody replaces a network in a quarter. A plausible three-year path: inventory identities and consolidate on one IdP with MFA for administrators; get visibility (IdP, EDR, DNS, and proxy logs in one place); protect one high-value app with an identity-aware proxy; segment the crown jewels (domain controllers, databases); add device posture for remote access; automate revocation for leavers and lost devices. Expect legacy protocols and flat-network assumptions; for the long tail, "isolate it and log it" is often the honest answer.

### What zero trust does not solve

- **Vulnerable code in an allowed app.** An authenticated user exploiting SQL injection is inside every policy you wrote.
- **An insider doing what their role permits.** Access control cannot tell a legitimate case from a sale. That needs data-level monitoring and purpose limitation.
- **Session theft after a valid login.** Policies constrain the session; they do not make a stolen cookie harmless.
- **Unpatched software, supply chain compromise, physical access.**
- **The need for detection.** Zero trust produces a lot of policy logs. Someone still has to read them.

---

<a id="defense-in-depth"></a>

## 5. Defense in depth, isolation, and segmentation

Layer controls so one failure is not a breach. Each layer assumes the layer above it already failed.

| Layer | Its job | When it fails |
| --- | --- | --- |
| Physical | Stop hands-on access, theft, console use | Attacker with a USB port or bootable disk |
| Segmentation | Limit where traffic can go | Flat network, lateral movement in minutes |
| Firewall / ACL | Permit only intended flows | Exposed service, reachable admin port |
| IDS/IPS | See and block known-bad traffic | No alert, no block, no record |
| Host hardening | Shrink the exploit surface | Default credentials, unpatched daemon |
| EDR | Catch behavior on the endpoint | Fileless activity, or the agent is disabled |
| Least privilege | Cap what a compromised account can do | One phished user becomes domain admin |
| MFA | Raise the cost of credential theft | Password reuse is enough |
| Encryption | Protect data when a boundary is crossed | Readable disks and backups |
| Backups | Restore when prevention fails | Pay the ransom or lose the data |
| Monitoring and response | Shorten dwell time | Breach discovered by a customer |

**Redundancy of failure modes** matters more than the count of controls. Two controls that fail for the same reason are one control. Backups on the same domain, with the same credentials, managed by the same admin as production are the same layer twice.

### Perimeter vs DMZ vs segmentation

- **Perimeter** - the outer boundary between your network and the internet.
- **DMZ** - an isolated segment for services that must be reachable from outside.
- **Segmentation** - internal boundaries between workloads, users, and management planes.

```text
Internet
   |
[ edge firewall ]   443 -> dmz-web, 25/587 -> dmz-mail, 443 -> dmz-vpn, deny all else
   |
   +-- DMZ 10.10.10.0/24
   |     web (443), mail (25/587), vpn gateway
   |     dmz -> internal: deny, except web -> app:8080
   |
[ internal firewall ]
   |
   +-- LAN 10.10.20.0/24        workstations
   +-- SERVER 10.10.30.0/24     app, database
   +-- MGMT 10.10.40.0/24       hypervisors, backup server, jump host
```

Read it as questions. Can the internet reach the database? No path. Can a compromised web server reach the database? Only to the app on 8080, not 5432. Can a workstation reach the hypervisor? No, management is reachable only from the jump host. Can ransomware on a laptop encrypt the backup server? Only if it shares credentials or network reach with the workstation segment - which is the mistake to design out. A common pattern in ransomware incidents is an intrusion on a workstation followed by access to the backup console, hypervisor, or domain controller on the same flat network.

### Isolation

Isolation separates things so compromise stays contained: VLANs, VMs, containers, sandboxes, browser isolation, separate admin accounts. The strength varies. A **VLAN** isolates broadcast and gives a policy point, but it is only as good as the router ACL. A **VM** isolates at the hypervisor boundary - a strong boundary, which is why malware analysis happens in one. A **container** shares the host kernel; a kernel exploit is a host compromise, so it is not a tenant boundary. **Tiered administration** isolates credentials: a domain admin account is never used to read email or browse.

### Fail-safe defaults and deny by default

**Fail-safe defaults** means that when a control fails, is misconfigured, or is missing, the outcome is deny. A default-allow firewall with a blocklist fails open the moment a rule is missed; default-deny fails closed.

```bash
# Add the allow rules first, then set the default policy.
# Setting DROP before the SSH rule disconnects you when run over SSH.
iptables -A INPUT -i lo -j ACCEPT
iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A INPUT -p tcp --dport 22 -j ACCEPT    # keep your admin session open
iptables -A INPUT -p tcp --dport 443 -j ACCEPT
iptables -P INPUT DROP
iptables -P FORWARD DROP
```

The allow rules come first, and the last two lines set the default policy to drop, so nothing new is reachable except what a rule allows. Loopback keeps local services working. The `ESTABLISHED,RELATED` rule lets return traffic for outbound connections back in - without it the host can send but never receive. The last rule opens one port. Order matters: the first match wins.

Cloud security groups are default-deny already, so the failure moves up a level: a rule allowing `0.0.0.0/0` on port 22 because someone was in a hurry. Deny-by-default is a property of the whole configuration, not the default setting.

---

### Threat modeling with STRIDE and LINDDUN

Threat modeling asks what can go wrong before the system is built or changed. Draw the data-flow diagram: processes, data stores, data flows, and **trust boundaries** (points where data moves from less trusted to more trusted). Then ask each threat category about each element.

| STRIDE | Violates | Example on a login flow |
| --- | --- | --- |
| Spoofing | Authentication | Stolen password used by someone else |
| Tampering | Integrity | Session cookie edited to change the user ID |
| Repudiation | Non-repudiation | User denies an action; no reliable log |
| Information disclosure | Confidentiality | Password hashes readable from the database |
| Denial of service | Availability | Login endpoint flooded, locking out users |
| Elevation of privilege | Authorization | Normal user reaches an admin route |

**LINDDUN (Privacy threat model: Linkability, Identifiability, Non-repudiation, Detectability, Disclosure, Unawareness, Non-compliance)** covers privacy threats when personal data flows matter: Linking, Identifying, Non-repudiation, Detecting, Data disclosure, Unawareness, Non-compliance. Use it alongside STRIDE when you handle personal data.

Practice: one diagram per trust boundary, a table of threats with a mitigation and an owner for each, and a review whenever the design changes. The output is a backlog of controls, not a document to file.
