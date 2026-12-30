# Corrective and Preventive Action (CAPA) Procedure

**Document Title:** Corrective and Preventive Action (CAPA) Procedure\
**Document Type:** Procedure\
**Version:** 1.2.1\
**Date:** 2026-12-30\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/standard-internal-audit.md`](standard-internal-audit.md), [`compliance/procedure-audit-planning.md`](procedure-audit-planning.md), [`compliance/policy-compliance-and-audit-management.md`](policy-compliance-and-audit-management.md)\
**Classification:** Public\
**Category:** Compliance Management\
**Review Frequency:** Annual and upon material audit methodology or regulatory change\
**Repository Path:** [`compliance/procedure-capa.md`](procedure-capa.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Table of contents

1. [Purpose and Scope](#1-purpose-and-scope)
2. [Governance](#2-governance)
3. [Nonconformity Identification and Recording](#3-nonconformity-identification-and-recording)
4. [Root Cause Analysis Requirements](#4-root-cause-analysis-requirements)
5. [CAPA Classification](#5-capa-classification)
6. [Corrective Action Planning](#6-corrective-action-planning)
7. [Implementation and Verification](#7-implementation-and-verification)
8. [CAPA Register](#8-capa-register)
9. [CAPA Escalation](#9-capa-escalation)
10. [Preventive Action](#10-preventive-action)
11. [Relationship to Continual Improvement](#11-relationship-to-continual-improvement)
12. [Evidence Retention](#12-evidence-retention)
13. [Framework Alignment](#13-framework-alignment)

---

## 1. Purpose and scope

### 1.1 Purpose

This procedure governs the identification, recording, assessment, treatment, verification, and closure of nonconformities and opportunities for improvement across all GRC domains. It defines the Corrective and Preventive Action (CAPA) process that the organization uses to:

- Systematically address control failures, compliance gaps, and identified weaknesses before they recur or escalate;
- Require root cause analysis for material findings so that actions address underlying causes rather than symptoms;
- Ensure that accountability, target dates, and verification requirements are clearly assigned for every nonconformity;
- Provide senior leadership with a consolidated, reliable view of the organization's nonconformity landscape and remediation status;
- Drive measurable, sustained improvement in the GRC programme over time.

### 1.2 Scope

This procedure applies to nonconformities and improvement opportunities identified through any of the following sources:

| Source | Description |
|--------|-------------|
| Internal audits | Findings from audits conducted under the Internal Audit Standard |
| Supplier / third-party audits | Findings from audits of suppliers, sub-processors, or third-party service providers |
| Security incidents | Control failures or gaps identified during security incident investigation and post-incident review |
| Risk register reviews | Control gaps identified during periodic risk assessment or residual risk reviews |
| Regulatory notifications | Nonconformities identified by regulators, certification bodies, or competent authorities |
| Management reviews | Issues identified during periodic management reviews of the GRC programme |
| Self-assessments | Control gaps identified by domain owners through self-assessment activities |
| Control monitoring failures | Automated or manual monitoring that identifies a control as failed or ineffective |

This procedure applies to all personnel who identify, own, or are involved in resolving nonconformities, and to the GRC Programme Manager and CISO who oversee the CAPA programme.

---

## 2. Governance

### 2.1 CAPA programme owner

The **CISO** is the owner of the CAPA programme. The CISO is accountable for:

- Ensuring the CAPA process is applied consistently and completely across all GRC domains (this does not by itself put a finding in an area of the CISO under Section 6.3);
- Providing programme-level oversight and escalation authority for Critical and High CAPAs;
- Reporting CAPA programme status to the ERC on a quarterly basis;
- Approving decisions to extend target dates for Critical findings, except in an area of the CISO (Section 6.3).

### 2.2 Domain owner responsibilities

Each **domain owner** (e.g., the head of operations, IT manager, privacy officer, or equivalent role responsible for a defined GRC domain) is responsible for:

- Accepting or contesting the classification of findings within their domain;
- Assigning a corrective action owner for each CAPA within their domain;
- Ensuring corrective actions are resourced, planned, and implemented within the agreed target dates;
- Providing evidence of corrective action completion to the GRC Programme Manager for verification;
- Escalating resource constraints or implementation obstacles to the CISO promptly.

### 2.3 GRC Programme Manager responsibilities

The **GRC Programme Manager** is responsible for:

- Maintaining the CAPA register and ensuring it is accurate and current;
- Assigning CAPA IDs and recording new entries within 2 business days of receiving a finding or nonconformity report;
- Monitoring CAPA status and proactively identifying items at risk of becoming overdue;
- Verifying closure of each CAPA through evidence review before marking it as closed (Section 7.2 names the exception);
- Preparing the quarterly CAPA status report for the ERC;
- Conducting annual pattern analysis of recurring nonconformities.

### 2.4 ERC reporting

The **Enterprise Risk Committee (ERC)** receives a quarterly CAPA status report that includes:

- Total number of open CAPAs by classification and domain, with those whose risk is accepted on a line of their own (Section 7.4);
- CAPAs opened and closed in the reporting period;
- Overdue items and escalation status;
- Summary of patterns or systemic issues identified;
- Critical CAPAs: individual status update for each open item.

---

## 3. Nonconformity identification and recording

### 3.1 Raising a nonconformity

Any individual across the organization may raise a nonconformity or improvement opportunity. Nonconformities are raised through the designated CAPA submission mechanism (e.g., a GRC platform, shared register, or submission form). Identifying and raising a potential nonconformity is a positive act and must not carry negative consequences for the person raising it.

### 3.2 Minimum required fields

Every nonconformity record must include the following minimum information at the time of submission. The GRC Programme Manager will work with the submitter to complete any missing fields within 2 business days:

| Field | Description |
|-------|-------------|
| Date Identified | The date the nonconformity was first observed or identified |
| Domain | The GRC domain to which the nonconformity relates (see Internal Audit Standard §1.2) |
| Source | The mechanism through which the nonconformity was identified (see Section 1.2 table) |
| Description | A clear, factual statement of what the nonconformity is, including the applicable requirement or criterion it fails to meet |
| Root Cause Category | Preliminary categorization of the likely root cause (e.g., process gap, people/training, technology failure, third-party failure, governance gap): to be refined through root cause analysis |
| Risk Level | Preliminary classification per Section 5; to be confirmed by the GRC Programme Manager and domain owner |
| Owner | The individual responsible for implementing the corrective action |
| Target Date | The date by which corrective action is to be completed, aligned to the classification timelines in Section 5 |

### 3.3 CAPA ID assignment

The GRC Programme Manager assigns a unique CAPA ID to each record upon entry into the CAPA register. The CAPA ID format is: **CAPA-[YYYY]-[NNN]** (e.g., CAPA-2026-001). The CAPA ID is communicated to the submitter and the domain owner within 2 business days.

---

## 4. Root cause analysis requirements

Effective corrective action requires that the underlying cause of the nonconformity is understood and addressed, not merely the observable symptom. Root cause analysis requirements vary by finding classification.

### 4.1 Critical and high findings

A **formal root cause analysis** is required for all Critical and High classified nonconformities. The responsible owner, in consultation with relevant subject matter experts, conducts root cause analysis using one of the following methodologies (analyst's choice):

| Methodology | Description |
|-------------|-------------|
| **5-Whys** | Iteratively asks "why" five or more times to trace from the observable symptom back to the root cause. Suited to simpler, linear causal chains. |
| **Ishikawa / Fishbone Diagram** | A structured cause-and-effect diagram that organizes potential causes into categories (e.g., people, process, technology, environment). Suited to multifactorial nonconformities. |
| **Fault Tree Analysis (FTA)** | A top-down, deductive logical model that maps combinations of events or conditions that could produce the failure. Suited to complex technical nonconformities or those with multiple contributing causes. |

The chosen methodology and its outputs must be documented in the CAPA record. The root cause statement must be specific and actionable: it must identify what failed, why it failed, and what condition or absence allowed the failure to go undetected or unresolved.

#### 4.1.1 Root cause statement quality checklist

A root cause statement is acceptable only if it meets every criterion below. The GRC Programme Manager applies this checklist during verification (Section 7.2) and rejects statements that do not pass; rejected statements are returned to the owner for revision and do not stop the CAPA closure clock.

| Criterion | What it requires | What it excludes |
|-----------|------------------|------------------|
| **Specific** | Names the concrete process, system, decision, role, or control involved (e.g., "the privileged access review for the AWS production account was last performed in 2024-Q3 and the 2025-Q1 review was not scheduled") | Bare category labels with no further detail (e.g., "process gap", "human error", "lack of training", "configuration issue", "communication failure") |
| **Causal** | States the mechanism that produced the failure: what condition existed, or was missing, that allowed the nonconformity to occur and to go undetected | Restatements of the symptom (e.g., "the control was not performed because it was not performed"); bare attributions of fault to an individual without identifying the systemic condition |
| **Actionable** | Identifies what would need to change for the cause to be removed: a procedure to amend, a system to configure, a role to assign, a monitoring control to add | Statements that imply no specific change (e.g., "more attention needed", "should be more careful"); statements whose only implied action is "do the existing thing better" |
| **Bounded** | Identifies the scope of the cause: whether it affects a single instance, a class of instances within one domain, or multiple domains | Vague universals (e.g., "cultural issue", "organization-wide gap") asserted without evidence of the scope |
| **Evidence-anchored** | References the evidence on which the cause statement rests: the audit finding, the incident report, the log excerpt, the interview note | Cause statements that cannot be traced back to an artefact the GRC Programme Manager can review |

The root cause category taxonomy in Section 4.3 is used for pattern analysis aggregation; it is **not** a substitute for the per-statement checklist above. A statement that names only a category (e.g., "Process gap") fails the Specific criterion regardless of whether the category itself is accurate.

The root cause analysis for Critical findings must be completed and submitted to the GRC Programme Manager within **5 business days** of CAPA opening. For High findings, within **10 business days**.

### 4.2 Moderate and low findings

For Moderate and Low classified findings, a **concise root cause statement** (1 to 3 sentences) is sufficient. The statement must still identify the primary cause and the condition that allowed it to persist. A formal methodology is not required, though teams may use one if it aids analysis.

### 4.3 Root cause categories

Root causes are categorized using the following taxonomy to enable pattern analysis:

| Category | Examples |
|----------|---------|
| **Process gap** | No documented procedure; procedure exists but is not followed; process design inadequacy |
| **People / Training** | Lack of awareness; insufficient training; role responsibility ambiguity |
| **Technology** | System misconfiguration; missing technical control; tool limitation or failure |
| **Third-party failure** | Supplier non-performance; vendor control gap; outsourced process failure |
| **Governance gap** | Missing policy; unclear accountability; inadequate oversight or monitoring |
| **Resource constraint** | Insufficient budget, staffing, or time to implement or maintain the control |
| **Change management** | Control degraded by an unmanaged change; change introduced risk not captured in risk assessment |

---

## 5. CAPA classification

CAPA classification aligns to the finding classification scheme defined in the Internal Audit Standard (compliance/standard-internal-audit.md §7). The classification determines the urgency of response, the notification obligations, and the target closure date.

### 5.1 Critical

**Definition:** A material control failure or nonconformity that exposes the organization to significant risk of harm, regulatory sanction, certification failure, or operational disruption. The control is absent, has failed completely, or is being actively circumvented.

**Response requirements:**

| Requirement | Timeframe |
|-------------|-----------|
| Notification to CISO and CIO | Within **24 hours** of identification |
| Documented remediation plan submitted to GRC Programme Manager and, in an area of the CISO, to the person who approves it (Section 6.3) | Within **5 business days** of CAPA opening |
| Interim compensating control (if full remediation cannot be achieved within 30 days) | Implemented within **10 business days** |
| Full remediation / closure target | **30 days** |
| Formal root cause analysis completed | Within **5 business days** of CAPA opening |
| Follow-up audit of affected control area | Within **12 months** of CAPA closure |

### 5.2 High

**Definition:** A significant control gap or deficiency that, if not remediated, is likely to increase risk exposure materially or result in a nonconformity at an external audit, regulatory inspection, or certification surveillance assessment.

**Response requirements:**

| Requirement | Timeframe |
|-------------|-----------|
| Notification to CISO (for security/privacy domains) | Within **1 business day** |
| Documented remediation plan submitted to GRC Programme Manager and, in an area of the CISO, to the person who approves it (Section 6.3) | Within **10 business days** of CAPA opening |
| Full remediation / closure target | **60 days** |
| Formal root cause analysis completed | Within **10 business days** of CAPA opening |

### 5.3 Moderate

**Definition:** A control weakness where the control exists and provides some mitigation but does not fully meet the applicable requirement or operates with less-than-required effectiveness. Remediation reduces residual risk but the gap does not immediately threaten compliance or certification status.

**Response requirements:**

| Requirement | Timeframe |
|-------------|-----------|
| Concise root cause statement | Within **15 business days** of CAPA opening |
| Documented remediation plan | Within **15 business days** of CAPA opening |
| Full remediation / closure target | **90 days** |

### 5.4 Low / observation

**Definition:** A minor improvement opportunity or observation. The control is broadly effective but could be enhanced. Does not constitute a nonconformity against a defined requirement.

**Response requirements:**

| Requirement | Timeframe |
|-------------|-----------|
| Acknowledgement and proposed action | Within **30 days** of CAPA opening |
| Full remediation / closure target | **180 days** |

---

## 6. Corrective action planning

### 6.1 Action plan requirements

For each CAPA, the owner develops a documented corrective action plan. The plan must contain:

a. **Specific actions:** A list of discrete, concrete tasks that will address the root cause. Actions must be specific enough that their completion can be objectively verified (i.e., not "improve the process" but "update Procedure X to include step Y, train all relevant staff, and implement automated monitoring control Z").

b. **Owner for each action:** Each individual action within the plan is assigned to a named individual or role. If the overall CAPA owner is not the action implementer, the relationship is documented clearly.

c. **Target date for each action:** Intermediate target dates for each action step, consistent with the overall CAPA closure target date.

d. **Verification method:** A statement of how completion will be verified (e.g., document evidence, test result, training completion report, observation, re-test of the control).

### 6.2 Interim controls

Where full corrective action cannot be completed within the classification target date (e.g., due to technology procurement lead times or complex process redesign), the owner must:

- Identify and implement interim compensating controls that reduce the risk in the interim period;
- Document the interim controls in the CAPA record;
- Obtain approval from the CISO for any Critical finding where full remediation will extend beyond the 30-day target (for an area of the CISO, see Section 6.3).

Reliance on interim controls does not close the CAPA. The CAPA remains open until the substantive corrective action is implemented and verified.

### 6.3 Target date changes

Target date changes must be approved by:

- **Critical:** CISO approval; notification to ERC;
- **High:** GRC Programme Manager approval; noted in quarterly ERC report;
- **Moderate / Low:** GRC Programme Manager approval; recorded in register.

**Where the GRC Programme Manager heads Internal Audit.** For a CAPA that comes from an audit, the Chief Compliance Officer then approves the change in that manager's place (compliance/standard-internal-audit.md §2.1).

**Area of the CISO.** This rule covers a finding, on an AI system or not, in an area, process, or control that the CISO runs or is responsible for. The CISO approves nothing on it. For a Critical or High finding, the CISO's superior approves the remediation plan. The superior also decides wherever this procedure asks for CISO approval, and receives the escalations that would go to the CISO. Before each approval, Internal Audit says in writing, within five business days of receiving the plan or the change, whether it answers each point of the finding. No approval waits longer than that for the advice, unless the superior, or whoever decides in the superior's place, says so. An approval against that advice needs written reasons, and a risk that remains is recorded in the risk register. If the superior is involved in the finding, the next level above decides and receives the escalations. If there is no such level, or the CISO has no superior, the body that oversees audits does both (compliance/standard-internal-audit.md §2.3 b), without the CISO. No urgent measure waits for the approval. For AI systems, ai/framework-ai-system-audit-certification.md §9.1 also applies: there, the same person or body approves the plan and each change of its target date for a finding of any class.

**Outside an area of the CISO.** This procedure asks for no approval of the remediation plan itself: the plan goes to the GRC Programme Manager (Section 5), and the changes of its target date are approved as set out above. Where another page names an approver, that page applies: compliance/procedure-control-testing.md (Roles and responsibilities) for security-domain deficiencies, and ai/framework-ai-system-audit-certification.md §9.1 for AI systems.

Target date changes must be accompanied by a documented justification and a new realistic completion date. Repeated extensions are flagged in the pattern analysis (see Section 9.2).

#### 6.3.1 Extension ceiling and escalation pathway

Approval authority for an extension does not, on its own, authorize an unbounded sequence of extensions. To prevent Critical and High findings from remaining open indefinitely under repeated single-step approvals, the following hard ceilings apply to every CAPA regardless of classification:

| Extension number | Required approving authority | Additional requirement |
|------------------|------------------------------|------------------------|
| **1st extension** | Per §6.3 (CISO for Critical, except in an area of the CISO; GRC Programme Manager for High / Moderate / Low) | Documented justification and revised target date |
| **2nd extension** | Enterprise Risk Committee (ERC) review and approval | A written remediation-feasibility memo from the CAPA owner; an interim compensating control is mandatory for Critical and High findings if one is not already in place |
| **3rd extension** | Board Risk Committee (or, where the organization has no Board Risk Committee, the highest governance body to which the ERC reports) review and approval | A written root-cause-revalidation memo (was the original root cause correct? has scope changed?) and an explicit determination by the Board Risk Committee that the residual risk of continued non-closure is acceptable; the Board Risk Committee may also require descope, acceptance, or transfer of the underlying risk in lieu of further extension |
| **4th extension or beyond** | Not permitted under this procedure | The Board Risk Committee, or the body that approved the third extension in its place, makes sure that one of four decisions is taken before that extension ends: the residual gap is formally accepted as a risk under [`risk/procedure-risk-acceptance.md`](../risk/procedure-risk-acceptance.md), within the time limits of that procedure, and the CAPA stays open, marked as accepted (Section 7.4); the CAPA is descoped (the underlying requirement is re-scoped, or waived through a documented exception, which is time-bound and gives no further extension of the CAPA: [`governance/policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md) Section 4.3); it is replaced by a fresh CAPA reflecting the revised scope; or, only where its root cause has materially changed, it is re-baselined as set out below the table. Where the risk was accepted, the same body makes sure that the next of these decisions is taken before the acceptance ends, unless the CAPA is closed by then. A 4th extension must not be granted by any authority. |

