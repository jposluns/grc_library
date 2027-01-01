# Cryptographic Key Lifecycle Management Framework

**Document Title:** Cryptographic Key Lifecycle Management Framework\
**Document Type:** Framework\
**Version:** 2.5.3\
**Date:** 2027-01-01\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`security/procedure-cryptographic-key-operations.md`](procedure-cryptographic-key-operations.md), [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md), [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md), [`supply-chain/procedure-supplier-audit.md`](../supply-chain/procedure-supplier-audit.md), [`security/register-approved-key-agreement-protocols.md`](register-approved-key-agreement-protocols.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material cryptographic standard or regulatory change\
**Repository Path:** [`security/framework-cryptographic-key-lifecycle.md`](framework-cryptographic-key-lifecycle.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This framework establishes the strategic governance, lifecycle controls, and operational standards for managing cryptographic keys across the organization's IT, OT and cloud environments and, where the organization participates in a sector programme, its trade environments (for example, BASC-certified ones). It defines a unified structure for key generation, distribution, storage, rotation, revocation, and destruction, aligned with NIST SP 800-57 and ISO/IEC 27002:2022 §8.24, and applicable to sector-programme trade environments where the organization participates in such a programme (for example, BASC or WCO SAFE; WCO SAFE prescribes no cryptographic algorithm or migration deadline, and any BASC-specific requirement is stated in the relevant sector annex).

---

## Scope

Applies to all enterprise systems, databases, applications, network devices, and, where the organization participates in a sector programme, its sector-programme logistics systems (for example, BASC-certified systems) utilizing cryptography. Covers symmetric keys (for the algorithms that section 2 approves), asymmetric key pairs (RSA, ECC, PQC, and hybrid classical plus PQC), API tokens, SSH keys, digital certificates, and HSM-managed keys. For the keys of the encryption built into a managed phone, tablet, or computer, section 5 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) sets which of these rules the key store of the device replaces, and which rules apply to its recovery keys instead.

---

## 1. Key lifecycle phases

| Phase | Objective | Core Activities |
| --- | --- | --- |
| **Generation** | Securely create cryptographic keys using approved algorithms and entropy sources. | HSM-based key creation; PQC key generation (ML-KEM and ML-DSA), standalone or in hybrid combination with ECC, under the hybrid position of the Target PQC algorithms section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md). An approved protocol is a protocol approved by Security Architecture, which also approves key generation requests (Cryptographic Key Operations Procedure, section 1.2), and listed in the [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md). A private or public ephemeral key-agreement key generated within an approved protocol is outside the ITSM request, Security Architecture approval, dual control at generation and generation logging (that procedure's steps 1.1, 1.2, 1.4 and 1.6; exemption stated in 1.1); the module requirement in that procedure's section 1.3 still applies to it. A symmetric session key derived within an approved protocol from an ephemeral key agreement is treated in this framework as a private ephemeral key-agreement key (Cryptographic Key Operations Procedure, section 1.1). An ephemeral key-agreement key includes an ML-KEM key pair generated for a single execution of an approved protocol and destroyed within it, and the ephemeral keys of a hybrid (classical plus ML-KEM) key agreement within an approved protocol; a static ML-KEM key pair and its seed are not ephemeral and keep every lifecycle control (that procedure, section 1.1). |
| **Registration** | Record metadata in the Key Lifecycle Register (KLR) for audit. | Assign unique ID, owner, usage scope, and validity period. |
| **Distribution** | Deliver keys securely to authorized endpoints or systems. | Use PKI, or APIs encrypted with a protocol that the In Transit row in section 4 of the Encryption and Key Management Policy allows; enforce MFA and RBAC. The export of a public ephemeral key-agreement key to the peer within an approved protocol is outside this row (Cryptographic Key Operations Procedure, section 3.1). |
| **Storage** | Keep each key only in the stores that section 5.3 of the Encryption and Key Management Policy allows. An API token or another secret of a service stays in the store that "Category 2 escrow" in Section 2 of the Key Escrow and Recovery Procedure names for it. | People reach a key only through a named role with a business need, and each access is logged. A legal or investigative request for a key goes to Legal Counsel and follows Sections 3 and 4 of the [Key Escrow and Recovery Procedure](procedure-key-escrow-and-recovery.md). |
| **Activation** | Enable keys for cryptographic operations. | Integration with encryption libraries and system credentials. |
| **Rotation** | Periodically replace active keys to reduce risk of compromise. | Rotate symmetric keys every 90 days; asymmetric every 12 months. These are key-type baselines; where a key also carries a data-classification cadence (see the Encryption and Key Management Policy), apply the shorter applicable interval. NIST SP 800-57 Part 1 (section 5.3.6) sets a key's cryptoperiod from its type, usage environment, and data characteristics together, as rough guidance rather than a fixed one-to-one mapping. |
| **Revocation** | Immediately invalidate compromised keys and keys revoked for other reasons, except where people's safety or care comes first (Cryptographic Key Operations Procedure, section 6.1). | Update CRL or OCSP for revocation only, including a certificate superseded at rotation before it expires, which is revoked on the CRL; an expired certificate needs no CRL action. Apart from that CRL entry, a key retired at rotation or at the end of its validity is not revoked, and its status is set as in the Status field in section 3. Remove a revoked or retired key from use for applying new cryptographic protection in all dependent systems. Controlled access for decryption or verification may be retained where the key's state and recipient-usage period permit, until dependent data is re-encrypted or destroyed, as set out in the Cryptographic Key Operations Procedure, section 6.2, step 4 (NIST SP 800-57 Part 1 Rev. 5, sections 5.3.6, 7.4 and 7.5); for a compromised symmetric key or the public key that corresponds to a compromised private key, this processing is done only under highly controlled conditions where the users of the information are fully aware of the possible consequences (section 7.5), and the CISO approves each such use and its conditions, and the approval, the conditions, the users told of the consequences and the period of use are recorded in the KLR. As an organizational rule, a compromised private key is not used for any processing; section 7.5 names only a compromised symmetric key or the public key that corresponds to a compromised private key as usable for processing. A public key or public-key certificate is also removed from active use and distribution and retained or archived as set out in the Destruction row. |
| **Destruction** | Securely destroy obsolete or retired secret and private keys. | Destroy a data-encryption key only after the data it protects is re-encrypted or destroyed, and retain a key-wrapping key while any key it protects is still needed (Encryption and Key Management Policy, section 5.5). Before destruction, confirm whether a legal hold or investigation covers data the key protects, directly or through a key it wraps. The check follows rule 2's two-part confirmation, as set out in the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), section 7.1. Recorded hold status alone does not complete the check. Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2) confirms whether an investigation under the [Security Incident Response Procedure](procedure-security-incident-response.md) treats that data or the key as evidence. Only Legal Counsel confirms whether an investigation by an external authority does so, and whether a hold is required but not yet recorded. Retain the key if a hold or investigation applies, or either part of the check is incomplete. The key stays retained until Legal Counsel, in writing, releases the hold or narrows it so that it no longer covers that data. For an investigation without a legal hold, it stays retained until Legal Counsel confirms in writing that the investigation no longer treats that data or the key as evidence. Destroy every copy of a secret or private key (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4), and perform zeroization where the storage supports it (the key sanitization technique NIST SP 800-88 Rev. 2, section 3.2.3, recommends for the target cryptographic keys of a cryptographic erase), otherwise use another destruction method, in either case removing all traces of the key so that it cannot be recovered by physical or electronic means (as NIST SP 800-57 Part 1 Rev. 5, section 8.3.4, requires for secret and private keys); fill in the Destruction Record in the KLR, which is the certificate of destruction. A retired or expired public key or public-key certificate is not subject to the all-traces destruction requirement (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4). As an organizational rule, remove it from active use and distribution so that it is not used to apply new cryptographic protection. Retain or archive it for as long as needed to verify information signed with the corresponding private key (section B.3.1.2); otherwise it may be retained or destroyed (section 8.3.4), subject to the legal hold and investigation check above. An asymmetric public authorization key is instead destroyed when the corresponding private key is destroyed (NIST SP 800-57 Part 1 Rev. 5, section 7.2, State Transition 5). For a public key, data the key protects includes information signed with the corresponding private key. A private ephemeral key-agreement key is destroyed within the protocol immediately after use, and the corresponding public ephemeral key-agreement key when the private key is destroyed (State Transition 5); neither has a KLR entry, and both are outside the check and the certificate of destruction in this row (Cryptographic Key Operations Procedure, section 7.1). The protocol's or system's own logging is the record of their destruction, which State Transition 5 requires to be recorded (see SP 800-152). |

---

## 2. Key management controls

**Approved algorithms:**

- Symmetric: for stored data, only the methods that section 4 of the Encryption and Key Management Policy names for it; for other uses, only the methods that the Symmetric encryption row in section 6 of that policy names, AES-128-GCM only as the TLS 1.3 interoperability carve-out in that row permits; for a system bound by the Australian ISM (June 2025), only the selection that The quantum threat section of the roadmap sets for an ISM-bound adopter (AES-256). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs.
- Asymmetric: RSA-4096, ECC P-384, ML-KEM and ML-DSA (PQC), standalone or in hybrid combination with a classical algorithm (the hybrid position and the parameter tiers are those of the Target PQC algorithms and Parameter sets and NIST security categories sections of the roadmap; see section 6), and SLH-DSA (NIST FIPS 205 (2024)) where a conservative hash-only signature assumption is required; Ed25519 only for digital signatures, not for certificates, in a module whose validation covers it (Encryption and Key Management Policy, section 6); X25519 only as the classical component of hybrid key exchange, as an organizational approval (Encryption and Key Management Policy, section 6). The X25519 specification is not held in the reference base; confirm X25519 against its specification before treating this reference as verified. <!-- ref-absence: X25519 --> On NIST's page Cryptographic Algorithm Transitions (30 December 2026; not held in the reference base <!-- ref-absence: NIST page Cryptographic Algorithm Transitions, Transition Timelines -->), Ed25519 is deprecated now and disallowed for new protection after 31 December 2027, and RSA-4096 and P-384 are deprecated after 31 December 2028; the CISO reviews this approval under the Review Frequency of this framework. For a system bound by the Australian ISM (June 2025), the roadmap's ISM applicability limits govern (section 6). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs.
- Hashing: SHA-512 or BLAKE2b-512; for a system bound by the Australian ISM (June 2025), only the selection that The quantum threat section of the roadmap sets for an ISM-bound adopter (SHA-512). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs.

**Control requirements:**

- Key separation is mandatory: encryption, signing, and authentication keys must be segregated.
- Dual control is required for any key activation or export operation, except the activation of a private or public ephemeral key-agreement key by its use within an approved protocol and the export of the public ephemeral key-agreement key to the peer within that protocol.
- All root and master keys are stored in Hardware Security Modules (HSMs) that meet the module validation rule of the Encryption and Key Management Policy, section 5.1, and key generation must follow the same rule, which this framework does not restate; a stateful hash-based signature key also follows the hardware-only rule below.
- PQC and hybrid key issuance in PKI environments must follow the hybrid position and the Public and private PKI rules of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) (its Target PQC algorithms and Migration scope sections); the certificate profiles, including hybrid S/MIME profiles on the private PKI only, are those of the [Certificate Authority Management Standard](../operations/standard-certificate-authority-management.md), section 7.
- Hybrid key establishment must follow the key combiner rule of the roadmap's Target PQC algorithms section. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs.
- Stateful hash-based signatures (LMS, HSS, XMSS, XMSS^MT) are allowed for firmware and code signing only, under the NIST SP 800-208 (2020) conditions that the Choosing a signature algorithm paragraph of the roadmap's Parameter sets and NIST security categories section adopts in full, within the roadmap's ISM applicability limits, and under the module validation rule of the Encryption and Key Management Policy, section 5.1; these keys must not be generated or used for signing in software alone. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs.
- A stateful hash-based signature private key is excluded from the dual-control export rule above and from every key-copy, backup and escrow rule in this framework and in the Key Escrow and Recovery Procedure. NIST SP 800-208 (2020) prohibits exporting its private keying material, and as an organizational rule it must not be escrowed or backed up either. For resilience against module failure, the organization uses the options NIST SP 800-208 (2020) describes instead of copies: several stateful keys on different modules whose signatures relying parties accept, or HSS or XMSS^MT with trees instantiated on different modules. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs.
- The private key of a signing key pair (classical, hybrid, ML-DSA or SLH-DSA) and its seed must never be escrowed; only key-establishment and encryption private keys and their seeds may be escrowed, under the Key Escrow and Recovery Procedure, Section 9, item 4, which also sets the conditions for any backup of a signing private key.

