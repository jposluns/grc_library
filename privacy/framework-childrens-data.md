# Children's Data Framework

**Document Title:** Children's Data Framework\
**Document Type:** Framework\
**Version:** 2.2.3\
**Date:** 2027-01-01\
**Owner:** Data Protection Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/policy-privacy-and-data-governance.md`](policy-privacy-and-data-governance.md), [`privacy/framework-consent-management.md`](framework-consent-management.md), [`privacy/template-privacy-notice.md`](template-privacy-notice.md), [`privacy/register-automated-decision-making.md`](register-automated-decision-making.md), [`privacy/annex-privacy-jurisdiction-index.md`](annex-privacy-jurisdiction-index.md), [`ai/framework-ai-governance-and-risk.md`](../ai/framework-ai-governance-and-risk.md), [`security/standard-data-classification-and-handling.md`](../security/standard-data-classification-and-handling.md)\
**Classification:** Public\
**Category:** Privacy\
**Review Frequency:** Annual and upon material regulatory, jurisdictional, or product change\
**Repository Path:** [`privacy/framework-childrens-data.md`](framework-childrens-data.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This framework defines the safeguards that apply when the organization processes personal data of children. It addresses age assurance, parental or guardian consent, special-category treatment of children's data, design defaults, profiling and ADM restrictions, and the special obligations under COPPA, GDPR-K, UK Children's Code (Age Appropriate Design Code), Quebec under-14 rules, AB 1394 and similar US state laws, and equivalents.

---

## Scope

This framework applies wherever the organization knowingly processes personal data of children, where there is reason to believe the user base includes children, or where a product is directed to children. It applies across all channels and product surfaces.

In this framework, a child is anybody under 18, unless local law says otherwise. The ages for consent are a separate matter and stay as they are: adopting organizations take the threshold for each jurisdiction from the table below, and from the page of that jurisdiction, which the [Privacy Jurisdiction Index](annex-privacy-jurisdiction-index.md) links.

---

## Per-jurisdiction age thresholds (illustrative)

| Jurisdiction | Threshold for parental consent | Notes |
| --- | --- | --- |
| EU member states | Under 13 to under 16, depending on the Member State (GDPR Article 8) | Applies where consent is the lawful basis for an information society service offered directly to a child. The national law decides whether its age follows the main establishment of the controller or the residence of the child, so a cross-border service checks the law of each Member State in which it offers the service (EDPB Guidelines 05/2020, paragraph 131). See [`privacy/jurisdictions/annex-privacy-european-union.md`](jurisdictions/annex-privacy-european-union.md) "GDPR Article 8 child-consent age thresholds per Member State" for the per-state table covering all 27 EU Member States plus the three EEA countries (Iceland, Liechtenstein, Norway). |
| United Kingdom | 13 (UK GDPR Article 8) | Age Appropriate Design Code applies to a broader age range up to 17 |
| United States: COPPA | Under 13 | Verifiable parental consent required |
| United States: California (CCPA) | Specific opt-in for sale or sharing for under 16; under 13 requires parental opt-in | California-specific: Cal. Civ. Code s. 1798.120(c) and 11 CCR ss. 7070 to 7072; for the duties, see item 7 under "Parental or guardian consent". AB 1394 is a separate law on social media platforms (see "Framework alignment") |
| Canada (federal): PIPEDA | No fixed numeric age but heightened obligations where the data subject is a child | Office of the Privacy Commissioner guidance applies |
| Canada (Quebec): Law 25 | Under 14: parental or tutor consent (s. 14); information may not be collected from the minor without that consent unless clearly for the minor's benefit (s. 4.1) | Quebec-specific |
| Brazil: LGPD | No numeric age in the LGPD; children's data needs specific, prominent consent from at least one parent or the legal guardian (Art 14 §1), except in the limited Art 14 §3 cases (collection necessary to contact a parent or the legal guardian, used once and not stored, or for the child's protection), and data so collected is never passed to a third party without §1 consent; §1 names children, not adolescents | Best-interest principle for children and adolescents (Art 14). The ANPD reads the law more widely than the words of Art 14 §1: any legal basis of Art 7 or Art 11 is open where the best interest is observed and prevails in the specific case (Enunciado CD/ANPD No. 1/2023). This is the ANPD's reading of the law. It does not relax the library's own stricter rule, which asks for verifiable parental consent (see "Children's data protection" in the [Privacy Impact and Cross-Border Transfer Procedure](procedure-privacy-impact-and-cross-border-transfer.md)) |
| China: PIPL | Under 14 | Parental or guardian consent required |
| India: Digital Personal Data Protection Act 2023 | Under 18 (section 2(f)) | Verifiable consent of the parent or lawful guardian required (section 9(1)), subject to section 9(4) and (5). Section 9 takes effect eighteen months after 13 November 2025. See [`privacy/jurisdictions/annex-privacy-india.md`](jurisdictions/annex-privacy-india.md). |
| Japan: APPI | No fixed statutory numeric age; guardian involvement for minors is common practice, but specific PPC guidance on it is not held in the reference base <!-- ref-absence: PPC guidance on children --> | Adopters confirm the current PPC position |
| South Korea: PIPA | Under 14 | Parental consent required |

