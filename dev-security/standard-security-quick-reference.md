# Security Quick Reference

**Document Title:** Security Quick Reference\
**Document Type:** Standard\
**Version:** 3.4.0\
**Date:** 2027-01-02\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`dev-security/standard-security-baseline-and-standards-reference.md`](standard-security-baseline-and-standards-reference.md), [`dev-security/standard-developer-security-requirements.md`](standard-developer-security-requirements.md), [`dev-security/standard-devops-security-requirements.md`](standard-devops-security-requirements.md), [`security/standard-authentication-and-password-management.md`](../security/standard-authentication-and-password-management.md), [`ai/standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md)\
**Classification:** Public\
**Category:** Developer Security\
**Review Frequency:** 6 to 12 months and upon material threat, regulatory, or framework change\
**Repository Path:** [`dev-security/standard-security-quick-reference.md`](standard-security-quick-reference.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This quick reference condenses the most common development security questions into one page: the prohibitions and their exception requirements, the authentication, data-handling, secrets, environment, pipeline, and encryption rules, and the pre-production checklists, each pointing back to the governing standard or procedure. It is the first stop for developers, DevOps practitioners, and platform engineers; when the answer is not here, the relevant standard and then the security team are the next stops.

---

## 1. How to use this document

If you are unsure whether something is allowed, check this guide first. If the answer is not here, check the relevant standard: Developer Security Requirements (for developers), DevOps Security Requirements (for pipeline/platform engineers), or the Production Security Requirements Standard (for operations). If still unclear, ask the security team before proceeding.

**When in doubt: stop, ask, document.**

---

## 2. NEVER do these things

Prohibited by default. Most carry no exception path at all; where a row is exceptionable, the exception is granted ONLY in advance through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions) or the specific approval the row names, never by unilateral action.

| # | Prohibition | Why |
| --- | --- | --- |
| 1 | Put a secret, credential, API key, token, or password in source code or a config file in version control | Exposed to everyone with repository access and persists in git history forever. |
| 2 | Copy production data to Test or Dev | Breaches data governance policy everywhere and, for personal data, can breach the privacy law that applies, for example PIPEDA or Quebec Law 25. Documented masking process required. |
| 3 | Use NTLMv1 anywhere | Prohibited. Cannot be used in any environment. |
| 4 | Deploy to production from a local script or developer workstation | All production deployments go through the approved pipeline with gates and approval. |
| 5 | Make a manual production change outside a declared incident | All production changes require a documented change request, CAB review where applicable, and pipeline execution. Manual changes leave no audit trail and introduce untracked drift. |
| 6 | Give a service account Domain Admin or equivalent permanent elevated membership | Minimum required permissions only. |
| 7 | Use SAMAccountName-only authentication in new code | LDAPS and UPN/SSO are the required patterns. |
| 8 | Use MD5, SHA-1, RC4, 3DES, SSL, or TLS 1.0/1.1/1.2 | All deprecated. AES-256, SHA-512 or BLAKE2b-512 for integrity hashing, and for TLS only version 1.3 or stronger. For 3DES in an old IPsec tunnel, the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets the only way to an exception. |
| 9 | Send personal or Confidential data to an external AI service (also a provider's model in the organization's own cloud account) without a data processing agreement and CIO approval (personal data never to an [AI coding assistant](guideline-ai-coding-assistant-security.md)), or Restricted data except as DATA-SEC-01 of the [AI and Agentic Development Security Standard](../ai/standard-ai-and-agentic-development-security.md) allows | Violates privacy law and organizational policy. |
| 10 | Bypass a pipeline security gate | Gates exist for a reason. Disable nothing without approval per the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) §4.2.2 pathway (CISO co-approval, or in an area of the CISO that of the CISO's superior). |
| 11 | Reimage or modify a system you suspect is compromised | Preserve evidence. Alert the security team first. |
| 12 | Use `:latest` as a container image tag in Test or Production | Production pins by digest; specific version tags only in non-production. |
| 13 | Create a shadow IT system or unapproved cloud resource | All resources must be under organizational governance and in approved cloud environments. |
| 14 | Store IaC state locally or in version control | Remote state backend with versioning and access logging only. |
| 15 | Leave a self-signed certificate in production | CA-issued certificate required. Internal PKI for internal services; an approved external CA for external-facing services. |
| 16 | Process personal data in a new or overhauled system without completing a Privacy Impact Assessment | Mandatory in this library everywhere, and by law in some places, for example under Quebec Law 25. |
| 17 | Put any secret in a workflow configuration file that is tracked in version control | Configuration files in source control are exposed to everyone with repository access. |
| 18 | Hardcode a personal email address as an error notification or approval recipient | When that person leaves, every alert silently fails. |
| 19 | Route production automation traffic to a test workflow endpoint or a disabled workflow | Routes to test endpoints serve wrong responses. Routes to disabled workflows cause silent data loss. |
| 20 | Use unapproved platforms or non-compliant hosted services for production data | Unapproved platforms are ungoverned. Non-compliant hosting may violate applicable cross-border transfer or data-residency requirements. |
| 21 | Run an automation platform host on an EOL runtime | Runtime stability and security patches are not guaranteed after EOL. |
| 22 | Hardcode an entity identifier (customer ID, account ID, tenant identifier) in workflow code | Hard to maintain, breaks multi-tenancy, and is a source of silent data errors. Use configurable parameters. |
| 23 | Store authentication tokens in browser local storage in a web application | Local storage is accessible to any JavaScript in the browser context. Vulnerable to XSS-based token exfiltration. |
| 24 | Modify a production workflow that is a critical financial or operational gate without CIO approval and a formal risk assessment | Any latency or logic change to a financial approval or operational gate carries direct financial exposure. |
| 25 | Use wildcard CORS origins (`origins: "*"`) in any production API, web app, or automation platform HTTP trigger | Wildcard CORS allows any origin to make credentialed requests. Use an explicit allow-list only. |
| 26 | Download or save corporate data to local device storage or personal cloud storage | Violates acceptable use policy and remote working security standard. Corporate data must stay in company-managed storage. |
| 27 | Connect unapproved USB drives or external storage to company devices | Exceptions require approval per the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) §4.2.2 pathway (CISO co-approval, or in an area of the CISO that of the CISO's superior). |
| 28 | Promote to production without an approved change record | Every production change requires a documented, approved change request. An Emergency change is authorized by the CIO or equivalent before implementation, with the change request created retrospectively within 4 hours and retrospective CAB review within 5 business days. |
| 29 | Allow a critical or high vulnerability to remain unpatched beyond its SLA | Unpatched critical vulnerabilities are an active security risk. Patch SLAs are mandatory, not targets. |

---

## 3. Authentication decision tree

**Human user accessing the system?** 
Use the enterprise IdP. MFA is mandatory; no bypass without an approved exception (Authentication Standard, Section 8).
For every privileged account, not only in Tier 0 (identity systems, PAM, PKI): phishing-resistant MFA (FIDO2 or certificate-based) required (section 5 of the [Authentication and Password Management Standard](../security/standard-authentication-and-password-management.md)). For the activation of a privileged role, no exception to MFA is possible (section 8 there), except at an old plant machine that cannot do MFA: on site only, in a locked room, logged, with an approved exception that has an end date, and never from a distance (section 4.2 of the [Privileged Access Management Standard](../security/standard-privileged-access-management.md)).

**Service-to-service call?** 
Cloud workload caller: use platform managed identity with minimum RBAC. 
Non-cloud caller: OAuth 2.0 client credentials with registered application identity. A PAM-vaulted service account with credential injection is allowed only where no alternative exists, as a documented exception (section 7 of the [Authentication and Password Management Standard](../security/standard-authentication-and-password-management.md)). 
Either way: no hard-coded credentials. No shared secrets.

**Directory integration (LDAP bind)?** 
LDAPS (port 636) only. Simple binds on port 389 prohibited. Kerberos AES-256 required. RC4 Kerberos: prohibited.

**External API / gateway integration?** 
OAuth 2.0 client credentials flow validated by IdP token validation policy at the gateway layer. Gateway subscription keys are an additional layer: not the sole mechanism.

---

## 4. Data classification: what to do

| Classification | Encryption at Rest | Encryption in Transit | Who Can Access | Can It Leave the Primary Region? |
| --- | --- | --- | --- | --- |
| Public | Required only where rule 4.7.2 of the [Information Security Policy](../security/policy-information-security.md) asks for it, for example for AI and model data, backup media, or portable devices; otherwise good practice | Required, inside and outside the organization: TLS 1.3 (HTTPS for web) or another method that the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) allows | Anyone | Sharing: yes. Hosting: only through the non-default hosting exception process in section 6 of the [Security Baseline Standard](standard-security-baseline-and-standards-reference.md) |
| Controlled | Required, wherever it is stored (rule 4.7.2 of the [Information Security Policy](../security/policy-information-security.md)) | Required, inside and outside the organization: TLS 1.3 or another method that the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) allows | Employees, contractors, and external recipients under appropriate context | Sharing: yes. Hosting: only through the non-default hosting exception process in section 6 of the [Security Baseline Standard](standard-security-baseline-and-standards-reference.md) |
| Internal | Required, wherever it is stored (rule 4.7.2 of the [Information Security Policy](../security/policy-information-security.md)) | Required, inside and outside the organization: TLS 1.3 or another method that the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) allows | Employees and approved contractors | Sharing: yes, with appropriate controls. Hosting: only through the non-default hosting exception process in section 6 of the [Security Baseline Standard](standard-security-baseline-and-standards-reference.md) |
| Confidential | Required. AES-256 minimum. | Required, inside and outside the organization: TLS 1.3 or another method that the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) allows | Authorized personnel on a need-to-know basis | Requires the non-default hosting exception process in the [Security Baseline Standard](standard-security-baseline-and-standards-reference.md) (risk assessment, approval per the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) §4.2.2 risk-tier pathway, Legal sign-off) |
| Restricted | Required. AES-256. Key stored as section 5.3 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets. | Required, inside and outside the organization: TLS 1.3 or another method that the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) allows | Named individuals only. PAM-controlled access where applicable. | Prohibited except via the non-default hosting exception process in the [Security Baseline Standard](standard-security-baseline-and-standards-reference.md) (risk assessment, approval per the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) §4.2.2 risk-tier pathway, Legal sign-off) with documented justification |

If you are unsure what classification applies, classify one level higher until clarified.

---

## 5. Secrets management reference

| Where Are You Working? | Approved Store |
| --- | --- |
| Cloud workloads | Platform secrets management service (key vault) via managed identity |
| On-premises application | PAM vault (credential injection, no password reveal) |
| CI/CD pipeline | CI/CD platform service connections or equivalent pipeline secrets mechanism |
| Application configuration | Secrets reference in configuration, not the secret value |
| Automation workflows | Platform-native secrets management references. Never in config files tracked in version control. |
| API gateway named values | Secrets-management-backed values only. Never hardcoded plain text in gateway policies. |
| Developer local testing | Secrets management service, in the developer's own isolated vault there. Never in a local file, such as a `.env` file, and never in source code. Section 5 of the [Developer Security Requirements](standard-developer-security-requirements.md) says how. |

Secret rotation must work without a code deployment. If rotating requires a deployment, the secrets management design is wrong.

---

## 6. Environment rules

| Transition | Allowed? | Gate |
| --- | --- | --- |
| Dev → Test | Yes | Merge + pipeline gates pass + acceptance-into-service gate (security and functional sign-off; section 4.1 of the [DevOps Security Requirements](standard-devops-security-requirements.md)) |
| Test → Prod | Yes | Acceptance-into-service gate + change approval per change class (see the change type table below) + manual pipeline approval |
| Prod → Dev or Test | Never | Back-promotion prohibited |
| Production data → Test | Never | Masking/synthetic data only |
| Production data → Dev | Never | N/A |

Access in Dev: normal access, limited blast radius. 
Access in Test: elevated review. Security team can be consulted. 
Access in Prod: PAM only. Time-bound. Session recorded. Alert fires.

---

## 7. CI/CD pipeline gate summary

Every pipeline touching Test or Production must include these checks in order. The pipeline fails and stops on every finding that a line below names (section 2.2 of the [DevOps Security Requirements](standard-devops-security-requirements.md)). A tracked issue alone opens no gate. What the policy allows as an exception needs the approval in row 10 of section 2, in advance; for a secret in the code there is none.

1. Secret scanning: fail on any secret detected
2. SAST: fail on Critical/High
3. SCA (dependency scan): fail on Critical CVE; fail on High CVE too, which must be fixed within the mandatory 14 days (section 9); a production release before the fix requires formal risk acceptance, and that acceptance does not extend the 14 days
4. Container image scan (if containers used): fail on Critical CVE in image
5. IaC scan (if IaC present): fail on Critical misconfiguration
6. Licence check: fail on unapproved copyleft licence
7. Runtime EOL check: fail on deployment to EOL runtime version
8. SBOM generation (production builds only): must generate and archive
9. Manual approval gate (production deployments): human approval required

---

## 8. Change management: quick reference

| Change Type | Approval | CAB Review |
| --- | --- | --- |
| Standard (pre-approved, low-risk) | Team lead | No |
| Normal | Delegated authority (typically the IT Operations Manager; section 1 of the [Change Management and Configuration Control Procedure](../operations/procedure-change-management-and-configuration-control.md)) | Yes |
| Emergency | CIO or equivalent | Retrospective within 5 business days |
| High-risk (identity, PAM, PKI, production network, firewall rule bases, security monitoring) | CISO and CIO (joint approval) | Yes |

Every CAB-reviewed change must include a tested rollback plan, unless deferral is not operationally feasible, the rollback plan cannot be fully tested before the change window, and the CAB approves documented compensating controls (change management procedure section 6). Any manual change made during a declared incident must be codified in IaC within 24 hours; a permanent change resulting from an emergency change is submitted within 5 business days under its own change class.

---

## 9. Patch and vulnerability SLA: quick reference

This table restates, for quick lookup, the authoritative remediation SLAs owned by [`security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md) section 2 (the single source of truth); on any discrepancy that procedure governs.