A CAPA whose root cause has materially changed (for example, a new contributing factor identified after the 1st extension is approved) is re-baselined: the count is reset, the revised root cause statement passes the §4.1.1 checklist, and a new initial target date is set. Re-baselining is approved by the ERC and recorded in the CAPA register as a re-baseline event with the prior history retained for audit; re-baselining is not an extension and does not consume an extension slot. Re-baselining cannot be used to bypass the ceiling: a re-baseline that does not rest on a materially-changed root cause is treated as the next extension in the sequence (the ERC declines the re-baseline and the count continues).

The extension number and the approving authority are recorded in the CAPA register (Section 8.1) as part of each extension event so the cumulative count is auditable.

The §9.1 escalation table's "Repeated extensions or sustained non-closure" row is implemented through this ceiling: 2nd and 3rd extensions trigger the ERC and Board Risk Committee reviews defined here, and a 4th extension is by construction unavailable. The ceiling applies independently of the §9.1 days-past-target escalation chain; an item may simultaneously be overdue (triggering §9.1 escalations) and have outstanding extension events (triggering this section's ceiling). Both chains operate concurrently.

A rationale for the specific numbers: the 2-extension ERC threshold ensures that any CAPA whose original plan has slipped twice receives committee-level oversight before a third attempt. The 3-extension Board Risk Committee threshold reflects that a CAPA which has slipped three times is no longer a remediation programme issue but a governance-risk issue requiring the highest oversight body's explicit acceptance of the residual exposure. The 4-extension absolute prohibition forces one of the four decisions in the last row of the table rather than allowing indefinite drift through serial approvals.

