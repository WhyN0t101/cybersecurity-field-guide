# 08 Cloud Security - Part 1 of 2: Services and environments

[08 Cloud Security hub](./08-cloud-security.md) · **Part 1 of 2: Services and environments** · [Part 2](./08-cloud-security-part-2-storage-iac-and-cloud-native.md)

> Covers sections 1-5: service models, cloud models, serverless, deployment flow, providers.

---

<a id="cloud-services"></a>

## 1. Understand cloud services: SaaS, PaaS, IaaS

| Model | You manage | Provider manages | Example |
| --- | --- | --- | --- |
| **IaaS** | OS, runtime, data, apps, network config | Physical hosts, storage, network fabric | EC2, Compute Engine, Azure VMs |
| **PaaS** | Apps and data | Runtime, OS, patching, infra | App Engine, Heroku, Azure App Service |
| **SaaS** | Users, settings, data | Everything else | Google Workspace, Microsoft 365, Dropbox |

These labels are usually taught as a ladder of abstraction, which makes them sound like pricing tiers. They are better read as three answers to one question: where does your administrative boundary sit?

### The same application, deployed three ways

Take one invoicing service: a web front end, an API, a database, and a bucket of PDF invoices.

**As IaaS**, you rent virtual machines. You own the guest OS - kernel updates, SSH configuration, the local firewall - and you install the runtime, web server, and TLS certificate. You build the virtual network, its subnets and route tables, and the security group that allows `443` from the internet and `5432` only from the app subnet. The provider owns the hypervisor, the physical hosts, the disks, and the network fabric between racks.

**As PaaS**, you push code and the platform builds and runs it. The provider now owns the OS, the runtime, their patches, and the scaling and load balancing in front. Your boundary moves up to the application and its configuration: environment variables, the build command, the connection string, and the identity the app runs as. You still own the schema, the data, and who may reach the database.

**As SaaS**, you buy the invoicing product. Your boundary is the tenant configuration: which users exist, which roles they hold, whether single sign-on is enforced, whether external sharing is allowed, what the retention policy is, and whether audit logs are exported somewhere you can read. You cannot see or change the code, and you can still lose data through it.

The summary: IaaS means you configure the OS and network, PaaS means you configure the application and its identity, SaaS means you configure users and sharing. The provider's boundary is one layer below yours, and neither side reaches into the other's layer.

### The shared responsibility model, layer by layer

**Shared responsibility** is the formal name for that division. The slogan version is "the provider secures the cloud; you secure what you put in it." The real version is a table of controls, and the table is what you should memorize.

| Control | IaaS | PaaS | SaaS |
| --- | --- | --- | --- |
| Physical facilities, power, cooling | Provider | Provider | Provider |
| Hypervisor and host OS | Provider | Provider | Provider |
| Network fabric and virtualization | Provider | Provider | Provider |
| Guest OS install and patching | **You** | Provider | Provider |
| Runtime and middleware patching | **You** | Provider | Provider |
| Application code | **You** | **You** | Provider |
| Application configuration | **You** | **You** | **You** |
| Data classification and handling | **You** | **You** | **You** |
| Encryption keys, when customer-managed | **You** | **You** | **You** |
| Identity, accounts, MFA | **You** | **You** | **You** |
| Network access rules (security groups, firewall) | **You** | Shared | Provider |
| Logging and monitoring of your layer | **You** | **You** | **You** |
| Endpoint devices | **You** | **You** | **You** |

The bottom five rows never move. No service model, at any price, takes identity, data handling, key management, or endpoint security off your plate. A provider can give you a key management service and an audit log; the configuration is still yours, and so is the consequence.

The top three rows are the ones people overestimate. The provider secures the hypervisor, which means they stop one tenant's virtual machine from reading another's memory. They do not stop one of your users from reading another of your users' data, because from the hypervisor's point of view that is an authorized API call.