| Severity | SLA |
| --- | --- |
| Emergency (any CVSS; CISA KEV listed or credible equivalent intelligence establishing active exploitation) | Takes precedence over CVSS tiers: 24 elapsed hours from first confirmation and assignment if already applicable then, and that step is due within 24 elapsed hours, so 48 at most in all (that procedure's section 3.1); later reclassification uses section 2's clock and retains any earlier deadline |
| Critical (CVSS 9.0 to 10.0) | 24 hours if actively exploited; 72 hours if publicly disclosed with a proof-of-concept available and not actively exploited; 7 days otherwise. A finding not under active exploitation is confirmed and assigned within 48 elapsed hours after it has reached the organization or was rated Critical later; otherwise its time starts by itself at the end of these hours |
| High (CVSS 7.0 to 8.9) | 14 days |
| Medium (CVSS 4.0 to 6.9) | 30 days |
| Low (CVSS 0.1 to 3.9) | 90 days or next maintenance window |

These are mandatory SLAs, not targets. Critical findings trigger immediate alert regardless of exploitation status.

---

## 10. Encryption algorithm cheatsheet

| Use Case | Use This | Not This |
| --- | --- | --- |
| Encrypting data at rest | AES-256-GCM; for whole disks and volumes, and for the encryption built into a managed phone or tablet, also AES-256 in XTS mode, and for wrapping keys also AES-256 in KW or KWP mode (conditions, and limits for AI and model data and card numbers: the At Rest row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md)) | Any other mode without authentication; DES, 3DES, RC4, Blowfish |
| Encrypting data in transit | TLS 1.3 (or stronger), or SSH 2.0 (or stronger) or IPsec as the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets | TLS 1.2, TLS 1.1, TLS 1.0, SSL anything |
| Hashing for integrity | SHA-512, BLAKE2b-512 (an externally mandated digest format keeps its own algorithm for interoperability only, per the Encryption and Key Management Policy) | MD5, SHA-1 |
| Hashing passwords | Argon2id (preferred), scrypt or PBKDF2-HMAC (SHA-512 or SHA-256), each only under the conditions and minimum parameters in the Password-based encryption row of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md), section 6 | bcrypt in new systems, and in existing systems after the deadline in that row; PBKDF2 with SHA-1; MD5, SHA-1, SHA-256 or any other general-purpose hash used alone, salted or not; plain text |
| Asymmetric encryption | New keys and certificates: RSA-4096, EC P-384 or stronger. New P-256 or Ed25519 keys only where a device chip or a program offers nothing stronger, each exception written down by name with an end date. Under an exception, Ed25519 is used for signatures only, not for certificates, and only in a module whose validation covers it. Every P-256 and Ed25519 key is replaced by 31 December 2027, unless a written risk decision says otherwise. The short-lived P-256 keys that TLS, SSH, or IPsec makes for one connection (connection keys) stay allowed until that date, without an exception by name. The roadmap's rules on new systems and on fallback still apply. P-256 or Ed25519 may stay as the classical half of an approved hybrid: P-256 with ML-KEM or ML-DSA, Ed25519 only for signatures, with ML-DSA. X25519 stays allowed only as the classical half of an approved hybrid key exchange with ML-KEM. RSA-2048 already in use stays until it is retired. Section 6 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets all of this | New keys and certificates below RSA-4096 or EC P-384, Ed25519 included, apart from the exceptions, connection keys, and hybrids named here |
| Key exchange | ECDHE (approved protocols: [Approved Key-Agreement Protocols Register](../security/register-approved-key-agreement-protocols.md)) | Static RSA key exchange; finite-field Diffie-Hellman (DH, DHE) |
| Signing certificates | SHA-256 RSA or ECDSA | SHA-1 |

