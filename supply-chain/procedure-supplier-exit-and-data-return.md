# Supplier Exit and Data Return Procedure

**Document Title:** Supplier Exit and Data Return Procedure\
**Document Type:** Procedure\
**Version:** 1.3.0\
**Date:** 2026-12-31\
**Owner:** Supplier Risk Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`supply-chain/README.md`](README.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](framework-supplier-and-cloud-governance.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../risk/standard-third-party-and-supply-chain-risk.md), [`supply-chain/standard-supplier-security-and-privacy-assurance.md`](standard-supplier-security-and-privacy-assurance.md), [`supply-chain/standard-cloud-exit-and-data-portability.md`](standard-cloud-exit-and-data-portability.md), [`supply-chain/register-supplier-risk-template.md`](register-supplier-risk-template.md), [`supply-chain/register-subprocessor-template.md`](register-subprocessor-template.md), [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`compliance/procedure-capa.md`](../compliance/procedure-capa.md), [`security/procedure-access-control.md`](../security/procedure-access-control.md), [`governance/standard-semantic-continuity-in-migration-and-retirement.md`](../governance/standard-semantic-continuity-in-migration-and-retirement.md)\
**Classification:** Public\
**Category:** Supply Chain Governance: Exit Management\
**Review Frequency:** Annual and upon significant change to supplier landscape or regulatory requirements\
**Repository Path:** [`supply-chain/procedure-supplier-exit-and-data-return.md`](procedure-supplier-exit-and-data-return.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This procedure defines the steps for managing the termination of a supplier relationship, ensuring that access is revoked, data is returned or securely deleted, contractual obligations are confirmed as fulfilled, and the transition to an alternative supplier or in-house capability is conducted without operational disruption or residual data risk.

---

## Exit triggers

| Trigger Type | Examples |
|---|---|
| **Planned exit** | Contract expiry; strategic decision to change supplier; in-sourcing decision |
| **Performance-driven exit** | Repeated SLA failures; uncorrected security gaps; persistent contractual breaches |
| **Risk-driven exit** | Critical unresolvable security or privacy gap; supplier insolvency or acquisition; loss of trade compliance certification |
| **Regulatory exit** | Supplier placed on sanctions list; regulatory direction to cease relationship |
| **Mutual termination** | Supplier withdraws from market; exits a product line or service area |

---

## Roles and responsibilities

| Role | Responsibility |
|---|---|
| **Contract Owner** | Decision authority for initiating and approving the exit |
| **Supplier Risk Manager** | Leads and coordinates the exit process |
| **IT Operations** | Revokes system access; confirms access removal |
| **Data Protection Officer** | Oversees data return and deletion; confirms personal data obligations met |
| **Legal / Procurement** | Manages contractual notice and termination; confirms obligations fulfilled |
| **Trade Compliance Manager** | Assesses impact of exit on trade compliance programme obligations |
| **Resilience Manager** | Coordinates transition planning to avoid continuity gaps |

---

## Exit planning

### Step 1: Exit decision and notification

| Action | Responsible | Timeframe |
|---|---|---|
| 1.1 Document the exit decision and reason | Contract Owner | Before initiating notice |
| 1.2 Review contract for termination notice period and obligations | Legal | Immediately |
| 1.3 Assess whether the exit triggers any trade compliance programme reporting obligations (e.g., change of approved service providers under CTPAT; for AEO-S, section 12.4 of the HMRC Customs Technical Handbook (AEO) says businesses must notify HMRC of all changes that may affect their AEO status, its list including changes to accounting or computer systems and additions or deletions of locations or branches involved in the international supply chain, so assess whether the exit is such a change and, if it is, notify the AEO Central Site as soon as the change is known or, at the latest, within 14 calendar days of the change, using form C122) | Trade Compliance Manager | Within 3 business days |
| 1.4 Issue formal written notice of termination to the supplier as per contract terms | Legal | Per contract notice period |
| 1.5 Notify internal stakeholders: IT, Finance, Operations, DPO, HR where relevant | Contract Owner / Supplier Risk Manager | Within 3 business days of decision |
| 1.6 Initiate contingency planning: identify alternate supplier or transition path | Resilience Manager / Operations | Immediately for Tier 1 |

### Step 2: Transition planning

| Action | Responsible | Timeframe |
|---|---|---|
| 2.1 Identify all services, integrations, and data assets in scope of the relationship | IT Operations / Supplier Risk Manager | Within 5 business days |
| 2.2 Document data held by the supplier: data types, volumes, formats, storage locations | DPO / IT Operations | Within 5 business days |
| 2.3 Confirm data portability requirements: format and timeline for data return | DPO / Legal | Early in exit planning |
| 2.4 Identify transition dependencies: downstream systems, processes, or trade lanes affected | Operations / IT Operations | Within 5 business days |
| 2.5 Develop transition runbook: step-by-step plan for cutover to new supplier or in-house | IT Operations / Operations | Before transition date |
| 2.6 Schedule data return or export window with the supplier | Supplier Risk Manager | Before transition date |
| 2.7 For cloud or SaaS suppliers: apply [`supply-chain/standard-cloud-exit-and-data-portability.md`](standard-cloud-exit-and-data-portability.md) requirements; for AI suppliers: apply section 6.4 of [`supply-chain/procedure-third-party-ai-due-diligence.md`](procedure-third-party-ai-due-diligence.md) | IT Operations / DPO | During planning |

---

## Data return and deletion

### Step 3: Data retrieval

| Action | Responsible | Timeframe |
|---|---|---|
| 3.1 Request the supplier to export all organization data in the agreed format and by the agreed deadline | Supplier Risk Manager / DPO | Per contract data return provision |
| 3.2 Verify completeness of returned data against the data inventory compiled in Step 2 | DPO / IT Operations | Within 5 business days of receipt |
| 3.3 Validate integrity of returned data: confirm it is readable and complete | IT Operations | Within 5 business days of receipt |
| 3.3a Where a new supplier or an in-house system takes over: compare its outputs and decisions with those of the old service, against limits set beforehand, and record the result (section 3 of the [Semantic Continuity in Migration and Retirement Standard](../governance/standard-semantic-continuity-in-migration-and-retirement.md)) | IT Operations / System Owner | Before the old service is retired; until then, the results of the old service must stay available for the comparison |
| 3.4 Ingest returned data into organization-controlled storage | IT Operations | Within 5 business days of verification |
| 3.5 For personal data: confirm the returned data includes all personal data categories identified in the DPA | DPO | Within 5 business days |
| 3.6 Escalate to Legal if supplier fails to return data within the contractual deadline | Legal / DPO | Immediately on deadline breach |

### Step 4: Supplier data deletion

| Action | Responsible | Timeframe |
|---|---|---|
| 4.1 Complete the hold check in section 8 of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md), with Legal Counsel's written confirmation. Data that a hold or investigation covers stay with the supplier, protected, or come back to the organization, as Legal Counsel decides; no copy is deleted until Legal Counsel releases it in writing. For all other data, issue formal instruction to the supplier to securely delete all copies (including personal data, test data, backup data, and the copies held by its subprocessors and other subcontractors). What an AI made from the data (model artefacts, embeddings, fine-tuned weights, and evaluation data) is transferred to the organization or destroyed (section 9, item 4, of the [Third-Party and Supply Chain Risk Standard](../risk/standard-third-party-and-supply-chain-risk.md)). If the contract, a law, or an authority sets a fixed day for deletion and the check is not complete by then, tell the supplier in writing to keep the data locked until it is; a day that a law or an order sets still binds, so "Late decision" in that section 8 applies | DPO / Legal | Hold check immediately before the instruction; instruction only once steps 3.2 and 3.3 confirm that the returned data are complete and readable. Cloud and SaaS services: also section 4, item 2, of the [Cloud Exit and Data Portability Standard](standard-cloud-exit-and-data-portability.md); AI suppliers: also section 6.4 of the [Third-Party AI Due Diligence Procedure](procedure-third-party-ai-due-diligence.md). Both let deletion start only after the export window |
| 4.2 Request a written deletion certificate from the supplier confirming that all data under the instruction has been deleted, the copies of its subcontractors included. If a law or a hold makes the supplier keep a record, the certificate names that record, the reason, and the period, instead of certifying its deletion | DPO / Supplier Risk Manager | Within 30 days of deletion instruction |
| 4.3 For personal data: confirm deletion complies with DPA deletion obligations (GDPR Article 28(3)(g); UK GDPR) | DPO | Upon receipt of deletion certificate |
| 4.4 Where deletion certificate cannot be obtained: document the gap and risk; escalate to Legal and the Contract Owner | DPO | If not received within 30 days |
| 4.5 Retain deletion certificate per [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md) | DPO / Legal | At least 7 years (section 8.2 of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md)) |

