# Records Retention and Destruction Standard

**Document Title:** Records Retention and Destruction Standard\
**Document Type:** Standard\
**Version:** 3.2.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`security/standard-data-classification-and-handling.md`](../security/standard-data-classification-and-handling.md), [`security/policy-encryption-and-key-management.md`](../security/policy-encryption-and-key-management.md), [`ai/standard-ai-security-and-risk.md`](../ai/standard-ai-security-and-risk.md)\
**Classification:** Public\
**Category:** Governance\
**Review Frequency:** Annual or as required by regulatory or framework changes\
**Repository Path:** [`governance/standard-records-retention-and-destruction.md`](standard-records-retention-and-destruction.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard establishes controls, retention schedules, destruction methods, and documentation requirements for managing information and records throughout their lifecycle. It ensures that records, both physical and digital, are retained, secured, and disposed of in compliance with legal, regulatory, contractual, and operational requirements, including those governing privacy, AI governance, supply-chain trade compliance (BASC), and data protection.

---

## 2. Scope

1. Applies to all organizational records including business documents, electronic files, system logs, datasets, AI model artifacts, and contractual records.
2. Covers all systems, storage media, and cloud environments that hold information subject to regulatory, audit, or contractual retention obligations.
3. Applies globally across all entities and regional subsidiaries. Sector-specific retention overlays (for example, BASC trade and customs retention) apply where the organization participates in a covered programme; see [`compliance/`](../compliance/).
4. Includes AI-specific content such as model training datasets, testing results, and explainability documentation.

---

## 3. Governance and accountability

| Role | Responsibility |
|---|---|
| **Chief Information Officer (CIO)** | Provides executive oversight of information lifecycle management and ensures that resources for compliance are provided. |
| **Chief Information Security Officer (CISO)** | Enforces technical and security controls for data retention, backup, and secure destruction. |
| **Compliance Manager / Records Officer** | Maintains the Records Retention Schedule (RRS) register operationally, tracks retention obligations, coordinates audits, and performs part 1 of the section 8 hold check. The RRS register ([`governance/register-data-retention-schedule.md`](register-data-retention-schedule.md)) is owned (accountable) by the Data Protection Officer and approved by the CIO per its metadata; this operational-maintenance role sits under that ownership. |
| **Department Heads / Data Owners** | Classify and manage records according to business and regulatory requirements. |
| **Legal Counsel** | Validates retention periods based on jurisdictional and contractual obligations. Releases or narrows holds in writing (section 7) and gives the written hold-check confirmation before destruction (section 8). Notifies the Compliance Manager without delay of a hold or investigation covering records released or scheduled for destruction (section 8). |
| **Incident Commander** | Confirms, in part 2 of the section 8 hold check, whether an investigation under the Security Incident Response Procedure treats records as evidence (Legal Counsel may also do so), and notifies the Compliance Manager as section 8 sets. For security P3 and P4 where no Incident Commander is assigned, the SOC lead does both. For security P1 and P2 before an Incident Commander is assigned, the interim technical authority does both (section 2.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md)). The SOC lead is the SOC Manager or a duty deputy the SOC Manager explicitly designates ([`governance/register-role-authority.md`](register-role-authority.md)). |
| **AI Governance Council (AIGC)** | Defines retention and destruction controls for AI datasets, model versions, and audit logs. |

Sector-conditional roles (for example, a BASC Regional Compliance Officer where the organization participates in BASC) apply retention controls per the relevant sector annex; see [`compliance/`](../compliance/).

---

## 4. Records classification

| Classification | Examples | Default Retention (a period that a law sets goes first, section 5.2) |
|---|---|---|
| **Public** | Marketing materials, published financials | 1 year |
| **Controlled** | Non-sensitive client communications, reference documentation | 3 years |
| **Internal** | Internal reports, operational procedures, user manuals | 5 years |
| **Confidential** | Contracts, HR files, financial data, personal data | 7 years or as required by applicable law |
| **Restricted** | Trade secrets, encryption keys, M&A files, AI model source code | 10 years or indefinite with periodic review; for encryption keys, section 5.5 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) applies instead |

