# Encryption and Key Management Policy

**Document Title:** Encryption and Key Management Policy\
**Document Type:** Policy\
**Version:** 3.5.0\
**Date:** 2027-01-02\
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
4. Encompasses key generation, storage, distribution, activation, rotation, revocation, and destruction. For activation, deactivation, and revocation, sections 4 and 6 of the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md) hold; for certificates, also the [Certificate Authority Management Standard](../operations/standard-certificate-authority-management.md).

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
| At Rest | Encrypt data in electronic form as rule 4.7.2 of the [Information Security Policy](policy-information-security.md) sets; that rule names the classifications. | AES-256-GCM, with two exceptions. AES-256 in XTS mode is also allowed for the encryption of whole disks and volumes (ISO/IEC 27040:2024, 10.5.5) and, as an organizational rule, for the encryption of single files that is built into a managed phone or tablet, but for nothing else. "Phones and tablets" below this table says when the encryption built into such a device counts as encryption at rest. For wrapping keys with a symmetric key, AES-256 in KW or KWP mode is also allowed (NIST SP 800-38F (2012), section 3.1). The AI and Model Data row applies to that data also where the disk, the volume, or the device is encrypted. Disk or volume encryption alone is not enough for payment card numbers on non-removable media: the stored number must also be made unreadable in another way that Requirement 3.5.1 accepts, for example by truncating it or by encrypting the number itself (PCI DSS v4.0.1, 3.5.1.2; 3.5.1.3 sets more conditions for such encryption). Validated modules per section 5.1. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| In Transit | All external and internal communications must be encrypted. For operational technology (OT) machines that cannot use the protocols in this row, rule 8.2.4 of the [OT/ICS Security Standard](../operations/ot/standard-ot-ics-security.md) decides. | TLS 1.3 or stronger; SSH 2.0 or stronger; IPsec, between sites and for remote users, only with all of these: AES-256-GCM in a module that section 5.1 accepts, IKEv2, authentication with certificates, and forward secrecy, which means a fresh Diffie-Hellman exchange each time the keys are renewed. IKEv1, group pre-shared keys, and 3DES are banned for IPsec. An exception under section 11 is possible only with a named owner, an end date, and a second layer of protection, for example TLS 1.3 inside the tunnel. "Shared key of an old tunnel" in section 5 sets the rules for a shared key in such a tunnel. While the exception lasts, the session keys of that tunnel count as keys within an approved protocol (section 5), although the register of approved protocols has no entry for it. NIST SP 800-77 Rev. 1 also advises against these three (sections 3.3.4, 3.9, and 3.11); the ban and the four conditions are the organization's own rule. The hybrid position, the key combiner rule and the ISM applicability limits for key agreement are those of the Target PQC algorithms section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. Approved key-agreement protocols: [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md). |
| In Use | Protect data processed in volatile memory through secure enclaves or hardware encryption where supported. | Trusted Execution Environments (TEE), SGX, SEV. |
| AI and Model Data | Apply encryption for model weights, datasets, and configuration files. | AES-256-GCM (AEAD: confidentiality with built-in integrity tag); HKDF-SHA-256 for key derivation from high-entropy material; for new password-derived keys, only PBKDF2-HMAC in a validated module, as the Password-based encryption row of section 6 sets. SHA-512 alone is a hash function, not a key-derivation function. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Customs and Trade Data (sector programme) | Ensure that encryption is applied for all cargo manifests, customs documentation, and trade communications. | AES-256 (organization baseline), for stored data only with a method that the At Rest row allows, and for communications in transit only with a method that the In Transit row sets; digital-certificate / PKI arrangements per the applicable sector annex. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |

**Phones and tablets.** The encryption built into a phone or tablet counts as encryption at rest only where all of these points hold:

- **Managed:** the organization manages the device, or a work profile on it, through its endpoint management platform. A device on which it manages neither does not qualify. A personal device on the mobile application management (MAM) route of the [Bring Your Own Device (BYOD) Policy](policy-byod.md) is such a device, so it does not qualify.
- **Method:** the encryption uses AES-256 in a module that section 5.1 accepts. AES-256 in XTS mode for each file is allowed for this case only.
- **Access:** the device enforces a minimum passcode, locks automatically, and limits the failed attempts to unlock it. The passcode has at least 6 digits, and simple and repeated codes, such as 123456, are refused. At most 10 failed attempts are allowed, and the key hardware of the device counts them. Where it cannot count them, a longer code is required: one that meets the minimum length for passwords of standard accounts in section 4 of the [Authentication and Password Management Standard](standard-authentication-and-password-management.md). If the software of the device counts the attempts instead, the limit and the erase still apply. After the last allowed attempt, the device always erases itself, a device that several people share included; to lock only is not a choice. The erase stays on also under a legal hold or an investigation; "Devices under a legal hold or an investigation" below says what happens to such a device. Section 8 of the [Endpoint Management and Device Compliance Procedure](../operations/procedure-endpoint-management-and-device-compliance.md) sets the time of the automatic lock. On a device where the organization manages only a work profile, all these settings may be those of the lock of the work profile, and the automatic erase covers only that profile. For a phone or tablet that operates or shows a machine in a plant, rule 9.1.4 of the [OT/ICS Security Standard](../operations/ot/standard-ot-ics-security.md) decides instead of this point.
- **Remote wipe:** the organization can wipe the device remotely. On a device where the organization manages only a work profile, a remote wipe of that profile meets this condition. The hold check in rule 2 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 still comes before every remote wipe. The automatic erase in the point above is not a remote wipe: the device starts it itself, without that check.