---

## 11. Application production onboarding checklist

All of the following must be confirmed before any application onboards to a production environment.

- [ ] UPN/SSO authentication fully implemented and tested (no SAMAccountName-only dependency)
- [ ] All directory binds use LDAPS (port 636). No plain LDAP.
- [ ] All service credentials in platform secrets management service or PAM vault. No hard-coded credentials.
- [ ] SAST, SCA, and secret scanning passing in CI/CD pipeline.
- [ ] Threat model documented and reviewed.
- [ ] Data flow documentation produced.
- [ ] Privacy Impact Assessment completed where personal data is processed.
- [ ] Database deployed in an isolated network segment with no direct internet access.
- [ ] SBOM generated and archived for the production build.
- [ ] Integration endpoints documented and firewall/ACL rules approved.
- [ ] Application service owner entry populated in the application registry.

---

## 12. Production go-live security checklist

Evidence required for all of the following before any system promotes to production.

- [ ] Trust configuration: domain trust filtering, selective authentication, and Kerberos-first confirmed
- [ ] NTLM audit: no NTLMv1; NTLM fallback restricted
- [ ] Tier isolation: cross-tier logon attempts denied and verified
- [ ] PAM workflow: approval, credential injection, rotation, and session recording confirmed
- [ ] Network segmentation: allow-listed flows succeed; blocked flows verified blocked
- [ ] Backup immutability: deletion blocked; restore test successful
- [ ] SIEM: critical event categories visible with correct alert routing
- [ ] Break-glass: emergency accounts functional; alerts fire on use

