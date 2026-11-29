# 08 Cloud Security - Part 1 of 3: Services and models

[08 Cloud Security hub](./08-cloud-security.md) · **Part 1 of 3: Services and models** · [Part 2](./08-cloud-security-part-2-serverless-and-deployment.md)

> Covers sections 1-2: service models and cloud deployment models.

## Learning outcomes

By the end of this part you should be able to:

- Assign each control to the customer or the provider for SaaS, PaaS, and IaaS.
- Explain the shared responsibility boundary with a concrete example.
- Compare private, public, hybrid, and multi-cloud trade-offs.
- Locate the identity boundary in a cloud design.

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

A **site-to-site VPN** runs IPsec over the public internet between your gateway and the provider's. It is encrypted, cheap, and can be stood up in an afternoon, but bandwidth and latency vary with conditions you do not control. A **dedicated interconnect** (AWS Direct Connect, Azure ExpressRoute, GCP (Google Cloud Platform) Cloud Interconnect) is a private circuit from your facility or a colocation provider into the provider's network. It gives predictable latency and high bandwidth, takes weeks to provision, and costs real money.

The gotcha with a dedicated circuit is encryption. Private is not encrypted: traffic is separated from the internet but still crosses a third party's fiber, so regulated workloads usually run an IPsec tunnel or MACsec over it anyway.

Both use BGP (Border Gateway Protocol) to exchange routes, which creates a second gotcha: **asymmetric routing**. If the VPN advertises `10.0.0.0/8` and the circuit advertises `10.1.0.0/16`, traffic can leave by one path and return by another. Stateful firewalls drop the return packets, and you spend a day debugging an application that "randomly times out." Draw the routing table before you draw the security policy.

### The identity federation problem

The seam that causes the most incidents is identity, not network.

Your staff exist in an on-premises directory; the cloud has its own identity system. **Federation** connects them through SAML (Security Assertion Markup Language) or OIDC assertions, or by synchronizing accounts and password hashes into the cloud directory. Four problems recur:

1. **The planes drift apart.** A user disabled on-premises may stay active in the cloud if the sync is one-way, broken, or filtered by an excluded organizational unit. Nobody is watching that account.
2. **Group nesting does not survive.** On-premises groups nest; many cloud role mappings do not follow nesting, so a user who is effectively an administrator through three levels may end up with no role, or with a broad default role someone added to make the error go away.
3. **The identity provider becomes a single point of compromise.** If cloud access trusts your directory, compromising the directory compromises the cloud. Federation concentrates risk rather than removing it, which is why every cloud account needs a **break-glass** account that does not depend on it.
4. **Machine identity is forgotten.** Human federation is planned; workload federation usually is not, so CI pipelines and applications end up with long-lived keys instead of short-lived tokens.

**Cloud vs on-premises:** on-prem you control physical and network layers; in cloud you trade that for APIs, elasticity, and provider-managed infrastructure. Many on-prem habits (flat networks, static IPs, perimeter-only trust) translate badly. The perimeter habit is the worst: in a data center, "inside the network" meant trust. In a cloud VPC, any compromised workload is inside the network, and the only meaningful signal is the identity attached to the request.

**Gotcha:** hybrid rarely means "best of both." It usually means two logging systems, two identity planes, and two change processes, and the gaps between them are where incidents live.
