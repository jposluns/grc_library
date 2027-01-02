# Cryptographic Key Operations Procedure

**Document Title:** Cryptographic Key Operations Procedure\
**Document Type:** Procedure\
**Version:** 1.15.0\
**Date:** 2027-01-02\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`security/framework-cryptographic-key-lifecycle.md`](framework-cryptographic-key-lifecycle.md), [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md), [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md), [`security/register-approved-key-agreement-protocols.md`](register-approved-key-agreement-protocols.md), [`operations/register-asset-inventory.md`](../operations/register-asset-inventory.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material cryptographic standard or operational change\
**Repository Path:** [`security/procedure-cryptographic-key-operations.md`](procedure-cryptographic-key-operations.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure defines the step-by-step operational instructions for all cryptographic key operations including generation, registration, distribution, activation, rotation, revocation, and destruction. It implements the controls established in the Cryptographic Key Lifecycle Management Framework and ensures that consistent, auditable execution of key management operations is achieved.

---

## Scope

Applies to all cryptographic key operations performed by IT Operations, Security Architecture, and any personnel authorized to manage cryptographic material. Covers symmetric keys, asymmetric key pairs, digital certificates, SSH keys, and API tokens across all organizational platforms. For the keys of the encryption built into a managed phone, tablet, or computer, section 5 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) sets which of these rules the key store of the device replaces, which rules apply to its recovery keys instead, and that the automatic erase of the device destroys the keys on it without the check in 7.1.

---

## Roles and responsibilities

| Role | Responsibility |
| --- | --- |
| **Security Architecture** | Designs key management architecture; approves new key types and algorithms; approves key generation requests (1.2); approves the protocols within which the ephemeral key-agreement key exemptions apply (1.1, 3.1, 4.1, 4.3, 7.1 and the dual-control rule below) and maintains the Approved Key-Agreement Protocols Register. |
| **IT Operations: Key Custodian** | Executes key operations; maintains Key Lifecycle Register. |
| **CISO** | Approves non-standard key operations; approves once, in addition to Security Architecture, each approved protocol used for ephemeral key-agreement keys on high-sensitivity systems (4.3); approves each use of a compromised key under the controlled conditions in 6.2, step 4, and those conditions, with the approval, the conditions, the users told of the consequences and the period of use recorded in the KLR (NIST SP 800-57 Part 1 Rev. 5, section 7.5); reviews KLR quarterly. |
| **System / Application Owner** | Requests keys for their systems; approves rotation schedules. |
| **Legal Counsel** | Confirms under 7.1 whether a legal hold or investigation covers data a key protects, and is the only role that can confirm an external-authority investigation or a hold that is required but not yet recorded; gives the written release under 7.1. |
| **Internal Audit** | Audits KLR completeness and key operation logs annually. |

Dual control is required for all key generation, activation, export, and destruction operations: no single person may perform these operations unilaterally. An approved protocol is a protocol approved by Security Architecture, which also approves key generation requests (1.2), and listed in the [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md). The generation of a private or public ephemeral key-agreement key within an approved protocol (1.1), its activation by its use within that protocol, and the export of the public ephemeral key-agreement key to the peer within that protocol are outside this requirement. The destruction of a private or public ephemeral key-agreement key within the protocol is outside this requirement (7.1).

**Keys that a device makes by itself.** This covers only the keys that "Device certificates, user certificates, and SSH keys" in section 5 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) allows on a device. They need no custodians and no witness, so dual control does not apply to them. The system that issues the certificates logs every key with its device and its owner, and this log is reviewed every month for keys without a known device. For a key in this log, the log takes the place of the entry in the Key Lifecycle Register (KLR), and where a step below uses the KLR, the log is used instead. A key that is not in this log is entered in the KLR.

---

## 1. Key generation