---

## 13. AI development minimum checklist

Before building any AI or ML feature:

- [ ] AI risk classification completed (high-impact or standard?)
- [ ] Threat model updated for AI-specific threats (prompt injection, model poisoning, adversarial inputs, tool-call manipulation)
- [ ] Training data classified and documented
- [ ] If training data contains personal data: Privacy Impact Assessment completed
- [ ] Model documentation created (model card or equivalent)
- [ ] Adversarial attack analysis conducted (reference: OWASP LLM Top 10, MITRE ATLAS)
- [ ] Model artefacts signed and checksummed
- [ ] Output validation implemented (AI output treated as untrusted input to downstream systems)
- [ ] Monitoring for model drift and anomalous outputs configured in SIEM
- [ ] AI acceptable use compliance confirmed (data sent to external AI services or APIs meets row 9 of section 2 and DATA-SEC-01)
- [ ] Open model risk assessment completed if using a public pre-trained model
- [ ] If using an AI service unavailable in the primary cloud region: data residency exception initiated before project begins

---

## 14. Automation workflow deployment checklist

Before any automation workflow deploys to production:

- [ ] Workflow configuration files contain no plain-text secrets (automated scan confirms)
- [ ] All notification and approval recipients are distribution lists, not personal addresses
- [ ] All routing cases point to enabled, active target workflows
- [ ] No routing to test endpoints in production
- [ ] Runtime version is supported (not EOL)
- [ ] All API gateway named values are secrets-management-backed (not plain text)
- [ ] OAuth-based platform connections re-authorized within the last 90 days
- [ ] No wildcard CORS origins