Adopting organizations validate these against the page of each jurisdiction, which the [Privacy Jurisdiction Index](annex-privacy-jurisdiction-index.md) links, and applicable legal advice at the time of processing.

---

## Special-category treatment

Children's data is treated with elevated protection across the organization:

1. The default privacy posture is the most protective default available, irrespective of jurisdictional minimum.
2. The data classification is Confidential at least, the level in which the [Data Classification and Handling Standard](../security/standard-data-classification-and-handling.md) places sensitive personal data, and Restricted where the risk assessment asks for it.
3. Access is restricted to roles with a documented operational need; access reviews occur quarterly rather than annually.
4. Logging on access to children's data records is enhanced and retained for a longer period.
5. Retention is the minimum required for the operational purpose; default retention is shorter than equivalent adult data.

---

## Age assurance

Age assurance is the set of measures used to determine whether a subject is a child. Where the organization knows or has reason to believe the user is a child, the children's data framework applies.

| Approach | Description | Use case |
| --- | --- | --- |
| Self-declared age | Subject states their date of birth. The question is neutral: no age is filled in beforehand, and nothing hints at the age that opens the service | Acceptable for services not specifically directed to children and not likely to attract significant child usage. Not enough on its own for a conversational AI service in Colorado (see below the table) |
| Self-declared with confirmation | Subject re-confirms or is asked again at intervals | Adds friction to age misrepresentation |
| Age estimation | Biometric or other document-free estimation. Behaviour is used only under "Estimation from behaviour" below the table. Biometric estimation is used only where applicable law allows the collection. | Where self-declared is insufficient and an explicit identity check would be disproportionate |
| Hard age verification | Document or strong-identity check | Where required by law (gambling, alcohol, certain financial services) |

**Estimation from behaviour.** The rules differ from place to place: what one place allows, another may not. A law that orders an operator to estimate age does not by itself allow the use of behaviour. For the age of every user, whether or not the user turns out to be a child:

1. The organization uses the other methods in the table first, as far as applicable law allows them. It uses behaviour only to find the age, also when it checks an earlier estimate again. It collects, uses, and shares nothing beyond what that needs, and learns nothing else from these data. It deletes them once the age is settled. Nothing of them is kept but the estimated age, with one exception: a legal hold. Data under a legal hold are kept until Legal Counsel releases the hold in writing, and are used for nothing else.
2. Whether it may use behaviour depends on where it operates:
   - **Case A, only in Colorado:** it may infer age there from behaviour, within the act and the rules described below. This needs no sign-off of its legal department for the method. The confirmation under "Local law" below comes first, and other reviews, such as a privacy impact assessment, stay.
   - **Case B, in Colorado and elsewhere:** it needs the written sign-off of its legal department (Legal Counsel) before it infers age from behaviour in Colorado, and then keeps to the act and the rules too. For its users elsewhere, Case C applies, and the sign-off does not replace it.
   - **Case C, everywhere else:** it uses behaviour only where Legal Counsel has confirmed in writing, for that case, that the applicable law expressly allows it.
3. If no lawful method is left, it does not offer the service in that jurisdiction.
4. In all places, Colorado included, it never ignores a signal that a user is a child, whether the signal is something the user says, a report by others, or behaviour, also while Legal Counsel has not decided. It then treats the user as a child until the age is settled by a method that items 1 to 3 allow. This item does not allow it to collect or analyze behaviour in order to find such signals.