A phone or tablet that misses one of these points stores no organizational data except Public, unless the application itself encrypts the data with a method that the At Rest row allows. "Application on a device that nobody manages" in section 5 says where the key of such an application may stay.

Because the device erases itself, no organizational data may exist only on a managed phone or tablet. The data are synchronized to, or backed up on, storage that the organization already uses; this rule asks for no new product. Data recorded without a connection are synchronized as soon as there is one. A photo for a patient record, for example, goes into the record the same day. If an erase still destroys the only copy of organizational data, the user reports it the same day to the service desk and to the owner of the record. If personal data were among them, the loss can be a personal data breach. The service desk then passes the report without delay to the Data Protection Officer, so that the assessment in section 4 of the [Data Protection and Privacy Breach Response Procedure](../privacy/procedure-data-protection-and-privacy-breach-response.md) starts. Where the breach must be notified, the time limits in section 6.2 there apply (for example, under GDPR Article 33(1), without undue delay and, where feasible, within 72 hours of becoming aware of it).

**Devices under a legal hold or an investigation.** A phone or tablet of the organization is removed from service when a legal hold or an investigation applies to the device, its user, or the data on it, in the sense of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1. The people who handle the hold or the investigation tell IT Operations, which takes the device back without delay. Where the safe operation of a machine in a plant depends on the device, another device is in place first, as rule 9.1.4 of the [OT/ICS Security Standard](../operations/ot/standard-ot-ics-security.md) sets. Removed from service means all of these points, in this order:

- Whoever takes the device back first asks the user for the passcode, as far as the law permits. It is better that the user sets a new, known passcode in their presence. If the user cannot or will not give the passcode, nobody tries codes. The device stays off every network and unaltered, and Legal Counsel decides the next step.
- From then on, nobody uses the device any more, and it stays off every network.
- The people who handle the hold or the investigation preserve its data, as far as the law permits on Legal Counsel's advice. Whoever took the device back checks that the data are preserved.
- The device is then kept locked away. The passcode is kept apart from it. It is written down by name who may fetch the passcode, and each use of it is recorded with the person, the time, and the reason.
- The user gets another device.

The automatic erase stays on, in case the device is stolen, so nobody guesses its passcode. For a phone or tablet that operates or shows a machine in a plant, what is set under rule 9.1.4 of that standard stays on instead. The device stays out of service, and is not wiped, until Legal Counsel gives the written release that rule 8 there asks for. If it is lost or stolen, the decision table there sets what is done. The organization cannot simply take a private device; "Private device under a legal hold or an investigation" in section 2 of the [Bring Your Own Device (BYOD) Policy](policy-byod.md) says what happens to the work data on it.

A backup of the device, in a cloud or on a computer, is not covered by the encryption of the device. It needs its own protection, which meets the At Rest row and, in a cloud, section 7.1. A backup of organizational data without this protection is blocked, except for Public data. The owner of private data on a device may back them up freely. The rules for AI and model data and for payment card numbers in the At Rest row stay: the encryption built into the device alone is not enough for them. These conditions are the organization's own rule.

---

## 5. Cryptographic key management

A private or public ephemeral key-agreement key within an approved protocol, including a symmetric session key treated as one, an ML-KEM key pair generated for a single execution of the protocol and destroyed within it, and the ephemeral keys of a hybrid (classical plus ML-KEM) key agreement, but not a static ML-KEM key pair or its seed (each as defined in the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), which governs these keys), is outside the asymmetric key exchange requirement in 5.2 and the centralized Key Management Service (KMS) integration requirement in 7.1, and outside sections 5.3, 5.5 and 9.2. The prohibitions in 5.3 remain absolute for every other key, except for the storage place of the keys in the next six paragraphs. They are not subject to the Section 11 exception process, with one exception: the storage place of a key under "Private keys for partner connections" below.

**Encryption built into a managed phone, tablet, or computer.** For the keys of this encryption, the key store of the device, in a module that section 5.1 accepts, replaces the storage place in section 5.3, the regular rotation in section 5.4, the two custodians, and the entry for each key in the Key Lifecycle Register. One approved key generation request (section 1 of the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md)) covers each type of device, not each device or key. This does not cover servers or removable disks. A recovery key that opens a device is never kept on that device. It is kept only in the protected store that "Category 1 escrow" in Section 2 of the [Key Escrow and Recovery Procedure](procedure-key-escrow-and-recovery.md) names. The rules there on who may read it, on the log, and on its change replace for it the regular rotation in section 5.4, the two custodians, and the entry in the Key Lifecycle Register. When the recovery key of a laptop is replaced, the old key needs no approval from the CISO before it is destroyed; section 7.4 of the Cryptographic Key Operations Procedure sets the conditions. A remote wipe counts as destruction of the key on the device only when the device has confirmed it. The remote wipe of a lost or stolen device needs no approval from the CISO first; rule 9 of the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 sets how it is started and recorded. The wipe of a device that is not lost or stolen still needs the approval of the CISO first; section 7.3 of the Cryptographic Key Operations Procedure says for which phones one standing approval is enough, and what happens to a compromised private device when the CISO cannot be reached. The automatic erase after too many failed attempts ("Phones and tablets" in section 4) destroys the key without the hold check in section 5.5.

