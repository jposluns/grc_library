# Data Subject Access Request Workflow Template

**Document Title:** Data Subject Access Request Workflow Template\
**Document Type:** Template\
**Version:** 2.1.0\
**Date:** 2026-12-31\
**Owner:** Data Protection Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/procedure-data-subject-rights-management.md`](procedure-data-subject-rights-management.md), [`privacy/policy-privacy-and-data-governance.md`](policy-privacy-and-data-governance.md), [`privacy/template-record-of-processing-activities.md`](template-record-of-processing-activities.md), [`privacy/annex-privacy-jurisdiction-index.md`](annex-privacy-jurisdiction-index.md), [`security/standard-data-classification-and-handling.md`](../security/standard-data-classification-and-handling.md)\
**Classification:** Public\
**Category:** Privacy\
**Review Frequency:** Annual and upon material privacy, jurisdictional, or system-of-record change\
**Repository Path:** [`privacy/template-dsar-workflow.md`](template-dsar-workflow.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This template defines an operational workflow for handling Data Subject Access Requests (DSARs) and equivalent rights requests under GDPR, UK GDPR, LGPD, PIPEDA, PIPL, CCPA, and similar regimes. It complements the Data Subject Rights Management Procedure by providing the request-record structure, the stage gates, an operational rendering of the identity verification ladder the procedure's Section 4.2 defines and governs, and the response artefact format that the procedure relies on. Adopting organizations populate the placeholders, configure their own systems of record, and integrate the workflow with their case-management tooling.

---

## Scope

This template covers all data subject rights requests, including but not limited to: access, rectification, erasure, restriction, portability, objection, withdrawal of consent, automated-decision-making review, complaint, and access to safeguards. It applies whether the request arrives via web form, email, postal mail, social channel, regulator, legal representative, or in-product channel.

---

## Request lifecycle

The workflow has seven stages. Each stage has defined inputs, outputs, owners, and SLAs. The per-stage SLAs are ceilings: where a request falls under a statutory window measured in hours from receipt (for example Indonesia's 3 x 24-hour windows in Stage 4), every stage runs inside that window in calendar hours, including weekends and holidays, and stages run in parallel where needed to meet it.

### Stage 1: Intake

| Item | Value |
| --- | --- |
| Trigger | Any inbound communication that purports to exercise a data subject right |
| Owner | Privacy team intake desk |
| Inputs | Request body, sender contact, evidence attached, channel |
| Outputs | Request record created with a unique identifier; receipt acknowledgement sent within one business day, which confirms the receipt and states the estimated response timeframe and any verification requirements still outstanding (section 5, item 7, of the governing procedure) |
| SLA | Acknowledge within 1 business day. Restriction-of-processing requests additionally carry the governing procedure's 72-hour calendar ceiling on the receipt acknowledgement, which binds over weekends and holidays |
| Quality gates | Channel logged; locale set; jurisdiction inferred; right-category classified |

### Stage 2: Identity verification

| Item | Value |
| --- | --- |
| Owner | Privacy team |
| Inputs | Submitter contact, claim of identity, available authentication signals |
| Outputs | Verification record at one of the three verification levels (Standard, Enhanced, Re-verification) defined by [`privacy/procedure-data-subject-rights-management.md`](procedure-data-subject-rights-management.md) Section 4.2, which governs; the table below operationalizes that ladder |
| SLA | Initial verification attempt within 3 business days of intake; a request whose identity cannot be verified within 10 business days is suspended per the governing procedure |
| Quality gates | Verification record stored with the request; collection of any additional identifier limited to the minimum required to confirm identity |

| Verification level | When applied | Verification method |
| --- | --- | --- |
| Standard | General access, correction, or deletion requests for low-sensitivity data categories | A match with what the organization already holds: account login (an authenticated session on the system of record); confirmation of account details or employment record; or two independently verifiable data points, one of which may be a verification token confirmed via a registered channel the controller controls. Government-issued photo ID only where reasonable doubts remain and no less intrusive means settles them |
| Enhanced | Requests involving health, financial, or biometric data; requests with indications of identity fraud; requests from authorized third parties acting on behalf of the data subject; high-impact actions asserted through an unauthenticated channel (erasure, portability of a comprehensive data set, ADM review) | As in the Standard row plus a second check, for example multi-factor login or a code sent to a contact channel on file; photo ID on the same condition. Third-party requestors: written authorization signed by the data subject, or proof of another legal authority to act; notarization only where the applicable law allows the organization to ask for it. For the unauthenticated high-impact cases, the evidence is additionally reviewed by a second Privacy team member |
| Re-verification | Requests for the same data type made within 12 months of a prior request | Standard verification unless circumstances indicate heightened risk |

An objection to direct marketing (the marketing stops at once), a Colorado request for more information after an adverse outcome of covered ADMT (answered within 15 days; 4 CCR 904-6, Rules 7.6 and 8.5(I)), and requests that do not require a verifiable consumer request, the CCPA / CPRA rights to opt out of sale or sharing, to limit sensitive personal information, and to opt out of ADMT (11 CCR sections 7026, 7027, 7221), skip this identity-verification stage and proceed to Stage 3 (scope definition) and fulfilment; a request to access ADMT instead requires the heightened Article 5 standard (a reasonably high degree of certainty for non-accountholders, 11 CCR s. 7062(c); password-protected-account verification, s. 7061).

If identity cannot be verified within 10 business days, the request is suspended (not closed). Suspension marks case status only: in every country, the periods of the law keep running unless that law itself says otherwise (Section 4.2 of the governing procedure). For CCPA / CPRA requests, the section 7021(b) clock runs from receipt regardless of verification time. The same applies to Indonesia's 3 x 24-hour windows, which run from receipt: verification does not pause them, and the request is verified and fulfilled, or refused on a lawful ground, within the window. Every refusal goes through Stages 5 and 6. The data subject is notified of the outstanding verification requirement and given a reasonable further period to provide acceptable evidence, per the governing procedure.

### Stage 3: Scope definition

| Item | Value |
| --- | --- |
| Owner | Privacy team with the requestor |
| Inputs | Subject's stated scope; defaults from the right category |
| Outputs | A scoped request: time range, data categories, systems involved, recipients of interest |
| SLA | Scope confirmed within 3 business days of identity verification; the first scope is set at triage (section 5, item 5, of the governing procedure). Neither time extends a period of the law |
| Quality gates | Scope is no broader than the subject's request; clarifying questions are limited to the minimum required |

### Stage 4: Search and assembly

| Item | Value |
| --- | --- |
| Owner | Each system-of-record steward; Privacy team coordinates |
| Inputs | Scoped request; mapping of personal data to systems from the ROPA |
| Outputs | Per-system extracts; aggregated assembly record; provenance per item |
| SLA | Per the right's regulatory window: one month from receipt of the request under the GDPR (Art. 12(3): "within one month of receipt of the request"), extendable by two further months for complex or numerous requests with documented reason and subject notification within the first month; under the UK GDPR, one month beginning with the relevant time, the latest of receipt of the request, receipt of any identity information requested under Art. 12(6), and payment of any Art. 12(5) fee (Art. 12A(1) and (2)), extendable by two further months where necessary by reason of the complexity or number of requests with notice and reasons within the first month (Art. 12A(3) and (4)), and for an access request, the period from the day the controller asks for further information it reasonably requires to identify the information or processing activities to which the request relates to the day it receives that information does not count towards the applicable time period or the period for giving the extension notice (Art. 12A(5)) (see the governing procedure's Section 3 rights table); 45 days under the CCPA / CPRA for know, access, delete, and correct requests (11 CCR s. 7021), extendable once by an additional 45 days with notice within the first 45-day period, while an opt-out of sale/sharing (s. 7026(f)), a limit of sensitive personal information (s. 7027(g)), and an ADMT opt-out submitted after processing has begun (s. 7221(n)) each carry a 15-business-day ceiling, while an ADMT opt-out submitted before processing has begun requires the business not to initiate that processing (s. 7221(m)); 30 days under PIPEDA; confirmation and access under Brazil's LGPD, Art. 19 (immediately in simplified format, or within 15 days by complete declaration); 20 business days for an ARCO determination under Mexico's LFPDPPP (Arts. 2(VIII) and 31); 3 x 24 hours from receipt under Indonesia's UU PDP for correction, access, stopping processing after consent is withdrawn, and delay or restriction (Arts. 30(1), 32(2), 40(2), 41(1)). Where more than one regime applies to a request, run the strictest (shortest) applicable window |
| Quality gates | Each system queried with the subject identifier; null returns recorded explicitly; backups and cold storage always included (Section 6.1 of the governing procedure); embeddings, vector stores, AI training data, and derived datasets considered |

### Stage 5: Redaction and exception handling

| Item | Value |
| --- | --- |
| Owner | Privacy team with Legal Counsel |
| Inputs | Assembled data set, exception rules per jurisdiction |
| Outputs | Redacted output set with rationale for each redaction; exemption decisions logged; for a denial in whole or in part, the grounds with the legal provision, the written concurrence, and the written sign-off |
| SLA | Within stage 4 SLA |
| Quality gates | Personal data of third parties is redacted unless disclosure is lawful; legally privileged or trade-secret content is excepted with rationale; exception rationale is reviewable on request by the supervisory authority |
| Approvals before a denial | The Data Protection Officer documents the grounds. Legal Counsel concurs in writing or, where Legal Counsel is away or has not decided, the substitute does. The Data Protection Officer then signs off in writing. No denial, in whole or in part, goes out before all three (section 7.3 of the governing procedure) |

### Stage 6: Response delivery

| Item | Value |
| --- | --- |
| Owner | Privacy team |
| Inputs | Redacted output set, response template per right and per jurisdiction |
| Outputs | Response delivered through a secure channel; subject confirmation requested |
| Content of an access answer | All the information in the scope column of the access row in section 3 of the governing procedure, with a copy of the data (GDPR and UK GDPR Art. 15(1) to (3)); for the other rights, the response format in its section 6.4 |
| Notice of a denial | In writing: the specific grounds, as far as they may be told, the right to complain to the supervisory authority, and the judicial and other remedies that the law gives (section 7.3, item 4, of the governing procedure) |
| SLA | Within the regulatory window; a notice of a denial within the time in section 7.3, item 4, of the governing procedure, which under the GDPR is one month from receipt without extension |
| Quality gates | Channel security appropriate to the data classification; delivery evidence retained; subject confirmation logged when received |

### Stage 7: Closure and audit trail

| Item | Value |
| --- | --- |
| Owner | Privacy team |
| Inputs | Delivered response, any follow-up correspondence |
| Before closure: recipients | After a correction, a deletion, or a restriction, the recipients are told as section 6.5 of the governing procedure sets. The record says who was told and when, or why this was impossible or involved disproportionate effort |
| Before closure: data after a refusal | Under PIPEDA (s. 8(8)) and the Quebec private-sector Act (s. 36), the information that was asked for is kept until the recourses are exhausted. The Data Protection Officer has it recorded like a hold at once and confirms in writing when this ends (section 5.2, item 4, of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md)) |
| Outputs | Closure record with the closure approval of the Data Protection Officer (section 9.3 of the governing procedure); metrics updated |
| SLA | Within 5 business days of last subject contact, or at the regulatory deadline if no further contact occurs |
| Quality gates | Audit trail is complete: intake, verification, scope, search, redactions, any denial with its concurrence and sign-off, delivery, recipients told, closure approval |

---

## Request record minimum fields

| Field | Description |
| --- | --- |
| Request ID | Unique identifier |
| Right category | Access, rectification, erasure, restriction, portability, objection, consent withdrawal, ADM review, opt-out of sale or sharing (CCPA), limit sensitive PI (CCPA), opt-out of ADMT (CCPA), access ADMT (CCPA), complaint, safeguards access, other |
| Jurisdiction | Applicable regime per the subject's residency and processing context |
| Channel | Web form, email, postal, social, regulator, legal representative, in-product |
| Intake timestamp (UTC) | |
| Acknowledgement timestamp (UTC) | |
| Identity verification level | Standard, Enhanced, Re-verification (per the governing procedure Section 4.2) |
| Identity verification mechanism | Account login; account or employment confirmation; paired data points (a registered-channel token counts as one of the two); second check; photo ID, with the reason why it was necessary; third-party authorization or other proof of authority; none (request exempt from verification) |
| Verification requirement | Verifiable consumer request required (know / access / delete / correct; access ADMT under Article 5 to a heightened standard per 11 CCR ss. 7222(e), 7061-7062, reaching a reasonably high degree of certainty for non-accountholders (s. 7062(c))) OR no verifiable consumer request required (opt-out of sale or sharing s. 7026, limit sensitive PI s. 7027, opt-out of ADMT s. 7221(f)) OR exempt from verification for another reason (objection to direct marketing; Colorado request for more information, 4 CCR 904-6, Rule 8.5(I)) |
| Scope | Time range, data categories, systems, recipients of interest |
| Systems searched | List of systems queried; per-system result (data found, null, refused with rationale) |
| Redactions applied | Count and rationale categories |
| Exception decisions | Right-specific exceptions invoked, with rationale |
| Denial | In whole or in part; grounds with the legal provision; who concurred in writing (Legal Counsel or the substitute) and when; date of the Data Protection Officer's sign-off; date and content of the notice to the person |
| Copy of the response | The response as delivered to the person |
| Recipients told | For a correction, a deletion, or a restriction: who was told and when, or why this was impossible or involved disproportionate effort |
| Data kept after a refusal | Where the law asks for it: what is kept, since when, and the written confirmation that the recourses are exhausted |
| Delivery channel | Secure download, secure email, postal, in-product, regulator |
| Delivery timestamp (UTC) | |
| Confirmation of receipt | Where requested or required |
| Closure approval | By the Data Protection Officer, with the date |
| Closure timestamp (UTC) | |
| Time to acknowledgement | Hours |
| Time to delivery | Calendar days, or hours for a request under a clock measured in hours |
| Extension invoked | Yes or no; rationale; subject notification date |
| Appeal initiated | Yes or no; who answers it (section 7.3 of the governing procedure); outcome reference |
| Supervisory authority complaint reference | If a complaint follows |

---

## Metrics

| Metric | Definition | Target |
| --- | --- | --- |
| Acknowledgement adherence | Percentage of requests acknowledged within 1 business day | At least 99% |
| Delivery within regulatory window | Percentage of requests with response delivered before the applicable deadline | 100% |
| Extension rate | Percentage of requests requiring extension | Trend-monitored |
| Appeals filed | Count of appeals initiated by subjects | Trend-monitored |
| Supervisory authority complaints | Count of complaints lodged with regulators that reference the organization | Trend-monitored |
| First-pass identity verification rate | Percentage of requests where identity is verified at the appropriate verification level on the first attempt | At least 90% |

---

## Operating expectations

1. The DSAR record is the single authoritative trail for each request. No off-record handling.
2. Privacy team rotates the on-call intake role to maintain a 1-business-day acknowledgement SLA across timezones.
3. Each system of record listed in the ROPA has a designated steward with a documented response time commitment for DSAR queries.
4. Backups and cold storage are always within scope of search (Section 6.1 of the governing procedure). Embeddings, vector stores, and AI training data are within scope unless excluded by a documented technical impossibility analysis.
5. Volume spikes that threaten the SLA are escalated to the Data Protection Officer with a documented mitigation plan.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| GDPR | Articles 12 to 23 | Data subject rights |
| UK GDPR | Articles 12 to 23 | Equivalent rights |
| LGPD | Articles 17 to 22 | Subject rights |
| CPPA (lapsed, not in force) | Sections 63 and 71 (lapsed with Bill C-27) | Access (s. 63; automated-decision explanation at s. 63(3)-(4)) and amendment (s. 71) |
| PIPL | Articles 44 to 50 | Personal information subject rights |
| CCPA / CPRA | Cal. Civ. Code ss. 1798.100-1798.135; CCPA Regs 11 CCR s. 7021 (request-handling timelines), ss. 7221-7222 (ADMT opt-out and access) | Consumer rights, including the request timelines and the automated-decision-making rights |
| ISO/IEC 27701:2025 | Annex A.1.3.2 to A.1.3.11, A.2.3.2 | Data subject rights |
| NIST Privacy Framework | CT.PO-P3 | Individual rights and choices |

---

## Limitations

This template is a CC BY-SA 4.0 baseline. Adopting organizations must integrate the workflow with their own case-management system, populate per-system search procedures, document jurisdictional exceptions, and validate response windows against the specific regimes applicable to each request. The template is not legal advice.

---

**End of Document**