A useful prompt in any design review: "Who patches this? Who logs this? Who owns the encryption key?" The three answers can differ. On a managed database the provider patches the engine, you own the parameter that enables audit logging, and you own the key if you brought your own.

### Why the split is contractual, not a slogan

The division is written down, and the writing has teeth.

Three documents define it. The **customer agreement** says you are responsible for your content, your credentials, and your configuration. The **service level agreement** covers availability and credits, not security - a breach is rarely an SLA event. The **compliance reports**, typically a SOC 2 Type II report and an ISO 27001 certificate, describe the provider's controls and state the **scope** of the audit, which stops at the boundary in the table above.

This is why the slogan is not a slogan. If your unpatched guest OS on IaaS is compromised, the provider has not breached anything: their certificate covers the hypervisor, facilities, and network, and explicitly excludes your OS. Your auditor will ask for your patch evidence and you will not have any. The provider will not accept liability for your misconfiguration, and if personal data is involved, the notification obligation lands on you as the controller, not on them as the processor.

So "the provider secures the cloud" translates as: their controls are audited and you inherit them, but only inside their scope. Everything outside that scope is invisible to their auditors and fully visible to yours.

**Gotcha:** people hear "managed service" and assume "managed security." A managed database is managed in that you do not install it. Nobody else decides who can connect, whether it is encrypted with a key you control, or whether its audit log is on.

---

<a id="cloud-models"></a>

## 2. Cloud models: private, public, hybrid

| Model | Traits | Security notes |
| --- | --- | --- |
| Public | Shared provider infrastructure, multi-tenant | Tenant isolation, IAM, no physical control |
| Private | Single-tenant, on-prem or hosted | You own more of the stack |
| Hybrid | Mix with connectivity (VPN/Direct Connect/ExpressRoute) | Identity federation and consistent logging are hard |

The labels describe who else is on the hardware and how the pieces connect, not how secure the result is. A badly configured private cloud is less safe than a well-configured public one.

### Multi-tenancy and tenant isolation

**Multi-tenancy** means one running system serves many customers, with logical rather than physical separation. Your virtual machine may share a host with a stranger's. Your bucket is a partition of a shared storage fleet. Your rows may sit in the same table as another tenant's, separated by a tenant ID column.

Isolation is enforced at several layers, and each is a different bet:

- **Hardware virtualization.** The hypervisor maps guest memory to host memory and should make one guest unable to address another's pages. This is the strongest boundary.
- **Network virtualization.** Each tenant gets an isolated virtual network, with packets encapsulated and tagged so two tenants can both use `10.0.0.0/16` without collision or visibility.
- **Control plane authorization.** Every API call is checked against the caller's identity and the resource's owner. A missing ownership check is how one tenant reads another's metadata.
- **Data partitioning and keys.** Per-tenant keys mean a query that escapes its filter still returns ciphertext.

Tenant isolation failures are the highest-severity class of cloud bug, because they break the assumption the business model rests on. The question is not "is it multi-tenant" - almost everything is - but "what is the isolation boundary, and is it independently tested?"

The performance side is the **noisy neighbor**: another tenant consuming shared capacity and degrading yours. That is why dedicated hosts and provisioned throughput exist.

### Regions, availability zones, and edge locations

A **region** is a geographic area containing multiple **availability zones**. An availability zone is one or more discrete data centers with independent power, cooling, and network, close enough to the others for low-latency fiber but far enough that one fire or flood takes out at most one zone. **Edge locations** are smaller points of presence in cities without a full region, used for content delivery, DNS, and web application firewalls. They terminate TLS near the user and cache content; they are not where you run a database.

Two forces drive placement. **Data residency** is legal and contractual: some jurisdictions require certain data to stay inside their borders. Because regions are the unit of geography, residency is mostly a placement decision - which region holds the primary copy, which holds the backup, and whether a global service replicates data outside your chosen region without asking. That last point is the trap: identity systems, DNS, and CDN configuration are often global, and their metadata can live elsewhere.