---

## Access revocation

### Step 5: Access and credential removal

| Action | Responsible | Timeframe |
|---|---|---|
| 5.1 Identify all access accounts, API keys, tokens, certificates, and credentials held by supplier personnel | IT Operations | During exit planning |
| 5.2 Revoke all logical access on the defined exit date (or earlier for risk-driven exits) | IT Operations | On exit date; immediately for risk-driven exits |
| 5.3 Revoke all physical access badges and credentials | Facilities / IT Operations | On exit date |
| 5.4 Rotate any shared secrets, API keys, or credentials that were used by the supplier | IT Operations / Information Security | Within 24 hours of exit |
| 5.5 Confirm access removal: audit logs verification that no supplier accounts remain active | IT Operations | Within 2 business days of exit |
| 5.6 Remove supplier from any allowlists, firewall rules, or network access controls | IT Operations | Within 2 business days of exit |
| 5.7 For Tier 1 exits: conduct a full access audit 30 days after exit to confirm no residual access | IT Operations / CISO | 30 days post-exit |

---

## Contract closure

### Step 6: Contractual and compliance closure

| Action | Responsible | Timeframe |
|---|---|---|
| 6.1 Confirm all contractual obligations have been fulfilled (payments, deliverables, warranties) | Legal / Finance | Before contract closure |
| 6.2 Issue formal written confirmation of contract termination | Legal | Per contract terms |
| 6.3 Confirm any outstanding audit rights have been exercised or waived | Legal / Supplier Risk Manager | Before closure |
| 6.4 Update the supplier risk register to record exit completion: [`supply-chain/register-supplier-risk-template.md`](register-supplier-risk-template.md) | Supplier Risk Manager | Within 5 business days of exit |
| 6.5 If the supplier is in the subprocessor register, set it to Terminated and enter the date; keep the entry for the time that the register sets: [`supply-chain/register-subprocessor-template.md`](register-subprocessor-template.md) | DPO | Within 5 business days of termination |
| 6.6 Notify affected data subjects if required by applicable law (e.g., change in data processor) | DPO / Legal | Per regulatory obligation |