---

## 7. Implementation and verification

### 7.1 Owner implementation responsibilities

The corrective action owner is responsible for:

- Implementing all actions in the corrective action plan by the agreed target dates;
- Collecting and preserving evidence of implementation as actions are completed;
- Proactively communicating progress to the GRC Programme Manager at agreed intervals (at minimum, monthly for Critical and High CAPAs);
- Notifying the GRC Programme Manager promptly if any obstacle is encountered that may cause a target date to be missed.

### 7.2 GRC Programme Manager verification

The GRC Programme Manager verifies that corrective actions have been implemented and are effective before marking a CAPA as closed. For a finding of an AI audit, Internal Audit first confirms the repair with objective evidence ([`ai/procedure-ai-audit.md`](../ai/procedure-ai-audit.md) Section 6.5). Verification must include:

- Review of evidence provided by the owner (e.g., updated procedure versions, training completion records, configuration change evidence, testing results);
- Comparison against the corrective action plan to confirm all actions have been completed;
- For Critical and High CAPAs: confirmation that the control now operates as intended, not merely that an action was taken.

Where the GRC Programme Manager also heads Internal Audit and the CAPA comes from an audit, the Chief Compliance Officer does this verification instead (compliance/standard-internal-audit.md §2.1).

The person who verifies documents the verification findings in the CAPA record, including the date of verification and the evidence reviewed.