> **Precedence of the record-specific schedule.** The periods above are classification-level defaults. Where the authoritative Records Retention Schedule (RRS) register ([`register-data-retention-schedule.md`](register-data-retention-schedule.md), see section 5) sets a period for a record type, that period governs, whether longer or shorter (for example, penetration test reports are Confidential but are kept for the 5 years of the register, not 7). A period that a law sets goes before both (section 5.2). The defaults apply only where the register sets no period; they are approved through this standard's own change control and need no per-instance approval of Legal Counsel under section 5, which applies only to ad-hoc retention beyond the schedule.

---

## 5. Records retention schedule

The Records Retention Schedule (RRS) sets retention periods based on:

- Legal or regulatory mandates.
- Contractual obligations.
- Business or audit requirements.
- Data protection laws including GDPR, PIPEDA, and LGPD, which mainly limit how long personal data is kept (section 5.2, items 3 and 4).

### 5.1 Domain-specific minimum retention periods

The periods below are domain-level minimum floors, subject to section 5.2; the authoritative record-specific periods live in the RRS register ([`register-data-retention-schedule.md`](register-data-retention-schedule.md)), which per the section-4 precedence note governs over the section-4 defaults, whether longer or shorter.

| Domain | Minimum Retention |
|---|---|
| Corporate Governance | 7 years |
| Financial | 7 years |
| Human Resources | 7 years after separation; for public job postings under Ontario law and their application forms, also those of applicants who were not hired, the period in section 1 of [`register-data-retention-schedule.md`](register-data-retention-schedule.md) (as a rule 3 years after the public can no longer access the posting) |
| IT / Security | Tiered by record class per [`register-data-retention-schedule.md`](register-data-retention-schedule.md) (authoritative; ranging from 90 days for minimized workforce network-monitoring and presence telemetry up to 7 years for security incident records, with lifecycle-based extensions where a record is tied to system decommission, e.g. access logs (user authentication) 1 year, privileged-access session logs and physical-access event logs 2 years, AI decision and detection logs 7 years or 5 years after system decommission, whichever is longer). The copies of workforce monitoring records in the SIEM also go after 90 days, except copies that belong to a security incident, which stay with the incident file (section 3 of the register, also for investigations and holds) |
| Legal and Compliance | 7 years |
| Privacy / Data subject access request records, and the records of requests about every other right | 3 years post-closure (per [`register-data-retention-schedule.md`](register-data-retention-schedule.md), section 4, also for the copies of identity documents, which go when the case is closed) |
| AI Systems | 5 years post-decommission |

Sector-specific retention categories (for example, trade and customs records under BASC, documentation that HIPAA requires, financial-services records under sector-specific regulation) apply where the organization participates in a covered programme; see [`compliance/`](../compliance/).

> For records without personal data, ad-hoc retention beyond the schedule for longer than 7 years requires written approval from Legal Counsel; for personal data, section 5.2, item 3, applies. Periods that the schedule itself defines (including composed whichever-is-longer values) are approved through its own change control and need no per-instance approval.

### 5.2 Periods that a law sets

A period that an applicable law sets goes before the RRS register, sections 4 and 5.1, and a sector overlay (section 10).

