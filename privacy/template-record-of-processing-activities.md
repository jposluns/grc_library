# Record of Processing Activities Template

**Document Title:** Record of Processing Activities Template\
**Document Type:** Template\
**Version:** 1.3.2\
**Date:** 2027-01-01\
**Owner:** Data Protection Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/policy-privacy-and-data-governance.md`](policy-privacy-and-data-governance.md), [`privacy/charter-privacy-management-programme.md`](charter-privacy-management-programme.md), [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](procedure-privacy-impact-and-cross-border-transfer.md), [`privacy/register-cross-border-data-flow.md`](register-cross-border-data-flow.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`supply-chain/register-subprocessor-template.md`](../supply-chain/register-subprocessor-template.md)\
**Classification:** Public\
**Category:** Privacy\
**Review Frequency:** Annual and upon material processing, jurisdiction, supplier, or regulatory change\
**Repository Path:** [`privacy/template-record-of-processing-activities.md`](template-record-of-processing-activities.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This template defines the structure of a Record of Processing Activities (ROPA) sufficient to satisfy GDPR Article 30 and equivalent record-keeping obligations under UK GDPR, LGPD, PIPL, and similar privacy regimes. Under PIPEDA, a ROPA is not a mandated statutory record but serves as accountability evidence supporting the Act's openness and accountability principles. It provides separate field sets for the controller view and the processor view. Adopting organizations populate one row per processing activity per controller or processor role.

A populated ROPA is sensitive operational data and must not be published in this public repository. Use this template structurally; populate, classify, and store internally.

---

## Scope

This template applies to every processing activity carried out by the organization or on its behalf where personal data is involved. Each processing activity is described as a discrete row keyed by activity identifier. Each row identifies its applicable jurisdiction or jurisdictions and its authoritative system of record; the table that it stands in, controller view or processor view, shows the processing role.

**Exemption in GDPR Article 30(5), new from 18 January 2027.** Regulation (EU) 2026/2835 (Article 1, point (2)) replaces Article 30(5) of the GDPR. Until 17 January 2027, the exemption is for an enterprise or organization with fewer than 250 employees, and it falls away where the processing is likely to result in a risk to data subjects, is not occasional, or includes special categories of data or data on criminal convictions and offences. From 18 January 2027, it is for an enterprise or organization with fewer than 1,000 employees. Such an organization then owes the record only for each processing activity that is likely to result in a high risk within the meaning of Article 35, in particular in the cases of Article 35(3), and in any event for one that is a core activity for which Article 37(1)(b) or (c) requires a data protection officer. Recital 10 of the amending Regulation says that public authorities and bodies should not benefit from the exemption. The UK GDPR has its own Article 30(5), which keeps the limit of 250 employees and the three conditions above (text as revised on 30 September 2026). This template does not use the exemption: it still covers every processing activity, as stated above.

---

## Controller view (GDPR Article 30(1))

| Field | Description | Notes |
| --- | --- | --- |
| Activity ID | Unique identifier within the ROPA | Use a stable identifier; do not reuse on activity termination |
| Activity name | Short human-readable name | Avoid product or vendor names |
| Jurisdictions and system of record | The jurisdictions whose law applies to the activity, and the authoritative system that holds the data | Not required by Article 30; the [data subject request workflow](template-dsar-workflow.md) uses it to find the data |
| Business owner role | Role accountable for the activity | Role-based; not a named individual |
| Privacy contact role | Role responsible for the privacy aspect | Typically the Data Protection Officer (organization-wide) or a domain privacy lead |
| Controller, joint controller, representative, and DPO | Name and contact details of the controller and, where applicable, of the joint controller, the controller's representative, and the data protection officer (Article 30(1)(a)) | Private record only; the published template names nobody. With a joint controller, add the ID of the [joint controller arrangement](template-joint-controller-arrangement.md) (Article 26) |
| EU representative or exemption | Where Article 3(2) applies: the date of the written designation under Article 27(1), or the reference of the analysis that shows an exemption under Article 27(2) | Not required by Article 30; the [charter](charter-privacy-management-programme.md) asks for it in its section "EU representative". Write "not applicable" for an organization established in the Union |
| Purposes of processing | All purposes for which the data is processed | One row may carry multiple purposes; granular description |
| Lawful basis (per jurisdiction) | Lawful basis under each applicable regime | E.g. GDPR Art 6(1)(b) contract; PIPEDA Schedule 1 Principle 3 consent (CPPA s. 15 consent, from the lapsed Bill C-27, not in force). For legitimate interests, add the reference of the [legitimate interest assessment](template-legitimate-interest-assessment.md); for consent, a reference to the [consent register](framework-consent-management.md#consent-record) |
| Categories of data subjects | Customer, employee, supplier, prospect, visitor, child, patient, etc. | Identify children separately where applicable |
| Categories of personal data | Identifying, contact, demographic, financial, health, biometric, location, behaviour, derived | Identify special-category data separately |
| Source of data | Subject directly, supplier, public source, derived, sensor | Where data is not collected from the subject, this triggers Article 14 information duty |
| Recipients | Internal teams, processors, sub-processors, partners, joint controllers, regulators, including recipients in third countries or international organizations (Article 30(1)(d)) | Cross-reference to the subprocessor register |
| Third-country transfers | Name of each third country or international organization, also where a recipient there only has remote access, for example for support; mechanism (adequacy, SCC, BCR, derogation), TIA reference; for a transfer under the second subparagraph of Article 49(1), the documentation of suitable safeguards (Article 30(1)(e)) | Cross-reference to the cross-border data flow register |
| Retention period | Per-purpose retention period | Cross-reference to the data retention schedule |
| Deletion mechanism | Automated, manual, cascaded | Note whether deletion is enforceable end-to-end including backups, embeddings, caches |
| Technical and organizational measures | Encryption at rest and in transit, access control, logging, pseudonymization, monitoring | High-level reference; not a control catalogue |
| Risk tier | Tier classification under the organization's privacy risk methodology | Does not decide whether a DPIA is needed; the test in the next row does |
| DPIA reference | Identifier of the impact assessment or, if none is required, of the record that says so, with its date | The test is in Sections 1 and 2 of the [DPIA template](template-dpia.md), which asks for a record of the result either way |
| Last reviewed | Date of last ROPA review for this row | At least annually |

---

## Processor view (GDPR Article 30(2))

| Field | Description | Notes |
| --- | --- | --- |
| Activity ID | Unique identifier | Distinct from controller-view IDs |
| Jurisdictions and system of record | The jurisdictions whose law applies to the activity, and the authoritative system that holds the data | Not required by Article 30 |
| Processor, controllers, representatives, and DPO | Name and contact details of the processor or processors, of each controller (customer) on whose behalf the processor acts, and, where applicable, of the controller's or the processor's representative and the data protection officer (Article 30(2)(a)) | Private record only; public CC BY-SA 4.0 versions do not name controllers |
| Categories of processing | The categories of processing carried out on behalf of each controller (Article 30(2)(b)) | For each controller |
| Categories of personal data | As specified by the controller | The processor cannot expand scope without instruction |
| Categories of data subjects | As specified by the controller | |
| Sub-processors engaged | Sub-processor name (in private use), service, country, contract date | Cross-reference to the subprocessor register |
| Transfers to third countries | Name of each third country or international organization, also where a recipient there only has remote access; the mechanism per transfer, and the TIA reference; for a transfer under the second subparagraph of Article 49(1), the documentation of suitable safeguards (Article 30(2)(c)) | Cross-reference to cross-border data flow register |
| Technical and organizational measures | TOMs the processor commits to in the data processing agreement | |
| Contract reference | Data processing agreement identifier | Private record only |
| Audit rights | As defined in the contract | |
| Sub-processor notification commitment | Days notice prior to engaging a new sub-processor | |
| Last reviewed | Date | At least annually |

---

## Field-level guidance

1. **Lawful basis per jurisdiction.** The same activity may rely on different lawful bases in different jurisdictions. Record each separately rather than collapsing into a single statement.
2. **Special-category data.** GDPR Article 9 and equivalents impose additional conditions. Identify special-category data separately and record the Article 9 condition where applicable.
3. **Children's data.** Where data subjects include children under the age of consent in any applicable jurisdiction, identify this on the row and cross-reference the children's data framework.
4. **Automated decision-making.** Where the activity includes automated decision-making with legal or similarly significant effect, cross-reference the automated decision-making register.
5. **Retention.** The retention period is the operational retention; legal hold extensions are recorded separately on the activity record at the time the hold is invoked.

---

## Operating expectations

1. ROPA entries are added when a new processing activity is launched and marked decommissioned when the activity ends; item 4 says how long they are kept.
2. Material changes to an activity (new purpose, lawful basis, category of data or data subjects, recipient, sub-processor, third country, or transfer mechanism) are entered when they happen, not at the next annual review. The GDPR sets no number of days. A sub-processor change is entered here and in the [subprocessor register](../supply-chain/register-subprocessor-template.md) at the same time; a transfer change, at the latest within the 10 business days that the [cross-border data flow register](register-cross-border-data-flow.md#register-governance) allows.
3. The ROPA is reviewed at minimum annually and at every supervisory authority request.
4. The populated ROPA is retained for the processing activity's active life plus five years after it ends (Active + 5 years), per the canonical [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md) (Processing records, Article 30 ROPA), or longer where regulatory or contractual rules apply.
5. Supervisory authorities may request the populated ROPA; the Data Protection Officer owns submission within the authority's requested window.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| GDPR | Article 30 | Records of processing activities |
| UK GDPR | Article 30 | Equivalent obligation |
| ISO/IEC 27701:2025 | Records of PII processing (section numbering changed in 2025 standalone revision) | Privacy information management |
| LGPD | Article 37 | Record of operations |
| CPPA (lapsed, not in force) | Section 60 (lapsed with Bill C-27) | Records of security-safeguard breaches |
| PIPL | Article 55 | Impact-assessment record-keeping for specified processing (Article 54 governs periodic compliance audits) |
| NIST Privacy Framework | ID.IM-P | Identifying and inventorying data |

---

## Limitations

This template is a CC BY-SA 4.0 structural baseline. Adopting organizations must validate field coverage against the specific obligations of their applicable jurisdictions, sectors, and processing roles. The template is not a substitute for legal advice. Populated ROPAs are operationally sensitive; this CC BY-SA 4.0 template does not contain example values for any field.

---

**End of Document**