### 7.3 Re-audit trigger

For **Critical and High CAPAs** where the verification review raises doubt about the effectiveness of the corrective action, the GRC Programme Manager may request a targeted re-audit of the affected control. The re-audit is conducted in accordance with the Audit Planning Procedure (compliance/procedure-audit-planning.md) and is scoped specifically to the control or controls addressed by the CAPA.

Re-audit findings are recorded as a new audit engagement in the audit register and any resulting findings generate new CAPA records.

### 7.4 Closure

A CAPA is marked as **Closed** in the register when:

- All corrective actions in the plan have been implemented;
- The GRC Programme Manager, or the Chief Compliance Officer where Section 7.2 says so, has verified implementation and effectiveness;
- Closure evidence is documented and retained in the CAPA record.

CAPAs are not closed until verification is complete. The domain owner's assertion that actions are complete is not sufficient: objective evidence is required. Once a CAPA is closed, the corresponding finding in the audit register, if there is one, is marked as closed too. A finding whose risk is accepted is not closed: the finding and its CAPA, if there is one, stay open, marked as accepted (status: Open, risk accepted), and Internal Audit looks at the finding at least once while the acceptance runs and, if it runs for more than a year, at least once a year. While the acceptance runs, the finding is not overdue, and the reports show it on a line of its own, "Open, risk accepted". The mark ends with the acceptance ([`risk/procedure-risk-acceptance.md`](../risk/procedure-risk-acceptance.md), Duration and renewal limits); from then on, the finding counts as overdue again (Section 9.1). After a third extension, Section 6.3.1 says who makes sure that the next decision is taken before the acceptance ends. For an AI system in breach of a legal duty, an acceptance does not move the date until which the AI Governance Council and Legal let it run ([`ai/checklist-ai-algorithmic-compliance.md`](../ai/checklist-ai-algorithmic-compliance.md), "Legal conditions outside the score", point 2).

