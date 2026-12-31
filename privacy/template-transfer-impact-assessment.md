# Transfer Impact Assessment (TIA) Template

**Document Title:** Transfer Impact Assessment (TIA) Template\
**Document Type:** Template\
**Version:** 1.3.0\
**Date:** 2026-12-31\
**Owner:** Data Protection Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](procedure-privacy-impact-and-cross-border-transfer.md), [`privacy/register-cross-border-data-flow.md`](register-cross-border-data-flow.md), [`privacy/template-dpia.md`](template-dpia.md), [`privacy/template-record-of-processing-activities.md`](template-record-of-processing-activities.md), [`privacy/standard-pseudonymization-and-anonymization.md`](standard-pseudonymization-and-anonymization.md), [`privacy/jurisdictions/annex-privacy-european-union.md`](jurisdictions/annex-privacy-european-union.md), [`privacy/charter-privacy-management-programme.md`](charter-privacy-management-programme.md)\
**Classification:** Public\
**Category:** Privacy\
**Review Frequency:** Annual and upon material processing, jurisdiction, or regulatory change\
**Repository Path:** [`privacy/template-transfer-impact-assessment.md`](template-transfer-impact-assessment.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This template is the instrument that records and evidences a **Transfer Impact Assessment (TIA)**: the documented assessment an organization completes before transferring personal data to a third country in reliance on an Article 46 transfer tool, to confirm that the tool secures, in the destination country, a level of protection essentially equivalent to that guaranteed within the EEA. It operationalizes the **six-step methodology in the EDPB Recommendations 01/2020 on measures that supplement transfer tools** (attributed; the methodology is articulated by the European Data Protection Board, not reproduced verbatim here) and evidences compliance with **GDPR Chapter V** (Regulation (EU) 2016/679, Articles 44 to 49).

The assessment exists because **GDPR Article 46(1)** permits a transfer on the basis of appropriate safeguards only where "enforceable data subject rights and effective legal remedies for data subjects are available", and the effectiveness of those safeguards depends on the law and practice of the destination country. Where the destination country's law (for example its government-access and surveillance regime) would undermine the Article 46 tool, the transfer may proceed only if supplementary measures bring the protection back up to the required standard, or it must be suspended.

A populated TIA is operationally sensitive: complete it as a working document, not as published content.

## Scope

This template applies wherever the organization transfers, or proposes to transfer, personal data to a third country or international organization in reliance on an **Article 46** appropriate-safeguards tool (Commission Standard Contractual Clauses, binding corporate rules, or another Article 46 mechanism).

It does **not** apply where:

- the transfer is covered by a European Commission **adequacy decision under Article 45** that covers this importer, its sector, and this transfer, as the first row of Section 2 asks (no TIA is required, though the adequacy decision's continued validity, and that it still covers the importer, must be monitored: Articles 5(2), 24(1), and 44); or
- the transfer relies on an **Article 49 derogation** (explicit consent, contract necessity, important reasons of public interest, legal claims, vital interests, or the compelling-legitimate-interests last resort), which has its own conditions and is not a substitute for a general transfer mechanism.

The controlling process is the [cross-border transfer procedure](procedure-privacy-impact-and-cross-border-transfer.md); this template is the instrument that procedure invokes for EEA-origin transfers, and the completed TIA is referenced from the [cross-border data flow register](register-cross-border-data-flow.md). Where a transfer is also governed by another regime (for example China PIPL), the strictest applicable requirement governs, per that procedure.

## How to use this template

1. Complete **Section 1** to map the transfer precisely.
2. Work **Sections 2 to 6** in order; they follow the EDPB six-step methodology. Each step must be completed before the next is meaningful.
3. Record the overall outcome and the committed supplementary measures in **Section 7**, with sign-off.
4. Record the TIA reference in the corresponding [cross-border data flow register](register-cross-border-data-flow.md) entry and in the Record of Processing Activities.
5. Re-run the assessment on the triggers in Section 6.

Fill the right-hand cells of each table. A field left blank is an incomplete assessment, not a passed one.

## Section 1. Know the transfer (Step 1: mapping)

| Field | Required content |
| --- | --- |
| Transfer name and identifier | Stable identifier, cross-referenced from the cross-border data flow register and the Record of Processing Activities. |
| Exporter | The EEA controller or processor exporting the data. |
| Importer | The third-country recipient (controller, processor, or sub-processor) and its role. |
| Destination country or countries | The third country or international organization receiving the data, including onward-transfer destinations. |
| Categories of personal data | The data fields transferred, and why the purpose needs each: only data that is adequate, relevant, and necessary may go (Article 5(1)(c); EDPB Recommendations 01/2020, paragraph 11). Flag special-category data (Article 9) and data of children or other vulnerable individuals. |
| Categories of data subjects | Whose data is transferred. |
| Purpose and processing in the destination | What the importer does with the data, in which sector (for example telecommunications or finance, because the law that applies can depend on it), and the systems involved. |
| Transfer mechanics | The technical path (direct, via sub-processor, cloud storage location, or remote access, which is also a transfer, for example for support: EDPB Recommendations 01/2020, paragraph 13), including whether the data is in the clear at any point. |

## Section 2. Identify the transfer tool (Step 2)

| Field | Required content |
| --- | --- |
| Is this transfer covered by an Article 45 adequacy decision? | Yes / No. Yes only with evidence that the decision covers this importer, its sector, and this transfer, not only the country. For example, for the United States: the importer is on the Data Privacy Framework List now (Decision (EU) 2023/1795, Article 1) and, for data on employees transferred in the employment relationship, its certification covers human resources data (Annex I to that decision); for Canada: the importer is a commercial organization that the decision covers. If yes, no TIA is required; record the decision and the evidence, monitor both, and stop here. If no, go on with this template. |
| The Article 46 tool relied on | Name the specific instrument and module or set of clauses. The [transfer procedure](procedure-privacy-impact-and-cross-border-transfer.md) (Step EU-1) names two tools: Commission Standard Contractual Clauses (Article 46(2)(c)) and, within a group, binding corporate rules (Articles 46(2)(b) and 47). The GDPR has others: a binding instrument between public authorities (Article 46(2)(a)); clauses adopted by a supervisory authority and approved by the Commission (Article 46(2)(d)); an approved code of conduct or certification mechanism with binding and enforceable commitments of the importer (Article 46(2)(e) and (f)); and, with the supervisory authority's authorization, ad hoc clauses or administrative arrangements between public authorities (Article 46(3)). A code of conduct or certification needs its own effectiveness analysis in Section 3; for certification, see the EDPB's **Guidelines 07/2022 on certification as a tool for transfers** (Version 2.0, adopted 14 February 2023). |
| Is an Article 49 derogation being relied on instead? | If so, this template does not apply; the derogation's own conditions govern, and a derogation is not a repeatable general transfer mechanism. |
| Status of the tool | Executed / in negotiation; the date and the parties bound. |

## Section 3. Assess the effectiveness of the tool in the destination (Step 3)

This is the Schrems II assessment: whether anything in the destination country's law or practice would prevent the Article 46 tool from securing essentially equivalent protection, with particular attention to public-authority and government access to the transferred data.

| Factor | Assessment | Rationale and evidence |
| --- | --- | --- |
| The destination country's laws relevant to the transfer (data protection, government access, surveillance, retention). | | |
| Whether public authorities in the destination can access the data, on what legal basis, and with what limits. | | |
| Whether a third-country authority's demand to transfer or disclose the data would have a basis in an international agreement (GDPR Article 48); a court judgment or administrative order not founded on such an agreement (for example a mutual legal assistance treaty) is not, by itself, a lawful ground for the importer to disclose. | | |
| Whether data subjects have enforceable rights and effective legal remedies in the destination (Article 46(1)). | | |
| Whether independent oversight of public-authority access exists. | | |
| Relevant sources consulted (legislation, supervisory-authority guidance, case law, government-access transparency). Each must be relevant, objective, reliable, verifiable, and public or otherwise accessible. The importer's documented experience of access requests is only an additional source: its law must allow it to speak about them, and other sources must support it. That it has had no request is never decisive by itself (EDPB Recommendations 01/2020, paragraphs 46 and 47). | | |
| **Conclusion**: does the Article 46 tool, on its own, secure essentially equivalent protection? | | |

## Section 4. Identify and adopt supplementary measures (Step 4)

Complete this section only where Section 3 concludes the tool alone is not effective. Supplementary measures must address the specific deficiency identified, and a measure that does not address the identified risk does not make the transfer lawful. Contractual and organizational measures alone are generally not enough against access by public authorities that rests on problematic law or practice (EDPB Recommendations 01/2020, paragraph 53): where Section 3 finds such access, adopt a technical measure too, or record why the others are enough in this case.

| Measure type | Measure adopted | How it addresses the Section 3 deficiency |
| --- | --- | --- |
| Technical (for example strong encryption with keys held only in the EEA, pseudonymization per [`privacy/standard-pseudonymization-and-anonymization.md`](standard-pseudonymization-and-anonymization.md), split or multi-party processing). Where problematic law or practice applies to the transfer and the importer needs the data in the clear, also by remote access, the EDPB sees no effective technical measure (paragraphs 94 to 97). Pseudonymization counts only if all of this is met (EDPB Recommendations 01/2020, paragraph 85): without additional information, the data cannot be attributed to a person or single one out; only the exporter holds that information, kept separately in a Member State, or with an entity it trusts in the EEA or in a country with essentially equivalent protection; safeguards prevent its disclosure, and the exporter alone controls re-identification; and an analysis shows that the destination's authorities cannot identify the person with what they may already have. | | |
| Contractual (for example transparency on access requests, warranties, audit rights, commitments to challenge unlawful requests). | | |
| Organizational (for example access-request logging and notification, internal policy, data-minimization before transfer, governance of onward transfers). | | |
| **Conclusion**: with the supplementary measures applied, is essentially equivalent protection achieved? | | |

## Section 5. Procedural steps (Step 5)

| Field | Required content |
| --- | --- |
| Formal adoption of supplementary measures | Where supplementary measures are relied on, how they are bound (amended clauses, technical configuration, documented procedure). |
| Re-execution or amendment of the Article 46 tool, if required | Whether the measures require a change to the clauses or arrangement. |
| Supervisory-authority consultation, where required | Whether the chosen path requires authorization or consultation, and its status. |
| Decision to proceed, pause, or suspend | The transfer proceeds only where essentially equivalent protection is established; otherwise it is paused or suspended. Also record how, and by which role, the transfer is stopped promptly if the importer breaks or cannot honour its commitments, or if the supplementary measures no longer work (EDPB Recommendations 01/2020, paragraph 68). |

## Section 6. Re-evaluation (Step 6)

Re-run this assessment:

- At appropriate intervals defined by the risk of the transfer: at least annually where the cross-border data flow register rates it High ([Register governance](register-cross-border-data-flow.md#register-governance)). For a transfer rated Low or Medium, that register sets no interval: decide one, and enter the date in Section 7.
- On any material change to the destination country's law or practice (for example a new surveillance law or a relevant court judgment), which the exporter monitors on an ongoing basis (EDPB Recommendations 01/2020, paragraph 67).
- On any material change to the transfer (new data categories, new importer or sub-processor, new onward transfer, changed purpose).
- On any change to the validity of the Article 46 tool relied on, or to the destination's adequacy status (adoption, amendment, or invalidation of a decision; Step EU-5 of the [transfer procedure](procedure-privacy-impact-and-cross-border-transfer.md)).
- On a notice from the importer that it cannot comply, or that its law or practice no longer fits the tool; on a breach of the tool by the importer; and on an order of the supervisory authority about the transfer (Article 58(2)(j)).

Where the importer is in breach of the Standard Contractual Clauses or cannot comply with them, do not wait for the new assessment: the exporter suspends the transfer until compliance is restored or the contract ends (Decision (EU) 2021/914, Clause 16(b)). The exporter may end the contract, as far as it concerns the processing of personal data under the clauses, in three cases: compliance is not restored within a reasonable time, at most one month from the suspension; the breach is substantial or persistent; or the importer does not comply with a binding decision of a competent court or supervisory authority on its obligations under the clauses. With more than two parties, it may do so only towards the party concerned, unless the parties have agreed otherwise. In each case it tells the supervisory authority of the non-compliance and, if it is a processor, also the controller (Clause 16(c)). It also suspends at once if the supervisory authority or, where the exporter is a processor (Module Three), the controller instructs it to (Clause 14(f)). After a suspension under Clause 14(f), it may also end the contract, as far as it concerns the processing of personal data under the clauses; Clause 16(d) and (e) then apply.

## Section 7. Outcome, decision, and sign-off

| Field | Required content |
| --- | --- |
| Overall verdict | The transfer may proceed under the Article 46 tool (with the committed supplementary measures) / may not proceed and is paused or suspended. |
| Committed supplementary measures | The measures relied on in Section 4 that must be implemented and maintained. |
| Residual risk and its acceptance | Any residual risk after the measures. If it remains high, before the transfer starts: the DPO's written advisory opinion, acceptance by the Executive Committee with a written reason, and sign-off by Legal Counsel. If the DPO advises against the transfer: the DPO's written advisory opinion and the decision of the Executive Committee with a written reason ([transfer procedure](procedure-privacy-impact-and-cross-border-transfer.md), Step 5.1). Acceptance cannot replace essentially equivalent protection: without that, the transfer does not proceed. |
| Record of Processing Activities reference | The activity identifier this TIA is linked from. |
| Cross-border data flow register reference | The register entry whose TIA-reference field points to this assessment. |
| Assessor | Role that completed the TIA. |
| Date completed | |
| DPO review | Date of DPO review and the DPO's opinion on whether the transfer may proceed. |
| Approver | Role with authority to approve the transfer on the basis of this TIA. Where the residual risk remains high, or the DPO advises against the transfer, this is the Executive Committee (Step 5.1). For any other transfer to a jurisdiction that lacks adequate protection, it is the CIO, in writing (Step 5.1). For the rest, it is whoever is responsible for the data use (Step 5.1). |
| Date approved | |
| Date of next scheduled review | Per Section 6; for every transfer, also one rated Low or Medium. |

## Framework alignment

| Reference | Provision | Relevance to this template |
| --- | --- | --- |
| GDPR (Regulation (EU) 2016/679) | Article 44 | General principle that all Chapter V conditions must be met so the level of protection is not undermined. |
| GDPR | Article 45 | Adequacy decisions; where one applies, a TIA is not required (Section 2). |
| GDPR | Article 46 | Appropriate-safeguards transfer tools (Standard Contractual Clauses, binding corporate rules); Article 46(1) requires enforceable rights and effective remedies, the basis this TIA assesses. |
| GDPR | Article 47 | Binding corporate rules as an Article 46 tool. |
| GDPR | Article 48 | A third-country authority's order to transfer or disclose is recognizable or enforceable only on the basis of an international agreement; central to the Section 3 government-access assessment. |
| GDPR | Article 49 | Derogations; outside this template's scope (Section 2). |
| EDPB Recommendations 01/2020 | Measures that supplement transfer tools | The six-step methodology this template operationalizes (attributed; framed in this library's own operational prose, not reproduced verbatim). |
| EDPB Guidelines 07/2022 | Certification as a tool for transfers | The authoritative guidance on the Article 46(2)(f) certification-mechanism transfer tool and its effectiveness analysis, distinct from the Standard-Contractual-Clauses and binding-corporate-rules analysis. |
| UK GDPR | Articles 44A to 47A, 49, and 49A (since 5 February 2026, when the Data (Use and Access) Act 2025 removed Articles 44 and 45) | The restricted-transfer regime for UK-scoped transfers. In Section 2, use the UK's own tools: approval by UK regulations (Article 45A), so an importer's place on the list under Decision (EU) 2023/1795 is not enough by itself; or safeguards under Article 46, such as UK clauses (Article 46(2)(c) and (d)), for example the International Data Transfer Agreement or the UK Addendum, not the Commission's clauses alone, or binding corporate rules approved under Article 47 of the UK GDPR (Article 46(2)(b)). The test also differs from the one in this template: for a transfer under safeguards, the exporter, acting reasonably and proportionately, must consider that protection after the transfer would not be materially lower than under UK law (Article 46(1A) and (6)). Use that test wherever this template asks for essentially equivalent protection (Sections 3 to 7). No transfer under safeguards or a derogation may breach a restriction in UK regulations under Article 49A (Article 44A(3)). Under arrangements entered into before 5 February 2026, there is a second way beside that test: a transfer also counts as made under safeguards if two conditions are met: it has safeguards under Article 46(2) or (3) or under paragraph 9 of Schedule 21 to the Data Protection Act 2018; and, made immediately before that date, it would have met the former Article 46(1) on data subjects' rights and legal remedies and the last sentence of the former Article 44, that the level of protection must not be undermined (Data (Use and Access) Act 2025, Schedule 9, paragraph 27(1); the date is the relevant day of paragraph 27(3), on which Article 46(1A) came into force by S.I. 2026/82). This way applies in addition to Article 46(1A) (paragraph 27(2)). We read this as a choice: a transfer that meets one of the two tests need not meet the other. |
| ISO/IEC 27701:2025 | Privacy information management | The PIMS control environment within which the transfer determination is recorded and reviewed. |

## Limitations

This template is a CC BY-SA 4.0 structural baseline. Adopting organizations must validate the template against the specific obligations of their applicable jurisdictions, the published guidance of their supervisory authority, the current text of the transfer tool they rely on, and any change to adequacy decisions or to the destination country's law. The six-step methodology is attributed to the EDPB Recommendations 01/2020; an organization relying on it should consult the current text of that Recommendation and confirm the current version of any Standard Contractual Clauses decision it cites. The template is not a substitute for legal advice, and a TIA does not by itself make an unlawful transfer lawful: where essentially equivalent protection cannot be established, the transfer must be paused or suspended.

A populated TIA contains operationally sensitive information (the destination-law analysis, the access-risk assessment, the residual-risk decision). This template provides no example values for any field, and adopting organizations must store populated TIAs under an appropriate confidentiality classification.

---

**End of Document**
