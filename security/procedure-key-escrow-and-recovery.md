# Key Escrow and Recovery Procedure

**Document Title:** Key Escrow and Recovery Procedure\
**Document Type:** Procedure\
**Version:** 2.4.2\
**Date:** 2027-01-01\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/policy-encryption-and-key-management.md`](policy-encryption-and-key-management.md), [`security/framework-cryptographic-key-lifecycle.md`](framework-cryptographic-key-lifecycle.md), [`security/procedure-cryptographic-key-operations.md`](procedure-cryptographic-key-operations.md), [`security/standard-privileged-access-management.md`](standard-privileged-access-management.md), [`security/standard-endpoint-hardening.md`](standard-endpoint-hardening.md), [`security/procedure-access-control.md`](procedure-access-control.md), [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md), [`security/procedure-onboarding-and-offboarding.md`](procedure-onboarding-and-offboarding.md), [`resilience/procedure-backup-and-recovery.md`](../resilience/procedure-backup-and-recovery.md), [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material change to escrow architecture, cryptographic standards, or jurisdictional rules\
**Repository Path:** [`security/procedure-key-escrow-and-recovery.md`](procedure-key-escrow-and-recovery.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure governs key escrow and key recovery operations within the organization. It distinguishes recovery of productivity-data keys (where business continuity favours recovery) from recovery of cryptographic root and signing keys (where recovery is governed by stricter ceremony and dual control). It defines the escrow architecture, the authority model, the recovery triggers, the ceremony, and the auditable evidence retained.

---

## Scope

This procedure applies to keys held in the organization's secrets management service, hardware security modules, full-disk-encryption escrow, certificate authority key material, code-signing keys, secret-management keys, customer-managed cloud encryption keys, payment-related keys subject to PCI DSS scope, and equivalent, except that the private key of a signing key pair and its seed must never be escrowed (Section 9, item 4), and a stateful hash-based signature private key must never be escrowed, exported or backed up (Section 9, item 5). It distinguishes three categories with different recovery characteristics.

It does not cover ephemeral key-agreement keys (including the classical and ML-KEM ephemeral components of a hybrid key agreement, as the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), section 1.1, defines them), ephemeral session keys and other session keys derived from them, derived encryption keys without business-recoverability requirements, or backup data integrity keys whose recovery is implicit in the resilience programme.

---

## Section 1: key categories

| Category | Examples | Recovery characteristic |
| --- | --- | --- |
| Category 1: Productivity-data keys | Full-disk encryption recovery keys; user-mailbox encryption keys; collaboration-platform content keys | Recoverable by a controlled internal process to support business continuity |
| Category 2: Operational service keys | Service-account secrets; API keys; database encryption keys; backup encryption keys | Rotated rather than recovered where possible; recovery only in narrow incident scenarios |
| Category 3: Root and signing keys | CA root keys; code-signing root keys; HSM master keys; production payment-related keys | Recovery only under formal ceremony; rotation preferred; loss of these keys is a P1 incident. A signing root key (a CA root key or a code-signing root key) must never be escrowed and may be backed up only under Section 9, item 4; its recovery is a backup recovery, not an escrow retrieval; the private post-quantum certificate authority hierarchy that the Standards and architecture phase of the Post-Quantum Cryptography Readiness Roadmap requires has such a root key; a post-quantum signing root key must use a category 5 parameter set chosen from the list in the Implementation safeguards section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md), and the roadmap's ISM applicability limits (its Target PQC algorithms section) and its NIST SP 800-208 (2020) conditions (the Choosing a signature algorithm paragraph of its Parameter sets and NIST security categories section) govern every choice in that list; a stateful hash-based signature root key is never escrowed, exported or backed up (Section 9, item 5) |

The category determines the escrow design (for the keys in the category that may be escrowed; a signing private key and its seed are never escrowed, Section 9, item 4), the recovery authority, and the audit posture.

---

## Section 2: escrow architecture

### Category 1 escrow

| Control area | Requirement |
| --- | --- |
| Storage | Recovery keys escrowed automatically by the endpoint management platform; storage only in its protected store, in the cloud or on-premises identity directory with platform-native protection, never on the device that the key opens. A person's mail keys (S/MIME) need no escrow and no recovery copy; "Mail keys of a person" in section 5 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) says where they may stay. For the keys of device certificates and user certificates, and for SSH keys, on a managed device, no escrow and no recovery copy is made; if the device is lost or stolen, they are revoked and replaced, never restored ("Device certificates, user certificates, and SSH keys" in section 5 of that policy) |
| Access | Restricted to a defined administrative role; access logged. The recovery key of a device may be read only by a few named people in that role; each reading is logged, and the log is out of their reach |
| Change of the recovery key of a device | Within 24 hours after each use, and when one of the people who may read it leaves; a reading counts as a use. The old key of a laptop is destroyed only after the new one is confirmed in the management system, and needs no CISO approval first (section 7.4 of the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md)). While a legal hold or an investigation is known to apply to the device, the hold and investigation safeguard in Section 8 comes first: the device stays unaltered, and the key that opens it is kept |
| Backup | Escrow service has its own backup with documented restoration; loss of the escrow service does not lose the key material |
| Geographic redundancy | Where customer-managed-key configurations are used at scale, the escrow has documented geographic redundancy |

### Category 2 escrow

| Control area | Requirement |
| --- | --- |
| Storage | A service-account secret or an API key: the secrets management service or, on-premises, the PAM vault (section 5 of the [Developer Security Requirements](../dev-security/standard-developer-security-requirements.md)). An encryption key: only the stores that section 5.3 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) allows |
| Versioning | Multiple versions retained where rotation is mid-roll-out. A superseded data-encryption key version is purged only after the data it protects has been re-encrypted under the new version or destroyed (NIST SP 800-57 Part 1 Rev. 5, section 5.3.6), not merely after the rotation window. It is also kept while a legal hold or investigation covers data still encrypted under it, such as a backup or export ([Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), section 7.1). A credential (service-account secret, API key) is purged once rotation completes and dependents no longer reference it |
| Access | Secrets accessed by service identities at runtime; human access only in an emergency, under a grant of the [Emergency Authority Standard](../governance/standard-emergency-authority.md); each such access alerts the SOC at once, and each secret that a person has seen is changed at the latest when the emergency ends |
| Backup | Per the platform's documented backup model; recovery tested |
| Compromise handling | Compromised secret rotated immediately, except where people's safety or care comes first ([Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), section 6.1); not recovered |

### Category 3 escrow

| Control area | Requirement |
| --- | --- |
| Storage | HSM-backed, only in the stores that section 5.3 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) allows; for high-sensitivity keys, such a store that is offline or air-gapped. For the root key of the organization's own certificate authority, the option that the organization picks in section 5.1 of the [Certificate Authority Management Standard](../operations/standard-certificate-authority-management.md) sets the store instead |
| Key ceremony | Documented ceremony with multiple custodians and observers |
| Custody | M-of-N split custody (e.g. Shamir secret sharing) where the key material is sensitive enough to warrant it; always for a payment-related key in cleartext that people handle by hand (split knowledge and dual control: PCI DSS v4.0.1, requirement 3.7.6) |
| Backup | Independent backup ceremony; backups stored in separate physical location with equivalent control posture; a payment-related key in cleartext has the fewest custodians (PCI DSS v4.0.1, 3.6.1.3) and is kept in the fewest places possible (PCI DSS v4.0.1, 3.6.1.4); not applicable to a stateful hash-based signature private key, which must never be backed up (Section 9, item 5); a backup of any other signing private key must meet the conditions in Section 9, item 4 |
| Compromise handling | Compromised root key is a P1 incident; rotation triggers cascading re-issuance for everything signed by the prior key |

---

## Section 3: recovery triggers

| Trigger | Permitted categories | Authority |
| --- | --- | --- |
| User locked out of their own encrypted device | Category 1 | IT service desk per the documented self-service workflow |
| Departed employee's encrypted device requires recovery of business-critical data | Category 1 | Request by HR or IT Operations; CISO or delegate approval; Legal Counsel notified; the person is told before the review, the review is limited, and private messages stay out of it, as items 7.5.3, 7.5.4, and 8.5.1 of the [Onboarding and Offboarding Procedure](procedure-onboarding-and-offboarding.md) set |
| Investigation requires access to a specific user's encrypted material under documented lawful basis | Category 1 | Request by the investigator; Legal Counsel approval; approval of whoever is responsible for the data use, who is not the investigator, with the Data Protection Officer's advice recorded; where the residual risk to individuals remains high or critical, or the Data Protection Officer advises against the recovery, the Executive Committee decides instead of that person, with a written reason (Step 5.1 of the [Privacy Impact and Cross-Border Transfer Procedure](../privacy/procedure-privacy-impact-and-cross-border-transfer.md)); where that person is the one under suspicion, or a close colleague, "The person under suspicion" below this table applies; investigation per the security incident response procedure. Where the data is needed at once, "Investigation that cannot wait" below this table applies |
| Service-account secret loss preventing automated workflow | Category 2 | Request by the service owner; approval per the Category 2 routine row of the dual-control matrix in Section 4; secret rotated rather than recovered where rotation is feasible; no person reads the secret, except in an emergency (the Access row for Category 2 in Section 2) |
| Material customer-impacting outage where a known secret is the blocker | Category 2 | Request by the responder performing the recovery; approval by a different person: the Incident Commander or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2), or, for a security P3 or P4 with no Incident Commander assigned, the CISO or delegate, or, for an outage handled as an IT operations incident under the IT Service Management Framework, the CIO or CISO; an Incident Coordinator, where appointed, coordinates only and does not approve the recovery |
| Production payment-related key requires recovery (lost or corrupted) | Category 3 | Joint approval by CISO and CIO and Finance; PCI DSS implications reviewed |
| CA root or code-signing root recovery | Category 3 | Joint approval by CISO and CIO; documented ceremony |
| Disaster recovery testing | Categories 1, 2, and 3 | Per the resilience testing schedule; non-production keys preferred where possible |

**The person under suspicion.** Whoever is responsible for the data use may be the person under suspicion, or a close colleague. The Executive Committee then takes the place of that person in the table and in the look on the next working day below. Neither the person under suspicion nor the close colleague is told of the investigation for this approval, and a member of the Committee who is one of them takes no part.

**Investigation that cannot wait.** Where an investigation needs the data at once and there is no time for the approvals in the table:

1. Legal Counsel alone approves the recovery, at once. The documented lawful basis is still needed. The investigator never approves it.
2. Whoever is responsible for the data use, who is not the investigator, and the Data Protection Officer look at it on the next working day. Each of them can stop it. The access then ends at once.
3. Where the table gives the decision to the Executive Committee (the residual risk to individuals remains high or critical, or the Data Protection Officer advises against the recovery), the access ends at once when the look on the next working day shows this. It opens again only if the Executive Committee decides so, with a written reason.
4. The request record (Section 6) says why there was no time, and holds the time of each step and the result of the look on the next working day.

Recovery is the exception; rotation is the default. Where rotation is feasible without business impact, rotation is preferred over recovery.

---

## Section 4: dual control and separation of duties

| Recovery class | Minimum control |
| --- | --- |
| Category 1 routine self-service | Single authorized role with logged action; user-side authentication |
| Category 1 departed-employee recovery | Two roles: requester (HR or IT Operations) and approver (CISO or delegate); logged action |
| Category 1 investigation recovery | Three approvals: requester (investigator), Legal Counsel, and whoever is responsible for the data use or, where Section 3 says so (also where that person is the one under suspicion, or a close colleague), the Executive Committee; the Data Protection Officer's advice recorded; logged action. Where the data is needed at once, Legal Counsel alone approves first, and whoever is responsible for the data use and the Data Protection Officer look at it on the next working day and can stop it; where the decision is the Executive Committee's, the access ends until the Committee has decided (Section 3) |
| Category 2 routine | Two roles: requester (service owner) and approver (security operations lead); logged action. The secret goes from its store back to the service, and no person reads it; a person reads it only in an emergency (the Access row for Category 2 in Section 2) |
| Category 2 incident | Documented within the incident timeline; two roles: the responder performing the recovery as requester and, as approver, a different person: the Incident Commander or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2), or, for a security P3 or P4 with no Incident Commander assigned, the CISO or delegate, or, for an outage handled as an IT operations incident under the IT Service Management Framework, the CIO or CISO; logged action; an Incident Coordinator, where appointed, coordinates only and does not approve the recovery |
| Category 3 | Joint approval by CISO and CIO, with Finance also approving a production payment-related key; documented ceremony with at minimum three custodians and one independent observer; recorded and retained as Section 5 sets. Each custodian of a payment-related key acknowledges the duties of a custodian in writing or electronically (PCI DSS v4.0.1, requirement 3.7.8) |

No single role can complete a Category 2 or Category 3 recovery without separation of duties.

---

## Section 5: recovery ceremony (Category 3)

A Category 3 ceremony follows these steps, whether the key material comes from escrow (for an escrowable Category 3 key, such as an HSM master key or a production payment-related key) or from the Section 9, item 4 backup of a signing root key; recovering a signing root key from backup is a backup recovery, not an escrow retrieval, and creates no escrow record. The ceremony is video-recorded where the law and the rules of the site permit, without showing key material; otherwise it is documented in a contemporaneous written record signed by all participants.

| Step | Action | Roles |
| --- | --- | --- |
| 1 | Pre-ceremony briefing: confirm authority, scope, expected output | All participants |
| 2 | Verify identities and clearances of all participants | Witness |
| 3 | Confirm physical environment integrity (room sweep, device check) | Witness |
| 4 | Retrieve sealed key shares from their secured storage | Custodians |
| 5 | Reconstitute the key per the M-of-N scheme | Custodians under witness observation |
| 6 | Perform the authorized operation (e.g. issue a new subordinate, re-sign, rotate) | Custodians |
| 7 | Destroy or re-seal shares per the documented protocol; where a legal hold or investigation covers data the key protects, directly or through a key it wraps, re-seal the shares instead of destroying them ([Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), section 7.1) | Custodians under witness observation |
| 8 | Document the ceremony record: participants, actions taken, outputs, evidence references | Witness |
| 9 | Sign the ceremony record | All participants |
| 10 | File the ceremony record, and enter its reference in the Key Lifecycle Register entry of the key | Witness |

The ceremony record is retained for the lifetime of the key plus seven years, the period that section 5.5 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) sets for destruction events, and is available for audit.

---

## Section 6: authorization flow

For every recovery the procedure produces a request record with:

| Field | Required content |
| --- | --- |
| Request ID | Unique identifier |
| Category | 1, 2, or 3 |
| Key identifier | Per the cryptographic key lifecycle framework |
| Requester role | Role making the request |
| Justification | Specific reason for recovery rather than rotation |
| Approver(s) | Per the dual-control matrix above; for an investigation that could not wait, also the reason, the time of each step, and the result of the look on the next working day (Section 3) |
| Privacy review | Where personal data is implicated |
| Legal review | Where the request relates to investigation, dispute, or compliance |
| Scheduled date | Where a ceremony is required |
| Outcome | Recovered, Refused, Rotated instead |
| Evidence reference | Pointer to ceremony record or system log |
| Closure | Date and signature |

---

## Section 7: post-recovery actions

| Action | Required content |
| --- | --- |
| Operational recovery | The recovered key supports the authorized operation only; not retained beyond the operation |
| Forced rotation | The key is rotated as soon as the recovery operation completes or, where it was recovered in an emergency under the [Emergency Authority Standard](../governance/standard-emergency-authority.md), at the latest when that emergency ends. For the recovery key of a device, "Category 1 escrow" in Section 2 decides instead: it changes within 24 hours after each use |
| Audit log review | All access to the key material around the recovery window reviewed. Logged and reviewed are at least: each request, approval, and refusal; each reading, export, use, and rotation of the key; each failed attempt; and each change to the access rights or the log |
| Notification | Affected parties (data subjects, regulators, customers) notified per the applicable obligations where the recovery creates a notification trigger |
| Lessons learned | Recoveries that revealed gaps feed the corrective action register |

---

## Section 8: lost or compromised key handling

| Class | Required response |
| --- | --- |
| Category 1 lost | Self-service rekey where possible; otherwise, subject to the hold and investigation safeguard below, device reimage |
| Category 1 compromised (exposed escrow) | Treat as a personal-data exposure, per the paragraph on personal data below this table |
| Category 2 lost | Rotate; affected service downtime accepted as the cost of the rotation; recovery from escrow only where rotation is not feasible, with the Section 3 and Section 4 Category 2 approvals; no person reads the secret, except in an emergency (the Access row for Category 2 in Section 2) |
| Category 2 compromised | Incident, classified per [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) §3.1: P1 where any P1 criterion is met (including a secret that gives privileged access, or active exfiltration through the secret), otherwise P2; rotate and investigate; cascade to dependent secrets |
| Category 3 lost | P1 incident; recovery ceremony from backup if available; full audit; consider trust-chain rotation if recovery integrity is uncertain |
| Category 3 compromised | P1 incident; immediate ceremony to rotate; full trust chain re-issued; customer and regulator notification per applicable rules |

**Personal data.** A compromised key of any category that protects personal data, whatever its classification level, also goes at once to the [Data Protection and Privacy Breach Response Procedure](../privacy/procedure-data-protection-and-privacy-breach-response.md).

**Hold and investigation safeguard for device reimage, key destruction and system rebuild.** Before any key zeroization, purge of a superseded key version (Section 2) or destruction of key shares after a ceremony (Section 5) under this procedure, the Key Custodian must complete the single key destruction check in the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md), section 7.1. Defer that step where a hold or investigation applies, or either part of that check is incomplete, under that section's retention and release requirements. A device reimage destroys the device contents, as a full wipe does, and a system rebuild overwrites the original storage. Before any reimage or system rebuild under this procedure, the role performing it must confirm whether a legal hold or investigation applies to the device or system, its user, or its data. The check uses the two-part confirmation in rule 2 of the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1. A check of the GRC platform and Records Register confirms only whether a hold is recorded. Under that rule, Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2) confirms whether an investigation under [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) treats the device or system, its user, or its data as evidence. Only Legal Counsel confirms whether an investigation by an external authority treats the device or system, its user, or its data as evidence, and whether a hold is required but not yet recorded. Where a legal hold or investigation applies, or that status cannot be confirmed, keep the device or original storage volume unaltered in secure custody, with its encrypted contents. Defer the reimage or rebuild and any reassignment or disposal that would prevent evidence preservation. Neither action may proceed until Legal Counsel, in writing, formally releases the hold or narrows it so that it no longer covers the device contents. For an investigation without a legal hold, neither action may proceed until Legal Counsel confirms in writing that the investigation no longer treats those contents as evidence, consistent with rule 8 of the same decision table. A backup or forensic image does not substitute for keeping the original and does not itself authorize the action. Service recovery proceeds on replacement hardware, a new instance, or restored copies, never by reimaging or rebuilding the held original in place. Record the check, deferral and Legal Counsel's release or confirmation. Where no legal hold or investigation applies, the action proceeds as this procedure describes. Zeroizing a key makes the data it protects unrecoverable. The contents of a device or system held under this safeguard are data under a hold or investigation, so the section 7.1 check retains any escrowed key needed to decrypt them.

---

## Section 9: post-quantum considerations

Where the affected key is in scope of the post-quantum cryptography roadmap, which this procedure takes to cover hybrid (classical plus post-quantum) keys, pure ML-KEM keys (including ML-KEM backup and escrow keys), pure ML-DSA and SLH-DSA signing keys, PQC private-key seeds, and the classical keys being migrated, across the key categories in Section 1:

1. Cryptographic-agility tooling supports a phased migration without losing escrow continuity.
2. Hybrid schemes (classical plus post-quantum) used for key establishment or encryption must carry a documented escrow path during the transition window for their eligible persistent keys only: a static key-establishment or encryption private key and its seed, where business recoverability requires them. The ephemeral components of a hybrid key agreement (an ML-KEM key pair generated for a single execution of a protocol, and the classical ephemeral key) and the session keys derived from them are never escrowed and need no escrow path; a hybrid signing key and a stateful hash-based signature private key have none (items 4 and 5).
3. Recovery ceremonies during the transition explicitly note the cryptographic suite in use.
4. Only key-establishment and encryption private keys and their seeds may be escrowed, for example an ML-KEM backup or escrow key and its seed, under the Section 2 architecture for their key category, and the M-of-N split custody in Section 2 applies to those PQC keys as it applies to classical keys. The private key of a signing key pair (classical, hybrid, ML-DSA or SLH-DSA) and its seed must never be escrowed. NIST SP 800-57 Part 1 Rev. 5, section B.3.1.1, states that private signature keys in general are not archived and that backing them up is not usually desirable, because it puts the non-repudiation of their signatures in question, although recovery from backup may be justified, for example for the private signature key of a CA. Where a signing private key in Category 3 is backed up under the Section 2 backup row, the backup must follow an assessment of the key's importance and of the time to recover it against the time to generate a new key pair and certify and distribute its public key; the key must be recovered by a highly secure method, used only for the immediate need, and replaced as soon as possible after recovery. A seed from which an ML-KEM decapsulation key can be computed must have the same safeguards as that decapsulation key (NIST FIPS 203 (2024)), and a seed from which an ML-DSA private key can be computed the same safeguards as that private key (NIST FIPS 204 (2024)). Nothing in this item permits a copy of a stateful hash-based signature private key or its seed (item 5).
5. A stateful hash-based signature private key (LMS, HSS, XMSS, XMSS^MT) must not be exported, escrowed or backed up. NIST SP 800-208 (2020) requires key and signature generation in hardware cryptographic modules that do not allow secret keying material to be exported, even in encrypted form, and prohibits exporting private keying material; the ban on escrow and backup is an organizational rule. The escrow and backup rows in Section 2 do not apply to it; for resilience against module failure, the organization uses the options NIST SP 800-208 (2020) describes instead of copies, such as several stateful keys on different modules, or HSS or XMSS^MT with trees instantiated on different modules.
6. The escrow record of every escrowed key holds the data needed to use the key again: its algorithm, mode or method, key length, owner, and usage scope, and any initialization vector, salt, or domain parameter that belongs to it. For a key in scope, it must also name the algorithm suite and the parameter set (for example, static ML-KEM-768, or a static hybrid (static ECDH plus ML-KEM-768) key-establishment key; only key-establishment and encryption private keys and their seeds are escrowable, item 4).

---

## Section 10: audit and assurance

| Activity | Cadence |
| --- | --- |
| Escrow service health check | Quarterly |
| Recovery test (non-disaster) | Quarterly for Category 1; once a year for Categories 2 and 3, for Category 3 with a trial key where possible |
| Recovery-record completeness audit | Quarterly |
| Independent assurance over the procedure | Annual for Category 3 operations; every two years for Categories 1 and 2 |
| Metric reporting | Quarterly to the CISO; aggregate annual report to the Executive Sponsor |

---

## Operating expectations

1. The escrow service is treated as a tier-1 production service with the corresponding resilience, monitoring, and access posture.
2. Recovery is rare and intentional; the procedure favours rotation, key zeroization, or system rebuild over recovery where they meet the business need, subject to the hold and investigation safeguard for device reimage, key destruction and system rebuild in Section 8.
3. Ceremony participants are trained on the ceremony script; ceremonies are not conducted ad hoc.
4. Loss of key escrow integrity is treated with the same seriousness as loss of the key material itself.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 27002:2022 | §8.24: Use of cryptography | Cryptographic controls |
| NIST SP 800-57 Part 1 Rev. 5 | Recommendation for Key Management | Key lifecycle |
| NIST SP 800-57 Part 2 Rev. 1 | §3.2.2: Key Management Planning Information Requirements, Key Recovery subsection | Case-by-case decision on employing key recovery, weighing continuity of operations against the risk of exposing the key and the information it protects if control of the key is lost |
| NIST SP 800-130 | A Framework for Designing Cryptographic Key Management Systems | CKMS design |
| NIST SP 800-152 | A Profile for U.S. Federal Cryptographic Key Management Systems | Federal profile reference |
| NIST FIPS 140-3 | Security Requirements for Cryptographic Modules | HSM baseline |
| CSA Cloud Controls Matrix v4.1 | CEK domain | Cloud cryptography |
| ETSI EN 319 411 | Trust services for issuing certificates | Where the organization operates a CA |
| PCI DSS v4.0.1 | Requirement 3 | Payment-data cryptography where applicable |
| RFC 5280 | X.509 PKI | CA operations |
| Cryptographic Key Lifecycle Management Framework (internal) | Cross-walk | Authoritative cross-reference |

---

## Limitations

This procedure is a CC BY-SA 4.0 baseline. Specific cryptographic and HSM configurations vary; the procedure expresses the control and ceremony requirements rather than vendor-specific settings. Adopting organizations select escrow tooling per the supplier programme and tune the ceremony script to their specific cryptographic suite. The procedure is not a substitute for HSM vendor documentation or PCI DSS QSA guidance where in scope.

---

**End of Document**