---

## 3. Key lifecycle register (KLR)

All cryptographic keys must be registered in the Key Lifecycle Register with the following mandatory fields, except a private or public ephemeral key-agreement key, which is destroyed within the protocol as set out in the Destruction row in section 1, has no KLR entry, and is outside every requirement in this framework to record in or read from the KLR, and except the keys of the encryption built into a managed phone, tablet, or computer, as section 5 of the Encryption and Key Management Policy sets (its recovery keys included):

| Field | Requirement |
| --- | --- |
| Key ID | Unique identifier assigned at generation |
| CBOM Entry Reference | CBOM document reference and stable entry ID within that document, where applicable |
| Key Type | Symmetric, asymmetric, certificate, token |
| Algorithm | AES-256, RSA-4096, ECC P-384, ML-KEM, etc. |
| Key Length | In bits; for a PQC key, the parameter set below stands for it |
| Parameter Set | For a PQC key, the parameter set (for example, ML-KEM-768 or ML-DSA-65) |
| Mode or Method | The mode or method that the key is used with, as sections 4 and 6 of the Encryption and Key Management Policy name it (for an AES-256 key, for example, GCM, XTS, or KW); "not applicable" where the key has none |
| Kind of Use | Stored data, data in transit, key wrapping, signature, or another kind, which is named. For a key in XTS mode, also the whole disk or volume that it encrypts. With the mode or method, this field lets Internal Audit check the key against the policy. A key registered before 2026-12-26 gets these two fields at its next rotation |
| Owner | Role title of responsible party |
| Usage Scope | System, application, or service authorized to use the key |
| Validity Period | Issue date and expiry date |
| Rotation Schedule | Next scheduled rotation date |
| Storage Location | The HSM, key management service, or other approved store that holds the key |
| Activation Record | Activation date, activating operator, witnessing or authenticating Key Custodian, and target system (Cryptographic Key Operations Procedure, section 4.2) |
| Status | Pre-activation, active, suspended, deactivated, compromised, revoked, or destroyed; pre-activation applies from generation until the key is authorized for use (NIST SP 800-57 Part 1 Rev. 5, section 7.1); compromised applies to a key whose integrity, or confidentiality where the key requires confidentiality protection, is suspect or that has been provided to or determined by an unauthorized entity, and to both keys of a compromised key pair (sections 7.2 and 7.5); revoked applies to a key revoked for reasons other than compromise; a key retired at rotation or at the end of its validity, including a key whose certificate is superseded at rotation and revoked on the CRL, is deactivated (NIST SP 800-57 Part 1 Rev. 5, section 7.2, State Transition 8), except that the following keys are destroyed (State Transition 5), as set out in the Cryptographic Key Operations Procedure, section 6.1: a private signature key or private authentication key at the end of its originator-usage period, a symmetric RBG key when it is replaced by a new key or when the RBG will no longer be used, a symmetric master or key-derivation key or a symmetric authorization key at the end of its originator-usage period, an asymmetric private authorization key at the end of its cryptoperiod, and an asymmetric public authorization key when the corresponding private key is destroyed; a key in this list that is not yet destroyed, unless its status is revoked or compromised, including one retained for a legal hold or investigation under that procedure's section 7.1, is deactivated until its status is set to destroyed under that procedure's section 7.2, step 6; a retired or expired public key or public-key certificate retained or archived under the Destruction row in section 1 is deactivated (NIST SP 800-57 Part 1 Rev. 5, section 7.4) unless its status is revoked or compromised |
| Key Copies | For a secret or private key, list each copy, its location and its holder; not applicable to public keys. Keep this list current as copies are made, distributed, escrowed or destroyed, using distribution events logged under the Cryptographic Key Operations Procedure, section 3.4, and escrow and backup records; these are also sources used in that procedure's section 7.2, step 1 |
| Destruction Record | Destruction method, date and operator for every destroyed key; for a public key or public-key certificate retained or archived instead of destroyed, record the retention or archive location and reason; for a secret or private key, record the method, date and operator for each copy, including the provider's or holder's documented destruction method where applicable; for a destroyed key, this record is the certificate of destruction, with the details that the Cryptographic Key Operations Procedure, section 7.2, step 7, sets, and no second document is needed |