**Application on a device that nobody manages.** On a private phone or tablet on which the organization manages neither the device nor a work profile, an application with its own encryption may keep its key in the key store of the device, but only where that store is in hardware and two more conditions hold. First, the device must be monitored to make sure that it is not jailbroken or rooted. Second, its maker must still support it, and it must run the latest or the previous main version of its operating system, with each security patch installed within 30 days of its release. The mobile application management (MAM) policy in section 5 of the [Bring Your Own Device (BYOD) Policy](policy-byod.md) does the monitoring, with its jailbreak and root detection and its minimum operating system version. A device that fails one of these conditions must be blocked from corporate data, as that section blocks jailbroken and outdated devices. A compromised device also follows section 9 of that policy. This changes only the storage place in section 5.3. On a private laptop that nobody manages, or on any other unmanaged device that is not a phone or tablet, section 5.3 applies without this change: the key of the application must not stay in the key store of the device.

**Shared key of an old tunnel.** While an exception under section 11 allows an old IPsec tunnel to use a shared key (the In Transit row in section 4), that key may stay in the firewall. A generator makes it, with at least 32 random characters. Where the old device cannot take that many, the key has the greatest length that the device takes, and the exception names that length. Each tunnel has its own key. Where the exception allows a group pre-shared key, only the group that the exception names shares it, and no other tunnel uses it. The key is never shown in clear text, and it is never sent by mail or chat. This changes only the storage place in section 5.3, and it ends with the exception.

**Mail keys of a person.** A person's mail keys (S/MIME), old and new, may stay in the protected key store of a device that the organization manages, in a module that section 5.1 accepts. They are never stored in readable form. This covers mail keys only. It does not cover the keys of device or user certificates, SSH keys, or the keys of applications. This changes only the storage place in section 5.3; section 5.5 still says when a key is destroyed.

**Device certificates, user certificates, and SSH keys.** The private key of a device certificate or of a user certificate, and a private SSH key, may stay on a device that the organization manages, but only where all of these points hold: the key is made on that device, it is kept in the security chip of the device, such as a Trusted Platform Module (TPM) or a Secure Enclave, and it cannot be copied out. Section 5.1 also applies to the chip. A device here is a laptop, a phone, a work profile, or a security token. Servers and virtual machines follow the rule for the keys of applications instead: their keys are kept in a vault or a key service that section 5.3 allows, never in a plain file. The next paragraph has the only exception, for partner connections. A device without such a chip does not qualify: no such key may stay on it, and there is no exception. Where the chip offers nothing stronger than P-256, the key is an exception under the Asymmetric encryption row in section 6, so it is written down by name with an end date. No recovery copy of such a key is made. If the device is lost or stolen, the key is revoked and replaced by a new one, and it is never restored. A key that the device makes by itself needs no custodians and no witness. The system that issues the certificates logs every key with its device and its owner, and this log is reviewed every month for keys without a known device. For a key in this log, the log takes the place of the entry in the Key Lifecycle Register. A key that is not in this log is entered in the register. A user certificate here is one with which a person signs in, for example to the VPN; for mail keys, the paragraph above applies. This does not cover the keys of applications. This changes only the storage place in section 5.3, the custodians and the witness, and the entry in the Key Lifecycle Register; section 5.5 still says when a key is destroyed.

**Private keys for partner connections.** Some old middleware can keep the private key of a partner connection only in a file on the server. This is allowed only with a written exception under section 11 that names the system, and only while all of these points hold: the key file is encrypted, its password is kept in the vault, few people may reach the server, and each access is logged. By 31 December 2027, the system is replaced or connected to a key service, and the exception ends. The terms and renewals of section 4.3 of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) apply to this exception; 31 December 2027 is its latest end. A gateway in front of the old middleware is recommended, but it is not a duty. A modern gateway takes over the partner connections and holds the keys in a module or a key service, so the old middleware never sees a key. This changes only the storage place in section 5.3, and it covers no other key.

### 5.1 Key generation

