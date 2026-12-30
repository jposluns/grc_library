# Cloud Exit and Data Portability Standard

**Document Title:** Cloud Exit and Data Portability Standard\
**Document Type:** Standard\
**Version:** 2.1.0\
**Date:** 2026-12-30\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`supply-chain/framework-supplier-and-cloud-governance.md`](framework-supplier-and-cloud-governance.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../risk/standard-third-party-and-supply-chain-risk.md), [`operations/register-asset-inventory.md`](../operations/register-asset-inventory.md), [`governance/policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md)\
**Classification:** Public\
**Category:** Supply Chain\
**Review Frequency:** Annual\
**Repository Path:** [`supply-chain/standard-cloud-exit-and-data-portability.md`](standard-cloud-exit-and-data-portability.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard defines the requirements for planning, managing, and executing the exit from any cloud service provider or SaaS platform, and for ensuring portability of organizational data and workloads between platforms. It ensures that the organization is not locked into any single cloud provider without a documented exit path, and that all cloud contracts include minimum data portability and deletion rights.

---

## 2. Scope

1. Applies to all cloud services, SaaS platforms, and managed services hosting organizational data or running organizational workloads.
2. Covers data portability requirements, exit planning obligations for new and existing contracts, and the process for executing a planned or emergency exit.
3. Applies to IT Operations, infrastructure programme teams, and Procurement when evaluating or contracting new cloud services.

---

## 3. Governance and accountability

| Role | Responsibility |
| --- | --- |
| **CISO** | Owns this standard; approves cloud exit plans; co-approves waivers of portability requirements as security-related exceptions (in an area of the CISO, the CISO's superior does) per the Section 8 exception path ([Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) §4.2.2 risk-tier pathway). |
| **IT Operations / Cloud Team** | Maintains exit plans for all in-scope cloud services; executes exit procedures when required. |
| **Procurement / Legal** | Ensures that data portability and exit rights are included in all cloud and SaaS contracts before signature. |
| **Internal Audit** | Reviews exit plan currency and contract compliance annually. |

---

## 4. Contract requirements

All new cloud and SaaS contracts must include the following provisions before signature. Procurement must confirm their presence; contracts without these provisions require an exception approved under Section 8 before execution.

1. **Data export right:** The provider must allow the organization to export all data in a documented, machine-readable format, non-proprietary unless item 4 permits otherwise, at any time during the contract term and for an agreed export window of at least 30 calendar days following contract termination. The provider must preserve the data and access needed to exercise this right throughout that window. The organization must verify the completeness, integrity, readability, and receipt of the export in organization-controlled storage before deletion. The organization may expressly authorize an earlier end to the export window in writing after that verification, identifying the data covered; completion of an export alone does not waive the remaining window. If verification is incomplete when the agreed window ends, the provider must preserve the affected data and export access until verification is completed, and the organization must escalate the delay to Legal and the Contract Owner.

2. **Data deletion confirmation:** For each identified data scope, the deletion period begins only after both the agreed export window has ended and the organization has recorded successful export verification, or after the organization has expressly authorized an earlier end to that window following verification under item 1. The contract must define the period for securely deleting all provider-held and subprocessor-held copies, including backups, and the deadline for written deletion confirmation. For AI suppliers, deletion must be completed within 30 calendar days of this trigger and written certified confirmation must be provided within 5 business days of completion, as required by [`supply-chain/procedure-third-party-ai-due-diligence.md`](procedure-third-party-ai-due-diligence.md), Section 6.4. Only specifically identified records subject to a mandatory legal or corpus retention requirement, or to a retention hold (section 7 of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md)), may remain; the confirmation must identify those records, the retention basis, and the applicable retention period. Such records must be segregated, access-restricted, used only for the required retention purpose, and deleted when that requirement expires. This sequence governs termination-triggered deletion instructions and generic exit timeline summaries for cloud and SaaS services; termination alone must not trigger deletion that defeats item 1.

3. **Exit assistance:** For Tier 1 and Tier 2 services (per the Asset Inventory Register), the contract must include an exit assistance period of at least 30 calendar days during which the provider supports migration activities, and the organization's right to extend that period once. Where the migration needs longer, the organization uses this right.

4. **No data lock-in:** Export formats must be non-proprietary by default. A proprietary data format is acceptable only where a migration path or tool for it is documented and approved at contract entry.

5. **Minimum under the EU Data Act:** Where Chapter VI of Regulation (EU) 2023/2854 applies (providers that serve customers in the EU, since 12 September 2025, Article 50; exemptions in Article 31), the contract must give at least the following, in every tier. Items 1 to 4 apply as well.
   - **Notice:** at most two months (Article 25(2)(d)).
   - **Transition:** at most 30 calendar days after the end of the notice period or, if the provider shows that this is technically unfeasible, at most seven months (Article 25(2)(a) and (4)). The organization may extend it once (Article 25(5)).
   - **Data retrieval:** at least 30 calendar days after the transition (Article 25(2)(g)).
   - **Switching charges:** none from 12 January 2027; until then, at most the costs directly linked to the switch (Article 29(1) to (3)).

---

## 5. Cloud exit plan requirements

An exit plan must exist for every cloud service hosting Tier 1 or Tier 2 assets. Exit plans are maintained by IT Operations and reviewed annually.

Each exit plan must document:

1. The target alternative platform or self-hosted option.
2. The data export method and format.
3. Estimated time to complete a full migration.
4. Dependencies that would be affected during migration (integrations, downstream systems, customers).
5. The last date the exit plan was tested or validated.

Exit plans for Tier 3 and Tier 4 services are recommended but not mandatory. New Tier 1 and Tier 2 services must have an exit plan documented before entering production.

---

## 6. Data portability standards

Data stored in cloud platforms must be exportable in open or widely supported formats, non-proprietary by default under Section 4 item 4:

| Data Type | Required Export Format |
| --- | --- |
| Structured data (databases) | SQL dump, CSV, or JSON; a proprietary binary format only with a migration path or tool documented and approved at contract entry (Section 4 item 4) |
| Email and calendar | MBOX or EML for email; PST, a proprietary format, only with a migration path or tool documented and approved at contract entry (Section 4 item 4); iCal for calendar |
| Documents and files | PDF, or a native format where it is non-proprietary; a proprietary native format only with a migration path or tool documented and approved at contract entry (Section 4 item 4); documents must be exportable via platform-provided tools |
| Infrastructure configuration | Infrastructure-as-code (e.g., Terraform or equivalent); a provider-specific format such as ARM templates only with a migration path or tool documented and approved at contract entry (Section 4 item 4); configuration must be version-controlled |
| Logs and audit data | JSON or CSV with defined schema; data must be exportable to meet retention requirements |

---

## 7. Exit triggers

An exit plan must be activated when any of the following occur:

- A provider announces service discontinuation.
- A provider is acquired and the acquirer is assessed as a security or compliance risk.
- Contractual terms change materially and negotiation fails.
- A security incident at the provider results in confirmed or suspected organizational data exposure.
- The CISO determines that continued use of the service presents unacceptable risk.

Emergency exits follow the Incident Response and Crisis Management escalation paths as appropriate.

---

## 8. Exceptions

Where a cloud provider cannot meet the contract requirements in this standard, for example, a commodity SaaS tool with no data export capability, the service may still be used for non-Confidential, non-Restricted data with an exception approved through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (with CISO co-approval, or in an area of the CISO that of the CISO's superior, as a security-related exception) and a documented risk acceptance recorded per [`risk/procedure-risk-acceptance.md`](../risk/procedure-risk-acceptance.md), cross-referenced to that exception register entry.

---

## 9. Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| CSA CCM v4.1 | IPY-01, IPY-03 through IPY-04: Interoperability & Portability | Cloud exit and portability controls |
| ISO/IEC 27001:2022 | Annex A.5.20: Addressing information security within supplier agreements | Supplier contract requirements |
| NIST SP 800-53 Rev. 5 | SA-9: External System Services | Third-party cloud service controls |
| GDPR (Regulation (EU) 2016/679) | Article 28(3)(g): return of personal data at the end of the provision of services | For personal data the provider processes on the organization's behalf, the Section 4 item 1 export right and post-termination export window give contractual effect to the controller's choice that the processor "returns all the personal data to the controller after the end of the provision of services relating to processing"; the article does not itself require item 1's machine-readable formats, non-proprietary by default under item 4, or during-term export access, and Article 20 (a data subject's right to portability against a controller) is not implemented by this standard |
| EDPB Guidelines 07/2020 on the concepts of controller and processor, Version 2.1 (20 September 2022; Version 2.0 adopted 7 July 2021) | Part II, section 1.3.7, paragraphs 139 to 142: Article 28(3)(g) GDPR (deletion or return of personal data at the end of processing) | For personal data held by a processor, supports the Section 4 item 2 deletion-confirmation requirement: secure deletion of all copies, confirmed to the controller within an agreed timescale and manner, with copies kept only where EU or Member State law requires further storage; item 2's corpus-retention exception and its legal-retention exceptions under law other than EU or Member State law are outside this reference |
| EU Data Act (Regulation (EU) 2023/2854), Chapter VI: Switching between data processing services | Article 25(2): switching contract terms, including point (g), "a minimum period for data retrieval of at least 30 calendar days, starting after the termination of the transitional period that was agreed between the customer and the provider of data processing services, in accordance with point (a) of this paragraph and paragraph 4"; point (h), full erasure of all exportable data and digital assets generated directly by the customer or relating to the customer directly, after the expiry of that retrieval period or of a later agreed period, provided that the switching process has been completed successfully; point (a)(i), reasonable assistance in the switching process; and point (b), support for the customer's exit strategy; with Article 23 (removal of obstacles to switching and porting) and Article 30(5) (export, at the customer's request, of all exportable data "in a structured, commonly used and machine-readable format" when switching between services of the same service type for which no common specifications or harmonized interoperability standards have been published in the central Union standards repository under Article 35(8)) | Scope differs: the Data Act imposes these obligations directly on providers of data processing services offered to customers in the Union; this standard states the customer's side, the contract provisions Procurement must obtain under Section 4. Section 4 item 1's post-termination export window of at least 30 calendar days is as long as the Article 25(2)(g) minimum data-retrieval period, but runs from contract termination, while that period runs from the end of the transitional period, as item 5 has it; item 2's verified-deletion sequence corresponds in part to Article 25(2)(h); among other differences, it also governs deletion on termination without a switch, which point (h)'s successful-switching condition does not reach, and it lets specifically identified records under a mandatory legal or corpus retention requirement remain, which point (h) does not provide for, and it covers data and its copies but not the digital assets, such as applications, that point (h) also covers; item 3's exit assistance of at least 30 calendar days, which the organization may extend once, corresponds in part to Article 25(2)(a)(i) and (b), since this standard requires it for Tier 1 and Tier 2 services only; item 4's no-lock-in requirement and the Section 6 export formats correspond in part to Article 23 and Article 30(5): they address format obstacles to porting data only, and they require a non-proprietary format by default but accept a proprietary format with a migration path or tool documented and approved at contract entry, whereas Article 30(5) requires a structured, commonly used and machine-readable format and Article 23 also covers commercial, contractual and organizational obstacles and functional equivalence; item 5 makes the limits of Articles 25 and 29 on notice, transition, retrieval, and charges the minimum. The adopted Digital Omnibus on AI, Regulation (EU) 2026/1744, does not amend Regulation (EU) 2023/2854; this row reflects Regulation (EU) 2023/2854 as published in OJ L, 22.12.2023 |

---

**End of Document**
