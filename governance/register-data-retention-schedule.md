# Data Retention Schedule

**Document Title:** Data Retention Schedule\
**Document Type:** Register\
**Version:** 1.5.2\
**Date:** 2027-01-01\
**Owner:** Data Protection Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`governance/standard-records-retention-and-destruction.md`](standard-records-retention-and-destruction.md), [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md), [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../compliance/policy-legal-and-regulatory-compliance.md), [`governance/standard-delegation-of-authority.md`](standard-delegation-of-authority.md)\
**Classification:** Public\
**Category:** Governance\
**Review Frequency:** Annual and upon material regulatory or operational change\
**Repository Path:** [`governance/register-data-retention-schedule.md`](register-data-retention-schedule.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This register defines the mandatory retention periods for each category of organizational data and records. It implements the Records Retention and Destruction Standard and supports the organization's compliance with applicable privacy laws (GDPR, PIPEDA, Quebec Law 25, UK GDPR, LGPD, PIPL), regulatory requirements, and contractual obligations.

---

## Principles

1. Data is retained only as long as necessary for its stated purpose.
2. Retention periods are set to the minimum required by law, regulation, or business need.
3. Data that has reached its retention limit is destroyed promptly unless subject to a legal hold, and only once the hold check in section 8 of the [Records Retention and Destruction Standard](standard-records-retention-and-destruction.md) is complete.
4. Legal holds override all retention schedules until Legal Counsel lifts the hold in writing (section 7 of that standard).
5. Destruction is documented and irreversible.
6. A legal hold is not the only thing that stops the end of a period, in every section of this register. Records that an investigation treats as evidence, data used for a decision about a person, data that is the subject of an open request, and data whose processing is restricted also stay, as sections 5.2 (item 4), 7, and 8 of that standard set out.
7. The periods below are floors that the organization sets for itself. They do not say what the tax, employment, or company law of a country asks for. For every row whose basis is a legal duty, the adopting organization confirms the local minimum and, where a law sets one, the longest period; a period that a law sets goes before the row (section 5.2 of that standard).

---

## Data retention schedule

### 1. Human resources and employment records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| Employee personnel files | 7 years after employment, contract, or engagement ends | Employment law; tax and payroll obligations |
| Payroll and compensation records | 7 years after employment, contract, or engagement ends | Tax and audit requirements |
| Background screening records | 7 years after employment, contract, or engagement ends, or 5 years from the screening outcome, whichever is longer | Personnel security; legal defensibility |
| Onboarding and offboarding checklists | 7 years after the date of departure or offboarding | Audit evidence |
| Disciplinary and grievance records | 7 years after employment, contract, or engagement ends, or 5 years after resolution, whichever is longer | Legal defensibility |
| Records of a disciplinary case, also of its investigation, that ended without a measure against anyone | In place of the row above, a shorter period that the Data Protection Officer and Legal Counsel set from the limits for legal claims that apply to the organization | Council of Europe Recommendation CM/Rec(2015)5, principle 13.4 (a recommendation, not a law): deletion after a reasonable period |
| Training completion records | 7 years after employment, contract, or engagement ends | Compliance evidence |
| Publicly advertised job postings under Ontario law, and any associated application form | Postings: at least 3 years after the general public can no longer access the posting. Application forms, also those that applicants have filled in: 3 years from that same day; after these 3 years, the form of a person who was hired stays in the personnel file for the period of the first row of this table. For a posting that is evidence of compliance, such as one with the statement on AI: at least 7 years, and in any case until those 3 years have passed (see the next column) | Section 15(7.1) of the Ontario Employment Standards Act, 2000, in force since 1 January 2026: the employer keeps a copy of every such posting, with or without AI, or has someone keep it. On this library's reading, this also binds employers with fewer than 25 employees. For the same 3 years, the employer also keeps the application form that belongs to such a posting. The act names this form, but does not say whether it means only the form itself or also the forms that applicants have filled in; this schedule keeps both for these 3 years, in place of the default of 7 years for Confidential records (section 4 of the [Records Retention and Destruction Standard](standard-records-retention-and-destruction.md)). A posting that is evidence of compliance, for example of the disclosure under section 8.4 of that act, is kept for at least 7 years (section 7.2 of the [Legal and Regulatory Compliance Policy](../compliance/policy-legal-and-regulatory-compliance.md)). For which postings count, also where a job is performed partly outside Ontario, see section 2(1) of O. Reg. 476/24; for exceptions such as employment under federal jurisdiction, see section 3 of that act and the [Canada annex](../ai/jurisdictions/annex-ai-canada.md). |
| Applications, selection criteria, and other employment records where the rules of California on employment bind, also for applicants who were not hired | At least 4 years from the making of the record or from the personnel action, whichever is later; after learning of a complaint, all relevant records until all proceedings and the time to sue have ended | 2 CCR 11013(c); see "Automated-decision systems in employment" in the [California annex](../ai/jurisdictions/annex-ai-us-california.md), which also names the data of automated-decision systems. |

### 2. Financial and accounting records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| General ledger and financial statements | 7 years | Tax and audit requirements |
| Invoices and purchase orders | 7 years | Tax and audit requirements |
| Contracts and agreements | Term + 7 years | Legal and contractual obligations |
| Insurance records | Term + 7 years | Legal defensibility |

### 3. Information security records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| Access logs (user authentication) | 1 year | Security monitoring; incident investigation |
| Privileged access session logs | 2 years | Audit and forensic requirements |
| Physical-access event logs | 2 years | Physical security and facility-access monitoring; incident investigation |
| Security incident records | 7 years | Regulatory and legal requirements; aligned to the forensic-evidence minimum in [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) Section 8 and the privacy-breach row's floor (a privacy breach is a security-incident subclass). For a security incident of an AI system, the AI incident records row applies too, and the later end counts |
| Penetration test reports | 5 years | Compliance evidence |
| Vulnerability scan results | 3 years | Compliance and audit evidence |
| CAPA records | 7 years after closure | Quality management; audit evidence; matches [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) §12 (Evidence retention) canonical 7-year mandate; preserves the audit-evidence chain with control-testing-evidence retention (7y) |
| Workforce network-monitoring telemetry (flow, connection, and session metadata collected for the monitoring purpose) | 90 days | Data-minimization baseline per the [Workforce Network Monitoring Policy](../security/policy-workforce-network-monitoring.md) (Section 8) and the [Network Telemetry and DPI Controls Standard](../privacy/standard-network-telemetry-and-dpi-controls.md); kept only as long as the security and compliance purpose needs. The 90 days also hold for the copies in the SIEM; see "Workforce monitoring records in the SIEM" below the table. |
| Deep-packet-inspection and application-usage records (only where content inspection is exceptionally approved) | 90 days | The exceptional, narrowly approved content inspection the [Network Telemetry and DPI Controls Standard](../privacy/standard-network-telemetry-and-dpi-controls.md) (Section 5) permits; minimized and kept no longer than the approved purpose requires. The 90 days also hold for the copies in the SIEM; see below the table. |
| SIEM event logs (including cloud platform activity logs forwarded into the SIEM) | 1 year hot + 2 years cold | Security investigation and compliance. This row is the authoritative retention for activity-log events forwarded from cloud platforms; the cloud platform's own 90-day minimum (see [`operations/standard-cloud-security-configuration-baseline.md`](../operations/standard-cloud-security-configuration-baseline.md) §6.3) is the platform-side forwarding floor, not a full retention figure. This row does not cover workforce monitoring records; see below the table. |

**Workforce monitoring records in the SIEM.** This rule covers the copies of three kinds of records: workforce network-monitoring telemetry, deep-packet-inspection and application-usage records, and workforce presence and availability records (section 4). Logs of sign-ins and privileged sessions keep the periods of their own rows.

- **Period:** except for copies that belong to a security incident or an active investigation, or that are under a legal hold (below), the copies are destroyed 90 days after the original record was made, like the originals, once the hold check in section 8 of the [Records Retention and Destruction Standard](standard-records-retention-and-destruction.md) is complete.
- **Who sorts them out:** the Security Operations Centre (SOC) marks these records when they enter the SIEM, and deletes them there when the 90 days end. It does not put them into an archive that cannot be changed or that locks them for longer. The CISO is accountable for this.
- **Security incident:** the SOC moves the copies that belong to a security incident to the incident file. They stay as long as that file (see the security incident records row). Copies kept for an active investigation follow Section 8, item 3, of the [Workforce Network Monitoring Policy](../security/policy-workforce-network-monitoring.md); a legal hold lasts until it is lifted.
- **If a system cannot do it:** where the SIEM cannot mark these records or delete them on their own, they are not forwarded to it, or only in a form that no longer identifies a person.


> **Audit and access logs as personal data.** Access, authentication, and audit logs in this category that identify an individual are personal data. In addition to the security retention above, they are subject to the privacy retention and data-subject-rights regime in the [Privacy and Data Governance Policy](../privacy/policy-privacy-and-data-governance.md) and the workforce-monitoring suite, and their use for workforce monitoring is bounded by the [Workforce Network Monitoring Policy](../security/policy-workforce-network-monitoring.md).

### 4. Privacy and personal data records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| Privacy impact assessments | 7 years, or 5 years after associated system decommission, whichever is longer | The organization's canonical assessment-retention floor (GDPR and PIPEDA prescribe no fixed retention period; PIPEDA Principle 5 requires retention only as long as necessary); matches the Step 6 record-keeping minimum in [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](../privacy/procedure-privacy-impact-and-cross-border-transfer.md) |
| Risk assessments under the California CCPA regulations (11 CCR sections 7150 to 7157), in all versions | As long as the processing continues, or 5 years after the assessment was completed, whichever is later; where the row above gives longer, that period applies | Section 7155(c) of those regulations, as section 7.5 of the [AI Compliance Policy](../ai/policy-ai-compliance.md) describes |
| Data subject access request records, and the records of requests about every other right, such as correction, deletion, or objection | 3 years after the request is closed, or longer where a law requires it. Copies of identity documents and other evidence of identity do not stay for this period: they are deleted when the case is closed, unless a hold covers them; a note stays that identity was checked, how, and with what outcome | Organization retention baseline (GDPR prescribes no fixed retention period; Article 15 governs the right of access, not a retention term); section 9.2 of the [Data Subject Rights Management Procedure](../privacy/procedure-data-subject-rights-management.md) |
| Consent records | Duration of processing + 3 years | Organization retention baseline (GDPR Article 7 sets consent conditions and demonstrability, not a retention term) |
| Privacy breach notifications | 7 years | The organization's canonical breach-record retention floor (PIPEDA's breach-of-security-safeguards regulations set a 24-month minimum, not 7 years; GDPR prescribes no fixed period); matches the breach-evidence minimum in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) Section 9.2 |
| Workforce presence and availability records (derived from network connection or system sign-in for the monitoring purpose) | 90 days | Data-minimization baseline; presence is connection, not proof of work, per the [Presence Inference Limitations Standard](../privacy/standard-presence-inference-limitations.md); kept only as long as the monitoring purpose needs. The 90 days also hold for the copies in the SIEM; see "Workforce monitoring records in the SIEM" in section 3. |
| Device-to-person mapping records (linking a device or identifier to an individual) | Duration of the device assignment, plus an organization-defined wind-down of up to 90 days | Personal data linking a device or network identifier to an individual. The retention beyond the device assignment is an organization-defined, minimized period per the data-minimization baseline the [Workforce Network Monitoring Policy](../security/policy-workforce-network-monitoring.md) (Section 8) requires (no external standard prescribes it); the mapping is kept only while operationally required and is then destroyed, or made anonymous where section 8 of the [Records Retention and Destruction Standard](standard-records-retention-and-destruction.md) allows it. |
| Processing records (Article 30 ROPA) | Active + 5 years | Organization retention baseline (GDPR Article 30 defines the ROPA's content and availability, not a retention term) |

### 5. Audit and compliance records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| Internal audit reports | 7 years | Organizational retention floor (compliance evidence); ISO 19011:2026 (6.6) recommends that documented information pertaining to the audit be retained or disposed of as agreed between the participating parties and in accordance with the audit programme and applicable requirements, and prescribes no fixed period; the library's retention period is 7 years; matches [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) §8.3 (Evidence retention) canonical 7-year mandate for audit working papers, evidence, draft findings, management responses, and final reports |
| External audit and certification records | Certification period + 5 years | Organizational retention floor spanning the certification lifecycle; ISO/IEC 27001:2022 mandates documented-information retention controls but prescribes no fixed period |
| Regulatory correspondence | 7 years | Legal and regulatory requirements |
| Compliance attestations | 5 years | Compliance evidence |
| Control testing evidence | 7 years | Organizational evidentiary floor for audit and certification support; aligns with the records-retention standard's 7-year financial / legal / compliance domain default (Sarbanes-Oxley §103's seven-year duty applies to the external auditor's audit work papers and related information, not categorically to internal control-testing evidence); matches the 3.5 evidence-retention statement in [`compliance/procedure-control-testing.md`](../compliance/procedure-control-testing.md) |

### 6. Governance and GRC records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| Certificates of destruction | 7 years after the date of destruction | Section 8.2 of the [Records Retention and Destruction Standard](standard-records-retention-and-destruction.md) |
| Whistleblower reports and the records of their investigation | No longer than is necessary and proportionate to comply with Directive (EU) 2019/1937 or with other law (Article 18(1)); Legal Counsel validates the period for each country. No general period, such as the 7 years for Confidential records, extends this limit | Section 4.5 of the [Whistleblower and Incident Reporting Procedure](procedure-whistleblower-and-incident-reporting.md) |
| Materiality assessments and the data behind sustainability and AI ethics disclosures | The default period for the classification of the record (section 4 of the [Records Retention and Destruction Standard](standard-records-retention-and-destruction.md)) | The [ESG and AI Ethics Disclosure Guideline](guideline-esg-and-ai-ethics-disclosure.md) refers to this schedule; no page sets a period of its own |
| Board and committee minutes | Permanent | Corporate governance |
| Policy and standards versions | Superseded version + 7 years | Audit and legal reference |
| Risk register entries | Closed + 5 years | Risk governance; audit trail |
| Business continuity test records | 5 years | Organizational retention floor for business continuity test and certification evidence |
| DR test records | 5 years | Compliance and insurance requirements |
| Governance authorization and delegation records | 7 years after expiry or revocation | Corporate-governance and audit evidence; applies the Records Retention and Destruction Standard's seven-year Corporate Governance domain minimum and preserves the authorization and revocation lineage for retrospective review. |

### 7. AI governance records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| Records that the provider of a high-risk AI system keeps for the authorities under Article 18(1) of the EU AI Act: the technical documentation (Article 11), the documentation of the quality management system (Article 17), the decisions of notified bodies, and the EU declaration of conformity (Article 47). An importer has a narrower set of its own (Article 23(5)) | 10 years after the system is placed on the market or put into service. Where another row of this table gives longer, that period applies | Articles 18(1), 23(5), and 47 of the EU AI Act; who counts as a provider is explained in the next row |
| Model cards and validation reports | 5 years after the decommissioning of the model or of the last system that uses it, whichever is later, or 10 years where either EU AI Act keeping period applies (for Article 11 technical documentation of a high-risk system, 10 years after the LAST such system is placed on the market or put into service, where a record serves more than one; for Annex XI technical documentation of a general-purpose AI model, 10 years after that MODEL is placed on the market), whichever is longer | The 5-year figure is the organization's own model-artefact floor: no provision of the EU AI Act anchors any retention obligation to decommission, end of life, or withdrawal, so the Act is not its source. The statutory floor is Article 18(1), which requires a PROVIDER (Article 3(3)) of a high-risk system (Article 6) to keep the Article 11 technical documentation, the Article 17 quality-management-system documentation, notified-body decisions, and the Article 47 EU declaration of conformity at the disposal of national competent authorities for 10 years after the system is placed on the market or put into service. Validation reports sit in that set expressly (Annex IV item 2(g), test logs and test reports); a model card sits in it only as the carrier of Annex IV items 1, 3, and 4, since the Act's sole use of the term is the non-binding recital 89. The duty follows the provider role: it reaches a distributor, importer, deployer, or third party that becomes a provider under Article 25(1), and the provider's representative in the Union under Article 22(3)(b). An importer's own 10-year set (Article 23(5)) is narrower and excludes the technical documentation. **The Act has a SECOND 10-year clock and this row reaches it.** For a general-purpose AI model, the documentation set is ANNEX XI rather than Annex IV and the anchor is the MODEL being placed on the market rather than the system: Article 53(1)(a) imposes the documentation duty on the GPAI-model provider without stating a period, and Article 54(3)(b) states the 10 years expressly, as a task the provider's Union representative must be mandated to perform: it must KEEP A COPY of the Annex XI documentation for 10 years after the model is placed on the market. The provider's own duty rests on Article 53(1)(a), which obliges it to draw up and KEEP UP TO DATE the technical documentation of the model, a duty it could not discharge on destroyed documentation; Article 54(2) (the provider `shall` enable its representative to perform the mandated tasks, in the Act's wording) and Article 54(3)(c) (the representative must supply that documentation to the AI Office on a reasoned request) corroborate it. The route matters: Article 54(3)(b) binds the REPRESENTATIVE and speaks of its own copy, so it does not by itself stop a provider destroying the master. This matters here specifically because the corpus makes a model card the GPAI documentation vehicle: [`ai/framework-ai-model-documentation-and-transparency.md`](../ai/framework-ai-model-documentation-and-transparency.md) states that a GPAI provider satisfies the Model Documentation Form by maintaining an extended model card. Where the provider is established in the Union and appoints no representative, the Act states no period and the organization's own floor governs. Composed as a floor rather than a replacement so the period is never shortened for a long-lived model. ISO/IEC 42001:2023 accountability |
| AI Impact Assessments | 7 years, or 5 years after associated system decommission, whichever is longer | The organization's canonical assessment-retention floor, informed by the EU AI Act Article 9 risk-management obligations (which prescribe no retention period); matches the Step 6 record-keeping minimum in [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](../privacy/procedure-privacy-impact-and-cross-border-transfer.md) (which covers the PIA/AI-IA report); the system anchor is deliberate: an impact assessment attaches to the AI system, and a system outlives routine model swaps (the adjacent model-decommission rows are model-artefact records) |
| AI audit reports | 7 years, or 5 years after the associated system's decommission, whichever is longer | ISO/IEC 42001:2023 section 7.5.3 requires retention and disposition controls for documented information but prescribes no period; regulatory compliance; the [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md) Section 4.7.1 seven-year audit-records floor governs, composed with the AI-Systems domain minimum in [`governance/standard-records-retention-and-destruction.md`](standard-records-retention-and-destruction.md) Section 5 (5 years post-decommission), so neither source is weakened for any system lifetime; matches the Section 5.4 retention statement in [`ai/procedure-ai-audit.md`](../ai/procedure-ai-audit.md) |
| Training data provenance records | 5 years after the decommissioning of the model or of the last system that uses it, whichever is later, or 10 years where either EU AI Act keeping period applies (Article 11 / Annex IV for a high-risk system, anchored to the SYSTEM; Annex XI for a general-purpose AI model, anchored to the MODEL), whichever is longer | As with the adjacent model-artefact row, the 5-year figure is the organization's own floor and the Act anchors nothing to decommission. Training-data provenance sits inside the Article 11 set EXPRESSLY: Annex IV item 2(d) requires information about the provenance of the data sets, so for a high-risk system these records are within the Article 18(1) 10-year documentation-keeping duty described in the row above. They are equally inside the general-purpose-model set: Annex XI Section 1, point 2(c) requires information on the data used for training, testing, and validation (the point number matters: Section 1 contains two items lettered (c), and point 1(c) is the unrelated date-of-release item), including the type and PROVENANCE of the data and the curation methodologies, so the Article 54(3)(b) 10-year period described in the row above reaches these records too. Composed as a floor rather than a replacement. Bias accountability |
| AI incident records | 5 years, or 5 years after the associated system's decommission, whichever is longer | The 5-year figure and its decommission anchor are BOTH the organization's own floor, not the Act's: the EU AI Act prescribes no retention period for incident records, and no provision of it anchors any retention obligation to decommission, end of life, or withdrawal (the same finding that corrected the two rows above). The Act's Article 73 creates the serious-incident REPORTING duty, with reporting deadlines rather than a keeping period, and the log-retention periods it prescribes in this area are Article 19(1) (provider-held logs) and Article 26(6) (deployer-held logs), each requiring automatically generated logs under the relevant operator's control to be kept for a period appropriate to the intended purpose and in any event AT LEAST SIX MONTHS unless applicable Union or national law (in particular Union data-protection law) provides otherwise; the figure here exceeds that statutory baseline, though a longer period may be required where other applicable law prescribes one. Composed with the AI-Systems domain minimum in [`governance/standard-records-retention-and-destruction.md`](standard-records-retention-and-destruction.md) Section 5 (5 years post-decommission), the adjacent composed rows' proven shape, so an incident record on a long-lived system is not destroyed while the system still runs. For a security incident of an AI system, the security incident records row applies too, and the later end counts |
| AI decision and detection logs (inputs, outputs, model version, confidence scores) | 7 years, or 5 years after the associated system's decommission, whichever is longer | The organization's canonical AI-audit-log floor, informed by ISO/IEC 42001:2023's retention requirements and the EU AI Act's documentation and log-keeping obligations (Articles 18 and 19), neither of which prescribes the 7-year figure; AI-decision accountability (longer than the general SIEM event tier); composed with the AI-Systems domain minimum in [`governance/standard-records-retention-and-destruction.md`](standard-records-retention-and-destruction.md) Section 5, so the canonical 7-year floor is preserved for every system lifetime |

### 8. BASC and trade compliance records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| Customs declarations and entries | 7 years | Organization retention baseline for customs records. Confirm the applicable jurisdiction's customs record-keeping minimum at source and apply the longer period. |
| BASC audit records and certifications | Certification period + 7 years (organization-set) | BASC International Norm V6-2022 §7.2.3 (the organization sets the retention period per legal requirement and risk; BASC prescribes no fixed period) |
| Cargo manifest and chain of custody | 7 years | Organization retention baseline for trade records; confirm the applicable jurisdiction's customs record-keeping minimum at source (no generic CTPAT, NEEC, or WCO-AEO retention term is held; the held WCO-AEO 7-year statement is Myanmar-specific, for financial and operational documents) |
| Personnel security screening (trade) | 7 years after employment, contract, or engagement ends, or 5 years from the screening outcome, whichever is longer | BASC International Security Standard §3 (personnel screening required; the retention period is the organization's, set per the base HR 7-year-after-separation floor and legal requirements, which govern where longer, per the records-retention standard sector-overlay rule) |
| Cryptographic key audit records (trade) | 7 years | Organization retention baseline, aligned with the cryptographic-audit-record floor in the key lifecycle framework. |

### 9. Supplier and third-party records

| Record Type | Retention Period | Legal Basis / Rationale |
| --- | --- | --- |
| Supplier contracts | Term + 7 years | Legal and contractual obligations |
| Supplier security assessments | Assessment date + 5 years | Supply chain security governance |
| Supplier audit reports | 7 years | Compliance and certification support; the [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md) Section 4.7.1 seven-year audit-records floor governs; matches the Step 4 report-retention statement in [`supply-chain/procedure-supplier-audit.md`](../supply-chain/procedure-supplier-audit.md) |
| Data processing agreements | Term + 5 years | Organization retention baseline (GDPR Article 28 requires a binding processing contract or other legal act and, at 28(3)(g), deletion or return of personal data after the provision of services, not a retention term) |

---

## Legal holds

When litigation, regulatory investigation, or audit is anticipated or underway:

1. The Legal Counsel or Compliance Officer issues a Legal Hold Notice.
2. All retention schedule timers for affected records are suspended.
3. Affected records are preserved and clearly labelled as subject to legal hold.
4. Destruction of held records is prohibited until Legal Counsel, in writing, formally releases the hold or narrows it so that it no longer covers those records.
5. Legal hold status is tracked in the GRC platform.

---

## Destruction

Records reaching the end of their retention period are destroyed only as section 8 of the [Records Retention and Destruction Standard](standard-records-retention-and-destruction.md) sets out. That section holds the check before destruction, the accepted methods for each medium and class (section 8.1, also for Public paper), and what is documented (section 8.2). This schedule sets no methods of its own.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| GDPR (Regulation (EU) 2016/679) | Articles 5, 17, 30 | Personal data retention and deletion |
| PIPEDA / Quebec Law 25 | Accountability and retention | Canadian privacy obligations |
| UK GDPR | Articles 5, 17 | UK retention requirements |
| ISO/IEC 27001:2022 | Annex A.5.33: Protection of Records | Records protection and retention |
| ISO/IEC 27002:2022 | §5.33 to 5.34 | Records management controls |
| COBIT 2019 | APO14: Managed Data | Data governance and retention |

---

**End of Document**