Keys must be generated using hardware or software cryptographic modules validated under FIPS 140-3. A module validated under FIPS 140-2 is acceptable only for an existing system, and a new system or deployment must use a FIPS 140-3 validated module: the NIST CMVP FIPS 140-3 transition page (updated April 13, 2026) schedules the move of FIPS 140-2 validations to the Historical List, stating September 21, 2026 in its prose and September 22, 2026 in its schedule table, which this policy treats as scheduling evidence, and states that even on the historical list CMVP supports the purchase and use of these modules for existing systems. For a key that protects Restricted data, "Older modules for Restricted data" in section 5.3 is stricter: it sets an end date for FIPS 140-2 and a level for new systems. This is the organization's single module validation rule: it applies to every key, a stateful hash-based signature key included, and other documents point to it rather than restate it. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. A stateful hash-based signature key must in addition be generated, and its signatures produced, only in a hardware cryptographic module under the NIST SP 800-208 (2020) conditions that the Choosing a signature algorithm paragraph of the roadmap's Parameter sets and NIST security categories section adopts. NIST SP 800-208 (2020) itself requires those modules to be validated to provide FIPS 140-2 (not held in the reference base <!-- ref-absence: NIST FIPS 140-2 -->) or FIPS 140-3 Level 3 or higher physical security; the module validation rule above applies on top of that requirement. Default, hard-coded, or vendor-supplied keys are prohibited. This prohibition is absolute and is not subject to the Section 11 exception process.

Cryptographic implementations must be crypto-agile. In a new implementation, applications must not hard-code a cryptographic algorithm or parameter set, and algorithm selection must be configurable so that an algorithm can be replaced without application code changes. An existing system that cannot rotate an algorithm by configuration must follow the remediation route rule of the Crypto-agility section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) (component replacement, isolation or decommissioning, with evidence of the route chosen). Procurement of HSMs, cloud key management services and cryptographic vendors must include PQC capability (support for the approved ML-KEM and ML-DSA parameter sets), consistent with the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md).

### 5.2 Key distribution

Symmetric keys distributed via channels encrypted with a protocol that the In Transit row in section 4 allows. Asymmetric key exchange via authenticated PKI.

### 5.3 Key storage

Keys stored in dedicated Hardware Security Modules (HSMs) or a cloud key management service (KMS); for the encryption built into a managed phone, tablet, or computer, its recovery keys included, for an application on a private phone or tablet that nobody manages, for the shared key of an old tunnel, for a person's mail keys, for the keys of device certificates and user certificates and SSH keys on a managed device, and for the private keys for partner connections in old middleware, the paragraphs before section 5.1 set the place. Keys must never be stored in plaintext or embedded in source code. These prohibitions are absolute and are not subject to the Section 11 exception process. Only the storage place of a key under "Private keys for partner connections" in section 5 can be the subject of such an exception; the key file there is encrypted, so the ban on plaintext holds for it too. A lost key follows section 8 of the [Key Escrow and Recovery Procedure](procedure-key-escrow-and-recovery.md).

A dedicated HSM is a must for every root and master key (section 2 of the [Cryptographic Key Lifecycle Management Framework](framework-cryptographic-key-lifecycle.md)), except the root key of the organization's own certificate authority. For that root key, the organization picks one of the three options in section 5.1 of the [Certificate Authority Management Standard](../operations/standard-certificate-authority-management.md). For any other key, the keys of AI data and models included, a cloud KMS is also allowed; for a key that protects Restricted data, only under the three conditions of the next paragraph.

**Keys for Restricted data.** A key protects Restricted data when it encrypts that data, or when it encrypts another key that does. For such a key, a cloud KMS is enough only if all three conditions below hold. Where one of them does not hold, the key is stored in a dedicated HSM of the organization. This changes nothing for a key that needs a dedicated HSM in any case, or for a key whose place a paragraph before section 5.1 sets.

- **Certified hardware:** the service stores and uses the key only in a hardware module that is validated under FIPS 140-3 at overall Level 3 or higher. Level 3 for physical security alone is not enough. A FIPS 140-2 certificate is enough only for an existing system and only for a limited time, as "Older modules for Restricted data" below sets. Recommended way to show this for a FIPS 140-3 module: the active certificate of that module in the public list of the NIST Cryptographic Module Validation Program (CMVP), which shows the standard and the overall level.
- **A key of the organization alone:** the key is made for this organization only. No other customer uses it, and the provider does not use it for itself or for others. Other customers may use the same module, but not the same key. A key that the provider owns and manages for its customers does not qualify. Recommended way to show this: the description of the service in the contract or in the provider's documentation, and the entry of the key in the organization's own account.
- **The provider cannot take the key out:** neither the provider nor its staff can export the key in plain form or read it. Recommended way to show this: a written statement of the provider in the contract or in its documentation, or an independent audit report that says so.

The three conditions are a must. The ways to show that they hold are a recommendation, not a duty. It is also recommended to check the conditions in the supplier reviews that already exist: before first use by the Supplier Risk Manager and Information Security in steps 2.2 and 2.5 of the [Supplier Onboarding Security Review Procedure](../supply-chain/procedure-supplier-onboarding-security-review.md), and again in each periodic reassessment that the [Supplier Ongoing Monitoring Procedure](../supply-chain/procedure-supplier-ongoing-monitoring.md) sets for the tier of the supplier.

**Older modules for Restricted data.** This covers a key that protects Restricted data, in a cloud KMS or in a dedicated HSM of the organization. It does not cover a key whose place a paragraph before section 5.1 sets.

