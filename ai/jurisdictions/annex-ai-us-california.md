# California CCPA Automated Decision-Making Technology (ADMT) Regulatory Requirements

**Document Title:** California CCPA Automated Decision-Making Technology (ADMT) Regulatory Requirements\
**Document Type:** Annex\
**Version:** 0.1.4\
**Date:** 2027-01-01\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md), [`ai/jurisdictions/annex-ai-us-colorado.md`](annex-ai-us-colorado.md), [`ai/jurisdictions/annex-ai-us-new-york-city.md`](annex-ai-us-new-york-city.md), [`privacy/jurisdictions/annex-privacy-united-states.md`](../../privacy/jurisdictions/annex-privacy-united-states.md), [`governance/register-canonical-citations.md`](../../governance/register-canonical-citations.md), [`compliance/register-global-regulatory-applicability.md`](../../compliance/register-global-regulatory-applicability.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material change to the CCPA regulations on ADMT or risk assessments, to the State's rules on automated decisions in employment, or to their compliance dates\
**Repository Path:** [`ai/jurisdictions/annex-ai-us-california.md`](annex-ai-us-california.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex covers California's rules on Automated Decisionmaking Technology (ADMT) in the CCPA regulations of the California Privacy Protection Agency (the Agency). They bind a business that uses ADMT to make a significant decision concerning a consumer. The annex also covers the risk assessments that the same regulations require, and it sums up the State's separate rules on automated decisions in employment. It is the `ai/jurisdictions/` view, parallel to the Colorado and New York City AI annexes, and it adds a crosswalk to NIST AI RMF 1.0 and ISO/IEC 42001:2023. The [United States privacy annex](../../privacy/jurisdictions/annex-privacy-united-states.md) gives the privacy view in short and covers the cybersecurity audits.

This page is a summary. An article or section named here can hold further conditions, exceptions, and duties, so read it in full. Where this page says that a rule does not apply, other law can still apply.

## Applicable law and regulatory authority

The controlling instruments are the CCPA/CPRA statute (Cal. Civ. Code section 1798.100 et seq.) and the CCPA regulations (11 CCR Division 6 Chapter 1). In the regulations, Article 10 (sections 7150 to 7157) governs risk assessments and Article 11 (sections 7200 to 7222) governs ADMT. On this page, a section number from 7000 to 7304 is a section of the regulations, and a number that begins with 1798 is a section of the Civil Code. These are BINDING rules, not voluntary guidance: unlike the Singapore Model AI Governance Framework, they must be followed by every business in scope.

## Transition timeline

The present edition of the regulations is effective 29 October 2026. It added a conflict of interest code (section 7500); sections 7000 to 7304 did not change from the edition effective 1 January 2026. Some duties apply already, and others start later:

| Duty | Applies | Section |
| --- | --- | --- |
| Risk assessment for new processing on the list in section 7150(b), which includes the use of ADMT for a significant decision | **Already**, since 1 January 2026: before the processing starts | 7150, 7155(a)(1) |
| Risk assessment for processing on that list that began before 1 January 2026 and continues after that date | By 31 December 2027 | 7155(b) |
| Help with a customer's risk assessment from its service providers and contractors, and facts from a business that makes ADMT, trained with personal information, available to another business for a significant decision | **Already**, since 1 January 2026 | 7050(h)(2), 7153 |
| Pre-use notice, opt-out, and access for ADMT that makes a significant decision | **Already**, since 1 January 2027, also for ADMT that was in use before that day | 7200(b), 7220 to 7222 |
| Information to the Agency on the risk assessments of 2026 and 2027 | By 1 April 2028 | 7157(a) |
| First cybersecurity audit report, for a business that meets section 7120 | By 1 April 2028, 2029, or 2030, depending on revenue. With more than USD 100 million for 2026, the first audit covers the time from 1 January 2027 | 7121(a) |
| State rules on automated decisions in employment | **Already**, since 1 October 2025: see "Automated-decision systems in employment" below | 2 CCR 11008 to 11079 |

The date of 1 January 2027 put off Article 11 only. It did not put off the risk assessment. A business that began to use ADMT for a significant decision in 2026 had to finish the assessment before it began. If the assessment is missing, it is overdue.

Section 7011 on the privacy policy names no later date of its own. If a business uses ADMT for a significant decision, its policy must name the ADMT rights: since 1 January 2027, or from the start of the use if that is later. If you used such ADMT before that day, ask Legal Counsel whether the policy had to name them earlier.

The regulations can change. Confirm the text in force and the dates with the Agency before you rely on them.

## Scope: covered actors and covered decisions

- **Who is bound.** A business as Civil Code section 1798.140(d) defines it. In short, this is an entity run for profit that does business in California, that collects personal information of consumers or has it collected, and that decides, alone or with others, why and how it is processed. It must also meet at least one threshold: gross revenue of more than USD 25 million in the preceding calendar year, in the amount as adjusted (USD 28,488,750 from 1 January 2027, by the Agency's notice of 8 December 2026); buying, selling, or sharing the personal information of 100,000 or more consumers or households a year; or at least half of its yearly revenue from selling or sharing personal information. The Agency adjusts the revenue amount on 1 January of every odd-numbered year and posts it on its website by 15 January (section 1798.199.95(d)). The act tests the revenue "[a]s of January 1 of the calendar year" (section 1798.140(d)(1)(A)), but does not say expressly which amount counts for the revenue of 2026.
- **Below the thresholds.** A small company can still be bound: if it controls a business or is controlled by one, shares its branding, and receives consumers' personal information from it; if it is a joint venture or partnership of businesses that each hold at least 40 percent; or if it has certified to the Agency that it agrees to be bound (section 1798.140(d)(2) to (4)). Government entities and many non-profits are not businesses (section 7001(v)). Whoever is not a business can still have duties as a service provider or contractor (see below). The State's rules on employment have their own scope.
- **Who is protected.** A consumer is a natural person who is a California resident (section 1798.140(i)). This includes job applicants, employees, owners, directors, officers, medical staff, independent contractors, and people who act for another organization in its dealings with the business. The exemptions for them in section 1798.145(m) and (n) still stand in the text of the Code, but have been inoperative since 1 January 2023.
- **Exemptions.** Sections 1798.145 and 1798.146 take some information and activities out of the CCPA, each within its own limits. Examples are certain medical information, consumer reports under the federal Fair Credit Reporting Act, and information subject to the federal Gramm-Leach-Bliley Act. A bank or a clinic that is a business is therefore not exempt as a whole: its other information, for example on its job applicants, stays covered unless another exemption applies. An insurance company that is a business must comply for all personal information that is not subject to the Insurance Code and its regulations (section 7271); agents and insurance-support organizations count as insurance companies (section 7270(a)).
- **ADMT.** Technology that processes personal information and uses computation to replace human decisions, or to replace them substantially. It does the latter where the business uses its output to decide without human involvement. Human involvement needs a reviewer who knows how to interpret and use the output, who reviews and analyzes it with any other relevant information, and who has the authority to make or change the decision on that basis (section 7001(e)(1)). A person who only confirms the output does not meet this test. Profiling that replaces human decisions in this way is ADMT too. Ordinary tools such as spreadsheets, databases, and spellcheckers are not, as long as they do not replace human decisions (section 7001(e)(2) and (3)).
- **Significant decision.** A decision that results in the provision or denial of one of the following (section 7001(ddd)):
  - financial or lending services: credit or loans, transmitting or exchanging funds, deposit or checking accounts, check cashing, and instalment payment plans;
  - housing, also for temporary occupancy, but not where the decision rests solely on availability or vacancy, or on the successful receipt of the consumer's payment;
  - education: admission or acceptance into academic or vocational programs, credentials such as a degree or certificate, suspension, and expulsion;
  - employment or independent contracting: hiring, the assignment of work to employees, pay, bonuses and other benefits, promotion, demotion, suspension, and termination; or
  - healthcare services: services for the diagnosis, prevention, or treatment of disease or impairment, or for the assessment or care of a person's health.
- **Outside Article 11.** Advertising to a consumer is not a significant decision (section 7001(ddd)(6)). Where the technology is not ADMT, or makes no significant decision, Article 11 does not apply, but a risk assessment can still be due (section 7150(b)).

## Risk assessments

Article 10 applies already. It covers ADMT and other processing. The business must do and document the assessment before the processing starts. For processing that began before 1 January 2026 and continues after that date, it must do so by 31 December 2027 (section 7155(a)(1) and (b)).

- **When one is due (section 7150(b)).** A business must assess each of these activities:
  1. selling or sharing personal information;
  2. processing sensitive personal information. This does not cover a business that processes that of its employees or independent contractors solely and specifically to administer pay or employment benefits, to determine and store work authorization, or for the accommodation or wage reporting that the law requires. Hiring and performance are not on that list;
  3. using ADMT for a significant decision concerning a consumer;
  4. using automated processing to infer traits such as ability, performance at work, health, reliability, behaviour, or location from the systematic observation of a person who acts as an applicant for an educational program, job applicant, student, employee, or independent contractor for the business. This holds even if a human makes the decision;
  5. using automated processing to infer traits such as health, interests, or behaviour from a person's presence in a sensitive location, such as a clinic, a school, or a place of worship. Using the information solely to deliver goods or give transport there does not count; and
  6. processing personal information that the business intends to use to train ADMT for a significant decision, or to train facial recognition, emotion recognition, or other technology that verifies identity or identifies or profiles people by their body. "Intends" also covers permitting others to use it so, and advertising such a use.
- **Sensitive personal information** includes, among others, precise location, racial or ethnic origin, immigration status, union membership, health, and the information of consumers whom the business knows to be under 16; wilful disregard of the age counts as knowledge (section 7001(bbb)).
- **Who takes part (section 7151).** Employees whose job duties include taking part in the processing must be included. External parties may be.
- **What it weighs (section 7152(a)).** Whether the risks to consumers' privacy outweigh the benefits to the consumer, the business, other stakeholders, and the public. It must identify the benefits, and the negative impacts with their sources and causes. Generic terms are not enough for the purpose or the benefits.
- **What the report documents (section 7152(a)).** The specific purpose; the categories of information, with the minimum that the purpose needs; how it is collected, used, disclosed, and kept, and its sources; how long each category is kept, or how that is decided; how and why the business interacts with the consumers, and roughly how many there are; what they are told and how; which service providers, contractors, or third parties receive the information and why; the safeguards; whether the processing will start; who gave information for the report; and who reviewed or approved it, and when. Legal counsel who gave legal advice need not be named. For ADMT that makes a significant decision, the report also needs its logic, with assumptions and limits, its output, and how the output is used (subsection (a)(3)(G)).
- **Approval.** A person with authority to take part in the decision whether the processing starts must review and approve the assessment (section 7152(a)(9)).
- **Goal.** To restrict or prohibit processing whose risks to privacy outweigh its benefits (section 7154).
- **One assessment for several uses.** One assessment can cover similar activities with similar risks. An assessment made for another purpose can serve if it holds all that section 7152 asks for, or if the business adds what is missing (section 7156).
- **Review and update (section 7155(a)).** Review at least every three years, and update as necessary. After a material change, update as soon as feasible, at the latest within 45 calendar days of the change. A change is material if it creates new negative impacts, makes known ones greater or likelier, or weakens the safeguards.
- **Keeping (section 7155(c)).** Keep the original and every updated version as long as the processing continues, or for five years after the assessment is complete, whichever is later.
- **Information to the Agency (section 7157).** The business sends the information listed in section 7157(b) through the Agency's website. It includes a contact, the period, the number of assessments in total and for each activity, the categories of information, and an attestation under penalty of perjury. The person who sends it must be a member of executive management who is directly responsible for risk-assessment compliance, knows the assessments well enough, and has the authority to do so. It is due by **1 April 2028** for assessments of 2026 and 2027, and by 1 April of the following year for each later year with an assessment.
- **Reports on request.** If the Agency or the Attorney General asks for the reports themselves, the business must submit them within 30 calendar days (section 7157(e)).
- **Suppliers of ADMT.** A business that makes ADMT, trained with personal information, available to another business for a significant decision must give it all the facts available to it that the other business needs for its own assessment (section 7153).

## Core obligations

The pre-use notice, the opt-out, and access have been due **since 1 January 2027** from a business that uses ADMT for a significant decision, at any time that it does so (section 7200(b)). A business that uses such ADMT must have the notice, the opt-out or a valid exception, and the way to ask for access in place. The rules on records, training, and very large businesses at the end of this section cover all CCPA requests and applied before that day too.

### Pre-use notice (section 7220)

- **Form.** The notice must be prominent and come in the way in which the business mainly deals with the consumer. It must be easy to read and understand, reasonably accessible to people with disabilities, and available in the languages that the business ordinarily uses with consumers in California (section 7003(a) and (b)). It may be part of the Notice at Collection if that notice meets all these conditions.
- **Time.** At or before the collection of the personal information that the ADMT will process. For information collected earlier for a different purpose, before it is processed for this one.
- **Content, in plain language (section 7220(c)):**
  - the specific purpose, not in generic terms;
  - the right to opt out and how to use it. Where the business relies on the appeal to a human (see below), the notice says instead how to appeal; where it relies on another exception, it names that exception;
  - the right to access ADMT and how to ask for it;
  - that the business may not retaliate against consumers who use their CCPA rights;
  - how the ADMT works, with the categories of personal information that affect the output, the type of output, and how the output is used for the decision; and
  - how the decision is made for a person who opts out, unless an exception applies.
- **What it may leave out.** Only from the last two points: trade secrets, and information that would compromise the business's ability to prevent, detect, and investigate security incidents that compromise stored or transmitted personal information, to resist malicious, deceptive, fraudulent, or illegal acts against itself or consumers or prosecute those responsible, or to protect the physical safety of people (section 7220(d)).
- **One notice for several uses** is possible if it holds the information for each use (section 7220(e)).

### Opt-out (section 7221)

A business must let consumers opt out of the use of ADMT for a significant decision about them. It need not do so in three cases, each only where all conditions in section 7221(b) are met:

1. **Appeal to a human, for any significant decision.** The consumer can appeal to a human reviewer who has the authority to overturn the decision, knows how to interpret and use the output, analyzes it with the other relevant information, and considers what the consumer submits. The business must describe clearly how to appeal, let the consumer submit information, make the appeal easy, with as few steps as possible, follow sections 7003(a) and (b) and 7004, verify the consumer under Article 5, and keep the times of section 7021 (see "Times for access and appeal" below).
2. **Admission, acceptance, or hiring.** The business uses the ADMT solely to assess the person's ability to perform at work or in the educational program.
3. **Assignment of work, or pay and other benefits.** The business uses the ADMT solely for that.

In cases 2 and 3, the ADMT must also work for the purpose and must not unlawfully discriminate on the basis of protected characteristics. Neither case covers promotion, demotion, suspension, or termination at work, credentials, suspension, or expulsion in education, or decisions on financial services, housing, or healthcare. For those, only the appeal can take the place of the opt-out. The pre-use notice and access stay due in all three cases.

Where the opt-out is owed:

- **Ways to opt out.** At least two, one of them in the way in which the business mainly deals with the consumer. If the business deals with consumers online, it must offer an interactive form behind a link in the pre-use notice, and the title of the link must say what the consumer opts out of. A cookie banner by itself is not enough (section 7221(c)).
- **Easy to use.** Few steps, clear words, and no design that steers the consumer away (sections 7004 and 7221(d)). The methods must be tested. The business must not require an account, a verifiable consumer request, or more information than it needs, and must comply without more information where it can (section 7221(e) and (f)).
- **Effect.** After an opt-out before the processing starts, the business must not start it. After a later opt-out, it must stop as soon as feasible, at the latest within 15 business days of receiving the request (in our reading, about three calendar weeks). Within the same time, it must tell all service providers, contractors, and others who process the information with that ADMT, and instruct them to comply (section 7221(m) and (n)).
- **Handling.** The business must let the consumer confirm that the opt-out was processed. It may offer a choice of single uses only beside one option to opt out of all. It may refuse a request as fraudulent only on a good-faith, reasonable, and documented belief, and must then say so and explain why. An authorized agent may opt out for a consumer with the consumer's signed permission (section 7221(g) to (j)).
- **Afterwards.** The business must not retaliate. Except as the regulations allow, it must wait at least 12 months from receipt before it asks the consumer to consent to that ADMT again (section 7221(k) and (l)).

### Access (section 7222)

- **Content of the answer, in plain language (section 7222(b)):** the specific purpose, not in generic terms; the logic of the ADMT, so that the consumer can understand how it came to an output about them; the outcome, how the output was used for it, and any plan to use the output for a further significant decision; that the business may not retaliate; and how to use the other CCPA rights, with any online form for them or a link straight to that part of the privacy policy.
- **What it may leave out.** Only from the logic and the outcome: trade secrets, and information that would compromise the business's ability to prevent, detect, and investigate security incidents that compromise stored or transmitted personal information, to resist malicious, deceptive, fraudulent, or illegal acts against itself or consumers or prosecute those responsible, or to protect the physical safety of people (section 7222(c)).
- **Verification.** The business must verify the consumer with a reasonable and documented method. It must first match what the consumer gives with what it already holds, or use a verification service that meets section 7060. The more sensitive the information, and the greater the risk of harm or fraud, the stricter the check must be. The business must avoid collecting the kinds of data in Civil Code section 1798.81.5(d) unless the verification needs them. If it needs more information than it holds, it may use that only for verification, security, or the prevention of fraud, and must delete it as soon as practical, except for the records that section 7101 requires. It must have reasonable security measures against fraudulent verification and unauthorized access (section 7060(a), (c), (d), and (f)). A consumer with a password-protected account must sign in again before the business discloses data (section 7061(a)). For a consumer without such an account, or who cannot get into it, the business needs a reasonably high degree of certainty (section 7062(c)). If it cannot verify the consumer, it must refuse the request and say so (sections 7062(f) and 7222(e)). If it has no reasonable method to verify, it must say so and explain why in its answer. If this is so for every consumer, it must explain it in its privacy policy too. It must check at least every 12 months whether there is a method now, and document that check (section 7062(g)).
- **Handling.** The ways to ask must be easy to use and free of dark patterns. A business that refuses a verified request, in whole or in part, must say so and explain why, unless the law forbids it, and must still give the rest. It must send the information with reasonable security, and must not retaliate (section 7222(d) to (k)). Where an ADMT was used on a consumer more than four times in 12 months, subsection (j) allows a summary for the logic but, in our reading, not for the rest of the answer. For requests that are manifestly unfounded or excessive, see Civil Code section 1798.145(h)(3); the business must prove that they are.

### Times for access and appeal (section 7021)

- **Within 10 business days of receipt:** confirm the request and say how it will be processed. Unless the request is already granted or denied, say also how consumers are verified and when to expect an answer.
- **Within 45 calendar days of receipt:** answer. The time runs from receipt, however long the verification takes.
- **Up to 45 calendar days more,** only if necessary, and only if the business tells the consumer within the first 45 days, with the reason (section 7021(b) and Civil Code section 1798.145(h)(1)).

### Privacy policy, records, and training

- **Privacy policy (section 7011(e)).** It must name the right to access ADMT and, unless an exception in section 7221(b) applies, the right to opt out of it. It must explain how to use the rights, also through an authorized agent, and how requests for access are verified.
- **Records (section 7101).** Keep records of consumer requests and of the answers for at least 24 months, with reasonable security. Do not use them for another purpose or share them, except as section 7101(d) allows. For a ticket or log, section 7101(b) lists what it must show.
- **Training (section 7100(a)).** Everyone who handles consumer inquiries about privacy practices or CCPA compliance must be informed of all the requirements and of how to direct consumers to use their rights.
- **Very large businesses.** A business that knows or reasonably should know that it, alone or in combination, buys, sells, shares, or receives for its commercial purposes the personal information of 10,000,000 or more consumers in a calendar year must publish yearly figures on requests by 1 July (section 7102) and have a training policy (section 7100(b)). For section 7102, otherwise making it available for commercial purposes counts too.

## Service providers and contractors

These duties reach a supplier also where it is not itself a business. They apply already; those that serve a customer's duties under Article 11 have applied since 1 January 2027.

- **Use of the customer's information (section 7050(a)).** Only for the purposes that the section allows, and only as far as reasonably necessary and proportionate. A supplier may use the information to build or improve the services that it provides to that customer, but not to perform services for somebody else. This limit also binds a supplier that wants to train its own ADMT with the information.
- **Risk assessment and audit (section 7050(h)).** For the personal information that it collected under the contract, it must cooperate in its customer's risk assessment and cybersecurity audit. It must give the customer all the facts necessary for the risk assessment that it holds, and misrepresent none.
- **ADMT requests.** It must help its customer answer a verifiable request to access ADMT (section 7222(i)). When the customer tells it of an opt-out, it must be ready to stop within the same 15 business days (section 7221(n)(2)). If a consumer sends it a request directly, it must act on the customer's instructions or tell the consumer that it cannot act because it is a service provider or contractor (section 7050(c)).
- **Contract (section 7051(a)).** The contract must name the specific purposes. It must ban selling or sharing the information, and any other use or disclosure that the CCPA and the regulations do not permit. It must require compliance with the parts of the CCPA and of the regulations that apply, with the same level of privacy protection that the business owes; help with risk assessments and ADMT duties is an example. It must let the business check the use, and stop and remedy a wrong one. It must require a notice if the supplier can no longer meet its duties, and must provide for the requests of consumers. The definitions in section 1798.140(j) and (ag) add terms. Without such a contract, the supplier is not a service provider or contractor (section 7050(e)).
- **Subcontractors.** The supplier needs such a contract with each of them (section 7051(b)).

A supplier that is itself a business owes the duties of a business for the information that it handles outside its role as a supplier (section 7050(d)).

## Automated-decision systems in employment

Since 1 October 2025, California has rules on automated-decision systems in employment (2 CCR, sections 11008 to 11079), under the Fair Employment and Housing Act (the Act). They also bind employers below the CCPA thresholds and, in our reading, cover systems they buy (sections 11008(e) and 11009(f)). This section names the main rules, not all. Only the 21 sections changed then were read, as approved on 27 June 2025; later amendments were not checked.

- **Who is bound.** Employers that regularly employ five or more people, State and local public bodies of any size, employment agencies, labour organizations, and apprenticeship programs. Religious non-profits are largely exempt. An agent is an employer too, such as a vendor that recruits or screens for the employer, even indirectly (section 11008(a), (e), and (f)). The employer is liable for its agents' discrimination within that role (section 11009(b)). Nobody, in our reading even a vendor that is not an agent, may knowingly help others discriminate unlawfully, also through a system (section 11020(a)(1) and (b)).
- **Which systems count.** A computational process that makes, or helps a person make, a decision on hiring, promotion, pay, dismissal, or another term of employment, such as by resume screening, tests, targeted job advertisements, or analysis of voice or face. Spreadsheets, databases, and similar tools count only if they decide (sections 11008(h) and 11008.1(a)).
- **What is unlawful.** Using a system that discriminates, even through a proxy (a closely correlated trait), on a protected basis such as race, national origin, sex, disability, religion, or age from 40, unless a defence applies (sections 11008(l) and 11009(f)). A neutral system with an adverse impact on a protected group must be job-related and consistent with business necessity (section 11017(e)). For disability and age, an equally effective, less discriminatory alternative can still make it unlawful (sections 11072(b)(1) and 11076(a)).
- **Schedule and availability.** Online application technology that limits, screens out, ranks, or prioritizes applicants by schedule may discriminate by religion, disability, or medical condition. If it has an adverse impact, it must be job-related and consistent with business necessity, and let applicants request accommodation (section 11016(c)(3)(A)). Questions about availability must not be used to find out an applicant's religion, disability, or medical condition. They must say clearly that applicants need not disclose limits on their schedule that rest on legally protected grounds (section 11016(b)(1)(B) and (c)(3)).
- **Questions to applicants.** Unless an exception applies, a system must not ask what reveals a protected basis, even indirectly, such as graduation dates, or look into criminal history before a conditional job offer; limits remain afterwards (sections 11016(b)(1), 11017.1, and 11079(b)).
- **Testing against bias.** Such testing, or its absence, is relevant evidence, as are its quality, effectiveness, scope, recency, results, and the response (section 11009(f)). No section read makes it a duty, or a defence by itself.
- **Tests and accommodation.** Test results must reflect the skill or other quality tested, not a disability, unless the tested skill is one that the disability affects. To this end, reasonable accommodation in testing is a duty. Where a test cannot suitably be adapted, an individualized assessment may be needed; a system alone is not one (section 11072(b)(5)). Other accommodation, also for religion, may be needed where a system measures skills or analyzes voice or face (section 11016(c)(5) and (d)(1)).
- **Health questions.** Before a job offer, a system must not ask questions likely to reveal a disability or make a medical or psychological examination or inquiry, even as a game. It may ask whether applicants can perform essential job functions. After the offer, conditions apply (sections 11070(b) and 11071).
- **Records.** Applications, selection criteria, system data (input, output, and data to develop or customize a system for one employer), and other employment records must be kept for four years from their making or the personnel action, whichever is later. Whoever learns of a complaint filed against them under the Act must keep all relevant records until all proceedings and the time to sue have ended (sections 11008.1(d) and 11013(c)).

## Consumer rights

Since 1 January 2027, a consumer has three rights where a business uses ADMT for a significant decision about them: to receive the pre-use notice, to opt out unless an exception applies, and to access information about the use. The conditions stand under "Core obligations" above. For the general CCPA rights, such as access, deletion, and correction, see the [United States privacy annex](../../privacy/jurisdictions/annex-privacy-united-states.md).

A person who believes that somebody has violated the CCPA can file a sworn complaint with the Agency (section 7300). The rules on employment name another body, the Civil Rights Department: for claims about criminal history in hiring, a person can file a complaint there or get an immediate right-to-sue notice (2 CCR 11017.1(c)(4)(C) and (h)). For other claims, this page does not describe how to complain, because that is set in the Act, which was not read for it. Ask the Department or Legal Counsel. The CCPA's own right to sue covers certain data breaches only, not the duties on this page (section 1798.150(c)); rights under other law are not affected.

## Enforcement

The Agency can investigate, audit, and fine (sections 7301 and 7304; Civil Code sections 1798.155 and 1798.199.55). The Attorney General can sue for civil penalties and an injunction (section 1798.199.90). Both can act against businesses, service providers, contractors, and other persons. The base amounts are up to USD 2,500 for each violation, or up to USD 7,500 for each intentional violation and for certain violations that involve minors. The Agency adjusts them like the revenue threshold (section 1798.199.95(d)): from 1 January 2027, they are USD 2,849 and USD 8,547 (notice of 8 December 2026). The act and the regulations do not say expressly which amounts count for a violation before that day. This section does not cover how the Fair Employment and Housing Act and its rules on employment are enforced.

## Relationship to the California privacy layer

The [United States privacy annex](../../privacy/jurisdictions/annex-privacy-united-states.md) summarizes the ADMT rules and the risk assessments in its section "AI and privacy obligations". There it also covers the cybersecurity audits (Article 9), and it holds the general CCPA rights. This annex gives the detail on ADMT and risk assessments, and the crosswalk to AI frameworks. If the summary on a page differs from the regulations, the regulations apply; stricter rules of this library still apply.

## Limitations

The library's own rules apply in addition to the regulations and replace no duty of theirs. Where one of them is stricter, it governs as far as the law allows. They do not wait for the dates above. This list is not complete:

- The [ethical AI use guideline](../guideline-ethical-ai-use.md) forbids consequential decisions about individuals by AI without any human review. A use that the regulations allow with an opt-out can therefore still be forbidden here.
- The [AI Compliance Policy](../policy-ai-compliance.md) covers classification, impact assessment, the yearly independent audit of high-risk systems, disclosure of AI, labels, explanation, and human review on request.
- The [AI System Impact Assessment Procedure](../procedure-ai-system-impact-assessment.md) says when an assessment is due. It can be due earlier or more often than under Article 10.
- The [Automated Decision-Making Register](../../privacy/register-automated-decision-making.md) holds the rights for each registered activity and the yearly assessment for bias and fairness.
- The [Data Retention Schedule](../../governance/register-data-retention-schedule.md) sets periods for AI decision logs, impact assessments, and records of access requests. The periods of sections 7101 and 7155(c) are the legal minimum.
- The [Data Subject Rights Management Procedure](../../privacy/procedure-data-subject-rights-management.md) sets steps and periods for requests and for a human review.
- The [Privacy Notice Template](../../privacy/template-privacy-notice.md) asks that the notice be published before any data is collected.

Each of these pages says which systems and decisions it covers. The regulations can reach others, and can ask for more.

This page is not legal advice; the controlling texts are the regulations and the statute themselves. It follows the CCPA regulations in the consolidated text effective 29 October 2026 and the statute in the text effective 1 January 2027; the section on employment names its own text. It does not cover California laws on particular services. For chatbots, toys, very large AI models, training data, origin data, AI auditors, advertising, health care, and lawsuits for harm, see the Californian sections of the [joint annex on US state acts](annex-ai-us-chatbots-and-large-models.md).

## Framework alignment

The requirement column and its section cites are the load-bearing, held-source-grounded content. The NIST AI RMF 1.0 function tags and the ISO/IEC 42001:2023 Annex A anchors are a crosswalk to help an adopter reuse its existing management-system controls; they are a mapping aid, not an assertion that the binding regulations and those frameworks impose the same obligations.

| Requirement | California CCPA ADMT regulations | NIST AI RMF 1.0 | ISO/IEC 42001:2023 |
| --- | --- | --- | --- |
| Notice before automated decisioning | section 7220 (pre-use notice) | Govern, Map | Annex A.8 |
| Consumer opt-out of ADMT for significant decisions | section 7221 | Manage, Govern | Annex A.9 |
| Consumer access to ADMT information | section 7222 | Map, Measure | Annex A.8 |
| Covered-use threshold (significant decision) | section 7200 | Map | Annex A.5 |
| Risk assessment before the processing starts | sections 7150 to 7157 | Map, Manage | Annex A.5 |
| No unlawful discrimination by automated-decision systems in employment | 2 CCR sections 11008 to 11079 (not CCPA regulations) | Map, Measure | Annex A.5, Annex A.9 |