---

## 15. Customer-facing and AI feature security checklist

Before any customer-facing portal, external user interface, or AI-enabled feature goes to production:

- [ ] Authentication tokens NOT stored in browser local storage (use httpOnly cookies or in-memory)
- [ ] Customer or tenant data isolation enforced server-side on every API call: not reliant on frontend claims
- [ ] External users authenticate via external identity management platform with MFA enforced
- [ ] Mobile application uses approved authentication SDK with secure token storage
- [ ] For AI features: AI risk classification completed
- [ ] For AI features: threat model updated for prompt injection and adversarial inputs
- [ ] For AI features: output validation implemented: AI output treated as untrusted before use
- [ ] For AI features: human confirmation required for any write to operational data, except a routine database write (`AGENT-SEC-10` in the [AI and Agentic Development Security Standard](../ai/standard-ai-and-agentic-development-security.md))
- [ ] For AI features: input and output logging configured in SIEM
- [ ] For AI features: rate limiting on all AI endpoints
- [ ] Acceptance-into-service gate completed including AI impact assessment where applicable

---

## 16. Incident response: what to do

1. Do not try to fix it quietly. Silent remediation of a security incident is a serious policy violation.
2. Do not reimage, restart, or modify the affected system.
3. Preserve evidence: take screenshots, capture logs without modifying the system.
4. Alert the security team immediately. It tells the CIO in every case that needs it, for a P1 at once ([Incident Escalation Matrix](../security/sop-incident-escalation-matrix.md)). If you cannot reach the security team, call the CIO directly.
5. Follow instructions from the incident commander only.
6. Document everything with timestamps in the incident ticket.

