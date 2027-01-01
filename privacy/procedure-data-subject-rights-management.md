# Data Subject Rights Management Procedure

**Document Title:** Data Subject Rights Management Procedure\
**Document Type:** Procedure\
**Version:** 3.2.1\
**Date:** 2027-01-01\
**Owner:** Data Protection Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/policy-privacy-and-data-governance.md`](policy-privacy-and-data-governance.md), [`privacy/charter-privacy-management-programme.md`](charter-privacy-management-programme.md), [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`governance/register-role-authority.md`](../governance/register-role-authority.md), [`compliance/healthcare/procedure-hipaa-operational-compliance.md`](../compliance/healthcare/procedure-hipaa-operational-compliance.md), [`privacy/jurisdictions/annex-privacy-canada.md`](jurisdictions/annex-privacy-canada.md), [`privacy/jurisdictions/annex-privacy-indonesia.md`](jurisdictions/annex-privacy-indonesia.md), [`privacy/jurisdictions/annex-privacy-brazil.md`](jurisdictions/annex-privacy-brazil.md), [`privacy/jurisdictions/annex-privacy-mexico.md`](jurisdictions/annex-privacy-mexico.md), [`privacy/jurisdictions/annex-privacy-united-kingdom.md`](jurisdictions/annex-privacy-united-kingdom.md)\
**Classification:** Public\
**Category:** Privacy\
**Review Frequency:** Annual and upon material privacy, regulatory, or AI governance change\
**Repository Path:** [`privacy/procedure-data-subject-rights-management.md`](procedure-data-subject-rights-management.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## 1. Purpose and scope

### 1.1 Purpose

This procedure defines the end-to-end process for receiving, validating, fulfilling, and documenting requests from individuals exercising their rights over personal data held by the organization. It ensures that compliance with applicable data subject rights obligations under GDPR, UK GDPR, PIPEDA, PIPL, and related laws is maintained, and establishes consistent standards for identity verification, response timelines, denial justification, and record keeping.

The procedure is aligned to ISO/IEC 27701:2025 (PII principals' rights; section numbering changed in 2025 standalone revision), GDPR Articles 15 to 22, PIPEDA Schedule 1 (CSA Model Code fair-information principles), PIPL Articles 24 and 44 to 50, and CSA CCM v4.1 DSP-11.

### 1.2 Scope

1. Applies to all personal data held by the organization in any format, structured, unstructured, digital, or physical, across all systems, applications, and third-party processors.
2. Covers requests submitted by individuals including employees, customers, suppliers, and other data subjects regardless of jurisdiction, subject to applicable legal rights.
3. Covers all rights categories: access (Subject Access Request / SAR), correction, deletion, data portability, restriction of processing, objection to processing, withdrawal of consent, and review of automated decisions.
4. Includes AI-derived or AI-processed personal data where the individual is the subject of that data.
5. Does not apply to data that is fully anonymized and no longer capable of identifying an individual.

---

## 2. Governance

### 2.1 Roles and responsibilities

| Role | Responsibilities |
| --- | --- |
| **Executive Committee** | Accountable for the data subject rights programme. |
| **Chief Information Officer (CIO)** | Carries out the data subject rights programme; the CIO's team keeps the DSR register (section 9.1). Escalation point for complex or contentious requests. |
| **Data Protection Officer** | Advises on the DSR process and checks it, the DSR register included. Coordinates fulfilment, reviews responses for accuracy and completeness, and escalates complex or contentious requests to the CIO. Signs off on all denials, each carrying the mandatory independent Legal Counsel concurrence per Section 7.3. Represents the organization in regulatory matters relating to data subject rights. |
| **Legal Counsel** | Advises on exemptions, applicable law, and denial justifications. Reviews and approves responses involving potentially litigation-sensitive information or novel legal questions. While Legal Counsel is away, the substitute decides as section 7.3 sets. |
| **CISO** | Ensures that technical measures are available to locate, extract, restrict, and delete personal data across systems. Provides guidance on AI system data retrieval and AI-derived data scope. |
| **IT Operations / System Owners** | Execute data location, extraction, restriction, and deletion actions as directed by the Data Protection Officer within defined timeframes. |
| **AI Data Steward** | Where personal data within a deletion was used as AI training data, carries out the deletion propagation in Step 6 of the [Training Data Governance Procedure](../ai/procedure-training-data-governance.md) with the Data Protection Officer, and tells them the outcome in time for the answer. |
| **All Employees** | Forward any received data subject request to the Data Protection Officer immediately upon receipt. No employee may respond to, dismiss, or take action on a DSR without Data Protection Officer involvement. |

## 3. Rights catalogue

The following table defines the rights managed under this procedure, the applicable legal instruments, standard response timeframes, and key exemptions. For other laws, see the notes below the table, section 3.1, and the [country annexes](annex-privacy-jurisdiction-index.md).

**Periods that the table names**

- **GDPR, one month:** without undue delay and at the latest one month from receipt of the request, extendable by two further months where necessary, taking into account the complexity and number of the requests, with notice of the extension and its reasons within the first month (Art. 12(3)).
- **UK GDPR, one month:** without undue delay and before the end of one month beginning with the relevant time, which is the latest of receipt of the request, receipt of any identity information requested under Art. 12(6), and payment of any Art. 12(5) fee. It is extendable by two further months where necessary by reason of the complexity or number of requests, with notice and reasons within the first month. For access requests, time spent awaiting further information that the controller reasonably requires to identify the information or processing activities does not count, also not towards the period for the extension notice (Arts. 12(3) and 12A).
- **Withdrawal of consent, 24 hours:** under every law, a withdrawal takes effect within 24 hours of receipt across all systems that rely on the consent, and recipients of the data are told within the same window ("Withdrawal" in the [Consent Management Framework](framework-consent-management.md), items 2 and 5). This is the library's own time. Section 3.1 has further rules of some laws.
- **What an extension covers:** only the time to inform the person. It does not postpone a rectification, an erasure, or a restriction that is due, and does not permit processing that Art. 21(1) forbids.
- **PIPEDA, 30 days:** from receipt (s. 8(3)). It is extendable only under s. 8(4): by up to 30 days where meeting the limit would unreasonably interfere with the activities of the organization or necessary consultations make it impracticable, or as needed for alternative-format conversion, with notice of the new limit, reasons and complaint right no later than 30 days after the request. No answer in time counts as a refusal (s. 8(5)).

| Right | Applicable Laws | Scope | Response Timeframe | Key Exemptions |
| --- | --- | --- | --- | --- |
| **Access (Subject Access Request / SAR)** | GDPR Art. 15; UK GDPR Art. 15; PIPEDA Sch 1 Principle 9 (Individual Access); PIPL Art. 45; Cal. Civ. Code ss. 1798.110 and 1798.115 (right to know) | Confirmation that data is held; a copy of the data; categories of data; purposes; recipients or categories of recipient, in particular in third countries or international organizations; storage period or, if not possible, the criteria used to determine it; any available information on the source; automated decision-making where applicable, with its logic, significance and envisaged consequences; the rights to rectification, erasure, restriction and objection; the right to complain to the supervisory authority and, under the UK GDPR, also to the controller (section 164A of the 2018 Act); the safeguards for a transfer to a third country or international organization (GDPR and UK GDPR Art. 15(1) to (3)). UK GDPR: what a reasonable and proportionate search finds (Art. 15(1A)) | GDPR and UK GDPR: one month. PIPEDA: 30 days. CCPA / CPRA: see the California basis below | GDPR and UK GDPR: the copy must not adversely affect the rights and freedoms of others (Art. 15(4)); "manifestly unfounded or excessive" requests (Art. 12(5)); restrictions that a law makes under Art. 23, for example for criminal investigations (UK: regulations under section 16 of the 2018 Act, and the exemptions in its Schedules 2 to 4, each only on its own conditions). PIPEDA: information that would likely reveal personal information about a third party, after severing it where possible (s. 9(1), subject to s. 9(2)); an objection by a government institution, to the extent of s. 9(2.4)(a); privilege, and the other grounds of s. 9(3) in section 3.1, subject to s. 9(4). PIPL: Art. 18, Paragraph 1, and Art. 35 (Art. 45). CCPA / CPRA: the exemptions in s. 1798.145 and the limits in 11 CCR s. 7024 |
| **Correction / Rectification** | GDPR Art. 16; UK GDPR Art. 16; PIPEDA Sch 1 Principle 9 (clauses 4.9.5 and 4.9.6); PIPL Art. 46; Cal. Civ. Code s. 1798.106; 11 CCR s. 7023 | Correction of inaccurate personal data; completion of incomplete data | GDPR and UK GDPR: rectification without undue delay (Art. 16); information on the action taken: one month. PIPEDA: answer within 30 days, which is not necessarily the deadline to complete the amendment. PIPL: verified, then corrected in a timely manner. CCPA / CPRA: see the California basis below | GDPR and UK GDPR: Art. 16 has no exemption for data that another law requires in its current form, or for a dispute about accuracy; a refusal needs Art. 11(2), Art. 12(5) or a restriction under Art. 23. While accuracy is contested, the person can ask for restriction. PIPEDA: amended where the individual shows that it is inaccurate or incomplete; an unresolved challenge is recorded (section 6.5). PIPL: Art. 46 names none. Data under a hold or an order: section 6.6; a hold does not extend the time to answer. CCPA / CPRA: s. 1798.145 and 11 CCR s. 7023(b), (g) and (h) |
| **Deletion / Erasure (Right to be Forgotten)** | GDPR Art. 17; UK GDPR Art. 17; PIPL Art. 47; Cal. Civ. Code s. 1798.105; 11 CCR s. 7022 | GDPR and UK GDPR, with or without a request (Art. 17(1)): data no longer necessary; consent withdrawn and no other legal ground; objection under Art. 21(1) with no overriding legitimate grounds, or under Art. 21(2); unlawful processing; legal obligation to erase; data collected for information society services offered directly to a child (point (f)); under the UK GDPR also the allegations in point (g). PIPL: the cases in Art. 47, where the organization deletes on its own initiative and, if it has not, on request. CCPA / CPRA: personal information that the business has collected (s. 1798.105(a)) | GDPR and UK GDPR: erasure without undue delay once a ground applies; information on the action taken: one month. PIPL Art. 47 sets no day-count. CCPA / CPRA: see the California basis below | GDPR and UK GDPR: only to the extent that processing is necessary on a ground in Art. 17(3): freedom of expression and information; a legal obligation under Union or Member State law (GDPR) or domestic law (UK GDPR) that requires the processing, such as statutory retention, or a task carried out in the public interest or in the exercise of official authority; public health; archiving in the public interest, research or statistics, on the conditions of Art. 17(3)(d); legal claims. A refusal can also rest on Art. 11(2), Art. 12(5) or a restriction under Art. 23. Legitimate interests count only in the test of Art. 17(1)(c). PIPL: where a retention period under laws or administrative regulations has not expired, or deletion is technically hard to achieve, the data are only stored and secured (Art. 47). CCPA / CPRA: ss. 1798.105(d) and 1798.145. A retention period of the organization or a hold is no exemption by itself (section 6.6) |
| **Data Portability** | GDPR Art. 20; UK GDPR Art. 20 | Provision of data in a structured, commonly used, machine-readable format; direct transmission to another controller where technically feasible | GDPR and UK GDPR: one month | Applies only to data provided by the individual and processed by automated means, by consent or contract; not to processing necessary for a public-interest task or official authority (Art. 20(3)); must not adversely affect the rights and freedoms of others (Art. 20(1) and (4)) |
| **Restriction of Processing** | GDPR Art. 18; UK GDPR Art. 18 | Marking data to restrict its processing (Art. 18(1)): (a) accuracy is contested, until it is verified; (b) the processing is unlawful, and the person wants restriction instead of erasure; (c) the organization no longer needs the data, but the person needs it for legal claims; (d) the person objected under Art. 21(1), until it is verified whose grounds prevail | Receipt acknowledged within 72 hours, also over weekends and holidays, before identity verification and triage; restriction applied without undue delay once a ground applies, also while (a) or (d) is being verified; information on the action taken: one month | While restricted, data may be processed beyond storage only with consent, for legal claims, to protect another's rights, or for important public interest, under the GDPR of the Union or of a Member State (Art. 18(2)); the data subject is informed before the restriction is lifted (Art. 18(3)) |
| **Objection to Processing** | GDPR Art. 21; UK GDPR Art. 21; PIPEDA Sch 1 Principle 3 (withdrawal of consent, section 3.1) | Right to object, at any time: on grounds relating to the person's particular situation, to processing, including profiling, based on a public-interest task or official authority (Art. 6(1)(e)) or legitimate interests (Art. 6(1)(f)), and under the UK GDPR also on a recognized legitimate interest (Art. 6(1)(ea)) (Art. 21(1)); or to processing for direct marketing, including related profiling (Art. 21(2)). For research or statistics and for a UK written notice, see section 3.1 | Halt direct marketing processing immediately. Other objections: GDPR and UK GDPR one month; meanwhile, no processing that Art. 21(1) forbids. PIPEDA Principle 3 carries no statutory response clock | Never against a direct-marketing objection (Art. 21(3)). Art. 21(1) objections only: compelling legitimate grounds, which the organization must demonstrate, that override the interests, rights and freedoms of the individual; legal claims |
| **Automated Decision Review (including profiling)** | EU GDPR Art. 22; UK GDPR Arts. 22A-22D (DUAA 2025; earlier Article 22(3) decisions saved); see the UK annex for commencement | EU: Article 22 prohibition and safeguards. UK: Article 22C information, representations, human intervention and contest safeguards | Internal service targets: acknowledgement within 1 business day; human review in time for the answer. Statutory: GDPR and UK GDPR one month | EU: Article 22(2)-(4). UK: apply Article 22B restrictions; do not import the EU's general prohibition |
| **Opt out of sale or sharing of personal information (CCPA / CPRA)** | Cal. Civ. Code s. 1798.120; s. 1798.135 (opt-out mechanism); CCPA Regs 11 CCR s. 7026 | Direct a business that sells or shares personal information to third parties not to sell or share it (s. 1798.120(a)(1)); where the business has actual knowledge that the consumer is less than 16 years of age, wilful disregard of the consumer's age counting as actual knowledge, the sale or sharing of the consumer's personal information needs the affirmative authorization that Cal. Civ. Code s. 1798.120(c) requires | Given effect as soon as feasibly possible and no later than 15 business days from receipt (11 CCR s. 7026); no verifiable consumer request required, and where the business can comply without additional information it does so (s. 7026(d)) | Applies only to sale or sharing to third parties; the business's own permitted uses of the information continue |
| **Limit use and disclosure of sensitive personal information (CCPA / CPRA)** | Cal. Civ. Code s. 1798.121; s. 1798.135; CCPA Regs 11 CCR s. 7027 | Direct the business to limit use of sensitive personal information to that use necessary to perform the services or provide the goods reasonably expected (s. 1798.121(a)) | Given effect as soon as feasibly possible and no later than 15 business days from receipt (11 CCR s. 7027(g)); no verifiable consumer request required, and where the business can comply without additional information it does so (s. 7027(e)) | The uses authorized by s. 1798.121(a) continue; sensitive personal information processed without the purpose of inferring characteristics is out of scope (s. 1798.121(d)) |
| **Opt out of automated decision-making technology / ADMT (CCPA / CPRA)** | CCPA Regs 11 CCR s. 7221 (effective 2026-01-01; compliance for a significant decision no later than 2027-01-01) | Direct the business not to use ADMT to make a significant decision concerning the consumer (s. 7221(a)) | Where ADMT processing has not begun, the business must not initiate it (s. 7221(m)); where it has, cease as soon as feasibly possible and no later than 15 business days from receipt (s. 7221(n)); no verifiable consumer request required (s. 7221(f)) | The exceptions in s. 7221(b) (including the human-appeal exception) |
| **Access automated decision-making technology / ADMT (CCPA / CPRA)** | CCPA Regs 11 CCR s. 7222 | Plain-language explanation of the specific purpose for which ADMT was used (not in generic terms), the logic of the ADMT, the outcome of the decision-making process and how the output was used (including, where applicable, planned future use of the output), that the business is prohibited from retaliating, and instructions for exercising other CCPA rights including links to any online request form or portal offered (s. 7222(b)) | Verified request required under Article 5 to a heightened standard (for non-accountholders, a reasonably high degree of certainty, s. 7062(c); for password-protected accounts, s. 7061); receipt confirmed no later than 10 business days; substantive response no later than 45 calendar days, extendable once to a 90-day maximum (s. 7021) | As 11 CCR s. 7222(c) permits, in providing the information required by s. 7222(b)(2) and (3), the response is not required to include the trade secrets or other information that s. 7222(c) lists |

**Canadian legal basis.** PIPEDA Schedule 1 gives access and amendment (Principle 9) and withdrawal of consent (Principle 3). It has no standalone right to erasure and none against automated decision-making. Bill C-27 lapsed and Bill C-36 is proposed; neither is in force (see the [Canada annex](jurisdictions/annex-privacy-canada.md)). Where the organization handles personal information in the course of carrying on an enterprise (Quebec Civil Code art. 1525), Quebec Law 25 provides stronger rights (including portability and de-indexing, section 3.1) and applies in addition to PIPEDA.

**Indonesia 3 x 24-hour windows.** Under Indonesia's Personal Data Protection Law (UU PDP, Law No. 27 of 2022), the controller acts within 3 x 24 hours of receiving the request for correction or updating (Article 30(1)), access with the processing record (Article 32(2)), stopping processing after consent is withdrawn (Article 40(2)), and delaying or restricting processing (Article 41(1)). Such a request is flagged at intake and triaged and fulfilled within the window. See the [Indonesia annex](jurisdictions/annex-privacy-indonesia.md), also for the other rights.

- The person is told the result of a correction (Article 30(2)), that a delay or restriction was carried out (Article 41(3)), and of an erasure or destruction (Article 45).
- The controller also erases and destroys personal data when the person asks (Articles 43(1)(c) and 44(1)(b)), as laws and regulations provide.
- It must refuse access to change the data where this endangers the safety or the physical or mental health of the person or others, discloses another person's data, or conflicts with national defence and security (Article 33). Other exceptions: Article 41(2) for a delay or restriction, and Articles 15 and 50 (among them national defence and security, law enforcement, public administration, and financial supervision), these two only to carry out a statute.

**Brazil and Mexico fixed windows.** See the [Brazil annex](jurisdictions/annex-privacy-brazil.md) and the [Mexico annex](jurisdictions/annex-privacy-mexico.md).

- **Brazil, confirmation and access:** immediately in simplified format, or within 15 days of the request by a clear and complete declaration of the origin of the data, that no record exists where that is so, the criteria used and the purpose, subject to trade and industrial secrets, in electronic or printed form as the person chooses, and on request with a full electronic copy where the processing rests on consent or a contract (LGPD Art. 19). Small processing agents can have more time (Resolution CD/ANPD 2/2022, Arts. 14 and 15), except those that Art. 3 of that resolution excludes (high-risk processing, or revenue above its limits, alone or as a group), and public bodies follow other laws (LGPD Art. 23, paragraph 3).
- **Brazil, other rights under Art. 18:** the request is met immediately. Where that is not possible, the organization answers with the reasons of fact or law or, if it is not the processing agent, says so and names the agent where it can (Art. 18, paragraph 4). This goes before an internal service level. The request costs the data subject nothing and is met within the time limits and on the terms that regulation sets (Art. 18, paragraph 5). For the review of automated decisions, see Art. 20. A user can also have the data that they gave to an internet application deleted when the relationship ends, except records that the law requires to be kept (Law 12,965/2014, Art. 7, item X).
- **Mexico, periods:** the controller communicates its determination on an ARCO request (access, rectification, cancellation, opposition) within 20 business days of receipt and gives effect to a well-founded request within 15 business days after it communicates that determination. Each period can be extended once by the same length where the circumstances justify it. Data is handed over only after proof of identity (LFPDPPP Arts. 2(VIII) and 31).
- **Mexico, cancellation and refusal:** a cancellation starts with a blocking period, in which the data is kept only for liabilities from the processing; it is then deleted, and the person is told (Art. 24). A refusal needs a ground of Art. 33 or, for a cancellation, of Art. 25 or, for an opposition, the case in the last paragraph of Art. 26 (the processing is necessary to comply with a legal obligation of the controller). It covers only the part concerned, and is given with its reason within the same periods. The request is free, except the costs that Art. 34 allows.

**More than one regime.** Where more than one regime applies to a single request, the fulfilment team runs the strictest (shortest) applicable window. This decides only the time: the content, the grounds for refusal, the notices, and any date before which the law forbids an answer (for example PIPEDA s. 9(2.2)) follow each law. Where the laws cannot all be met, section 8.1 applies.

**California (CCPA / CPRA) basis.** The table under "Operational requirements (state comprehensive laws)" in the [United States annex](jurisdictions/annex-privacy-united-states.md) gives the periods, and the text there how a request is received, verified, answered, passed on, and refused; follow it for every California request. In short:

- **To know / access, correct, and delete, and to access or to appeal ADMT:** receipt confirmed within 10 business days; answer within **45 days** of receipt, also while identity is verified; one extension by 45 days, on the conditions of that table (11 CCR section 7021).
- **Opt-out of ADMT** used to make a significant decision (11 CCR Article 11, effective 2026-01-01, with compliance required no later than 2027-01-01): see its row above.
- Section 6.5 says who is told of a deletion or correction, section 7 covers fees and refusals, and section 9.2 says when identity records are deleted.

### 3.1 Further rules by country

Each group applies only where the named law applies.

**European Union and United Kingdom**

- **Withdrawal of consent:** at any time, and as easy as giving it (Art. 7(3)); see the [Consent Management Framework](framework-consent-management.md).
- **Objection to research or statistics:** on grounds relating to the person's situation, the organization stops, unless the processing is necessary for a task carried out for reasons of public interest (Art. 21(6)).
- **Joint controllers:** a person can use their rights against each of them (Art. 26(3)). The organization handles a request that reaches it.
- **United Kingdom, written notice to stop** processing special category data for equality monitoring or for the political activities of a registered party: the processing stops by the end of the reasonable period in the notice, unless another condition covers it. The interests of the organization are not weighed (Data Protection Act 2018, Sch. 1, paras. 8(5) and 22(3)).

**Canada (PIPEDA)**

- **Request about a disclosure to a government institution** (s. 9(2.1)): the organization notifies the institution in writing and without delay. It does not answer the person before the institution has replied or 30 days have passed since the notice, whichever comes first (s. 9(2.2)). The time limit of s. 8 keeps running; where its conditions are met, an extension under s. 8(4) is notified in time. For its wording and for an objection, see section 7.3.
- **Sensory disability:** on request, access in an alternative format where one exists or conversion is reasonable and necessary for the person to use their rights (s. 10).
- **Withdrawal of consent:** at any time, subject to legal or contractual restrictions and reasonable notice; the person is told the implications (Sch 1 clause 4.3.8).
- **Other grounds to refuse access** (s. 9(3)(b) to (e)): confidential commercial information; a threat to the life or security of another individual (in these two cases, the rest is given after severing); information collected under s. 7(1)(b); information from a formal dispute resolution process; information created for or in an investigation under the Public Servants Disclosure Protection Act. None applies where the individual needs the information because the life, health or security of an individual is threatened (s. 9(4)).

**Quebec (CQLR c. P-39.1)**

- **Time:** the person in charge of the protection of personal information replies in writing, promptly and no later than 30 days after receipt; no answer counts as a refusal (s. 32). That person helps where the request is not precise enough or help is asked for (s. 30).
- **Access:** confirmation, communication, and a copy; on request, an intelligible transcript, reasonable accommodation for a disability, and, for computerized information collected from the person, a structured, commonly used format, also sent to a person or body authorized by law to collect it, unless this raises serious practical difficulties (s. 27). It is free; only a reasonable charge for transcription, reproduction or transmission is possible, announced in advance (s. 33).
- **Limits on access:** third persons, where disclosure may seriously harm them, except with consent or in an emergency that threatens life, health or safety (s. 40); health, with the offer to send the information to a health care professional that the person chooses (s. 37); persons under 14 (s. 38); inquiries and court cases (s. 39); estates, insurance beneficiaries and relatives (ss. 31, 40.1 and 41). Each applies only on the conditions of its section.
- **Rectification:** of information that is inaccurate, incomplete or equivocal, or collected, communicated or kept without authority in law (s. 28); the person gets, free of charge, a copy of what was changed or an attestation of the deletion (s. 35).
- **De-indexing** (s. 28.1): on a written request, the organization stops disseminating the information or de-indexes the link attached to the person's name where the dissemination breaks the law or a court order. It also does so where it seriously injures the person's reputation or privacy, the injury is clearly greater than the interest of the public or of free expression, and the measure goes no further than necessary. The written reply attests that this was done.
- **Automated decisions** (s. 12.1): see the [Canada annex](jurisdictions/annex-privacy-canada.md).

**China (PIPL)**

- Access and copies are given in a timely manner; on the conditions of the national cyberspace authority, the information is also transferred to another handler that the person names (Art. 45).
- A person can withdraw consent in an easy way (Art. 15; for the deletion that follows, section 6.6), limit or refuse handling unless a law or administrative regulation provides otherwise (Art. 44), and ask for an explanation of the handling rules (Art. 48). For automated decisions and marketing (Art. 24), see the [China annex](jurisdictions/annex-privacy-china.md).
- Close relatives can, for their own lawful and legitimate interests, consult, copy, correct and delete information of a deceased person, unless that person arranged otherwise (Art. 49).

**Colorado and Virginia**

- Rights, 45 days to answer or refuse, and appeals: the [United States annex](jurisdictions/annex-privacy-united-states.md). Data used in a consequential decision with covered ADMT in Colorado, and the 15 days for a request for more information: the [Colorado annex](../ai/jurisdictions/annex-ai-us-colorado.md), whose rules go before this procedure.

**Malaysia (Personal Data Protection Act 2010)**

- Access or correction within 21 days of receipt; where this is not possible, within the 21 days a written notice with reasons and whatever can already be done, and the rest at most 14 days later (ss. 31 and 35). A refusal with reasons is always due within the 21 days; where another data user controls the processing, it names that data user and its address (ss. 33 and 37(1)). See the [Malaysia annex](jurisdictions/annex-privacy-malaysia.md).
- A disputed expression of opinion that is not corrected gets a note of what the person disputes, which everyone who uses the data sees; a copy goes with the refusal (s. 37(2)). A correction request that another data user is in a better position to answer is passed on immediately, and the person is told (s. 35(5)).
- A written notice to stop, or not to begin, processing that causes or is likely to cause unwarranted substantial damage or distress is answered in writing within 21 days of receipt, with reasons as far as it is not followed (s. 42(1) and (3); exceptions in s. 42(2)). On written notice, direct marketing stops by the end of a reasonable period (s. 43(1)).
- A person can withdraw consent by written notice. On receipt, the processing that rests on this consent stops (s. 38).

**United States, health information (HIPAA)**

- Access, amendment and an accounting of disclosures follow sections 1 to 3 of the [HIPAA Operational Compliance Procedure](../compliance/healthcare/procedure-hipaa-operational-compliance.md).

**Other laws with short periods** (examples; the Data Protection Officer checks the period of the applicable law at intake; where neither this page nor an annex covers it, they ask Legal Counsel the same day and until the answer work to the shortest plausible period, as section 5, item 2, sets for an unknown country)

| Country | Period | Source |
| --- | --- | --- |
| Argentina | Access: 10 calendar days. Rectification, updating or deletion: 5 business days from receipt of the claim or from when the error is noticed, but no deletion where it could harm the rights or legitimate interests of others or a law requires the data to be kept | Law 25,326, Arts. 14(2) and 16(2) and (5) |
| Egypt | 6 working days | Law 151 of 2020, Art. 32 |
| Kenya | Access: 7 days. Restriction, objection, rectification and erasure: 14 days. Portability: 30 days. Written refusal with reasons: 7 days for rectification and portability; for restriction, 14 days after the refusal; a refused objection also needs reasons and the right to complain. Data needed as evidence is restricted, not rectified or erased, and the person is told | Data Protection (General) Regulations, 2021, regs. 7 to 12; Data Protection Act, 2019, s. 40(3) |
| Uruguay | Access, rectification, updating, inclusion or deletion, or the reasons for a refusal: 5 business days. Access is free once every six months, and sooner where a new legitimate interest arises | Law 18,331, Arts. 14 and 15 |

---

## 4. Request intake

### 4.1 Submission channels

Data subjects may submit requests through:

- The designated privacy request contact (email address or web portal maintained by the Data Protection Officer).
- Written correspondence to the organization's registered address, directed to the Data Protection Officer.
- Any other channel where a request is received by an employee; employees must forward to the Data Protection Officer immediately on receipt, and in any event no later than the same business day; a request that may fall under a clock measured in hours (for example Indonesia's 3 x 24-hour windows in section 3) is forwarded immediately, including outside business hours.

The Data Protection Officer maintains the official DSR submission channel and ensures that it is published in the organization's privacy notice. For the channels that California requires, see the United States annex.

- **Oral requests and help.** A person who asks orally is told at once whether the law needs writing, and is helped to put the request in writing where it does or this is not yet known. PIPEDA (s. 8(1)), Malaysia (ss. 30(2) and 34(1)) and Quebec (ss. 28.1 and 30) need writing; PIPEDA requires help for anyone who says that they need it (s. 8(2)). Where no law needs writing, the oral request is enough. There, and where this is not yet known, it counts from the day it is made. Where a law needs writing and the person still does not write, the request is logged (section 4.3), and the person is told which form the law asks for and is offered help with it again. Nothing is decided against the person for the missing form alone unless Legal Counsel, or the substitute, agrees under section 7.3.
- **Requests through a supplier.** A supplier that processes data for the organization forwards a request on the day it arrives, and at once where a clock in hours may apply. The period counts from the day the supplier received it, unless the applicable law clearly starts it later.
- **The organization as processor.** It forwards the request to the controller at once, and answers it itself only where the controller has instructed it to or a law requires it to.

### 4.2 Identity verification

The organization makes sure who the requester is before it discloses personal data or acts on it, with the exceptions below. It first uses what it already holds. Under the GDPR and the UK GDPR, it asks for additional information only where it has reasonable doubts about the identity (Art. 12(6)). What it asks for must be necessary and proportionate to the sensitivity of the data involved. Where a law itself requires proof of identity, that law governs (for example Mexico, LFPDPPP Art. 28(II); Quebec, s. 30; Uruguay, Law 18,331, Art. 14).

These requests do not wait for verification:

- **Objection to direct marketing** (GDPR and UK GDPR Art. 21(3)): the marketing stops at once. The organization asks only for what it needs to find the person in its marketing data.
- **California opt-outs:** the rights to opt out of sale or sharing (11 CCR section 7026), to limit sensitive personal information (section 7027), and to opt out of ADMT (section 7221) need no verifiable consumer request; where the business can comply without additional information it does so (sections 7026(d), 7027(e) and 7221(f)). Verification applies to the rights to know, access, delete, correct, and to access ADMT under section 7222(e).
- **Colorado, request for more information after an adverse outcome** of covered ADMT: no authentication is required, and the answer is due within 15 days (4 CCR 904-6, Rules 8.5(I) and 7.6, effective 2027-01-14).

| Verification Level | When Applied | Acceptable Methods |
| --- | --- | --- |
| **Standard** | General access, correction, or deletion requests for low-sensitivity data categories | A match with what the organization already holds: account login; confirmation of account details or employment record; or two independently verifiable data points. Government-issued photo ID only where reasonable doubts remain and no less intrusive means settles them |
| **Enhanced** | Requests involving health, financial, or biometric data; requests with indications of identity fraud; requests from authorized third parties acting on behalf of the data subject; high-impact requests (erasure, portability of a comprehensive data set, or review of an automated decision) through an unauthenticated channel, such as email or telephone, also for low-sensitivity data | As in the Standard row plus a second check, for example multi-factor login or a code sent to a contact channel on file; photo ID on the same condition. Third-party requestors: written authorization signed by the data subject, or proof of another legal authority to act; notarization only where the applicable law allows the organization to ask for it. High-impact requests through an unauthenticated channel: a second member of the Privacy team also reviews the evidence; the channel alone is no reason to ask for photo ID |
| **Re-verification** | Requests for the same data type made within 12 months of a prior request | Standard verification unless circumstances indicate heightened risk |

- **California:** 11 CCR ss. 7060 to 7063 and 7070(c) go before the table (see the United States annex). Access to ADMT and specific pieces of information need a reasonably high degree of certainty for non-accountholders (s. 7062(c)); accountholders authenticate again (s. 7061(a)). Where fraudulent or malicious activity on an account is suspected, the business does not comply with a request to delete, correct or know until further checks show that it comes from the consumer (s. 7061(b)).
- **Children.** Before the data of a child goes to a parent or guardian, the organization checks the best interests of the child and, by age and maturity, the view of the child. Legal Counsel says whether the law lets the young person decide alone. This extends no period, and a refusal needs a ground in the applicable law. See the [Children's Data Framework](framework-childrens-data.md).
- **Canada (PIPEDA).** Information given for the check is used only for that purpose (Sch 1 clause 4.9.2).

Requests where identity cannot be verified within 10 business days are suspended. The data subject is notified of the verification requirement and given a reasonable further period to provide acceptable evidence. The suspension marks the case status only:

- **Periods of the law keep running,** in every country, unless that law itself says otherwise: for example the 45 days in California, the Indonesia 3 x 24-hour windows, and the HIPAA limits (section 3.1), all from receipt. The request is verified and fulfilled, or refused on a lawful ground and the refusal recorded, within the period. In California, a request that still cannot be verified within the 45 days may be denied.
- **Laws that say otherwise,** where the organization asked because of reasonable doubts: UK GDPR (Art. 12A(2)(b)) and Dubai International Financial Centre (DIFC Law No. 5 of 2020, Art. 33(12)), where the period starts with the requested information. The GDPR is no such law: its month runs from receipt. Only for access requests does the EDPB accept that the period is suspended until the information arrives, and only if the organization asked for it without undue delay (EDPB Guidelines 01/2022, paragraph 159).
- **A person who cannot be identified (GDPR and UK GDPR).** Where the purposes do not require identification and the organization can demonstrate that it cannot identify the person, it tells the person so, if possible. Articles 15 to 20 then do not apply, unless the person gives information that makes identification possible (Arts. 11(2) and 12(2)).

### 4.3 DSR register logging

Upon receipt, every request is assigned a unique DSR identifier and logged in the DSR register with:

- DSR ID
- Date received (and time where received electronically, or for any request subject to a clock measured in hours, whatever the channel), and the manner in which it was made
- Right(s) requested
- Data subject identity (verified / pending verification)
- Applicable jurisdiction(s) and governing law
- Assigned Data Protection Officer
- Response deadline (calculated from date received, or as a date and time for a clock measured in hours)
- Current status
- Outcome, with the date and nature of the response and the basis for any denial in whole or in part

---

## 5. Triage and assessment

Following intake and initial logging, the Data Protection Officer completes a triage assessment within 3 business days, or within the shorter statutory window where one applies (for example the Indonesia 3 x 24-hour windows in section 3):

1. **Confirm identity:** Verify that the check under section 4.2 has been completed or is in progress. If not in progress, initiate it. The requests that section 4.2 exempts skip this step and proceed to scope and fulfilment.
2. **Determine applicable law:** Identify the jurisdiction(s) governing the request based on the data subject's location, the applicable privacy law, and the data categories involved. For the start dates of India's law, see the [India annex](jurisdictions/annex-privacy-india.md). An earlier request is still logged and answered. Until the country or the date of receipt is known, the deadline is set from the earliest plausible date and the shortest plausible period, and the person is asked at once.
3. **Determine the right(s) invoked:** Confirm which rights under §3 apply and whether all conditions for the right are prima facie met.
4. **Check exemptions:** Review whether any exemptions in §3 apply and document the assessment.
5. **Scope the request:** For access requests, identify all systems, data stores, third-party processors, and AI systems that may hold relevant personal data. This is the first scope. It is confirmed within 3 business days of the identity check (Stage 3 of the [Data Subject Access Request Workflow Template](template-dsar-workflow.md)). Neither time extends a period of the law.
6. **Assign to Data Protection Officer:** Assign formal ownership and confirm the response deadline in the DSR register.
7. **Notify the data subject:** Within 1 business day of receipt, without waiting for the rest of the triage, send an acknowledgement confirming receipt, the estimated response timeframe, and any verification requirements still outstanding.

---

## 6. Fulfilment workflow

### 6.1 Data location

The Data Protection Officer coordinates with IT Operations and relevant System Owners to locate all personal data within scope of the request. Data location covers:

- Primary operational systems and databases.
- Archival and backup systems.
- Cloud platform storage and SaaS applications.
- Third-party processors and sub-processors subject to data processing agreements.
- AI systems that process, store, or generate outputs from the data subject's personal data, including AI-derived data and profiling outputs.
- AI training data: dataset versions, embeddings, fine-tunes, and models derived from them. For a deletion, the AI Data Steward follows Step 6 of the [Training Data Governance Procedure](../ai/procedure-training-data-governance.md).

**United Kingdom: no concealment.** Once a person has made an access or portability request, it is an offence to alter, deface, block, erase, destroy or conceal information with the intention of preventing its disclosure (Data Protection Act 2018, s. 173(3) and (4)).

### 6.2 Scoping the response

The Data Protection Officer determines:

- Which data falls within the scope of the specific right invoked.
- Whether any exemptions apply to specific data elements.
- Whether any third-party personal data is intermingled with the requestor's data and must be redacted before disclosure.

### 6.3 Redaction of third-party data

Personal data of third parties is not by itself a reason to refuse the whole request. What is withheld depends on the law:

- **GDPR.** The copy must not adversely affect the rights and freedoms of others (**GDPR Article 15(4)**). The parts that would do so are redacted (EDPB **Guidelines 01/2022 on the right of access**, Version 2.1).
- **United Kingdom.** Information about another identifiable individual is disclosed where that individual has consented or where it is reasonable without consent. All relevant circumstances are weighed, including the type of information, any duty of confidentiality, the steps taken to seek consent, the capacity to consent, and any express refusal. For certain health, social work and education workers, disclosure counts as reasonable (Data Protection Act 2018, Sch. 2, paras. 16 and 17).
- **Canada:** the access row in section 3 (PIPEDA s. 9(1) and (2)) and, for Quebec, section 3.1.
- **Other laws.** Responses do not disclose the personal data of third parties without their consent or another legal basis.

Redaction is applied to:

- Names, contact details, or identifying information of other individuals appearing in documents or records.
- Data that, in combination with the disclosed data, would allow identification of another individual.

Redaction must be documented in the fulfilment record. The Data Protection Officer retains the unredacted version in the case file, without data that must be erased.

**United Kingdom: health data** (Data Protection Act 2018, Sch. 3). A controller that is not a health professional discloses data concerning health only after the appropriate health professional has given the opinion that the serious harm test is not met, except data that the person has already seen or knows (para. 6). It withholds such data for serious harm only after the opinion that the test is met (para. 5). The opinion is not more than 6 months old, and is renewed where that is reasonable.

### 6.4 Preparation and delivery of response

Responses are prepared in clear, plain language. The response format depends on the right invoked:

| Right | Response Format |
| --- | --- |
| Access (SAR) | Summary of data held; attachment of data copies in PDF or other accessible format, and in a commonly used electronic form where the request was made by electronic means, unless the data subject asks otherwise (GDPR and UK GDPR Art. 15(3)); all the information in the scope column of the access row in section 3 |
| Correction | Confirmation of correction made; or explanation of why correction was not made with legal basis; on request, the recipients (section 6.5) |
| Deletion | Confirmation of deletion and scope; or explanation of retention obligation or other exemption with legal basis; on request, the recipients; for a California request, also the content in section 6.5; where the data was used as AI training data, the outcome of Step 6 of the Training Data Governance Procedure (section 6.1) |
| Portability | Machine-readable export (CSV, JSON, or equivalent) of requested data |
| Restriction | Confirmation that restriction has been applied and description of its scope; notification before the restriction is lifted (GDPR Art. 18(3)); on request, the recipients (section 6.5) |
| Objection | Confirmation that processing has ceased (for direct marketing) or assessment outcome with legal basis |
| Automated Decision Review | Explanation of the logic applied; outcome of human review; any changes resulting from the review |
| Access ADMT (CCPA / CPRA) | Plain-language explanation with the content in its row in section 3 (11 CCR s. 7222(b)) |

Before a response goes out, "When the reason may not be told" in section 7.3 is applied. Responses are delivered via a secure channel. Transmission of personal data by unencrypted email is prohibited.

Under PIPEDA, an access reply also accounts for the use of the information and, as specifically as possible, for the third parties to which it was or may have been disclosed (Sch 1 clauses 4.9.1 and 4.9.3). For the content, format, and limits of a California reply, among them the identifiers that are never disclosed, see the United States annex and 11 CCR ss. 7022 to 7024.

### 6.5 Telling recipients of a correction, deletion or restriction

The Data Protection Officer coordinates these steps and records them in the case file (section 9.3).

1. **GDPR and UK GDPR, Art. 19:** tell each recipient to whom the personal data were disclosed about the rectification, the erasure under Art. 17(1), or the restriction, unless this proves impossible or involves disproportionate effort. If the data subject asks, tell them who these recipients are.
2. **GDPR and UK GDPR, Art. 17(2):** where the organization made the data public and must erase them, take reasonable steps, given the available technology and the cost, to inform the controllers that process the data that the data subject has requested erasure of any links to, or copies or replications of, them.
3. **California, deletion (Cal. Civ. Code s. 1798.105(c)(1); 11 CCR s. 7022):**
   - Notify the service providers and contractors to delete the information from their records (s. 7022(b)(2)).
   - Notify all third parties to whom the information was sold or shared to delete it, unless this proves impossible or involves disproportionate effort. In that case, explain to the consumer in detail, with enough facts, why not all of them can be notified (s. 7022(b)(3)).
   - Tell the consumer whether the request was complied with, and that a record of it is kept (s. 7022(e)).
   - On a denial in whole or in part, explain the basis in detail unless the law prohibits this, delete what the exception does not cover, use the rest only for the purpose of that exception, and instruct the service providers and contractors to do the same (s. 7022(f)). If the business sells or shares personal information and the consumer has not yet opted out, ask whether they want to, and include the Notice of Right to Opt-out of Sale/Sharing (s. 7013) or a link to it (s. 7022(g)).
4. **California, correction:** instruct the service providers and contractors that maintain the information to correct it (11 CCR s. 7023(c)). For who is told of an opt-out or a request to limit, see the United States annex.
5. **Canada (PIPEDA):** where appropriate, send amended information to third parties that have access to it. Record the substance of a challenge that is not resolved and, when appropriate, tell them that it exists (Sch 1 clauses 4.9.5 and 4.9.6).
6. **Brazil:** immediately tell the processing agents with which the data was shared of a correction, deletion, anonymization or blocking, unless this is proven impossible or involves disproportionate effort (LGPD Art. 18, paragraph 6).
7. **Mexico:** tell third parties that received the data before its rectification or cancellation and still process it (LFPDPPP Art. 24).
8. **Malaysia:** give third parties the corrected data as s. 35 of the Act requires (see the Malaysia annex).
9. **Argentina and Uruguay:** tell a recipient of a rectification or deletion, in Uruguay also of an inclusion, within 5 business days after it is done (Law 25,326, Art. 16(4); Law 18,331, Art. 15).
10. **Kenya:** take all reasonable steps to tell third parties of a request for rectification or erasure (Data Protection Act, 2019, s. 40(2)), and notify them of a restriction within 14 days of the request (Data Protection (General) Regulations, 2021, reg. 7(3)(c)).

### 6.6 Holds, orders, and deletion without a request

Sections 7 and 8 of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md) govern the erasure, correction or restriction of data that is or should be under a hold, an investigation or an order, copies in backups, and the hold check before every erasure.

The GDPR and UK GDPR (Art. 17(1)) and the PIPL (Art. 47) order deletion also when nobody asks, and so do other laws, for example in Brazil (LGPD Arts. 15 and 16) and Indonesia (Art. 43(1)). Under PIPL Art. 47, these are the cases: the purpose is achieved, cannot be achieved, or no longer needs the information; the product or service ends or the retention period expires; consent is withdrawn; the handling broke a law, an administrative regulation or an agreement; or another law or administrative regulation provides for it. Whoever learns of such a case tells the Data Protection Officer at once, and section 7, item 5, of that standard applies.

---

## 7. Denial and exemptions

### 7.1 Grounds for denial

A request may be denied wholly or in part on the following grounds (non-exhaustive; determined by applicable law):

- Exercising or defending legal claims.
- Legal professional privilege.
- Prevention, detection, or prosecution of criminal offences.
- Protection of the rights of third parties.
- Statutory or regulatory retention obligation preventing deletion.
- The right invoked does not apply under the relevant law (e.g., portability not available for data processed under legitimate interests).
- The request is manifestly unfounded or excessive (repeat or abusive requests); this must be assessed individually and objectively per the Article 12(5) assessment in §7.2. In Quebec, this needs an authorization (section 7.2.7).

### 7.2 Article 12(5) assessment (manifestly unfounded or excessive)

GDPR Article 12(5) makes information and communications free of charge by default. Where requests are manifestly unfounded or excessive, the controller may charge a reasonable fee reflecting administrative costs or refuse to act; it bears the burden of demonstrating that character, with documented evidence before the fee or refusal is communicated (see also EDPB Guidelines 01/2022). Separately, Article 15(3) permits a reasonable administrative-cost-based fee for further copies requested by the data subject.

#### 7.2.1 Default: free of charge

All DSRs under Articles 15 to 22, privacy notices under Articles 13 and 14, and breach notifications to data subjects under Article 34 are free of charge (Article 12(5) sentence 1). A charge or refusal is the **exception**.

#### 7.2.2 Manifestly unfounded: criteria

For access requests, document why Article 15's requirements are clearly and objectively unmet. Absence of personal data normally calls for confirmation of non-processing. The requester need not justify their purpose. Seek necessary clarification; lack of a narrow scope does not itself establish manifest unfoundedness.

#### 7.2.3 Excessive requests: criteria

Assess each request individually. For repetition, document previous responses, overlap, elapsed time, likely data changes, and the processing context; no fixed interval establishes excessiveness. Workload, data volume, requesting all personal data, or intended litigation does not alone justify refusal or a fee. Any reliance on abuse must be supported by documented evidence: for example, an offer to withdraw the request in return for a benefit from the controller, or malicious use to harass the controller or its staff with no purpose other than disruption (paragraph 190). Apply EDPB Guidelines 01/2022, paragraphs 175-190; assess other rights against their own statutory requirements.

#### 7.2.4 Action options under Article 12(5)

Where the determination is substantiated, select a reasonable fee or refusal according to the circumstances and document why that response is appropriate (EDPB Guidelines 01/2022, paragraphs 191-193):

| Action | Description | Constraints |
|---|---|---|
| **(a) Charge a reasonable fee** | Take into account the administrative costs of providing the information, the communication, or the action requested | Fee MUST be cost-recovery, not punitive; the controller must be able to demonstrate the cost-basis of the fee |
| **(b) Refuse to act on the request** | Decline the request entirely | Subject retains the rights to complain and to seek a judicial remedy that section 7.3 names |

The controller cannot do both.

#### 7.2.5 Burden-of-proof requirements

The documentation required:

1. Written assessment against the applicable §7.2.2 and §7.2.3 grounds with quoted evidence.
2. Legal Counsel sign-off on the assessment before fee or refusal is communicated; while Legal Counsel is away, section 7.3 applies.
3. DPO sign-off on the fee-or-refusal election.
4. Written communication to the subject naming: the determination, the specific Article 12(5) ground invoked, the action taken (fee with amount and basis, before it is charged, OR refusal), and the rights to complain and to seek a judicial remedy. A refusal goes out within the time limit in section 7.3.
5. Entry in the DSR register linking the assessment, sign-offs, and subject communication.

Fee and refusal evidence is retained for the period in section 9.2, or longer where the supervisory authority has indicated a longer retention requirement.

#### 7.2.6 Reasonable-fee calculation

Where the controller elects to charge a reasonable fee (Article 12(5)(a)):

| Element | Method |
|---|---|
| Cost categories | (a) staff time for retrieval, review, and redaction; (b) storage media if physical copy requested; (c) postage if physical delivery; (d) external Legal Counsel time if involved in redaction review |
| Hourly rate | Internal staff: salary-based cost-recovery rate (NOT a punitive markup). External counsel: actual rate charged to the controller |
| Fee cap | The fee MUST be cost-recovery only; no profit margin |
| Itemization | Fee communication to the subject MUST itemize the cost categories and time/rate applied |
| Payment method | The controller MUST NOT require advance payment that effectively denies the right; payment-on-delivery is acceptable; instalment options should be offered for substantial fees |
| Waiver | The controller MAY waive the fee in cases of demonstrated financial hardship without prejudice |

The fee schedule should be documented as an internal cost-recovery policy reviewed annually.

#### 7.2.7 Cross-regime equivalents

| Regime | Equivalent provision | Notable variations |
|---|---|---|
| **UK GDPR** (UK) | Article 12(5) (same as EU GDPR) | Apply the administrative-cost and evidence requirements in sections 7.2.4 to 7.2.6. For the period, see section 3 and the [UK annex](jurisdictions/annex-privacy-united-kingdom.md). Confirm the current right-of-access guidance directly with the Information Commission |
| **LGPD** (Brazil, Article 18) | Free of charge to the data subject; regulation sets only the deadlines and terms (Art 18 §5) | No explicit "manifestly unfounded or excessive" exception in primary law |
| **PIPL** (China, Article 50) | Requires a convenient mechanism to receive and handle individuals' rights requests; reasons must be given for rejection, and the individual may bring proceedings in a people's court | Article 50 prescribes no fee rule or repeated-request fee exception; do not cite it as authority for charging |
| **PIPEDA** (Canada) | Minimal or no cost (Sch 1 clause 4.9.4; also OPC guidance); where a cost applies, the organization notifies the individual of the approximate cost before proceeding (s. 8(6)(a)) | Organization may proceed at a cost only after the individual advises that the request is not withdrawn following approximate-cost notice (s. 8(6)(a)-(b)) |
| **Quebec** (CQLR c. P-39.1, s. 46) | The Commission d'accès à l'information can authorize the organization to disregard requests that are obviously improper by their number or their repetitious or systematic nature, or that do not fit the object of the Act. It can also limit the scope of a request or extend the time to reply | The organization does not refuse on this ground by itself; it applies to the Commission within 30 days of receipt of the latest request |
| **CCPA / CPRA** (California) | Generally free (Cal. Civ. Code s. 1798.130(a)(2)(A)); "manifestly unfounded or excessive, in particular because of their repetitive character" exception (s. 1798.145(h)(3)); business may charge reasonable fee or decline | Fee accounts for administrative costs; refusal requires notice of the reason; business bears the burden of showing a request is manifestly unfounded or excessive (s. 1798.145(h)(3)). A request to know need not be answered more than twice in 12 months (s. 1798.130(b)); the consumer is still told so |
| **APPI** (Japan, Articles 32(1)(iii), 38) | A fee within a reasonable amount considering actual costs is permitted for purpose-of-use notification and disclosure requests (Article 38); the fee amount must be accessible to the person, including through answers provided without delay on request (Article 32(1)(iii)) | No explicit "manifestly unfounded" gate |

Where several regimes apply to one request, the organization charges a fee or refuses as unfounded or excessive only where every applicable regime allows it, within the strictest of their conditions.

### 7.3 Denial process

1. The Data Protection Officer documents the proposed grounds for denial with reference to the specific legal provision.
2. Legal Counsel reviews the denial rationale and provides written concurrence confirming the legal basis. A denial cannot proceed without this concurrence or that of the substitute (below): it is the independent review of record, so no denial rests on a single officer's judgement.
3. The DPO signs off on the denial in writing before notification is sent to the data subject.
4. The data subject is notified in writing of the denial, the specific grounds as far as they may be told (below), and their right to lodge a complaint with the relevant supervisory authority (the Information Commission; OPC; CAI; or other applicable authority). The notice also names, under the GDPR and UK GDPR, the possibility of seeking a judicial remedy and, under the UK GDPR, of complaining to the organization under section 164A of the Data Protection Act 2018 (Art. 12(4); section 7.4); under the CCPA / CPRA, any right to appeal the decision to the business (Cal. Civ. Code s. 1798.145(h)(2)); in Colorado and Virginia, how to appeal; and any other remedy that the applicable law gives. It is sent without delay and at the latest within one month of receipt under the GDPR (Art. 12(4), which provides no extension), before the end of the applicable time period under the UK GDPR (Arts. 12(4) and 12A), and within the response time in section 3 under any other law.
5. The denial, its grounds, the concurrence, and the DPO sign-off are recorded in the DSR register.

All denials must be justified in writing, carry this written concurrence, and be reviewed by the DPO before being communicated to the data subject. Of these, [`privacy/policy-privacy-and-data-governance.md`](policy-privacy-and-data-governance.md) §4.8 asks for the written justification and the review by the DPO; the concurrence is a rule of this procedure.

**When Legal Counsel is away or has not decided**

- **Who.** The substitute named for legal holds (section 7, item 4, of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md)) gives the concurrence, and also the confirmation of the wording and content below. For data ordered by a court or an authority, item 6 there applies.
- **When.** From five business days before the last day, or from half of the period, whichever comes first; in a period of five business days or less, from receipt. The period counts from receipt of the request. The Data Protection Officer names both days to Legal Counsel and the substitute at intake or as soon as a denial is likely.
- **If the substitute is silent too.** The person gets a truthful interim answer by the last day: the request has been received, it is still open, and these are the rights to complain and to seek a judicial remedy. Any extension that the law allows is used in time, with its notice and reasons. The Data Protection Officer tells Executive Management as soon as a decision is likely to come too late.
- **Silence is neither a refusal nor a grant.** The request stays open and is decided without delay. The interim answer extends no period, and a law can count a late answer as a refusal (for example PIPEDA s. 8(5) and Quebec s. 32).

**When the reason may not be told**

This applies to every message and answer under this procedure and under section 7 of the same standard, also to access replies, extension notices, interim answers and templates.

- **Limits by law.** A law or a lawful order can forbid or limit telling a person the reason for a delay, a hold or a refusal, or that a report or an investigation exists. Examples are a disclosure to a government institution that objects (PIPEDA s. 9(2.4)(c)) and a report on suspected money laundering (national law under Directive (EU) 2015/849, Art. 39(1); from 10 July 2027, for most obliged entities, Regulation (EU) 2024/1624, Art. 73(1)). A reason is left out only as far as a law or a lawful order forbids or limits it, and data only as far as the law allows.
- **Check.** A copy, a note, a flag, a source, a retention period or a list of recipients can show a report or an investigation as clearly as a reason. The Data Protection Officer checks every answer for this before it goes out.
- **Wording.** Legal Counsel first confirms the wording and content of a message that would show a hold, an investigation, an authority or a report to one. The Data Protection Officer asks for this at once, and in time for the last day. Until then, the person gets only an acknowledgement in ordinary words, or by the last day the interim answer above. It states nothing untrue, names no hold, investigation or authority, and does not hint that something is held back. What clearly shows none of these is still answered in time, and a neutral question about identity that section 4.2 calls for can still go out.

**Further rules by law**

- **Canada (PIPEDA).** The refusal is in writing, with the reasons and any recourse under Part 1 of the Act (s. 8(7)). Where access is refused because the information was collected under s. 7(1)(b), the Privacy Commissioner of Canada is notified in writing (s. 9(5)).
- **Canada (PIPEDA), objection by a government institution (s. 9(2.3)).** The organization refuses to the extent of s. 9(2.4)(a) and notifies the Privacy Commissioner in writing and without delay (s. 9(2.4)(b)). It does not disclose to the individual the objection, the notices to the institution or the Commissioner, or any information it has about the disclosure to, or request by, the institution (s. 9(2.4)(c)).
- **Quebec.** The person in charge gives the reasons, the provision of law, the remedies and their time limit, and on request helps the person understand the refusal (s. 34).
- **California.** See section 6.5 for a denied deletion, and the United States annex and 11 CCR ss. 7023(f) to (h), 7024(e) and 7222(f) for the rest. Where a correction of health information is denied, the consumer is told that they can add a written statement of up to 250 words for each item to their record (s. 7023(f)(3)).
- **Colorado and Virginia, appeals.** The CIO answers. Where the CIO took part before, another member of management answers: one person, whom the Executive Committee has named in advance for all such appeals. Answered in writing with reasons: Colorado within 45 days of receipt, extendable by 60 where reasonably necessary, with notice and reasons within the first 45; Virginia within 60 days. The answer in Colorado, and in Virginia if the appeal is denied, says how to contact the Attorney General (see the United States annex).

### 7.4 Complaints to the controller (United Kingdom)

A person can complain to the organization itself about an infringement of the UK GDPR, or of Part 3 of the Data Protection Act 2018, in connection with their personal data (s. 164A of that Act). The Data Protection Officer:

1. Makes it easy to complain, for example with a form that can be completed electronically and by other means.
2. Acknowledges the complaint within the period of 30 days beginning when it is received.
3. Without undue delay, takes appropriate steps to respond, including enquiries as far as appropriate and telling the person about progress, and tells the person the outcome.
4. Records the complaint, the dates and the outcome in the DSR register.

---

## 8. Cross-border and AI considerations

### 8.1 Cross-border requests

Where a request involves personal data transferred across jurisdictions, the Data Protection Officer:

- Determines the applicable legal rights in each relevant jurisdiction.
- Identifies any legal mechanism constraints (e.g., PIPL restrictions on disclosing China-held data in response to foreign legal requests).
- Consults Legal Counsel before fulfilling or denying the cross-border element of the request.

### 8.2 AI-derived data

Data subjects have the right to access data held about them regardless of whether it was directly provided or derived through automated processing, including AI systems. When fulfilling access requests:

- The scope of the response includes AI-inferred or AI-derived personal data attributes (e.g., risk scores, profiling outputs, predicted categories) where those attributes are held and associated with the data subject.
- The Data Protection Officer coordinates with the CISO and AI system owners to retrieve AI-derived data within the access scope.
- The system card or model card for relevant AI systems is consulted to confirm what data is generated and retained.

### 8.3 Automated decision review (GDPR art. 22)

Where a data subject exercises their right to human review of an automated decision:

1. The Data Protection Officer identifies the AI system and decision record involved.
2. A qualified human reviewer (not the same system that generated the original decision) conducts an independent review in time for an answer within the one month that section 3 defines, not one month from the start of the review.
3. The reviewer documents the logic reviewed, the evidence assessed, the outcome, and any changes to the original decision.
4. The data subject is notified of the review outcome in writing.
5. If the original decision is maintained, the reasons must be clearly explained.

In every review, the person can give their point of view and contest the decision, and the reviewer considers this and has the authority to change the decision (GDPR Art. 22(3); UK GDPR Art. 22C(2)). For Brazil, Quebec, China and California, see section 3 and the country annexes.

---

## 9. Record keeping

### 9.1 DSR register

The CIO's team maintains the DSR register as a living record of all requests received, and the Data Protection Officer checks it. The register must be accessible to the CIO and available for production to supervisory authorities on request. The DSR register contains, for each request, all fields defined in §4.3 plus fulfilment notes, denial grounds where applicable, and closure date.

### 9.2 Retention

DSR records, including intake records, the note on the identity check, internal assessments, response copies, denial documentation, and DPO sign-off records, are retained as follows:

| Request | Retention | Source |
| --- | --- | --- |
| Access | 3 years following the closure date | Section 4 of the [Data Retention Schedule](../governance/register-data-retention-schedule.md) |
| Any other right, such as correction, deletion, or objection | 3 years following the closure date, or longer where applicable law requires it | The same row of that schedule |
| Access, amendment, or accounting of disclosures under HIPAA | At least 6 years from the date of creation or the date when last in effect, whichever is later; a longer period above stays | Section 6 of the [HIPAA Operational Compliance Procedure](../compliance/healthcare/procedure-hipaa-operational-compliance.md); 45 CFR 164.530(j)(2) |

Copies of identity documents, and other evidence collected to verify identity, are not kept for these periods: they are deleted when the case is closed, unless a hold described below covers them. A note stays in the case file that identity was checked, by which method, and with what outcome (section 9.3).

For requests under the CCPA / CPRA, new personal information collected to verify identity does not wait for the closure: it is deleted as soon as practical after the request is processed, except as required to comply with 11 CCR section 7101 (section 7060(d)). The log content in section 7101(b) does not include identity evidence, so here too only the note on the method and outcome stays. The request records serve no other purpose, except to review and modify the processes for compliance (section 7101(d)).

These rules also go before the periods in the table:

- **Identity evidence, Colorado** (data used in a consequential decision with covered ADMT): used for nothing else and deleted as soon as practical after the review of the request, also before the closure (4 CCR 904-6, Rule 8.5(E), effective 2027-01-14).
- **Information that is the subject of a request, Canada and Quebec:** section 5.2, item 4, of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md).

Records subject to regulatory investigation, litigation hold, or supervisory authority inquiry are retained, regardless of these periods, until Legal Counsel or, under section 8 of that standard, the substitute, in writing, formally releases the hold or narrows it so that it no longer covers them. Where a law demands that data in them is erased or corrected, section 7, item 5, of that standard applies.

### 9.3 Evidence of fulfilment

For each completed request, the case file must include:

- Confirmation of identity verification method and outcome.
- Data location and scope documentation.
- Redaction log (where applicable).
- Who was told under section 6.5 and when, or why this was impossible or involved disproportionate effort (where applicable).
- Copy of the response delivered to the data subject.
- Secure delivery confirmation.
- Closure approval by the Data Protection Officer.

---

## 10. Metrics

The following metrics are tracked and reported to the CIO at the quarterly Privacy Governance Review:

| Metric | Definition | Target |
| --- | --- | --- |
| **Requests Received** | Total DSRs received in the reporting period, by right type | Tracked; volume trend monitored |
| **On-Time Fulfilment Rate (%)** | Percentage of requests that received the required response (fulfilment, or a lawful refusal with reasons) within the applicable legal timeframe | 100% |
| **Denial Rate (%)** | Percentage of requests denied wholly or in part | Tracked; material increase triggers process review |
| **Average Response Time (days)** | Mean number of calendar days from request receipt to response delivery | Target: ≤ 25 days (ahead of the one-month deadline); requests under a clock measured in hours, such as Indonesia's 3 x 24-hour windows, are reported separately against that clock |
| **Identity Verification Failure Rate (%)** | Percentage of requests suspended or closed due to failure to verify identity | Tracked; used to assess intake process usability |
| **AI-Related DSR Rate (%)** | Percentage of SARs that included AI-derived data elements in scope | Tracked; informs AI data governance programme |
| **Escalations to CIO** | Number of requests escalated to CIO as complex or contentious | Tracked |

---

## 11. Framework alignment

| Control Area | Framework Reference |
| --- | --- |
| Data subject rights management | ISO/IEC 27701:2025 (PII principals' rights); CSA CCM v4.1 DSP-11, DSP-01 |
| Access and transparency | GDPR Art. 15; UK GDPR Art. 15; PIPEDA Sch 1 Principle 9 (Individual Access); PIPL Art. 45; EDPB Guidelines 01/2022 on the right of access (v2.1) |
| Correction and rectification | GDPR Art. 16; UK GDPR Art. 16; PIPEDA Sch 1 Principle 9 (amendment); PIPL Art. 46 |
| Deletion and erasure, and telling recipients | GDPR Art. 17; GDPR Art. 19; UK GDPR Art. 17; UK GDPR Art. 19; PIPL Art. 47; Cal. Civ. Code s. 1798.105; 11 CCR s. 7022 |
| Data portability | GDPR Art. 20; UK GDPR Art. 20 |
| Restriction of processing | GDPR Art. 18; UK GDPR Art. 18 |
| Objection to processing | GDPR Art. 21; UK GDPR Art. 21; PIPEDA Sch 1 Principle 3 (withdrawal of consent) |
| Automated decision review | EU GDPR Art. 22; UK GDPR Arts. 22A-22D (per the UK annex) |
| DPO accountability and record keeping | GDPR Art. 37 to 39; ISO/IEC 27701:2025 §5.3, Annex A.1.2.9, A.3.4 |
| Retention of DSR records | [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md); [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md) |

---

*This document is released under the CC BY-SA 4.0 licence. See [`LICENSE`](../LICENSE) in the repository root.*

---

**End of Document**