The cryptographic asset inventory for the post-quantum migration, covering each system, protocol and library that uses cryptography, is the cryptographic bill of materials (CBOM) that the Phase 1: Discovery and inventory section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) requires in the adopter's asset inventory; it is not kept in this register. Each persistent key that the CBOM covers must be registered in the Key Lifecycle Register and linked to its CBOM entry, as that section requires.

---

## 4. Governance and accountability

| Role | Responsibility |
| --- | --- |
| **CISO** | Owns key management policy; approves the post-quantum standards that the Standards and architecture phase of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) adopts, and the PQC record standards (the [Cryptographic Inventory Standard](standard-cryptographic-inventory.md) and the [Crypto-Agility Standard](standard-crypto-agility.md)), while the CIO approves the other encryption standards (Encryption and Key Management Policy, section 3); approves once, in addition to Security Architecture, each approved protocol used for ephemeral key-agreement keys on high-sensitivity systems, in place of per-key approval of their activation (Cryptographic Key Operations Procedure, section 4.3); approves each use of a compromised key that the Revocation row in section 1 permits (a compromised symmetric key or the public key that corresponds to a compromised private key) for processing under controlled conditions, and those conditions (NIST SP 800-57 Part 1 Rev. 5, section 7.5), with the approval, the conditions, the users told of the consequences and the period of use recorded in the KLR; approves roadmap matters as the roadmap's Governance and accountability section sets, with the Chief Information Officer consulted (a deviation follows the roadmap's risk-tier exception process); reviews KLR quarterly. |
| **Security Architecture** | Designs key management architecture; selects approved algorithms and HSM platforms; approves the protocols within which the ephemeral key-agreement key exemptions in this framework apply, and maintains the Approved Key-Agreement Protocols Register. |
| **IT Operations** | Executes key rotation, distribution, and revocation procedures. |
| **Internal Audit** | Verifies KLR completeness and control adherence annually. |