**Latency** is physics. A request crossing an ocean adds tens to hundreds of milliseconds. That is why the application tier sits near users while the database sits near the application tier, and why cross-region replication is usually asynchronous. Cross-zone traffic within a region is fast but not free, and some architectures pay for it on every request.

### Hybrid connectivity: VPN versus dedicated interconnect

**Hybrid** means part of the system is in your data center and part in the cloud. The security questions are all about the seam.

A **site-to-site VPN** runs IPsec over the public internet between your gateway and the provider's. It is encrypted, cheap, and can be stood up in an afternoon, but bandwidth and latency vary with conditions you do not control. A **dedicated interconnect** (AWS Direct Connect, Azure ExpressRoute, GCP Cloud Interconnect) is a private circuit from your facility or a colocation provider into the provider's network. It gives predictable latency and high bandwidth, takes weeks to provision, and costs real money.

The gotcha with a dedicated circuit is encryption. Private is not encrypted: traffic is separated from the internet but still crosses a third party's fiber, so regulated workloads usually run an IPsec tunnel or MACsec over it anyway.

Both use BGP to exchange routes, which creates a second gotcha: **asymmetric routing**. If the VPN advertises `10.0.0.0/8` and the circuit advertises `10.1.0.0/16`, traffic can leave by one path and return by another. Stateful firewalls drop the return packets, and you spend a day debugging an application that "randomly times out." Draw the routing table before you draw the security policy.

### The identity federation problem

The seam that causes the most incidents is identity, not network.

Your staff exist in an on-premises directory; the cloud has its own identity system. **Federation** connects them through SAML or OIDC assertions, or by synchronizing accounts and password hashes into the cloud directory. Four problems recur:

1. **The planes drift apart.** A user disabled on-premises may stay active in the cloud if the sync is one-way, broken, or filtered by an excluded organizational unit. Nobody is watching that account.
2. **Group nesting does not survive.** On-premises groups nest; many cloud role mappings do not follow nesting, so a user who is effectively an administrator through three levels may end up with no role, or with a broad default role someone added to make the error go away.
3. **The identity provider becomes a single point of compromise.** If cloud access trusts your directory, compromising the directory compromises the cloud. Federation concentrates risk rather than removing it, which is why every cloud account needs a **break-glass** account that does not depend on it.
4. **Machine identity is forgotten.** Human federation is planned; workload federation usually is not, so CI pipelines and applications end up with long-lived keys instead of short-lived tokens.

**Cloud vs on-premises:** on-prem you control physical and network layers; in cloud you trade that for APIs, elasticity, and provider-managed infrastructure. Many on-prem habits (flat networks, static IPs, perimeter-only trust) translate badly. The perimeter habit is the worst: in a data center, "inside the network" meant trust. In a cloud VPC, any compromised workload is inside the network, and the only meaningful signal is the identity attached to the request.

**Gotcha:** hybrid rarely means "best of both." It usually means two logging systems, two identity planes, and two change processes, and the gaps between them are where incidents live.

---

<a id="serverless"></a>

## 3. Serverless

Functions-as-a-Service (AWS Lambda, Azure Functions, Cloud Functions) abstract the server.

That removes real work: no OS to patch, no SSH to lock down, no idle capacity to pay for. It does not remove the need to understand what happens at invocation, because the security properties follow from the execution model.

### The execution model

A **serverless function** is code plus a trigger. One invocation looks like this:

```text
event source (HTTP request, queue message, object upload, schedule)
  -> platform looks for a warm execution environment
  -> none? allocate one: download code, start runtime, run init  (cold start)
  -> invoke the handler with the event payload
  -> handler runs, calls other services, returns a result
  -> environment is frozen for reuse, or torn down
  -> exceeding the configured timeout kills the invocation
```