**Local law.** A local law can be stricter than a wider one, and it can prevail over it. Legal Counsel therefore reviews the laws that apply and confirms in writing which of them governs, before anybody relies on this section to use behaviour.

**What "only in Colorado" means.** This is the library's own reading; the act and the rules contain no such test. An organization operates only in Colorado if both of these hold:

- **Users:** it offers the service only to people in Colorado, and it has no users elsewhere.
- **Establishment:** it is established only in Colorado, with no office, branch, or other place of business elsewhere.

An organization that has users or an establishment in Colorado, but does not meet both points or cannot show that it does, is in Case B. For example, an organization established in Ontario is in Case B even if all its users are in Colorado. The Colorado duty to estimate age concerns only conversational AI services and users who are Colorado residents (Rule 2.2 of the rules below). For any other service or user, Case C applies, also to an organization that operates only in Colorado.

**The act and the rules in Colorado.** HB 26-1263 (C.R.S. 6-1-1710(2)) orders an operator of a conversational AI service to estimate how old its account holders or users are, by methods that are commercially reasonable or generally accepted. The act names no method. If the estimate says that a user is a minor, the operator counts as knowing it, so the duties toward a known minor apply (see the [Colorado annex](../ai/jurisdictions/annex-ai-us-colorado.md)). The rules of the Attorney General (4 CCR 904-6) take effect on 14 January 2027 (see the [Canonical Citations Register](../governance/register-canonical-citations.md)) and do speak of methods:

- Age inference can be a generally accepted method, where it fits the purpose and meets the rule (Rule 10.2(D)). The rules do not define age inference.
- Whether a method is commercially reasonable depends, among other things, on whether it collects only the data needed to estimate the age, and does not share them or use them for anything else unless the law requires it. The data should be deleted after the minimum time that compliance requires (Rule 10.2(B)(1)(a)).
- Neither of these is enough as the only method: government-issued identification, which an operator must not make the only method (Rule 10.2(B)(1)(b)), and the age that the user declares, on which an operator must not rely alone (Rule 10.2(B)(7)).
- Whether a method is commercially reasonable also depends on whether the operator takes reasonable steps to look at an estimate again when reasonably reliable information, such as usage patterns, materially contradicts it (Rule 10.2(B)(4)).
- It counts against an operator if it ignores flags such as behavioural indicators, or fails to act on signals in what the user says, such as repeated mentions of a school grade, read in context. The Colorado Department of Law considers this when it examines whether the operator wilfully ignored clear and convincing information that a user is a minor (Rule 10.2(E)(3) and (5)).

Neither the act nor the rules say in so many words that age may be inferred from behaviour. That Case A allows it is the library's own decision in view of Rule 10.2(D), not a statement of the Colorado Department of Law. An organization in Case A or B keeps to the act and the rules also before the rules take effect. Other law still applies, federal law such as COPPA included (see also Rule 1.4).

**Chatbots and AI companions in other states.** New York, among other states, has acts on them that protect minors. Where its article 48 applies and no state rules on age assurance are in effect, the age that a user declares counts only if the user declares to be a minor (General Business Law, section 1804(1)(b)). See section 7.5 of the [AI Compliance Policy](../ai/policy-ai-compliance.md).

This section is the one exception to the ban on profiling under "Children's data protection" in [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](procedure-privacy-impact-and-cross-border-transfer.md). It covers only finding the age, as items 1 to 4 allow. For every other use of behaviour the ban stays, unless applicable law expressly authorizes the use.

Age assurance is risk-proportionate. The framework does not require document-based age verification in all cases; the standard is appropriate measures given the risk of the product to children.

---

## Parental or guardian consent

