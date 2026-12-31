# AI Audit Procedure

**Document Title:** AI Audit Procedure\
**Document Type:** Procedure\
**Version:** 1.4.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`ai/charter-ai-governance-council.md`](charter-ai-governance-council.md), [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md), [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md), [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md), [`compliance/procedure-capa.md`](../compliance/procedure-capa.md), [`ai/policy-ai-compliance.md`](policy-ai-compliance.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material AI framework or regulatory change\
**Repository Path:** [`ai/procedure-ai-audit.md`](procedure-ai-audit.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure defines the process for planning, executing, reporting, and following up on AI audits across the organization's AI system inventory. AI audits verify that deployed AI systems operate within defined ethical, technical, and compliance boundaries, and that the AI Management System (AIMS) remains effective and improving.

---

## Scope

Applies to all AI systems in the AI System Inventory, including production AI models, automated decision-making systems, and generative AI tools. AI audits are conducted internally by Internal Audit, or externally by approved third-party auditors. The AIGC can order audits ("Scope of authority" in its [charter](charter-ai-governance-council.md)), but makes none itself. High-risk AI systems are audited by an independent third party at least annually ([`ai/policy-ai-compliance.md`](policy-ai-compliance.md) Section 8.2). Where an external audit takes the form of a third-party ISO/IEC 42001:2023 AIMS certification, the external certification body operates under ISO/IEC 42006:2025 (impartiality and no consulting, auditor competence and qualification, audit time, and the two-stage certification audit); those requirements bind the certification body, not the organization's internal auditors.

In an internal audit, an auditor (including an external auditor or peer reviewer engaged to supplement the internal audit function) must not audit any area, process, or control for which they hold direct operational responsibility, as [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 2.3 a states, and an auditor who identifies a potential conflict of interest must disclose it to the CAE/GRC Programme Manager before fieldwork commences, as [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 2.3 c states. As [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md) Section 4.3.2 states, auditors must not audit activities where they hold operational responsibility. The CAE/GRC Programme Manager reassigns the engagement if a material conflict exists, as that standard's Section 2.3 c states, and confirms each assigned auditor's independence before each internal audit engagement, as [`compliance/procedure-audit-planning.md`](../compliance/procedure-audit-planning.md) Section 2.3 states. The auditor also meets the independence that [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Section 2.3 sets for the system under review, including that section's provision on a notified-body assessment, and, for an Audit Tier 1 system, the full technical audit by independent auditor that the framework's Section 3 sets.

---

## Roles and responsibilities

| Role | Responsibility |
| --- | --- |
| **AI Governance Council (AIGC)** | Approves the annual AI audit plan (its internal audits are also part of the Annual Audit Plan that the Board Audit Committee approves, [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 4.1); reviews findings; sees each remediation plan and can vote against it, but does not approve it. Its [charter](charter-ai-governance-council.md) (Responsibilities, 3. Audit and assurance) says how it votes and what follows. |
| **Internal Audit** | Leads internal AI audit execution; issues findings and tracks closures. |
| **CISO** | Does the technical part of internal AI audits; approves the remediation plan for every AI audit finding, whatever its class, and presents it to the AIGC. In an area that the CISO runs or is responsible for, the CISO does none of this ([`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Sections 2.2 and 9.1). |
| **CISO's superior** | Approves the remediation plan for a finding in an area that the CISO runs or is responsible for (Section 6.3); after a vote of the AIGC against a plan, has the part that [`ai/charter-ai-governance-council.md`](charter-ai-governance-council.md) sets (Responsibilities, 3. Audit and assurance). |
| **AI System Owner** | Provides evidence; supports audit access; owns remediation actions. |
| **GRC Programme Manager** | Tracks audit findings in the CAPA Register; passes each remediation plan on without delay to the person who approves it and, in an area of the CISO, to Internal Audit for its advice (an administrative step, not an approval); closes each case there after Internal Audit has confirmed the repair (Section 6.5). |

---

## 1. Audit planning

1.1 The AI audit plan is prepared annually by Internal Audit in consultation with the AIGC. The plan includes the annual audit of adherence to [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md) that its Section 3 assigns to Internal Audit, as a programme item separate from the tier-based system audits in 1.2.

1.2 AI systems are prioritized for audit based on:
- Audit tier, per [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) section 3 (Audit Tier 1: High-Risk systems audited at minimum annually).
- Prior audit findings.
- Entries in the AI risk register ([`ai/register-ai-risk.md`](register-ai-risk.md)), which feeds periodic AI audit scope per [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md) (Integration with AI governance).
- Material changes since last audit.
- Regulatory requirements.

1.3 The annual AI audit plan is approved by the AIGC and reported to the ERC. Its internal audits are also part of the Annual Audit Plan that the Board Audit Committee approves ([`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 4.1).

---

## 2. Audit scope definition

2.1 For each AI audit, the scope defines:
- AI system(s) under review.
- Audit objectives (ethics, accuracy, security, compliance, or full-scope).
- Audit criteria: ISO/IEC 42001:2023, EU AI Act, NIST AI RMF 1.0, OWASP Top 10 for LLM Applications 2026, and/or internal standards.
- Evidence required.
- Audit timeline.

2.2 The AI System Owner is notified of the audit scope and timeline at least 10 business days before fieldwork begins.

---

## 3. Evidence collection

3.1 Gaps that the pre-audit documentation review finds in the evidence are recorded as preliminary findings and closed before the audit goes on, unless the auditor finds that a compensating assessment is adequate ([`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Sections 4 and 5.2, with 10 business days for the AI System Owner). Auditors collect the evidence that [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Section 4 catalogues for the system's audit tier and, where they apply, also the following items, together with any further evidence needed for the evidence to be sufficient, appropriate, and relevant to support audit conclusions, as [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 8.1 requires:
- Model documentation (Model Card, AI Impact Assessment, Training Data Record).
- Validation reports and test results.
- Bias and fairness testing outputs.
- Explainability evaluation records.
- Security testing records.
- Monitoring logs and drift alerts.
- Access control and change management records.
- Post-incident review outputs (if applicable).
- The assurance case report and marshalled evidence pack submitted under [`ai/procedure-ai-assurance-case.md`](procedure-ai-assurance-case.md) 6.2; the AI System Owner produces the report before each audit gate, as that procedure's Sections 1.2 and 6.1 state.

3.2 Evidence is collected through document review, system access, and interviews with AI system owners and developers.

---

## 4. Audit execution

4.1 Auditors assess evidence against audit criteria. They classify each finding, other than a conformity, by the definitions in [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 7, as [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md) Section 4.4.1 requires; that class decides the category they note:
- Conformities: requirements met with evidence.
- Observations (class Low or Observation): areas for improvement without material risk.
- Minor nonconformities (class Moderate): partial or incomplete compliance.
- Major nonconformities (class Critical or High): significant failure to meet requirements.

4.2 Auditors validate that bias mitigation, explainability, and safety controls function as documented.

4.3 For high-risk AI systems, auditors independently verify the completeness of the EU AI Act Annex IV technical documentation that [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Section 4.1 lists among the Audit Tier 1 evidence, against every element that Annex IV sets, as applicable to the system, where the organization is the provider, since Article 11 of Regulation (EU) 2024/1689, as amended by Regulation (EU) 2026/1744, requires that documentation to contain, at a minimum, the elements set out in Annex IV, as [`ai/procedure-ai-assurance-case.md`](procedure-ai-assurance-case.md) Section 6.3 states. This is an internal audit control before the Chapter III, Sections 1 to 3 statutory application dates: 2 December 2027 for Article 6(2)/Annex III systems and 2 August 2028 for Article 6(1)/Annex I systems (Article 113, third paragraph, point (c), as replaced by Regulation (EU) 2026/1744). Where the organization is the deployer of a high-risk system rather than the provider, it relies on the provider's conformity assessment documentation, supplemented by its own deployer obligations assessment, as that framework's Section 7.1 states, and auditors independently review both in the conformity assessment alignment check that the Audit Tier 1 full technical audit by independent auditor includes, as that framework's Section 3 states.

---

## 5. Audit reporting

5.1 For an external AI audit, a draft AI Audit Report is issued to the AI System Owner within 10 business days of fieldwork completion, and the AI System Owner has 5 business days to submit factual corrections. Otherwise, Sections 5.1 to 5.3 apply to internal audits; [`compliance/procedure-audit-planning.md`](../compliance/procedure-audit-planning.md), which they cite, does not govern external certification audits or regulatory inspections, as its Section 1.2 states. The lead auditor issues a draft AI Audit Report to the AI System Owner within the period that [`compliance/procedure-audit-planning.md`](../compliance/procedure-audit-planning.md) Section 8.1 sets, and early enough that the management-response window in 5.2 falls within the final-report target in 5.3, as that procedure's Section 8.3 states.

5.2 The AI System Owner has 5 business days from receipt of the draft findings, as [`compliance/procedure-audit-planning.md`](../compliance/procedure-audit-planning.md) Section 8.2 states, to give the management response that [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 6.7 sets: accept the finding and provide a proposed remediation plan with target date, or dispute factual inaccuracies (substantiated by evidence) for consideration by the lead auditor. Where a dispute cannot be resolved, the finding is reported in the final report with both the auditor's position and the auditee's response documented, as that Section 6.7 states. Any extension of the response window, and a management response not received within it, follow [`compliance/procedure-audit-planning.md`](../compliance/procedure-audit-planning.md) Section 8.2.

5.3 The lead auditor prepares the final AI Audit Report and the CAE/GRC Programme Manager reviews and approves it, as [`compliance/procedure-audit-planning.md`](../compliance/procedure-audit-planning.md) Section 8.3 states. The lead auditor issues the final AI Audit Report within 10 business days of fieldwork completion, which the CAE/GRC Programme Manager may extend to 15 business days with documented rationale where the management-response window makes the 10-business-day target infeasible, per [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 6.8. The final report is submitted to the AIGC and distributed to the auditee and domain owner (per [`compliance/procedure-audit-planning.md`](../compliance/procedure-audit-planning.md) Section 8.3), the CAE/GRC Programme Manager, the CISO (for security and privacy audits), and the ERC, per that Section 6.8. The final report of an external AI audit is also submitted to the AIGC, which reviews audit findings, as [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Section 2.1 states.

5.4 Reports are retained for a minimum of 7 years from the date of the final report, or 5 years after the associated system's decommission, whichever is longer, in the compliance document repository, per the audit-records floor in [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md) Section 4.7.1 and the AI audit reports row of the retention schedule ([`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md)). Audit working papers, evidence artefacts, draft findings, and management responses are retained for a minimum of 7 years from the date of the final report, per [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 8.3, or for 5 years after the associated system's decommission, whichever is longer, per the AI Systems row in Section 5.1 of [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md). CAPA records are kept for 7 years after closure, per their row of the retention schedule.

**Report contents** (including the final-report contents of [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 6.8):
- Audit identification details (scope, dates, audit team, auditee).
- Executive summary.
- Scope and criteria.
- Audit approach and methodology.
- Summary of findings by classification.
- Findings (conformities, observations, nonconformities), with management responses.
- Risk ratings for nonconformities.
- Recommended corrective actions.
- Overall audit opinion.
- Distribution list.

---

## 6. Corrective action and follow-up

6.1 The GRC Programme Manager logs each nonconformity in the CAPA Register, recording each new entry within 2 business days of receiving the finding or nonconformity report, as [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 2.3 assigns. For a finding logged at Critical or High, the CAPA record is opened within 2 business days of the final report being issued, or immediately upon identification for a Critical finding discovered during fieldwork, per [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 10.1. For register purposes, this procedure's finding categories crosswalk to the canonical Critical / High / Moderate / Low / Observation scheme of [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 5 (the five-tier scheme that [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md) Section 4.4.1 names): a Major nonconformity that meets the Critical definition in [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 7.1 is logged at CAPA severity Critical and follows the Critical response requirements of [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 7.1 and of [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 5.1; a finding that meets the Critical classification in the findings classification table of [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Section 9.1 also follows the Required Response that section sets for a Critical finding, whatever its CAPA severity; any other Major nonconformity is logged at CAPA severity High (its 10-business-day documented remediation plan window in 6.3 aligns with the CAPA High timeline in that procedure's Section 5.2); and a Minor nonconformity is logged at Moderate.

6.2 The AI System Owner assigns a responsible party and due date for each corrective action.

6.3 For a Major nonconformity logged at High, the AI System Owner submits a documented remediation plan to the GRC Programme Manager within 10 business days of CAPA opening, as [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 5.2 sets. That section also sets a full remediation and closure target of 60 days for the CAPA record, and target date changes follow [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 6.3. Every other response requirement of that section and of [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 7.2 also applies, including notification to the CISO within 1 business day for security or privacy domains and formal root cause analysis within 10 business days of CAPA opening, and the remediation plan with target date is approved by the CISO, except for a finding in an area of the CISO (next paragraph), and progress is reported to the AIGC at its next scheduled meeting, as the High row of [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Section 9.1 requires. A Major nonconformity logged at Critical follows every timeframe of [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 5.1 and of [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 7.1 instead, its remediation plan included. The plan with its target date is approved in the same way as for a High finding, and its target date changes follow [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 6.3.

**Finding in an area of the CISO.** The CISO does not approve the remediation plan for a finding, whatever its class, in an area, process, or control that the CISO runs or is responsible for. The CISO's superior approves it, after Internal Audit has said in writing whether the plan answers each point of the finding, within the time limit in [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 6.3 ("Area of the CISO"). An approval against that advice needs written reasons, and a risk that remains is recorded. If the superior is involved in the finding, or the CISO has no superior, the next level or the body that oversees audits decides. [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Section 9.1 gives the steps, also for a later change of the plan or its target date. If the AIGC votes against the plan, its [charter](charter-ai-governance-council.md) says what follows. The timeframes above stay the same, and no suspension or other urgent measure waits for the approval.

6.4 Minor nonconformities, logged at Moderate (6.1), require a root cause statement and a documented remediation plan within 15 business days of CAPA opening, and remediation within the timeframe agreed with Internal Audit, with a target of at most 90 days ([`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 5.3); changes of the target date follow Section 6.3 of that procedure. The plan is approved as for a High finding (6.3).

6.5 Internal Audit confirms with objective evidence that the repair is done and effective. The GRC Programme Manager then closes the CAPA or, where that manager also heads Internal Audit, the person that [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 2.1 names does ([`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 7.2). A finding whose risk is accepted is not closed: Section 7.4 there says how it stays open and when it counts as overdue.

6.6 Persistent or unresolved major nonconformities are escalated to the ERC. The AIGC escalates unresolved material findings to the Board or the appropriate Board committee ([`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) Section 2.1). Overdue corrective actions follow [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 9.1. A material compliance breach goes to the Chief Compliance Officer and the Audit Committee within two business days ([`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md) Section 4.6.2).

---

## 7. AIGC reporting

7.1 Internal Audit presents an AI audit summary to the AIGC quarterly.

7.2 The quarterly summary covers: audits completed, open findings (those whose risk is accepted on a line of their own, as [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 7.4 sets), overdue CAPAs, and systemic issues.

7.3 Annual AI audit outcomes are included in the AI Governance Performance Report to the ERC and Board.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 42001:2023 | §9.2: Internal audit (including 9.2.2 b) | AI management system audit |
| ISO 19011:2026 | Guidelines for auditing management systems | Audit methodology |
| ISO/IEC 42006:2025 | Requirements for bodies certifying an AIMS | External third-party AIMS certification audits (not internal audit) |
| EU AI Act (2024) | Article 43: Conformity assessment | Annex IV documentation completeness check in 4.3 (an internal audit control, not the conformity assessment itself) |
| NIST AI RMF 1.0 (2023) | MEASURE function | AI audit and measurement |
| COBIT 2019 | MEA04: Managed Assurance (including MEA04.01) | Independent assurance over AI internal controls |

---

**End of Document**
