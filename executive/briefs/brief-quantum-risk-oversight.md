# What the governing body should require for quantum-risk oversight

**Document Title:** What the governing body should require for quantum-risk oversight\
**Document Type:** Executive Narrative\
**Version:** 0.0.1\
**Date:** 2026-12-08\
**Owner:** Governance Library Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/roadmap-post-quantum-cryptography.md`](../../security/roadmap-post-quantum-cryptography.md), [`security/standard-crypto-agility.md`](../../security/standard-crypto-agility.md), [`risk/template-quantum-risk-assessment.md`](../../risk/template-quantum-risk-assessment.md)\
**Classification:** Public\
**Category:** Executive Narrative\
**Review Frequency:** Annual, and a 6-month advisory executive review\
**Repository Path:** [`executive/briefs/brief-quantum-risk-oversight.md`](brief-quantum-risk-oversight.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0\
**Narrative Type:** Executive Brief\
**Narrative Status:** Explanatory\
**Audience:** Governing body and accountable executive leadership (board, ELT, or senior management, as applicable)\
**Corpus Sources:** [`security/roadmap-post-quantum-cryptography.md`](../../security/roadmap-post-quantum-cryptography.md), [`security/standard-crypto-agility.md`](../../security/standard-crypto-agility.md), [`security/standard-cryptographic-inventory.md`](../../security/standard-cryptographic-inventory.md), [`risk/template-quantum-risk-assessment.md`](../../risk/template-quantum-risk-assessment.md)\
**External Sources:** None\
**Claim Classes Present:** citation\
**Last Reviewed:** 2026-12-08

---

> **Authority disclaimer.** This page is an executive narrative. It does not establish requirements; the linked corpus governs. It is provided to support understanding, discussion, and decision-making by the governing body and accountable executive leadership (board, ELT, or senior management, as applicable). It creates no obligation, control, or assurance by itself. Its publication approval is an editorial act only and confers no authority over any corpus document. Where it differs from a corpus document, the corpus document prevails.

> **DRAFT.** This is a draft for review; the first release version of this document is expected on 2026-12-09.

## Why this matters

Quantum computing poses a risk to the public-key cryptography that protects communications, signatures, and archives. For the threat and planning rule, see "The quantum threat" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).

## What the corpus establishes

- The [cryptographic inventory standard](../../security/standard-cryptographic-inventory.md) defines the inventory and discovery records.
- The [crypto-agility standard](../../security/standard-crypto-agility.md) describes pinning-point and target profile records, including public-profile readiness and cutover, and the evidence retained from checks.
- The [quantum risk assessment template](../../risk/template-quantum-risk-assessment.md) provides the worksheet and function mapping record. The worksheet records availability dependence alongside the planning comparison.

### Where to find the governing rules

- For discovery and parallel work, see "Phase 1: Discovery and inventory" and "Phased migration roadmap" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).
- For phase gates and external timelines, see "Phased migration roadmap" and "External timelines" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).
- For algorithm eligibility and hybrid schemes, see "Target PQC algorithms" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).
- For parameter sets and implementation safeguards, see "Parameter sets and NIST security categories" and "Implementation safeguards" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).
- For decision rights, reporting, and deviations, see "Governance and accountability" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).
- For negotiation and fallback, see "Crypto-agility" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md). For rotation tests, route reviews, and downgrade-resistance testing, see "Phase 3: Pilot and new systems" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).
- For stateful signing eligibility and conformance, see "Target PQC algorithms" and "Parameter sets and NIST security categories" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).
- For migration scope and the archived-data rule, see "Migration scope" and "Compensating controls for systems that cannot migrate in time" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).

## What this means for the organization

- Which discovery runs have been reconciled to the inventory, which environments did each run search or exclude, and which items remain on the not-inventoried list with reasons?
- Which phases are the functions of each high priority system mapped to by the quantum risk assessment, and what evidence supported the latest phase exit?
- What classical-only fallback decisions are on record, where are the approved exceptions linked, and what review is next for each approval?
- Which rotation tests or remediation route reviews and downgrade checks apply, and what do the recorded results show?
- Which archives have verified re-protection, which have a deferral pending or approved, which have neither, and what earlier capture risk is recorded?
- Which deviations from the parameter-set baseline are open, and under which exception records?

## Evidence to request

For each request, ask management to identify the source record and give the reason for evidence that is pending or inapplicable.

- The inventory's discovery run records with the environments searched and excluded, reconciliation evidence, unresolved discovery gaps, and not-inventoried list.
- Phase status records and supporting evidence, with any associated public PKI target profile records for readiness, cutover, and applicable exception endpoints. See "Phased migration roadmap" and "Phase 3: Pilot and new systems" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).
- Classical-only fallback decisions from the inventory by decision ID and outcome, with linked exception records, review records, and the next review date or trigger for approvals.
- Rotation or route-review results and downgrade results or applicability determinations, as applicable, from the function's inventory entry.
- Verified re-protection with its operation and restoration evidence, linked deferral requests awaiting a decision, linked approved deferrals that remain open, archives recorded with neither, and linked prior-capture comparisons from the quantum risk assessment worksheet, as applicable, from each archive's inventory entry.
- Target profile records with their baseline deviation exception links, from the crypto-agility standard's parameter-set baseline records.
- Open migration work, missing inputs, dependencies, cutover status, and linked open exceptions from the function mapping records. See "Governance and accountability" in the [post-quantum cryptography roadmap](../../security/roadmap-post-quantum-cryptography.md).

## Limitations

This page creates no compliance by itself. The adopting organization validates the applicability of the cited corpus sources against its own systems, suppliers, and obligations. Review the records and their governing sources together when interpreting reported progress.

**End of Document**
