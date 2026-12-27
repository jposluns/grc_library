# South Korea AI Regulatory Requirements

**Document Title:** South Korea AI Regulatory Requirements\
**Document Type:** Annex\
**Version:** 0.1.0\
**Date:** 2026-12-27\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md), [`ai/procedure-ai-system-impact-assessment.md`](../procedure-ai-system-impact-assessment.md), [`ai/standard-ai-human-oversight.md`](../standard-ai-human-oversight.md), [`privacy/jurisdictions/annex-privacy-south-korea.md`](../../privacy/jurisdictions/annex-privacy-south-korea.md), [`governance/register-canonical-citations.md`](../../governance/register-canonical-citations.md), [`governance/register-data-retention-schedule.md`](../../governance/register-data-retention-schedule.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material change to the AI Basic Act, its Enforcement Decree, or Ministry of Science and ICT implementing guidelines\
**Repository Path:** [`ai/jurisdictions/annex-ai-south-korea.md`](annex-ai-south-korea.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex summarizes South Korea's AI Basic Act for an adopter: who is bound, what to do, by when, what the authority can do, and what is open. For the rest, see the article named. It is not legal advice, and the Korean text controls.

All renderings of the law on this page are the library's own short translations from the Korean text on [law.go.kr](https://www.law.go.kr/), fetched on 27 December 2026. They are not official: any binding use requires verification against the official Korean text, and the adopter confirms current decree values upstream before committing to a compliance milestone.

## Applicable law and regulatory authority

- **The Act:** the Framework Act on the Development of Artificial Intelligence and Establishment of Trust ("AI Basic Act"), Law No. 20676 of 21 January 2025, last amended by Law No. 21311 of 20 January 2026. "Article" alone means an article of the Act.
- **The Decree:** its Enforcement Decree, Presidential Decree No. 36053 of 21 January 2026, last amended by No. 36580 of 18 August 2026.
- **The authority:** the Minister of Science and ICT ("the Minister") investigates, orders, and fines (Articles 40 and 43). The National AI Strategy Committee, chaired by the President, can add measures for high-impact AI (Article 34(1)6).
- **Other Korean law:** where another law has a special rule on AI, that rule goes first (Article 5(1)). The Act does not say that it replaces data protection, medical, or financial law. For personal data, see the [South Korea privacy annex](../../privacy/jurisdictions/annex-privacy-south-korea.md).

## Dates

| In force since | What |
| --- | --- |
| 22 January 2026 | The Act, the Decree, and Law No. 21311, except for the parts below |
| 24 January 2026 | Digital medical devices as a high-impact area (Article 2(4)) |
| 21 July 2026 | The other parts of Law No. 21311, among them priority in public buying for the AI products and services that the Decree sets (Article 16(3)) and vulnerable groups in the impact assessment (Article 35(1)), with the matching changes to the Decree |
| 20 August 2026 | The Decree as last amended; this change only corrected a cross-reference |

The Act and the Decree give no grace period for fines, and no exception for AI that was already on the market. If the ministry announces that it holds back fines for a time, no duty falls away.

## Who is bound

- **Operator** (Article 2(7)): a company, organization, person, or public body in the AI business. A **developer** develops AI and provides it. An **AI-using operator** uses a developer's AI to provide an AI product or service. An AI product is any product that uses AI or AI technology, and an AI service is a service related to one (Article 2(6)). Each duty below binds both, unless it names one of them.
- **User** (Article 2(8)): whoever receives an AI product or service. A company that only uses a bought chatbot for its own office work is a user, and the operator duties do not fall on it for that use. It is an operator as soon as it provides an AI product or service, such as a chatbot for its customers.
- **Affected person** (Article 2(9)): a person whose life, physical safety, or basic rights an AI product or service seriously affects. This can be someone who is not a user, such as a job applicant.
- **Foreign companies:** the Act covers acts abroad that affect the Korean market or users in Korea (Article 4(1)). A foreign operator has all operator duties, whether or not it needs a domestic representative.
- **Exclusion:** only AI developed and used solely for the defence or security tasks that the Decree lists and that the competent minister or agency head designates (Article 4(2); Decree Article 2).

It is not settled when a company or public body that uses AI on its own customers, applicants, patients, or citizens, without providing the AI to them, is an operator. The text does not free such a company or body: see [What is open](#what-is-open).

## High-impact AI

AI is high-impact when it may seriously affect life, physical safety, or basic rights, or put them at risk, and is used in one of these areas (Article 2(4)):

- supply of energy, and production of drinking water;
- set-up and running of the system for providing and using health care;
- development and use of medical devices and digital medical devices;
- safe management and running of nuclear material and facilities;
- analysis and use of biometric data for criminal investigation or arrest;
- judgments or evaluations with a major effect on a person's rights and duties, such as hiring or loan screening;
- main operation of means of transport, transport facilities, and transport systems;
- decisions of public bodies that affect people, such as eligibility checks or charges for public services;
- evaluation of pupils in early childhood, primary, and secondary education.

The Decree can add areas that seriously affect the protection of life, physical safety, or basic rights. It names none so far.

## Duties of operators

**Generative AI** is an AI system that makes text, sound, images, video, or other output by imitating the structure and features of its input data (Article 2(5)).

| Duty | Who and when | What the Decree adds | Source |
| --- | --- | --- | --- |
| **Check** whether the AI is high-impact | Every operator that provides AI, or a product or service that uses it; beforehand | The operator may ask the Minister to confirm. Reply within 30 days, extendable once by up to 30. Objection within 10 days of the reply; new reply within 30 days | Article 33(1); Decree Article 25 |
| **Tell users** that the product or service runs on high-impact or generative AI | Operator that will provide such a product or service; beforehand | In the product, contract, manual, or terms; on the user's screen or device; by an easily noticed posting where it is provided; or in another way the Minister accepts | Article 31(1); Decree Article 23(1) |
| **Label the output** as made by generative AI | Operator that provides generative AI, or a product or service that uses it; whenever it provides it | A label that people can perceive, or a machine-readable one. With a machine-readable label, also say so at least once by text, voice, or similar | Article 31(2); Decree Article 23(2) |
| **Tell or label** that lifelike artificial sound, images, video, or similar were made by AI | Operator that provides such output, made with any AI system; whenever it provides it | Users must clearly recognize it: easy to check by eye, ear, or software, and suited to the age and the physical and social situation of the main users | Article 31(3); Decree Article 23(3) |
| **Keep very large systems safe:** find, assess, and reduce risks over the whole life cycle; run a system that monitors and handles safety incidents; send the results to the Minister | Operators, for an AI system that meets all three tests in the next column. The Act does not limit this to the developer, and sets no date | At least 10^26 floating-point operations of training in total; most advanced AI technology; and a risk of broad and serious effects on life, physical safety, or basic rights | Article 32(1) and (2); Decree Article 24 |
| **Take the high-impact measures** | Operator that provides high-impact AI, or a product or service that uses it; whenever it provides it | See [Measures for high-impact AI](#measures-for-high-impact-ai) | Article 34(1); Decree Article 27 |
| **Appoint a domestic representative** | Operator without an address or place of business in Korea that meets any one of four tests; no date is set | See [Domestic representative](#domestic-representative) | Article 36; Decree Article 29 |

**Exceptions from the three notice and label duties** (Article 31; Decree Article 23(4)). All or part of them may be left out only where:

- it is obvious that high-impact or generative AI is used, judged by the product name, the screen or the outside of the product, the wording on the output, and the like;
- the AI is used only for the operator's own internal work; or
- a notice of the Minister sets an exception.

**Art and film are not exempt.** For lifelike output that is, or is part of, an artistic or creative work, the notice or label stays due. It may be given in a way that does not disturb the showing or enjoyment of the work (Article 31(3)). Article 31(2) has no such rule.

### Measures for high-impact AI

The operator must (Article 34(1)):

1. set up and run a risk management plan;
2. set up and carry out a plan to explain, as far as technically possible, the result, the main criteria behind it, and an outline of the training data;
3. set up and run a plan to protect users;
4. have people manage and supervise the AI;
5. write and keep documents that show the measures taken;
6. take any further measure that the National AI Strategy Committee decides.

The Decree adds (Article 27):

- **Publish** on the premises, the website, or similar: the main content of plans 1 and 2, plan 3, and the name and contact details of the person who supervises the AI. Trade secrets may be left out.
- **Keep the evidence for five years**, on paper or in electronic form.
- **Bought AI:** an AI-using operator counts as having taken measures 1 to 3 as far as its supplier took them, unless it makes a major change of function, such as a marked change of the original purpose. Measures 4 to 6 stay with the AI-using operator. The Decree does not say that publishing and keeping evidence fall away.
- **Help from the developer:** an AI-using operator may ask the developer for the material it needs. The developer must make an effort to cooperate.
- **Other laws:** steps taken under another law can count, but only as Table 1 of the Decree says (Article 34(3); Decree Article 27(5)). See the next table.

An operator counts as having taken the measures in the last column only if it took the steps that Table 1 names for them. The measures not shown stay due. Other areas, such as hiring, have only the last two rows.

| Kind of AI | Law whose steps count | Measures covered |
| --- | --- | --- |
| Digital medical devices | Digital Medical Products Act | 1 to 5 |
| Autonomous ships | Act on autonomous ships | 1 to 5 |
| Self-driving cars | Act on self-driving cars | 1, 3, 4, 5 |
| Motor vehicles | Motor Vehicle Management Act (cybersecurity) | 1 |
| Nuclear material and facilities | Act on the supervision of nuclear power operators | 2, 4 |
| Loan screening | Credit Information Act for measure 2; Financial Consumer Protection Act for measure 3 | 2, 3 |
| Any AI | Framework Act on Intelligent Informatization, Article 60(1) | 1, 2, 4 |
| Any AI, only for the handling and protection of personal data | Personal Information Protection Act, the articles that Table 1 lists | The matching measures |

As a principle, affected persons should be able to get a clear and meaningful explanation of the main criteria and principles behind a result, as far as technically and reasonably possible (Article 3(2)).

### Domestic representative

An operator without an address or place of business in Korea must appoint a representative in writing, and report this to the Minister, if any one of these applies (Article 36(1); Decree Article 29):

- total revenue of 1 trillion won or more in the previous year;
- revenue from AI services of 10 billion won or more in the previous year;
- 1 million or more users in Korea a day of its AI products and services, on average over the last three months of the previous year;
- a past fine for not following an order of the Minister.

For a company, the revenue year is the previous business year. Foreign currency is converted at that year's average rate. The Decree speaks of users in Korea, but does not limit revenue to Korea.

The representative must have an address or place of business in Korea. It sends in the safety results, asks for confirmation of high-impact status, and supports the high-impact measures, which includes checking that the documents are current and correct. If it breaches the Act in these matters, the operator answers for it (Article 36(3)).

## Duties to make an effort, and optional steps

- **Verification or certification:** an operator must make an effort to obtain it before it provides high-impact AI (Article 30(3)).
- **Impact assessment:** an operator must make an effort to assess the effect on basic rights before it provides a product or service that uses high-impact AI (Article 35(1)). The Decree lists seven items to cover, and lets a third party do the work (Decree Article 28). The assessment must be done so that the characteristics of vulnerable groups, such as people with disabilities and people aged 65 or over (Decree Article 1-2 has the list), can be reflected, in view of the nature of the product or service.
- **Ethics committee:** optional. If an operator, a school or research institute whose people do AI research and development, or another AI technology body that the Decree names (none so far) sets one up, it must not be all of one sex, and must include a person able to judge social and ethical soundness and a person from outside (Article 28).
- **AI research institute:** optional. Founding one under Article 22-2 needs a permit from the Minister.

## Public bodies

Public bodies are the state, local governments, public institutions under Article 4 of the Act on the Management of Public Institutions, and the like (Article 2(4)). They must give priority consideration to:

- AI products and services that the Minister has confirmed, when they buy goods or services or commission work, unless AI does not suit the task (Article 16(3); Decree Article 15(4));
- products and services based on verified or certified AI, when they want to use high-impact AI (Article 30(4));
- products and services with an impact assessment, when they want to use high-impact AI (Article 35(2)).

This is a duty to consider first, not a duty to buy. Staff who handle the purchase or use of AI under Article 16(3) are not liable to their body for its loss, except for intent or gross negligence (Article 16(4)).

A public body that receives a recommendation or opinion of the National AI Strategy Committee on improving rules or practice must draw up a plan and report it to the committee within three months. It can ask for more time with reasons (Article 8(3); Decree Article 7).

When the Minister asks, central government agencies (ministries included), local governments, and public institutions (here as defined in Article 2(16) of the Framework Act on Intelligent Informatization) must also give material for the national AI plan (Article 6(4)), material and other cooperation for statistics and indicators (Article 38(2)), and cooperation for the shared training data system, such as linking their own systems and data with it and giving information and material (Decree Article 13(2)). They can refuse only for a special reason. The state's duties to make policy, such as Article 16(1), are not covered here.

Central government agencies and local governments must take the national AI plan into account when they make and carry out their main policies (Article 6(6)). When the National AI Strategy Committee asks, the central agencies that the Decree lists, Seoul, Sejong, the metropolitan cities, the provinces, and the special self-governing provinces must name an AI officer. For a central agency, this is a vice minister or an official of that rank; for a city or province, a vice mayor or vice governor. The chair of the council of these officers can add such officials, or deputy heads, of other central agencies (Article 10(4); Decree Articles 4(1) and 8(5)).

A public body that provides AI it has developed, or an AI product or service, is itself an operator (Article 2(7)). Whether one that uses AI to decide on people, without providing the AI to them, is an operator is not settled: see [What is open](#what-is-open).

## Enforcement

- **Investigation** (Article 40(1) and (2)): the Minister can demand material, and have officials investigate, enter offices and sites, and inspect records and objects. The trigger is a breach found or suspected, or a report or complaint, under Article 31(2) or (3), 32(1) or (2), or 34(1).
- **Order** (Article 40(3)): if the investigation shows a breach of the Act, the Minister can order the operator to stop or correct it.
- **Fine** (Article 43(1)): up to 30 million won for not giving the advance notice of Article 31(1), for not appointing a domestic representative, or for not following an order. Table 2 of the Decree (Decree Article 32) sets these amounts:

| Breach | First | Second | Third or later |
| --- | --- | --- | --- |
| No advance notice (Article 31(1)) | 5 million won | 10 million won | 15 million won |
| No domestic representative (Article 36(1)) | 20 million won | 20 million won | 20 million won |
| Order not followed (Article 40(3)) | 10 million won | 20 million won | 30 million won |

- **Second or later:** the operator was fined for the same breach in the two years before the new breach was found, and committed the new breach after that fine.
- **Less, by up to half:** for example for a small, venture, or micro business, a minor slip, or an effort to cure the breach. Not for anyone behind in paying a fine.
- **More, by up to half:** for example for serious harm, or a breach of six months or more. Never above 30 million won.

A breach of the label duties (Article 31(2) and (3)), the safety duties (Article 32), or the high-impact measures (Article 34(1)) is therefore fined only once an order is not followed. It is still a breach from the first day.

Staff of a body that does work entrusted to it under Article 39(2) count as public officials under Articles 127 and 129 to 132 of the Criminal Act (Article 41(2)).

The Act itself has one criminal penalty. A member of the National AI Strategy Committee who passes on secrets learned in that role, or uses them for another purpose, faces up to three years in prison or a criminal fine of up to 30 million won, unless a special rule in another law allows it (Articles 7(9) and 42). Members who are not public officials count as public officials under Articles 129 to 132 of the Criminal Act (Article 41(1)).

## What is open

**Left to a notice of the Minister.** The texts read do not contain these notices, and do not show whether one is in force:

- how to count training compute (Decree Article 24(2)), and how to carry out the safety duties and send in the results (Article 32(3));
- further exceptions from the notice and label duties (Decree Article 23(4)3);
- further points for deciding what is high-impact (Decree Article 25(2)5);
- details of the high-impact measures, which the Minister can recommend to operators (Article 34(2));
- details of the impact assessment (Decree Article 28(3));
- how AI products are confirmed for public buying (Decree Article 15(5)).

The Minister can also issue guidelines with criteria and examples of high-impact AI (Article 33(3)).

**Not settled by the text:**

- whether a bank that screens loans, an employer that screens applicants, a hospital that treats patients, or a public body that decides on benefits, each with bought AI, provides an AI product or service, or is only a user. Loan screening, hiring, the use of medical devices, and decisions of public bodies that affect people are on the high-impact list either way. Table 1 treats loan screening AI as something an operator develops or provides, and counts steps under credit and consumer finance law. That points to lenders, but does not settle when a lender is an operator. For medical devices it counts steps such as approval to make or import the device, and says nothing about a hospital that only uses one;
- whether a film maker, or a company that publishes images or text made with a bought AI tool, provides an AI product or service, or is only a user;
- when the five years for keeping evidence start.

Thresholds can change: the Minister reviews those for very large systems and for the domestic representative every three years, counted from 1 January 2026 (Decree Article 33).

## The library's own rules

The corpus operational substance this annex references is maintained in [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md) and the AI assessment procedures; on any divergence, those documents govern the operational procedure and this annex governs the per-regime framing. No rule of the library lifts a duty of the Act. The library's pages on these subjects are:

- classification before deployment, notice to users, and labels: [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md) sections 4, 9.1, and 9.2;
- impact assessment: [`ai/procedure-ai-system-impact-assessment.md`](../procedure-ai-system-impact-assessment.md);
- human oversight: [`ai/standard-ai-human-oversight.md`](../standard-ai-human-oversight.md);
- how long AI records are kept: [`governance/register-data-retention-schedule.md`](../../governance/register-data-retention-schedule.md).

## Framework alignment

A mapping aid only: the regimes do not impose the same duties.

| Requirement | South Korea AI Basic Act | NIST AI RMF 1.0 | ISO/IEC 42001:2023 |
| --- | --- | --- | --- |
| Advance notice of high-impact or generative AI | Article 31(1) | Govern | Annex A.8 |
| Labels on generative and lifelike output | Article 31(2), 31(3) | Govern, Map | Annex A.8 |
| Safety of very large systems | Article 32 | Map, Measure, Manage | Clause 6.1, Clause 8 |
| Check of high-impact status | Article 33 | Map | Clause 6.1 |
| Measures for high-impact AI | Article 34(1) | Govern, Manage | Clause 8, Annex A.5, Annex A.8 |
| Impact assessment (effort) | Article 35 | Map, Measure | Annex A.5 |
| Domestic representative | Article 36 | Govern | Clause 5.3 |
| Verification and certification (effort) | Article 30(3), 30(4) | Measure | Clause 9, Annex A.6 |
