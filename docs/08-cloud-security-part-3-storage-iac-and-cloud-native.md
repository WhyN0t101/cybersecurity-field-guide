# 08 Cloud Security - Part 3 of 3: Storage, IaC and cloud-native

[08 Cloud Security hub](./08-cloud-security.md) · **Part 3 of 3: Storage, IaC and cloud-native** · [Chapter labs and checklist](./08-cloud-security.md)

> Covers sections 6-8: storage, infrastructure as code, security in the cloud, containers, supply chain, secrets, scenarios.

## Learning outcomes

By the end of this part you should be able to:

- Classify a storage bucket as public, private, or authenticated and test the boundary.
- Review infrastructure as code for overly broad roles and public resources.
- Explain the container and Kubernetes attack surface.
- Apply provenance, signing, and secret rotation to a supply chain.

---

<a id="cloud-storage"></a>

## 6. Common cloud storage

Storage is where the data lives, so it is where most cloud incidents end. The consumer services below are SaaS: your controls are sharing settings, identity, and data loss prevention, not encryption keys or bucket policies.

| Service | Provider | Security focus |
| --- | --- | --- |
| S3 | AWS | Block Public Access, bucket policies, encryption, access logging |
| Google Drive | Google | Link sharing, OAuth apps, DLP |
| OneDrive | Microsoft | Sharing links, sensitivity labels, external collaboration |
| Dropbox | Dropbox | Team folder permissions, link expiry, device approval |
| Box | Box | Classification, governance, external collaboration |
| iCloud | Apple | Apple ID security, Keychain, device trust |

### Object, block, and file storage

**Object storage** (S3, Blob Storage, Cloud Storage) stores bytes plus metadata under a key, accessed over HTTP by API. There is no filesystem, no partial write, and no rename: overwriting a key creates a new version. Access is API authorization, which is why policy evaluation matters most here.

**Block storage** (EBS, managed disks, Persistent Disk) is a virtual disk attached to one instance, formatted with a filesystem. Access control is mostly "which instance is it attached to," plus encryption and snapshot sharing permissions - anyone who can snapshot a volume and share it can read the data.

**File storage** (EFS, Azure Files, Filestore) is a shared filesystem over NFS or SMB, mounted by many clients. Access control mixes network rules, mount targets, and POSIX or SMB permissions, inheriting the classic problems of shared filesystems.

### Bucket policies, ACLs, and IAM

Three mechanisms grant access, and they are evaluated together.

- **IAM policies** attach to an identity and travel with the principal.
- **Bucket policies** are resource-based JSON policies naming a `Principal`, which is what makes cross-account access possible.
- **ACLs** are legacy per-object or per-bucket grants to a canonical user ID, an email address, or a predefined group such as "all users." A single object can carry its own grant, which is why they cause accidental exposure.

Evaluation is a union of allows with an explicit deny winning. For a same-account request an identity allow is generally enough; for cross-account, the caller's identity policy and the bucket policy must both allow. ACLs can add access on top, which is why modern practice is to disable them - S3's **Bucket Owner Enforced** setting does exactly that.

**Pre-signed URLs** are a fourth path: a normal object URL with a signature in the query string, computed over the method, key, and an expiry. Anyone holding the URL can perform that one operation until it expires, with no identity check at request time, because the signature is the credential. They leak through browser history, referrer headers, chat, and logs, and an individual URL cannot be revoked. Expiry is capped - up to seven days when signed with long-lived credentials, shorter when signed with temporary credentials whose session expires sooner. Sign short-lived URLs for specific objects, never for a prefix you would not hand out.

### Encryption and key management

Encryption at rest protects the storage medium, not the API. An authorized read returns plaintext; that is the point.

The meaningful distinction is who controls the key. With **provider-managed keys**, the provider creates and rotates it, and you cannot restrict use beyond the permissions on the object. With **customer-managed keys** in a key management service, you own the key policy, grant decrypt permission to specific identities, audit every use in the audit log, and can disable the key to render data unreadable - a blunt but effective containment step. That last property is why regulated workloads often require customer-managed keys even though the ciphertext is identical.

Encryption in transit is separate and not automatic internally. TLS to the load balancer does not encrypt the hop to the application, or the hop to the database unless you configure it.

### Versioning, object lock, and access logging