1. **The law requires a longer period.** The record is kept that long. Examples: the 10-year periods of the EU AI Act (section 7 of the [Data Retention Schedule](register-data-retention-schedule.md)) and the 6 years for HIPAA documentation (section 6 of the [HIPAA Operational Compliance Procedure](../compliance/healthcare/procedure-hipaa-operational-compliance.md)).
2. **The law sets a longest period or orders deletion.** The record is not kept longer. For example, a financial institution under the GLBA Safeguards Rule disposes of customer information no later than two years after it last used it to provide a product or service to that customer, unless it is necessary for business operations or another legitimate business purpose, another law requires its retention, or targeted disposal is not reasonably feasible because of how it is maintained; it also reviews its retention policy periodically (16 CFR 314.4(c)(6)).
3. **Personal data.** It is kept in a form that identifies people only as long as its purpose needs it (GDPR and UK GDPR Article 5(1)(e), also for the exception for archiving, research, and statistics; for Brazil, LGPD Articles 15 and 16). Keeping it beyond the schedule, for however short a time, needs a law that allows it and, before the period ends, the written approval of Legal Counsel, with the reason and the new end date. This goes before any other page of the library that allows more. Data under a hold follows section 7.
4. **Data used for a decision about a person.** Under PIPEDA, it is kept long enough for the person to obtain access after the decision (Schedule 1, clause 4.5.2), and information that is the subject of a request until any recourse is exhausted (section 8(8)). Under the Quebec private-sector Act (CQLR c. P-39.1), it is kept for at least one year after the decision (section 11), and information in a request for access or rectification that is not granted until the recourses are exhausted (section 36). The Data Protection Officer has such information recorded in the Records Register like a hold at once; the entry ends only when they confirm in writing that the recourses are exhausted.

If two laws demand different periods for the same record, Legal Counsel decides in writing, and chooses a period that meets both where there is one.

---

## 6. Secure storage and access

Records must be stored in secure, access-controlled systems with encryption applied at rest and in transit. Requirements include:

- Cloud-hosted storage must conform to ISO/IEC 27018:2025 and CSA CCM DSP controls.
- Access must follow least-privilege principles as defined in the Access Control Procedure.
- Critical records require multi-region backup and tamper-proof logging.

---

## 7. Retention hold and litigation freeze

When a record is subject to audit, investigation, or litigation, a retention hold must be applied immediately. The following controls apply:

1. The Compliance Manager documents the hold in the Records Register and notifies the relevant Data Owner.
2. Records under hold cannot be altered or deleted until Legal Counsel, in writing, formally lifts the restriction or narrows it so that it no longer covers the records; if Legal Counsel does not decide, "Late decision" in section 8 applies. Records that an investigation without a hold treats as evidence stay in the same way until Legal Counsel, after asking whoever leads the investigation or, for an outside one, its contact, confirms in writing that they are free.
3. The hold status is tracked in the Records Register until closure.
4. Where the EU AI Act orders the deletion of data under a hold (Articles 5(3) and 26(10)), Legal Counsel or the substitute decides the same day, as the [EU AI annex](../ai/jurisdictions/annex-ai-european-union.md) sets out; until then, the data is locked, nobody uses it, and nothing is deleted. The substitute is the General Counsel or the head of the legal function or, if that is the same person as Legal Counsel, a deputy or outside counsel named in advance.
5. **Erasure or correction that a law demands** (for example GDPR and UK GDPR Articles 16 and 17, PIPL Articles 46 and 47, or LGPD Articles 15, 16, and 18), with or without a request, where the retention period has not ended or a hold, an investigation, another law, or an order may stand against it:
   - **Stop and ask.** Whoever learns of such a case tells the Data Protection Officer at once. The Data Protection Officer asks Legal Counsel for a decision by a named day and has the Compliance Manager stop every deletion of the data, also at suppliers. Until the decision, the data is only stored, unless the person agrees to its use or the law allows it. Data said to be wrong may be used as the law allows, with a note of the dispute, and its earlier version is not lost.
   - **Decide.** Legal Counsel decides in writing, without undue delay and in time for the last day that the law or the order sets. The decision is filed in the Records Register:
     - *The law does not demand it:* the stop ends, and the data stays as it was. A person who asked is told under section 7.3 of the [Data Subject Rights Management Procedure](../privacy/procedure-data-subject-rights-management.md).
     - *The law demands it, but itself allows a part to be kept* (GDPR and UK GDPR Article 17(3), or a restriction under Article 23; PIPL Article 47; LGPD Article 16): a hold, another law, or an order counts only as far as that exception covers it. The part is held only for the reasons that Legal Counsel names and only while they last. It is used for nothing else, and under PIPL Article 47 it is only stored and secured. It is then erased after the check of section 8.
     - *The law demands it for the rest:* Legal Counsel lifts or narrows every hold on it. The data is erased after the check of section 8, or corrected, without undue delay, also at suppliers. Of corrected data, only the earlier version can be kept, on the conditions above.
     - *Two laws, or a law and an order, conflict:* Legal Counsel settles this in writing without undue delay, for an order after asking the court or authority. Until then, no hold is lifted, and the data is only stored.
   - **Backups.** The duty to erase also reaches copies in backups. Legal Counsel decides whether the law lets a copy stay until the backup expires (for example PIPL Article 47; in California, only until the backup is restored to an active system, or is next accessed or used for a sale, a disclosure, or a commercial purpose, 11 CCR section 7022(d)); a copy that may not stay, or no longer, is erased. While a copy stays, a backup that must block deletions stays locked, and the copy is used only for a restore or to answer an access request, which in California can end the permission to wait; under the PIPL, it is only stored and secured. After a restore, nobody uses the data before it is erased or corrected again. The Data Protection Officer keeps a list for this, with only what is needed to find the data, and tells a person who asked that a copy stays and until when, as far as section 7.3 of the procedure above allows.
   - **The rest,** such as who else is told, follows that procedure (section 6.5).