### 7.5 Post-implementation effectiveness validation

Closure verification (§7.2) confirms that corrective actions were implemented and that the control operates as intended at the point of closure. In addition, the effectiveness of each CAPA is independently validated by Internal Audit or Compliance within **90 days of implementation**, consistent with the Compliance and Audit Management Policy (compliance/policy-compliance-and-audit-management.md §4.4.3). This post-implementation validation confirms that the corrective action remains effective in sustained operation, not only at the moment of closure, and is distinct from the GRC Programme Manager's closure verification. Where the validation finds that the corrective action has not held, the original CAPA is re-opened or a new CAPA is raised, and the recurrence is captured in the annual pattern analysis (§9.2).

---

## 8. CAPA register

### 8.1 Register structure

The GRC Programme Manager maintains a centralized CAPA register. Each record contains the following fields:

| Field | Description |
|-------|-------------|
| **CAPA ID** | Unique identifier (format: CAPA-[YYYY]-[NNN]) |
| **Date Opened** | Date the finding was entered into the register |
| **Source** | Mechanism of identification (audit, incident, regulatory notification, etc.) |
| **Domain** | GRC domain |
| **Finding Summary** | Concise description of the finding |
| **Root Cause** | Root cause statement or reference to root cause analysis document |
| **Risk Level** | Classification: Critical / High / Moderate / Low / Observation |
| **Corrective Action** | Summary of planned corrective actions; reference to full action plan if separate |
| **Owner** | Individual or role responsible for implementation |
| **Target Date** | Agreed closure target date |
| **Status** | Open / Open, risk accepted (Section 7.4) / In Progress / Pending Verification / Closed |
| **Closure Date** | Date verified as closed; blank if not yet closed |
| **Closure Evidence** | Reference to evidence artefacts reviewed during verification |
| **Verified By** | Name or role of the GRC Programme Manager or reviewer who performed closure verification |