Sector-conditional roles (for example, a BASC Regional Compliance Officer who maintains trade-system key registrations for BASC-certified operations) apply where the organization participates in a covered sector programme; see [`compliance/`](../compliance/).

---

## 5. Sector-programme cryptographic integration

Where the organization participates in a sector programme for trade and customs systems (for example, BASC or WCO SAFE AEO participation), the organization must apply its own cryptographic baseline to those systems (AES-256, for stored data only with a method that the At Rest row in section 4 of the Encryption and Key Management Policy allows, with the post-quantum migration that the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) sets; WCO SAFE prescribes no cryptographic algorithm or migration deadline, and the [BASC Information Security Policy](../compliance/logistics/policy-basc-information-security.md) names no cryptographic algorithm), and the keys used for sector-programme communications must:

- Be uniquely identifiable in the Key Lifecycle Register.
- Have documented ownership by the sector-conditional role defined by the relevant sector annex (for example, a BASC Regional Compliance Officer for the BASC programme). Where no annex defines one, the Chief Compliance Officer assigns the role, as section 3 of the [Legal and Regulatory Compliance Policy](../compliance/policy-legal-and-regulatory-compliance.md) sets.
- Be rotated at the cadence stated by the annex (default: annually unless the annex specifies a shorter interval). Neither the annex nor this default lengthens the intervals in the Rotation row of section 1 or in section 5.4 of the Encryption and Key Management Policy: the shortest applies.
- Be validated during sector-programme audits.
- Have audit evidence retained for the period stated by the annex (default: 7 years).

