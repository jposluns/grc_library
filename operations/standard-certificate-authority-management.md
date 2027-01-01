# Certificate Authority Management Standard

**Document Title:** Certificate Authority Management Standard\
**Document Type:** Standard\
**Version:** 2.2.3\
**Date:** 2027-01-01\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/policy-encryption-and-key-management.md`](../security/policy-encryption-and-key-management.md), [`security/standard-privileged-access-management.md`](../security/standard-privileged-access-management.md), [`operations/standard-production-security-requirements.md`](standard-production-security-requirements.md), [`operations/standard-cloud-security-configuration-baseline.md`](standard-cloud-security-configuration-baseline.md), [`operations/procedure-change-management-and-configuration-control.md`](procedure-change-management-and-configuration-control.md), [`security/roadmap-post-quantum-cryptography.md`](../security/roadmap-post-quantum-cryptography.md)\
**Classification:** Public\
**Category:** Operations\
**Review Frequency:** Annual and upon material platform or regulatory change\
**Repository Path:** [`operations/standard-certificate-authority-management.md`](standard-certificate-authority-management.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

Defines requirements for establishing, operating, and maintaining the internal Certificate Authority (CA) infrastructure. Governs certificate issuance policy, CA hierarchy design, use-case scope, and the boundary between the internal CA and externally trusted commercial CAs. Supplements the Cryptographic Key Operations Procedure, which addresses day-to-day certificate lifecycle operations.

---

## 2. Scope

1. Applies to all certificate issuance by the internal CA infrastructure.
2. Covers four primary use cases: inter-server TLS (machine authentication); S/MIME email signing and encryption; code signing for internal use; client authentication (user and device certificates).
3. Applies to all IT Operations personnel and any third party operating CA components on behalf of the organization.
4. Applies to all environments: DEV, TEST, and PROD. Separate issuing CAs are used per environment tier for production workloads; the root CA of each hierarchy (the classical hierarchy and the post-quantum hierarchy in section 5.1) is shared.

---

## 3. Governance

| Role | Responsibility |
|---|---|
| Chief Information Security Officer (CISO) | Owns this standard; approves CA hierarchy design and changes to the trust boundary between the internal CA and commercial CAs; co-approves certificate policy exceptions as security-related exceptions (in an area of the CISO, the CISO's superior does) per the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md). |
| IT Operations / Security Engineering | Operates the CA infrastructure; manages issuing CA configuration in the endpoint management platform; processes certificate requests; maintains CA audit logs. |
| Identity / PKI Administrator | Configures and maintains the cloud-based PKI service in the endpoint management admin console; manages SCEP profiles and certificate templates; holds the CA creation permission in the enterprise identity provider. |
| Internal Audit | Reviews CA audit logs, certificate inventory, and issuance policy compliance annually. |

---

## 4. CA platform

The internal CA is implemented using a cloud-based PKI service, an endpoint management platform suite feature administered through the endpoint management admin console. This can provide a fully cloud-hosted Root CA and Issuing CA hierarchy with no on-premises NDES servers, AD CS infrastructure, or hardware CA appliances required. Whether the root key is kept in this service depends on the option that the organization picks in section 5.1. The built-in SCEP service acts as the certificate registration authority for managed devices.

The cloud-based PKI service integrates natively with the enterprise identity provider and endpoint management platform, making it the appropriate choice for an endpoint management platform-first environment. A Bring Your Own CA (BYOCA) option is available for chaining to a root outside the service. Whether it is needed depends on the option that the organization picks in section 5.1.

**Licence requirement:** The cloud-based PKI service is an endpoint management platform suite add-on feature. Confirm that endpoint management platform suite licences are in place before provisioning CA infrastructure.

---

## 5. CA hierarchy design

### 5.1 Root CA

A single internal classical Root CA is created. For the post-quantum transition, a separate internal post-quantum Root CA and Issuing CA hierarchy must be established alongside it in the Standards and architecture phase of the [Post-Quantum Cryptography Readiness Roadmap](../security/roadmap-post-quantum-cryptography.md) (the private PQC hierarchy in section 6 of the [Cryptographic Key Lifecycle Management Framework](../security/framework-cryptographic-key-lifecycle.md)), with the signing algorithms that the roadmap's Phase 2: Standards and architecture section names, within its ISM applicability limits, and with the category 5 root key that its Implementation safeguards section requires for certificate authority roots. Each Root CA acts as the trust anchor for the internal certificates of its hierarchy. It does not directly issue end-entity certificates; it issues only to Issuing CAs. Each Root CA certificate must be distributed to all managed devices and domain-joined systems via trusted certificate profiles and Group Policy respectively.

**Where the root key is kept.** The organization picks one of these three options for each root key:

- **(a) The cloud service.** This is allowed only if all of these points hold: the hardware of the service is certified to FIPS 140-3 level 3, the key belongs to the organization alone, the provider cannot take the key out, and the provider proves this in writing for that exact service.
- **(b) A module of the organization.** The organization has its own hardware security module (HSM) for the root key. The module is switched off when it is not in use. It meets the module rule in section 5.1 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md).
- **(c) A private root bought as a service.** A commercial certificate authority provides the private root.

### 5.2 Issuing cas

The cloud-based PKI service does not support the "Any Purpose" Extended Key Usage (EKU). Each Issuing CA must be scoped to a specific EKU set. The organization therefore operates separate Issuing CAs for each primary use case. This provides issuance policy separation and limits blast radius if an Issuing CA is compromised.

| Issuing CA | EKU | Purpose | Recipients |
|---|---|---|---|
| TLS / Server Authentication CA | Server Authentication (1.3.6.1.5.5.7.3.1) | TLS certificates for inter-server communication, internal APIs, and internal web services. | Servers, VMs, internal services. |
| S/MIME CA | Secure Email (1.3.6.1.5.5.7.3.4) | S/MIME email signing and encryption for email client users. | End users on managed devices. |
| Code Signing CA | Code Signing (1.3.6.1.5.5.7.3.3) | Signing of internal scripts, automation, and software not distributed outside the organization. | Development and operations personnel. |
| Client Authentication CA | Client Authentication (1.3.6.1.5.5.7.3.2) | Device certificates for 802.1X network access; user certificates for VPN and application authentication. | Managed devices and users. |

---

## 6. Use case scope and constraints

### 6.1 Inter-server TLS

The internal TLS Issuing CA issues certificates for server-to-server communication within infrastructure. These certificates are not trusted by external browsers. Any internet-facing service must use a commercially trusted CA.

**Private key:** the private key of a server or a virtual machine follows the rule for the keys of applications. It is kept in a vault or a key service that section 5.3 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) allows, never in a plain file.

### 6.2 S/MIME

The S/MIME Issuing CA issues email protection certificates to end users via SCEP profiles. Certificates are trusted only by recipients who have the internal Root CA in their trust store. External recipients will not automatically trust internally issued S/MIME certificates: cross-organizational S/MIME trust uses publicly trusted, commercially issued S/MIME certificates or an external party's explicitly configured trust of the internal Root CA. Certificate profiles must comply with the S/MIME Baseline Requirements (v1.0.15 is the version held; confirm the version in force at issuance), except that a hybrid S/MIME profile, which those Requirements do not permit, may be used on the private PKI for recipients that trust the internal Root CA (section 7).

**Constraint:** Cloud-based PKI S/MIME deployment is limited to managed devices only.

### 6.3 Code signing

Issues certificates for signing internal scripts, PowerShell modules, automation workflows, and software packages used internally. Certificates are trusted only by systems with the internal Root CA installed.

**Hard boundary: publicly distributed software:** Code signing certificates from the internal CA are not trusted by external systems or software distribution platforms. Any software distributed outside the organization must be signed using a publicly trusted commercial CA certificate. Publicly trusted code signing certificates are limited to a 460-day maximum validity for certificates issued on or after 1 March 2026 (CA/Browser Forum Code Signing Baseline Requirements section 6.3.2); the library's 1-year internal renewal is stricter than that ceiling. This boundary is absolute.

### 6.4 Client authentication

Issues device certificates for 802.1X (Wi-Fi and wired) and user certificates for VPN and application authentication. Certificate deployment is managed via SCEP profiles assigned to device or user groups.

**Private key:** the private key of such a certificate may stay on a managed device only where it is made on that device, is kept in the security chip of the device, and cannot be copied out. A device here is a laptop, a phone, a work profile, or a security token; for servers and virtual machines, section 6.1 applies. A device without such a chip does not qualify, and there is no exception. Where the chip offers nothing stronger than P-256, the key is an exception under section 7. No custodians and no witness are needed when the device makes the key; section 11.1 sets the log. No recovery copy of the key is made. If the device is lost or stolen, the certificate is revoked and a new one is issued with a new key; the old key is never restored ("Device certificates, user certificates, and SSH keys" in section 5 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md)).

---

## 7. Certificate profile requirements

All SCEP certificate profiles deployed via the endpoint management platform must specify:

- Applicable Issuing CA
- Subject Name Format appropriate to use case (e.g., `CN={{DeviceName}}` for device certificates; `CN={{UserName}}, E={{EmailAddress}}` for S/MIME)
- Key Usage and EKU matching the Issuing CA's configured EKU
- Key Size, for a classical certificate profile and for the classical component of a hybrid profile: minimum 4096-bit RSA or P-384 ECDSA, per the canonical cryptographic-algorithms mandate in [`security/policy-encryption-and-key-management.md`](../security/policy-encryption-and-key-management.md) section 6 (Asymmetric encryption: RSA-4096, ECC P-384 or stronger); this floor applies only to classical keys and not to a pure ML-DSA profile. A new P-256 key is allowed only where a device chip or a program offers nothing stronger; each exception is written down by name with an end date. No such exception covers Ed25519: outside an approved hybrid, an Ed25519 key is not used for a certificate. Every P-256 and Ed25519 key is replaced by 31 December 2027, unless a written risk decision says otherwise. P-256 or Ed25519 may stay as the classical half of an approved hybrid with ML-DSA, Ed25519 for signatures only
- Hash Algorithm, for a classical certificate profile and for the classical signature of a hybrid profile: SHA-256 or stronger; an ML-DSA signature, in a hybrid or a pure ML-DSA profile, must be pure ML-DSA, not HashML-DSA, so no separate hash algorithm is selected for it
- Algorithm by profile type. A classical profile must use RSA-4096 or P-384 ECDSA or stronger, apart from the exceptions in the Key Size item above. A hybrid (classical plus ML-DSA) profile, which this standard permits on the private PKI only, must use the classical component above and an ML-DSA component; pure ML-DSA profiles, pure SLH-DSA profiles on the private PKI where a hash-only assumption is warranted, and ML-KEM profiles for key establishment (key encipherment or key agreement, with `keyEncipherment` as the only certificate key usage) are also permitted, each within the hybrid position and the ISM applicability limits of the Target PQC algorithms section of the [Post-Quantum Cryptography Readiness Roadmap](../security/roadmap-post-quantum-cryptography.md). Every post-quantum signing profile (ML-DSA or SLH-DSA, hybrid or pure) and every ML-KEM key-establishment profile must use the parameter tier, baseline or higher, that the roadmap's Parameter sets and NIST security categories section sets, the ISM transition included; the post-quantum Root CA key uses the category 5 set that section 5.1 points to. That tier choice is the organization's own, and it is separate from the profile limits of the CA/Browser Forum S/MIME Baseline Requirements v1.0.15, which for a publicly trusted S/MIME certificate list no hybrid algorithm and permit no other algorithms or key sizes than those they list: a classical key (RSA, ECDSA or EdDSA as the Requirements list them), an ML-DSA key in the pure form only (HashML-DSA is not permitted) with parameter set ML-DSA-44, ML-DSA-65 or ML-DSA-87, or an ML-KEM key with parameter set ML-KEM-512, ML-KEM-768 or ML-KEM-1024 whose only key usage is key encipherment, with the Requirements' exact key-size, signature and hash rules governing publicly trusted issuance (for example, a P-384 signing key signs with ECDSA with SHA-384). A parameter set that the Requirements permit but the roadmap's tier rule does not select (for example, ML-DSA-44 or ML-KEM-512) must not be used. Hybrid S/MIME profiles are therefore for private PKI only. An S/MIME signing certificate (ML-DSA) and an S/MIME encryption certificate (ML-KEM) are separate profiles. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs.
- Renewal Threshold at 20% of certificate validity or 30 days, whichever is greater

Certificate profiles must be reviewed and approved by the CISO or delegate before deployment. Changes follow the Change Management and Configuration Control Procedure.

---

## 8. Certificate validity periods

| Certificate Type | Validity Period | Renewal Trigger |
|---|---|---|
| Root CA certificate | 10 years | CIO and CISO approval; planned migration required. |
| Issuing CA certificate | 5 years | Automated renewal within cloud-based PKI service; CISO notified. |
| TLS server certificate | 1 year | Automated via SCEP profile at 20% remaining validity. |
| S/MIME user certificate | 1 year | Automated via SCEP profile; old encryption certificates retained for decryption. |
| Code signing certificate | 1 year | Manual renewal request via IT service desk. |
| Client authentication certificate | 1 year | Automated via SCEP profile at 20% remaining validity. |

---

## 9. Trust distribution

The Root CA certificate must be distributed to all systems that need to trust internally issued certificates:

- **Managed devices:** via trusted certificate profile
- **Domain-joined Windows systems:** via Group Policy
- **Servers, network devices, non-Windows endpoints:** via manual import

Trust distribution is a prerequisite for each use case going live.

---

## 10. S/MIME key history and encryption key retention

S/MIME encryption requires that old private keys are retained to decrypt email encrypted under previous certificates. When an S/MIME encryption certificate is renewed, the prior certificate and private key must be retained on the user's managed device. The private key stays in the protected key store of that device, never in readable form ("Mail keys of a person" in section 5 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md)).

---

## 11. CA audit logging and privileged administrative access

### 11.1 CA audit logging

All CA operations are logged within the cloud-based PKI service and endpoint management platform audit log. Logs include:

- CA creation and modification events
- Certificate issuance, renewal, and revocation events
- SCEP profile assignment and delivery events
- Administrator access events
- Every key that a device makes by itself, with its device and its owner

The log is reviewed every month for keys without a known device. A key that a device makes by itself and that is not in this log is entered in the Key Lifecycle Register (section 3 of the [Cryptographic Key Lifecycle Management Framework](../security/framework-cryptographic-key-lifecycle.md)).

Audit logs are forwarded to SIEM via endpoint management diagnostic settings integration. CA audit logs are retained for 7 years.

### 11.2 Privileged administrative access

Access to cloud-based PKI configuration is restricted to designated administrators.

- All CA administrative roles and rights (the CA creation permission in the enterprise identity provider, issuing-CA and certificate-template configuration, and SCEP profile management) must be assigned through Privileged Identity Management (PIM) as eligible assignments and activated just in time for a defined, time-limited period. Permanent standing CA privilege is prohibited. This prohibition is absolute and is not subject to the exception pathway described in Section 3.
- Role activation requires a documented business justification. Activation mechanics (maximum activation duration, approval workflow, multi-factor authentication, and emergency access) are governed by the [Privileged Access Management Standard](../security/standard-privileged-access-management.md) section 4.2, the single authoritative source for the activation-duration value.
- CA administrative permissions must be scoped to the minimum required for the task. Consistent with the distinct roles in section 3, no administrator may accumulate privileged roles that would defeat separation of duties, and PIM role-assignment procedures must prevent the accumulation of segregated privileged access.
- PIM role-assignment and activation events are logged to SIEM through the privileged-access monitoring governed by the [Privileged Access Management Standard](../security/standard-privileged-access-management.md) section 5, distinct from the CA-platform audit events in section 11.1, and constitute the audit evidence for this section.

---

## 12. Boundary between internal CA and commercial cas

| Use Case | CA Type | Rationale |
|---|---|---|
| Internal server-to-server TLS | Internal CA | Relying parties are managed systems with Root CA deployed. |
| Internet-facing TLS | Commercial CA (e.g., industry-standard commercial CA) | External browsers and clients do not trust the internal Root CA. |
| S/MIME for internal users communicating internally | Internal CA | All relying parties are managed and have Root CA trust. |
| S/MIME for external cross-organizational trust | Commercial CA | External recipients do not have the internal Root CA in their trust store. |
| Code signing for internal scripts and automation | Internal CA | Signed only for execution on managed systems with Root CA trust. |
| Code signing for publicly distributed software | Commercial CA (publicly trusted) | CA/Browser Forum requirement; internal CA is not publicly trusted. |
| Client authentication (device/user certificates) | Internal CA | Authentication endpoints are internal and configured to trust the internal Root CA. |

Post-quantum certificate availability differs by profile:

- Private PKI: every new Phase 3 enrolment must receive a PQC certificate under the roadmap's signing or key-establishment rules, with separate certificates if both uses are required. Post-quantum and hybrid certificates are issued only from the post-quantum hierarchy in section 5.1, once the issuance gate of the roadmap's Phase 3: Pilot and new systems section is met for the issuer and profile, and only under the profile requirements in section 7; hybrid S/MIME profiles are for private PKI only (the held S/MIME Baseline Requirements v1.0.15 list no hybrid algorithm); for other publicly trusted profile types, post-quantum and hybrid availability is governed by the rules and issuer support that apply to them (the TLS and code signing bullets below).
- Publicly trusted S/MIME certificates: the CA/Browser Forum S/MIME Baseline Requirements v1.0.15 allow pure ML-DSA keys (ML-DSA-44, ML-DSA-65 and ML-DSA-87; HashML-DSA is not permitted), introduced by version 1.0.11 of 22 August 2025. The v1.0.15 requirements also allow ML-KEM-512, ML-KEM-768 and ML-KEM-1024 with `keyEncipherment` as the only key usage. For CA keys on P-256, these dates of Apple and Windows apply here too: since 10 December 2026, when its policy took effect, Apple does not allow a CA to sign a subordinate CA certificate that has such a key, cross-certificates included; from 15 January 2027, Apple does not allow a CA to sign subscriber certificates with such a key; on 23 February 2027, Microsoft plans to remove trust in root certificates with such a key in Windows; and on 15 March 2027, Apple will block CA certificates with such a key for every trust purpose. The dates of Chrome and Edge concern site certificates only.
- Publicly trusted TLS certificates: the CA/Browser Forum TLS Baseline Requirements are not held in the reference base; confirm current post-quantum certificate support with the issuing authority before issuance. <!-- ref-absence: CA/Browser Forum TLS Baseline Requirements --> This standard makes no claim either way about that support. Google, Microsoft and Apple have set dates to end trust in CA keys on P-256: Chrome, Edge and Apple by 15 March 2027, and Windows, for root certificates, on 23 February 2027. From 15 January 2027, Apple does not allow a CA to sign subscriber certificates with such a key. Apple's rule for subordinate CA certificates, in the S/MIME bullet above, applies here too, since 10 December 2026. Chrome does not block a P-256 key in the site's own certificate at this time. The External timelines section of the [Post-Quantum Cryptography Readiness Roadmap](../security/roadmap-post-quantum-cryptography.md) gives the details and the sources.
- Publicly trusted code signing certificates: this standard makes no claim about post-quantum support; confirm it with the issuing authority before issuance. For CA keys on P-256, the dates of Apple and Windows in the S/MIME bullet above apply here too.

For P-256 and Ed25519 keys in the certificates themselves, the rule in the Key Size item of section 7 applies to TLS, S/MIME and code signing certificates alike, whether the internal CA or a commercial CA issues them.

From the roadmap's Pilot and new systems phase onward, where a publicly trusted certificate profile above cannot yet move to PQC, classical certificates under that profile may be issued, renewed or replaced only under the public-profile exception that the Phase 3: Pilot and new systems section of the [Post-Quantum Cryptography Readiness Roadmap](../security/roadmap-post-quantum-cryptography.md) governs (its eligibility against the three readiness conditions, approval before use, evidence, endpoint, review and reporting), and under the issuance rules that apply to the profile (for publicly trusted S/MIME certificates, the S/MIME Baseline Requirements v1.0.15, which also set classical key-size rules); before that phase, classical issuance under a publicly trusted profile follows the issuance rules that apply to the profile and needs no exception, as that section states. External deadlines, the dates of NIST's page Cryptographic Algorithm Transitions (30 December 2026; not held in the reference base <!-- ref-absence: NIST page Cryptographic Algorithm Transitions, Transition Timelines -->) included, bear on classical issuance and signing only as the roadmap's rule for binding and adopted external deadlines in its Phased migration roadmap and External timelines sections provides; verification of existing signatures is a legacy read-only operation under its Phase 6: PQC transition decision and cutover section. For S/MIME, signing certificates (ML-DSA) and encryption certificates (ML-KEM, key encipherment only) are assessed separately, each against the three conditions.

---

## 13. Framework alignment

| Framework | Reference |
|---|---|
| ISO/IEC 27001:2022 | A.8.24: Use of Cryptography |
| NIST SP 800-57 | Recommendation for Key Management |
| RFC 5280 | Internet X.509 PKI Certificate and CRL Profile |
| CA/Browser Forum Baseline Requirements | Code Signing Certificate Validity (460-day maximum for certificates issued on or after 1 March 2026, per Code Signing Baseline Requirements section 6.3.2; the library's 1-year renewal is a stricter internal choice) |
| S/MIME Baseline Requirements | v1.0.15 (30 July 2026); pure ML-DSA introduced in v1.0.11 (22 August 2025) |
| CSA CCM v4.1 | CEK-01: Encryption and Key Management Policy and Procedures; CEK-04: Encryption Algorithm; IAM-10: Management of Privileged Access Roles |
| COBIT 2019 | DSS05: Managed Security Services |

---

*Licence: CC BY-SA 4.0. See [`LICENSE`](../LICENSE) in the repository root.*



**End of Document**