**Versioning** keeps every overwrite and delete as a recoverable version, which is the most effective control against ransomware that encrypts or deletes objects through the API.

**Object lock** makes objects immutable for a retention period, in governance mode (privileged users can override) or compliance mode (nobody can, including account root, until it expires). This is the control that survives a compromised administrator.

**Access logging** records who read what. S3 server access logs are delivered to a target bucket on a best-effort basis; CloudTrail data events are more reliable and more expensive. Send them to a **separate account**. Logs stored in the bucket they describe are logs the attacker can delete.

### Why public access block is a separate control

Bucket policies are evaluated by rules, and rules can be edited. Public access block is a different kind of control: an account-level and bucket-level switch that makes the service **reject** public ACLs and public bucket policies, and ignore any that already exist. It sits above policy evaluation rather than inside it.

That separation exists because the failure mode is common and silent. One policy edit, one misapplied template, or one snippet copied from a tutorial can expose every object in a bucket. Rather than rely on every policy being correct forever, you add a control that makes a public grant impossible regardless of what the policy says. The four settings - block public ACLs, ignore public ACLs, block public bucket policies, restrict public buckets - are deliberately redundant, covering new grants and existing ones.

**Universal storage checklist:**

1. Deny public access by default.
2. Encrypt at rest and in transit.
3. Log access.
4. Auditing: who can change the policy itself?
5. Versioning and deletion protection for ransomware resilience ([05](./05-security-foundations-part-2-governance.md)).

Item 4 is the one people skip. If an attacker can call `PutBucketPolicy`, they can undo every other control here, including logging. The identity that can change storage policy should be small, monitored, and separate from the identity that uses the data.

---

<a id="infrastructure-as-code"></a>

## 7. Understand the concept of Infrastructure as Code

IaC means describing infrastructure in files (Terraform, CloudFormation, Bicep, Pulumi) rather than clicking in a console.

The security argument is not "files are nicer." It is that a file can be reviewed before it takes effect, tested in a pipeline, versioned with the application, and compared against reality. A console change has none of those properties.

### Declarative versus imperative

An **imperative** script says "create a bucket, then create a policy, then attach it." Run it twice and you may get two buckets or an error. A **declarative** configuration says "there should exist a bucket with these properties"; the tool reads current state, computes the difference, and makes the smallest set of calls to close the gap. That is **idempotence**: repeated runs converge on the same result, and the computed difference is a review artifact.

Terraform, CloudFormation, Bicep, and Pulumi's desired-state mode are declarative. A shell script full of `aws` commands is imperative. Both can be secure; only the declarative one can show you what it is about to change.

### State files

Terraform keeps a **state file** mapping each configured resource to the real resource, without which it cannot tell whether a bucket already exists.

The state file is also a security problem. It contains **attribute values**, including values marked sensitive - a generated database password is stored in plaintext because Terraform needs it to compare later. It contains **resource identifiers and structure**, a map of your environment for anyone who reads it. And it is **authoritative**: anyone who can edit it can make Terraform believe a resource exists, or ignore one that does.

Controls: a remote backend with encryption at rest, access limited to the pipeline role, state locking so two applies cannot race, and never a state file in Git. If state has ever been committed, treat any secret in it as exposed.

### Plan and apply

The workflow is refresh, diff, plan, approve, apply. The **plan** is the security artifact: it lists every resource to be created, changed, or destroyed. A plan that destroys a database or replaces a logging configuration should be read line by line.

Two habits matter. Review the plan that will actually be applied, not one generated from a different branch. And be suspicious of `-target`, which applies a subset and can leave the rest inconsistent for the next full apply to "fix."

### Drift

**Drift** is the difference between configuration and reality, usually caused by someone changing something in the console during an incident. It is dangerous because the next apply silently reverts the change, or because the change persists and the configuration becomes a lie reviewers trust.

Detect it by running a plan on a schedule and alerting on a non-empty diff, or by using provider configuration tracking. The cultural fix matters more: if the console is the only fast way to fix an outage, people will use it. Give them a fast, reviewed path through code instead.

### Modules and policy as code

**Modules** package reusable infrastructure. They enforce consistency and they are a supply chain: a module can create IAM roles, open network paths, and change defaults. Pin versions to a tag or commit, prefer verified or internally maintained modules, and read the IAM and network resources a module creates before adopting it, because its defaults become yours.

