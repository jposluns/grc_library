# Post-Quantum Cryptography Migration Procedure

**Document Title:** Post-Quantum Cryptography Migration Procedure\
**Document Type:** Procedure\
**Version:** 0.0.5\
**Date:** 2026-12-09\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Security Officer\
**Related Documents:** [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md), [`security/standard-crypto-agility.md`](standard-crypto-agility.md), [`security/standard-cryptographic-inventory.md`](standard-cryptographic-inventory.md), [`security/procedure-cryptographic-key-operations.md`](procedure-cryptographic-key-operations.md), [`security/procedure-key-escrow-and-recovery.md`](procedure-key-escrow-and-recovery.md), [`security/register-approved-key-agreement-protocols.md`](register-approved-key-agreement-protocols.md), [`operations/procedure-change-management-and-configuration-control.md`](../operations/procedure-change-management-and-configuration-control.md), [`operations/standard-certificate-authority-management.md`](../operations/standard-certificate-authority-management.md), [`governance/policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md), [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`risk/template-quantum-risk-assessment.md`](../risk/template-quantum-risk-assessment.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material cryptographic standard or operational change\
**Repository Path:** [`security/procedure-pqc-migration.md`](procedure-pqc-migration.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **DRAFT.** This is a draft for review; the first release of this document is expected in January 2027.

## Purpose

This procedure provides migration runbooks for transport protocols (TLS, SSH, and VPN), public key infrastructure (PKI), signing, [archive re-protection](#5-runbook-archive-re-protection), and [standalone key management and SSH authentication](#6-runbook-standalone-key-management-and-ssh-authentication). It identifies the teams that execute the runbooks and the records they produce.

For external deadlines and sequencing, see the roadmap's [External timelines](roadmap-post-quantum-cryptography.md#external-timelines) section.

---

## Scope

For migration scope and pilot and new-system coverage, see the roadmap's [Migration scope](roadmap-post-quantum-cryptography.md#migration-scope) and [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) sections. Use the [Quantum Risk Assessment Template](../risk/template-quantum-risk-assessment.md) to document prioritization decisions.

---

## Roles and responsibilities

| Role | Responsibility |
| --- | --- |
| Chief Information Officer (CIO) | Coordinates technology delivery |
| Security Architecture | Drafts target configurations, reviews runbook designs, and maintains phase status and milestone evidence records |
| Procurement | Supplies dated procurement coverage evidence to Security Architecture by cryptographic function |
| IT Operations | Executes transport, PKI, archive, and standalone key management and SSH authentication runbooks and maintains rollback readiness |
| Application and System Owners | Execute migration for their systems, including the signing runbook, and keep inventory records current |

For roadmap approvals and deviations, see the roadmap's [Governance and accountability](roadmap-post-quantum-cryptography.md#governance-and-accountability) section. Link the exception register entry for a deviation from this procedure's own steps in the affected phase status or runbook execution record. For exception intake, see [Exception request and registration](../governance/policy-exception-and-risk-acceptance-management.md#41-exception-request-and-registration) in the Exception and Risk Acceptance Management Policy.

For runbook changes within the scope of the [Change Management and Configuration Control Procedure](../operations/procedure-change-management-and-configuration-control.md#scope), follow that procedure. Before planned implementation, link the change request and any applicable rollback plan in the affected inventory execution record. After emergency implementation, link the retrospective change record and any applicable rollback plan or evidence when available.

---

## 1. Migration work by phase

For phase sequencing, dependencies, and closure, see the roadmap's [Phased migration roadmap](roadmap-post-quantum-cryptography.md#phased-migration-roadmap) section.

For compensating controls, see the roadmap's [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) section. Hand the recorded measure to the team implementing it and log the affected system or dataset, owner, exception reference, and implementation evidence in its inventory record.

### 1.1 Phase 1: Discovery and inventory

- For Phase 1 discovery and exit, see the roadmap's [Phase 1: Discovery and inventory](roadmap-post-quantum-cryptography.md#phase-1-discovery-and-inventory) section.
- Populate the inventory using the [Cryptographic Inventory Standard](standard-cryptographic-inventory.md), including discovery run records and the "not inventoried" list.
- Classify and prioritize the inventoried systems using the [Quantum Risk Assessment Template](../risk/template-quantum-risk-assessment.md) and record the resulting priorities before Phase 1 closure. For the classification and prioritization that Phase 1 requires, see the roadmap's [Phase 1: Discovery and inventory](roadmap-post-quantum-cryptography.md#phase-1-discovery-and-inventory) section.
- Record discovery gaps, owners, and resolution plans in the inventory by work item and, where known, affected function. Record the programme's Phase 1 closure status in Security Architecture's phase status record.

### 1.2 Phase 2: Standards and architecture

- For Phase 2 entry and exit, see the roadmap's [Phased migration roadmap](roadmap-post-quantum-cryptography.md#phased-migration-roadmap) and [Phase 2: Standards and architecture](roadmap-post-quantum-cryptography.md#phase-2-standards-and-architecture) sections.
- Security Architecture drafts target profiles using the [Crypto-Agility Standard](standard-crypto-agility.md). Record candidate carrying protocols with the profile and link any corresponding entry in the [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md).
- Security Architecture records profile decisions and links the dated procurement coverage evidence in the target profile record by cryptographic function. Use the PKI runbook to produce and file private profile evidence. For private PKI test applicability, see the roadmap's [Phase 2: Standards and architecture](roadmap-post-quantum-cryptography.md#phase-2-standards-and-architecture) section.

### 1.3 Phase 3: Pilot and new systems

- For Phase 3 entry, scope, pilot testing gates, and exit, see the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section.
- Record the target profile and the crypto-agility check result using the [Crypto-Agility Standard](standard-crypto-agility.md).
- In the function's pilot inventory record, identify the tested profile and file each test's result and evidence link or its applicability determination and rationale. Link those records from Security Architecture's phase status record.

### 1.4 Phase 4: Production migration: high priority systems

- For Phase 4 entry, scope, and exit, see the roadmap's [Phased migration roadmap](roadmap-post-quantum-cryptography.md#phased-migration-roadmap) and [Phase 4: Production migration: high priority systems](roadmap-post-quantum-cryptography.md#phase-4-production-migration-high-priority-systems) sections.
- Apply the priorities recorded in Phase 1 using the [Quantum Risk Assessment Template](../risk/template-quantum-risk-assessment.md) and use the applicable runbook. For Phase 4 backup key protection, see the roadmap's [Phase 4: Production migration: high priority systems](roadmap-post-quantum-cryptography.md#phase-4-production-migration-high-priority-systems) and [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) sections.

### 1.5 Phase 5: Full production migration

- For Phase 5 entry, scope, and exit, see the roadmap's [Phased migration roadmap](roadmap-post-quantum-cryptography.md#phased-migration-roadmap) and [Phase 5: Full production migration](roadmap-post-quantum-cryptography.md#phase-5-full-production-migration) sections.
- Use the applicable runbook to record production work. For the archived-data rule, see the roadmap's [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) section.

### 1.6 Phase 6: PQC transition decision and cutover

- For Phase 6 cutover and exit, see the roadmap's [Phase 6: PQC transition decision and cutover](roadmap-post-quantum-cryptography.md#phase-6-pqc-transition-decision-and-cutover) section.
- Record the cutover and log legacy read-only operations in the function's inventory record. For legacy read-only operations and Phase 6 exceptions, see the roadmap's [Phase 6: PQC transition decision and cutover](roadmap-post-quantum-cryptography.md#phase-6-pqc-transition-decision-and-cutover) section.

---

## 2. Runbook: TLS, SSH, and VPN

1. List the TLS, SSH, and VPN endpoints, negotiated key-exchange options, and library versions from the inventory.
2. Plan rollout order by protocol and topology using counterpart readiness, interoperability, and rollback evidence. Record the carrying protocol in the endpoint's inventory record and link any corresponding entry in the [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md). For hybrid key-establishment combiners, see the roadmap's [Target PQC algorithms](roadmap-post-quantum-cryptography.md#target-pqc-algorithms) section.
3. Capture baseline negotiation evidence in the endpoint's inventory record. File negotiation remediation evidence using the [Crypto-Agility Standard](standard-crypto-agility.md#3-negotiation-and-fallback).
4. For fallback, see the roadmap's [Crypto-agility](roadmap-post-quantum-cryptography.md#crypto-agility) section. File each fallback decision under its decision ID using the [Crypto-Agility Standard](standard-crypto-agility.md#3-negotiation-and-fallback).
5. Install the library and appliance versions for the pilot endpoints and apply the target profile to each peer under the team's control. Check the negotiated result against the target profile.
6. For pilot testing gates and applicability, see the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section. File pilot test evidence and applicability determinations in the pilot inventory records. Use the [Crypto-Agility Standard](standard-crypto-agility.md#6-downgrade-testing) to record downgrade testing evidence.
7. Move an endpoint to production only after the pilot testing gates for its cryptographic function have passed under the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section, with the step 6 evidence or determinations filed. For production phase allocation, see the roadmap's [Phase 4: Production migration: high priority systems](roadmap-post-quantum-cryptography.md#phase-4-production-migration-high-priority-systems) and [Phase 5: Full production migration](roadmap-post-quantum-cryptography.md#phase-5-full-production-migration) sections. Then follow the planned production rollout order to install the versions and apply each endpoint's target profile to the peers under the team's control.
8. Check the negotiated result against the target profile and record the post-change evidence in the endpoint's inventory record.

## 3. Runbook: PKI

1. Plan the certificate hierarchy transition with Security Architecture, including root, intermediate, and issuing authorities and the certificate profiles each issues.
2. For private PKI architecture, root parameters, and test applicability, see the roadmap's [Phase 2: Standards and architecture](roadmap-post-quantum-cryptography.md#phase-2-standards-and-architecture) and [Implementation safeguards](roadmap-post-quantum-cryptography.md#implementation-safeguards) sections. Configure the planned private hierarchy. For test work, issue the test certificate in the test environment and have a relying party validate it. Link issuer and hierarchy readiness, the test certificate, and validation evidence in the private PKI target profile record.
3. For certificate issuance and the public-profile exception, see the roadmap's [Migration scope](roadmap-post-quantum-cryptography.md#migration-scope) and [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) sections:
   1. File public readiness findings and evidence in the public PKI target profile record. Validate the certificate chain and revocation in a production-equivalent environment and file the results in the corresponding PKI target profile record.
   2. Do not take a publicly trusted profile to step 4 until the readiness evidence that the Phase 3 issuance gate requires is recorded as met for that profile. For this gate and for what governs the profile's classical certificates while the gate is unmet, see the roadmap's [Migration scope](roadmap-post-quantum-cryptography.md#migration-scope) and [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) sections.
4. Move PKI issuance cutover and re-enrolment to production only after the issuance gate is met and the pilot testing gates for its cryptographic function have passed under the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section:
   1. Confirm that the step 2, step 3, and pilot inventory evidence or determinations are filed. For private hierarchies, update relying parties' trust stores using [Trust distribution](../operations/standard-certificate-authority-management.md#9-trust-distribution) before re-enrolment.
   2. Coordinate issuance cutover with the issuer and affected relying parties and re-enrol relying systems. In the PKI target profile record, link the issuance change and rollback evidence and any private trust distribution record.
5. For PKI cutover and retirement, see the roadmap's [Migration scope](roadmap-post-quantum-cryptography.md#migration-scope) and [Phase 4: Production migration: high priority systems](roadmap-post-quantum-cryptography.md#phase-4-production-migration-high-priority-systems) and [Phase 5: Full production migration](roadmap-post-quantum-cryptography.md#phase-5-full-production-migration) and [Phase 6: PQC transition decision and cutover](roadmap-post-quantum-cryptography.md#phase-6-pqc-transition-decision-and-cutover) sections. Link the separate key disposal evidence from the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md) in the PKI target profile record.

## 4. Runbook: signing

1. Record the selected signing scheme and profile evidence by cryptographic function. For signature scheme selection, hybrid signatures, and Australian Government Information Security Manual applicability, see the roadmap's [Target PQC algorithms](roadmap-post-quantum-cryptography.md#target-pqc-algorithms) and [Parameter sets and NIST security categories](roadmap-post-quantum-cryptography.md#parameter-sets-and-nist-security-categories) sections.
2. For stateful signature eligibility and NIST SP 800-208 (2020) conformance, see the roadmap's [Target PQC algorithms](roadmap-post-quantum-cryptography.md#target-pqc-algorithms) and [Parameter sets and NIST security categories](roadmap-post-quantum-cryptography.md#parameter-sets-and-nist-security-categories) sections.
3. For stateful-signature module, state handling, and conformance requirements, see the roadmap's [Parameter sets and NIST security categories](roadmap-post-quantum-cryptography.md#parameter-sets-and-nist-security-categories) section. In the ceremony record:
   1. Document whether the module uses a parent key to sign a subordinate tree root and, where applicable, attach evidence showing how it generates and reuses the subordinate-root signature (NIST SP 800-208 (2020), footnote 9).
   2. Record the resilience design using [Section 9](procedure-key-escrow-and-recovery.md#section-9-post-quantum-considerations) of the Key Escrow and Recovery Procedure, including any re-keying and re-issuance used in recovery.
   3. Record the module identity and validation level, parameter set, witness roles, and state-handling evidence. Identify the control each piece of evidence supports.
4. For signing pilot eligibility and test environment, see the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section. For production phase allocation, see the roadmap's [Phase 4: Production migration: high priority systems](roadmap-post-quantum-cryptography.md#phase-4-production-migration-high-priority-systems) and [Phase 5: Full production migration](roadmap-post-quantum-cryptography.md#phase-5-full-production-migration) sections. For pilot work, configure the signer and exercise signing and verification in the environment identified for the pilot test. File the environment identity, results, and evidence link in the function's pilot inventory record.
5. Move signing to production only after the pilot testing gates for its cryptographic function have passed under the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section, with the step 4 and pilot inventory evidence or determinations filed. Check verifier capability before cutover. Update verifiers and cut over the signer to the target profile, then verify a signature. Record the cutover date, target profile, verifier results, and key activation and change references in the function's inventory record.

## 5. Runbook: archive re-protection

1. List the archives, backups, and stored datasets identified for runbook work and record their inventory references and confidentiality lifetimes.
2. For archive coverage, timing, and operation selection, see the roadmap's [Migration scope](roadmap-post-quantum-cryptography.md#migration-scope) and [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) sections. Record the disposition and the data-encryption-key exposure assessment or its reference. For a selected operation, record the target profile.
3. Record the original and its key dependencies in the archive's inventory record. If the recorded disposition is deferral, send the archive to the exception process under the roadmap's [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) and [Governance and accountability](roadmap-post-quantum-cryptography.md#governance-and-accountability) sections, then go to step 6. Check the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md) and [Data Retention Schedule Register](../governance/register-data-retention-schedule.md). Use a separately controlled copy to re-protect data under a hold or treated as evidence in an investigation.
4. Move an archive operation that uses a PQC target profile to production only after the pilot testing gates for its cryptographic function have passed under the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section. Confirm that the pilot evidence or determinations are filed in the function's pilot inventory record. Perform the recorded operation on the identified archive or controlled copy. Test restoration and record the operation, affected copies, source and destination key references, and restoration result for each copy tested in the archive's inventory record.
5. Check whether the step 4 records confirm archive readability after re-protection:
   1. Continue to key referral only when the step 4 records confirm that the archive can still be read after re-protection under the roadmap's [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) section.
   2. If restoration failed or is missing so that readability after re-protection is not confirmed, do not refer keys for retirement or destruction. On each failed or missing restoration, IT Operations must determine whether to send the archive to the exception process under sub-item 2 below. Record the failed or missing restoration and that determination in the archive's inventory record. Then take one of these routes:
      1. Return to step 4 to complete re-protection and its restoration test, unless sub-item 2 applies.
      2. Send the archive to the exception process only where it cannot be re-protected, with readability confirmed, before the classical keys that protect it are retired. Record that archive as a deferral, follow the roadmap's [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) and [Governance and accountability](roadmap-post-quantum-cryptography.md#governance-and-accountability) sections for the exception, and go to step 6.
   3. For archived-data key retirement and destruction once readability is confirmed, see the roadmap's [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) section. Refer old keys and any retained original's key dependencies to the Key Custodian using [Key destruction](procedure-cryptographic-key-operations.md#7-key-destruction) for the hold and investigation check and any destruction.
   4. Record each key's role, dependencies, removal from new use, retention, and destruction separately in its Key Lifecycle Register entry and link any hold or release evidence there. Link that entry from the archive's inventory record.
6. Record the archive's status in the archive fields of the [Cryptographic Inventory Standard](standard-cryptographic-inventory.md#inventory-record-requirements), item 8:
   1. Record verified re-protection by copy, or record "None" with the reason where neither verified re-protection nor a deferral is recorded. For a deferral, record the exception request and its decision state while pending, the approved exception once granted, the planned end, and outstanding work.
   2. Link the prior-capture comparison in the [Quantum Risk Assessment Template](../risk/template-quantum-risk-assessment.md#section-d-comparison-and-finding) worksheet by its comparison reference, and link its risk register reference. For archive deferral and prior-capture assessment, see the roadmap's [Compensating controls for systems that cannot migrate in time](roadmap-post-quantum-cryptography.md#compensating-controls-for-systems-that-cannot-migrate-in-time) section. For deferral approval, see the roadmap's [Governance and accountability](roadmap-post-quantum-cryptography.md#governance-and-accountability) section.

---

## 6. Runbook: standalone key management and SSH authentication

1. Move standalone key establishment or key wrapping to production only after the pilot testing gates for its cryptographic function have passed under the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section. Confirm that the pilot evidence or determinations are filed in the function's pilot inventory record. Apply the target profile using the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md) for key lifecycle operations. Exercise the configured function and check the result against the target profile. Record the configuration change and test result in the function's inventory record.
2. Move SSH host and user authentication to production only after the pilot testing gates for its cryptographic function have passed under the roadmap's [Phase 3: Pilot and new systems](roadmap-post-quantum-cryptography.md#phase-3-pilot-and-new-systems) section. Confirm that the pilot evidence or determinations are filed in the function's pilot inventory record. Update the authentication configuration for the target profile and test the affected hosts and clients. Record the authentication change and test results in the function's inventory record.

---

## Evidence requirements

1. Security Architecture's phase status records with links to the function records, evidence, and milestone decisions, including the associated public PKI target profile records.
2. Runbook execution records, including negotiation evidence, chain validation, ceremony records, the archive re-protection operation performed, the restoration test result, and inventory references for standalone key management and SSH authentication execution records.
3. References to records in the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) process.

---

## Limitations

Adopters validate these runbook steps against their operating environments.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| NIST FIPS 203 (2024) | Module-Lattice-Based Key-Encapsulation Mechanism Standard | Key-establishment profile identifiers in endpoint records |
| NIST FIPS 204 (2024) | Module-Lattice-Based Digital Signature Standard | Scheme identifiers in signing records |
| NIST FIPS 205 (2024) | Stateless Hash-Based Digital Signature Standard | Scheme identifiers in signing records |
| NIST SP 800-208 (2020) | Recommendation for Stateful Hash-Based Signature Schemes | Module and state-handling evidence in signing ceremony records |

---

**End of Document**