1.1 A private or public ephemeral key-agreement key must be generated only within an approved protocol. A symmetric session key derived within an approved protocol from an ephemeral key agreement is treated throughout this procedure as a private ephemeral key-agreement key. An ephemeral key-agreement key includes an ML-KEM key pair generated for a single execution of an approved protocol and destroyed within it, and the ephemeral keys of a hybrid (classical plus ML-KEM) key agreement within an approved protocol; a static ML-KEM key pair and its seed are not ephemeral, and every step of this procedure applies to them. Steps 1.1, 1.2, 1.4 and 1.6 do not apply to a private or public ephemeral key-agreement key generated within an approved protocol, and 1.5 does not apply because the key has no KLR entry (2.1); 1.3 still applies to it. For every other key, a key generation request must be submitted through the ITSM portal specifying: key type, algorithm, key length, for a PQC key the parameter set and the security strength of the random bit generator used for generation, intended use, system/application, and required validity period. For the keys of the encryption built into managed phones, tablets, and computers, one approved request covers each type of device; for example, 200 equal phones need one request. Every random value used to generate a PQC key or seed must be fresh (not previously used) and generated by an approved RBG, as NIST FIPS 203 (2024), NIST FIPS 204 (2024) and NIST FIPS 205 (2024) require. The minimum RBG security strengths are those the standards set for each parameter set: at least 192 bits for ML-KEM-768 and at least 256 bits for ML-KEM-1024 (NIST FIPS 203 (2024)); at least 192 bits for ML-DSA-65 and 256 bits for ML-DSA-87 (NIST FIPS 204 (2024)); at least 8n bits for an SLH-DSA parameter set, where n is that parameter set's value in NIST FIPS 205 (2024); and, for a stateful hash-based signature key, the minimums NIST SP 800-208 (2020) sets.

1.2 The Security Architecture team reviews and approves the request, confirming algorithm compliance with the Cryptographic Key Lifecycle Management Framework. Outside an approved hybrid, a request for a new P-256 or Ed25519 key is approved only as an exception that the Asymmetric encryption row in section 6 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) allows, written down by name with an end date. This does not apply to the short-lived P-256 keys that TLS, SSH, or IPsec makes for one connection: that row allows them until 31 December 2027 without an exception by name.

1.3 Key generation must be performed in a hardware security module (HSM) or an approved software cryptographic library that meets the module validation rule of the Encryption and Key Management Policy, section 5.1, which this procedure does not restate, or, for a key that "Device certificates, user certificates, and SSH keys" in section 5 of that policy allows on a managed device, in the security chip of that device, which must meet the same rule, except that a stateful hash-based signature key (LMS, HSS, XMSS, XMSS^MT) must be generated, and its signatures produced, only in a hardware cryptographic module that meets the NIST SP 800-208 (2020) conditions that the Choosing a signature algorithm paragraph of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) adopts, under that same module rule. Approved software cryptographic libraries must not be used to generate these keys or to sign with them. A module or library that generates PQC keys must support the baseline and higher-tier parameter sets that the roadmap's Parameter sets and NIST security categories section sets for each PQC function it performs, and need not support a function it does not perform.

1.4 Two authorized Key Custodians must be present or cryptographically authenticate for key generation, except for a key that a device makes by itself ("Keys that a device makes by itself" above).

1.5 Upon generation, the Key Custodian registers the key in the Key Lifecycle Register with all required fields, except a key whose entry the log under "Keys that a device makes by itself" above replaces.

1.6 Key generation events must be logged with: date/time, key ID, algorithm, key length, the parameter set for a PQC key, generating system, and operator identities.

---

## 2. Key registration

2.1 All generated keys must be registered in the Key Lifecycle Register within 1 business day of generation, except a key that a device makes by itself and whose entry the log of the system that issues the certificates replaces ("Keys that a device makes by itself" above). A private or public ephemeral key-agreement key has no KLR entry, and no step that writes to or reads from the KLR applies to it, including 1.5, this section, 4.2, 5.2, steps 2 and 6, and 6.2, steps 2 and 4 (7.1).

2.2 Required registration fields:
- Unique key ID.
- Key type and algorithm.
- Key length.
- Parameter set, for a PQC key (for example, ML-KEM-768 or ML-DSA-65).
- Owner (role title).
- Mode or method, and kind of use.
- Intended usage scope.
- Validity period (issue and expiry dates).
- Rotation schedule.
- Storage location (HSM slot, certificate store, etc.).
- Status: Pre-activation on generation, changed to Active only when the key is authorized and available for use (NIST SP 800-57 Part 1 Rev. 5, section 7.1).

---

## 3. Key distribution

