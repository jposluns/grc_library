# HIPAA Operational Compliance Procedure

**Document Title:** HIPAA Operational Compliance Procedure\
**Document Type:** Procedure\
**Version:** 0.2.0\
**Date:** 2026-12-30\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/healthcare/annex-healthcare-sector-requirements.md`](annex-healthcare-sector-requirements.md), [`compliance/healthcare/annex-healthcare-united-states.md`](annex-healthcare-united-states.md), [`compliance/healthcare/README.md`](README.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../policy-legal-and-regulatory-compliance.md), [`privacy/policy-privacy-and-data-governance.md`](../../privacy/policy-privacy-and-data-governance.md), [`privacy/procedure-data-subject-rights-management.md`](../../privacy/procedure-data-subject-rights-management.md), [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md), [`supply-chain/standard-supplier-security-and-privacy-assurance.md`](../../supply-chain/standard-supplier-security-and-privacy-assurance.md)\
**Classification:** Public\
**Category:** Compliance: Sector-Specific\
**Review Frequency:** Annual and upon material change to 45 CFR Part 164\
**Repository Path:** [`compliance/healthcare/procedure-hipaa-operational-compliance.md`](procedure-hipaa-operational-compliance.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure operationalizes the HIPAA obligations that a covered entity or business associate must execute on a clock: the HIPAA Privacy Rule individual-rights response timelines, the Notice of Privacy Practices and minimum-necessary duties, the cross-rule six-year documentation-retention requirement, the breach-determination test that decides whether notification is required, and the business associate agreement content requirement. It translates the regulatory landscape mapped in the [Healthcare Sector GRC Requirements Annex](annex-healthcare-sector-requirements.md) into repeatable operational steps, so a compliance office can run its request-handling, records-retention, breach-response, and vendor-assurance programmes directly.

The governing text is 45 CFR Part 164 (the HIPAA Privacy, Security, and Breach Notification Rules). Section citations are given so each step traces to its authority; confirm the consolidated text against the current eCFR before relying on a specific paragraph, because Part 164 is amended from time to time. On 18 June 2025 a federal court vacated most of the 2024 Privacy Rule amendments. The eCFR issue of 24 June 2026 still printed the vacated text, which includes 164.509 and 164.520(b)(1)(ii)(F) to (H). Do not apply the vacated text. The 2024 changes to the notice for substance use disorder records (42 CFR Part 2) were not vacated.

---

## Scope

1. Applies to the organization when it acts as a HIPAA covered entity or as a business associate (including a subcontractor business associate) that creates, receives, maintains, or transmits protected health information (PHI) or electronic PHI (ePHI).
2. Covers the operational obligations that carry a statutory clock or a defined content requirement: individual right of access, amendment, and accounting of disclosures; the Notice of Privacy Practices; minimum necessary; documentation and retention; breach determination and notification; and business associate agreements. Also covers the administrative duties in section 10.
3. Does not restate the Security Rule administrative, physical, and technical safeguards (mapped in the [sector annex](annex-healthcare-sector-requirements.md), Key regulatory requirements, and in the [United States annex](annex-healthcare-united-states.md), Security Rule) or the country-regulator overlay structure; it is HIPAA operational depth, not a jurisdiction overlay.
4. Applies to the Chief Compliance Officer, the privacy official, the Data Protection Officer (privacy lead), Legal Counsel, Security Owners, business relationship owners, and Internal Audit, as set out below.

---

## Governance and accountability

| Role | Responsibility |
| --- | --- |
| **Chief Compliance Officer** | Owns this procedure and the HIPAA compliance programme; co-approves exceptions to this procedure, in addition to the §4.2.2 risk-tier approver of the [Exception and Risk Acceptance Management Policy](../../governance/policy-exception-and-risk-acceptance-management.md) (this co-approval is a rule of this procedure: §4.2.2 itself asks for a compliance officer's co-approval only for trade and customs exceptions); receives the request-handling and breach-log reporting. For a business associate, prepares and sends the breach notices to covered entities (section 7, step 6). |
| **Privacy official** | The person whom a covered entity must designate, and document (45 CFR 164.530(a)(1)(i) and (2)); this can be the Data Protection Officer. Decides, and records in writing, the day of the changeover to each amended duty, how to treat requests open on that day, and which business associate agreements to review. Prepares and sends the breach notices (section 7, step 6). For a business associate, see Privacy Rule changes in 2027, step 3, and section 7, step 6. |
| **Legal Counsel** | Advises on which business associate agreements to review. Decides whether a breach notice is due, and approves the notices (section 7, step 6). |
| **Data Protection Officer** | Operates the individual-rights request handling (access, amendment, accounting), the Notice of Privacy Practices, and the minimum-necessary determinations; is the privacy lead for breach risk assessment. |
| **Security Owner** | Maintains the Security Rule safeguards the two annexes map, and supports breach investigation for ePHI incidents. |
| **Business relationship owner** | Confirms a compliant business associate agreement is in place before PHI is shared with a vendor, and tracks subcontractor flow-down. |
| **Internal Audit** | Reviews retention-schedule adherence, request-clock performance, and breach-determination records at the review frequency. |

**Exception scope limit.** An exception under this procedure must not waive an applicable statutory or regulatory obligation, and must not extend a deadline prescribed by 45 CFR Part 164 beyond any extension or delay that Part 164 itself permits; it must not cover anything other than this procedure's internal implementation choices.

---

## Privacy Rule changes in 2027

The final rule of 19 November 2026 (91 FR 74848) amends the Privacy Rule, including 164.514, 164.520, 164.524, and 164.532, and adds 164.525. Sections 1, 4, 6, and 8 state the present duty and the amended duty. The dates are:

| Period | What applies |
| --- | --- |
| Until 18 January 2027 | The present text. The organization may already do what the amended text asks where this also meets the present text. |
| 19 January 2027 to 18 July 2027 | The amended text is in effect, but compliance with its new requirements is not yet mandatory. The organization may comply early. HHS has stated that it will not take action for noncompliance with the new requirements that occurs before the compliance date. |
| From 19 July 2027 | The organization must comply with the amended text. Certain existing business associate agreements have more time (section 8). |

1. The privacy official sets the day on which the organization changes over to each amended duty, and records it in writing. This day is no later than 19 July 2027. Until this day, follow the present duty. The duty to seek an acknowledgment of the notice is different: it ends on 19 January 2027 (section 4).
2. Promptly revise, document, and implement the affected policies and procedures (45 CFR 164.530(i)). Except when required by law, do not make a material change to a practice that the notice describes before a notice that reflects the change is in effect (45 CFR 164.520(b)(3)). Train each workforce member whose functions the change affects within a reasonable period after the change takes effect, and document the training (45 CFR 164.530(b)(2)).
3. A business associate need not designate a privacy official, because 45 CFR 164.530(a)(1) binds only covered entities. Where it carries out a duty for a covered entity, it follows that covered entity's decisions on the changeover day and on open requests. Its Chief Compliance Officer decides, on the advice of Legal Counsel, which of its own agreements to review, and records the decision in writing.

---

## 1. Individual right of access

These steps, and those in sections 2 and 3, apply to a covered entity. A business associate acts as its business associate agreement provides (section 8). Where the agreement has it carry out one of these duties for the covered entity, it follows the steps for that duty (45 CFR 164.504(e)(2)(ii)(H)).

1. Act on an individual's request for access to PHI in a designated record set within the limit in the table. To act means to tell the individual that the request is accepted and provide the access, or to give a written denial, for all or part of the request (45 CFR 164.524(b)(2)(i)).

   | Point | Present duty | Amended duty, at the latest from 19 July 2027 |
   | --- | --- | --- |
   | Limit | No later than **30 days** after receipt (164.524(b)(2)(i)) | As soon as practicable, and no later than **15 calendar days** after receipt (164.524(b)(2)(i)). Where another federal or state law requires access in less than 15 calendar days, that shorter period counts as practicable, so act within it (164.524(b)(2)(iii)) |
   | Extension, only where the organization cannot act within the limit | **One**, of no more than **30 days** (164.524(b)(2)(ii)) | **One**, of no more than **30 calendar days** (164.524(b)(2)(ii)) |
   | Written statement to the individual, with the reasons for the delay and the date by which the organization will complete its action | Within the first 30 days | Within the first 15 calendar days |
   | Talks with the individual about the scope or format of the request | Permitted, to help provide the access in time (164.524(c)(3)(i)) | Permitted, but they do not extend the limit (164.524(c)(3)) |
   | Time needed to verify identity | The present text is silent. The limit runs from receipt, and the text names no pause for this check (164.524(b)(2)), so count this time within the 30 days (library's reading) | HHS states in the preamble that this time counts within the 15 calendar days, and so does the time needed to obtain information from the individual or a business associate, or to forward the request to a business associate |

2. The final rule does not say which limit applies to a request that arrives before 19 July 2027 and is still open on that day (library's reading). The privacy official decides this, also for an earlier changeover day, and records the decision in the request log. Action as soon as practicable, and no later than 15 calendar days after receipt, meets both limits.
3. The organization may require a written request if it tells individuals so (45 CFR 164.524(b)(1)). Where the identity or authority of the requester is not known, verify it before disclosure (45 CFR 164.514(h)(1)); the table in step 1 states how this time counts. The suspension in section 4.2 of the [Data Subject Rights Management Procedure](../../privacy/procedure-data-subject-rights-management.md) does not pause a limit in sections 1 to 3. At the latest from 19 July 2027, these limits also apply:
   - A paper or electronic request that itself documents the individual's exercise of the right counts as a written request (45 CFR 164.524(b)(1)(ii)).
   - Do not impose a measure for making requests that impedes access when a measure that is less burdensome for the individual is practicable for the organization (45 CFR 164.524(b)(1)(iii)).
   - Do not impose an unreasonable verification measure that would impede an individual from exercising any right under Part 164. A measure is unreasonable if it costs the individual unnecessary effort or resources when a less burdensome one is practicable for the organization (45 CFR 164.514(h)(2)(v)). The duty to verify identity remains.
4. Provide the access in the form and format the individual requests, if it is readily producible in that form and format. If it is not, follow the alternatives in 45 CFR 164.524(c)(2). The present text already gives the individual an electronic copy, on request, of PHI that is held electronically (45 CFR 164.524(c)(2)(ii)). Arrange a convenient time and place for the individual to inspect the PHI or obtain a copy, or mail the copy if the individual requests this (45 CFR 164.524(c)(3)). At the latest from 19 July 2027:
   - An electronic form and format in which another applicable federal or state law requires access counts as readily producible (45 CFR 164.524(c)(2)(iii)).
   - Send the copy electronically if the individual requests this. This includes email, and the individual's personal health application where a copy is readily producible to or through it (45 CFR 164.524(c)(3)). The information in such an application is managed, shared, and controlled by or primarily for the individual, and is not managed, shared, or controlled by or primarily for a covered entity, or primarily for another person (45 CFR 164.501). HHS treats a copy sent to it as access by the individual, not as a copy to another person under step 5.
   - When the organization offers a summary instead of a copy, tell the individual that they keep the right to the copy if they do not agree to the summary. This does not apply where the summary is offered because the copy is denied; the denial steps then apply (45 CFR 164.524(c)(2)(iv)(B)).
5. An individual can direct the organization to send a copy to another person. In 2020 a federal court limited this right to an electronic copy of PHI in an electronic health record.
   - Present duty: the request must be in writing, be signed by the individual, and clearly identify the person and where to send the copy (45 CFR 164.524(c)(3)(ii)).
   - Amended duty, at the latest from 19 July 2027: the request must be clear, conspicuous, and specific. The organization may require it in writing if it tells individuals so. The amended limit, extension, and written statement in step 1 apply, and so does the summary statement in step 4 (45 CFR 164.524(d)).
   - Where a request falls outside this right, the individual can obtain the copy and send it on, or give a valid authorization (45 CFR 164.508).
6. Charge the individual no more than a reasonable, cost-based fee for a copy, or for an agreed summary or explanation (45 CFR 164.524(c)(4)). Charge no fee when the individual inspects the PHI. HHS states that the final rule does not address the fees for a copy sent to another person under step 5.
   - Present duty: the fee includes only labour for copying, supplies for a paper copy or for requested portable media, requested postage, and preparation of the agreed summary or explanation.
   - Amended duty, at the latest from 19 July 2027: the fee includes only labour for copying, supplies for a non-electronic copy, requested postage for a non-electronic copy or for the summary or explanation, and labour to prepare the agreed summary or explanation. Charge no fee when the individual accesses electronic PHI through an internet-based method such as a personal health application. The amended text also states expressly that inspection is free of charge.
7. At the latest from 19 July 2027, if the organization charges fees for copies of PHI, post a fee schedule on its website, if it has one. Also make the schedule available at the point of service and on request (45 CFR 164.525). The schedule states:
   - every type of access that is free of charge; and
   - the standard fees, where the organization generally charges them, for copies to the individual, for copies sent to another person under step 5, and for copies disclosed under a valid authorization, in all available forms and formats.
8. Deny access only on a ground in 45 CFR 164.524(a), or, for a copy to another person in the amended text, in 45 CFR 164.524(d). For example, psychotherapy notes are outside the right of access, and a correctional institution may deny an inmate a copy on the terms of 45 CFR 164.524(a)(2)(ii). Give a denial in writing, in plain language, and within the limit in step 1. State the basis, any right to a review and how to use it, and how to complain to the organization or to HHS, with the name or title and the telephone number of the organization's contact. To the extent possible, give access to the rest of the requested PHI. If the individual requests a review of a reviewable denial, promptly refer it to a licensed health care professional who was not directly involved in the denial, promptly give the individual written notice of the outcome, and act on it. If the organization does not hold the PHI but knows where it is held, tell the individual where to send the request (45 CFR 164.524(d); 164.524(e) in the amended text).
9. Record the request, the date of receipt, the response date, and any extension in the request log retained under section 6.
10. Document the designated record sets that are subject to access, and the titles of the persons or offices that receive and process requests (45 CFR 164.524(e); 164.524(f) in the amended text). At the latest from 19 July 2027, also document the electronic health records that are subject to step 5.

---

## 2. Amendment of protected health information

1. On receipt of a request to amend PHI in a designated record set, act on the request no later than **60 days** after receipt (45 CFR 164.526(b)(2)(i)).
2. Where the 60-day deadline cannot be met, take one extension of no more than 30 additional days, with a written statement of the reason and the completion date within the original 60 days (45 CFR 164.526(b)(2)(ii)).
3. If the organization accepts the amendment, make it, tell the individual, and obtain the individual's agreement on the persons to notify. Make reasonable efforts to inform, and provide the amendment within a reasonable time to, those persons and any others, including business associates, that the organization knows hold the PHI and may have relied, or could foreseeably rely, on it to the individual's detriment (45 CFR 164.526(c)). Deny an amendment only on a ground in 45 CFR 164.526(a)(2). If the organization denies the amendment, give the individual a written denial in plain language within the same time limits. State the basis, the right to submit a statement of disagreement and how to do so, the right to ask that the request and the denial go with future disclosures if no statement is submitted, and how to complain to the organization or to HHS, with the name or title and the telephone number of the organization's contact (45 CFR 164.526(d)(1)). Link the request, the denial, and any statement of disagreement and rebuttal to the record, and include them with later disclosures as 45 CFR 164.526(d)(4) and (5) require. Give the individual a copy of any rebuttal (45 CFR 164.526(d)(3)). When another covered entity informs the organization of an amendment, amend the PHI in the organization's own designated record sets (45 CFR 164.526(e)). Record the outcome in the request log.

---

## 3. Accounting of disclosures

1. On receipt of a request for an accounting of disclosures, provide the accounting no later than **60 days** after receipt (45 CFR 164.528(c)(1)). It covers the six years before the request, or a shorter period that the individual asks for, except the disclosures that 45 CFR 164.528(a)(1) leaves out, and it has the content of 45 CFR 164.528(b). Suspend this right for disclosures to a health oversight agency or law enforcement official where the agency or official requests it on the terms of 45 CFR 164.528(a)(2). Provide the first accounting in any 12-month period free of charge. For a further accounting in that period, the organization may charge a reasonable, cost-based fee if it tells the individual in advance and lets the individual withdraw or change the request (45 CFR 164.528(c)(2)).
2. Where the 60-day deadline cannot be met, take one extension of no more than 30 days, with a written statement of the reasons and the completion date within the original 60 days (45 CFR 164.528(c)(1)(ii)).
3. Maintain the disclosure records needed to produce the accounting, and each written accounting provided, for the retention period in section 6 (45 CFR 164.528(d)). Also document the titles of the persons or offices that receive and process requests under section 2 and this section (45 CFR 164.526(f) and 164.528(d)(3)).

---

## 4. Notice of Privacy Practices

These steps apply to a covered entity that 45 CFR 164.520 requires to have a notice.

1. Maintain a Notice of Privacy Practices in plain language that describes the uses and disclosures the organization may make, the individual's rights, and the organization's legal duties (45 CFR 164.520(a) and (b)). Where the organization holds substance use disorder records subject to 42 CFR Part 2, the notice also covers them.
2. Make uses and disclosures of PHI consistent with the notice in effect (45 CFR 164.502(i)).
3. Provide the notice to any person who requests it, and post it prominently on any website the organization maintains that describes its customer services or benefits (45 CFR 164.520(c)). In addition:
   - A health plan provides it to new enrollees at enrolment. At least once every three years, it tells the individuals it covers that the notice is available and how to obtain it.
   - A health care provider with a direct treatment relationship provides it no later than the date of the first service delivery. If the first service is delivered electronically, the provider sends the notice electronically, automatically and at the same time. In an emergency treatment situation, the provider gives it as soon as reasonably practicable afterwards. At each physical service site, the provider posts the notice and keeps copies that individuals can take.
4. Until 18 January 2027, a provider with a direct treatment relationship makes a good faith effort to obtain a written acknowledgment of receipt of the notice, except in an emergency treatment situation. If it does not obtain one, it documents the effort and the reason (45 CFR 164.520(c)(2)(ii)). From 19 January 2027, the amended text no longer contains this duty. The duty to provide the notice remains. The organization may still document that it provided the notice.
5. Revise the notice so that a version that meets the amended 45 CFR 164.520(b) is in effect no later than 19 July 2027. Do not replace the present header before 19 January 2027, because the present text prescribes its wording until then. Keep the other elements that 45 CFR 164.520(b)(1) requires, such as the effective date, but not the vacated ones (see Purpose). The new or changed elements are:
   - the new header in the wording that 164.520(b)(1)(i) prescribes, with the name, title, or office of the contact and the phone number and email address;
   - the right to inspect and obtain a copy of PHI at limited cost or, in some cases, free of charge, and the right to direct an electronic copy of PHI in an electronic health record to another person (164.520(b)(1)(iv)(C));
   - the right to discuss the notice with the designated contact person or office (164.520(b)(1)(iv)(G)); and
   - the name or title, telephone number, and email address of that person or office (164.520(b)(1)(vii)).
6. Make the revised notice available as 45 CFR 164.520(c) requires:
   - A health plan that posts its notice on its website prominently posts the change or the revised notice there by the effective date of the change. It then provides the revised notice, or information about the change and how to obtain the revised notice, in its next annual mailing to the individuals it covers.
   - A health plan that does not post its notice on a website provides the revised notice, or this information, to the individuals it covers within 60 days of the revision.
   - A provider with a direct treatment relationship makes the revised notice available on request from its effective date, and promptly updates the posted notice and the copies at each physical service site. It also replaces the notice on any website that step 3 covers.
7. The present text gives an inmate no right to the notice and exempts a correctional institution that is a covered entity (45 CFR 164.520(a)(4)). The amended text removes this exception. From 19 July 2027 at the latest, the duties in this section also apply to inmates and to these institutions, so such an institution then has a notice that meets step 5 in effect.
8. Retain each issued notice, any acknowledgments of receipt, and the records of good faith efforts to obtain them under section 6 (45 CFR 164.520(e) and 164.530(j)). From 19 January 2027, 164.520(e) no longer lists the acknowledgments and the records of these efforts. The final rule does not say what applies to those already collected. Keep them for the full six years (library's reading).

---

## 5. Minimum necessary

1. When using, disclosing, or requesting PHI, make reasonable efforts to limit it to the minimum necessary to accomplish the intended purpose, except where 45 CFR 164.502(b)(2) says that this duty does not apply. For treatment, this covers only disclosures to a health care provider and requests by a health care provider; it does not cover the organization's own uses of PHI for treatment (45 CFR 164.502(b)).
2. Implement role-based access policies and the reasonable-reliance conditions that operationalize minimum necessary (45 CFR 164.514(d)(2) and (d)(3)(iii)). For routine disclosures and requests, set policies or standard protocols that limit the PHI; review every other one individually against set criteria (45 CFR 164.514(d)(3) and (4)). Do not use, disclose, or request an entire medical record unless the whole record is specifically justified (45 CFR 164.514(d)(5)).

---

## 6. Documentation and retention

1. Retain required HIPAA documentation for **six years** from the date of its creation or the date it was last in effect, whichever is later. This applies to the Security Rule policies, procedures, and required documentation (45 CFR 164.316(b)(2)(i)) and to the Privacy Rule documentation, including the items sections 1 to 4 generate (45 CFR 164.530(j)). For acknowledgments of the notice, see section 4, step 8. Make the Security Rule documentation available to the persons who carry out the procedures, review it periodically, and update it as needed when environmental or operational changes affect the security of ePHI (45 CFR 164.316(b)(2)(ii) and (iii)).
2. Keep the request log, breach-determination records, and business associate agreements within this schedule. For the records of requests under sections 1 to 3, these six years replace the three years in section 9.2 of the [Data Subject Rights Management Procedure](../../privacy/procedure-data-subject-rights-management.md).
3. The six-year duty is independent of, and additional to, any longer retention a state law, a contract, or another regulation imposes.

---

## 7. Breach determination and notification

1. On discovery of an acquisition, access, use, or disclosure of PHI not permitted under the Privacy Rule, run the **breach-determination test**. First check the three exclusions in paragraph (1) of the breach definition in 45 CFR 164.402: an unintentional acquisition, access, or use in good faith and within the scope of authority by a workforce member or a person acting under the authority of a covered entity or business associate, with no further impermissible use or disclosure; an inadvertent disclosure between persons authorized to access PHI at the same covered entity, business associate, or organized health care arrangement, with no further impermissible use or disclosure; and a disclosure where the organization believes in good faith that the unauthorized recipient could not reasonably have retained the PHI. If no exclusion applies, the event is presumed to be a breach unless a risk assessment demonstrates a **low probability** that the PHI has been compromised, based on at least the four factors of 45 CFR 164.402: (i) the nature and extent of the PHI involved, including identifiers and the likelihood of re-identification; (ii) the unauthorized person who used the PHI or to whom the disclosure was made; (iii) whether the PHI was actually acquired or viewed; and (iv) the extent to which the risk to the PHI has been mitigated. The notification duty covers only unsecured PHI. PHI is not unsecured where a technology or methodology that HHS specifies in guidance has made it unusable, unreadable, or indecipherable to unauthorized persons (45 CFR 164.402). Keep documentation that supports the conclusion, because the burden of proof in step 5 applies (45 CFR 164.530(j)(1)(iv)).
2. Where notification is required, the role in which the organization holds the PHI decides whom it notifies. Give each notification listed in this step without unreasonable delay and in no case later than **60 calendar days** after discovery of the breach. A breach counts as discovered on the first day on which it is known, or by exercising reasonable diligence would have been known, to the organization. What certain persons know, or would have known by exercising reasonable diligence, counts as known to the organization, except for the person who committed the breach: in a covered entity, any workforce member or agent (45 CFR 164.404(a)(2)); in a business associate, any employee, officer, or other agent (45 CFR 164.410(a)(2)). The time that the test in step 1 takes does not extend these limits. Each of these limits is subject to the law-enforcement delay in step 4.
   - As a **covered entity**, notify the affected individuals (45 CFR 164.404(a) and (b)) and, for a breach affecting more than 500 residents of a state or jurisdiction, the media (45 CFR 164.406(a) and (b)). Notify HHS under step 3. Write the individual notice in plain language with the content that 45 CFR 164.404(c) lists, and send it by a method in 45 CFR 164.404(d): first-class mail, or email where the individual has agreed to it, with a substitute notice where contact information is insufficient or out of date. The media notice has the same content (45 CFR 164.406(c)).
   - As a **business associate**, notify each covered entity whose PHI the breach affects (45 CFR 164.410(a) and (b)). The Breach Notification Rule places the notices to individuals, the media, and HHS on the covered entity, not on the business associate. To the extent possible, identify each individual whose PHI is affected. Also give any other available information that the covered entity must include in the individual notice, at the same time or promptly afterwards as it becomes available (45 CFR 164.410(c)).
3. As a covered entity, also notify HHS (45 CFR 164.408(a)). For a breach affecting **500 or more** individuals, notify HHS contemporaneously with the individual notice (45 CFR 164.408(b)); for breaches affecting **fewer than 500** individuals, maintain a log and notify HHS not later than 60 days after the end of each calendar year for breaches discovered during the preceding calendar year (45 CFR 164.408(c)). Both are subject to the law-enforcement delay in step 4.
4. Where a law enforcement official states that a notification, notice, or posting under step 2 or 3 would impede a criminal investigation or cause damage to national security, delay it (45 CFR 164.412). For a written statement that specifies the time for which a delay is required, delay it for the period the official specifies. For an oral statement, document the statement, including the identity of the official making it, and delay the notification, notice, or posting temporarily and no longer than 30 days from the date of the oral statement, unless a written statement as described in this step is submitted during that time.
5. The organization bears the burden of demonstrating that required notifications were made or that the event did not constitute a breach (45 CFR 164.414(b)). Coordinate the investigation with the incident-response procedure.
6. The privacy official sends all notices to individuals, the media, and HHS. On the privacy official's written advice, Legal Counsel decides whether a notice is due. The privacy official prepares the notice and has Legal Counsel approve it. For these notices, this step applies instead of section 2.1 and of items 1 to 3 of section 2.3 of the [Data Protection and Privacy Breach Response Procedure](../../privacy/procedure-data-protection-and-privacy-breach-response.md). A notice that another law requires, such as a state law on breaches, follows section 2.3 there. A limit in step 2 or 3 never waits for a decision or an approval; a notice waits only for law enforcement, as step 4 sets (45 CFR 164.412):
   - If the privacy official disagrees at any time, even after Legal Counsel's decision, or if either the decision or the approval is missing when half of the time limit for the notice has passed, the privacy official at once asks executive management, which alone decides. Until it decides, no earlier decision counts. This is not a reason to wait: the duty to notify without unreasonable delay remains. The half is counted from this limit:
     - notices to individuals and to the media: the 60 calendar days after discovery in step 2;
     - notice to HHS of a breach affecting 500 or more individuals: the same limit as for the notice to individuals, at the latest 60 calendar days after discovery, because step 3 has both sent at the same time;
     - notice to HHS of a breach affecting fewer than 500 individuals: the 60 days after the end of the calendar year in which the breach was discovered, in step 3.
   - If, 12 hours before this limit ends, there is no decision that counts, or no approval that stands (it was never given, was withdrawn, or has ended), the privacy official sends the notice without it, even if the duty is unclear. Only a decision that no notice is due stops the notice, and only while it counts; it no longer counts once an authority requires the notice or new facts raise doubts. If step 4 delays the notice past this point, it goes out as soon as the delay ends.
   - Send the information that is available. For the notice to individuals, send the rest in one or more further mailings (45 CFR 164.404(d)(1)(i)). For the notices to the media and HHS, Part 164 does not provide for sending the rest later: the media notice has the listed content to the extent possible (45 CFR 164.404(c)(1) and 164.406(c)), and the notice to HHS goes in the manner that the HHS website specifies (45 CFR 164.408(b) and (c)). Only the library's own rule in section 7.3 of that procedure asks for a supplement to these two.
   - In a business associate, its Chief Compliance Officer prepares and sends the notice to each covered entity, instead of the Data Protection Officer in section 6.3 of that procedure. It goes out at once, unless step 4 delays it, and within any shorter time that the agreement sets. Legal Counsel approves this notice too, afterwards if necessary: it does not wait for a decision or an approval, because a processor tells the controller at once (section 2.3, item 1, there). Send the rest promptly as it becomes available (45 CFR 164.410(c)(2)).

---

## 8. Business associate agreements

1. Before PHI is created, received, maintained, or transmitted by a vendor on the organization's behalf, obtain satisfactory assurances through a written business associate agreement that meets the applicable requirements of 45 CFR 164.504(e) (Privacy Rule) and 45 CFR 164.314(a) (Security Rule), as required by 45 CFR 164.502(e).
2. Ensure that the agreement flows the equivalent requirements down to any subcontractor that creates, receives, maintains, or transmits PHI on the business associate's behalf (45 CFR 164.308(b) and 164.504(e)), whatever the supplier's tier under the [Supplier Security and Privacy Assurance Standard](../../supply-chain/standard-supplier-security-and-privacy-assurance.md).
3. The business relationship owner confirms the agreement is executed before data sharing begins and retains it under section 6.
4. Access requests: a business associate discloses the PHI to the covered entity or, where the agreement says so, directly to the individual or the person the individual designates (45 CFR 164.502(a)(4)(ii)). HHS states that where the agreement makes the business associate responsible for responding and the individual sends the request directly to it, the amended limit in section 1 runs from the day the business associate receives the request. Where the covered entity receives the request and forwards it, the limit runs from the day the covered entity received it. From 19 July 2027 the business associate must meet this limit even if the agreement has not yet been amended.
5. Existing agreements: the amended 45 CFR 164.532(e) treats an agreement as compliant with the contract requirements for a limited time if both of these conditions are met:
   - before 19 November 2026 the parties had entered into the written agreement and were operating under it, and it complied with the provisions of 164.314(a) or 164.504(e) that applied on that date; and
   - it is not renewed or modified from 19 January 2027 until 19 July 2027.
6. This treatment ends on the day the agreement is renewed or modified on or after 19 July 2027, or on 18 January 2028, whichever is earlier. HHS states that an agreement that renews automatically, with no change in terms and no other action by the parties, is eligible for this treatment and stays compliant when it renews. Such a renewal therefore neither breaks the second condition in step 5 nor ends the treatment before 18 January 2028 (preamble only). The extra time covers only the contract; every other duty keeps its own date.
7. The final rule does not amend 164.504(e). On the advice of Legal Counsel, the privacy official (for a business associate, its Chief Compliance Officer) decides which agreements to review for their access terms, and records the decision in writing. For each agreement reviewed, record the result: who responds to the individual, and whether the agreed response times allow the amended limit in section 1 to be met. For an agreement that does not meet the conditions in step 5, complete any needed change by 19 July 2027. For one that does, complete it before the treatment in step 6 ends. These dates also bind an agreement that was not reviewed.
8. From 19 January 2027, the amended definition of business associate in 45 CFR 160.103 excludes a provider of telecommunications relay services when it enables communications through these services. HHS states that no business associate agreement is needed for this.

---

## 9. Requests for restriction and for confidential communications

These steps apply to a covered entity.

1. Let an individual ask the organization to restrict the use or disclosure of the individual's PHI for treatment, payment, or health care operations, and the disclosures to family and others that 45 CFR 164.510(b) permits. The organization need not agree, except in the case in step 2 (45 CFR 164.522(a)(1)(i) and (ii)).
2. Agree to a request not to disclose PHI to a health plan if both of these conditions are met (45 CFR 164.522(a)(1)(vi)):
   - the disclosure would be for payment or health care operations, and is not otherwise required by law; and
   - the PHI concerns only an item or service that the individual, or someone other than the health plan on the individual's behalf, has paid the organization for in full.
3. Keep to a restriction once it is agreed. The exception for emergency treatment is in 45 CFR 164.522(a)(1)(iii) and (iv), and the uses and disclosures that a restriction does not prevent are in 45 CFR 164.522(a)(1)(v). End a restriction only as 45 CFR 164.522(a)(2) allows; the organization cannot end one under step 2 by merely informing the individual. Document each restriction (45 CFR 164.522(a)(3)) and retain the record under section 6.
4. A health care provider meets an individual's reasonable requests to receive communications of PHI by other means or at another location, and does not require the reason as a condition. A health plan meets such requests where the individual clearly states that disclosure of all or part of the PHI could endanger the individual, and it may require this statement in the request (45 CFR 164.522(b)). The organization may require the request in writing, and may make the arrangement depend on another address or method of contact and, when appropriate, on information about how payment will be handled.

---

## 10. Administrative duties

The final rule of 19 November 2026 does not change 45 CFR 164.530. Its duties bind a covered entity. A business associate that carries out one of them for a covered entity follows it too (45 CFR 164.504(e)(2)(ii)(H)); the table names what else binds a business associate. "None" means that no library page carries the duty, so the organization writes its own text.

| Duty (paragraph of 45 CFR 164.530) | Who is bound | Library page |
| --- | --- | --- |
| Name and document a contact person or office that receives privacy complaints and explains the notice ((a)(1)(ii) and (2)) | Covered entity | None |
| Train all workforce members on the PHI and breach policies, as their work requires: new members within a reasonable period after they join, and members whose work a material change affects within a reasonable period after it takes effect. Document the training ((b)) | Covered entity | None |
| Have administrative, technical, and physical safeguards for PHI in any form, and limit incidental uses and disclosures ((c)) | Covered entity. Business associate: through its agreement (164.504(e)(2)(ii)(B)) and, for ePHI, the Security Rule | [Data Classification and Handling Standard](../../security/standard-data-classification-and-handling.md), sections 4 to 9, for digital and paper records; spoken PHI and incidental disclosures: none |
| Give individuals a way to complain about the privacy and breach policies, or about compliance with them or with the rules. Document each complaint and its outcome, if any ((d)) | Covered entity | None |
| Apply appropriate sanctions to workforce members who break the privacy policies or the rules, and document them. This does not cover disclosures under 164.502(j) or acts that (g)(2) protects ((e)) | Covered entity. Business associate: for its security policies (164.308(a)(1)(ii)(C)) | [Security Disciplinary Process Procedure](../../security/procedure-security-disciplinary-process.md), where a security policy is also broken; otherwise none |
| Mitigate, as far as practicable, each known harmful effect of a use or disclosure of PHI, by the organization or its business associate, that breaks the policies or the Privacy Rule ((f)) | Covered entity. Business associate: for security incidents (164.308(a)(6)(ii)) | [Data Protection and Privacy Breach Response Procedure](../../privacy/procedure-data-protection-and-privacy-breach-response.md), section 5, for containment; other harm to the individual: none |
| Do not intimidate or retaliate against an individual who exercises a right or takes part in a process under the Privacy Rule or the Breach Notification Rule, such as a complaint, or against any person who complains to HHS, who testifies, assists, or takes part in an investigation, compliance review, proceeding, or hearing under 45 CFR Part 160, or who opposes a practice in the good faith belief that it is unlawful, if the manner is reasonable and involves no disclosure of PHI that violates the Privacy Rule ((g); 160.316) | Covered entity. Business associate: 160.316, which covers all but the first case | [Whistleblower and Incident Reporting Procedure](../../governance/procedure-whistleblower-and-incident-reporting.md), section 2, for good-faith reports by the workforce; patients: none. A complaint to HHS is protected without a test of good faith |
| Do not make treatment, payment, enrolment in a health plan, or eligibility for benefits depend on giving up the right to complain to HHS or another right under the Privacy Rule or the Breach Notification Rule ((h)) | Covered entity | None |

1. A workforce member who receives a privacy complaint, in any form, promptly passes it to the contact person or office, which documents it. The individual may also complain to HHS.
2. For paragraph (i), the organization writes its own policies; Privacy Rule changes in 2027, step 2, covers changes to them. For paragraph (j), see section 6.
3. Paragraphs (a) to (f) and (i) do not bind a group health plan that provides benefits solely through an insurance contract with a health insurance issuer or HMO, and creates or receives no PHI except summary health information and information on participation or enrolment. Paragraphs (g) and (h) still bind it; (j) does so only for plan documents amended under 45 CFR 164.504(f) (45 CFR 164.530(k)).

---

## Framework alignment

| Operational area | 45 CFR Part 164 | ISO/IEC 27001:2022 | NIST SP 800-66r2 |
| --- | --- | --- | --- |
| Individual rights (access, fee schedule, amendment, accounting) | 164.524, 164.525 (from 2027), 164.526, 164.528 | A.5.34 | - |
| Notice and minimum necessary | 164.520, 164.502, 164.514 | A.5.34 | - |
| Documentation and retention | 164.316(b)(2), 164.530(j) | A.5.33 | SP 800-66r2 |
| Breach determination and notification | 164.402, 164.404, 164.406, 164.408, 164.410, 164.412, 164.414 | A.5.26 | - |
| Business associate agreements | 164.502(e), 164.504(e), 164.314(a), 164.532(e) | A.5.20 | SP 800-66r2 |

NIST SP 800-66r2 (Implementing the HIPAA Security Rule) is the HHS-referenced implementation guide for the Security Rule safeguards this procedure depends on; consult it for risk-analysis and safeguard-implementation detail. It is scoped to the Security Rule and does not directly address the Privacy, Breach Notification or Enforcement Rules, so the Privacy Rule rows for individual rights and for notice and minimum necessary, and the breach determination and notification row, carry no SP 800-66r2 mapping (-). The breach row rests on the Breach Notification Rule itself, 45 CFR Part 164 Subpart D (sections 164.400 to 164.414).

---

**End of Document**
