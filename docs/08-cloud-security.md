# 08 - Cloud Security

[Previous: 07 Defensive Security](./07-defensive-security.md) · [Guide home](../README.md) · [Next: 09 Programming for Security](./09-programming-for-security.md)

> Topic: **Cloud Skills and Knowledge**

Cloud breaches are usually not exotic zero days. They are public buckets, over-permissioned identities, exposed keys, and misconfigured networks. This chapter is about those failures.

That is not a coincidence. In a data center an attacker has to cross a firewall, find a host, and exploit software. In the cloud they use the same authenticated API calls your engineers use. There is no wall, only permissions. Almost every cloud incident is a story about an identity that could do more than it should, or a resource that more people could reach than intended.

---

## Why it matters

Most new applications are deployed to cloud or cloud-adjacent infrastructure. If you understand identity, networking, and logging from chapters [03](./03-networking-knowledge.md) and [05](./05-security-foundations.md), you already have 70% of cloud security. The rest is learning who owns which control.

That is the actual skill. A cloud environment is a contract with a precise division of labor, and most cloud mistakes are mistakes about that division: patching what the provider already patches, or assuming they patch what they never agreed to touch. Once you can point at a component and say "mine" or "theirs" without hesitating, you can review a design on a provider you have never used.

---

## Parts

This chapter is split into 3 parts. Read them in order. The hands-on labs, common mistakes and checklist stay on this page.

| Part | Covers |
| --- | --- |
| [Part 1 - Services and models](./08-cloud-security-part-1-services-and-environments.md) | sections 1-2: service models and cloud deployment models |
| [Part 2 - Serverless and deployment](./08-cloud-security-part-2-serverless-and-deployment.md) | sections 3-5: serverless, deployment flow, provider environments |
| [Part 3 - Storage, IaC and cloud-native](./08-cloud-security-part-3-storage-iac-and-cloud-native.md) | sections 6-8: storage, infrastructure as code, security in the cloud, containers, supply chain, secrets, scenarios |

---

## Hands-on labs

Labs run in **your own account** and can cost money if you forget to clean up. Set billing alarms, use a throwaway account, and run each lab's teardown step before you stop.

### Lab 8.1 - IAM least privilege

*Status: untested. Steps are written from the docs and have not been run.*

1. Create a test user with only `AmazonS3ReadOnlyAccess` (or equivalent).
2. Try to list EC2 (Elastic Compute Cloud) instances - it should fail.
3. Add a policy allowing one action on one resource, then retest.
4. Review the access advisor / last-used data and remove unused permissions.

**Deliverable:** before/after policy JSON and a short note on least privilege.

**What good looks like:** you can explain step 2 in terms of the evaluation order, and your final policy names a specific resource ARN (Amazon Resource Name) rather than `*`.

<a id="lab-82-public-bucket-audit"></a>

### Lab 8.2 - Public bucket audit

*Status: untested. Steps are written from the docs and have not been run.*

1. Create a bucket with default settings.
2. Use the provider's console/CLI to check its public access configuration.
3. Deliberately loosen it in the lab, then use a scanner (`ScoutSuite`, `Prowler`, or provider config rule) to find it.
4. Fix and verify. Never do this with real data.

**What good looks like:** you can name the setting you changed, the control that detected it, and whether public access block would have prevented the change or only detected it.

<a id="lab-83-cloudtrail--audit-log-investigation"></a>

### Lab 8.3 - CloudTrail / audit log investigation

*Status: untested. Steps are written from the docs and have not been run.*

1. Enable audit logging for your account.
2. Perform actions: create user, change policy, start instance.
3. Search the log for `CreateUser`, `PutUserPolicy`, `RunInstances`.
4. Write a timeline like the IR exercise in [07](./07-defensive-security-part-3-incident-response-and-intel.md).

**What good looks like:** a UTC timeline with source IPs and the identity behind each call, plus one sentence on what the log does not tell you.

### Lab 8.4 - SSRF and metadata service (lab only)

*Status: untested. Steps are written from the docs and have not been run.*

The metadata endpoint `169.254.169.254` exists only on cloud instances; a laptop VM has no such endpoint. On a cloud instance you control, demonstrate that `curl http://169.254.169.254/latest/meta-data/` returns instance metadata. Then enable IMDSv2 (AWS) or equivalent and show the difference. This ties directly to [SSRF](./06-offensive-security-part-1-attacks-and-web.md).

**What good looks like:** you can explain why the plain `curl` fails after IMDSv2 is enforced, and what an attacker would need to bypass it.

<a id="lab-85-cloudgoat-scenario"></a>

### Lab 8.5 - CloudGoat scenario

*Status: untested. Steps are written from the docs and have not been run.*

Run a [CloudGoat](https://github.com/RhinoSecurityLabs/cloudgoat) scenario in a dedicated throwaway account with billing alarms, and destroy the deployment when finished. Check the repository's recent commits first, and confirm it still works with current providers. Document the misconfiguration exploited and the fix. This is a portfolio-grade artifact for [11](./11-capstone-projects.md).

**What good looks like:** the write-up names the permission or configuration that enabled the escalation, not just the tool that exploited it.

---

## Common mistakes

- Assuming the provider handles all security in SaaS/PaaS/IaaS equally.
- Using root/admin accounts for daily work.
- Long-lived access keys checked into Git.
- Leaving audit logging off and then wondering "what happened?"
- Treating cloud networking like an on-prem flat LAN.
- Forgetting cost controls during labs.
- Trusting a policy review instead of enabling public access block.
- Granting `iam:PassRole` without asking which roles can reach which services.
- Assuming encryption at rest prevents unauthorized reads. It prevents disk theft, not authorized API calls.
- Treating a clean IaC scan as evidence that the deployed environment is clean.
- Keeping audit logs in the account they describe, where a compromised administrator can delete them.

---

## Checklist

- [ ] Understand the Concept of Security in the Cloud
- [ ] Understand the differences between cloud and on-premises
- [ ] Understand the concept of Infrastructure as Code
- [ ] Understand the Concept of Serverless
- [ ] Understand the basics and general flow of deploying in the cloud
- [ ] SaaS, PaaS, IaaS
- [ ] Private, Public, Hybrid
- [ ] AWS
- [ ] GCP (Google Cloud Platform)
- [ ] Azure
- [ ] S3
- [ ] Dropbox
- [ ] iCloud
- [ ] Box
- [ ] OneDrive
- [ ] Google Drive

**Self-test:** [Appendix G](./appendix-g-self-test.md) has questions for this chapter.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [NIST SP 800-145, cloud computing definition](https://csrc.nist.gov/pubs/sp/800/145/final)
- [AWS shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/)
- [Azure shared responsibility](https://learn.microsoft.com/azure/security/fundamentals/shared-responsibility)
- [Google Cloud shared fate](https://cloud.google.com/architecture/framework/security/shared-responsibility-shared-fate)
- [Kubernetes Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [SLSA (Supply-chain Levels for Software Artifacts) specification v1.0](https://slsa.dev/spec/v1.0/levels)
- [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks)

---