Three consequences matter. **Cold starts** run initialization code in an environment that later invocations may reuse, so anything cached in a global variable persists. That is a performance feature and a hazard: a cached decrypted secret or user session may be inherited by the next request. **Timeouts** are a hard ceiling (AWS Lambda allows up to 15 minutes), and work in progress is lost, so you cannot run a long forensic collection inside a compromised function. **Concurrency** is a shared, billable resource: an attacker who can flood an event source forces thousands of parallel invocations, which is both denial of service and a cost attack. **Reserved concurrency** caps it.

### Per-function identity and event-source permissions

Every function runs with an **execution role**: an identity the platform assumes on its behalf, whose temporary credentials are injected into the runtime. In AWS Lambda those appear as `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_SESSION_TOKEN` in the process environment.

This is the most important fact about serverless security. The function's permissions are not those of the person who deployed it, and not those of the platform. They are whatever the execution role allows. If that role has `s3:*` on `*`, anyone who can influence what the function does has `s3:*` on `*`.

A second permission plane is the **event source**, and two questions get confused:

- **Who can invoke this function?** A resource-based policy on the function. Wiring an S3 bucket to a function adds a permission letting that bucket invoke it.
- **What can the function do?** The execution role.

Attack paths appear when those combine carelessly. Suppose a function is triggered by uploads to a bucket any employee can write to, and its role can write to the production database. The employee needs no database credentials; they upload a crafted object and the function does the write. This is **event injection**, the serverless form of a confused deputy. The same logic applies to public function URLs and unauthenticated API Gateway routes: an open endpoint runs your code with your role.

### Secrets in environment variables

Environment variables are the default place for configuration, and secrets are configuration, so they end up there. The problems are concrete:

- Anyone who can read the function's configuration can read them. In AWS that is `lambda:GetFunctionConfiguration`, often granted more widely than intended and visible in the console.
- They are copied into every deployment version, so rotating means redeploying, and old versions keep the old value.
- Error reporting tools, debug logs, and crash dumps capture them. One `print(os.environ)` in a stack trace leaks everything.
- They do not rotate, and a key that is expensive to rotate will not be rotated.

Store secrets in a dedicated secrets manager, fetch at runtime, cache only for the invocation, and let the execution role read exactly that one secret. Encrypting environment variables at rest helps against someone reading stored configuration, not against anyone who can call the read API or trigger a log line.

### Why forensics is harder

In a virtual machine incident you snapshot the disk, pull memory, and inspect the filesystem. A function gives you none of that: no disk to attach, no shell, and an environment that may be destroyed seconds later or reused for other invocations.

What you have instead is the API and the logs: the **deployment package** and its version history, which show exactly what code ran; **invocation logs** and structured application logs with request IDs that correlate across services; **control plane audit logs**, showing who changed the code, role, or configuration; **trace data**, showing downstream calls; and **VPC flow logs**, if the function is attached to a VPC.

Investigation quality is therefore decided at design time. If the function logs a request ID, the caller identity, and the object key it touched, you can reconstruct the incident. If it logs nothing, you have a start time and a stop time.

**Gotcha:** serverless is not stateless in a security sense. Data left in memory, in `/tmp`, or in a global variable can leak into a later request.

---

<a id="deployment-flow"></a>

## 4. Basics and general flow of deploying in the cloud

```text
Source code → CI pipeline → build/test → artifact (container/image)
→ infrastructure as code → provision → deploy → configure secrets
→ monitor/log → iterate
```

Every arrow is a place where trust changes hands. At each hop something asserts "this is the artifact I built," and at each hop that assertion can be forged or skipped.

### Stage by stage: the attack and the control