3.1 Section 3 does not apply to the export of a public ephemeral key-agreement key to the peer within an approved protocol. Keys are distributed only to authorized systems and personnel as defined in the approved access list.

3.2 Distribution channels:
- Public keys: distributed via PKI certificate exchange, or an API encrypted with a protocol that the In Transit row in section 4 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) allows.
- Symmetric keys: distributed via HSM-to-HSM transfer or encrypted key wrapping.
- Certificates: distributed via enterprise PKI or approved cloud-based PKI service.

3.3 No key material is transmitted in plaintext. Email distribution of key material is prohibited.

3.4 Distribution events are logged with: key ID, recipient system/role, distribution method, date/time.

---

## 4. Key activation

4.1 Keys are activated in the target system or application by the system owner or authorized operator, and a Key Custodian other than the activating person must witness or cryptographically authenticate the activation, except for the activation of a private or public ephemeral key-agreement key by its use within an approved protocol (dual-control rule above) and of a key that a device makes by itself ("Keys that a device makes by itself" above).

4.2 Activation is recorded in the Key Lifecycle Register: activation date, activating operator, witnessing or authenticating Key Custodian, target system.

4.3 For high-sensitivity systems, activation requires CISO approval. A high-sensitivity system is a system whose Data Classification in the [Asset Inventory Register](../operations/register-asset-inventory.md) is Restricted. On such a system, for a private or public ephemeral key-agreement key activated by its use within an approved protocol, the CISO instead approves that protocol once, in addition to Security Architecture, and that approval replaces per-key CISO approval of activation and is recorded in the [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md).

---

## 5. Key rotation

5.1 Keys are rotated per the schedule defined in the Cryptographic Key Lifecycle Management Framework:
- Symmetric keys: every 90 days.
- Asymmetric key pairs: every 12 months.
- Digital certificates: before expiry, with a minimum 30-day lead time.
- SSH keys: annually or upon personnel change.

Where section 5.4 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) sets a shorter interval for the data that a key protects, the shorter interval applies. For the encryption built into a managed phone, tablet, or computer, section 5 of that policy says what replaces this schedule.

5.2 Rotation procedure:
1. Generate new key following Section 1 above.
2. Register new key in KLR.
3. Deploy and activate new key in target system(s).
4. Verify system operation with new key.
5. Retire the old key under 6.1: destroy or deactivate it as set out there, and for a certificate superseded before it expires, revoke it on the CRL under 6.2, step 3.
6. Update KLR with rotation event and new rotation schedule.

5.3 Automated rotation alerts are configured in the key management system for keys approaching expiry.

---

## 6. Key revocation

6.1 Keys are revoked immediately upon: suspected compromise, confirmed compromise, or employee departure (where key is personal). When a managed device is lost or stolen, the keys of device certificates and user certificates and the SSH keys on it are revoked too. They are replaced by new keys and never restored ("Device certificates, user certificates, and SSH keys" in section 5 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md)). In an attack, or at any sign of one, where people's safety or care depends on the key or its account, or may depend on it, Case B in section 2.2 of the [Security Incident Response Procedure](procedure-security-incident-response.md) comes first. A key retired at rotation (5.2) or at the end of its validity is not revoked, except for the CRL entry for a superseded certificate in 6.2, step 3. Such a key is removed from use for applying new cryptographic protection, its dependent systems are migrated within the times in 6.2, step 5, and its retirement is logged as in 6.2, step 6. The Key Custodian destroys the following keys under section 7 (NIST SP 800-57 Part 1 Rev. 5, section 7.2, State Transition 5): a private signature key or private authentication key at the end of its originator-usage period; a symmetric RBG key when it is replaced by a new key or when the RBG will no longer be used; a symmetric master or key-derivation key or a symmetric authorization key at the end of its originator-usage period; an asymmetric private authorization key at the end of its cryptoperiod; and an asymmetric public authorization key when the corresponding private key is destroyed. A key in this list that is not yet destroyed, unless its status is Revoked or Compromised, including one that 7.1 retains for a legal hold or investigation, is set to Deactivated until 7.2, step 6 sets it to Destroyed. A private ephemeral key-agreement key is destroyed within the protocol immediately after use, and the corresponding public ephemeral key-agreement key when the private key is destroyed (State Transition 5; see 7.1). The Key Custodian sets the KLR status of every other retired key to Deactivated, including the public key that corresponds to a destroyed private signature or authentication key and a key whose certificate is revoked on the CRL under 6.2, step 3 (State Transition 8).

