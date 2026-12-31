# GRC Programme Management and Annual Review Procedure

**Document Title:** GRC Programme Management and Annual Review Procedure\
**Document Type:** Procedure\
**Version:** 2.1.0\
**Date:** 2026-12-31\
**Owner:** GRC Programme Manager\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`governance/charter-governance-library.md`](charter-governance-library.md), [`governance/framework-document-architecture-and-interrelationship.md`](framework-document-architecture-and-interrelationship.md), [`governance/procedure-library-quality-and-review-cadence.md`](procedure-library-quality-and-review-cadence.md), [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md), [`compliance/procedure-capa.md`](../compliance/procedure-capa.md), [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md), [`dev-security/register-compliance-controls-and-gap-register.md`](../dev-security/register-compliance-controls-and-gap-register.md), [`governance/register-role-authority.md`](register-role-authority.md), [`governance/framework-governance-performance-and-improvement.md`](framework-governance-performance-and-improvement.md), [`governance/specification-ingestion.md`](specification-ingestion.md), [`governance/register-document-index-and-classification.md`](register-document-index-and-classification.md), [`governance/framework-metrics-monitoring-and-performance-reporting.md`](framework-metrics-monitoring-and-performance-reporting.md), [`governance/policy-exception-and-risk-acceptance-management.md`](policy-exception-and-risk-acceptance-management.md), [`governance/register-digital-trust-and-assurance-metrics.md`](register-digital-trust-and-assurance-metrics.md), [`ai/charter-ai-governance-council.md`](../ai/charter-ai-governance-council.md)\
**Classification:** Public\
**Category:** Core Governance\
**Review Frequency:** Annual and upon material change\
**Repository Path:** [`governance/procedure-grc-programme-management-and-annual-review.md`](procedure-grc-programme-management-and-annual-review.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This procedure governs the annual GRC programme management cycle. It defines how the GRC library is reviewed, updated, version-controlled, reported on, and presented to the Enterprise Risk Committee (ERC). It establishes the cadence and accountability framework for annual governance reviews, quarterly reporting, policy owner attestation, control testing scheduling, risk treatment status updates, and ERC reporting.

This procedure aligns to ISO 37301:2021 §9 (Performance evaluation), ISO/IEC 27001:2022 §9.3 (Management review), ISO 31000:2018 §6.6 (Monitoring and review), and COBIT 2019 APO01 (Managed I&T Management Framework).

---

## 2. Scope

2.1 This procedure applies to all documents held in the GRC library, spanning the following domains: governance, risk, compliance, information security, privacy, artificial intelligence governance, resilience, supply chain security, IT operations, architecture, development security, and crypto-asset governance.

2.2 The GRC Programme Manager is the primary responsible party for coordinating the annual review cycle and for maintaining the quality and currency of the adopting organization's library. This procedure governs an adopting organization's GRC programme cycle; review of the canonical library repository is governed by the [Library Quality and Review Cadence Procedure](procedure-library-quality-and-review-cadence.md) (its Scope section).

2.3 This procedure applies to all document owners, domain approvers, and governance bodies with authority over GRC library documents.

2.4 This procedure does not govern individual audit engagements (see the Internal Audit Standard) or individual corrective actions (see the CAPA Procedure), although outputs from those processes feed into the annual GRC programme report.

---

## 3. Roles and responsibilities

A document's approving authority is the role that its **Approving Authority** metadata field names; that role gives the sign-off that section 6.2.1 requires. The domain approver entries below are suggested roles that the adopting organization confirms or replaces with its own equivalent role; where [`governance/register-role-authority.md`](register-role-authority.md) assigns the suggested role a typical approval authority for that domain, the entry says so.

| Role | Responsibilities |
| --- | --- |
| GRC Programme Manager | Coordinates the annual review cycle. Maintains the version and lifecycle log (section 6.3.2). Collates review attestations. Drafts the annual GRC programme report. Publishes approved changes. Maintains the rolling control testing schedule. Produces quarterly GRC metrics reports. Prepares the quarterly CAPA status report for the ERC (section 9.1.3). |
| Governance Library Maintainer | For the canonical library repository: approving authority for this procedure and for each library document whose **Approving Authority** field names this role. Holds the corpus document approval authority, and the approval authority for the library charter, document index and glossary, that the role register assigns. Owns the document index register. |
| Chief Information Security Officer (CISO) | Domain approver for information security documents, holding the typical approval authority for security standards that the role register assigns. Suggested domain approver for development security documents (the CISO or equivalent), which the adopting organization confirms or replaces. Reviews and approves security-related changes. Receives quarterly GRC metrics reports. |
| Data Protection Officer | Domain approver for privacy documents, holding the typical approval authority for the impact assessment procedure and the breach response procedure that the role register assigns. Proposes the privacy policy, which Executive Management approves (section 6.2.2). Reviews privacy-related changes and ensures that alignment with applicable data protection law is maintained. |
| Chief Risk Officer | Domain approver for risk documents, holding the typical approval authority for the enterprise risk framework, risk taxonomy and risk reporting that the role register assigns. Reviews risk treatment status updates. Receives quarterly GRC metrics reports. Co-chairs risk register quarterly reviews. |
| Chief Compliance Officer | Domain approver for compliance documents, holding the typical approval authority for the compliance policy, obligation register and compliance assurance plan that the role register assigns. Monitors regulatory change log. Ensures that compliance domain documents remain current with applicable law and regulation. |
| AI Governance Approver | Domain approver for AI governance documents, holding the approval decisions for AI policies, frameworks and standards that the role register assigns; brings AI policy approvals to the AI Governance Council, and between council meetings acts under delegated council authority for per-system or per-decision approvals, as the section of [`ai/charter-ai-governance-council.md`](../ai/charter-ai-governance-council.md) titled "Roles outside the council that report into it" sets; the council approves AI governance policies, standards and frameworks before publication, as section 2 (Policy and standards governance) of the same charter sets. The adopting organization confirms or replaces this suggestion, and each document's approving authority remains the role its **Approving Authority** field names. |
| AI Governance Council | Approves AI governance policies, standards and frameworks before publication, as section 2 (Policy and standards governance) of [`ai/charter-ai-governance-council.md`](../ai/charter-ai-governance-council.md) sets; the adopting organization confirms or replaces this suggestion, and each document's approving authority remains the role its **Approving Authority** field names. Reviews AI policy, standard, and procedure changes. |
| Chief Information Officer | Holds the typical approval authority for technology policies and service governance that the role register assigns. Suggested domain approver for IT operations documents and for governance documents (the Chief Information Officer or equivalent), which the adopting organization confirms or replaces. The role register assigns this role no approval authority for governance documents; that suggestion follows the governance documents whose **Approving Authority** field names this role. |
| Chief Technology Officer | Holds the typical approval authority for architecture standards that the role register assigns. Suggested domain approver for architecture documents (the Chief Technology Officer or equivalent), which the adopting organization confirms or replaces. |
| Resilience Owner | Holds the typical approval authority for continuity plans that the role register assigns. Suggested domain approver for resilience documents (the Resilience Owner or equivalent), which the adopting organization confirms or replaces. |
| Supplier Risk Maintainer | Holds the typical approval authority for supplier-governance artefact updates and supplier inventory consistency that the role register assigns. Suggested domain approver for supply chain security documents (the Supplier Risk Maintainer or equivalent), which the adopting organization confirms or replaces. |
| Crypto-Asset Governance Approver | Suggested domain approver for crypto-asset governance documents (the Crypto-Asset Governance Approver or equivalent), which the adopting organization confirms or replaces. |
| Document Owners | Complete annual attestation for each document they own. Submit change requests by the deadline. Collaborate with the GRC Programme Manager on draft revisions. |
| Executive Management | Has the last word on a material change to the privacy policy (section 6.2.2). |
| Enterprise Risk Committee (ERC) | Annual approval authority for the GRC programme report and material policy or framework changes, except changes to the privacy policy (section 6.2.2). Provides strategic direction for the GRC programme. Receives the quarterly reports listed in section 9.1.3. |
| Internal Audit | Independently assesses the effectiveness of the GRC programme management process. Samples attestation records and control testing results annually. Where the GRC Programme Manager acts as Chief Audit Executive fallback, see section 2.1 (Audit function ownership) of [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) for the external audit or peer review it requires. |

---

## 4. Annual review cycle

### 4.1 Calendar and milestones

The following milestones govern each annual review cycle. All dates refer to calendar year unless otherwise stated.

| Month | Milestone | Responsible Party | Output |
| --- | --- | --- | --- |
| January (1st to 31st) | All document owners complete the annual review attestation form for each document they own | All Document Owners | Completed attestation forms submitted to GRC Programme Manager |
| 31 January | Deadline: all attestation forms and change requests submitted to GRC Programme Manager | Document Owners | Change request log compiled |
| February to March | GRC Programme Manager collates attestation outcomes; drafts revisions for approved change requests; prepares annual GRC programme report | GRC Programme Manager | Draft revisions; draft annual GRC programme report |
| 31 March | Annual GRC programme report submitted to ERC for review | GRC Programme Manager | Annual GRC programme report (draft) |
| April | ERC reviews and approves the annual GRC programme report; approves material policy or framework changes, except changes to the privacy policy (section 6.2.2) | ERC | Approved annual report; approved change list |
| 30 April | All approved changes incorporated into library documents; version numbers incremented; documents published | GRC Programme Manager | Updated GRC library; version and lifecycle log updated; change log closed |
| Year-round | Continuous monitoring; triggered reviews upon material regulatory change or significant event (section 5) | All domain owners, as the governance review process in [`governance/framework-governance-performance-and-improvement.md`](framework-governance-performance-and-improvement.md) assigns continuous monitoring; GRC Programme Manager, with the document owner and domain approver it assigns, for triggered reviews (section 5.2) | Triggered review records; updated documents as required |

### 4.2 Attestation form content

Each attestation must address the following:

- Document identifier and current version
- Attestation decision: (a) still current, no changes required; (b) minor update required, description provided; (c) material change required: change request submitted
- Domain approver sign-off (the role that section 3 suggests for the document's domain, or the equivalent role the adopting organization names)
- Date of attestation

---

## 5. Triggered (out-of-cycle) reviews

### 5.1 Trigger events

A triggered review is required outside the annual cycle when any of the following events occurs:

| Trigger | Examples |
| --- | --- |
| Material regulatory change | New legislation, amended regulation, new supervisory guidance that affects one or more GRC library documents |
| Significant security incident | Incident classified at severity 1 or 2 that exposes a gap in existing policy, standard, or procedure |
| Major organizational change | Merger, acquisition, divestiture, significant change in business model or operating geography |
| New framework adoption | Adoption of a new compliance framework, certification standard, or industry code that requires GRC library additions or changes |
| ERC instruction | ERC directs a specific document or domain review outside the annual cycle |

The change triggers in the Document review dependencies section of [`governance/framework-document-architecture-and-interrelationship.md`](framework-document-architecture-and-interrelationship.md) may also require review of the documents that section names for each trigger, including a charter change (all frameworks and registers), an external framework version change (the cross-framework matrix, affected domains, and evidence expectations), and an AI threat pattern change (the AI security standard, AI risk procedure, supplier framework, privacy policy, and resilience framework). Where such a review is required, it follows section 5.2.

### 5.2 Triggered review timeline

5.2.1 Triggered reviews must be completed within 60 calendar days of the trigger event being identified or notified to the GRC Programme Manager.

5.2.2 The GRC Programme Manager will assign the relevant document owner and domain approver (the role that section 3 suggests for the document's domain, or the equivalent role the adopting organization names) and set a completion date within the 60-day window.

5.2.3 Where a triggered review cannot be completed within 60 days (e.g., due to regulatory complexity or pending external guidance), the GRC Programme Manager must escalate to the CISO or relevant domain approver and document the delay with a revised completion date.

5.2.4 Triggered reviews are recorded in the version and lifecycle log (section 6.3.2) alongside their trigger event and completion date.

---

## 6. Document version control

### 6.1 Version numbering convention

All GRC library documents follow semantic versioning using the format MAJOR.MINOR.PATCH, under the per-document rule in the Version numbering section of [`governance/specification-ingestion.md`](specification-ingestion.md) (major = breaking, minor = additive, patch = correction):

| Version Component | When Incremented | Example |
| --- | --- | --- |
| MAJOR (x.0.0) | Breaking change: a change to scope, obligations, governance structure, or requirements that removes, reverses, or invalidates content or a requirement that existing documents or adopters rely on | 1.0.0 → 2.0.0 |
| MINOR (x.y.0) | Additive change: a substantive addition, a structural change that breaks nothing, or a revision that adds a requirement or permission while leaving existing content valid | 1.0.0 → 1.1.0 |
| PATCH (x.y.z) | Correction: a typographical correction, formatting fix, broken link update, minor reference correction, or clarification that changes no requirement | 1.0.0 → 1.0.1 |

The Change management section of the [library charter](charter-governance-library.md) also allows the non-substantive changes that it lists without a version increment.

### 6.2 Change approval requirements

6.2.1 All version increments, including patch fixes, require sign-off from the document's approving authority before publication.

6.2.2 A change that is material to scope, obligations, governance structure, or key requirements additionally requires ERC notification (and ERC approval where it relates to a policy-level or framework-level document), whichever version component it increments. The [privacy policy](../privacy/policy-privacy-and-data-governance.md) is the one exception: Executive Management has the last word on such a change. The ERC is informed and may object in writing, and Executive Management answers in writing; ERC approval is not needed.

### 6.3 Version history

6.3.1 The version and lifecycle log (section 6.3.2) records the version number, date, nature of change, and approving authority for each revision of a document.

6.3.2 The GRC Programme Manager maintains a central version and lifecycle log for cross-document tracking of versions, triggered reviews (section 5.2.4), and retirements (sections 6.4 and 12). The log is separate from the document index register ([`governance/register-document-index-and-classification.md`](register-document-index-and-classification.md)), which is the authoritative index for active documents.

### 6.4 Retired documents

6.4.1 Superseded and Retired are separate states in the Document lifecycle section of the [library charter](charter-governance-library.md). A superseded document is first marked as superseded; it is retired when it is removed from the active document index (section 12.2). Retired documents must be:

- Marked with the `**Status:** Superseded` lifecycle line in its metadata (Classification stays Public), with a cross-reference to the superseding document recorded in the version and lifecycle log (section 6.3.2)
- Archived in the designated document archive location with read-only access
- Cross-referenced from the superseding document with the retirement date
- Not deleted: archived copies must be retained per the Records Retention and Destruction Standard

---

## 7. Policy owner attestation

### 7.1 Annual attestation requirement

7.1.1 Every document owner must complete an annual attestation for each document they own, confirming one of these:

- The document remains current and no changes are required;
- A minor update is required and is described; or
- A material change is required and a change request is submitted to the GRC Programme Manager

7.1.2 Attestation is due by 31 January of each year, covering documents as they stand on 1 January.

### 7.2 Missing attestation

7.2.1 Where a document owner fails to submit an attestation by 31 January, the GRC Programme Manager will treat the absence as a change-request trigger and initiate a review of the document.

7.2.2 The GRC Programme Manager will escalate missing attestations to the CISO and the relevant domain approver (the role that section 3 suggests for the document's domain, or the equivalent role the adopting organization names) by 7 February.

7.2.3 Persistent non-attestation will be reported to the ERC as a governance gap in the annual GRC programme report.

### 7.3 Records retention

7.3.1 Attestation records must be retained for the period that the compliance attestations row of the [Data Retention Schedule](register-data-retention-schedule.md) sets. They constitute evidence of governance oversight for audit and regulatory purposes.

7.3.2 Records must be stored in the approved records management system with access restricted to the GRC Programme Manager, CISO, and Internal Audit.

---

## 8. Control testing schedule

### 8.1 Schedule maintenance

8.1.1 The GRC Programme Manager maintains a rolling 12-month control testing schedule. The schedule is the Control Testing Calendar of the [Control Testing Procedure](../compliance/procedure-control-testing.md) and is published at the start of each year (Q1).

8.1.2 The schedule assigns each testable control a test frequency, responsible tester, test method (automated or manual), and target completion date.

### 8.2 Testing frequencies

| Control Domain | Minimum Test Frequency |
| --- | --- |
| CSA CCM v4.1 controls | Quarterly |
| COBIT 2019 processes | Annually |
| ISO/IEC 27001:2022 Annex A controls | Annually (or more frequently for high-risk and critical-risk controls as determined by the CISO) |
| Regulatory compliance controls | Per applicable regulatory cadence |

Section 1.3 of the [Control Testing Procedure](../compliance/procedure-control-testing.md) also sets a minimum frequency by residual risk, for example semi-annually for a high-risk control with a prior-year deficiency that is open or recently closed. Where the two differ, the more frequent test applies.

### 8.3 Results recording

8.3.1 All control test results, pass, fail, or exception, must be recorded in the Control Testing Register (section 7 of the [Control Testing Procedure](../compliance/procedure-control-testing.md)).

8.3.2 Failed control tests (result Deficiency or Material Weakness) must generate a CAPA in accordance with the CAPA Procedure within 5 business days of the test result being confirmed; under section 2.3 of [`compliance/procedure-capa.md`](../compliance/procedure-capa.md), the GRC Programme Manager is responsible for "Assigning CAPA IDs and recording new entries within 2 business days of receiving a finding or nonconformity report". Both limits hold, and the earlier one counts: whoever confirms the result reports it early enough for the entry to be made within the 5 business days.

8.3.3 The GRC Programme Manager will report overdue control tests to the CISO as part of the quarterly metrics report.

---

## 9. Quarterly GRC metrics reporting

### 9.1 Purpose and audience

9.1.1 The GRC Programme Manager produces a quarterly GRC metrics report for the CISO and Chief Risk Officer. The report provides a concise, data-driven view of the health of the GRC programme across all domains.

9.1.2 The quarterly report is used by the CISO and Chief Risk Officer to identify trends, prioritize resources, and escalate material issues to the ERC.

9.1.3 The ERC also receives quarterly reports that other library documents set, including:

- The quarterly CAPA status report for the ERC, which the GRC Programme Manager prepares under section 2.3 of [`compliance/procedure-capa.md`](../compliance/procedure-capa.md); under section 2.1 of that procedure, the CISO reports CAPA programme status to the ERC on a quarterly basis.
- The Audit and CAPA Performance Report (audience: Chief Compliance Officer, Internal Audit, ERC), as the Reporting audiences section of [`governance/framework-metrics-monitoring-and-performance-reporting.md`](framework-metrics-monitoring-and-performance-reporting.md) sets it.
- The Governance Status Report (audience: ERC, CIO, CISO), as the Performance reporting section of [`governance/framework-governance-performance-and-improvement.md`](framework-governance-performance-and-improvement.md) sets it.

9.1.4 The board is informed through the consolidated risk reporting to the Board Risk Committee, at least quarterly, that section 4.8 of the [Enterprise Governance and Risk Management Policy](../risk/policy-enterprise-governance-and-risk-management.md) sets. Where one of these laws applies, the management or governing body that the law names also receives:

- regular reports on the status of network and information security, on the basis of the compliance reviews (Implementing Regulation (EU) 2024/2690, Annex, point 2.2.1);
- at least yearly, the report of senior ICT staff on the findings from resilience testing and incidents, with recommendations (Regulation (EU) 2022/2554 (DORA), Article 13(5)); and
- at least annually, the written report of the CISO on the cybersecurity programme (23 NYCRR 500.4(b)).

### 9.2 Report contents

Each quarterly report must include the following:

| Section | Content |
| --- | --- |
| Executive summary | 1 to 2 paragraph summary of programme health; material changes since last quarter |
| Domain status table | Per-domain summary (see template in Section 9.3) |
| Open gaps | Count of open control gaps by domain and severity; comparison with prior quarter |
| CAPA status | Open CAPAs, overdue CAPAs, CAPAs closed in the quarter and, on a line of its own, "Open, risk accepted": findings and CAPAs whose risk is accepted. They are not overdue while the acceptance runs, and count as overdue again when it ends (section 7.4 of [`compliance/procedure-capa.md`](../compliance/procedure-capa.md)) |
| Overdue control tests | List of controls not tested within the required frequency |
| Regulatory change log | New or amended regulations identified in the quarter; affected documents flagged |
| New and updated documents | Documents added or revised in the quarter; version changes noted |

### 9.3 Domain status metrics template

| Domain | Open Gaps | Overdue Tests | CAPA Count | Regulatory Changes | Status |
| --- | --- | --- | --- | --- | --- |
| Governance | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Risk | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Compliance | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Information Security | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Privacy | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| AI Governance | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Resilience | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Supply Chain | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| IT Operations | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Development Security | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Architecture | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |
| Crypto-Asset Governance | [n] | [n] | [n] | [n] | Compliant / At Risk / Non-Compliant |

Each metric in this template must carry, before it is published in a quarterly report, the fields that the Metric quality requirements section of [`governance/framework-metrics-monitoring-and-performance-reporting.md`](framework-metrics-monitoring-and-performance-reporting.md) requires: a defined owner (role title), a data source and collection method, a calculation rule and units, a target or threshold, a review frequency, and a defined escalation trigger. As that framework states, a metric without these fields must not be published in governance reports.

**Status definitions:**
- **Compliant:** No material gaps; all controls tested within cadence; no overdue CAPAs
- **At Risk:** One or more open gaps, overdue tests, or overdue CAPAs; CAPAs in progress; no critical non-compliance
- **Non-Compliant:** Any one of these: critical gap confirmed; regulatory obligation at risk; overdue CAPA unresolved beyond 90 days, except a CAPA classified Low or Observation, which is no nonconformity (section 5.4 of [`compliance/procedure-capa.md`](../compliance/procedure-capa.md)) and counts for At Risk

In all three definitions, a CAPA is not overdue while the acceptance of its risk runs (section 7.4 of that procedure). It stays an open gap, so the domain is At Risk at least.

Where more than one status fits, the more severe one applies.

---

## 10. Risk treatment status updates

### 10.1 Quarterly risk register review

10.1.1 The risk register is reviewed and updated quarterly by the GRC Programme Manager in conjunction with risk owners across all domains.

10.1.2 Each quarterly review assesses:

- Progress of active risk treatment plans
- Whether the target risk rating has been achieved or the timeline requires adjustment
- Any new or emerging risks identified since the last review
- Risks where the residual risk level has changed materially

### 10.2 Risk owner accountability

10.2.1 Risk owners are responsible for reporting treatment progress to the GRC Programme Manager before each quarterly review.

10.2.2 Where a treatment plan is overdue or the risk owner cannot be identified, the GRC Programme Manager escalates to the Chief Risk Officer.

10.2.3 The quarterly review in section 10.1 does not replace the cadences in sections 8.1 and 8.2 of [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md): under section 8.1, Critical risks (score 17 to 25) are reviewed monthly by the Risk Owner and reported to the ERC; under section 8.2, material changes in risk posture or new critical risks are escalated to the ERC outside the regular cycle within five business days of identification.

### 10.3 Residual risk acceptance

10.3.1 Where a risk treatment plan is concluded and a residual risk remains above the organization's risk appetite threshold, the residual risk must be formally accepted in writing by the authority the canonical acceptance chain assigns to the risk's severity (Executive Committee or Board Risk Committee for High or Critical residual risk; see [`governance/policy-exception-and-risk-acceptance-management.md`](policy-exception-and-risk-acceptance-management.md)).

10.3.2 Written risk acceptance records are retained as evidence of informed decision-making. They are retained for 7 years and referenced in the risk register.

10.3.3 Residual risks accepted at Executive Committee or Board Risk Committee level are reported in the annual GRC programme report.

---

## 11. ERC governance reporting

### 11.1 Annual GRC programme report

11.1.1 The annual GRC programme report is the primary governance artefact submitted to the ERC. It is submitted by 31 March each year and covers the preceding calendar year.

11.1.2 The report must include the following sections:

| Section | Content |
| --- | --- |
| Executive Summary | Overall programme health assessment; key achievements; material risks or gaps |
| Programme Scorecard | Domain-by-domain status (Compliant / At Risk / Non-Compliant) with trend indicators vs prior year |
| Regulatory Change Log | Regulatory and framework changes in the period; impact on GRC library assessed |
| Open Gaps and CAPA Status | Summary of open control gaps; CAPA progress; overdue items highlighted; findings that are open with an accepted risk, on a line of their own; and the CAPA input to the annual management review that section 11.2 of [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) lists |
| Attestation Gaps and Accepted Risks | Persistent non-attestation (section 7.2.3); residual risks accepted at Executive Committee or Board Risk Committee level (section 10.3.3) |
| Material Incidents | Incidents that triggered GRC library reviews or revealed control gaps |
| Upcoming Review Priorities | Documents due for major revision; regulatory changes anticipated; domains requiring resource focus |
| Resource Requirements | Staff, tooling, and budget requirements for the upcoming programme year |
| Digital Trust Index | The annual Digital Trust Index (DTI), scored by the GRC Programme Manager and reviewed by the ERC, and the GRC programme KPI categories that feed the annual programme report, as [`governance/register-digital-trust-and-assurance-metrics.md`](register-digital-trust-and-assurance-metrics.md) sets them |

### 11.2 ERC approval

11.2.1 The ERC reviews the annual GRC programme report at its April session and provides one of the following outcomes:

- Approved: report accepted; all proposed changes approved
- Approved with conditions: report accepted subject to specified modifications or additional actions
- Deferred: additional information required; re-submission within 30 days

11.2.2 ERC approval of material policy or framework changes is a prerequisite for publication of those changes in the GRC library, except changes to the privacy policy (section 6.2.2).

11.2.3 The GRC Programme Manager records the ERC outcome and publishes approved changes no later than 30 April. Changes that the ERC approves only on re-submission after a deferral are published after that approval instead.

---

## 12. Document retirement and archival

12.1 A document goes through the retirement process below when it is superseded by a new or revised document, when the organizational obligation it addressed no longer exists, or when directed by the ERC. It is retired once it is removed from the active document index (section 6.4.1).

12.2 Retirement process:

| Step | Action | Responsible Party |
| --- | --- | --- |
| 1 | Mark the document with the `**Status:** Superseded` metadata lifecycle line; record the retirement date and superseding-document reference in the version and lifecycle log (section 6.3.2); ask the owner of the organization's active document index (for the canonical library, the document index register of section 12.5) to remove the document from it | GRC Programme Manager |
| 2 | Update the superseding document to include a reference to the retired document and retirement date | GRC Programme Manager |
| 3 | Move the retired document to the designated document archive; set access to read-only | GRC Programme Manager |
| 4 | Notify all document owners and domain approvers (the roles that section 3 suggests, or the equivalent roles the adopting organization names) of the retirement | GRC Programme Manager |
| 5 | Confirm no active compliance obligations reference the retired document; if they do, ensure that the superseding document addresses them | GRC Programme Manager / Domain Approver for the retired document's domain (section 3) |

12.3 Physical copies of retired documents, where they exist, must be securely destroyed via cross-cut shredding or equivalent, once the hold check in section 8 of the [Records Retention and Destruction Standard](standard-records-retention-and-destruction.md) confirms that no hold or investigation applies.

12.4 Digital archived records of retired documents must be retained in accordance with the Records Retention and Destruction Standard. Retired documents are not deleted.

12.5 The document index register ([`governance/register-document-index-and-classification.md`](register-document-index-and-classification.md)) is the authoritative index for active documents in the GRC library. A retired document is removed from that index (for the canonical library, the Document lifecycle section of the [library charter](charter-governance-library.md) sets the same rule); the version and lifecycle log (section 6.3.2) records the retirement date and superseding-document reference.

---

## 13. Framework alignment

| Framework | Reference | Alignment |
| --- | --- | --- |
| ISO 37301:2021 | §9.1 Monitoring, measurement, analysis, and evaluation | Quarterly metrics reporting, control testing schedule, and attestation requirements |
| ISO 37301:2021 | §9.2 Internal audit | Internal Audit's independent assessment of the GRC programme management process (section 3) |
| ISO 37301:2021 | §9.3 Management review | Annual ERC review and GRC programme report |
| ISO/IEC 27001:2022 | §9.3 Management review | Annual GRC programme report, ERC review outcomes, and ERC approval process |
| ISO/IEC 27001:2022 | §10.1 Continual improvement; §10.2 Nonconformity and corrective action | CAPA process integration; triggered reviews; version control |
| ISO 31000:2018 | §6.6 Monitoring and review | Risk register quarterly review; risk treatment status updates; residual risk acceptance |
| ISO 31000:2018 | §6.5 Risk treatment | Treatment plan tracking and risk owner accountability |
| COBIT 2019 | APO01 Managed I&T Management Framework | Programme management governance, roles and responsibilities, document lifecycle |
| COBIT 2019 | APO12 Managed Risk | Risk treatment status updates; ERC reporting; quarterly risk register reviews |
| COBIT 2019 | APO14 Managed Data | Records retention requirements for attestation evidence |
| NIST CSF 2.0 | GV.OV (Oversight) | ERC governance reporting and programme scorecard |
| NIST CSF 2.0 | GV.RM (Risk Management Strategy) | Residual risk acceptance and quarterly risk review |

---

**End of Document**