Personal data breach, or only a suspected one? Tell the DPO and the CISO immediately. The legal time limits are short and can already be running. Two examples: where the GDPR applies, the authority is told without undue delay and, where feasible, within 72 hours of becoming aware; where Quebec Law 25 applies, the regulator is told promptly of a breach presenting a risk of serious injury (the Act sets no fixed hour-count). In many cases the people affected must be told as well. Do not decide yourself whether a notice is due: sections 2.3 and 6.2 of the [Data Protection and Privacy Breach Response Procedure](../privacy/procedure-data-protection-and-privacy-breach-response.md) say who decides and by when. Every suspected or confirmed breach goes into the breach register, also where nobody has to be told (section 9.1 there).

---

## 17. Key reference areas

| Need | Reference |
| --- | --- |
| Framework authority and principles | Security Baseline and Standards Reference |
| Developer requirements | Developer Security Requirements Standard |
| DevOps requirements | DevOps Security Requirements Standard |
| Production/infrastructure requirements | Operations domain |
| AI security requirements | AI and Agentic Development Security Standard |
| Compliance and gap tracking | Compliance Controls and Gap Register |
| Authentication requirements | Authentication and Password Management Standard |
| Network security requirements | Network Security and Segmentation Standard |
| Data retention requirements | Data Retention Schedule Register |
| Privacy programme | Privacy and Data Governance Policy |
| Cloud exit and portability | Cloud Exit and Data Portability Standard |
| Exception request | Per [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) §4.2.2 risk-tier pathway (CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related): document in Exception Register |
| Privacy Impact Assessment | CIO's team (prepares it) / Data Protection Officer (checks it) / Legal |

---

**End of Document**