See [`compliance/`](../compliance/) for the sector annex applicable to the organization's covered programmes.

---

## 6. Post-quantum cryptography transition

The organization's post-quantum migration follows the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md). Its Phased migration roadmap section governs the act-now programme, the six phases with their deliverables, test gates and service tiers, and the rule for binding and adopted external deadlines; this framework does not restate them. Each item below names a phase, points to the roadmap section that governs it, and adds only what this framework carries:

1. Discovery and inventory: as the roadmap's Phase 1: Discovery and inventory section sets, with the cryptographic asset inventory kept as that section's CBOM in the adopter's asset inventory; this framework carries the Key Lifecycle Register entry of each persistent key the CBOM covers, linked to its CBOM entry (section 3).
2. Standards and architecture: as the roadmap's Phase 2: Standards and architecture section sets, including the private PQC certificate authority hierarchy and its category 5 root under the roadmap's Implementation safeguards; this framework carries the PQC requirements that phase requires of it.
3. Pilot and new systems: as the roadmap's Phase 3: Pilot and new systems section sets, which requires PQC for each applicable public-key function of a pilot or new system and governs the public-profile exception.
4. Production migration: high priority systems: as the roadmap's Phase 4: Production migration: high priority systems section sets, with encrypted backups under the rewrapping and rekeying rule of its Compensating controls subsection.
5. Full production migration: as the roadmap's Phase 5: Full production migration section sets, which covers all Tier 2, Tier 3 and Tier 4 systems and the remaining public-key functions of Tier 1 systems, with that section's exceptions; symmetric encryption, hashing and message authentication follow section 2 and the Encryption and Key Management Policy.
6. PQC transition decision and cutover: as the roadmap's Phase 6: PQC transition decision and cutover section sets, with that section's time-limited exception and the public-profile exception that the roadmap's Phase 3: Pilot and new systems section governs.

