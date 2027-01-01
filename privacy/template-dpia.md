# DPIA (Data Protection Impact Assessment) Template

**Document Title:** DPIA (Data Protection Impact Assessment) Template\
**Document Type:** Template\
**Version:** 1.2.1\
**Date:** 2027-01-01\
**Owner:** Data Protection Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](procedure-privacy-impact-and-cross-border-transfer.md), [`privacy/policy-privacy-and-data-governance.md`](policy-privacy-and-data-governance.md), [`privacy/template-record-of-processing-activities.md`](template-record-of-processing-activities.md), [`privacy/register-automated-decision-making.md`](register-automated-decision-making.md), [`privacy/framework-childrens-data.md`](framework-childrens-data.md), [`ai/procedure-ai-system-impact-assessment.md`](../ai/procedure-ai-system-impact-assessment.md)\
**Classification:** Public\
**Category:** Privacy\
**Review Frequency:** Annual and upon material processing, jurisdiction, or regulatory change\
**Repository Path:** [`privacy/template-dpia.md`](template-dpia.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This template defines the structure of a Data Protection Impact Assessment (DPIA) sufficient to evidence the controller's obligations under Article 35 of the GDPR and of the UK GDPR. It also serves the assessments that other laws ask for on triggers of their own: PIPL Articles 55 and 56 (China), sections 3.3 and 17 of Quebec's private sector act (Canada, CQLR c. P-39.1, as amended by Law 25), section 28 of Ontario's Municipal Freedom of Information and Protection of Privacy Act (MFIPPA) and section 38 of its Freedom of Information and Protection of Privacy Act (FIPPA), and the report that the Brazilian authority can ask for under LGPD Article 38. For a high-risk AI system under the EU AI Act, it records how the deployer uses the provider's information for the DPIA (Article 26(9)). The template provides three working checklists that operationalize the Article 35 framework:

1. The Article 35(1) trigger checklist (when a DPIA is required), with the triggers in other laws.
2. The EDPB WP248 nine-criteria framework (the indicators that, when two or more apply, signal high risk requiring a DPIA).
3. The Article 35(7) content checklist (what a complete DPIA must contain).

A populated DPIA is operationally sensitive material and must not be published in this public repository. Adopting organizations populate the template internally, classify it under the organization's information classification scheme, and retain it per the retention requirements of the operative procedure.

This template addresses Data Protection Impact Assessments and the assessments of other laws in Section 1. Transfer Impact Assessments (TIAs), for transfers that rely on a tool under GDPR Article 46, are out of scope and are addressed by a separate template ([`privacy/template-transfer-impact-assessment.md`](template-transfer-impact-assessment.md)); see [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](procedure-privacy-impact-and-cross-border-transfer.md) Step 4 for the controlling procedure. That separate template does not cover the assessments that PIPL Article 55(4) and section 17 of Quebec's act require before personal information goes abroad or outside Quebec: record these here, in a cross-border-transfer limb (Section 3).

---

## Scope

This template applies wherever the organization, acting as a controller (or as a joint controller jointly with another party), proposes to carry out, or has carried out, processing that is likely to result in a high risk to the rights and freedoms of natural persons, or that meets a trigger in another law (Section 1). It applies before processing begins (the prior-assessment rule of Article 35(1)) and on each material change to the processing operation.

Where the processing involves an AI system, this template is used together with the AI System Impact Assessment Procedure (see [`ai/procedure-ai-system-impact-assessment.md`](../ai/procedure-ai-system-impact-assessment.md)); the DPIA addresses the data protection limb and the AI System Impact Assessment addresses the AI-specific limb. The two assessments share evidence and reference each other. The [Integrated AI and Privacy Assessment Procedure](../ai/procedure-integrated-ai-and-privacy-assessment.md) is the router that determines, for a system in scope of more than one regime, which of the DPIA, the AI System Impact Assessment, and the EU AI Act Article 27 fundamental rights impact assessment (FRIA) are required and how they compose; where a FRIA is triggered it does not substitute for this DPIA, and where this DPIA already meets an obligation of Article 27, the deployer may cross-reference its relevant sections, or include its relevant parts, in the FRIA (Article 27(4), as amended by Regulation (EU) 2026/1744).

---

## How to use this template

1. Begin with the Article 35(1) trigger checklist (Section 1), including the triggers in other laws. If any explicit trigger applies, a DPIA, or the assessment that the other law names, is required.
2. If no Article 35(3) trigger applies, work through the EDPB WP248 nine-criteria framework (Section 2). When two or more criteria apply, a DPIA is required. When one criterion applies, a DPIA may still be appropriate; document the rationale for the decision either way.
3. If a DPIA is required, complete the Article 35(7) content checklist (Section 3) for the processing operation.
4. Seek the advice of the Data Protection Officer while the DPIA is carried out (Article 35(2)). Submit the completed DPIA to the Data Protection Officer for review per the operative procedure.
5. Where the residual risk after mitigation remains high, consult the supervisory authority under Article 36 prior to commencing the processing.
6. Record the DPIA reference identifier in the Record of Processing Activities entry for the processing operation (see [`privacy/template-record-of-processing-activities.md`](template-record-of-processing-activities.md), controller-view field "DPIA reference").

---

## Section 1. Article 35(1) trigger checklist

A DPIA must be carried out where a type of processing, in particular using new technologies, taking into account the nature, scope, context and purposes of the processing, is likely to result in a high risk to the rights and freedoms of natural persons. The following three trigger statements are explicit in Article 35(3); each, on its own, requires a DPIA.

| # | Article 35(3) trigger | Applies? (Yes / No) | Evidence or rationale |
| --- | --- | --- | --- |
| T1 | Systematic and extensive evaluation of personal aspects relating to natural persons which is based on automated processing, including profiling, and on which decisions are based that produce legal effects concerning the natural person or similarly significantly affect the natural person. (Article 35(3)(a)) | | |
| T2 | Processing on a large scale of special categories of data referred to in Article 9(1), or of personal data relating to criminal convictions and offences referred to in Article 10. (Article 35(3)(b)) | | |
| T3 | A systematic monitoring of a publicly accessible area on a large scale. (Article 35(3)(c)) | | |

In addition to the three explicit triggers, the supervisory authority of each Member State publishes a list of the kinds of processing operations which are subject to the requirement for a DPIA (Article 35(4)) and may publish a list of those for which no DPIA is required (Article 35(5)). In the United Kingdom, the Information Commission publishes these lists (UK GDPR Article 35(4) and (5)). The controller must consult the applicable supervisory authority's list before concluding that no DPIA is required.

| Supervisory authority list consulted | Date consulted | Outcome (DPIA required / Not required / Inconclusive) |
| --- | --- | --- |
| | | |

### Triggers in other laws

The UK GDPR has the same three triggers as the GDPR. The laws below have their own. Most of these triggers apply even where no high risk is likely, so the GDPR tests do not answer them. Complete each row for every law that applies to the processing. One "Yes" is enough: the assessment is then required, whatever the GDPR tests show.

| # | Law | Trigger | Applies? (Yes / No / Law does not apply) | Evidence or rationale |
| --- | --- | --- | --- | --- |
| P1 | China, PIPL Article 55(1) | Sensitive personal information is handled. | | |
| P2 | China, PIPL Article 55(2) | Personal information is used for automated decision-making. | | |
| P3 | China, PIPL Article 55(3) | The handling of personal information is entrusted to another party, or personal information is provided to another handler or made public. | | |
| P4 | China, PIPL Article 55(4) | Personal information is provided abroad. | | |
| P5 | China, PIPL Article 55(5) | Any other handling of personal information with a major influence on individuals' rights and interests. | | |
| Q1 | Quebec, CQLR c. P-39.1, section 3.3 | A project to acquire, develop, or overhaul an information system or electronic service delivery system that involves the collection, use, communication, keeping, or destruction of personal information. | | |
| Q2 | Quebec, CQLR c. P-39.1, section 17 | Personal information is communicated outside Quebec, or a person or body outside Quebec is entrusted with collecting, using, communicating, or keeping it. (Exception: a communication under section 18, first paragraph, subparagraph 7.) | | |
| O1 | Ontario, MFIPPA subsection 28(3) (municipal institutions, since 1 January 2027); FIPPA subsection 38(3) (provincial institutions, since 1 July 2025) | The institution intends to collect personal information, unless the regulations provide otherwise. | | |
| O2 | Ontario, MFIPPA subsection 28(5); FIPPA subsection 38(5) (same institutions and dates) | The institution intends a significant change to the purpose for which such information is used or disclosed, unless the regulations provide otherwise. | | |
| B1 | Brazil, LGPD Article 38 and Article 10, paragraph 3 | The authority (ANPD) has ordered an impact report on the processing operations (Article 38, the general power), or has asked for one where the processing is based on the controller's legitimate interest (Article 10, paragraph 3). The law sets no standing duty to prepare one in these articles. | | |

What these laws ask of the assessment:

- **PIPL:** the assessment comes before the handling, and the handling is recorded (Article 55). The assessment covers whether the purpose and the method are lawful, legitimate, and necessary; the influence on individuals' rights and interests, and the security risks; and whether the protective measures are lawful, effective, and suited to the risk. The report and the record are kept for at least three years (Article 56).
- **Quebec:** the person in charge of the protection of personal information is consulted from the outset of the project. Beside the assessment, the organization must also ensure that the project allows computerized personal information collected from a person to be communicated to that person in a structured, commonly used technological format. The assessment is proportionate to the sensitivity of the information, the purposes, the quantity and distribution, and the medium (section 3.3). Before a communication outside Quebec, the assessment takes into account in particular the sensitivity of the information, the purposes, the protection measures, including those in a contract, and the legal framework applicable in the State of destination, including its principles on the protection of personal information. The information may go only if the assessment shows that it would receive adequate protection, in particular in light of generally recognized principles on the protection of personal information, and under a written agreement that takes into account in particular the results of the assessment and, if applicable, the terms agreed to mitigate the risks it identified (section 17; see Step 4 of the [Privacy Impact and Cross-Border Transfer Procedure](procedure-privacy-impact-and-cross-border-transfer.md)).
- **Ontario (MFIPPA section 28; FIPPA section 38):** the written assessment is prepared before the collection, and updated before the significant change. It has ten points, listed under [Ontario: municipal institutions](../compliance/public-sector/annex-canada-public-sector-requirements.md#ontario-municipal-institutions) in the Canadian public sector annex. Section 3 has no field of its own for two of them: the position titles of those who will have access, and any limitations or restrictions on the collection, use, or disclosure. Add both under "Scope of the processing". The steps against theft, loss, and unauthorized use or disclosure are in place before the collection or, where that is not possible, within a reasonable time after it. On request, the Information and Privacy Commissioner gets access to the assessment, or a copy.
- **LGPD:** the report describes at least the types of data collected, the methodology used to collect the data and to keep them secure, and the controller's analysis of the measures, safeguards, and mechanisms that mitigate the risk (Article 38, sole paragraph).

The EU AI Act sets no trigger of its own for a DPIA: its Article 26(9) builds on GDPR Article 35. Whether a FRIA is due is a separate question, also where no DPIA is required (Article 27(1); see Scope).

---

## Section 2. EDPB WP248 nine-criteria framework

Where no Article 35(3) trigger applies on its own, the controller assesses the processing against the nine criteria set out by the (then) Article 29 Working Party in WP248 rev.01 (4 October 2017), endorsed by the European Data Protection Board (EDPB) at its first plenary meeting (25 May 2018). The criteria are indicators of high-risk processing.

The guidelines say that, in most cases, a controller can consider that processing that meets two criteria requires a DPIA, and that processing that meets only one can require one too. Where it is not clear whether a DPIA is required, they recommend carrying one out. This template sets a firm rule: where two or more criteria are met, a DPIA is required. Where only one criterion is met, the controller may still need to conduct a DPIA; the rationale must be recorded either way.

| # | EDPB WP248 criterion | Applies? (Yes / No) | Evidence or rationale |
| --- | --- | --- | --- |
| C1 | Evaluation or scoring, including profiling and predicting, especially from aspects concerning the data subject's performance at work, economic situation, health, personal preferences or interests, reliability or behaviour, location or movements. | | |
| C2 | Automated decision-making with legal or similar significant effect: processing that aims at taking decisions on data subjects producing legal effects concerning the natural person or which similarly significantly affects the natural person. | | |
| C3 | Systematic monitoring: processing used to observe, monitor or control data subjects, including data collected through networks or a systematic monitoring of a publicly accessible area. People may be unable to avoid such processing in a public space. | | |
| C4 | Sensitive data or data of a highly personal nature: includes special categories of personal data as defined in Article 9 (e.g., information about individuals' political opinions), personal data relating to criminal convictions or offences under Article 10, and personal data linked to household and private activities (such as electronic communications whose confidentiality must be protected), or data affecting the exercise of a fundamental right, or data whose disclosure clearly impacts the data subject's day-to-day life. | | |
| C5 | Data processed on a large scale: the guidelines recommend that the following factors be considered in particular when determining whether processing is carried out on a large scale: the number of data subjects concerned (either as a specific number or as a proportion of the relevant population); the volume of data and the range of different data items being processed; the duration, or permanence, of the data processing activity; the geographical extent of the processing activity. | | |
| C6 | Matching or combining datasets: for example originating from two or more data processing operations performed for different purposes and/or by different data controllers in a way that would exceed the reasonable expectations of the data subject. | | |
| C7 | Data concerning vulnerable data subjects: the processing of this type of data is a criterion because of the increased power imbalance between the data subjects and the data controller. Vulnerable data subjects include children, employees, more vulnerable segments of the population requiring special protection (mentally ill persons, asylum seekers, the elderly, patients), and any case where an imbalance in the relationship between the position of the data subject and the controller can be identified. | | |
| C8 | Innovative use or applying new technological or organizational solutions: like combining use of fingerprints and face recognition for improved physical access control. The guidelines note that the use of such technology can involve novel forms of data collection and usage, possibly with a high risk to individuals' rights and freedoms. | | |
| C9 | When the processing in itself prevents data subjects from exercising a right or using a service or a contract: this includes processing that aims at allowing, modifying or refusing data subjects' access to a service or entry into a contract. | | |

**Decision rule:**

- A trigger in Section 1 applies (Article 35(3), an entry in a supervisory-authority list, or a "Yes" under "Triggers in other laws"): DPIA, or the assessment that the other law names, required.
- Two or more criteria met: DPIA required.
- One criterion met: DPIA may be required; record the rationale and the assessor's conclusion.
- No criterion met, no Article 35(3) trigger applies, no supervisory-authority list entry applies, and no row under "Triggers in other laws" has a "Yes": DPIA not required; record the assessment, the laws that were checked, and the date. While a row for a law that applies is open, this conclusion is not available.

| Criteria met (count) | DPIA required (Yes / No) | Rationale | Assessor | Date |
| --- | --- | --- | --- | --- |
| | | | | |

---

## Section 3. Article 35(7) DPIA content checklist

Where a DPIA is required, the assessment must contain at least the four content blocks set out in Article 35(7). The controller may add further blocks (for example, a specific AI-system limb, a cross-border-transfer limb, or a children's-data limb) but must not omit any of the four mandatory blocks. Where another law requires the assessment, it also covers what that law asks for (Section 1).

### 3.1. Systematic description of the envisaged processing operations and the purposes of the processing, including, where applicable, the legitimate interest pursued by the controller (Article 35(7)(a))

| Field | Required content |
| --- | --- |
| Processing operation name and identifier | Stable identifier, cross-referenced from the Record of Processing Activities |
| Nature of the processing | What is being done with the personal data (collection, storage, analysis, disclosure, deletion) |
| Scope of the processing | The categories and volumes of data subjects, the categories and volumes of personal data, the geographical and temporal extent |
| Context of the processing | The relationship to the data subject, the data subject's reasonable expectations, the source of the data, the technologies used |
| Purposes of the processing | Each purpose stated separately; the lawful basis under Article 6 (and, where special-category data is processed, the applicable Article 9 condition) for each purpose |
| Legitimate interest (where applicable) | Where the lawful basis is Article 6(1)(f), the legitimate interest pursued and the balancing analysis |
| Joint controllers (where applicable) | Identity of any joint controller and the essence of the Article 26 arrangement |
| Processors (where applicable) | Categories of processors and the essence of the Article 28 contract |
| Data flows | Diagram or description of the flow of personal data through the processing operation, including cross-border transfers (cross-reference the cross-border data flow register) |
| Information from the AI provider (where applicable) | For a high-risk AI system under the EU AI Act: the information that the provider gives under Article 13, and how this DPIA uses it (Article 26(9); it applies from 2 December 2027 to Annex III systems and from 2 August 2028 to Annex I systems) |

### 3.2. Assessment of the necessity and proportionality of the processing operations in relation to the purposes (Article 35(7)(b))

| Field | Required content |
| --- | --- |
| Necessity | Why the processing is necessary for the stated purpose; whether the purpose could be achieved with less personal data or by less intrusive means |
| Proportionality | Whether the processing is proportionate to the purpose; whether the volume, retention, and access scope are limited to what is necessary |
| Data minimization | The data minimization measures applied (Article 5(1)(c)) |
| Purpose limitation | How the controller prevents use of the data for incompatible purposes (Article 5(1)(b)) |
| Storage limitation | The retention period and the deletion mechanism (Article 5(1)(e)); cross-reference to the data retention schedule |
| Accuracy | Measures to ensure that the data is accurate and kept up to date (Article 5(1)(d)) |
| Lawfulness, fairness, transparency | The Article 13 or 14 information provided to data subjects; the cross-reference to the privacy notice |
| Data subject rights | How the controller will give effect to the rights of access, rectification, erasure, restriction, portability, and objection (Articles 15 to 22); cross-reference to the data subject rights procedure |
| Consent (where applicable) | Where the lawful basis is consent (Article 6(1)(a), together with the Article 9(2)(a) condition for special-category data), the consent mechanism and the means of withdrawal; cross-reference to the consent management framework |
| Views of data subjects | Where appropriate, the views of data subjects or their representatives on the intended processing: who was asked, and the outcome (Article 35(9)). Where they were not asked, the reason (WP248) |
| Codes of conduct (where applicable) | Compliance of the controller or the processor with an approved code of conduct (Article 40), taken into account in the assessment (Article 35(8)) |
| Automated decisions in Quebec (where applicable) | For a decision based exclusively on automated processing: how the person is told of this, at the latest together with the decision; how the person gets, on request, the information used, the reasons and the principal factors and parameters, and word of the right to have that information corrected; and how the person can submit observations to a member of staff who can review the decision (CQLR c. P-39.1, section 12.1) |

### 3.3. Assessment of the risks to the rights and freedoms of data subjects referred to in paragraph 1 (Article 35(7)(c))

For each identified risk:

| Field | Required content |
| --- | --- |
| Risk identifier | Stable identifier within the DPIA |
| Risk description | The specific risk to the rights and freedoms of data subjects (e.g., risk of unauthorized disclosure of health data leading to discrimination in employment) |
| Sources of risk | The threats and vulnerabilities giving rise to the risk |
| Affected rights and freedoms | The Charter of Fundamental Rights articles and the GDPR rights potentially affected (e.g., Article 8 of the Charter, GDPR Article 17 right to erasure) |
| Affected data subjects | The categories and approximate numbers of data subjects who could be affected; identify vulnerable data subjects separately |
| Likelihood | Assessed likelihood (low / medium / high), with rationale; assessed on the organization's likelihood scale, defined as part of its risk criteria in line with ISO 31000:2018 clause 6.3.4 |
| Severity | Assessed severity (low / medium / high), with rationale; the severity reflects the impact on the data subject, not on the controller |
| Inherent risk level | Combined likelihood and severity, before mitigation |

Risks must include, at minimum: unauthorized access, unauthorized modification, unauthorized loss or destruction, unauthorized disclosure, unlawful processing, processing inconsistent with the data subject's reasonable expectations, and any AI-specific risk (bias, model opacity, automated decision error) where the processing involves an AI system.

### 3.4. The measures envisaged to address the risks (Article 35(7)(d))

Per Article 35(7)(d), the controller must record the safeguards, security measures and mechanisms that protect personal data and demonstrate compliance with the Regulation, taking into account the rights and legitimate interests of data subjects and other persons concerned.

For each identified risk, the corresponding treatment:

| Field | Required content |
| --- | --- |
| Risk identifier | Cross-reference to Section 3.3 |
| Mitigation measure | The technical or organizational measure that addresses the risk |
| Owner role | The role accountable for implementing the measure (role-based; not a named individual) |
| Implementation date | The date by which the measure must be in place |
| Residual likelihood | The likelihood remaining after the measure is implemented |
| Residual severity | The severity remaining after the measure is implemented |
| Residual risk level | Combined residual likelihood and severity |
| Acceptance authority | Where the residual risk is accepted, the role that has the authority to accept it (cross-reference to the exception and risk acceptance policy) |
| Article 36 consultation | Where the residual risk remains high, the date and outcome of the prior consultation with the supervisory authority |

Measures must include, at minimum: technical measures (encryption at rest and in transit, access control, logging, pseudonymization where appropriate, secure disposal), organizational measures (role-based access, training, contractual obligations on processors, audit), and procedural measures (incident response, data subject rights handling, breach notification).

---

## Section 4. Sign-off and review

| Field | Required content |
| --- | --- |
| Assessor | Role that completed the DPIA |
| Date completed | |
| DPO advice and review | Date on which the DPO's advice was first sought (Article 35(2); in Quebec, the person in charge, from the outset of the project), date of DPO review, and the DPO's opinion |
| Approver | Whoever is responsible for the data use. Where the residual risk remains high, or the DPO advises against the data use, the Executive Committee, with a written reason (Step 5.1 of the [Privacy Impact and Cross-Border Transfer Procedure](procedure-privacy-impact-and-cross-border-transfer.md)) |
| Date approved | |
| Date of next scheduled review | At minimum annual; sooner upon material change |
| Cross-reference to ROPA entry | Activity identifier from the Record of Processing Activities |
| Cross-reference to data subject information | Privacy notice identifier or other Article 13 / 14 evidence |

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| GDPR | Article 35 | Data Protection Impact Assessment obligation, triggers, and required content |
| GDPR | Article 36 | Prior consultation with the supervisory authority where residual risk is high |
| UK GDPR | Article 35 | Equivalent obligation under UK law |
| Article 29 Working Party | WP248 rev.01 (endorsed by the EDPB on 25 May 2018) | Nine-criteria framework for identifying high-risk processing |
| LGPD | Article 38; Article 10, paragraph 3 | Data Protection Impact Report (Relatório de Impacto à Proteção de Dados Pessoais), where the ANPD asks for it |
| PIPL | Articles 55 and 56 | Personal Information Protection Impact Assessment: triggers, content, and retention |
| EU AI Act | Article 26(9) | Use of the provider's information for the DPIA |
| EU AI Act | Article 27, as amended by Regulation (EU) 2026/1744 | Fundamental rights impact assessment: a separate duty before a high-risk AI system under Article 6(2) is deployed (except in the area of Annex III, point 2), for deployers that are bodies governed by public law or private entities that provide public services, and for deployers of the systems in Annex III, points 5(b) and (c) |
| ISO/IEC 29134:2023 | Privacy impact assessment methodology | Methodology guidance for PIA / DPIA |
| ISO/IEC 27701:2025 | Privacy information management | DPIA as a privacy control |
| NIST Privacy Framework 1.0 | ID.RA-P1 to ID.RA-P5, CM.AW-P2 | Privacy risk assessment; feedback from individuals on data processing and its privacy risks |
| Quebec Law 25 (Canada, CQLR c. P-39.1) | Sections 3.3 and 17 (privacy impact assessment); section 12.1 (automated decision-making notice) | Privacy impact assessment for information-system projects involving personal information and before communication outside Quebec, and transparency for decisions based exclusively on automated processing (the proposed AIDA, Bill C-27 Part 3, lapsed January 2025 and is not in force) |
| Ontario MFIPPA (R.S.O. 1990, c. M.56); Ontario FIPPA (R.S.O. 1990, c. F.31) | MFIPPA subsections 28(3) to (6); FIPPA subsections 38(3) to (6) | Written privacy impact assessment before a municipal or provincial institution collects personal information, and its update |

---

## Limitations

This template is a CC BY-SA 4.0 structural baseline. Adopting organizations must validate the template against the specific obligations of their applicable jurisdictions, the published guidance of their supervisory authority, and the requirements of any sectoral regulator. The template is not a substitute for legal advice. Where the supervisory authority publishes its own DPIA template or methodology, the supervisory authority's instrument prevails to the extent of any inconsistency.

A populated DPIA contains operationally sensitive information (system architecture detail, identified risks, residual risk acceptances). This template provides no example values for any field and adopting organizations must store populated DPIAs under an appropriate confidentiality classification.

---

**End of Document**