6. **Order or request of a court or an authority, of any country, about data.** It goes to Legal Counsel and the Compliance Manager at once, with the date of receipt and the last day. The data is neither deleted nor handed over before a decision in writing. Legal Counsel decides. If Legal Counsel is away or has not decided, the substitute of item 4 decides from five business days before the last day or from half of the period, counted from receipt, whichever comes first; in a period of five business days or less, from receipt. If the substitute is silent too, the court or authority gets a truthful interim answer in time, which says that no decision has been made yet, and any extension that the law allows is asked for or used in time. Silence is neither a refusal nor a consent, and the last day still binds. A request that the [EU Data Act Requests Procedure](../compliance/procedure-eu-data-act-requests.md) covers also goes to the Chief Compliance Officer at once, who, or whose deputy, decides on handing over data as that procedure sets out; that decision allows no deletion.
7. **Deletion by a system.** The Compliance Manager at once stops every deletion by a system, also at suppliers, of records that a known hold, investigation, law, or order requires to be kept. The stop is limited to the records concerned as soon as they are known, lasts as long as its reason, and does not cover data that a decision under item 4 or 5 orders to be erased.
8. **Restricted data.** Personal data is only stored, and not destroyed, while its processing is restricted or a request for this is open, even if its retention period has ended, unless the person agrees to another use or GDPR or UK GDPR Article 18(2) allows it. The Data Protection Officer has it recorded in the Records Register like a hold at once. The entry ends only after the Data Protection Officer confirms in writing that the person was told of the refusal (Article 12(4)) or, before the restriction was lifted, of its end (Article 18(3)). If a law demands the erasure, item 5 applies, unless the person asked for restriction instead because the processing was unlawful or they need the data for legal claims (Article 18(1)(b) and (c)).

---

## 8. Secure destruction

Upon expiration of the applicable retention period, records must be securely destroyed using an approved method, or, for Public paper, may go to normal disposal under section 8.1. Destruction proceeds only once the hold check confirms that no hold or investigation applies to the records. The hold check must be completed immediately before destruction. Where destruction is queued, scheduled or handed to a contracted disposal service, the check is completed immediately before the records are released for destruction. An order, request, or permission to a supplier to delete records is such a release: it goes out only after the check. If a hold or investigation comes to apply before destruction is complete, the Compliance Manager must stop or recall the destruction as soon as the Compliance Manager learns of the change. Legal Counsel or the Incident Commander, on applying or learning of a hold or investigation that covers records released or scheduled for destruction, must notify the Compliance Manager without delay. For security P3 and P4 where no Incident Commander is assigned, the SOC lead, on learning of an investigation that covers records released or scheduled for destruction, must notify the Compliance Manager without delay. For security P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 3) must do the same. The hold check is the two-part check that rule 2 of the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 applies to devices, adapted here to records. Both parts must be complete:

1. The Compliance Manager checks both the retention hold status in the Records Register (section 7) and the legal hold status in the GRC platform (the Legal holds section of [`governance/register-data-retention-schedule.md`](register-data-retention-schedule.md)). A check of only one of those two records does not complete this part.
2. Those records show only holds that have been recorded, so they cannot complete the check on their own. Legal Counsel must confirm in writing that no legal hold or retention hold is required but not yet recorded, and that no investigation by an external authority treats the records as evidence. Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 3), must confirm whether an investigation under [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) treats the records as evidence.

**Late decision.** Where Legal Counsel is away or has not decided, the substitute (section 7, item 4) decides in writing, without delay. Until then, nothing is destroyed or deleted, but the date that a law or an order sets still binds.

- **When.** Five business days after the request for the hold check or for a decision under section 7. Where a law or an order sets an earlier last day, in time for that day; whoever asks names the day to both at once. Section 7, items 4 and 6, set their own times.
- **What the substitute decides.** Under this standard, only what Legal Counsel says on holds and in the decisions of section 7, items 4 to 6, and, after the same enquiry as in item 2 there, whether an investigation by an external authority treats the records as evidence. This holds also where another page of the library names only Legal Counsel for it. The substitute also decides on refusals of people's requests about their data, and on the wording of the answers, as and when section 7.3 of the [Data Subject Rights Management Procedure](../privacy/procedure-data-subject-rights-management.md) sets.
- **What the substitute does not decide.** Whether an investigation under the Security Incident Response Procedure treats the records as evidence: this stays with the roles that part 2 names. Until they confirm, the records stay, but such a date still binds.
- **If a decision is likely to come too late,** Executive Management is told. It makes sure that Legal Counsel or the substitute decides, and does not decide itself.

The steps of rule 2 that apply only to devices, such as the remote lock within 1 hour, do not apply to records.

**Anonymous instead of deleted.** Making personal data in records anonymous counts as deletion only where Legal Counsel confirms this for the country concerned. This holds for all records, on every page of the library that lets data be made anonymous when its time is over.

### 8.1 Acceptable destruction methods

| Media Type | Accepted Methods |
|---|---|
| **Paper (Public)** | Normal disposal (see [`governance/register-key-terms-and-definitions.md`](register-key-terms-and-definitions.md)), which §3 of the Media Handling and Transport Procedure allows for Public paper, or any method the Paper / Physical row accepts. The section 8 hold check still applies; section 8.2 sets out the documentation |
| **Paper / Physical** | Cross-cut shredding or contracted secure disposal service; for Confidential and Restricted records, cross-cut shredding at DIN 66399 Level P-4 or higher, or a contracted secure document destruction service that meets an equivalent standard, as §7.3 of the Media Handling and Transport Procedure requires (strip-cut shredding is not accepted). Electronic storage media follow the Electronic / Digital rows |
| **Electronic / Digital (Public, Controlled and Internal)** | Secure overwrite (IEEE 2883-2022 Clear) for hard disk drives only, since overwrite is unreliable on flash media; or IEEE 2883-2022 Purge or Destruct, on the conditions below the table |
| **Electronic / Digital (Confidential and Restricted)** | IEEE 2883-2022 Purge or Destruct, on the conditions below the table; IEEE 2883-2022 Clear is not accepted. For Restricted data, the CISO judges whether the data must stay confidential for a long time; where it must, cryptographic erase is used only where the CISO confirms that the encryption is expected to stay adequate for as long as the data stays sensitive (NIST SP 800-88 Rev. 2 §3.2.2), and the confirmation is recorded under section 8.2 |