- **New systems:** from the first day, the key is in hardware that is validated under FIPS 140-3 at overall Level 3 or higher.
- **Existing systems:** an existing system may keep its keys, replacement keys included, in hardware validated under FIPS 140-2 until 31 December 2027, but only with a written plan that names the module and its replacement.

For all other keys, the module rule in section 5.1 applies unchanged.

**Payment keys.** For a key that protects stored payment account data, PCI DSS v4.0.1 also applies:

- A key that encrypts other keys is at least as strong as the keys that it protects, and is stored apart from them (PCI DSS v4.0.1, 3.6.1.2).
- The key has the fewest custodians (PCI DSS v4.0.1, 3.6.1.3) and is kept in the fewest places possible (PCI DSS v4.0.1, 3.6.1.4).
- Where people handle the key by hand in cleartext, split knowledge and dual control are required (3.7.6).
- Nobody can put another key in its place without authorization (3.7.7).
- Each custodian acknowledges the duties of a custodian in writing or electronically (3.7.8).

### 5.4 Key rotation

Encryption keys rotated at least every 90 days for Restricted data and annually for other categories. Immediate rotation required after personnel changes or suspected compromise. In an attack, or at any sign of one, the change of a key on which people's safety or care depends, or may depend, waits until people are protected, as Case B in section 2.2 of the [Security Incident Response Procedure](procedure-security-incident-response.md) sets. This classification baseline and the key-type cadence in the [Cryptographic Key Lifecycle Management Framework](framework-cryptographic-key-lifecycle.md) are independent axes; where both apply to a key, use the shorter applicable interval. NIST SP 800-57 Part 1 (section 5.3.6) derives a key's cryptoperiod from its type, usage environment, and data characteristics jointly, as rough guidance rather than a fixed one-to-one mapping.

### 5.5 Key destruction

Retired or expired secret (symmetric) and private keys are destroyed, including every copy (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4), by zeroization where the storage supports it (the key sanitization technique recommended by NIST SP 800-88 Rev. 2, section 3.2.3, for the target cryptographic keys of a cryptographic erase), otherwise by another method, in either case removing all traces of the key so that it cannot be recovered by physical or electronic means (as NIST SP 800-57 Part 1 Rev. 5, section 8.3.4, requires for secret and private keys), subject to the following retention requirements. Retain a data-encryption key until the data it protects has been re-encrypted under a new key or destroyed. Retain a key-wrapping key while any key it protects is still needed (NIST SP 800-57 Part 1 Rev. 5, section 5.3.6). Before destruction, confirm whether a legal hold or investigation covers data the key protects, directly or through a key it wraps. The check follows rule 2's two-part confirmation, as set out in the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), section 7.1. Recorded hold status alone does not complete the check. Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2) confirms whether an investigation under the [Security Incident Response Procedure](procedure-security-incident-response.md) treats that data or the key as evidence. Only Legal Counsel confirms whether an investigation by an external authority does so, and whether a hold is required but not yet recorded. Retain the key if a hold or investigation applies, or either part of the check is incomplete. The key stays retained until Legal Counsel, in writing, releases the hold or narrows it so that it no longer covers that data. For an investigation without a legal hold, it stays retained until Legal Counsel confirms in writing that the investigation no longer treats that data or the key as evidence. A retired or expired public key or public-key certificate is not subject to the all-traces destruction requirement (NIST SP 800-57 Part 1 Rev. 5, section 8.3.4). As an organizational rule, it is removed from active use and distribution so that it is not used to apply new cryptographic protection. It is retained or archived for as long as needed to verify information signed with the corresponding private key (section B.3.1.2); otherwise it may be retained or destroyed (section 8.3.4), subject to the legal hold and investigation check above. For a public key, data the key protects includes information signed with the corresponding private key. Destruction events are logged in the Key Lifecycle Register and retained for seven years. This section, not the 10 years for Restricted records, sets how long a key is kept, as the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md) says.

---

## 6. Cryptographic algorithms and hashing