**Policy as code** turns rules into executable checks: OPA/Conftest, Sentinel, Checkov, trivy config, and the providers' own engines (AWS Config rules, Azure Policy, GCP (Google Cloud Platform) organization policies). Checks run in the pipeline and fail the build, or run continuously against deployed resources.

What do `checkov` and `trivy config` actually check? They parse the configuration and match it against a library of known-insecure patterns without deploying anything: an S3 bucket with no public access block, a security group allowing `0.0.0.0/0` on port 22, an IAM policy with `Action: "*"` on `Resource: "*"`, an unencrypted volume, a database with no backup retention, a load balancer without access logs. They are fast, deterministic, and useful as a floor.

Their limits matter as much. They cannot know your intent, so a deliberately public bucket is a false positive. They cannot see values computed at apply time from variables or data sources, so a name assembled from a variable may hide which bucket is affected. They do not see runtime state, so a manually created public bucket is invisible. A clean scan is absence of known patterns, not evidence of security.

Example Terraform snippet with a deliberately safe default:

```hcl
# The bucket. Current provider versions create it private, but "private by
# default" is a starting state, not a guarantee: nothing here prevents a
# later policy change from exposing it.
resource "aws_s3_bucket" "logs" {
  bucket = "my-lab-logs"
}

# The guardrail. This is the resource that makes the intent enforceable:
# the API rejects public ACLs and public policies, so a future mistake
# fails loudly instead of silently exposing data.
resource "aws_s3_bucket_public_access_block" "logs" {
  bucket                  = aws_s3_bucket.logs.id
  block_public_acls       = true   # reject new public ACLs
  block_public_policy     = true   # reject a policy granting Principal "*"
  ignore_public_acls      = true   # ignore public ACLs that already exist
  restrict_public_buckets = true   # cut off existing public policies
}

# Still missing, and a scanner will say so: versioning, encryption with a
# customer-managed key, and access logging to a separate account.
# Add them before this bucket holds anything real.
```

Scan IaC with `checkov`, `trivy config`, or provider-native policy tools before deploy. The plan for this configuration looks roughly like this, and the useful habit is reading the `+` lines rather than the summary:

```text
Terraform will perform the following actions:

  # aws_s3_bucket_public_access_block.logs will be created
  + resource "aws_s3_bucket_public_access_block" "logs" {
      + block_public_acls       = true
      + block_public_policy     = true
      + ignore_public_acls      = true
      + restrict_public_buckets = true
      ...   # excerpt: remaining resource blocks omitted
    }

Plan: 2 to add, 0 to change, 0 to destroy.
```

**Gotcha:** IaC does not make infrastructure secure, it makes it **reproducible**. A template that opens a security group to the world reproduces that exposure in every environment, and passes review because it looks intentional.

---

<a id="concept-of-cloud-security"></a>

## 8. Understand the concept of security in the cloud

A working mental model:

```text
Identity → Permission → Network path → Data → Logs
```

The order is not arbitrary. Each stage can stop a request on its own, and a request must pass all of them to reach data.

### One request, traced

A user opens an invoice PDF in a web application running on a virtual machine in a private subnet.

1. **Identity.** The user authenticated through the company identity provider, and the application holds a session for them. Separately, the application runs as an instance role and uses that role - not the user's credentials - to talk to storage. Two identities are in play, and conflating them is a common design error.
2. **Permission.** The application calls `s3:GetObject` on `arn:aws:s3:::acme-invoices/2026-03.pdf`. The role's identity policy allows `s3:GetObject` on `arn:aws:s3:::acme-invoices/*`, the bucket policy has no explicit deny, and no service control policy blocks it. Because the object uses a customer-managed key, the role also needs `kms:Decrypt` on that key - a second permission that is easy to forget and produces a confusing error when missing.
3. **Network.** The instance sits in a private subnet with no internet route and reaches S3 through a gateway VPC endpoint whose policy allows that bucket. Without the endpoint the request would need a NAT gateway, changing both cost and egress path.
4. **Data.** S3 decrypts the object with the key and returns the bytes, and the application streams them to the user. Encryption protected the disk; it did not decide whether this read was allowed.
5. **Logs.** A CloudTrail data event records the `GetObject` with the role, key, and source IP, if data events are enabled. Flow logs record the connection to the endpoint. The application logs the request ID and invoice ID. KMS records the `Decrypt`.