### 8.2 Register maintenance

The CAPA register is:

- Updated by the GRC Programme Manager within 2 business days of any status change;
- Reviewed in full by the GRC Programme Manager at least monthly to identify items approaching or exceeding target dates;
- Shared with the CISO for review at least monthly;
- Included (in summary form) in the quarterly ERC report.

---

## 9. CAPA escalation

### 9.1 Overdue critical and high capas

An item is considered **overdue** when its target date has passed and closure has not been verified, except while an acceptance of its risk runs (Section 7.4). Overdue Critical and High CAPAs are subject to the following escalation chain:

| Threshold | Action |
|-----------|--------|
| Target date reached with no closure | GRC Programme Manager notifies the domain owner and requests, within 2 business days, an updated status and, only where Section 6.3.1 still allows an extension, a revised target date |
| 5 business days past target date | GRC Programme Manager escalates to the CISO (for security/privacy domains) or relevant domain executive |
| 10 business days past target date | CISO/domain executive escalates to the ERC; item reported as overdue in the next ERC cycle (or immediately for Critical) |
| Repeated extensions or sustained non-closure | Triggers the extension ceiling and escalation pathway in Section 6.3.1: a 2nd extension requires ERC review and approval; a 3rd extension requires Board Risk Committee review and approval; a 4th extension is not permitted, and one of the four decisions in the last row of the table there is taken instead |