| Stage | Attack | Control that actually stops it |
| --- | --- | --- |
| Source | Secret committed then "removed" in a later commit | Secret scanning with push protection; history stays readable |
| Source | Malicious change merged without review | Branch protection, required reviewers, signed commits |
| CI | Stolen CI token used to push code or read secrets | Short-lived OIDC tokens scoped to one repo and environment |
| CI | Untrusted pull request runs with secrets | No secrets on fork builds; not `pull_request_target` for untrusted code |
| Build | Dependency confusion pulls a public package over an internal one | Scoped names, registry priority, lockfiles with hashes |
| Artifact | Tampered or unsigned image deployed | Digest pinning, image signing, admission control |
| IaC | Overly broad deploy role or malicious module | Plan review, policy as code, per-environment roles, pinned modules |
| Deploy | Long-lived cloud keys stored in CI variables | Workload identity federation; no static keys |
| Runtime | Drifted or manually changed infrastructure | Continuous drift detection, config rules, read-only console |

**Source control.** The attack is rarely "attacker breaks into GitHub." It is "a credential was committed eighteen months ago, deleted in the next commit, and is still in the history, in forks, and in CI caches." Deleting a file does not delete a commit. A related attack is the malicious pull request that adds a dependency or a workflow change that looks routine. **Push protection** - the repository refusing a push containing a recognized credential pattern - works because it acts before the secret exists anywhere shared.

**CI runners.** The runner holds the keys to production, which makes it the highest-value target in the pipeline. The classic failure is running untrusted code with secrets available. On GitHub Actions, `pull_request` from a fork does not receive repository secrets, which is the safe default; `pull_request_target` runs in the base repository's context with secrets available, which is why using it to check out and execute fork code is a known route to compromise. The second failure is a long-lived cloud key stored as a CI variable. **Workload identity federation** fixes it: the CI platform issues a short-lived OIDC token describing the repository and branch, and the provider exchanges it for temporary credentials scoped to that repository. There is no static secret to steal.

**Artifact registries.** A tag like `app:latest` is a mutable pointer. Whoever can push to that tag controls what runs next, and the pipeline will not notice. **Digest pinning** (`app@sha256:...`) makes the artifact immutable and verifiable; **image signing** (for example Sigstore/cosign) attaches a verifiable claim about who built it; **admission control** refuses to run anything unsigned. Without admission, signing is a report nobody reads.

**Dependency confusion** deserves its own explanation. Your build resolves `acme-utils` from your internal registry. A developer references it without a scope, and the package manager checks the public registry first - or your registry falls through to public when a package is not found. An attacker publishes `acme-utils` publicly at a higher version, and your build installs their code, which runs inside CI with your credentials. The controls are **scoped names** (`@acme/utils` cannot be registered by an outsider), explicit registry priority, and lockfiles recording the resolved URL and integrity hash so a different source shows up in review.

**IaC apply.** The deploy role is the most powerful identity in the pipeline because it can create anything, including an administrator role. If the plan is not reviewed, one line can open a security group to the world. Controls: a separate role per environment with a narrow action list, mandatory plan review, and policy as code that fails the build on known-bad patterns.

**Runtime.** Everything above reduces the chance of a bad artifact reaching production. None of it removes the need to detect what happens after.

### What "shift left" actually changes

**Shift left** means moving a check to an earlier stage, where a defect is cheaper to fix. A misconfigured bucket caught in a pull request costs a comment; caught by an auditor, it costs a project; caught by a journalist, it costs the company.

What it changes is the **cost of a defect**, not the existence of one. Three things follow, and are usually left unsaid:

1. A scanner finding is not a fix. A pipeline that reports two hundred findings and blocks nothing has shifted the work, not the risk.
2. Gates need owners. If a policy fails a build, someone must be able to fix it or grant a documented exception, or the gate gets disabled during the first release crunch.
3. Shift left does not cover runtime. Drift, stolen credentials, and exploited application bugs happen after the pipeline finishes. The two sets of controls are complements, not substitutes.