6.2 Revocation procedure:
1. CISO or Key Custodian initiates revocation with documented justification.
2. Key status is updated in the KLR immediately: to Compromised for a key revoked on suspected or confirmed compromise, and for a key pair to both the private and the public key (NIST SP 800-57 Part 1 Rev. 5, sections 7.2 and 7.5); otherwise to Revoked.
3. For certificate keys: Certificate Revocation List (CRL) or OCSP is updated. CRL or OCSP updates apply to revocation only. A certificate superseded at rotation before it expires is revoked on the CRL, and its key's KLR status is set under 6.1 rather than step 2; an expired certificate needs no CRL action.
4. Key is removed from use for applying new cryptographic protection; controlled access for decryption or verification may be retained where the key's state and recipient-usage period permit, until dependent data is re-encrypted or destroyed (NIST SP 800-57 Part 1 Rev. 5, sections 5.3.6, 7.4 and 7.5). For a Compromised key, section 7.5 names only a compromised symmetric key or the public key that corresponds to a compromised private key as usable for this processing, and only under highly controlled conditions where the users of the information are fully aware of the possible consequences (section 7.5); the CISO approves each such use and its conditions, and the approval, the conditions, the users told of the consequences and the period of use are recorded in the key's KLR record. As an organizational rule, a compromised private key is not used for any processing.
5. All systems dependent on the revoked key are identified and migrated to replacement keys within 24 hours for critical systems and 72 hours for non-critical systems.
6. Revocation event is logged with: key ID, reason, operator, date/time.

---

## 7. Key destruction

7.1 Section 7 does not apply to a private ephemeral key-agreement key, which is destroyed within the protocol immediately after use, or to the corresponding public ephemeral key-agreement key, which is destroyed within the protocol when the private key is destroyed; neither has a KLR entry (2.1). The protocol's or system's own logging is the record of their destruction, which NIST SP 800-57 Part 1 Rev. 5, section 7.2, State Transition 5, requires to be recorded (see SP 800-152). Secret and private keys are destroyed when: revoked (KLR status Revoked or Compromised) and no longer needed, at end of planned lifecycle, or upon system decommission. A retired or expired public key or public-key certificate is not subject to the all-traces destruction in 7.2 (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4). As an organizational rule, it is removed from active use and distribution so that it is not used to apply new cryptographic protection. It is retained or archived for as long as needed to verify information signed with the corresponding private key (section B.3.1.2); otherwise it may be retained or destroyed (section 8.3.4), subject to the legal hold and investigation check below. An asymmetric public authorization key is instead destroyed when the corresponding private key is destroyed (6.1). When a public key or public-key certificate is retained or archived, the Key Custodian sets its KLR status to Deactivated unless it is Revoked or Compromised, and records the retention or archive location and reason in its Destruction Record. A data-encryption key is destroyed only after the data it protects has been re-encrypted under a new key or destroyed, and a key-wrapping key is retained while any key it protects is still needed ([Encryption and Key Management Policy](policy-encryption-and-key-management.md), section 5.5). Before a key is destroyed or zeroized, including the purge of a superseded key version and the destruction of key shares, the Key Custodian confirms whether a legal hold or investigation covers data the key protects, directly or through a key it wraps. For a public key, data the key protects includes information signed with the corresponding private key. This is the single key destruction check, and the [Key Escrow and Recovery Procedure](procedure-key-escrow-and-recovery.md) sends its purge, share destruction and zeroization steps here. The check uses the two-part confirmation in rule 2 of the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1, applied to that data. First, for recorded holds, the Key Custodian obtains the confirmation from Legal Counsel or checks both the retention hold recorded in the Records Register ([Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md), section 7, Retention hold and litigation freeze) and the legal hold status tracked in the GRC platform ([Data Retention Schedule](../governance/register-data-retention-schedule.md), Legal holds). Second, those records alone do not complete the check, because neither shows an investigation or a hold that is required but not yet recorded. Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2) confirms whether an investigation under the [Security Incident Response Procedure](procedure-security-incident-response.md) treats that data or the key as evidence. Only Legal Counsel confirms whether an investigation by an external authority does so, and whether a hold is required but not yet recorded. If a hold or investigation applies, or either part cannot be completed, the key is retained under Key Custodian custody and is not destroyed or zeroized. It stays retained until Legal Counsel, in writing, releases the hold or narrows it so that it no longer covers that data, or, for an investigation without a legal hold, confirms that the investigation no longer treats that data or the key as evidence, consistent with rule 8 of the same decision table.

