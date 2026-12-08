# Cryptographic Inventory Standard

**Document Title:** Cryptographic Inventory Standard\
**Document Type:** Standard\
**Version:** 0.0.2\
**Date:** 2026-12-08\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Security Officer\
**Related Documents:** [`security/standard-crypto-agility.md`](standard-crypto-agility.md), [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md), [`security/framework-cryptographic-key-lifecycle.md`](framework-cryptographic-key-lifecycle.md), [`security/policy-encryption-and-key-management.md`](policy-encryption-and-key-management.md), [`supply-chain/register-sbom.md`](../supply-chain/register-sbom.md), [`operations/register-asset-inventory.md`](../operations/register-asset-inventory.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material cryptographic standard or operational change\
**Repository Path:** [`security/standard-cryptographic-inventory.md`](standard-cryptographic-inventory.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **DRAFT.** This is a draft for review; the first release version of this document is expected on 2026-12-09.

## Purpose

This standard defines the cryptographic inventory records used by the [Crypto-Agility Standard](standard-crypto-agility.md).

For inventory format, custody, and persistent-key linkage, see the roadmap's [Phase 1: Discovery and inventory](roadmap-post-quantum-cryptography.md#phase-1-discovery-and-inventory) section. For crypto-agility inventory coverage and placement, see the roadmap's [Crypto-agility](roadmap-post-quantum-cryptography.md#crypto-agility) section.

---

## Scope

Use the inventory to document cryptography in applications, infrastructure, network services, endpoints, operational technology, firmware, hardware modules, cloud services, and supplier services. Use the [Cryptographic Key Lifecycle Management Framework](framework-cryptographic-key-lifecycle.md) for per-key records and the [Asset Inventory Register](../operations/register-asset-inventory.md) for general asset records.

---

## Inventory record requirements

1. Each inventory record must hold:
   1. the algorithm;
   2. the parameter set;
   3. the key length;
   4. the protocol and protocol version in which the algorithm is used;
   5. the cryptographic library and its version;
   6. the location (system, service, component, or device);
   7. the owner;
   8. the confidentiality lifetime and the integrity or authenticity protection period, as applicable, with their assessment basis;
   9. the quantum vulnerability of the algorithm (quantum-vulnerable or not, with the assessment basis);
   10. the Asset Inventory Register reference, applicable Key Lifecycle Register references, and any supplemental software bill of materials (SBOM) reference;
   11. hardware cryptographic module dependencies and vendor and platform PQC readiness assessments or references to their evidence.
2. Link any associated pinning-point records described in the [Crypto-Agility Standard](standard-crypto-agility.md#2-inventory-of-pinning-points).
3. Store cryptographic library versions in the inventory's library field.
4. Inventory records must use role-based owners and must not identify named individuals.
5. For an item mapped to a cryptographic function, record "Not applicable" with the reason for an inapplicable field. For an applicable field whose value is unknown, record "Unknown" with the discovery gap.
6. For cryptographic bill of materials (CBOM) and key cross-references, use the [asset record's CBOM Attachment Reference](../operations/register-asset-inventory.md#asset-record-schema), the [key record's CBOM Entry Reference](framework-cryptographic-key-lifecycle.md#3-key-lifecycle-register-klr), and the Key Lifecycle Register Key ID in the inventory entry. The key record reference identifies both the CBOM document and the entry within it.
7. Keep or link execution records by inventory entry and cryptographic function. Include target profiles, negotiation evidence, remediation routes and evidence, fallback decisions, pilot results and applicability determinations, change and rollback records, configuration and test evidence, rotation and downgrade evidence, compensating-control implementation evidence, and cutover records as applicable.
8. Keep the following fields in the archive's inventory entry. Mark each applicable entry "Pending" while awaiting evidence and use item 5 for inapplicable or unknown values. For verification, deferrals, and prior capture, see the roadmap's [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) section.
   1. **Verified re-protection.** File verified re-protection with its operation and restoration evidence when re-protection and readability are verified.
   2. **Deferral.** While a deferral request awaits a decision, link the exception request and record its decision state. Once the deferral is approved, link the approved exception. In both cases, record the planned end and outstanding work. For deferral approval, see the roadmap's [Governance and accountability](roadmap-post-quantum-cryptography.md#governance-and-accountability) section.
   3. **Neither recorded.** Where neither verified re-protection nor a deferral is recorded, record "None" with the reason.
   4. **Prior capture.** When applicable under the roadmap, link the prior-capture comparison in the [Quantum Risk Assessment Template](../risk/template-quantum-risk-assessment.md#section-d-comparison-and-finding) worksheet by its comparison reference, and link its risk register reference.

---

## Formats

1. For inventory format, custody, and persistent-key linkage, see the roadmap's [Phase 1: Discovery and inventory](roadmap-post-quantum-cryptography.md#phase-1-discovery-and-inventory) section.
2. Restrict access to inventory records and preserve their fields when exporting audit evidence.

---

## Discovery methods

1. Populate and refresh the inventory using discovery methods suited to the environment, such as:
   1. network and protocol observation (negotiated protocol versions and algorithm selections);
   2. certificate and key store enumeration;
   3. source-code and dependency scanning for cryptographic library use and hardcoded algorithm selections;
   4. configuration and infrastructure-as-code review;
   5. firmware and hardware module documentation review;
   6. supplier attestations and bills of materials for services the organization does not operate.
2. Discovery output must be reconciled to inventory records with an owner for every record.
3. For items discovery cannot parse or classify, use the "not inventoried" list to record the location, failure stage and reason, evidence, owner, and follow-up. Mark the function unresolved if discovery cannot map it. Review the entry at each refresh and either link the resolved inventory record or reconfirm the gap.
4. Link discovery gaps to each identified affected function. For discovery and parallel phase work, see the roadmap's [Phase 1: Discovery and inventory](roadmap-post-quantum-cryptography.md#phase-1-discovery-and-inventory) and [Phased migration roadmap](roadmap-post-quantum-cryptography.md#phased-migration-roadmap) sections.
5. Keep a record of each discovery run: its date, method, the environments and systems searched, any exclusions or failures with their reasons, and a link to its reconciliation evidence. Record an environment that no run has searched as a discovery gap under item 4.

---

## Keeping the inventory current

1. Record refreshes and update the inventory for new systems, cryptographic library upgrades, protocol changes, algorithm deprecations, and supplier changes.
2. Record each change's inventory impact in the change record.
3. The inventory and its refresh evidence must be retained and must be available to internal audit.

---

## Evidence requirements

1. The inventory itself, with the fields of this standard populated, and the links from its persistent keys to the Key Lifecycle Register.
2. Discovery run records with the environments searched and excluded, reconciliation evidence, and the inventory's hardware dependency and readiness records, including linked evidence, reasons for inapplicable fields, and discovery gaps as applicable.
3. The "not inventoried" list with locations and reasons.
4. Refresh records.

---

## Limitations

Discovery results depend on the systems and supplier evidence available to the adopter.

---

## Maintenance

The Chief Information Security Officer owns this standard and reviews it annually and upon material cryptographic standard or operational change.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| CycloneDX | 1.7 (ECMA-424), Cryptography Bill of Materials (CBOM) | For format selection, see the roadmap's [Phase 1: Discovery and inventory](roadmap-post-quantum-cryptography.md#phase-1-discovery-and-inventory) section. |
| NIST FIPS 203 (2024) | Module-Lattice-Based Key-Encapsulation Mechanism Standard | Algorithm and parameter-set identification for ML-KEM records |
| NIST FIPS 204 (2024) | Module-Lattice-Based Digital Signature Standard | Algorithm and parameter-set identification for ML-DSA records |
| NIST FIPS 205 (2024) | Stateless Hash-Based Digital Signature Standard | Algorithm and parameter-set identification for SLH-DSA records |
| NIST SP 800-208 (2020) | Recommendation for Stateful Hash-Based Signature Schemes | Algorithm and parameter-set identification for LMS, HSS, XMSS, and XMSS^MT records |

---

**End of Document**