This is the bridge to DevSecOps - see [11 - Capstone Projects](./11-capstone-projects.md#capstone-4-cloud-misconfiguration-audit).

---

<a id="common-environments"></a>

## 5. Common cloud environments

| Provider | IAM | Logging | Native security services |
| --- | --- | --- | --- |
| **AWS** | IAM users/roles/policies | CloudTrail, CloudWatch, VPC Flow Logs | GuardDuty, Security Hub, Config, KMS, WAF |
| **Azure** | Entra ID (Azure AD), RBAC | Activity Log, Log Analytics | Defender for Cloud, Sentinel, Key Vault, NSG |
| **GCP** | Cloud IAM | Cloud Audit Logs, Cloud Logging | Security Command Center, VPC Service Controls, KMS |

The three providers solve the same problems with different vocabulary, and the vocabulary is where beginners lose time. Product names change - Azure AD became Entra ID, Google's Chronicle became Google Security Operations - so learn the shape of the service and treat the name as something you can look up.

**Identity is the new perimeter.** Learn: users, groups, roles, policies, service principals, federated identity, and least privilege. A single over-permissioned role can expose everything.

### AWS: users, roles, and policies

An **IAM user** is a long-lived identity with a password and optional access keys; stop creating new ones where you can. A **role** is assumed, not logged into: assuming it returns temporary credentials from **STS**. A **policy** is a JSON document of actions, resources, and conditions.

A role has two policies. The **trust policy** (a resource policy with a `Principal`) says who may assume it. The **permissions policy** says what it may do once assumed. A permissive trust policy on a narrow role is still dangerous: anyone who can assume it can chain onward.

Evaluation: requests start denied; an explicit `Deny` anywhere wins; an allow must come from an identity or resource policy, and cross-account access usually needs both. **Service control policies** cap every principal in an account; **permission boundaries** cap one principal.

**Logging.** **CloudTrail** records control plane API calls (who, what, when, from where, which user agent). Event history keeps management events by default for 90 days; a trail is needed for longer retention. Data events such as S3 object reads are opt-in and cost extra. **VPC Flow Logs** record accepted and rejected flows, with no payload. **Config** records configuration history and evaluates rules.

**Native services.** GuardDuty (threat detection), Security Hub (findings and benchmarks), Inspector (vulnerabilities), Macie (sensitive data in S3), KMS, Access Analyzer (resources shared outside the account).

### How an AWS request is decided

Simplified: service control policies and permission boundaries also need an allow to pass.

```mermaid
flowchart TD
    A["Request"] --> B{"Explicit deny in any policy?"}
    B -- yes --> X["Denied"]
    B -- no --> C{"Allow in identity or resource policy?"}
    C -- no --> Y["Denied by default"]
    C -- yes --> D{"Cross-account?"}
    D -- no --> Z["Allowed"]
    D -- yes --> E{"Both sides allow?"}
    E -- yes --> Z
    E -- no --> Y
```

### Azure: tenants, service principals, and scopes

Azure identity is **Entra ID** (formerly Azure AD), a directory per **tenant**. An **app registration** defines an application; its instance in your tenant is an **enterprise application**; the identity it authenticates as is a **service principal**.

The cleanest Azure concept is the **managed identity**: the platform manages the credential, so there is nothing to store or rotate. If you are storing a client secret, you are usually doing it the hard way.

Authorization is **RBAC**: a role assigned to a principal at a **scope** (management group, subscription, resource group, resource). Assignments inherit downward, which is why subscription `Owner` is effectively administrator of everything in it. **Azure Policy** governs what a resource may look like, not who may create it. **PIM** makes roles eligible and time-bound; **Conditional Access** decides whether a sign-in is allowed at all.

**Logging.** The **Activity Log** records subscription-level control plane operations. Resource logs need a **diagnostic setting** to reach a destination such as Log Analytics. Entra ID's **sign-in** and **audit** logs are where authentication attacks show up.

**Native services.** Defender for Cloud (posture and workload protection), Sentinel (SIEM), Key Vault, NSG, Azure Firewall, Bastion.

### GCP: projects, roles, and inheritance

GCP is the most explicitly hierarchical: resources sit in **projects**, projects in **folders**, folders in an **organization**. An IAM allow policy attaches to a node and is inherited downward, so a grant at the organization reaches every project beneath it.

A **role** bundles permissions: basic roles (`Owner`, `Editor`, `Viewer`) are very broad, so avoid them; predefined roles are service-specific; custom roles are yours. A **binding** is a role granted to a principal on a resource.

**Service accounts** are machine identities. A downloaded service account key is a long-lived credential that works from anywhere. Prefer attached service accounts for GCP workloads and **Workload Identity Federation** for external ones. **VPC Service Controls** draw a perimeter around APIs, so even a credentialed caller cannot move data out of it.

**Logging.** **Cloud Audit Logs** have four streams: Admin Activity (always on), Data Access (mostly opt-in), System Event, and Policy Denied (blocked calls, valuable for detection).

**Native services.** Security Command Center (posture and findings), Cloud Armor, Cloud KMS, Binary Authorization (only signed images deploy), VPC Service Controls.

### Common attack patterns

Learn the mechanism and the detection follows.

**Public object storage.** A bucket is public when a policy or ACL grants an anonymous principal access (`"Principal": "*"` in a bucket policy, or a `public-read` object ACL). Ask whether any allow reaches an anonymous principal and whether an explicit deny sits above it. Detect with public access block settings, config rules, and access logs where the requester is `-`. Alert on `PutBucketPolicy` and `PutBucketAcl`, the moment of change.

**IAM privilege escalation.** A principal that cannot do X can grant itself the ability. Examples: `iam:CreatePolicyVersion` (set a version granting `*` as default), `iam:AttachUserPolicy` (attach an admin policy to yourself), `iam:CreateAccessKey` (mint keys for a privileged user), and `iam:UpdateAssumeRolePolicy` (rewrite a trust policy, then assume the role). Combinations matter most: `iam:PassRole` checks the role's ARN, not its permissions, so a principal that can start a compute resource with a powerful role (`ec2:RunInstances`, `lambda:CreateFunction`) can use that role indirectly. Detect on `CreateAccessKey` and `CreatePolicyVersion` events and on Access Analyzer findings.

**SSRF to the instance metadata service.** Instances expose credentials at `169.254.169.254`. On AWS, `GET .../meta-data/iam/security-credentials/<role-name>` returns `AccessKeyId`, `SecretAccessKey`, and `Token`. An SSRF bug lets the attacker make the application fetch that URL. **IMDSv1** answers a plain GET, so any GET-capable SSRF is enough. **IMDSv2** requires a session token obtained with a `PUT`; a GET-only SSRF is blocked. The **hop limit** is the second layer: a request crossing an extra network hop, such as from a container, cannot reach the endpoint. Link-local metadata traffic does not appear in VPC flow logs, so use host and application telemetry.

**Leaked keys in Git history.** Git keeps every version of every file. A deleted key remains in the history, every clone, forks, and CI logs. Assume a pushed key is compromised. Detect with provider abuse alerts and calls such as `GetCallerIdentity` from unfamiliar addresses. Control: avoid long-lived keys, scan before push, rotate immediately. Removing the commit is cleanup, not containment.

**Security group exposure.** `0.0.0.0/0` on port 22, 3389, or a database port exposes the instance to the whole internet, and scanners find new listeners quickly. Allow inbound only from a load balancer or a specific security group, and use a session manager or bastion instead of open SSH. Detect with config rules for world-open ingress and port-probing findings.

**Confused deputy.** A service acts in your account on someone else's behalf. Typical causes: a role whose trust policy names a service without constraining which resource may assume it, or a third-party role without an `ExternalId` condition, so another customer of that service can point it at your role. Fixes: require `ExternalId`, add `aws:SourceArn` and `aws:SourceAccount` conditions, and constrain by organization ID. Detect with `AssumeRole` events from unexpected accounts.

---

**Previous:** [Chapter hub](./08-cloud-security.md) · **Next:** [Part 2](./08-cloud-security-part-2-storage-iac-and-cloud-native.md)