| Category | Approved Algorithms |
|---|---|
| Symmetric encryption | For stored data, only the methods that section 4 names for it. For other uses, AES-256-GCM and ChaCha20-Poly1305 (ChaCha20-Poly1305 is an organizational approval outside the NIST approvals in NIST SP 800-131A Rev. 2, which does not name it), with two additions: a protocol that this library approves or requires uses only the authenticated suites that it defines, with approved algorithms, and memory encryption built into hardware follows the In Use row of section 4. TLS 1.3 interoperability carve-out: AES-128-GCM is permitted only as the TLS 1.3 cipher suite `TLS_AES_128_GCM_SHA256`, which RFC 9846 makes mandatory to implement (RFC 9846 is not held in the reference base <!-- ref-absence: RFC 9846 -->), and AES-256 is preferred. A system bound by the Australian ISM (June 2025) uses only AES-256 (rule 4.7.2 of the [Information Security Policy](policy-information-security.md)). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Asymmetric encryption | RSA-4096, ECC P-384 or stronger for new keys and certificates. **P-256 and Ed25519:** no new P-256 or Ed25519 keys are made, except where a device chip or a program offers nothing stronger. Each exception is written down by name with an end date. For example, the key of a device certificate is such an exception where the security chip offers only P-256, or only P-256 and RSA-2048. Under an exception, Ed25519 is used for digital signatures only, not for certificates, and only in a module that section 5.1 accepts and whose validation covers EdDSA with Ed25519. Every P-256 and Ed25519 key, old or new, is replaced by 31 December 2027, unless a written risk decision says otherwise. **Connection keys:** the ban on new P-256 keys does not yet cover the short-lived (ephemeral) P-256 keys that a protocol makes for one connection. The protocols are those that the In Transit row in section 4 allows: TLS 1.3 or stronger, SSH 2.0 or stronger, and IPsec under the conditions of that row. These keys stay allowed until 31 December 2027, without an exception by name, so that partners and other third parties have time to upgrade. After that date, the end date for all P-256 keys applies to them too: outside an approved hybrid, they are no longer used, unless a written risk decision says otherwise. This point covers no key that is kept, such as the key of a certificate, and it changes no other rule on key establishment. The protocol must still be an approved one (step 1.1 of the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md)). The rules of the roadmap on new systems (Phase 3) and on fallback to classical-only key establishment (Crypto-agility) still apply; such a fallback still needs an approved exception. **Hybrids:** P-256 or Ed25519 may stay as the classical half of an approved hybrid: P-256 with ML-KEM or ML-DSA, Ed25519 only for signatures, with ML-DSA. X25519 is approved by the organization for use only as the classical component of hybrid key exchange; this is an organizational approval, and no NIST approval of X25519 is claimed. The X25519 specification is not held in the reference base; confirm X25519 against its specification before treating this approval as verified. <!-- ref-absence: X25519 --> **RSA-2048:** keys and certificates already in use stay acceptable until they are retired as the Phase 5: Full production migration section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md) sets, subject to that phase's exceptions. External deadlines, the dates of NIST's page Cryptographic Algorithm Transitions included, bind the organization only as the roadmap's rule for binding and adopted external deadlines in its Phased migration roadmap and External timelines sections provides. On that page (30 December 2026; not held in the reference base <!-- ref-absence: NIST page Cryptographic Algorithm Transitions, Transition Timelines -->), P-256 and Ed25519 are deprecated now and disallowed for new protection after 31 December 2027, and RSA from 2048 bits and P-384 are deprecated after 31 December 2028; the CISO reviews this approval under the Review Frequency of this policy. New keys and certificates must use the floor above, apart from the exceptions, the connection keys, and the hybrids that this row names. Section 5.1 applies to them too. A system bound by the Australian ISM (June 2025) does not use Ed25519: of the classical methods for signatures, the ISM approves only ECDSA and RSA (the ISM applicability limits of the roadmap). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Hashing | SHA-512, BLAKE2b-512, for integrity hashing where the organization selects the algorithm (for example log, document, evidence and data integrity). Where an external specification or ecosystem interface mandates a digest algorithm or format (for example OCI image digests, SLSA and in-toto provenance, Sigstore signatures, SBOM component hashes, or git object identifiers), that algorithm is used only for interoperability within that interface, and the governing specification is documented. Password-based encryption (its own row in this table), and key derivation and TLS (section 4), are governed separately; message authentication is governed by its own row in this table, and signature algorithms are not integrity hashing and are outside this row. Integrity values already recorded keep the algorithm they were recorded with; new values use SHA-512 or BLAKE2b-512. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Message authentication | HMAC-SHA-512 or HMAC-SHA-384 (NIST FIPS 198-1), or KMAC256 (NIST SP 800-185), for new message-authentication codes where the organization selects the algorithm. Keys are at least 256 bits and meet any larger minimum the applicable protocol sets. Existing HMAC-SHA-256 keys and tokens migrate to the approved algorithms at their next rotation. Keyed hashing for pseudonymization uses the same algorithms and key sizes. HMAC used inside key derivation (section 4) or password-based encryption (its own row), and the authentication tags of authenticated encryption (section 4 and the Symmetric encryption row), are governed by those entries, not by this row. Where an external specification or ecosystem interface mandates a MAC algorithm (for example JWT HS256 for interoperability with a third-party service), that algorithm is used only within that interface, and the governing specification is documented. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Password-based encryption | This row covers password storage (password hashing) and keys derived from passwords. **Keys derived from passwords:** section 5.1 applies to every key, and deriving a key from a password is a form of key generation (NIST SP 800-133 Rev. 2, section 3.1). Such a key is therefore derived only with PBKDF2-HMAC, with the hash functions and iterations in (1), in a module that section 5.1 accepts and whose validation covers PBKDF2. Each derived key has its own random salt, at least as long as the output of the hash function used: 256 bits with SHA-256 and 512 bits with SHA-512. This minimum length applies to every key that is first derived on or after 2026-12-26, and to an existing key when it is next replaced, at the latest by 2027-12-26. Deriving the same key again, for example at an unlock, does not replace it. The password is changed before a key is replaced (NIST SP 800-133 Rev. 2, section 6.5). A new salt gives a new key, so the old password and the old salt stay available, protected, for as long as section 5.5 keeps the old key. A key that was first derived before 2026-12-26 with scrypt, or with Argon2id (at least 19 MiB of memory, 2 passes and 1 lane), may stay in use until 2027-12-26, also where no validated module covers the method. **Password storage:** a stored password hash is not a key, so section 5.1 alone does not require a validated module for it. A new system uses the first of these methods that applies. (1) Where a law, a contract or a customer requires a validated cryptographic module: PBKDF2-HMAC-SHA-512 with at least 220,000 iterations or PBKDF2-HMAC-SHA-256 with at least 600,000 iterations, in a module whose validation covers PBKDF2. (2) Otherwise Argon2id (preferred) with at least 64 MiB of memory (m=65536 KiB), 3 passes (t=3) and 4 lanes (p=4). Where the implementation does not let the number of lanes be chosen, its fixed number is used with the same memory and passes. (3) Where neither the platform nor an approved library provides Argon2id: scrypt with at least N=2^17, r=8 and p=1. (4) Where neither provides Argon2id or scrypt: PBKDF2-HMAC with the hash functions and iterations in (1). A system bound by the Australian ISM uses only PBKDF2-HMAC-SHA-512 with the iterations in (1), for password storage and for derived keys; this is an organizational reading, because the ISM (June 2025) names no password hashing method. Every stored password has its own random salt of at least 32 bits, and the whole password is processed, never truncated (NIST SP 800-63B Rev. 4 §3.1.1.2). bcrypt must not be used in a new system or to derive a key. **Existing systems:** an existing system must meet the password storage rules of this row by 2027-12-26. The order of the methods binds new systems only. An existing hash that reaches the minimum of any of the methods (1) to (4) stays; but where (1) or the ISM rule binds the system, only the method named there counts. "Existing password hashes" under this table sets the rules until then and what happens to old hashes. **Sources:** the scrypt and PBKDF2 minimums for password storage, and the limit of bcrypt to older systems, follow the OWASP Password Storage Cheat Sheet. The minimum salt length for derived keys follows the section "Identifying Insecure and/or Deprecated Cryptographic Algorithms" of the OWASP Mobile Application Security Testing Guide (MASTG) v2.0.0, which gives it as a recommendation for mobile apps. The Argon2id minimum for new systems, the bcrypt cost, the use of the PBKDF2 iterations for derived keys, the rule that each derived key has its own salt, the use of that salt length as a requirement for every system, and the dates from which it applies are organizational values. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |
| Post-quantum cryptography | ML-KEM (derived from CRYSTALS-Kyber; NIST FIPS 203 (2024)) for key encapsulation, ML-DSA (derived from CRYSTALS-Dilithium; NIST FIPS 204 (2024)) for digital signatures, and SLH-DSA (NIST FIPS 205 (2024)) where a conservative hash-only signature assumption is required; stateful hash-based signatures (LMS, HSS, XMSS, XMSS^MT) under NIST SP 800-208 (2020) for firmware and code signing only. The parameter tiers, the hybrid position, the key combiner rule and the ISM applicability limits are those of the Target PQC algorithms and Parameter sets and NIST security categories sections of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md), and the module rule for stateful hash-based signature keys is section 5.1. NIST SP 800-208 (2020) prohibits exporting the private keying material of a stateful hash-based signature key, and as an organizational rule that key must not be escrowed or backed up either. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. |

