# 05 - Security Foundations

[Previous: 04 Certifications & Practice](./04-certifications-and-deliberate-practice.md) · [Guide home](../README.md) · [Next: 06 Offensive Security](./06-offensive-security.md)

> Topic: **Security Skills and Knowledge** (foundation half)

This chapter gives you the vocabulary and mental models that every other chapter uses. If you only remember five things from the guide, make them: CIA, least privilege, defense in depth, risk, and logs.

---

## Why it matters

Tools change. Frameworks get renamed. The principles below have survived for decades because they describe how systems actually fail.

A control is only as good as your model of the failure it prevents. Someone who knows "MFA stops credential stuffing" deploys SMS codes and is surprised when a phisher relays them in real time. Someone who knows *why* FIDO2 works - the signature is bound to the site's origin - picks the control that survives the attack they actually face. The difference is mechanism, not vocabulary.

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

IDOR and BOLA (one flaw, two names) are worked through in [06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10): the handler checks authentication but not ownership, and the fix is an ownership predicate on the object query.

**Broken function-level authorization** is the same mistake one level up: the admin UI hides `POST /api/admin/users/42/role`, so nobody notices the route accepts a normal user's token. Test every privileged endpoint with a low-privilege token in CI, and make route groups deny-by-default.

**Gotchas:** a role stored in a token keeps working after the role is removed, until the token expires. And "the frontend only shows their own data" is a rendering choice, not a control.

Common failure patterns:

- Broken authentication: weak passwords, session fixation, credential stuffing ([06](./06-offensive-security-part-1-attacks-and-web.md#web-based-attacks-and-owasp10)).
- Broken authorization: IDOR/BOLA, missing function-level checks, mass assignment.
- Confusing identity with access: a valid user is not automatically an authorized one.

### Kerberos, LDAP, SSO, RADIUS, local auth

**Local authentication** checks a credential against a file on the same machine - `/etc/shadow`, the Windows SAM. It works, it does not scale, and revocation means touching every host.

**LDAP** is a directory protocol, not an authentication protocol. A *bind* presents a distinguished name and password and the directory says yes or no; entries and groups then feed authorization. **LDAPS** or StartTLS wraps the bind so the password is not sent in clear.

**Kerberos** is ticket-based so the password never crosses the network. The client authenticates once to the **KDC** and gets a **ticket-granting ticket (TGT)**; to reach a service it presents the TGT and gets a **service ticket** for that service, which the service validates against the KDC's signature. Clock skew breaks it, and a stolen TGT or service ticket can be replayed - the reason credential dumping on Windows is so serious.

**RADIUS** is AAA for network access: 802.1X Wi-Fi, VPN, switch ports. It usually forwards the check to LDAP or Active Directory and returns attributes such as VLAN assignment. The shared secret between device and server is itself a credential.

**SSO** puts one **identity provider** in front of many applications using SAML or OIDC. One place to enforce MFA, one place to revoke, one login to monitor. It also becomes the highest-value target, and a stolen session cookie after login bypasses the whole chain.

---

### OAuth 2.0 and OpenID Connect: delegated access and token theft

OAuth 2.0 lets an application act on a user's data without the user's password. The user approves **scopes** at the authorization server, the application receives an **authorization code**, and exchanges it for a short-lived **access token** and often a long-lived **refresh token**. OpenID Connect adds an **ID token** that states who the user is. OAuth alone answers "what may this app do?"; OIDC adds "who is this?".

Weak points:
- **Bearer tokens** work for whoever holds them. Nothing proves the presenter is the original client.
- **Refresh tokens** survive password resets unless revoked, so a stolen one is durable access.
- **Redirect URI** mismatches let an attacker receive the authorization code.
- **Consent phishing** tricks a user into granting broad scopes to a malicious app (see [01, section 4](./01-fundamental-it-skills.md#4-productivity-suites)).

Controls: PKCE for every client, exact redirect URI matching, short access-token lifetimes, refresh-token rotation, sender-constrained tokens (DPoP or mTLS) where supported, restricted consent, and revocation at offboarding. Monitor token issuance for new grants to unknown applications.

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

**LINDDUN** covers privacy threats when personal data flows matter: Linking, Identifying, Non-repudiation, Detecting, Data disclosure, Unawareness, Non-compliance. Use it alongside STRIDE when you handle personal data.

Practice: one diagram per trust boundary, a table of threats with a mitigation and an owner for each, and a review whenever the design changes. The output is a backlog of controls, not a document to file.

---

<a id="risk-and-compliance"></a>

## 6. Risk, compliance, and auditors

**Risk = likelihood × impact.** More precisely: a threat exploits a vulnerability to cause harm to an asset.

| Term | Meaning |
| --- | --- |
| Asset | Anything with value: data, system, reputation |
| Threat | Potential cause of harm (actor, malware, storm) |
| Vulnerability | Weakness that a threat can exploit |
| Control / safeguard | Measure that reduces likelihood or impact |
| Residual risk | What remains after controls |

Each component gives a different lever: remove the asset, reduce the vulnerability (patch), reduce the opportunity (segmentation, MFA), or reduce the impact (backups, insurance). "Risk is high" without naming the component is not an analysis. Risk is also not an **issue**: an issue exists now, a risk is a possible future loss.

### Qualitative vs quantitative

**Qualitative** uses bands - High/Medium/Low in a 5x5 matrix. Fast, honest about being judgment, and useless for deciding whether to spend $10,000 or $1,000,000. **Quantitative** converts to money:

- **Asset value (AV)** - replacement, lost revenue, and response cost.
- **Exposure factor (EF)** - fraction of the asset lost in one incident.
- **Single loss expectancy (SLE)** = AV × EF.
- **Annualized rate of occurrence (ARO)** - expected incidents per year.
- **Annualized loss expectancy (ALE)** = SLE × ARO.

Worked example. A customer database is worth $200,000 including rebuild, lost sales, and response. A breach destroys about 40%:

```text
SLE = $200,000 × 0.40 = $80,000
ARO = 0.5   (once every two years)
ALE = $80,000 × 0.5  = $40,000 per year
```

A control costing $12,000 per year reduces the exposure factor to 0.10:

```text
SLE after control = $200,000 × 0.10 = $20,000
ALE after control = $20,000 × 0.5  = $10,000
Annual saving      = $40,000 - $10,000 = $30,000
Net benefit        = $30,000 - $12,000 = $18,000 per year
```

That is a defensible business case, and still an estimate: the ARO came from judgment, the EF from a workshop, and reputation damage is not on the invoice. **Gotcha:** multiplying two guesses produces a confident-looking number. Present the range.

### Risk appetite and tolerance

**Risk appetite** is how much risk the organization will take to pursue its goals - a board-level statement, expressed in categories and limits. **Risk tolerance** is acceptable variation around a specific metric: "patches within 14 days; up to 5% overdue before escalation." These are management's decisions, not the security team's preferences. The **risk owner** - who owns the asset and the budget - accepts the risk; security advises and records.

### Treatment options

| Option | What it means | Example |
| --- | --- | --- |
| **Mitigate** | Reduce likelihood or impact | MFA, patching, segmentation |
| **Transfer** | Move the financial consequence | Cyber insurance, contractual liability |
| **Avoid** | Stop the activity | Do not store card data; use a payment provider |
| **Accept** | Document it, with owner and review date | Legacy system isolated until retirement |

Transfer does not remove the risk, it moves the bill. Insurance will not restore your reputation. In practice there is a fifth option - **detect and respond** - for risks you cannot prevent but can catch quickly.

### The risk register

**Risk register example:**

| Risk | Likelihood | Impact | Control | Owner | Residual |
| --- | --- | --- | --- | --- | --- |
| Phished admin account | High | Critical | FIDO2 MFA, admin workstation, alerting | IT lead | Medium |
| Unpatched internet-facing server | Medium | High | 14-day patch SLA, scanning | Ops | Low |
| Backup fails silently | Medium | Critical | Restore test monthly, alerts | Infra | Medium |

Each row is an argument: likelihood and impact justify the control, and the residual column records what the control still does not fix. Two examples: MFA with FIDO2 removes the phishable secret but not help-desk social engineering; a monthly restore test leaves up to a month unverified.

A real register also carries an ID, date raised, treatment decision, review date, and evidence link. It is used, not filed: weekly operations review, quarterly board summary, auditor sampling, backlog prioritization. A risk with no owner has no treatment.

**Auditors** independently check whether controls exist and operate effectively. They sample evidence: policies, logs, tickets, configs, training records. They test the *claim*, not the technology - an access review with 40 names and no reviewer signature is a finding even if the access is fine. Compliance is not security: you can be compliant and breached, or secure and non-compliant. Never fabricate evidence; the finding is cheaper than the fraud.

---

### Third-party and vendor risk

Your risk includes what your suppliers hold and run for you. Inventory every vendor that touches data or identity, then classify each by the data and access it has. Ask for evidence and check its dates and scope: a SOC 2 Type II report covers the scope and period it names, not how you configured the product. Put these in the contract: breach-notification window, right to audit, subprocessor list, and data return or deletion at exit. Re-assess when the vendor changes its product or its own subprocessors.

---

<a id="backups-and-resiliency"></a>

## 7. Backups and resiliency

The **3-2-1 rule**: 3 copies, 2 different media, 1 offsite/offline. The modern form is **3-2-1-1-0**:

- **3** copies - the original plus two backups.
- **2** different media, so one failure mode does not take both.
- **1** copy offsite, so a fire or regional outage is survivable.
- **1** copy offline or immutable, so ransomware cannot encrypt or delete it.
- **0** errors - verified restores, not assumed ones.

A backup that has never been restored is a hypothesis.

### RPO and RTO

- **Recovery point objective (RPO)** - how much data you can lose, in time. It sets backup frequency.
- **Recovery time objective (RTO)** - how long the service can be down. It sets recovery architecture.

An order system has an RPO of 15 minutes and an RTO of 4 hours:

```text
Backups run hourly          -> worst-case loss 60 min  -> RPO violated
Full restore of 8 TB: 6 h   -> downtime 6 h            -> RTO violated
```

The fix is not "try harder." For the RPO, ship transaction logs or use continuous archiving so the loss window is under 15 minutes. For the RTO, restore at the volume level or keep a warm standby. RPO and RTO are requirements that drive design; they are not descriptions of what the current tool happens to do.

### Snapshot vs backup vs replication

| Mechanism | What it is | Survives | Does not survive |
| --- | --- | --- | --- |
| **Snapshot** | Pointer to blocks at a point in time, same storage | A bad change, a deleted file | Array loss, credential theft, ransomware with admin rights |
| **Backup** | Independent copy on separate media or account | Deletion, encryption, media loss | A compromised backup plane without immutability |
| **Replication** | Continuous copy to another location | Site outage, hardware failure | Deletion and encryption, which replicate in seconds |

Replication is an availability control, not an integrity control: if ransomware encrypts the primary, replication faithfully copies the ciphertext. A snapshot is a rollback convenience, usually on the same array, deleted with the same hypervisor credentials. **Replication is not a backup, and a snapshot is not a backup.**

### How ransomware attacks backups

1. **Reconnaissance.** Find the backup server, console, and credentials in scripts and config files.
2. **Credential access.** Dump credentials or find the service account with backup rights - often the same account used everywhere.
3. **Destroy recovery.** Delete volume shadow copies, wipe the backup catalog, encrypt the backup server, delete snapshots, target any repository that is not immutable.
4. **Encrypt production.** Only now does the demand arrive, because there is no restore path.
5. **Exfiltrate and threaten.** Leak the data if payment does not come.

Defenses follow the attack: **immutable or object-locked retention** so a delete request fails even for an administrator; a **separate identity plane** so backup admin is not domain admin; **MFA on the backup console**; an **offline copy** connected only during the backup window; **alerting on mass deletion** and job failures; **restore tests** that prove the copy is usable.

Also cover what the mnemonic misses: **encryption and access control** (a backup is a copy of everything sensitive), **retention and delete protection** (insider and accidental deletion), and a **documented recovery order** (which service first, and what it depends on).

Resiliency is broader than backup: redundancy, failover, rate limiting, graceful degradation, capacity headroom, and an incident plan. Test dependencies too - if the identity provider is down, can anyone log in? That is what a break-glass account is for.

---

<a id="teams"></a>

## 8. Blue / Red / Purple teams

| Team | Goal | Typical work |
| --- | --- | --- |
| **Blue** | Defend and detect | Monitoring, hardening, IR, forensics |
| **Red** | Emulate adversary | Pentesting, adversary simulation, exploitation |
| **Purple** | Improve both via feedback | Joint exercises, detection engineering, gap closure |

Also: **White team** (exercise control/refereeing), **Green team** (sometimes vulnerability management or cloud security).

### How the teams interact in an engagement

1. **Scope and rules of engagement.** The white team writes what is in scope, what is forbidden (production data, denial of service, social engineering of named staff), the emergency stop contact, and the legal authorization. Red work without written authorization is a crime, not a test.
2. **Threat-informed planning.** Red picks techniques from intelligence about the organization's sector, not a generic checklist.
3. **Execution.** Red attempts the techniques; blue works normally and is not told the playbook, or you are testing the answer key.
4. **Detection review.** Purple puts the red action log and the blue alert log on one timeline. For each technique: did it fire, when, what did the analyst see, what would have caught it earlier?
5. **Fix.** Detection rules, log sources, hardening tickets, runbook updates, each with an owner.

Purple teaming produces artifacts, not a scoreboard: a **detection backlog** (technique, current coverage, proposed rule, data source, owner), an **ATT&CK coverage delta**, **measured time-to-detect** per technique, **hardening tickets** for what no detection can fix, and **updated runbooks**.

The point of purple teaming is not "red wins"; it is "did blue detect it, how fast, and what did we change?"

---

<a id="frameworks"></a>

## 9. Understand frameworks

| Framework | What it models | Use it for |
| --- | --- | --- |
| **Cyber Kill Chain** (Lockheed Martin) | Recon → Weaponize → Deliver → Exploit → Install → C2 → Actions | Thinking about where to break the chain |
| **MITRE ATT&CK** | Tactics & techniques used by adversaries | Mapping detections and gaps |
| **Diamond Model** | Adversary, infrastructure, capability, victim | Threat intel analysis and pivoting |
| **Unified Kill Chain** | Combines kill chain + ATT&CK | More granular adversary tracking |

The **Cyber Kill Chain** is seven linear stages. Its value is the question "where can I break this?" - block delivery at the mail gateway, break installation with application control, break command-and-control with egress filtering. Its weakness is linearity: an attacker using stolen credentials and cloud APIs never weaponizes or delivers a file, so stages 2 and 3 are empty.

**ATT&CK** is a knowledge base, not a process. It organizes behavior into **tactics** (the goal) and **techniques** (the method), with sub-techniques, real procedures, detections, mitigations, and tracked groups and software. Enterprise ATT&CK has 15 tactics since v19 (April 2026), which split Defense Evasion into Stealth and Defense Impairment. The list runs from Reconnaissance and Resource Development through Initial Access, Execution, Persistence, Privilege Escalation, Stealth, Defense Impairment, Credential Access, Discovery, Lateral Movement, Collection, Command and Control, Exfiltration, and Impact. Check attack.mitre.org for the current version before citing numbers. Use it to ask coverage questions: "which tactics have zero detections?"

The **Diamond Model** has four vertices - adversary, capability, infrastructure, victim - plus confidence and metadata. Its value is pivoting: from a sample to the infrastructure it called home to the actor behind it.

The **Unified Kill Chain** keeps the progression but expands to 18 phases grouped into "in," "through," and "out," giving ATT&CK-level granularity without losing narrative order.

### Walking one technique: T1110 Brute Force

- **Tactic:** Credential Access - the goal is usable credentials.
- **Technique:** T1110 Brute Force, with sub-techniques `.001` Password Guessing, `.003` Password Spraying (one password across many accounts, under lockout thresholds), `.004` Credential Stuffing (breached pairs replayed at scale).
- **Procedure:** a low-and-slow spray against the VPN portal from rotating addresses, one attempt per account per hour.
- **Data sources:** IdP sign-in logs, VPN authentication logs, Windows 4625 (failed logon) and 4624 (successful logon).
- **Detection logic:** many failures across many accounts from few or rotating sources, then a success; or a success from a new ASN right after a failure burst. Per-account thresholds miss spraying - that is the point of the technique, so you need a per-source and per-tenant view.
- **Mitigation:** MFA, password blocklists, smart lockout, contextual sign-in rules.
- **Output:** a Sigma-style rule with a tuning period, covered in [07](./07-defensive-security-part-1-detection-and-hardening.md#detection-engineering).

That walk - tactic, technique, procedure, data source, logic, mitigation - is the whole skill. The IDs are shared vocabulary.

---

<a id="standards"></a>

## 10. Understand common standards

Four different things get called "a standard":

- A **standard** is a set of agreed requirements or specifications: ISO/IEC 27001, RFC 8446 (TLS 1.3), PCI DSS.
- A **framework** organizes work and communication: NIST CSF.
- A **control catalogue** is a list of controls to select from: ISO/IEC 27001 Annex A, NIST SP 800-53, CIS Controls.
- A **certification** is third-party attestation that an organization meets a standard, at a point in time, within a scope.

| Standard | Body | What it is |
| --- | --- | --- |
| **ISO/IEC 27001** | ISO | Requirements for an Information Security Management System (ISMS) |
| **ISO/IEC 27002** | ISO | Implementation guidance / control catalogue |
| **NIST CSF** | NIST | Framework: Govern, Identify, Protect, Detect, Respond, Recover (2.0) |
| **NIST RMF** | NIST | Risk Management Framework for systems (categorize → authorize) |
| **NIST SP 800-53** | NIST | Detailed control catalogue |
| **CIS Controls** | CIS | Prioritized, practical controls (v8) |
| **CIS Benchmarks** | CIS | Hardening settings per product |

Structure notes: **NIST CSF 2.0** added Govern to the five functions of 1.1 and is outcomes-based and technology-neutral. **NIST RMF** (SP 800-37 Rev. 2) has seven steps: Prepare, Categorize, Select, Implement, Assess, Authorize, Monitor. **CIS Controls v8** has 18 controls in implementation groups IG1, IG2, IG3, so a small organization can start at IG1. **CIS Benchmarks** are per-product configuration baselines - the "what setting" layer beneath the controls.

### How ISO/IEC 27001 certification actually works

27001 does not certify a product or a firewall. It certifies that you run a management system that identifies risk and treats it consistently.

1. **Define the scope** - business units, locations, systems. The certificate states it, and it is the first thing to read.
2. **Build the ISMS.** Clauses 4-10 cover context, leadership, planning, support, operation, performance evaluation, and improvement. In practice: a risk assessment method, a treatment plan, policies, roles, training, internal audit, management review.
3. **Select controls from Annex A.** ISO/IEC 27001:2022 Annex A has 93 controls in four themes - organizational, people, physical, technological. The **Statement of Applicability** lists every control, whether it applies, and why. Excluding a control is allowed; excluding it without a reason is a finding.
4. **Operate and collect evidence** - tickets, logs, access reviews, training records, incident reports. The audit tests whether the system runs, not whether documents exist.
5. **Stage 1 audit** - documentation and readiness: is the ISMS complete enough to audit?
6. **Stage 2 audit** - evidence that controls operate. Findings are major or minor nonconformities, which must be closed.
7. **Certification and surveillance** - a three-year cycle with surveillance audits, typically annual, and recertification at the end.

**Gotcha:** certification is a snapshot of a management system, not a guarantee against breach, and it does not mean the auditor tested your code. Read the scope statement and the Statement of Applicability before you trust the logo.

**Practical exercise:** take one control (e.g. "MFA for all privileged access") and map it to NIST CSF, CIS Controls v8, ISO 27001 Annex A, and a concrete technical implementation. That single exercise teaches more than memorizing acronyms.

---

<a id="metrics"></a>

## 11. Detection quality metrics

|  | Actual positive | Actual negative |
| --- | --- | --- |
| **Alert says positive** | True Positive (TP) | False Positive (FP) |
| **Alert says negative** | False Negative (FN) | True Negative (TN) |

- **Precision** = TP / (TP + FP) - "when the alert fires, how often is it real?"
- **Recall** = TP / (TP + FN) - "of all real incidents, how many did we catch?"
- High FP → alert fatigue; high FN → undetected breaches. Tuning is a balancing act.

### Worked example

A SOC gets 100 alerts in a day. Ten relate to real malicious activity; the detector catches 8 and misses 2. All 90 benign events alert.

```text
TP = 8    FP = 92    FN = 2
Precision = 8 / (8 + 92)  = 8 / 100 = 0.08  -> 8%
Recall    = 8 / (8 + 2)   = 8 / 10  = 0.80  -> 80%
```

Eighty percent recall sounds respectable. Eight percent precision means 92 of every 100 alerts waste an analyst's time - and an analyst who dismisses 92 alerts a day will eventually dismiss the ninth. That is alert fatigue, and it is a security failure, not a morale problem.

### The base-rate fallacy

The ratio above is optimistic. Take 100,000 authentication events, 10 of them malicious. The detector catches 99% of malicious events with a 1% false positive rate:

```text
TP = 10 × 0.99        ≈ 10
FP = 99,990 × 0.01    ≈ 1,000
Precision = 10 / 1,010 ≈ 1%
```

A detector that is "99% accurate" is wrong about 99% of the time it fires. False positives scale with the enormous benign population, so a small error rate produces a flood. This is why a rule that looks great in a lab is unusable in production, and why prevention is often worth more than another detection.

Responses: aggregate related alerts into one incident, add context before paging a human, tune on real traffic, measure precision per rule rather than globally. Track **MTTD** and **MTTR** separately - they measure speed, while precision and recall measure accuracy.

**Gotcha:** you can reach 100% precision by alerting on one known-bad hash. Your recall is then approximately zero. Metrics are read as a pair.

---

<a id="cryptography-basics"></a>

## 12. Basics of cryptography

Hashing, password storage, encryption modes, key exchange, signatures, and certificate validation are in [Part 2 - Cryptography](./05-security-foundations-part-2-cryptography.md).

---

<a id="secure-vs-unsecure-protocols"></a>

## 13. Secure vs unsecure protocols

"Secure" is a property of the whole path, not a word in the protocol name. For each replacement, know what it adds and what stays exposed.

| Insecure | Secure replacement | What it adds | Still exposed |
| --- | --- | --- | --- |
| FTP | SFTP / FTPS | Encrypted credentials and data; SFTP is an SSH subsystem on one port, FTPS is FTP plus TLS on two channels | Long-lived credentials, host key trust on first use, data at rest |
| SSL | TLS 1.2/1.3 | Fixes protocol flaws; TLS 1.3 drops RSA key transport and CBC, one round trip | Trust model; SNI and IP metadata unless ECH is used |
| HTTP | HTTPS | Confidentiality and integrity of requests and responses; HSTS prevents downgrade | Domain and IP visible; traffic analysis; server-side logs |
| Telnet | SSH | Encrypted session, host authentication, key-based login | Password auth if keys are not enforced; TOFU host keys |
| LDAP | LDAPS / StartTLS | Encrypted bind and queries | Anonymous bind if misconfigured; per-entry ACLs still decide access |
| DNS | DNSSEC | Signs records so a resolver can detect forgery (origin and integrity) | Queries not encrypted. DoH/DoT encrypt in transit, but the resolver still sees them |
| SMTP (implicit) | SMTPS / STARTTLS | Hop-by-hop encryption | Opportunistic by default, so downgrade is possible; sender identity needs SPF/DKIM/DMARC |
| RDP | RDP over TLS / VPN | Encrypted session, network-level authentication | RDP stays a high-value target for credential attacks and pre-auth bugs; use a gateway and MFA |
| SIP/RTP plaintext | SRTP | Encrypted media with integrity; TLS for signaling | Metadata; SDES key exchange is weak - prefer DTLS-SRTP |
| Email attachments | S/MIME / PGP | End-to-end content encryption and signatures | Subject and metadata visible; key distribution and revocation are hard; no forward secrecy |
| IP plaintext | IPsec (ESP/AH) | ESP encrypts and authenticates at layer 3; AH authenticates only | Endpoints, traffic analysis, over-broad tunnel policies |
| SMBv1 | SMBv2/3 with signing | Removes an obsolete protocol with serious flaws; adds signing and SMB 3.x encryption | NTLM relay if signing is not required; share ACLs still decide access |

**Key distinction:** DNSSEC authenticates DNS data; DoH/DoT encrypt DNS queries. A site can have DNSSEC and still leak every query to its resolver, or use DoH and still accept forged records if it does not validate.

The pattern: encryption fixes *confidentiality in transit*. It does not fix endpoint authentication, authorization, replay, or what happens to the data at the other end. That is why "we use TLS" is not an answer to "is this secure?"

---

<a id="audience"></a>

## 14. Understand your audience

Security is a communication job as much as a technical one.

| Audience | What they care about | How to talk to them |
| --- | --- | --- |
| Stakeholders / executives | Business impact, cost, reputation | Risk in business terms, no jargon |
| Management | Timelines, ownership, resourcing | Clear decisions and asks |
| Legal / Privacy | Regulatory obligations, liability | Cite specific requirements |
| Compliance / Audit | Evidence, controls, process | Show artifacts, not opinions |
| HR | People, policy, training, offboarding | Procedures and consistent enforcement |
| Engineers | Feasibility, impact on delivery | Concrete fixes, automation, PRs |
| SOC analysts | Alerts, context, severity | IOCs, detections, playbooks |

### A worked translation

The finding: "SQL injection in the `username` parameter of `/login`, exploitable without authentication; the query returns rows from `customers`, including email and password hash."

**For an executive:**

> Anyone on the internet can read our customer table without logging in, including email addresses and password hashes. The fix is about two engineer-days. If we do not fix it, we face a likely breach-notification obligation and public disclosure. I recommend shipping it this week and delaying the reporting dashboard by two days.

**For an engineer:**

> `login.php:42` concatenates `$_POST['username']` into the query. Replace it with a parameterized statement and add a regression test that posts `' OR 1=1 --`. The same file has six other concatenated queries; fix them in the same PR. The `customers` table has no rate limiting in front of it, so add that to the backlog.

**For legal and compliance:**

> This is an unauthenticated path to personal data - email addresses and password hashes - which falls under our privacy obligations. If it has been exploited, notification duties may apply. We need the remediation date and whether access logs show the endpoint being probed before the fix.

Same finding, three units: money and reputation, file and line number, obligation and evidence. Lead with impact, then the ask, then the evidence. Do not lead with CVE-style vocabulary, do not claim a breach without evidence, and never give an executive a fix they cannot fund or a date engineering has not agreed to.

---

<a id="runbooks"></a>

## 15. Runbooks and standard procedures

Runbooks and playbooks are defined, with an example, in [07 part 3, section 14](./07-defensive-security-part-3-hunting-forensics-malware.md#runbooks-and-playbooks). This section covers how they fit governance: owners, review dates, and links from alerts.


```text
Runbook: renew an expiring TLS certificate
  1. Confirm expiry: openssl s_client -connect app.example.com:443 | openssl x509 -noout -dates
  2. Issue a new certificate from the internal CA with the same SAN list.
  3. Deploy to the load balancer; keep the old certificate loaded until validation passes.
  4. Verify chain and hostname, then remove the old certificate after 24 hours.
  Rollback: reattach the previous certificate. Escalate after 30 minutes.

Playbook: suspected ransomware on a workstation
  1. Isolate the host (EDR containment, not shutdown - preserve memory).
  2. Determine scope: which shares, accounts, and backup jobs ran in the last 24 hours.
  3. Decide: contain and investigate, or invoke recovery. Criteria and approver are named.
  4. Communications: who tells legal, who tells the customer, who speaks publicly.
```

A runbook reduces variance and makes on-call survivable at 03:00. A playbook keeps a team coordinated when facts are incomplete. Both are audit evidence, and both go stale - put a review date on them, link them from the alert that triggers them, and delete steps nobody has run in a year. See [07 - Runbooks & playbooks](./07-defensive-security-part-3-hunting-forensics-malware.md#runbooks-and-playbooks).

---

## Hands-on labs

### Lab 5.1 - Threat model a personal app

Pick one app you use (or a small lab app). Write:

1. Assets (data, credentials, uptime).
2. Trust boundaries (browser, API, database, third parties).
3. Top five threats using STRIDE (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege).
4. One control per threat, mapped to CIA.

### Lab 5.2 - Risk register

Use the table in [section 6](#risk-and-compliance). Add three risks for your home lab. Score likelihood/impact 1-5, pick controls, calculate residual risk.

### Lab 5.3 - Password hashing demo

```bash
printf "password" | sha256sum
printf "password" | openssl passwd -6 -salt abc123 -stdin
printf "password" | openssl passwd -6 -salt xyz789 -stdin
```

Compare outputs. Same password + different salt → different hash. Then read the manual for Argon2id in your language of choice ([09](./09-programming-for-security.md)).

### Lab 5.4 - Certificate chain inspection

In a browser, click the padlock → certificate details. Record subject, issuer, SAN, validity, signature algorithm, and chain. Compare with `openssl s_client -connect example.com:443 -showcerts`.

### Lab 5.5 - Control mapping

Map five controls from your lab to NIST CSF functions (Identify/Protect/Detect/Respond/Recover) and CIS Controls v8. Put it in a table in your notes.

---

## Common mistakes

- Treating CIA as memorization instead of a decision tool.
- Thinking compliance equals security.
- Believing MFA via SMS is sufficient for privileged accounts.
- Storing fast unsalted hashes for passwords.
- Confusing zero trust with a single product purchase.
- Writing detections without considering false positives.
- Trusting a role claim in a token that outlives the role change.
- Calling a snapshot or a replication target a backup.
- Assuming TLS means the endpoint is trustworthy.

---

## Checklist

**Foundations**

- [ ] Understand CIA Triad
- [ ] Authentication vs Authorization
- [ ] MFA & 2FA
- [ ] Core Concepts of Zero Trust
- [ ] Understand Concept of Defense in Depth
- [ ] Perimiter vs DMZ vs Segmentation
- [ ] Understand Concept of Isolation
- [ ] Understand the Definition of Risk
- [ ] Roles of Compliance and Auditors
- [ ] Understand Backups and Resiliency
- [ ] Blue / Red / Purple Teams
- [ ] True Negative / True Positive
- [ ] False Negative / False Positive
- [ ] Understand Frameworks: Diamond Model, Kill Chain, ATT&CK
- [ ] Cyber Kill Chain
- [ ] Understand Common Standards: ISO, RMF, NIST, CIS, CSF
- [ ] Basics of Cryptography: Hashing, Salting, Key Exchange
- [ ] Private vs Public Keys, PKI, Obfuscation
- [ ] Secure vs Unsecure Protocols: FTP vs SFTP, SSL vs TLS, IPSEC, DNSSEC, LDAPS, SRTP, S/MIME
- [ ] Understand Audience: Stakeholders, HR, Legal, Compliance, Management
- [ ] Understand Concept of Runbooks

**Deep dives live in the next two chapters**

- Offensive topics → [06](./06-offensive-security.md)
- Defensive topics → [07](./07-defensive-security.md)
- Handshakes → [03](./03-networking-knowledge-part-3-handshakes-storage-troubleshooting.md#tcp-handshake)

---

**Previous:** [04 Certifications & Practice](./04-certifications-and-deliberate-practice.md) · **Next:** [06 - Offensive Security](./06-offensive-security.md)