Break one stage and the symptom changes. Remove the permission and you get `AccessDenied`. Remove the network path and you get a timeout with no authorization error at all. Remove `kms:Decrypt` and you get a KMS error that looks nothing like an S3 problem. The model is a debugging tool, not just a checklist.

### Using the model in a design review

For every data flow, ask the five questions in order:

1. Who is asking (identity, federation, service account)?
2. What are they allowed to do (policy, scope, conditions)?
3. How did they reach it (network, endpoint, public/private)?
4. What data did they touch (classification, encryption)?
5. Where is the evidence (audit log, flow log, alert)?

Then ask the two questions that find real problems. **What else can this identity reach?** A role that reads one bucket is fine; one that reads every bucket because the resource is `*` is a blast radius problem. **What happens if this stage is bypassed?** If the data is still protected, you have defense in depth. If it is exposed, a single control is holding up the design.

Map this to the shared responsibility model and you can reason about any provider. The model does not change between AWS, Azure, and GCP (Google Cloud Platform) - only the names of the services that implement each stage.

### Cloud logging and retention

Cloud logs come in four kinds, and an investigation usually needs all four:

| Kind | Answers | Examples |
| --- | --- | --- |
| Control plane | Who changed what | CloudTrail, Activity Log, Admin Activity logs |
| Data plane | Who read or wrote which object | S3 data events, Data Access logs |
| Network | Who connected to what | VPC Flow Logs, NSG flow logs |
| Application | What the code did | Application logs, traces, invocation logs |

Retention is a cost decision with a security consequence. Hot storage is expensive, so teams keep thirty or ninety days hot and archive the rest. The trap is that attacker dwell time is often measured in months, so a seven-day window is not an investigation window - it is a window that tells you the attacker was patient. Set retention from "how far back would I need to look to find the first action?" and archive control plane logs to an immutable store in a separate account, where the compromised identity cannot delete them.

### Incident response in the cloud

Cloud IR keeps the phases from [07](./07-defensive-security-part-3-incident-response-and-intel.md) - identify, contain, eradicate, recover, learn - but the mechanics differ in three ways.

**You cannot image a serverless function.** There is no disk and no stable host. Evidence comes from API logs, the deployment version that ran, traces, and the platform's records. For a virtual machine you can snapshot the volume, and that snapshot is a real forensic artifact.

**Containment is an API call.** You revoke a session, disable an access key, detach a role, apply a quarantine security group with no ingress or egress, or disable a KMS key. Each is fast, which is good, and each is visible to the attacker, which is not. Preserve logs and snapshot what you can **before** you revoke, or the attacker disappears with the evidence.

**The provider holds part of the evidence.** Host telemetry and some network metadata sit inside their scope, and requesting it has a process and a delay - another reason to have your own logging in place first.

A workable order: confirm the identity involved, preserve logs and snapshots, contain by revoking that identity, then hunt for everything else it touched using the audit log. That last step is where the model pays off, because you already know which stages to query.

---

## Containers and Kubernetes

A container shares the host kernel (see [02](./02-operating-systems-and-virtualization.md)), so the container boundary is a configuration boundary. Kubernetes adds an API server, RBAC, service accounts, and a scheduler. The cluster is only as safe as its API server and its nodes.

Common failures:

- **Privileged containers and `hostPath` mounts.** Host filesystem access is node compromise.
- **Default service-account tokens** mounted into pods that do not need them, sometimes with broad RBAC.
- **Unauthenticated API server or kubelet** (kubelet port 10250 with anonymous access enabled).
- **Secrets in etcd without encryption at rest.** Secrets are base64-encoded, not encrypted, by default.
- **No network policies.** Every pod can reach every other pod.
- **Root containers from untrusted images.**

Controls: the Pod Security Standards `restricted` profile, `runAsNonRoot`, read-only root filesystems, least-privilege RBAC with periodic audit, token automount disabled where unused, admission policies (OPA Gatekeeper or Kyverno), default-deny network policies, image signing and scanning, and encryption at rest for etcd. Check a service account's effective rights with `kubectl auth can-i --list --as=system:serviceaccount:<namespace>:<name>`.

---

### Container hardening checklist

*Concept only: no lab. Read it once, then apply it in your own lab or project.*