**Conditions for both Electronic / Digital rows:**

- **Purge** includes cryptographic erase only where the prerequisites in IEEE 2883-2022 6.5.3 are met. For ATA, SCSI and NVMe storage devices, cryptographic erase must not be used if the device does not support encryption, supports none of the techniques specified in IEEE 2883-2022 8.4.3.5, enabled encryption only after sensitive data were stored, contains both encrypted and unencrypted data, or has any unencrypted NVMe namespace (IEEE 2883-2022 8.4.3.5). It is also subject to the condition on backed-up or escrowed keys in §8.2 of the Data Classification and Handling Standard (NIST SP 800-88 Rev. 2 §§3.2.2 and 3.2.3).
- **Destruct** means disintegration, incineration or melting; for optical media, the techniques in IEEE 2883-2022 8.3.1.3, including CD-only grinding and optical media shredding to the specified particle dimensions. It follows §7.2 of the Media Handling and Transport Procedure.
- The media-specific requirements in §7.1 of that procedure apply.

Select the applicable Electronic / Digital row using the highest classification of data the media has held (§7.1 of the Media Handling and Transport Procedure), applying the multiple-classification rule in §3 of [`operations/procedure-media-handling-and-transport.md`](../operations/procedure-media-handling-and-transport.md).

Select the applicable paper row using the highest classification of information the paper holds, applying the same multiple-classification rule. The Paper (Public) row applies only where all information on the paper is Public; paper that holds any information classified above Public, including paper that also holds Public information, follows the Paper / Physical row. The Paper (Public) row covers paper only; other physical records follow the Paper / Physical row at every classification, and electronic storage media follow the Electronic / Digital rows.

### 8.2 Destruction documentation

All destruction actions, other than normal disposal of Public paper under section 8.1, must be logged in the Destruction Register, except the destruction of a cryptographic key: one note in the Key Lifecycle Register is enough (section 5.5 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md)). Where records are destroyed by destroying their key (cryptographic erase), the destruction of the records is still logged here. A decision to keep data past its retention period because cryptographic erasure is the only purge option and the encryption's adequacy cannot be confirmed (§8.2 of the Data Classification and Handling Standard) is also logged there. Each entry must include the following; an entry for such a decision includes each field only where it applies:

- Record identifier and classification level.
- Destruction method applied and, for cryptographic erase of Restricted data, a reference to the CISO's confirmation that the encryption is expected to stay adequate, where §8.2 of the Data Classification and Handling Standard requires one.
- Date of destruction (if completed) or, for a decision to keep data past its retention period under §8.2 of the Data Classification and Handling Standard, the date of that decision and, where section 5 requires it, a reference to Legal Counsel's written approval of the ad hoc retention.
- Role of responsible person.
- Hold check outcome and date, who gave each part 2 confirmation, and a reference to Legal Counsel's written confirmation (section 8).
- Date released for destruction (where queued, scheduled or contracted), and any stop or recall, with the date the hold or investigation became known to the Compliance Manager and the date of the stop or recall.
- Witness signature (required for physical destruction other than normal disposal of Public paper).

Normal disposal of Public paper under section 8.1 needs no Destruction Register entry and no witness signature, but it proceeds only once the section 8 hold check is complete. The Compliance Manager records the hold check outcome and date, and a reference to Legal Counsel's written confirmation, in the Records Register as the evidence for the quarterly review in section 11.1.

Certificates of Destruction must be retained for a minimum of 7 years from the date of destruction.

---

## 9. AI dataset and model record retention