**Existing password hashes.** Until 2027-12-26, an existing system that uses Argon2id keeps at least the earlier minimum of the Password-based encryption row (19 MiB of memory, 2 passes and 1 lane). PBKDF2 has no lower interim minimum: the values in (1) of that row apply now, and PBKDF2 with SHA-1 is not permitted. For scrypt, no interim minimum applies: it must reach the values in (3) by 2027-12-26. A system that uses bcrypt uses a cost of at least 12 for every new hash and rejects passwords longer than 72 bytes, or longer than the limit of its bcrypt implementation where that is smaller. An older hash that is below these minimums gets the extra layer below. This period does not permit plaintext storage or a general-purpose hash used alone. It does not apply to keys derived from passwords; the row sets the dates for those.

- **Extra layer:** where a system can do it, an old hash (one that does not meet the row) gets the new method as an extra layer as soon as possible, without waiting for a login. The old hash is then the input of the method that the row sets for a new system, and its salt and settings are kept. At the next login, a direct hash of the password by that method replaces it.
- **Hold check:** the check for a legal hold or an investigation in section 8.2 of the [Data Classification and Handling Standard](standard-data-classification-and-handling.md) comes before an old hash is overwritten, by the layer or at a login, or deleted. Where a hold or an investigation covers the hash, or the check is not complete, the old hash is preserved unchanged, outside login use. The layer and the new hash are still made for login use.
- **Deletion:** on 2027-12-26, every remaining hash that does not meet the row, with or without the layer, is deleted, except one that the hold check preserves. The person sets a new password through a reset that does not rest only on an old email address. Old hashes in backups go as the backups run out, unless a hold or an investigation covers them.
- **Sources:** the layer and its replacement at the next login follow the section "Upgrading Legacy Hashes" of the OWASP Password Storage Cheat Sheet, which warns that layering can make hashes easier to crack. That section also describes deleting the hashes of people who have been inactive for a long time and requiring a reset. Adding the layer as soon as possible, the date, the deletion of every remaining old hash, and the rules on the hold check, the reset, and backups are the organization's own.