- Run as a non-root user, and drop Linux capabilities the app does not need.
- Use a minimal base image, pin its version or digest, and rebuild when it has patches.
- Do not mount the Docker socket or host paths into the container; a container with either can often control the host.
- Set read-only root filesystems and resource limits where the app allows.
- Scan images in CI, and block builds that include known-exploited critical CVEs.
- Keep secrets out of image layers; inject them at runtime from a secrets store.

## Software supply chain: dependencies, provenance, and signing

Your software is assembled from code you did not write: dependencies, build tools, CI runners, and base images. Attacks land at each link: **dependency confusion** (a public package with the name of your private one), typosquatted packages, maintainer account takeover, and a tampered build system (the 2020 SolarWinds incident is the standard example).

- **SBOM (Software Bill of Materials)** (CycloneDX or SPDX (Software Package Data Exchange)): a machine-readable component inventory. It answers "are we affected by this library?" in minutes. It does not prove the components are safe or unmodified.
- **Provenance:** a signed statement of how an artifact was built (builder, source revision, inputs). SLSA (Supply-chain Levels for Software Artifacts) v1.0 build levels: Level 1, provenance exists (it may be unsigned); Level 2, a hosted build platform generates and signs it; Level 3, a hardened platform isolates each build from the others and from tampering. Level 0 means no guarantee.
- **Signing and verification:** sign artifacts (Sigstore's cosign supports keyless signing bound to an OIDC identity) and verify both the signature and the expected identity before deployment.
- **Pinning:** lock dependency versions with hashes, and allowlist internal package names in your registry so public packages cannot shadow them.

Limit: a valid signature proves who signed, not that the source was safe.

---

## Secrets: design, rotation, and leaks

Secrets are credentials, tokens, and keys. Prefer workload identity: short-lived tokens issued at runtime, so no long-lived key sits in a file or variable. Keep remaining secrets in a secrets manager with access logging and least-privilege scopes. Rotate on a schedule and when personnel change, and test that rotation does not break consumers.

On exposure, assume compromise. Revoke first, then investigate: check audit logs for use between the leak and the revocation. Rewriting git history removes the file, not the secret, because clones and forks keep it.

---

---

## Attack and incident scenarios

Each scenario gives an attack chain, the logs that show it, and a response. Run them only in an account you own and can delete.

### AWS: leaked access key to policy escalation

1. An access key for an IAM user lands in a public repository.
2. The attacker confirms who the key belongs to with `aws sts get-caller-identity`.
3. They list the user's permissions and find `iam:CreatePolicyVersion`.
4. They create a policy version granting `*` and make it the default. The user now has administrator rights.

Detect: CloudTrail `CreatePolicyVersion` and `SetDefaultPolicyVersion` events from an unfamiliar address or user agent, followed by activity no normal user performs. Respond: set the key inactive (`aws iam update-access-key --status Inactive`), delete unexpected policy versions, review every action taken with the key since its first possible exposure, look for new users, roles, and keys the attacker created, then rotate.

### Azure: service principal secret to Key Vault

1. A client secret for an app's service principal sits in a CI variable that a contractor can read.
2. The attacker signs in as the service principal (`az login --service-principal`).
3. The principal holds a role that lets it add credentials to another, more privileged application.
4. The attacker adds a credential to that application and uses it to read secrets from Key Vault.

Detect: Entra ID audit events for adding service principal credentials; sign-in logs for the principal from new locations; Key Vault diagnostic logs showing secret reads outside the normal application pattern. Respond: disable the service principal, remove credentials added since the exposure window, rotate every secret it could read, review role assignments, and move the workload to a managed identity so no secret exists to leak.

### GCP: committed service account key to project IAM change

1. A service account JSON key is committed to a repository.
2. The attacker authenticates with `gcloud auth activate-service-account --key-file=<file>`.
3. The account holds a project IAM administration role, so it adds an `Owner` binding for an account the attacker controls.

Detect: Cloud Audit Logs Admin Activity events for `SetIamPolicy` on the project, and key-use events for the service account from unexpected addresses. Respond: delete the key (`gcloud iam service-accounts keys delete`), revert the added binding, review audit logs for the exposure window, and enforce the organization policy that blocks service account key creation (`iam.disableServiceAccountKeyCreation`) so the next key cannot be created at all.

---

**Previous:** [Part 2](./08-cloud-security-part-2-serverless-and-deployment.md) · **Next:** [Chapter labs and checklist](./08-cloud-security.md)