AI training datasets without personal data, test results, and model versions must be retained to support audit and reproducibility obligations, for the period in the RRS register or, where it has no row, in section 5.1. Personal data in test results and model versions follows section 5.2, item 3. A dataset with personal data is kept only until its own end date, which the AI Data Steward and the Data Protection Officer set and record under that item before the dataset is used or, for one already in use, without delay. Special categories of personal data used to detect and correct bias under Article 4a of the EU AI Act are deleted once the bias has been corrected or that date is reached, whichever comes first (Article 4a(1)(e)). The records below stay for their own period. ISO/IEC 42001:2023 §7.5.3 requires documented-information controls, including retention and disposition, rather than prescribing this record set. Required records include:

- Dataset lineage and source validation documentation.
- Model architecture and configuration files.
- Training parameters, bias testing results, and validation metrics.
- Explainability reports and decision logs.

Retention ensures that traceability is preserved under EU AI Act Articles 11 and 18 and Annex IV, OECD AI Principles (2019, updated 2024), and Canada AIDA (Bill C-27 lapsed January 2025; section reference retained as a record of the proposed law). When the period for an AI dataset with personal data ends, the personal data must be deleted under section 8, in accordance with ISO/IEC 27701:2025 (privacy information management; section numbering changed in 2025 standalone revision). Making it anonymous counts as deletion only where Legal Counsel confirms this for the country concerned.

---

## 10. Sector-specific retention overlays

Where the organization participates in a sector-specific programme that imposes its own retention obligations (for example, BASC for trade and logistics operations, sector-specific financial-services or healthcare regulations), the corresponding sector annex defines the additional retention categories, minimum retention periods, and destruction requirements. See [`compliance/`](../compliance/) and the sector-specific compliance annexes in [`compliance/`](../compliance/).

Sector overlays extend (do not contradict) the retention requirements defined elsewhere in this standard. Where the overlay specifies a longer retention period than the base requirement, the longer period applies, within the limits of section 5.2.

---

## 11. Monitoring and compliance

### 11.1 Quarterly reviews

Quarterly reviews confirm:

- Timely destruction of records whose retention period has expired.
- No records deleted while subject to an active hold.
- Destruction stopped or recalled, as soon as the Compliance Manager learned of the change, where a hold or investigation came to apply before destruction was complete, and the Compliance Manager was notified without delay.
- No records destroyed without a hold check completed immediately before destruction, or immediately before release for queued, scheduled or contracted destruction, and Legal Counsel's written confirmation.
- Compliance with privacy and AI recordkeeping standards.

Non-compliance identified during reviews triggers investigation under the Corrective and Preventive Action (CAPA) Procedure.

### 11.2 Annual audit

Annual audits verify:

- Retention practices across all domains.
- Evidence of destruction and completeness of the Destruction Register.
- System access logs and access control compliance.

---

## 12. Framework alignment

| Framework | Relevance |
|---|---|
| ISO 15489-1:2016 | Records management: concepts and principles |
| ISO/IEC 27002:2022 §5.33, §8.10 | Protection of records and retention schedules; information deletion when no longer required |
| ISO/IEC 27701:2025 | Data Retention and Deletion (privacy information management system; section numbering changed in 2025 standalone revision) |
| COBIT 2019 APO14.09, DSS01 | Data archiving and retention; managed operations |
| CSA CCM v4.1 DSP-16 | Data Retention and Deletion |
| CSA CCM v4.1 DSP-02 | Secure Disposal |
| ISO/IEC 27040:2024 §10.6.7 | Proof of sanitization: sanitization records and certificates |
| NIST SP 800-88 Rev. 2 §4.6 | Certificate of sanitization for each sanitized medium |
| ISO/IEC 42001:2023 §7.5.3 | Control of documented information (retention and disposition) |
| EU AI Act Annex IV | AI System Documentation |

Sector-specific framework alignments (for example, BASC International Standard v6 2022 and WCO SAFE Framework 2025 edition for trade and customs records retention) apply where the organization participates in a covered programme; see [`compliance/`](../compliance/).

---

*This document is released under the CC BY-SA 4.0 licence.*



**End of Document**