7.2 Destruction procedure. Where a public key or public-key certificate is destroyed under 7.1, the Key Custodian attaches the record of both parts of the 7.1 check to the destruction request and obtains CISO approval before destruction, without the per-copy listing in step 1; steps 2, 6 and 7 apply, with step 6 confirming destruction of the key as identified in the destruction request and the Destruction Record identifying the key instead of each copy, and steps 3 to 5 do not apply. Otherwise:
1. Key Custodian must identify every copy of a secret or private key and ensure that every copy is destroyed as soon as it is no longer required, subject to section 7.1 (NIST SP 800-57 Part 1 Rev. 5, section 8.2.2, Backup Storage subsection, and section 8.3.4). Before seeking CISO approval, the Key Custodian uses the KLR, the distribution events logged under 3.4, and escrow and backup records to list every copy and its location in the destruction request, including backup, archived, escrowed, wrapped and replicated copies, copies in other HSMs or cloud key services, copies held by third parties, and key shares on cards or paper. The Key Custodian attaches the record of both parts of the 7.1 check and obtains CISO approval of the complete request before any destruction.
2. Two Key Custodians must witness or cryptographically authenticate destruction, except for a key that a device makes by itself ("Keys that a device makes by itself" above).
3. Where section 7.1 retains the key, no copy is destroyed or zeroized, and the Key Custodian records each listed copy in the destruction request with its location, custodian and retention reason; destruction remains deferred until section 7.1 permits it. Otherwise, every listed copy is destroyed using the applicable method in step 4 or 5.
4. Each listed copy stored in an HSM is destroyed via the HSM's zeroization function so that, for a secret or private key, all traces of that copy are removed and that copy cannot be recovered by physical or electronic means (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4).
5. Each listed copy stored in software is overwritten using approved secure deletion methods so that, for a secret or private key, all traces of that copy are removed and that copy cannot be recovered by physical or electronic means (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4). Where HSM zeroization or software overwrite is not applicable to a listed copy, including copies in cloud key services, key shares on cards or paper, or copies held by a third party, use the provider's or holder's documented destruction method that, for a secret or private key, removes all traces of the key material so that it cannot be recovered by physical or electronic means. For destruction performed by a provider or holder, the dual control required by step 2 is met when two Key Custodians authorize the destruction request and review the provider's or holder's destruction evidence.
6. The Key Custodian sets the KLR status to Destroyed and records the destruction method, date and operator and, for a secret or private key, each copy's method, date and operator in the key record's Destruction Record only after confirming that every listed copy has been destroyed; otherwise, the status must not be set to Destroyed and the outstanding copies and their disposition are recorded in the destruction request.
7. The Destruction Record in the KLR is the certificate of destruction; no second document is needed. It identifies each copy destroyed, its location, the method used, the destruction date, the operator and the witnessing or authenticating Key Custodians, and includes supporting evidence from the provider or holder where its documented destruction method was used. Where destruction is incomplete, the Key Custodian records these details for the copies already destroyed in the destruction request, with the outstanding copies; when destruction completes, the Destruction Record takes them over.

