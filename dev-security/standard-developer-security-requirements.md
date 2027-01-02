# Developer Security Requirements

**Document Title:** Developer Security Requirements\
**Document Type:** Standard\
**Version:** 3.3.0\
**Date:** 2027-01-02\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`dev-security/standard-security-baseline-and-standards-reference.md`](standard-security-baseline-and-standards-reference.md), [`dev-security/standard-devops-security-requirements.md`](standard-devops-security-requirements.md), [`dev-security/standard-security-quick-reference.md`](standard-security-quick-reference.md), [`security/standard-privileged-access-management.md`](../security/standard-privileged-access-management.md), [`ai/standard-ai-security-and-risk.md`](../ai/standard-ai-security-and-risk.md)\
**Classification:** Public\
**Category:** Developer Security\
**Review Frequency:** 6 to 12 months and upon material threat, tooling, or framework change\
**Repository Path:** [`dev-security/standard-developer-security-requirements.md`](standard-developer-security-requirements.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

These requirements are design constraints that apply from the first line of code. Failure to meet them must block production promotion. For a quick-reference version, see the Security Quick Reference standard. For AI-specific security requirements, see the AI and Agentic Development Security Standard.

---

## 2. Secure development lifecycle

### 2.1 Requirements phase

Before design begins, document: what data the feature creates, reads, updates, or deletes and its classification; who needs access and under what conditions; what external systems or APIs are involved; whether personal data is processed (Privacy Impact Assessment required); whether AI/ML is used (AI controls matrix requirements apply from this point).

### 2.2 Threat modelling

Mandatory for: any new application or service; any new API endpoint handling Confidential or Restricted data; any authentication or authorization mechanism; any integration with external systems; any AI/ML component; any significant change to a security-sensitive component. Use STRIDE methodology. Document, review with the security team, and retain as evidence. Update when design changes materially.

*CCM: TVM-04 / AICM: TVM-04*

### 2.3 Pre-production gate (acceptance into service)

Before production promotion, the following must be demonstrated:

1. All threat model findings handled as their tier in section 4.5 of the [Threat Modelling Standard](../security/standard-threat-modelling.md) asks: every Mandatory control implemented and evidenced, no Prohibited behaviour present, and every Approval-Gated deviation approved. Neither a missing Mandatory control nor a Prohibited behaviour can be accepted as a risk for a project; any other finding can be formally accepted with documented rationale.
2. SAST results reviewed: no unmitigated Critical or High findings.
3. SCA results reviewed: no unmitigated Critical CVEs, and no unresolved High CVEs without formal risk acceptance, in dependencies.
4. Security test evidence present in pipeline.
5. Data classification confirmed and enforced in code.
6. Secrets confirmed absent from code, config files, and build artefacts.
7. Logging and monitoring hooks confirmed operational.
8. For AI/ML features: AI risk classification completed, AI controls matrix requirements verified.
9. Privacy Impact Assessment completed where personal data is involved.
10. Architecture sign-off from CIO or designated security architect for net-new systems.
11. A Software Bill of Materials (SBOM) generated and archived for the production build.

*CCM: AIS-06 / COBIT 2019: BAI07*

---

## 3. Authentication requirements

### 3.1 Identity provider

An enterprise identity provider (IdP) is the authority for all user-facing authentication. Custom authentication mechanisms or local user stores must not be implemented.

### 3.2 MFA

Mandatory. Enforced at the identity platform layer. Applications must not provide any bypass or fallback path that circumvents MFA.

### 3.3 Service authentication

Use one of: platform managed identity (preferred for cloud workloads); OAuth 2.0 client credentials flow with registered application identity; or, only where no alternative exists and as a documented exception (section 7 of the [Authentication and Password Management Standard](../security/standard-authentication-and-password-management.md)), a PAM-vaulted service account with credential injection. Shared secrets in code or config are prohibited.

### 3.4 Application onboarding: authentication gate

Any application onboarding to a production environment must meet the following authentication requirements before production access is granted. These are hard gates: production access is denied without them.

- UPN/SSO authentication fully implemented and tested. SAMAccountName-only authentication is prohibited.
- All directory integration binds use LDAPS (port 636). Plain LDAP binds on port 389 are prohibited.
- All service account credentials stored in the PAM vault or platform secrets management service. No hard-coded credentials in any form.
- Database connections use Kerberos authentication or managed identity where the platform supports it. Username/password SQL authentication is prohibited for service accounts.

### 3.5 Authentication patterns by application type

**Customer-facing portals and external user interfaces:** External users must authenticate via the organization's external identity management platform with MFA enforced. No custom authentication mechanisms or local user stores. Customer data isolation must be enforced server-side on every API call regardless of frontend claims.

**Internal applications:** Enterprise IdP SSO with Conditional Access. No bypass paths that circumvent MFA.

**Mobile applications:** Platform-provided authentication SDK (e.g., MSAL or equivalent) with secure token storage only. Authentication tokens must not be stored in unencrypted local storage. Refresh token rotation must be implemented.

**API gateway integrations:** OAuth 2.0 client credentials flow validated by IdP token validation policy at the gateway layer. App roles defined per operation. Every operation enforces the minimum required role. API subscription keys are an additional layer only: not the sole authentication mechanism.

### 3.6 Session management

Tokens: minimum 128 bits entropy; invalidated on logout; absolute timeouts (8 hours standard; an elevated-privilege session token must expire no later than the end of its corresponding privileged-role activation, whose duration is governed by the [Privileged Access Management Standard](../security/standard-privileged-access-management.md) §4.2); never in URLs or logs; never in client storage that a script in the browser can read, such as `localStorage` or `sessionStorage` (Prohibited tier in section 4.5 of the [Threat Modelling Standard](../security/standard-threat-modelling.md)); refresh tokens rotatable and revocable.

*CCM: IAM-13, IAM-14*

---

## 4. Authorization requirements

- All RBAC enforced server-side. Client-side checks are UI affordances, not security controls.
- Authorization decisions made on every call: no implicit allow.
- Default deny: access is denied unless explicitly granted.
- Separation of duties for financial, operational, and security-critical functions.

*CCM: IAM-04, IAM-05, IAM-15*

---

## 5. Secrets management

**Absolute rule: no secrets in code, config files in version control, build scripts, Dockerfiles, CI/CD definitions, or log output.** Violations found in code review are treated as compromised immediately.

| Environment | Approved Store |
| --- | --- |
| Cloud workloads | Platform secrets management service (e.g., cloud key vault) via managed identity |
| On-premises applications | PAM vault: per PAM standard |
| CI/CD pipelines | CI/CD platform service connections or equivalent pipeline secrets mechanism |
| Application runtime | Managed identity for secrets access, or PAM credential injection |
| Workflow automation | Secrets management references or platform-native secure secret injection. Never plain-text in configuration files tracked in version control. |
| API gateway named values | Secrets management-backed values only. Never hardcoded plain text in gateway policies. |
| Developer local testing | Secrets management service, in the developer's own isolated vault there. Never in a local file, such as a `.env` file, and never in source code. |
| Python workloads | No secrets in settings files tracked in version control. Database connections use managed identity or secrets references. |

Where another page of this library names only the secrets management service, an on-premises application still uses the PAM vault. A local test of such an application does not: it gets its secrets as the next paragraph says.

**Secrets for local tests.** The developer signs in to the secrets management service with their own account. A tool of that service passes the secret to the test process when it starts. Nothing is written to a file. Without a network, the test uses made-up values that open nothing.

Secret rotation must work without a code deployment. Hard-coded secrets that require a deployment to rotate are a design failure. Secret scanning must be configured in all repositories including historical commits.

*CCM: CEK-10 through CEK-21*

---

## 6. Input validation and output encoding

- Validate all external input: type, length, format, range. Reject malformed input: do not sanitize it.
- Server-side validation is mandatory. Client-side is UX only.
- Parameterized queries only. String concatenation to build SQL, LDAP, or XPath queries is prohibited.
- Context-aware output encoding for all output contexts (HTML, JSON, XML, SQL, command-line, log).
- File uploads: validate by content (not extension); limit size; store outside web root; scan before processing; never execute.
- APIs: validate all request parameters, headers, and bodies against defined schema. Unknown fields rejected. Request size limits enforced.
- Browser-delivered web applications enforce a Content-Security-Policy that disallows inline script by default and adopts Trusted Types (`require-trusted-types-for 'script'`) where the runtime supports it, to contain DOM-based cross-site scripting.
- Web responses set the transport and content-type hardening headers: Strict-Transport-Security with a long `max-age` and `preload`; `X-Content-Type-Options: nosniff`; and `frame-ancestors` (or `X-Frame-Options`) to prevent clickjacking.

*CCM: AIS-02 / OWASP ASVS 5.0.0 V2, V1*

---

## 7. Cryptography requirements

| Use Case | Approved | Prohibited |
| --- | --- | --- |
| Symmetric encryption | Only the algorithms, keys, and cryptographic modules that rule 4.7.2 of the [Information Security Policy](../security/policy-information-security.md) allows for the use may be used; that rule also governs exceptions. **Stored data:** AES-256-GCM or, within the limits of the At Rest row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md), AES-256 in XTS mode for whole disks and volumes and AES-256 in KW or KWP mode for wrapping keys. For single files, XTS is allowed only in the encryption built into a managed phone or tablet, as "Phones and tablets" in that section sets. XTS alone is not enough for AI and model data, or for payment card numbers on non-removable media. **Memory encryption built into hardware:** as the In Use row of that section sets. **Everything else, data in transit included:** AES-256-GCM, or ChaCha20-Poly1305 or AES-128-GCM where section 6 of that policy permits it; a protocol that this library approves or requires uses only the authenticated suites that it defines, with approved algorithms. **GCM:** the same initialization vector must never be used twice with one key, and the limits of NIST SP 800-38D (2007) apply for the length of one encryption (section 5.2.1.1) and the number of encryptions with one key (section 8.3). A system bound by the Australian ISM (June 2025) uses only AES-256, in every case (rule 4.7.2) | Any other mode without authentication; a home-made combination of a cipher and a message authentication code; DES, 3DES, RC4, Blowfish |
| Asymmetric encryption | New keys and certificates: RSA-4096, EC P-384 or stronger. A new P-256 or Ed25519 key is allowed only where a device chip or a program offers nothing stronger; each exception is written down by name with an end date. Under an exception, Ed25519 is used for signatures only, not for certificates, and only in a module whose validation covers it. Every P-256 and Ed25519 key is replaced by 31 December 2027, unless a written risk decision says otherwise. The short-lived P-256 keys that TLS, SSH, or IPsec makes for one connection (connection keys) stay allowed until 31 December 2027, without an exception by name. The roadmap's rules on new systems and on fallback still apply. P-256 or Ed25519 may stay as the classical half of an approved hybrid: P-256 with ML-KEM or ML-DSA, Ed25519 only for signatures, with ML-DSA. X25519 stays allowed only as the classical half of an approved hybrid key exchange with ML-KEM. RSA-2048 keys and certificates already in use stay acceptable until they are retired. The Asymmetric encryption row in section 6 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets all of this | New keys and certificates below RSA-4096 or EC P-384, Ed25519 included, apart from the exceptions, connection keys, and hybrids named here; in existing systems, anything below RSA-2048 or EC P-256 |
| Key exchange | ECDHE (approved protocols: [Approved Key-Agreement Protocols Register](../security/register-approved-key-agreement-protocols.md)) | Static RSA; finite-field Diffie-Hellman (DH, DHE) |
| Hashing (integrity) | SHA-512, BLAKE2b-512 (an externally mandated digest format keeps its own algorithm for interoperability only, per the Encryption and Key Management Policy) | MD5, SHA-1 |
| Message authentication | HMAC-SHA-512, HMAC-SHA-384, or KMAC256, with keys of at least 256 bits; another algorithm, such as HS256 for a JWT, only where an external interface mandates it, and only within that interface; existing HMAC-SHA-256 keys move to an approved algorithm at their next rotation (Message authentication row in section 6 of that policy) | A plain hash used in place of a message authentication code |
| Post-quantum algorithms | ML-KEM, ML-DSA, and SLH-DSA, as the Post-quantum cryptography row in section 6 of that policy and the roadmap that it names set | A key combiner of one's own design |
| Password hashing | Argon2id (preferred), scrypt or PBKDF2-HMAC (SHA-512 or SHA-256), each only under the conditions and minimum parameters in the Password-based encryption row of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md), section 6 | bcrypt in new systems, and in existing systems after the deadline in that row; PBKDF2 with SHA-1; MD5, SHA-1, SHA-256 or any other general-purpose hash used alone, salted or not; plain text |
| Data in transit | TLS 1.3 (or stronger), SSH 2.0 (or stronger), or IPsec, as the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets | SSL, TLS 1.0, TLS 1.1, TLS 1.2 |
| Certificate signing | SHA-256 RSA or ECDSA | SHA-1 |

