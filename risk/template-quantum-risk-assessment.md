# Quantum Risk Assessment Template

**Document Title:** Quantum Risk Assessment Template\
**Document Type:** Template\
**Version:** 0.0.4\
**Date:** 2026-12-09\
**Owner:** Chief Risk Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`risk/procedure-risk-assessment-methodology.md`](procedure-risk-assessment-methodology.md), [`security/roadmap-post-quantum-cryptography.md`](../security/roadmap-post-quantum-cryptography.md), [`security/standard-cryptographic-inventory.md`](../security/standard-cryptographic-inventory.md), [`risk/procedure-risk-register.md`](procedure-risk-register.md), [`operations/standard-service-level-management.md`](../operations/standard-service-level-management.md)\
**Classification:** Public\
**Category:** Risk Management\
**Review Frequency:** Annual and upon material change to the cryptographic inventory or threat assessment\
**Repository Path:** [`risk/template-quantum-risk-assessment.md`](template-quantum-risk-assessment.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **DRAFT.** This is a draft for review; the first release of this document is expected in January 2027.

## Purpose

This template structures an assessment of risk from a cryptographically relevant quantum computer (CRQC) for a system, service, or dataset and a mapping record for each affected cryptographic function. For the planning rule, see the roadmap's [The quantum threat](../security/roadmap-post-quantum-cryptography.md#the-quantum-threat) section.

Use the [Cryptographic Inventory Standard](../security/standard-cryptographic-inventory.md) for worksheet inputs, the [Risk Assessment Methodology Procedure](procedure-risk-assessment-methodology.md) for the assessment file, and the [Risk Register Procedure](procedure-risk-register.md) for residual-risk records.

---

## Scope

Use one worksheet per system, service, or dataset assessed. Record scope determinations and discovery gaps. For migration scope, see the roadmap's [Migration scope](../security/roadmap-post-quantum-cryptography.md#migration-scope) section.

---

## Worksheet

### Section A: Assessment subject

| Field | Entry |
| --- | --- |
| System, service, or dataset name | |
| Accountable owner of the subject (role, or "Pending" if unconfirmed) | |
| Inventory record references | |
| Scope determinations and discovery-gap references | |
| Quantum-vulnerable algorithms in use | |
| Cryptographic functions affected (confidentiality; signatures, authentication, or integrity) | |
| Pinning points affecting the subject | |
| Applicable system references | |
| Applicable service catalogue references and their service classification tiers, or reason no service tier applies ([Service Level Management Standard, section 3.1](../operations/standard-service-level-management.md#31-service-catalogue-and-service-classification)) | |

### Section B: Time variables

Mark each input as a policy requirement, observed data, or an estimate. Where an input is not yet available, record "Unknown" and identify the missing evidence; Sections D and E carry that state into the affected comparison. Record the basis for entries marked not applicable.

| Field | Entry | Guidance |
| --- | --- | --- |
| Data confidentiality lifetime, per affected function | | From that function's inventory or dataset record |
| Integrity and authenticity protection period, per affected function | | From that function's inventory record |
| Migration time, per affected function | | Record the estimate and its basis, including suppliers, dependencies, pinning points, and testing |
| Estimated time until a CRQC | | Record the organization's planning estimate, its basis, and date |

### Section C: Exposure

| Field | Entry | Guidance |
| --- | --- | --- |
| Exposure of protected data in transit or at rest to capture | | Where ciphertext or key material could be captured, including on networks, in storage, or on removable media |
| Data sensitivity classification | | Per the organization's data classification model |
| External parameter mandate, deadline, or target | | Record the source, date, force, and adoption reference as applicable |

For external timeline force, adoption, and sequencing, see the roadmap's [External timelines](../security/roadmap-post-quantum-cryptography.md#external-timelines) section. For external parameter mandates, see the roadmap's [Parameter sets and NIST security categories](../security/roadmap-post-quantum-cryptography.md#parameter-sets-and-nist-security-categories) section.

### Section D: Comparison and finding

For confidentiality timing and the comparison, see the roadmap's [The quantum threat](../security/roadmap-post-quantum-cryptography.md#the-quantum-threat) section.
For each affected confidentiality function, use Sections B and C to record the exposure period in the planning input below. Use a separate Section D entry for prior capture where the roadmap's [Compensating controls for systems that cannot migrate in time](../security/roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) section calls for a separate assessment. Give each Section D comparison a stable comparison reference that identifies its function and, where applicable, its archive or exposure case. Inventory entries link to a comparison by that reference.

In Sections D and E, mark unknown inputs or unknown availability dependence "Unknown" and identify the missing evidence. If missing inputs prevent a comparison, record "Pending" for the result. Use "Not applicable" with the reason for fields that do not apply.

Record the basis and date of each input so the comparison can be rerun.

| Field | Entry |
| --- | --- |
| Comparison reference, function, and archive or exposure case | |
| Confidentiality planning input used, per comparison (exposure duration, start and end dates or estimates, and assessment date) | |
| Migration time used, per comparison | |
| Estimated time until a CRQC | |
| Planning comparison result, per comparison | |
| Basis of each input (policy requirement, observed, or estimated) and its date | |

### Section E: Signature, authenticity, integrity, and availability

For signature, authenticity, and integrity timing and the comparison, see the roadmap's [The quantum threat](../security/roadmap-post-quantum-cryptography.md#the-quantum-threat) section.

| Field | Entry | Guidance |
| --- | --- | --- |
| Signature, authentication, or integrity functions at risk | | From Section A; record "Not applicable" with the reason where confidentiality is the only affected function |
| Protection period and migration time used, per function | | Record both inputs used in the comparison |
| Estimated time until a CRQC | | From Section B |
| Planning comparison result, per function | | Record with the basis and date of each input |
| Coordination scope | | The parties (verifiers, relying systems, suppliers) that the migration of this function needs to coordinate |
| Availability dependence | | For each function in Section A, confidentiality functions included, whether its loss, forced change, or late migration would interrupt the availability of the assessment subject or of services relying on the function |

---

## Prioritization output

Record each function's mapping and link its risk-assessment decision. For phase allocation, dependencies, and parallel work, see the roadmap's [Phased migration roadmap](../security/roadmap-post-quantum-cryptography.md#phased-migration-roadmap) section.

For migration start and compensating-control priority, see the roadmap's [Phased migration roadmap](../security/roadmap-post-quantum-cryptography.md#phased-migration-roadmap), [The quantum threat](../security/roadmap-post-quantum-cryptography.md#the-quantum-threat), and [Compensating controls for systems that cannot migrate in time](../security/roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) sections.

Use these fields in each function's mapping record. Mark applicable fields or links "Pending" while awaiting evidence and "Not applicable" with the reason if they do not apply.

1. **Allocated phases.** Record the phase allocations and their basis. For each applicable service, record its tier and the affected deployments or dependencies, and link its catalogue entry. Record why no service tier applies where relevant. Link any applicable external timeline and adoption records.
2. **Current work.** Record current work, missing inputs, and work dependencies against each relevant phase. For scheme definition, see the roadmap's [Phase 2: Standards and architecture](../security/roadmap-post-quantum-cryptography.md#phase-2-standards-and-architecture) section.
3. **Cutover status and open exceptions.** Record status and link any exception record for its approved scope and end date. For a public profile, link its target profile record for readiness, cutover, and the status of any applicable exception endpoints. For public-profile and Phase 6 exceptions, see the roadmap's [Phase 3: Pilot and new systems](../security/roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) and [Phase 6: PQC transition decision and cutover](../security/roadmap-post-quantum-cryptography.md#phase-6-pqc-transition-decision-and-cutover) sections.
4. **Completion evidence.** Link the function's cutover records from its inventory entry. For completion, see the roadmap's [Phase 6: PQC transition decision and cutover](../security/roadmap-post-quantum-cryptography.md#phase-6-pqc-transition-decision-and-cutover) section.
5. **Priority and work decision.** Record the priority, start or escalation decision, and rationale. Link the risk-assessment decision and supporting worksheet findings.

---

## Operating expectations

1. A completed worksheet is evidence; it must be retained with the risk assessment records.
2. For keeping time estimates under review in compensating-control cases, see the roadmap's [Compensating controls for systems that cannot migrate in time](../security/roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) section. For risk-assessment review, see [Monitoring and review](procedure-risk-assessment-methodology.md#8-monitoring-and-review) in the Risk Assessment Methodology Procedure.

---

## Limitations

Adopters calibrate the worksheet to their risk methodology, classification model, and planning estimates.

---

**End of Document**