7.3 The remote wipe of a lost or stolen device destroys the key of the encryption built into it. It needs no destruction request and no CISO approval under 7.2. Rule 9 of the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 applies instead, and the hold check in rule 2 of that table is the check that 7.1 asks for. Every other key destruction that 7.2 covers keeps the CISO approval, except the one in 7.4. The wipe of a device that is not lost or stolen also destroys the keys on it, so the CISO approves it before it starts. For two kinds of wipe, one standing approval that the CISO gives in writing takes the place of the approval of each wipe: the wipe of a phone of the organization that its user hands back, and the wipe of a private phone, or of the corporate data on it, when the phone is no longer used for work, for example when its user leaves (section 10 of the [Bring Your Own Device (BYOD) Policy](policy-byod.md)). Before each of these wipes, IT Operations must complete the hold check in rule 2 of the same decision table. Where a legal hold or an investigation applies, or the check is not complete, the phone must not be wiped, as rules 2 and 8 of that table set. IT Operations must log each wipe with the result of the check. This log takes the place of the destruction request of 7.2, and the hold check is the check that 7.1 asks for. The standing approval does not replace the consent of the owner that a full-device wipe needs. Where the owner refuses or has withdrawn that consent, the standing approval does not cover a full-device wipe. The standing approval covers phones only. The wipe of a tablet or a computer, of a device that was not returned, or of a compromised private device (section 9 of that policy) keeps the approval of the CISO for each wipe. For a compromised private device that is still with its owner, this approval is due within 1 hour of notification. When the CISO cannot be reached, the deputy whom the CISO has named in advance gives it. If neither answers within the hour, IT Operations remotely locks the device or its corporate container (or uses the MAM application-layer containment) within that same hour, and the wipe follows after the approval. For the wipe of a managed phone, tablet, or computer, or of a private device or the corporate data on it, the record of the wipe takes the place of the Destruction Record as the certificate of destruction (7.2, step 7). It names the device, the wipe as the method, the date on which the device confirmed it, and the person who started it. It names no Key Custodians, and step 2 of 7.2 does not apply: for a managed device, section 5 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) replaces the two custodians for these keys; a private device has no custodian as a witness, because the organization does not hold it. The log entry of the management system may be attached to this record as evidence.

7.4 A replaced recovery key of a laptop needs no CISO approval under 7.2 before it is destroyed. The old key is destroyed only after the new key is confirmed in the management system, which logs this. The user of the laptop cannot edit that log. The check in 7.1 still comes first. While a legal hold or an investigation applies to the laptop, this does not apply, and the old key is kept.

---

## 8. Key compromise response

8.1 Any suspected key compromise is treated as a security incident and reported to the SOC and the CISO immediately. Where the key protects personal data, the [Data Protection and Privacy Breach Response Procedure](../privacy/procedure-data-protection-and-privacy-breach-response.md) applies too.

8.2 Keys are revoked under 6.2 immediately on suspected or confirmed compromise (6.1), and in all cases within 1 hour of confirmed compromise, except where Case B comes first (6.1).

8.3 The incident is logged in the incident management system and a post-incident review conducted within 5 business days.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 27002:2022 | §8.24: Use of cryptography | Key operation controls |
| NIST SP 800-57 Part 1 Rev. 5 | Recommendation for Key Management, Part 1: General | Key operational procedures |
| NIST SP 800-57 Part 2 Rev. 1 | Recommendation for Key Management, Part 2: Best Practices for Key Management Organizations | Key management organization procedures |
| NIST SP 800-57 Part 3 Rev. 1 | Recommendation for Key Management, Part 3: Application-Specific Key Management Guidance | Application-specific key operational procedures |
| NIST FIPS 140-3 | Security Requirements for Cryptographic Modules | HSM and module requirements |
| NIST SP 800-38F | Recommendation for Block Cipher Modes of Operation: Methods for Key Wrapping (December 2012), 3.1 Overview | Protection of symmetric keys distributed by key wrapping |
| NIST SP 800-130 | A Framework for Designing Cryptographic Key Management Systems (August 2013), 6.2.1 Metadata Elements (b) to (d) and 8.2.4 Auditing and Remote Monitoring | Key identifier, owner and lifecycle-state metadata; audit of key generation, activation, revocation and destruction events with time and initiator |
| NIST SP 800-88 Rev. 2 | Guidelines for Media Sanitization (September 2025), 3.2.3 Sanitization of Keys | Recommended zeroization of target cryptographic keys for cryptographic erase |
| COBIT 2019 | DSS05: Managed Security Services | Security service operations |
| CSA CCM v4.1 | CEK-02, CEK-10, CEK-11, CEK-12, CEK-13, CEK-14, CEK-15, CEK-21, LOG-12 | Cloud key management operations |

---

**End of Document**