Overdue Moderate and Low CAPAs are reported in the quarterly ERC status report but do not follow the above days-past-target escalation chain. The extension ceiling in Section 6.3.1 applies to all CAPAs regardless of classification: a Moderate or Low CAPA reaching a 2nd extension is escalated to the ERC, and a 3rd extension to the Board Risk Committee, on the same pathway as Critical and High items.

### 9.2 Pattern analysis

The GRC Programme Manager conducts an **annual pattern analysis** of CAPA data to identify:

- Domains or control areas with recurring nonconformities across multiple audit cycles or sources;
- Root cause categories that appear repeatedly, suggesting systemic programme weaknesses;
- CAPAs that were closed but for which the same or related nonconformity recurred within 12 months of closure ("recurrence");
- Domains with consistently high average closure times;
- CAPAs whose target date was extended repeatedly (Section 6.3).

The pattern analysis is documented as a component of the annual GRC management review input and is used to inform the following year's Annual Audit Plan priorities and GRC programme improvement plan.

---

## 10. Preventive action

### 10.1 Purpose of preventive action

Preventive action addresses potential nonconformities: issues that have not yet occurred but that analysis or intelligence suggests may occur if no action is taken. Effective preventive action reduces the frequency and severity of future nonconformities and supports the organization's shift from reactive to proactive risk management.

### 10.2 Triggers for preventive action

Preventive action may be initiated from:

- Threat intelligence that indicates emerging risks to current control designs;
- Near-miss events (an event that had the potential to be a security incident but did not result in harm);
- External audit or regulatory findings at peer organizations in the same sector;
- Significant changes to the organizational environment that may affect control effectiveness before those effects are detected;
- Lessons learned from CAPA pattern analysis showing precursor conditions.