Retirement of every classical-only public-key algorithm for certificates and keys in this table, and removal of the classical components of hybrid key establishment and of hybrid signatures, X25519 included, follow the Phase 5: Full production migration and Phase 6: PQC transition decision and cutover sections of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md), with the exceptions those sections name. Outside an approved hybrid, P-256 and Ed25519 keys are replaced earlier, by the date in the Asymmetric encryption row. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. The public-profile exception, which the roadmap's Phase 3: Pilot and new systems section governs (eligibility, approval through the Section 11 exception process before use, evidence, endpoint, review and reporting), covers only the certificates of a publicly trusted profile, including the classical signature component in them, and never a classical key-establishment component. The X25519 specification is not held in the reference base; confirm X25519 against its specification before treating this reference as verified. <!-- ref-absence: X25519 -->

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

When Confidential or Restricted data is shared externally, DLP must take the action that section 5.2 of the [Data Loss Prevention Standard](standard-data-loss-prevention.md) sets for its level.

---

## 8. Sector-programme trade-data protection

### 8.1 Encryption requirements

Where the organization participates in a sector programme for trade and customs data (for example, BASC-certified operations), all trade, customs, and cargo data that the programme covers must:

- Be encrypted at rest and in transit under the organization's trade-data protection controls and, where the organization operates an ISO 28000:2022 security management system, consistent with that system (the standard does not name encryption; it asks for the protection of documented information, 7.5.1 and 7.5.3).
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

Encryption keys must be kept separate from AI training environments. The class of the data decides where they are stored, as section 5.3 sets for all keys. A key that protects Restricted AI data is stored in a dedicated HSM of the organization, or in a cloud KMS under the three conditions of "Keys for Restricted data" there. A key for less sensitive AI data follows the normal rule of that section.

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

- Approval through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md), with CISO co-approval, or in an area of the CISO that of the CISO's superior (encryption exceptions are security-related), in addition to, not in place of, the risk-tier approver.
- Documented business justification and risk assessment.
- A temporary exception record in the Exception Register; duration and renewal per that policy's §4.3.
- For IKEv1, group pre-shared keys, or 3DES in IPsec, also the named owner, the end date, and the second layer of protection that the In Transit row in section 4 asks for.
- For the private key of a partner connection in a file on the server, also the name of the system and the other points that "Private keys for partner connections" in section 5 asks for.

### 11.2 Sector-programme exceptions

Where the organization adopts additional encryption controls for a sector programme (for example, for customs data in BASC-certified operations), exceptions to those programme-specific controls follow the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (with CISO co-approval, or in an area of the CISO that of the CISO's superior, as security-related exceptions) and additionally are not permitted unless explicitly authorized by the sector-conditional role defined by the relevant sector annex and the Enterprise Risk Committee. This sector overlay is deliberately stricter than the baseline trade-and-customs limb of §4.2.2 (compliance-officer co-approval with ERC notification); the stricter requirement governs. See [`compliance/`](../compliance/).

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
| NIST SP 800-131A Rev. 2 | Transitioning the Use of Cryptographic Algorithms and Key Lengths (March 2019); its transition guidelines are superseded by the NIST page that section 6 names |
| NIST SP 800-208 (2020) | Recommendation for Stateful Hash-Based Signature Schemes |
| NIST FIPS 203 (2024) | Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM) (August 2024) |
| NIST FIPS 204 (2024) | Module-Lattice-Based Digital Signature Standard (ML-DSA) (August 2024) |
| NIST FIPS 205 (2024) | Stateless Hash-Based Digital Signature Standard (SLH-DSA) (August 2024) |
| PCI DSS v4.0.1 | Requirement 3: Protect Stored Account Data |
| ETSI EN 304 223 V2.1.1 (2025-12) | Provision 5.2.1-4: protection of sensitive data, such as training or test data, against unauthorized access; informative implementation guidance ETSI TR 104 128 V1.1.1 (2025-05) 6.5.5 (Provision 5.2.1-4, written against the predecessor ETSI TS 104 223), example measures: encryption at rest and in transit, including model artifacts and training data |
| BASC International Security Standard 6.0.2/6.0.3 (2022) | Trade and Customs Data Security (example sector programme; applies where the organization participates in BASC) |
| WCO SAFE Framework (2025 edition) | Annex IV element F (Information Exchange, Access and Confidentiality) |
| ISO 28000:2022 | 7.5.1 and 7.5.3: protection of documented information (example, like the BASC row; applies where the organization operates such a system) |

The WCO SAFE Framework row, like the BASC row, is an example sector programme and applies only where the organization participates in a programme under it.

---

*This document is released under CC BY-SA 4.0.*



**End of Document**
