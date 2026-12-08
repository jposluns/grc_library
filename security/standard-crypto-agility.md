# Crypto-Agility Standard

**Document Title:** Crypto-Agility Standard\
**Document Type:** Standard\
**Version:** 0.0.2\
**Date:** 2026-12-08\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Security Officer\
**Related Documents:** [`security/standard-cryptographic-inventory.md`](standard-cryptographic-inventory.md), [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md), [`security/policy-encryption-and-key-management.md`](policy-encryption-and-key-management.md), [`security/framework-cryptographic-key-lifecycle.md`](framework-cryptographic-key-lifecycle.md), [`security/register-approved-key-agreement-protocols.md`](register-approved-key-agreement-protocols.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material cryptographic standard or operational change\
**Repository Path:** [`security/standard-crypto-agility.md`](standard-crypto-agility.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **DRAFT.** This is a draft for review; the first release version of this document is expected on 2026-12-09.

## Purpose

This standard defines how to record pinning points, profile selections, and crypto-agility checks.

---

## Scope

Use this standard to document configuration mechanisms and checks for software, appliances, firmware, hardware, and supplier services.

---

## Dependency on the cryptographic inventory

Use the pinning-point records in [section 2](#2-inventory-of-pinning-points) and link them to the [cryptographic inventory record](standard-cryptographic-inventory.md). Reconcile the inventory record to the observed system configuration.

---

## Requirements

### 1. Algorithm identifiers held as configuration

1. For configuration rotation and remediation, see the roadmap's [Crypto-agility](roadmap-post-quantum-cryptography.md#crypto-agility) section.
2. Record how the system selects algorithm identifiers, parameter sets, key sizes, and protocol versions and where each selection is configured or pinned.

### 2. Inventory of pinning points

1. For pinning-point coverage and inventory placement, see the roadmap's [Crypto-agility](roadmap-post-quantum-cryptography.md#crypto-agility) section.
2. Link each pinning-point record to the corresponding cryptographic asset inventory entry.
3. Record each point's fixing mechanism, owner, estimated effort to change, and whether it can be changed by configuration.
4. The pinning-point record has separate fields for the remediation route, plan, evidence, tested state, and exception decision. For pinning remediation and its treatment in planning, see the roadmap's [Crypto-agility](roadmap-post-quantum-cryptography.md#crypto-agility) section.

### 3. Negotiation and fallback

1. For negotiation, fallback, and negotiation remediation, see the roadmap's [Crypto-agility](roadmap-post-quantum-cryptography.md#crypto-agility) section. File negotiation evidence in the system's or function's inventory record. When there is a pinning-point record, keep the remediation route and its evidence there and link it from the inventory. Otherwise, file the remediation route and evidence in the inventory record.
2. File each fallback decision once, under a stable decision ID, in the cryptographic inventory record of the primary affected system or function, and link it by that ID from the inventory record of each other affected system or function. Record the affected systems, peer and cryptographic function, reason, and outcome. For an approval, link the exception record for the approvers, approved scope, and end date, link the governing review record, and record the next review date or trigger and the review state. If an approval has no exception link, mark the decision incomplete and record "Missing exception record". For roadmap deviations and fallback approvals, see the roadmap's [Governance and accountability](roadmap-post-quantum-cryptography.md#governance-and-accountability) section. For review applicability and timing, see [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems).
3. For hybrid key establishment and signatures, Australian Government Information Security Manual applicability, and key combiners, see the roadmap's [Target PQC algorithms](roadmap-post-quantum-cryptography.md#target-pqc-algorithms) section.

### 4. Parameter-set baseline

1. For parameter-set selection and implementation safeguards, see the roadmap's [Parameter sets and NIST security categories](roadmap-post-quantum-cryptography.md#parameter-sets-and-nist-security-categories) and [Implementation safeguards](roadmap-post-quantum-cryptography.md#implementation-safeguards) sections.
2. In the target profile record, file a stable profile ID, the function, selected algorithm or hybrid scheme, and parameter set. Record the carrying protocol when the function uses one, "Pending" if selection is open, or "Not applicable" with the reason if the function uses none. Link the dated procurement coverage evidence by cryptographic function. Use the profile ID in links from associated records.
3. If the protocol is being considered or used under the [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md), link its row for the approvals recorded under that register. Keep any baseline deviation's exception reference in a separate link. For either link, record "Pending" if applicable and the record is unavailable, or "Not applicable" with the reason if outside its scope.
4. For procurement and technical profiles, see the roadmap's [Phase 2: Standards and architecture](roadmap-post-quantum-cryptography.md#phase-2-standards-and-architecture) section. For phase entry, see [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems). For roadmap approval assignments and baseline deviations, see [Governance and accountability](roadmap-post-quantum-cryptography.md#governance-and-accountability).
5. In a PKI target profile, also record the issuer, certificate use, and public or private trust context. Link the certificate chain and revocation validation results, the issuance change and rollback evidence, any private trust distribution record, and the separate key disposal evidence as each becomes available. For issuance, exception applicability, and reviews, see the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section. Mark applicable entries or evidence links "Pending" until available and inapplicable fields "Not applicable" with the reason.
   - For applicable private enrolment profiles, link the issuer and hierarchy readiness evidence, test certificate, and relying-party result as each becomes available. For applicability, see [Phase 2: Standards and architecture](roadmap-post-quantum-cryptography.md#phase-2-standards-and-architecture) and [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems).
   - For a public profile, link the readiness assessment and record dated status and evidence for each condition. Record cutover progress, with the date from the cutover record when complete. Link the public-profile exception when sought or granted, its review history when available, and its governing review record, and record the next review date or trigger and the review state. For review applicability and timing, see [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems).
   - For a public profile with an approved exception, keep issuance authority, certificate coverage, and cutover progress as distinct fields. Use "Pending" for an applicable endpoint not yet established.
     - **Issuance authority.** Record the end of classical issuance authority determined under Phase 3. Link the exception, readiness, and applicable binding external deadline records that support it. Record the controlling limit when known, even while the issuance endpoint is pending.
     - **Certificate coverage.** Only if classical certificates were issued under that exception, separately record the end of certificate coverage determined under Phase 3. Link the exception, replacement, and applicable binding external deadline records that support it. Record the controlling limit when known, even while the coverage endpoint is pending.
     - **Cutover progress.** Record it in the cutover progress field described for a public profile above.

### 5. Rotation exercised in testing

1. For rotation checks, route review, and pilot pass criteria, see the roadmap's [Crypto-agility](roadmap-post-quantum-cryptography.md#crypto-agility) and [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) sections.
2. File the check plan, result, and evidence in the function's inventory entry. For a rotation test, link the tested profile or record the configuration tested. For a route review, link the remediation route in the pinning-point record or inventory entry. Mark applicable entries "Pending" until available and use the inventory's inapplicable-field convention for fields the check does not use.

### 6. Downgrade testing

1. For downgrade-resistance gate and applicability, see the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section.
2. File the applicability determination in the function's inventory record. If the gate applies, file the test plan, negotiation logic, profile or configuration tested, and results there. Mark the determination and any applicable evidence "Pending" until available. If the gate does not apply, file the reason with the determination.

---

## Evidence requirements

1. Pinning-point records and their evidence.
2. Fallback decisions by decision ID, with their record references and, for approvals, their review records and next review.
3. Check plans, results, supporting evidence, and applicability determinations as recorded under sections 5 and 6.
4. Target profile records and their applicable links as recorded under section 4.

---

## Limitations

Adopters validate the records and checks against their own systems and supplier arrangements.

---

## Maintenance

The Chief Information Security Officer reviews this standard annually and upon material cryptographic standard or operational change.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| NIST FIPS 203 (2024) | Module-Lattice-Based Key-Encapsulation Mechanism Standard | Parameter-set identifiers in target profiles |
| NIST FIPS 204 (2024) | Module-Lattice-Based Digital Signature Standard | Parameter-set identifiers in target profiles |
| NIST FIPS 205 (2024) | Stateless Hash-Based Digital Signature Standard | Scheme identifiers in target profiles |
| NIST SP 800-208 (2020) | Recommendation for Stateful Hash-Based Signature Schemes | Stateful hash-based scheme identifiers in target profiles |

---

**End of Document**
