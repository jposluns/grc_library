# Philippines Privacy Regulatory Requirements

**Document Title:** Philippines Privacy Regulatory Requirements\
**Document Type:** Annex\
**Version:** 1.1.0\
**Date:** 2026-12-30\
**Owner:** Data Protection Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/annex-privacy-jurisdiction-index.md`](../annex-privacy-jurisdiction-index.md), [`privacy/policy-privacy-and-data-governance.md`](../policy-privacy-and-data-governance.md), [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](../procedure-privacy-impact-and-cross-border-transfer.md), [`compliance/register-global-regulatory-applicability.md`](../../compliance/register-global-regulatory-applicability.md)\
**Classification:** Public\
**Category:** Privacy\
**Review Frequency:** Annual and upon material privacy, regulatory, or AI governance change\
**Repository Path:** [`privacy/jurisdictions/annex-privacy-philippines.md`](annex-privacy-philippines.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex defines privacy and AI regulatory requirements applicable to the processing of personal data in the Philippines under Republic Act No. 10173 (Data Privacy Act 2012). It supplements the Privacy and Data Governance Policy and the Privacy Impact and Cross-Border Transfer Procedure.

---

## Applicable laws and regulatory authorities

- **Republic Act No. 10173 (Data Privacy Act 2012)**: With implementing rules updated through 2023. The Philippines' primary data protection law.
- Rights: access, objection, erasure/blocking, rectification, portability, and damages.
- DPOs required for all personal information controllers.
- Mandatory breach notification to the NPC and affected data subjects within 72 hours of knowledge of, or reasonable belief of, a notifiable breach, where sensitive personal information (or other information that may be used to enable identity fraud) is reasonably believed to have been acquired by an unauthorized person and the controller or the NPC believes the acquisition is likely to give rise to a real risk of serious harm to any affected data subject (NPC Implementing Rules and Regulations of the Data Privacy Act, Section 38).
- Sensitive personal information includes: race, ethnic origin, marital status, age, colour, religious, philosophical, and political affiliations, health, education, genetic data, sexual life, proceedings for an offence that the person committed or is said to have committed, their outcome, and the sentence of a court, what government agencies issue to one person (among them social security numbers, health records, licences and their denial, suspension, or revocation, and tax returns), and what an executive order or an act of Congress keeps classified (section 3(l) of the act). This library also counts biometric data here, which section 3(l) does not name.
- **Regulatory authority:** National Privacy Commission (NPC).

---

## AI and privacy obligations

- **AI systems that process personal data.** AI systems processing sensitive personal information are expected to apply heightened security and strict purpose limitation: security that fits the nature of the data and the risks, and no use that is not compatible with the declared purposes (sections 20(c) and 11(a) of the act). NPC Advisory No. 2024-04 (19 December 2024) is guidance of the regulator, not a rule of its own. It explains how the Data Privacy Act, its implementing rules, and the NPC's issuances apply when an AI system is developed or deployed, training and testing included. Its main points for a personal information controller (sections 2 and 3):
  - tell data subjects the nature, purpose, and extent of the processing, and be able to explain the factors and inputs that the system considers, its expected output, the risks, its impact on them, and the dispute mechanisms open to them, in clear and plain language that is easy to reach;
  - remain accountable for the outcomes, also where a processor does the work, and have governance mechanisms such as privacy impact assessments, privacy by design and by default, and monitoring, and keep the documents that show it;
  - where automated decisions can pose a significant risk to rights and freedoms, provide meaningful human intervention by competent persons with authority, and a way to question and contest the decision;
  - identify, monitor, and limit bias, and do not overstate the part that AI plays;
  - keep personal data accurate, and leave out by default what is unlikely to improve the system;
  - determine the lawful basis before the processing, also for publicly available personal data; and
  - give effect to the rights to object, to rectification, and to erasure or blocking before, during, and after development or deployment; where a request is not feasible, say so with the reasons and carry out its intended effect as far as possible. That data is already part of a data set does not by itself make a request unreasonable, and a company that has set up no way to meet such requests cannot rely on that.
- **Privacy impact assessment (PIA): a duty.** Two NPC circulars set it:
  - **NPC Circular No. 2023-06 (1 December 2023):** a controller and its processor must conduct a PIA on the processing of personal data and update it as necessary (section 4(D)). It covers every processing system that involves personal data; section 5 says "should" here, but the recitals of Circular No. 2026-01 state it as a requirement.
  - **NPC Circular No. 2026-01 (24 November 2026)** narrows this duty. A PIA is required only in the cases of its section 4(A), or where another law, rule, or issuance asks for one of its own; otherwise it is voluntary (section 4). The cases are:
    1. sensitive personal information; for a controller with fewer than 100 personnel, only where such processing is inherent in or central to its principal business activity or institutional function;
    2. high-risk personal information: financial information, biometric data, and personal information on minors;
    3. large-scale processing: significant volumes of personal data, a large number of data subjects, or continuous, extensive, or systematic operations, including continuous or wide-scale surveillance or tracking; it is presumed from 10,000 individuals a year;
    4. vulnerable groups, such as the elderly, persons with disabilities, economically or socially marginalized groups, and others whose circumstances heighten privacy risks, where the processing collects, uses, or decides on information about the vulnerability;
    5. automated decision-making or profiling with legal effects on data subjects or significant effects on their rights and freedoms;
    6. artificial intelligence, machine learning, facial recognition, behavioural analytics, biometrics, or similar technologies that present heightened privacy risks, judged by the nature, scope, context, and purpose of the processing;
    7. profiling for personalized or targeted advertising, marketing segmentation, or similar activities that rely on analytics of behaviour or preferences; and
    8. processing for which another NPC issuance expressly requires a PIA.
  - **Timing under Circular No. 2026-01:** the duty covers new and existing systems. For a new system, conduct the PIA before its adoption, use, or implementation; conduct a new one when a change materially affects how personal data is processed (section 4(B)); evaluate each PIA every year (section 10).
  - **Which circular holds now:** Circular No. 2026-01 takes effect 15 calendar days after its publication in a newspaper of general circulation, modifies sections 4(D) and 5 and the second sentence of section 7 (off-the-shelf software) of Circular No. 2023-06, and gives 120 calendar days from its effect to comply (sections 14, 16, and 17). The held texts do not give the date of publication. Published on its own date, it would have taken effect on 9 December 2026, and the 120 days would end on 8 April 2027; these are the earliest possible dates (library's calculation). Confirm the date of publication with the NPC.
    - Until you have confirmed that Circular No. 2026-01 is in effect, follow Circular No. 2023-06: a PIA for every processing system. It took effect 15 days after its own publication and gave controllers 12 months from then to comply (sections 37 and 40); the held texts do not give this date either.
    - In the cases of section 4(A), do not wait for the end of the 120 days, because Circular No. 2023-06 already asks for a PIA there (library's reading).
  - **If the duty is broken:** compliance and enforcement orders, cease and desist orders, a ban on the processing, or fines, and liability of the officers or employees at fault (section 35 of Circular No. 2023-06; section 13 of Circular No. 2026-01).
- Data subjects have the right to object to the processing of their personal data, including processing for direct marketing, automated processing, and profiling (section 34(b) of the implementing rules of 2016).

---

## Cross-border transfer mechanisms

- A controller stays responsible for personal data that it transfers to a third party for processing, in the Philippines or abroad, and must use contractual or other reasonable means to provide a comparable level of protection (section 21 of the act; section 50 of the implementing rules of 2016). The consent of the data subject alone does not replace these means (library's reading).

---

## Enforcement and fines

- Administrative fines up to PHP 5 million for a single act (section 2 of NPC Circular No. 2022-01).
- Criminal penalties by offence: imprisonment from six months to seven years, with fines from PHP 100,000 to PHP 5 million (sections 25 to 33 of the act); the maximum for the offence from 100 persons affected (section 35); in a company, the penalty falls on the responsible officers (section 34).
- Private right of action for damages.

---

## Limitations

This document is a CC BY-SA 4.0 reference baseline. It does not constitute legal advice. Adopting organizations must obtain jurisdiction-specific legal advice and validate applicability against their operating model, sector, processing activities, and contractual obligations. Regulatory frameworks change frequently; verify currency before reliance.

---

**End of Document**
