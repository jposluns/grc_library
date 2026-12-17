# Encryption and Key Management Policy

**Document Title:** Encryption and Key Management Policy\
**Document Type:** Policy\
**Version:** 2.1.0\
**Date:** 2026-12-16\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/policy-information-security.md`](policy-information-security.md), [`security/standard-data-classification-and-handling.md`](standard-data-classification-and-handling.md), [`security/standard-data-loss-prevention.md`](standard-data-loss-prevention.md), [`ai/standard-ai-security-and-risk.md`](../ai/standard-ai-security-and-risk.md), [`security/procedure-cryptographic-key-operations.md`](procedure-cryptographic-key-operations.md), [`security/register-approved-key-agreement-protocols.md`](register-approved-key-agreement-protocols.md), [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material threat, framework, or regulatory change\
**Repository Path:** [`security/policy-encryption-and-key-management.md`](policy-encryption-and-key-management.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

Defines mandatory encryption and cryptographic key management requirements. Ensures that confidentiality, integrity, and availability are protected through consistent encryption controls for data at rest, in transit, and in use.

---

## 2. Scope

1. Applies to all digital and physical information assets including: databases, file systems, and backups; cloud-hosted systems, SaaS platforms, and endpoint devices; AI datasets, model artifacts, and inference logs; trade and customs data governed by sector programme obligations where the organization participates in such a programme (for example, BASC for Latin American operations).
2. Covers encryption during all states: at rest, in transit, in use.
3. Applies to all employees, contractors, vendors, and service providers with system access.
4. Encompasses key generation, storage, distribution, rotation, and destruction.

---

## 3. Governance and accountability

| Role | Responsibility |
|---|---|
| CIO | Approves the encryption standards that this policy governs, except two groups that the CISO approves. The first group is the post-quantum standards that the Standards and architecture phase of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) adopts. The second group is the PQC record standards (the [Cryptographic Inventory Standard](standard-cryptographic-inventory.md) and the [Crypto-Agility Standard](standard-crypto-agility.md)). The CIO is consulted on roadmap matters and on the post-quantum standards that the roadmap's Standards and architecture phase adopts, which the CISO approves as the roadmap's Governance and accountability section sets. The CIO ensures that alignment with enterprise risk strategy is maintained. |
| CISO | Owns encryption controls, defines key management processes, and ensures that compliance monitoring is performed. Approves roadmap matters and the post-quantum standards that the roadmap's Standards and architecture phase adopts, as the roadmap's Governance and accountability section sets (CIO consulted). A deviation follows the risk-tier exception process that section names, through the Section 11 exception process. Approves the PQC record standards (the [Cryptographic Inventory Standard](standard-cryptographic-inventory.md) and the [Crypto-Agility Standard](standard-crypto-agility.md)). The CIO does not approve them. |
| IT Operations / Security Engineering | Ensures that all cryptographic implementation procedures and key-management runbooks are maintained for traceability and lifecycle verification. |
| Application Owners / Developers | Ensure that encryption requirements are applied within systems and APIs. |
| Compliance / GRC Programme Manager | Monitors adherence and maintains evidence for audit and certification. |
| AI Governance Council (AIGC) | Oversees encryption of AI datasets, model artifacts, and explainability data. |

Sector-conditional roles (for example, a BASC Regional Compliance Officer who verifies trade-data encryption and customs-communication security for organizations participating in BASC) apply where the organization participates in a covered sector programme; see [`compliance/`](../compliance/).

---

## 4. Encryption standards

| State | Requirement | Approved Standards |
|---|---|---|
| At Rest | Encrypt all sensitive, confidential, and restricted data. | AES-256 or stronger (validated modules per section 5.1). |
| In Transit | All external and internal communications must be encrypted. | TLS 1.3 or stronger; SSH 2.0 or stronger. The hybrid position, the key combiner rule and the ISM applicability limits for key agreement are those of the Target PQC algorithms section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. Approved key-agreement protocols: [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md). |
| In Use | Protect data processed in volatile memory through secure enclaves or hardware encryption where supported. | Trusted Execution Environments (TEE), SGX, SEV. |
| AI and Model Data | Apply encryption for model weights, datasets, and configuration files. | AES-256-GCM (AEAD: confidentiality with built-in integrity tag); HKDF-SHA-256 for key derivation from high-entropy material; Argon2id (or scrypt) for password-derived keys. SHA-512 alone is a hash function, not a key-derivation function. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Customs and Trade Data (sector programme) | Ensure that encryption is applied for all cargo manifests, customs documentation, and trade communications. | AES-256 (organization baseline); digital-certificate / PKI arrangements per the applicable sector annex. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |

---

## 5. Cryptographic key management

A private or public ephemeral key-agreement key within an approved protocol, including a symmetric session key treated as one, an ML-KEM key pair generated for a single execution of the protocol and destroyed within it, and the ephemeral keys of a hybrid (classical plus ML-KEM) key agreement, but not a static ML-KEM key pair or its seed (each as defined in the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), which governs these keys), is outside the asymmetric key exchange requirement in 5.2 and the centralized Key Management Service (KMS) integration requirement in 7.1, and outside sections 5.3, 5.5 and 9.2. The prohibitions in 5.3 remain absolute for every other key and are not subject to the Section 11 exception process.

### 5.1 Key generation

Keys must be generated using hardware or software cryptographic modules validated under FIPS 140-3. A module validated under FIPS 140-2 is acceptable only for an existing system, and a new system or deployment must use a FIPS 140-3 validated module: the NIST CMVP FIPS 140-3 transition page (updated April 13, 2026) schedules the move of FIPS 140-2 validations to the Historical List, stating September 21, 2026 in its prose and September 22, 2026 in its schedule table, which this policy treats as scheduling evidence, and states that even on the historical list CMVP supports the purchase and use of these modules for existing systems. This is the organization's single module validation rule: it applies to every key, a stateful hash-based signature key included, and other documents point to it rather than restate it. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. A stateful hash-based signature key must in addition be generated, and its signatures produced, only in a hardware cryptographic module under the NIST SP 800-208 (2020) conditions that the Choosing a signature algorithm paragraph of the roadmap's Parameter sets and NIST security categories section adopts. NIST SP 800-208 (2020) itself requires those modules to be validated to provide FIPS 140-2 (not held in the reference base <!-- ref-absence: NIST FIPS 140-2 -->) or FIPS 140-3 Level 3 or higher physical security; the module validation rule above applies on top of that requirement. Default, hard-coded, or vendor-supplied keys are prohibited. This prohibition is absolute and is not subject to the Section 11 exception process.

Cryptographic implementations must be crypto-agile. In a new implementation, applications must not hard-code a cryptographic algorithm or parameter set, and algorithm selection must be configurable so that an algorithm can be replaced without application code changes. An existing system that cannot rotate an algorithm by configuration must follow the remediation route rule of the Crypto-agility section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) (component replacement, isolation or decommissioning, with evidence of the route chosen). Procurement of HSMs, cloud key management services and cryptographic vendors must include PQC capability (support for the approved ML-KEM and ML-DSA parameter sets), consistent with the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md).

### 5.2 Key distribution

Symmetric keys distributed via encrypted channels (TLS 1.3+). Asymmetric key exchange via authenticated PKI.

### 5.3 Key storage

Keys stored in dedicated Hardware Security Modules (HSMs) or a cloud key management service (KMS). Keys must never be stored in plaintext or embedded in source code. These prohibitions are absolute and are not subject to the Section 11 exception process.

### 5.4 Key rotation

Encryption keys rotated at least every 90 days for Restricted data and annually for other categories. Immediate rotation required after personnel changes or suspected compromise. This classification baseline and the key-type cadence in the Cryptographic Key Lifecycle Management Framework are independent axes; where both apply to a key, use the shorter applicable interval. NIST SP 800-57 Part 1 (section 5.3.6) derives a key's cryptoperiod from its type, usage environment, and data characteristics jointly, as rough guidance rather than a fixed one-to-one mapping.

### 5.5 Key destruction

Retired or expired secret (symmetric) and private keys are destroyed, including every copy (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4), by zeroization where the storage supports it (the key sanitization technique recommended by NIST SP 800-88 Rev. 2, section 3.2.3, for the target cryptographic keys of a cryptographic erase), otherwise by another method, in either case removing all traces of the key so that it cannot be recovered by physical or electronic means (as NIST SP 800-57 Part 1 Rev. 5, section 8.3.4, requires for secret and private keys), subject to the following retention requirements. Retain a data-encryption key until the data it protects has been re-encrypted under a new key or destroyed. Retain a key-wrapping key while any key it protects is still needed (NIST SP 800-57 Part 1 Rev. 5, section 5.3.6). Before destruction, confirm whether a legal hold or investigation covers data the key protects, directly or through a key it wraps. The check follows rule 2's two-part confirmation, as set out in the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), section 7.1. Recorded hold status alone does not complete the check. Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead confirms whether an investigation under the [Security Incident Response Procedure](procedure-security-incident-response.md) treats that data or the key as evidence. Only Legal Counsel confirms whether an investigation by an external authority does so, and whether a hold is required but not yet recorded. Retain the key if a hold or investigation applies, or either part of the check is incomplete. The key stays retained until Legal Counsel, in writing, releases the hold or narrows it so that it no longer covers that data. For an investigation without a legal hold, it stays retained until Legal Counsel confirms in writing that the investigation no longer treats that data or the key as evidence. A retired or expired public key or public-key certificate is not subject to the all-traces destruction requirement (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4). As an organizational rule, it is removed from active use and distribution so that it is not used to apply new cryptographic protection. It is retained or archived for as long as needed to verify information signed with the corresponding private key (section B.3.1.2); otherwise it may be retained or destroyed (section 8.3.4), subject to the legal hold and investigation check above. For a public key, data the key protects includes information signed with the corresponding private key. Destruction events are logged in the Key Lifecycle Register and retained for seven years.

---

## 6. Cryptographic algorithms and hashing

| Category | Approved Algorithms |
|---|---|
| Symmetric encryption | AES-256, ChaCha20-Poly1305 (ChaCha20-Poly1305 is an organizational approval outside the NIST approvals in NIST SP 800-131A Rev. 2, which does not name it). TLS 1.3 interoperability carve-out: AES-128-GCM is permitted only as the TLS 1.3 cipher suite `TLS_AES_128_GCM_SHA256`, which RFC 9846 makes mandatory to implement (RFC 9846 is not held in the reference base <!-- ref-absence: RFC 9846 -->), and AES-256 is preferred. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Asymmetric encryption | RSA-4096, ECC P-384 or stronger for new keys and certificates. X25519 is approved by the organization for use only as the classical component of hybrid key exchange; this is an organizational approval, and no NIST approval of X25519 is claimed. The X25519 specification is not held in the reference base; confirm X25519 against its specification before treating this approval as verified. <!-- ref-absence: X25519 --> RSA-2048 and ECC P-256 keys and certificates already in use stay acceptable until they are retired as the Phase 5: Full production migration section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) sets, subject to that phase's exceptions. External deadlines, the NIST IR 8547 (2026) dates included, bind the organization only as the roadmap's rule for binding and adopted external deadlines in its Phased migration roadmap and External timelines sections provides. New keys and certificates must use the floor above. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Hashing | SHA-512, BLAKE2b-512, for integrity hashing where the organization selects the algorithm (for example log, document, evidence and data integrity). Where an external specification or ecosystem interface mandates a digest algorithm or format (for example OCI image digests, SLSA and in-toto provenance, Sigstore signatures, SBOM component hashes, or git object identifiers), that algorithm is used only for interoperability within that interface, and the governing specification is documented. Password-based encryption (its own row in this table), and key derivation and TLS (section 4), are governed separately; message authentication is governed by its own row in this table, and signature algorithms are not integrity hashing and are outside this row. Integrity values already recorded keep the algorithm they were recorded with; new values use SHA-512 or BLAKE2b-512. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Message authentication | HMAC-SHA-512 or HMAC-SHA-384 (NIST FIPS 198-1), or KMAC256 (NIST SP 800-185), for new message-authentication codes where the organization selects the algorithm. Keys are at least 256 bits and meet any larger minimum the applicable protocol sets. Existing HMAC-SHA-256 keys and tokens migrate to the approved algorithms at their next rotation. Keyed hashing for pseudonymization uses the same algorithms and key sizes. HMAC used inside key derivation (section 4) or password-based encryption (its own row), and the authentication tags of authenticated encryption (section 4 and the Symmetric encryption row), are governed by those entries, not by this row. Where an external specification or ecosystem interface mandates a MAC algorithm (for example JWT HS256 for interoperability with a third-party service), that algorithm is used only within that interface, and the governing specification is documented. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Password-based encryption | Argon2id (preferred) at minimum m=19456 (19 MiB), t=2, p=1; or PBKDF2-HMAC-SHA256 at minimum 600,000 iterations (PBKDF2-HMAC-SHA512 at minimum 220,000), per the OWASP Password Storage Cheat Sheet. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Post-quantum cryptography | ML-KEM (derived from CRYSTALS-Kyber; NIST FIPS 203 (2024)) for key encapsulation, ML-DSA (derived from CRYSTALS-Dilithium; NIST FIPS 204 (2024)) for digital signatures, and SLH-DSA (NIST FIPS 205 (2024)) where a conservative hash-only signature assumption is required; stateful hash-based signatures (LMS, HSS, XMSS, XMSS^MT) under NIST SP 800-208 (2020) for firmware and code signing only. The parameter tiers, the hybrid position, the key combiner rule and the ISM applicability limits are those of the Target PQC algorithms and Parameter sets and NIST security categories sections of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md), and the module rule for stateful hash-based signature keys is section 5.1. NIST SP 800-208 (2020) prohibits exporting the private keying material of a stateful hash-based signature key, and as an organizational rule that key must not be escrowed or backed up either. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |

Retirement of every classical-only public-key algorithm for certificates and keys in this table, and removal of the classical components of hybrid key establishment and of hybrid signatures, X25519 included, follow the Phase 5: Full production migration and Phase 6: PQC transition decision and cutover sections of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md), with the exceptions those sections name. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. The public-profile exception, which the roadmap's Phase 3: Pilot and new systems section governs (eligibility, approval through the Section 11 exception process before use, evidence, endpoint, review and reporting), covers only the certificates of a publicly trusted profile, including the classical signature component in them, and never a classical key-establishment component. The X25519 specification is not held in the reference base; confirm X25519 against its specification before treating this reference as verified. <!-- ref-absence: X25519 -->

Hybrid key establishment must follow the key combiner rule of the Target PQC algorithms section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs.

Australian ISM note: for a system bound by the Australian ISM (June 2025), the ISM applicability limits and the ISM transition in the Target PQC algorithms and Parameter sets and NIST security categories sections of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) govern its post-quantum choices, the Australia row of the roadmap's External timelines section records the algorithms that the ISM will not approve beyond 2030, and the ISM's other cryptographic requirements govern for such a system where they are stricter than this policy.

---

## 7. Cloud and SaaS encryption requirements

### 7.1 Cloud storage

Cloud storage must enforce:

- Customer-managed keys (CMK) with a defined rotation schedule.
- Audit logging for all key access and rotation events.
- Integration with centralized Key Management Service (KMS).

### 7.2 Cloud productivity and collaboration platforms

Cloud productivity platform, collaboration platform, and file storage must use sensitivity labels and encryption policies mapped to classification levels per the Data Classification and Handling Standard.

### 7.3 Data loss prevention

DLP enforcement must block or encrypt Restricted and Confidential data shared externally.

---

## 8. Sector-programme trade-data protection

### 8.1 Encryption requirements

ISO 28000:2022 is not held in the reference base; confirm its requirements against the standard before treating an ISO 28000 attribution here as verified. <!-- ref-absence: ISO 28000:2022 -->

Where the organization participates in a sector programme for trade and customs data (for example, BASC-certified operations), all trade, customs, and cargo data that the programme covers must:

- Be encrypted at rest and in transit under the organization's trade-data protection controls and, where the organization operates an ISO 28000:2022 supply-chain security management system, consistent with that system (see the ISO 28000:2022 note above).
- Utilize PKI authentication for customs and government system integration.
- Maintain tamper-proof audit logs of encryption and decryption events.

### 8.2 Key custody

Trade-data decryption keys must remain under organizational custody only.

### 8.3 Violations

Unauthorized decryption, key export, or sharing constitutes a critical security violation and triggers investigation under the Incident Response Procedure.

---

## 9. AI and data encryption requirements

### 9.1 Dataset encryption

AI datasets containing personal or proprietary information must be encrypted in transit and at rest.

### 9.2 Key separation

Encryption keys must be separate from AI training environments and stored in secure HSMs.

### 9.3 Model encryption logs

Model encryption logs must be linked to AI system entries in the AI Audit Repository.

### 9.4 Explainability files

Model explainability files (e.g., SHAP/LIME outputs) must be encrypted and access-controlled per Restricted classification.

---

## 10. Monitoring and compliance

| Activity | Frequency | Owner |
|---|---|---|
| Continuous encryption compliance monitoring via SIEM and KMS dashboards | Ongoing | CISO / IT Operations |
| Encryption compliance audit | Quarterly | CISO and Compliance Manager |
| Sector-programme audit of programme-specific encryption (for example, the customs-data and cargo-communications encryption controls the organization applies to its BASC-certified operations) | At the cadence stated by the relevant sector annex | Sector-conditional role per the annex; see [`compliance/`](../compliance/) |
| Findings and remediation actions logged in CAPA Register | Per finding | Compliance / GRC Programme Manager |

---

## 11. Exceptions

### 11.1 Standard exceptions

Exceptions require:

- Approval through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md), with CISO co-approval (encryption exceptions are security-related) in addition to, not in place of, the risk-tier approver.
- Documented business justification and risk assessment.
- A temporary exception record in the Exception Register; duration and renewal per that policy's §4.3.

### 11.2 Sector-programme exceptions

Where the organization adopts additional encryption controls for a sector programme (for example, for customs data in BASC-certified operations), exceptions to those programme-specific controls follow the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (with CISO co-approval, as security-related exceptions) and additionally are not permitted unless explicitly authorized by the sector-conditional role defined by the relevant sector annex and the Enterprise Risk Committee. This sector overlay is deliberately stricter than the baseline trade-and-customs limb of §4.2.2 (compliance-officer co-approval with ERC notification); the stricter requirement governs. See [`compliance/`](../compliance/).

---

## 12. Continual improvement

### 12.1 Annual review

The CISO and AIGC must review encryption standards annually against evolving regulatory and quantum requirements and, where the organization participates in a sector programme, against that programme's requirements (for example, BASC).

### 12.2 Lessons learned

Lessons learned from incidents or audits feed into the continual improvement cycle.

### 12.3 Policy metrics

| Metric | Description |
|---|---|
| Encryption coverage | Coverage by classification level |
| Key rotation SLA adherence | Percentage of keys rotated within scheduled windows |
| Trade-data encryption compliance rate | Where the organization participates in a sector programme (for example, BASC), success rate across the regions that programme covers |
| PQC algorithm adoption progress | Percentage of eligible systems migrated to hybrid or PQC schemes |

---

## 13. Framework alignment

| Framework | Reference |
|---|---|
| ISO/IEC 27002:2022 | §8.24: Use of cryptography |
| ISO/IEC 27017:2026 | 8.24, Table 43: Guidance for use of cryptography (cloud services) |
| COBIT 2019 | DSS05.03: Manage endpoint security |
| CSA CCM v4.1 | CEK-01: Encryption and Key Management |
| CSA CCM v4.1 | CEK-02: CEK Roles and Responsibilities |
| CSA CCM v4.1 | CEK-03: Data Protection |
| CSA CCM v4.1 | CEK-04: Encryption Algorithm |
| NIST SP 800-57 Part 1 Rev. 5 | Recommendation for Key Management, Part 1: General (May 2020) |
| NIST FIPS 197-upd1 | Advanced Encryption Standard (AES) (November 2001, updated May 2023) |
| NIST SP 800-38D | Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC (November 2007) |
| NIST SP 800-131A Rev. 2 | Transitioning the Use of Cryptographic Algorithms and Key Lengths (March 2019) |
| NIST SP 800-208 (2020) | Recommendation for Stateful Hash-Based Signature Schemes |
| NIST FIPS 203 (2024) | Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM) (August 2024) |
| NIST FIPS 204 (2024) | Module-Lattice-Based Digital Signature Standard (ML-DSA) (August 2024) |
| NIST FIPS 205 (2024) | Stateless Hash-Based Digital Signature Standard (SLH-DSA) (August 2024) |
| PCI DSS v4.0.1 | Requirement 3: Protect Stored Account Data |
| ETSI EN 304 223 V2.1.1 (2025-12) | Provision 5.2.1-4: protection of sensitive data, such as training or test data, against unauthorized access; informative implementation guidance ETSI TR 104 128 V1.1.1 (2025-05) 6.5.5 (Provision 5.2.1-4, written against the predecessor ETSI TS 104 223), example measures: encryption at rest and in transit, including model artifacts and training data |
| BASC International Security Standard 6.0.2/6.0.3 (2022) | Trade and Customs Data Security (example sector programme; applies where the organization participates in BASC) |
| WCO SAFE Framework (2025 edition) | Annex IV element F (Information Exchange, Access and Confidentiality) |
| ISO 28000:2022 | Supply-Chain Security and Resilience. ISO 28000:2022 is not held in the reference base; confirm its requirements against the standard before treating this alignment as verified. <!-- ref-absence: ISO 28000:2022 --> |

The WCO SAFE Framework row, like the BASC row, is an example sector programme and applies only where the organization participates in a programme under it.

---

*This document is released under CC BY-SA 4.0.*



**End of Document**