---

## Post-exit review

### Step 7: Lessons learned

| Action | Responsible | Timeframe |
|---|---|---|
| 7.1 Conduct a post-exit review for all Tier 1 exits and all exits triggered by supplier failure | Supplier Risk Manager | Within 30 days of exit completion |
| 7.2 Document lessons learned: what worked well, what should be improved in the exit process | Supplier Risk Manager | During review |
| 7.3 Raise a CAPA if the exit revealed systemic weaknesses in supplier selection, monitoring, or contractual provisions: [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) | Chief Compliance Officer | If applicable |
| 7.4 Update onboarding criteria or monitoring procedures to prevent recurrence: if applicable | Supplier Risk Manager | Within 60 days |

---

## Exit timeline summary

For cloud and SaaS services, section 4 of the [Cloud Exit and Data Portability Standard](standard-cloud-exit-and-data-portability.md) sets the periods for data return and deletion instead, and for AI suppliers section 6.4 of the [Third-Party AI Due Diligence Procedure](procedure-third-party-ai-due-diligence.md), except where a regulatory instruction sets them.

| Exit Type | Access Revocation | Data Return Deadline | Deletion Certificate Deadline |
|---|---|---|---|
| Planned exit (Tier 1) | On contract end date | Per contractual data return provision (typically within 30 days of end) | Within 60 days of end |
| Planned exit (Tier 2/3) | On contract end date | Per contractual provision | Within 90 days of end |
| Risk-driven exit (any tier) | Immediate on decision | Expedited: within 10 business days | Within 30 days |
| Regulatory-mandated exit | Immediate on notice | Per regulatory instruction | Per regulatory instruction |

---

**End of Document**