1. Where parental consent is the lawful basis (or the consent vehicle to meet GDPR Article 8), the consent capture and verification produces an evidentiary record stored against the child's account. A separate consent for disclosure to third parties has its own record.
2. The verification mechanism is risk-proportionate. Acceptable mechanisms include: parent's government-issued identifier verification, parent's payment-card holder verification, parent's video or photo identification, parent's confirmation via an authenticated parent account that the controller already holds. Where COPPA or the CCPA Regulations on sale or sharing apply, the mechanism also meets 16 CFR 312.5(b) or 11 CCR 7070(a)(2). The parent's identification and any images are then deleted promptly after the check, and the record under item 1 keeps the mechanism, the date and the result, not the identification or images. A payment card counts only in connection with a transaction that is notified to the account holder. Any other mechanism must be reasonably calculated to ensure that the person is the parent or guardian. Consent to sale or sharing is in addition to any consent that COPPA requires (11 CCR 7070(a)(1)).
3. The parent or guardian retains rights on behalf of the child: access, correction, restriction, deletion. Before it acts on such a request, the organization checks with a mechanism under item 2 that the person is a parent or guardian of that child (see 16 CFR 312.6(a)(3)(i) and 11 CCR 7070(c)). The child's own evolving capacity is recognized; the framework supports the child exercising rights directly where appropriate and lawful.
4. The parent or guardian can withdraw consent at any time, under the "Withdrawal" section of [`privacy/framework-consent-management.md`](framework-consent-management.md). On withdrawal, processing under that consent stops and dependent data is deleted, unless the applicable law expressly allows or requires it to be kept. The hold check in section 8 of [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md) comes before any deletion under this section.
5. Where COPPA applies, the organization also meets the operator duties of 16 CFR Part 312: direct notice to the parent before collection, and an online notice (312.4); new consent for a material change, and separate consent for disclosure to third parties unless it is integral to the service (312.5(a)), with the reason why it is integral written down before the disclosure (the library's own rule); parental review, refusal and deletion (312.6); no condition that a child disclose more data than is reasonably necessary to take part in an activity (312.7); a written information security programme, and written assurances from recipients (312.8); and a written retention policy with a timeframe for deletion, given in the online notice (312.10).
6. Where the PIPL applies to the data of a child under 14, which is sensitive personal information (Article 28), the organization gives the notices of Articles 17 and 30, obtains the consent of the parent or other guardian as a separate consent (Articles 29 and 31), and sets specialized handling rules (Article 31). Before the handling starts, it carries out a personal information protection impact assessment and records the handling. It keeps the assessment report and the record for at least three years (Articles 55 and 56).
7. Where the CCPA applies and the business has actual knowledge that a consumer is under 16 (wilful disregard of the age counts as actual knowledge), it sells or shares the consumer's data only after affirmative authorization, by the consumer from the age of 13 and by the parent or guardian before that age (Cal. Civ. Code s. 1798.120(c)). The parent's authorization is needed in addition to any parental consent that COPPA requires (11 CCR s. 7070(a)(1)). The business documents and follows a reasonable process for this, which for a child under 13 checks that the person is the parent or guardian; it tells the person who authorizes of the right to opt out and how to use it, and describes the process in its privacy policy (11 CCR ss. 7070(a) and (b), 7071, and 7072(a)). After a refusal, it waits at least 12 months, or until the consumer is 16, before it asks again (Cal. Civ. Code s. 1798.135(c)(5)). See the [United States annex](jurisdictions/annex-privacy-united-states.md).

---

## Design defaults (Age Appropriate Design Code style)

These defaults apply by design wherever the product or feature is likely to be accessed by children. They are protective starting points; the organization may relax one only where there is a clear best-interest justification and no applicable law requires it. The default on behavioural advertising is relaxed only under item 1 of [Profiling and automated decision-making](#profiling-and-automated-decision-making).

| Design default | Default state |
| --- | --- |
| High-privacy default | All privacy settings start at the most protective configuration |
| No detrimental use of data | No use of children's data in ways shown or likely to be detrimental to their wellbeing |
| No behavioural advertising | No profiling-based advertising directed at children |
| Geolocation | Off by default; if on, a clear obvious indicator is displayed each time |
| Connected toys and devices | Equivalent protections; data collection minimized; deactivation control accessible |
| Nudge techniques | Not used to encourage children to weaken their privacy settings or to share more data |
| Default sharing | Off by default; opt-in only |
| Taking part | A child can take part in a game, a prize, or another activity without giving more data than the activity strictly needs |
| Reporting and complaint route | Visible, child-friendly, and effective |
| Detrimental algorithmic content amplification | Off by default in algorithmic feeds where children are present |

---

## Profiling and automated decision-making

1. Profiling of children for marketing or advertising purposes is prohibited unless applicable law expressly authorizes it (see "Children's data protection" in [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](procedure-privacy-impact-and-cross-border-transfer.md)), an explicit lawful basis exists, and a best-interest analysis justifies it. This exception never applies where a law bans the practice. Article 28(2) of Regulation (EU) 2022/2065 (Digital Services Act) bans advertisements based on profiling on online platforms where the provider is aware with reasonable certainty that the user is a minor; the Regulation does not define "minor", and this framework reads it as anyone under 18. Section 9(3) of India's Digital Personal Data Protection Act 2023 bans tracking, behavioural monitoring and targeted advertising directed at children under 18, subject to section 9(4) and (5) (for its start date see the India row under "Per-jurisdiction age thresholds (illustrative)").
2. Automated decision-making with legal or similarly significant effect on a child requires Data Protection Officer review beyond the standard ADM register entry. Where lawful, additional human-review safeguards apply.
3. AI systems used in services likely to be accessed by children undergo an enhanced AI System Impact Assessment that explicitly considers child wellbeing.

---

## Operating expectations

1. Each product or feature likely to be accessed by children is assessed against the framework before launch.
2. The product team identifies the applicable jurisdictional thresholds and consent mechanisms in advance.
3. Marketing and growth experiments involving children require Data Protection Officer review; A/B tests on consent or privacy controls in the child-accessible surface require enhanced documentation.
4. Incident response procedures for children's data classify breaches at one severity level higher than equivalent adult data by default.
5. Annual review of children's data processing activities is conducted by the Data Protection Officer with input from a designated child-safety reviewer where the product is materially directed to children.

---

## Metrics

| Metric | Definition | Target |
| --- | --- | --- |
| Children's data product coverage | Percentage of products likely to be accessed by children that have a current framework assessment | 100% |
| Parental consent verification adherence | Percentage of records requiring parental consent that have a valid verification record | 100% |
| Design defaults adherence | Percentage of child-accessible products meeting all design defaults at launch | At least 95% |
| Child-impact AI impact assessment currency | Percentage of AI systems used in child-accessible products with an in-date AISIA explicitly considering child wellbeing | 100% |

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| GDPR | Article 8, Recital 38 | Child consent and protection |
| UK GDPR | Article 8 | Equivalent provisions |
| UK ICO Age Appropriate Design Code | 15 standards | Design defaults and best interests |
| COPPA | 16 CFR 312 | Children under 13 in the US |
| California AB 2273 (Age-Appropriate Design Code Act, 2022) | Multiple sections | Design-defaults and best-interests obligations for online services likely accessed by minors. Note: AB 2273 has been partially enjoined by the Ninth Circuit in 2024; adopters should monitor injunction status. |
| California AB 1394 (Social Media Platform Duty to Children, 2023) | Its place in the code is not verified: the text is not held in the reference base <!-- ref-absence: California AB 1394 --> | Distinct from AB 2273; addresses social-media-platform duties regarding child sexual abuse material (CSAM) and known minor users |
| CCPA / CPRA minor provisions | CCPA Regs 11 CCR ss. 7070-7072 | Opt-in/opt-out mechanics for the sale or sharing of minors' personal information: affirmative opt-in for consumers at least 13 and under 16 (s. 7071), parental consent for consumers under 13 (s. 7070), and the notices to consumers under 16 (s. 7072) |
| LGPD | Article 14 | Child consent and best interest |
| PIPL | Article 31 | Children under 14 |
| EU AI Act | Article 5(1)(b) | Prohibition on exploiting age-related vulnerabilities where an AI system's objective or effect is to materially distort a child's behaviour so as to cause or be reasonably likely to cause significant harm |
| UN Convention on the Rights of the Child General Comment 25 | Children's rights in the digital environment | Best-interest principle |

---

## Limitations

This framework is a CC BY-SA 4.0 baseline. Adopting organizations must populate jurisdictional thresholds from the applicable jurisdiction annexes, validate consent verification mechanisms with legal counsel, design product flows in collaboration with child-safety specialists where the product is materially directed to children, and conduct independent reviews of automated systems that may affect children. The framework is not legal advice and does not establish certification.

---

**End of Document**