The [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) holds the rules; where this table says less or something else, the policy decides. Two of its rules in section 5.1 bind every developer. Keys are generated only in a cryptographic module that the section accepts. A new implementation must not hard-code an algorithm or parameter set: the algorithm can be replaced by configuration, without a change of the code.

Keys must not be hardcoded. Store them as section 5.3 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets. Key rotation must be supported without downtime.

*CCM: CEK-01 through CEK-07, CEK-09 through CEK-21*

---

## 8. CORS policy

Wildcard CORS origins (`origins: "*"`) are prohibited in all production APIs and services. This applies to all web applications, REST APIs, function-as-a-service, and workflow HTTP triggers. The correct pattern is an explicit allow-list of permitted origins, stored in application configuration and enforced at the application layer. CORS policy configuration is a security-sensitive change and must pass code review before deployment. CORS misconfiguration is a High finding in the acceptance-into-service gate.

*CCM: AIS-02*

---

## 9. Security testing requirements

| Test Type | When | Pipeline Gate |
| --- | --- | --- |
| SAST | Every commit to protected branch | Fail on Critical or High |
| SCA (dependency scan) | Every commit and every build, and weekly on a schedule | Fail on Critical CVE; an unresolved High CVE fails the build and blocks a production release unless formally accepted (remediation on the [`security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md) section 2 SLAs) |
| Container image scan | Every image build, and weekly for deployed images | Fail on Critical CVE in image or layer; an unresolved High CVE blocks a production release unless formally accepted (section 4.1 of the [Software Composition Analysis Standard](standard-software-composition-analysis.md)) |
| DAST | Before production promotion, for every release, urgent fixes included (section 4.6.1 of the [Secure Development and Engineering Policy](policy-secure-development-and-engineering.md)); weekly in production | OWASP Top 10 minimum; fail if the test was not run and no exception is approved |
| Penetration test | Before first production deployment; annually thereafter, and for major releases (section 6.1 of the [Quality Assurance and Testing Standard](standard-quality-assurance-and-testing.md)) | Third-party qualified tester |

The rhythm of the scans is that of section 1.2 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md).

An SBOM must be generated and archived for every production build (section 4.1 of the [Software Composition Analysis Standard](standard-software-composition-analysis.md); its section 4.4.3 sets how long it is kept). See penetration testing and red team programme standard for full programme requirements.

*CCM: AIS-05, TVM-07*

---

## 10. Dependency and open-source governance

- Source from approved, trusted registries only.
- Before adding any dependency: confirm active maintenance (last release within 24 months); compatible licence; no Critical/High CVEs; no supply chain compromise flags.
- SCA scanning covers transitive dependencies.
- GPL/AGPL licenses require Legal approval before any use; without it, the pipeline fails (section 2.2 of the [DevOps Security Requirements](standard-devops-security-requirements.md)). Apache 2.0, MIT, BSD generally approved. For every other licence, a missing one included, section 4.3 of the [Software Composition Analysis Standard](standard-software-composition-analysis.md) decides.
- AI-suggested dependency names must be verified to exist in approved registries before installation (hallucinated package names are an active supply-chain attack vector).
- In every language, direct dependencies are pinned to an exact version, lock files are committed to version control, and the pipeline verifies package hashes at install time (section 4.5.1 of the [Software Composition Analysis Standard](standard-software-composition-analysis.md)). Python: a dependency management tool is required (pinned requirements.txt with hashes, or equivalent). SCA scanning covers Python packages.

*CCM: TVM-06, AIS-04 / contributes toward SLSA v1.2 Build L2+*

---

## 11. Secure coding practices

### 11.1 Code review

All code reviewed by at least one qualified peer before merging to a protected branch. Step 2 of the [Secure Code Review Procedure](procedure-secure-code-review.md) says what makes a change security-sensitive and sets the reviewers for each class of change: a security-sensitive change also needs a designated security reviewer, and a cryptographic or authentication change needs two reviewers. That step also says what an urgent fix needs before it goes live. Reviewer must not be the author. Code review must check for: hard-coded secrets; missing input validation; missing authorization checks; insecure direct object references; error handling that leaks sensitive information; logging that captures personal or sensitive data.

### 11.2 Error handling

Error messages returned to callers must not disclose stack traces, system names, IP addresses, paths, database schema, or authentication mechanism details. Log full error server-side. Return a generic error with a correlation ID.

### 11.3 Logging

Must not capture passwords, payment data, full personal records, session tokens, or encryption keys. Every significant security event must be logged per the security baseline logging requirements.

### 11.4 AI-generated code

Subject to at least the same review, testing, and quality requirements as human-written code. In addition, the author declares the AI help, the code passes static and dynamic security scans before it is integrated, and a person reviews it and signs it off before it is merged into a production repository (statements 4.4.2 and 4.4.3 of the [Secure Development and Engineering Policy](policy-secure-development-and-engineering.md); the section on AI-assisted code in the [Secure Code Review Procedure](procedure-secure-code-review.md)). Check specifically for: hard-coded credentials; outdated cryptographic patterns; missing input validation; incorrect authorization patterns; hallucinated security controls that appear correct but are not.

---

## 12. AI and machine learning development requirements

For detailed AI security requirements, see the [AI and Agentic Development Security Standard](../ai/standard-ai-and-agentic-development-security.md) and the [AI Security and Risk Standard](../ai/standard-ai-security-and-risk.md). Those two apply cumulatively, and this section applies together with them; it takes nothing away from either. Where they are more specific, their control governs how the requirement is met.

### 12.1 AI risk classification

Required before any AI feature enters development. High-impact AI systems additionally require: AI impact assessment; bias and fairness assessment; explainability assessment; human oversight mechanism; ethics review.

### 12.2 Training data

- Classified under the organization's data classification scheme.
- Kept separate from production data unless a documented, approved process is in place.
- Provenance documented.
- Personal data in training datasets requires PIA and explicit legal basis.

### 12.3 AI acceptable use

Developers must not use AI tools to: generate synthetic data mimicking real personal data without approval; bypass access controls or security review steps; process Confidential data in external AI services without a data processing agreement and CIO approval; send Restricted data to an external AI service or API, except as DATA-SEC-01 of the [AI and Agentic Development Security Standard](../ai/standard-ai-and-agentic-development-security.md) allows. A model that a provider runs in the organization's own cloud account is external too. Personal data never goes to an AI coding assistant, whatever the approval ([AI Coding Assistant Security Guideline](guideline-ai-coding-assistant-security.md)).

### 12.4 AI threat testing

Before any AI feature enters production, and again after every material change (section 4.6 of the [AI Security and Risk Standard](../ai/standard-ai-security-and-risk.md)), adversarial testing for AI-specific threats must be conducted. Section 21.2 of the [AI and Agentic Development Security Standard](../ai/standard-ai-and-agentic-development-security.md) sets the regular rhythm in production. The tests cover:
- Prompt injection attacks (direct and indirect)
- Data exfiltration through model outputs
- Tool-call manipulation in agentic systems
- Model inversion and membership inference risks
- Output validation failures

Reference adversarial test frameworks include OWASP LLM Top 10 and MITRE ATLAS.

---

## 13. API security requirements

- Authentication required on all endpoints. An anonymous endpoint needs an approved exception and carries only Public data (section 4 of the [API Security Standard](standard-api-security.md)).
- OAuth 2.0 with PKCE for user-delegated flows. OAuth 2.0 client credentials for service-to-service. API keys must not be the sole authentication mechanism (section 3.5).
- Rate limiting on all external-facing endpoints.
- Input validation per §6 for all parameters, headers, query strings, and bodies.
- Responses must not include more data than the caller is authorized to receive.
- API versioning with documented end-of-life dates. Deprecated versions monitored for continued use.
- OpenAPI documentation maintained. Security schemes documented.

*CCM: AIS-08*

---

## 14. Data handling in code

- Data minimization is required everywhere; in many places the law asks for it too, for example PIPEDA and Quebec Law 25 where they apply.
- Production data must not be copied to Test or Dev. Documented data masking or synthetic data generation is required.
- Log files must not contain unmasked personal data.
- Data retention periods must be implemented in application logic. Delete or anonymize at end of retention period. Making data anonymous counts as deletion only where Legal Counsel confirms this for the country concerned (section 8 of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md)). Refer to the data retention schedule register.

*CCM: DSP-15, DSP-16*

---

## 15. Workflow automation security requirements

### 15.1 Secrets

Secrets in workflow configuration files are prohibited. All secrets must use platform-native secrets management references or equivalent secure secret injection. Any confirmed plain-text credential in a workflow must be treated as compromised and rotated immediately.

### 15.2 Runtime

All workflow runtimes must be on a supported, non-EOL version. Any runtime reaching EOL must be upgraded per the EOL policy in the security baseline standard.

### 15.3 Notification and approval recipients

Hardcoded personal email addresses as error notification or approval recipients are prohibited. All recipients must be a distribution list or role-based address.

### 15.4 Workflow routing integrity

Every routing case must point to an enabled, active target workflow. Routing to disabled workflows causes silent data loss. Routing production traffic to test endpoints is prohibited.

### 15.5 Parameterization

Hardcoded entity identifiers (customer IDs, account IDs, tenant identifiers) are prohibited. Use configurable parameters. Static date boundaries are prohibited; use relative date expressions.

### 15.6 OAuth connection re-authorization

OAuth-based platform connections expire periodically (typically every 90 days). A quarterly re-authorization audit of all OAuth-type connections is mandatory.

---

## 16. Robotic process automation (RPA) security requirements

- RPA bots run under a dedicated service account, not a personal account.
- Service account registered in PAM vault and subject to rotation policy.
- Host machine enrolled in endpoint detection and response (EDR) tooling.
- Desktop flow run history retained and accessible for audit.

---

## 17. Framework and runtime EOL: developer requirements

The EOL classification policy and remediation SLAs are defined in the Security Baseline Standard. Developer obligations:

- All applications must declare their runtime versions explicitly. Undeclared or floating runtime versions are prohibited in production.
- When a runtime enters Class 3 (within 180 days of EOL), create an upgrade task in the team backlog.
- When a runtime is Class 2 (within 90 days of EOL or already EOL), the upgrade must be in active development with a target completion date.
- When a runtime is Class 1 (over 12 months EOL with qualifying CVE), the service must be in emergency remediation. No new feature development occurs until the runtime is upgraded.
- CI/CD pipelines must not deploy code to a runtime version classified as EOL by organizational policy.
- AI-generated code suggestions to use deprecated or EOL package versions must be rejected.

---

## 18. Application production onboarding: security prerequisites

All of the following must be validated before any application onboards to a production environment. These are hard gates: production access is denied until each item is confirmed.

- UPN/SSO authentication fully implemented and tested (no SAMAccountName-only dependency)
- All directory binds use LDAPS (port 636). No plain LDAP.
- All service credentials in platform secrets management service or PAM vault. No hard-coded credentials.
- SAST, SCA, and secret scanning passing in CI/CD pipeline.
- Threat model documented and reviewed.
- Data flow documentation produced.
- Privacy Impact Assessment completed where personal data is processed.
- Database deployed in an isolated network segment with no direct internet access.
- SBOM generated and archived for the production build.
- Integration endpoints documented and firewall/ACL rules approved.
- Application service owner entry populated in the application registry.

---

## 19. Framework alignment

| Control Area | ISO/IEC 27001:2022 / ISO/IEC 27002:2022 | CSA CCM v4.1 / AICM v1.1 | NIST SSDF | OWASP ASVS 5.0.0 | OWASP Top 10:2025 |
| --- | --- | --- | --- | --- | --- |
| Secure SDLC | A.8.25 to 8.26 | AIS-01 to 06 | PW.1.1, PW.1.2, PW.2, PW.4.4, RV.1.1, RV.2.2 | V15 | N/A |
| Authentication | A.5.15 to 5.18 | IAM-13 to 15 | N/A | V6 | A01, A07 |
| Secrets management | A.8.24 | CEK-10 to 21 | PW.5.1 | V13 | A04 |
| Input validation | A.8.28 | AIS-02 | PW.5.1 | V2, V1 | A05 |
| Cryptography | A.8.24 | CEK-01 to CEK-07, CEK-09 to CEK-21 | PW.5.1 | V11 | A04 |
| Error handling and logging | A.8.15, A.8.16 | LOG-09 | PW.5.1 | V16 | A09 |
| Security testing | A.8.29 | AIS-05, TVM-07 | PW.7, PW.8, RV.1.2 | All levels | All |
| Dependency management | A.8.8 | TVM-06, AIS-04 | PW.4.1, PW.4.4, RV.1.1, RV.2.1, RV.2.2 | V15 | A03 |
| Framework and runtime EOL | A.8.8 | TVM-01, TVM-06, TVM-08 | PW.4.4, RV.2.1, RV.2.2 | V15 | A03 |
| API security | A.8.26 | AIS-08 | N/A | V4 | A01, A04 |
| AI/ML security | N/A | AICM TVM-13, AIS-09, AIS-10 | N/A | N/A | OWASP LLM Top 10 |

---

**End of Document**
