# Subprocessor Register Template

**Document Title:** Subprocessor Register Template\
**Document Type:** Register\
**Version:** 1.2.0\
**Date:** 2026-12-30\
**Owner:** Supplier Risk Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`supply-chain/README.md`](README.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](framework-supplier-and-cloud-governance.md), [`supply-chain/standard-supplier-security-and-privacy-assurance.md`](standard-supplier-security-and-privacy-assurance.md), [`supply-chain/register-supplier-risk-template.md`](register-supplier-risk-template.md), [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](../privacy/procedure-privacy-impact-and-cross-border-transfer.md), [`privacy/register-cross-border-data-flow.md`](../privacy/register-cross-border-data-flow.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../compliance/policy-legal-and-regulatory-compliance.md)\
**Classification:** Public\
**Category:** Supply Chain Governance: Data Processing\
**Review Frequency:** Updated upon each new subprocessor engagement or change; full register review annually\
**Repository Path:** [`supply-chain/register-subprocessor-template.md`](register-subprocessor-template.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This template defines the schema for the organization's Subprocessor Register. The register records all third-party organizations that process personal data on behalf of the organization as data processors or subprocessors. It supports GDPR Article 28 compliance, enables transparency with data subjects and supervisory authorities, and provides the basis for subprocessor notifications to customers where GDPR Article 28(2) or a contract requires them. Here, "subprocessor" also covers the organization's own direct processors; the [fourth-party procedure](procedure-fourth-party-and-nth-party-risk.md) uses the word only for a party that a processor engages. Because this register holds only parties that process personal data, it is not the register of all ICT service contracts that Regulation (EU) 2022/2554 (DORA), Article 28(3), requires of financial entities.

---

## Legal context

Under GDPR and UK GDPR Article 28, a controller must engage processors only where the processor can provide sufficient guarantees about technical and organizational measures, and it stays responsible for the processing that processors and subprocessors carry out for it (Articles 5(2) and 24). Where the organization is itself the processor, GDPR Article 28 sets three duties, also where the customer contract is silent: it engages a subprocessor only with the controller's prior written authorization, specific or general (Article 28(2)); under a general authorization, it tells the controller of each intended addition or replacement, so that the controller can object (Article 28(2)); and it puts the same data protection obligations on the subprocessor by contract and stays fully liable to the controller for the subprocessor's performance (Article 28(4)). This register enables the organization to:

- Support its Article 30 Records of Processing Activities with respect to processors
- Discharge notification obligations to customers under GDPR Article 28(2) and under subprocessor notification clauses in their contracts
- Monitor subprocessor changes and assess impact on data protection obligations
- Demonstrate accountability to supervisory authorities on request

---

## Subprocessor record schema

### Identification

| Field | Description | Example |
|---|---|---|
| **Subprocessor ID** | Unique identifier: `SP-[YYYY]-[NNN]` | `SP-2026-001` |
| **Entity Name** | Legal name of the processing entity | [Entity Legal Name] |
| **Parent Organization** | Parent company if entity is a subsidiary | [Parent Legal Name] |
| **Supplier Risk Register ID** | Cross-reference to [`supply-chain/register-supplier-risk-template.md`](register-supplier-risk-template.md) | `SUP-2026-004` |
| **Status** | Active / Pending Approval / Terminated | Active |
| **Date Added** | Date subprocessor was approved | |
| **Date Terminated** | Date of termination (if applicable) | |

### Processing details

| Field | Description | Example |
|---|---|---|
| **Processing Purpose** | Specific purpose(s) for which personal data is processed | HR system: employee payroll; time and attendance |
| **Processing Activities** | Specific operations (storage, retrieval, analysis, transmission, deletion) | Storage; retrieval; reporting |
| **Data Categories Processed** | Categories of personal data in scope | Employee names; salaries; national identification numbers; bank account details |
| **Special Category Data?** | Yes / No: if Yes, specify categories | No |
| **Data Subjects** | Who the personal data belongs to | Employees; contractors |
| **Approximate Record Count** | Estimated volume of data subject records | Approx. [X] records |

### Geography

| Field | Description | Example |
|---|---|---|
| **Processing Location(s)** | Country/countries where data is processed and stored | Canada; United States |
| **Data Residency Commitment** | Contractual commitment on data location | Data stored in Canada; US access for support only |
| **Cross-Border Transfer?** | Yes / No | Yes: transfers to US |
| **Transfer Mechanism** | Adequacy / SCCs / IDTA / BCRs / Other | Standard Contractual Clauses (EU SCC 2021) |
| **Transfer Register Reference** | Link to cross-border data flow register entry | [`privacy/register-cross-border-data-flow.md`](../privacy/register-cross-border-data-flow.md) entry TRF-2026-001 |
| **Transfer Impact Assessment** | Completed / Not Required / In Progress | Completed: see TIA-2026-001 |

### Contractual

| Field | Description |
|---|---|
| **Data Processing Agreement** | Reference to executed DPA; date executed |
| **DPA Review Date** | Date DPA was last reviewed; next review date |
| **Sub-Subprocessor Clause** | Does the DPA permit further subprocessing? Under what conditions? |
| **Same Obligations by Contract** | Where the organization is the processor: reference and date of the check that the subprocessor's contract has the same data protection obligations as the customer's contract (GDPR Article 28(4)) |
| **Deletion Obligation** | Data deletion / return requirements at contract end; the controller chooses which (GDPR Article 28(3)(g)) |
| **Deletion or Return Evidence** | At contract end: deletion certificate or proof of return, with date and reference ([exit procedure](procedure-supplier-exit-and-data-return.md), Steps 3 and 4) |
| **Notification Obligation** | Supplier notification timeline for breaches affecting this data |
| **Audit Rights** | The clause that allows audits, including inspections, by the controller or an auditor it mandates (GDPR Article 28(3)(h)). Also note the means used first, such as shared reports or a questionnaire; they do not replace that right |

### Assurance

| Field | Description |
|---|---|
| **Security Certification** | ISO/IEC 27001:2022; SOC 2 Type II; other (with expiry date) |
| **Privacy Certification** | ISO/IEC 27701; privacy seal or equivalent |
| **Last Security Assessment** | Date and outcome |
| **Known Incidents** | Any prior data incidents involving this subprocessor |

### Customer notification obligations

For each subprocessor that processes personal data on behalf of a customer who is the controller:

| Field | Description |
|---|---|
| **Controller Authorization** | Specific / General, per customer. Without one, the subprocessor is not engaged for that customer (GDPR Article 28(2)) |
| **Customer Notification Required?** | Yes for each customer with a general authorization (GDPR Article 28(2)) or a notification clause; otherwise No |
| **Customers to Be Notified** | List the contract references of the customers for whom the answer above is Yes |
| **Notification Lead Time** | Days notice contractually required before engaging a new subprocessor; where the contract sets none, 30 days, so that the customer has time to object |
| **Objection Right** | Yes under a general authorization (GDPR Article 28(2)); the contract says what follows from an objection |
| **Notification Date** | Date customers were notified (when applicable) |
| **Objections Received** | Any customer objections; resolution |

---

## Sub-subprocessor section

Where a subprocessor engages its own sub-subprocessors that will process the organization's personal data, these must be documented:

| Sub-Subprocessor Name | Tier | Relationship | Processing Purpose | Location | Same Obligations by Contract (GDPR Article 28(4))? | Approved? | Date Approved |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

---

## Register governance

| Obligation | Frequency | Responsible |
|---|---|---|
| Add new subprocessor upon approval | Within 5 business days of DPA execution | DPO / Supplier Risk Maintainer |
| Update on change in processing scope or transfer mechanism | Triggered by change | DPO |
| Customer authorization, or notification under a general authorization, for new or replacement subprocessors | Specific authorization: before the engagement. Notification: before the engagement, by the contract's lead time or, where the contract sets none, 30 days | DPO / Legal Counsel |
| Annual full register review | Annual | DPO / Supplier Risk Maintainer |
| Set a terminated subprocessor to Terminated and enter the date; keep the entry as long as processing records: Active + 5 years ([retention schedule](../governance/register-data-retention-schedule.md)) | Within 10 business days of termination | DPO / Supplier Risk Maintainer |
| Verify active certifications | Annually | Supplier Risk Maintainer |

---

## Connection to records of processing activities (article 30)

This register supports the organization's Article 30 Records of Processing Activities and does not replace them. Keep those with the [Record of Processing Activities Template](../privacy/template-record-of-processing-activities.md): its controller view for Article 30(1), its processor view for Article 30(2). It has the contact details and security measures that this register does not ask for. The DPO must ensure that:
- Each subprocessor entry is reflected in the relevant processing activity record in the Article 30 register
- Changes to subprocessors are updated in both registers concurrently

---

## Notification template

Where a customer contract requires subprocessor notification, the following minimum information must be communicated. A customer with a general authorization is told of each intended addition or replacement (GDPR Article 28(2)); the same notice can be used. A customer with only a specific authorization is asked for its written authorization instead: without it, the subprocessor is not engaged for that customer, and silence is not an authorization (GDPR Article 28(2)):

> **Subject: Notice of New Subprocessor Engagement**
>
> In accordance with our Data Processing Agreement, we are providing [X] days advance notice of our intent to engage the following new subprocessor:
>
> **Entity name:** [Legal name]\
> **Processing purpose:** [Purpose]\
> **Data categories:** [Categories]\
> **Processing location:** [Country/countries]\
> **Transfer mechanism:** [Mechanism, if cross-border]\
> **Effective date:** [Date]
>
> [For a general authorization only:] You have the right to object to this engagement within [X] days of this notice. If no objection is received, we will proceed with the engagement as of the stated effective date.

---

**End of Document**
