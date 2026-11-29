# 08 Cloud Security - Part 2 of 3: Serverless and deployment

[08 Cloud Security hub](./08-cloud-security.md) · **Part 2 of 3: Serverless and deployment** · [Part 3](./08-cloud-security-part-3-storage-iac-and-cloud-native.md)

> Covers sections 3-5: serverless, deployment flow, provider environments.

## Learning outcomes

By the end of this part you should be able to:

- Explain what the provider runs and what the function owner still owns.
- Trace a deployment from commit to running workload.
- Identify where secrets and permissions enter the pipeline.
- Compare the major provider environments without assuming portability.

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

This is the bridge to DevSecOps - see [11 - Capstone Projects](./11-capstone-projects.md).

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

Authorization is **RBAC**: a role assigned to a principal at a **scope** (management group, subscription, resource group, resource). Assignments inherit downward, which is why subscription `Owner` is effectively administrator of everything in it. **Azure Policy** governs what a resource may look like, not who may create it. **PIM (Privileged Identity Management)** makes roles eligible and time-bound; **Conditional Access** decides whether a sign-in is allowed at all.

**Logging.** The **Activity Log** records subscription-level control plane operations. Resource logs need a **diagnostic setting** to reach a destination such as Log Analytics. Entra ID's **sign-in** and **audit** logs are where authentication attacks show up.

**Native services.** Defender for Cloud (posture and workload protection), Sentinel (SIEM), Key Vault, NSG, Azure Firewall, Bastion.

### GCP: projects, roles, and inheritance

GCP (Google Cloud Platform) is the most explicitly hierarchical: resources sit in **projects**, projects in **folders**, folders in an **organization**. An IAM allow policy attaches to a node and is inherited downward, so a grant at the organization reaches every project beneath it.

A **role** bundles permissions: basic roles (`Owner`, `Editor`, `Viewer`) are very broad, so avoid them; predefined roles are service-specific; custom roles are yours. A **binding** is a role granted to a principal on a resource.

**Service accounts** are machine identities. A downloaded service account key is a long-lived credential that works from anywhere. Prefer attached service accounts for GCP (Google Cloud Platform) workloads and **Workload Identity Federation** for external ones. **VPC Service Controls** draw a perimeter around APIs, so even a credentialed caller cannot move data out of it.

**Logging.** **Cloud Audit Logs** have four streams: Admin Activity (always on), Data Access (mostly opt-in), System Event, and Policy Denied (blocked calls, valuable for detection).

**Native services.** Security Command Center (posture and findings), Cloud Armor, Cloud KMS, Binary Authorization (only signed images deploy), VPC Service Controls.

### Common attack patterns

Learn the mechanism and the detection follows.

**Public object storage.** A bucket is public when a policy or ACL grants an anonymous principal access (`"Principal": "*"` in a bucket policy, or a `public-read` object ACL). Ask whether any allow reaches an anonymous principal and whether an explicit deny sits above it. Detect with public access block settings, config rules, and access logs where the requester is `-`. Alert on `PutBucketPolicy` and `PutBucketAcl`, the moment of change.

**IAM privilege escalation.** A principal that cannot do X can grant itself the ability. Examples: `iam:CreatePolicyVersion` (set a version granting `*` as default), `iam:AttachUserPolicy` (attach an admin policy to yourself), `iam:CreateAccessKey` (mint keys for a privileged user), and `iam:UpdateAssumeRolePolicy` (rewrite a trust policy, then assume the role). Combinations matter most: `iam:PassRole` checks the role's ARN (Amazon Resource Name), not its permissions, so a principal that can start a compute resource with a powerful role (`ec2:RunInstances`, `lambda:CreateFunction`) can use that role indirectly. Detect on `CreateAccessKey` and `CreatePolicyVersion` events and on Access Analyzer findings.

**SSRF to the instance metadata service.** Instances expose credentials at `169.254.169.254`. On AWS, `GET .../meta-data/iam/security-credentials/<role-name>` returns `AccessKeyId`, `SecretAccessKey`, and `Token`. An SSRF bug lets the attacker make the application fetch that URL. **IMDSv1** answers a plain GET, so any GET-capable SSRF is enough. **IMDSv2** requires a session token obtained with a `PUT`; a GET-only SSRF is blocked. The **hop limit** is the second layer: a request crossing an extra network hop, such as from a container, cannot reach the endpoint. Link-local metadata traffic does not appear in VPC flow logs, so use host and application telemetry.

**Leaked keys in Git history.** Git keeps every version of every file. A deleted key remains in the history, every clone, forks, and CI logs. Assume a pushed key is compromised. Detect with provider abuse alerts and calls such as `GetCallerIdentity` from unfamiliar addresses. Control: avoid long-lived keys, scan before push, rotate immediately. Removing the commit is cleanup, not containment.

**Security group exposure.** `0.0.0.0/0` on port 22, 3389, or a database port exposes the instance to the whole internet, and scanners find new listeners quickly. Allow inbound only from a load balancer or a specific security group, and use a session manager or bastion instead of open SSH. Detect with config rules for world-open ingress and port-probing findings.

**Confused deputy.** A service acts in your account on someone else's behalf. Typical causes: a role whose trust policy names a service without constraining which resource may assume it, or a third-party role without an `ExternalId` condition, so another customer of that service can point it at your role. Fixes: require `ExternalId`, add `aws:SourceArn` and `aws:SourceAccount` conditions, and constrain by organization ID. Detect with `AssumeRole` events from unexpected accounts.