### 10.3 Preventive action process

Preventive action items are recorded in the same CAPA register as corrective actions, with the Source field designated as "Preventive Action" and the Description field explaining the potential nonconformity being prevented. The same classification, action planning, ownership, and verification process applies.

Preventive action items are classified based on the potential severity of the nonconformity they are intended to prevent, using the same Critical / High / Moderate / Low / Observation scheme. Target dates reflect the urgency of implementing the preventive control before the potential nonconformity materializes.

---

## 11. Relationship to continual improvement

### 11.1 CAPA as an improvement driver

The CAPA programme is a primary mechanism for continual improvement of the GRC programme. Individual CAPAs address specific nonconformities; the aggregate of CAPA activity provides evidence of the programme's improvement trajectory over time.

### 11.2 Annual management review input

CAPA programme data forms a mandatory input to the annual GRC management review. The input package includes:

- Total CAPA volume by classification, domain, and source for the year;
- Average time to closure by classification;
- Recurrence rate (CAPAs where the same or closely related nonconformity recurred within 12 months);
- Overdue CAPA analysis;
- Key themes from root cause analysis, with recommendations for structural programme improvements;
- Preventive actions initiated and their outcomes.

### 11.3 GRC programme improvement plan

Systemic or structural issues identified through CAPA pattern analysis are incorporated into the GRC programme improvement plan. The improvement plan is owned by the CISO and reviewed by the ERC annually. Improvements driven by CAPA outcomes are tracked as a specific category within the improvement plan to demonstrate the value of the CAPA process.

---

## 12. Evidence retention

All CAPA records, including root cause analysis documentation, corrective action plans, implementation evidence, and closure verification records, must be retained for a minimum of **7 years** from the CAPA closure date.

For CAPAs that remain open at the time of any regulatory inspection, certification audit, or legal proceeding, records must be preserved until the relevant matter is fully resolved, regardless of the standard 7-year retention period.

Records are stored in the designated secure GRC document repository. Access is restricted to the GRC team, CISO, domain owners with records in scope, and authorized senior leadership. Disposal after the retention period is conducted in accordance with the organization's data retention and disposal policy.

---

## 13. Framework alignment

| Framework / Standard | Relevant Clause or Section | Mapping |
|----------------------|---------------------------|---------|
| ISO 9001:2015 | §10.2 Nonconformity and corrective action; §10.3 Continual improvement | Primary source for corrective and preventive action requirements; this procedure operationalizes these clauses |
| ISO/IEC 27001:2022 | §10.1 Continual improvement; §10.2 Nonconformity and corrective action | ISMS-specific requirements for nonconformity treatment and improvement |
| ISO 37301:2021 | §10.1 Continual improvement; §10.2 Nonconformity and corrective action | Compliance-management-system requirements to react to nonconformity, determine its causes and whether similar nonconformities exist, implement action, and review corrective-action effectiveness (§3, §4, §6, §7.1, §7.2, §7.5, §9.2, §10, §11) |
| ISO 19011:2026 | §6.7 Conducting the audit follow-up | Verification of the completion and effectiveness of corrective actions arising from audit findings, including verification as part of a subsequent audit (§5.1 follow-up audit; §7.2 verification; §7.3 re-audit; §7.4 closure of audit-linked CAPAs; §7.5 effectiveness validation) |
| COBIT 2019 | MEA02 (Managed System of Internal Control) | Control-deficiency identification, corrective action, and monitoring requirements |
| CSA Cloud Controls Matrix | A&A-06 (Audit & Assurance: Remediation) | Requirements for tracking and remediating audit findings |
| BASC International Norm V6-2022; BASC International Norm Implementation Guide V6-2022 (Version 06, effective 2022-03-02) | Norm §9.2 to §9.4 Improvement; Implementation Guide, Improvement: "Corrective action" | Corrective action and improvement requirements within the BASC management system; root-cause methodology guidance (5 whys, fishbone) underpinning §4.1 |
| NIST Cybersecurity Framework 2.0 | ID.IM (Identify: Improvement) | Incorporating lessons learned into corrective-action and GRC programme improvement |

---

**End of Document**