External deadlines, the dates of NIST's page Cryptographic Algorithm Transitions (section 2) included, bind the organization only as the roadmap's rule for binding and adopted external deadlines in its Phased migration roadmap and External timelines sections provides.

ML-KEM (key encapsulation; derived from CRYSTALS-Kyber, NIST FIPS 203 (2024)) and ML-DSA (digital signatures; derived from CRYSTALS-Dilithium, NIST FIPS 204 (2024)) are the primary PQC algorithms the organization designates; both standards were published in August 2024. The "ML-KEM" / "ML-DSA" names are the official NIST designations; the older "Kyber" / "Dilithium" names come from the CRYSTALS submissions from which the standards derive. Their parameter tiers, the hybrid position and the ISM applicability limits are those of the roadmap's Target PQC algorithms and Parameter sets and NIST security categories sections.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 27002:2022 | §8.24: Use of cryptography | Key management lifecycle governance |
| NIST SP 800-57 Part 1 Rev. 5 | Recommendation for Key Management, Part 1: General | Key generation, rotation, and destruction |
| NIST SP 800-57 Part 2 Rev. 1 | Recommendation for Key Management, Part 2: Best Practices for Key Management Organizations | Key management organization practices |
| NIST SP 800-57 Part 3 Rev. 1 | Recommendation for Key Management, Part 3: Application-Specific Key Management Guidance | Application-specific key management |
| NIST SP 800-208 (2020) | Recommendation for Stateful Hash-Based Signature Schemes | Stateful hash-based signature key management (LMS, HSS, XMSS, XMSS^MT) |
| NIST FIPS 203 (2024), NIST FIPS 204 (2024) and NIST FIPS 205 (2024) | ML-KEM, ML-DSA and SLH-DSA Standards | PQC algorithm selection |
| NIST FIPS 197-upd1 | Advanced Encryption Standard (AES) (November 2001, updated May 2023) | AES-256 in the approved symmetric algorithms |
| NIST FIPS 186-5 (2023) | Digital Signature Standard (DSS) (February 2023) | RSA, ECDSA, and EdDSA (Ed25519) digital signatures in the approved asymmetric algorithms |
| NIST FIPS 180-4 | Secure Hash Standard (SHS) (August 2015) | SHA-512 in the approved hashing algorithms |
| NIST SP 800-131A Rev. 2 | Transitioning the Use of Cryptographic Algorithms and Key Lengths (March 2019) | Acceptability of NIST-approved algorithms and key lengths; its transition guidelines are superseded by the NIST page that section 2 names |
| NIST SP 800-90B | Recommendation for the Entropy Sources Used for Random Bit Generation (January 2018) | Entropy sources for the random bit generation used in key generation |
| NIST SP 800-130 | A Framework for Designing Cryptographic Key Management Systems (August 2013), 6.2.1 Metadata Elements | Key metadata recorded in the Key Lifecycle Register |
| COBIT 2019 | DSS05: Managed Security Services | Security service controls |
| CSA CCM v4.1 | CEK-01: Encryption and Key Management | Cloud key management controls |
| CSA CCM v4.1 | CEK-04: Encryption Algorithm | Approved encryption algorithm standards |
| CSA CCM v4.1 | CEK-10: Key Generation | Key generation controls (HSM, approved algorithms, entropy) |
| CSA CCM v4.1 | CEK-12: Key Rotation | Cryptoperiod-based key rotation |
| CSA CCM v4.1 | CEK-14: Key Destruction | Secure key destruction (zeroization) |
| WCO SAFE Framework (2025 edition) | Annex IV F: Information Exchange, Access and Confidentiality | Example sector programme, applicable where the organization participates in a programme under it: documented information-security policy and protection of entrusted information against unauthorized alteration (general information security, not a key-lifecycle mandate) |
| Commission Implementing Regulation (EU) 2024/2690 | Annex, point 9: Cryptography | For the entities that the regulation names: key management methods, including storage and the access of authorized users to keys (point 9.2(c)) |

---

**End of Document**
