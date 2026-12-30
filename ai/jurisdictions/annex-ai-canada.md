# Canada AI Regulatory Requirements

**Document Title:** Canada AI Regulatory Requirements\
**Document Type:** Annex\
**Version:** 1.0.15\
**Date:** 2026-12-30\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md), [`ai/jurisdictions/annex-ai-us-colorado.md`](annex-ai-us-colorado.md), [`ai/jurisdictions/annex-ai-european-union.md`](annex-ai-european-union.md), [`privacy/jurisdictions/annex-privacy-canada.md`](../../privacy/jurisdictions/annex-privacy-canada.md), [`governance/register-canonical-citations.md`](../../governance/register-canonical-citations.md), [`compliance/register-global-regulatory-applicability.md`](../../compliance/register-global-regulatory-applicability.md), [`compliance/public-sector/annex-canada-public-sector-requirements.md`](../../compliance/public-sector/annex-canada-public-sector-requirements.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material change to the Canadian AI regulatory landscape\
**Repository Path:** [`ai/jurisdictions/annex-ai-canada.md`](annex-ai-canada.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex gives the adopter a single per-regime view of Canada's approach to artificial-intelligence governance. Unlike the European Union or Colorado, Canada has **no in-force comprehensive AI statute**: the proposed federal Artificial Intelligence and Data Act (AIDA) lapsed (see below), so Canadian AI governance is a **patchwork** of a binding federal public-sector directive, federal soft-law for industry, a sector-specific financial-services guideline, a provincial public-sector statute, a provincial disclosure duty for employers that use AI in hiring, and a voluntary national standard. This annex presents each instrument, states its status accurately (what is in force, what is future-effective, and what is voluntary), and frames which obligations land on the adopter. It cites the instruments by reference and cross-references the privacy layer rather than restating it in full.

Alongside [`ai/jurisdictions/annex-ai-european-union.md`](annex-ai-european-union.md), [`ai/jurisdictions/annex-ai-us-colorado.md`](annex-ai-us-colorado.md), and [`ai/jurisdictions/annex-ai-australia.md`](annex-ai-australia.md), this annex is a member of the `ai/jurisdictions/` subdirectory.

## The Canadian AI regulatory landscape: patchwork, not a statute

Canada has no omnibus AI law in force. Federal AI governance rests on a binding directive for the federal public sector, soft-law commitments for industry, and sector regulation; provincial and standards-body instruments add further layers. The corpus's operational AI substance is maintained in [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md); this annex consolidates the Canadian regulatory framing and cross-references that policy rather than duplicating it.

**The Artificial Intelligence and Data Act (AIDA)**, introduced as Part 3 of Bill C-27, was Canada's proposed comprehensive federal AI statute. It **is not in force and must not be treated as law**: Bill C-27 died on the Order Paper when Parliament was prorogued. Per a June 2025 ministerial statement not held in the reference base, AIDA is reported not to return in its original form (an adopter confirms the current position directly). An adopter therefore does not rely on AIDA as an obligation. The binding Canadian AI requirements that this annex covers are among the instruments below. This annex is a summary: it names neither every instrument nor every duty of those that it covers. Other law can also bind the use of AI, for example privacy law on automated decisions (see [Adopter-role framing](#adopter-role-framing)). <!-- ref-absence: AIDA ministerial statement | Artificial Intelligence and Data Act ministerial statement -->

## Federal public-sector automated decision-making: the Treasury Board Directive

The **Treasury Board of Canada Secretariat (TBS) Directive on Automated Decision-Making** applies to institutions subject to the Treasury Board Policy on Service and Digital, and to agents of Parliament (sections 8.1 and 8.3), that use an automated decision system (any technology, AI or not, that assists or replaces human judgment: Appendix A) in production for an administrative decision about a client or for a related assessment of that client; other departments and separate agencies are encouraged to meet its requirements as good practice. It is **in force**: it took effect on 1 April 2019, with compliance due by 1 April 2020, and applies to every automated decision system developed or procured after 1 April 2020. The TBS Guide on the Scope of the Directive (guidance, not the Directive's own text) adds that a system developed or procured before that date must also comply once it is significantly modified, meaning that a change to its scope or functionality could affect the decision. By the same guide, clients include federal employees, and appointing a person to a position in the public service is an administrative decision. Following its fourth review, the Directive was amended; an automated decision system developed or procured before 24 June 2025 had a transition period ending 24 June 2026 to meet the new or updated requirements, and that period has since ended. (The 24 June 2025 date is a compliance-transition date for the updated requirements, not the Directive's in-force date, which is 2019.) The Directive is reviewed on a defined cycle.

The Directive requires the following, some obligations scaled to the impact level and others applied as a baseline: an Algorithmic Impact Assessment; transparency (notice before the decision, a meaningful explanation after it, access to system components, and a record of the decisions that the system makes or assists); quality assurance (testing and monitoring, including for bias and human rights; a record of client feedback, system failures, and human overrides, with corrective action; data quality and governance; peer review; Gender-Based Analysis Plus; employee training; security; and legal review); recourse; and reporting. A general explanation of the system is published at every level; from Level II, a client who is denied a benefit or service, or faces a regulatory action, also receives an individual one (Appendix C). At the two highest impact levels a human must make the final decision. The assistant deputy minister responsible for the program, or another senior official whom the deputy head names, is responsible for these duties (section 6).

Before a system goes into production, the department must, among other things:

- test the data, the information, and the underlying model for accuracy, unintended bias, and all other factors that could unintentionally or unfairly affect the outcomes, or violate human rights and freedoms (section 6.3.1);
- complete and approve the Algorithmic Impact Assessment and publish its final results on the Open Government Portal (section 6.1.1);
- from Level II, publish the peer review or a plain-language summary of it (section 6.3.7 and Appendix C); and
- obtain approval for the system to operate: at Levels I and II from the assistant deputy minister responsible for the program, at Level III from the deputy head, and at Level IV from the Treasury Board (section 6.3.14 and Appendix C).

The department must also publish on the Portal how effective, efficient, fair, and transparent the system is, and that it does not violate human rights (section 6.5). Under a proprietary licence, it must keep the right to access, test, and monitor the system, and to authorize external parties to do so (section 6.2.6). Agents of Parliament need not publish the assessment or this reporting on the Portal, and their heads approve Level IV systems (section 8.3).

The TBS Guide on the Scope of the Directive sets out the five cumulative elements that bring a system into scope: use by a department; development or procurement after 1 April 2020 (or, by the same guide, significant modification of an older system); use within an administrative decision-making process; the system replacing or assisting a judgment; and use in a production environment. By section 6.3 of the Policy on Service and Digital, as the guide applies it, the Directive does not cover national security systems, unless the Chief Information Officer of Canada is their business owner. The guide still asks departments that use such systems for administrative decisions to follow the Directive as far as national security allows.

## The Algorithmic Impact Assessment

The **Algorithmic Impact Assessment (AIA)** is the mandatory risk-assessment tool under the Directive. It is a questionnaire of 65 risk questions and 41 mitigation questions (as of the 2026-05-28 version of the tool; TBS revises the question set over time) across risk areas (project, system, algorithm, decision, impact, and data) and mitigation areas (consultations and de-risking). The assessment yields a current score, which equals the raw impact score, or the raw impact score with a 15% deduction where the mitigation score reaches at least 80 percent of the maximum attainable mitigation score; the current score's percentage range places the system in one of four impact levels (Level I little-to-no, Level II moderate, Level III high, Level IV very high), assessed on the reversibility and duration of the impact and on impact areas including the rights and the health or well-being of individuals or communities, the equality, dignity, privacy, and autonomy of individuals, the economic interests of individuals, entities, or communities, and the sustainability of an ecosystem. Implementing mitigation measures does not by itself change an assigned level; the level changes only through a new AIA completed with updated project information. The department must review, approve, and update the published AIA on a schedule, and when the functionality or scope of the system changes (Directive section 6.1.3).

## Federal generative-AI guidance: the FASTER principles

The **TBS Guide on the Use of Generative AI** provides advisory guidance for federal institutions using generative AI, organized on the **FASTER** principles (Fair, Accountable, Secure, Transparent, Educated, and Relevant). It is guidance, not a binding instrument, and is updated over time.

Two notices of the Treasury Board of Canada Secretariat do set requirements for institutions within the scope of the Policy on Service and Digital:

- **Microsoft Copilot for Work, web browser chat** (effective 1 February 2025): it must be used for unclassified information only, and the institution must complete the set-up steps of the notice before it enables the tool.
- **GCtranslate** (effective 29 April 2026): a professional translator, through the Translation Bureau or the departmental equivalent, must review high-impact translations, such as public-facing ones, and the institution must confirm implementation to the Secretariat within 90 days after the tool becomes available to it.

## Federal public-service AI adoption: the AI Strategy for the Federal Public Service 2025-2027

The **AI Strategy for the Federal Public Service 2025-2027**, published by the Treasury Board of Canada Secretariat (Office of the Chief Information Officer and Chief Data Officer) on 4 March 2025, is the Government of Canada's first strategy for the responsible, secure adoption of artificial intelligence across the federal public service. It is built on four principles (human-centred, collaborative, ready, and responsible) and sets the government's internal direction for how federal institutions adopt and use AI. It is a strategy and policy direction, not a binding obligation on an external adopter; it applies to organizations subject to the Policy on Service and Digital, including the AI that their external subcontractors use, with exempt bodies encouraged to comply as good practice. One of its transparency deliverables is the **Government of Canada AI Register**, published as a minimum viable product by the Treasury Board of Canada Secretariat on 28 November 2025, a public inventory that collects information about artificial-intelligence systems that are or have been in use within the Government of Canada (as a minimum viable product assembled from existing sources, not all of its entries are complete).

## Federal soft-law for industry: the ISED Voluntary Code

The **Voluntary Code of Conduct on the Responsible Development and Management of Advanced Generative AI Systems**, published by Innovation, Science and Economic Development Canada (ISED) in September 2023, is a **voluntary** soft-law instrument for industry. It sets six committed outcomes: accountability, safety, fairness and equity, transparency, human oversight and monitoring, and validity and robustness, with measures differentiated by role (developers and managers) and by whether a system is available for public use. It binds only its signatories, by their commitment, and it does not change existing legal obligations (for example under federal privacy law).

## National strategy: AI for All

**AI for All: Canada's National Artificial Intelligence Strategy** (ISED, launched 4 June 2026) sets the government's strategic direction across six pillars (protecting Canadians and safeguarding democracy; ensuring AI empowers Canadians; powering AI adoption for shared prosperity; building the Canadian sovereign AI foundation; scaling Canadian champions; and building trusted partnerships and global alliances). It is a strategy and policy direction, not a binding obligation on an adopter.

## Provincial: Ontario (the Enhancing Digital Security and Trust Act)

Ontario's Bill 194, the Strengthening Cyber Security and Building Trust in the Public Sector Act, 2024 (S.O. 2024, c. 24), received Royal Assent in November 2024. Its Schedule 1 enacts the **Enhancing Digital Security and Trust Act (EDSTA), 2024**, which addresses the use of artificial intelligence by Ontario public-sector entities (public information, an accountability framework, risk-management steps, prescribed requirements, and a prohibition on certain uses, with specific disclosure and human-oversight duties). The **EDSTA AI provisions were proclaimed in force on 29 January 2025** (Ontario Order in Council 361/2025, which named Schedule 1, sections 1 to 16). Their operative effect is defined by regulation: each duty applies only to the public-sector entities and in the circumstances the regulations prescribe, and operates in accordance with those regulations. An adopter operating as an Ontario public-sector entity confirms the current regulations before treating the EDSTA AI duties as operative.

## Provincial: Ontario (AI in job postings, Employment Standards Act, 2000)

Part III.1 of Ontario's **Employment Standards Act, 2000** (S.O. 2000, c. 41) is **in force since 1 January 2026**. Under it, an employer that uses artificial intelligence to screen, assess, or select applicants must say so in the job posting. **O. Reg. 476/24** (the regulation) defines the terms and exempts small employers from that Part. Section numbers are those of the Act unless the regulation is named.

- **Who must disclose:** an employer, or prospective employer, with 25 or more employees on the day of the posting (section 8.1; regulation, section 1). Associated or related businesses count, with exceptions, as one employer (section 4). The Act also binds the Crown (section 3.1), but does not apply to an employment relationship under federal jurisdiction (section 3(2)); on hiring into the federal public service, see the Treasury Board Directive above.
- **Which postings:** an external posting for a job, advertised to the general public in any manner by the employer or by someone acting for it (regulation, section 2(1)). Not covered are a general recruitment campaign or help wanted sign that advertises no specific position, a position open only to the employer's existing employees, and a position with work wholly outside Ontario, or partly outside it where that part does not continue work done in Ontario.
- **Which use of AI:** screening, assessing, or selecting applicants for the position; any one is enough (section 8.4(1)). AI is a machine-based system that, for an explicit or implicit objective, infers from its input how to produce output, such as a prediction, content, a recommendation, or a decision, that can influence a physical or virtual environment (regulation, section 2(1)).
- **What to do:** include in the posting a statement that discloses the use of AI (section 8.4(1)). Neither text prescribes its wording, and the regulation sets no exception under section 8.4(2).
- **Records:** keep, or have someone keep, a copy of every publicly advertised posting, with or without AI, and of any associated application form, for three years after the public can no longer access the posting (section 15(7.1)). This duty stands in Part VI, and the exemption for fewer than 25 employees names only Part III.1. On this library's reading, the duty therefore binds smaller employers too; neither text says so expressly.
- **Enforcement:** the Director of Employment Standards and employment standards officers (sections 85 and 86). Anyone who alleges a contravention can file a complaint with the Ministry of Labour (section 96(1)). An officer can order compliance (section 108) and issue a notice of contravention with a penalty (section 113). A contravention is also an offence (section 132): on conviction, a corporation faces a fine of up to $100,000, or up to $500,000 after earlier convictions, and an individual a fine of up to $100,000, up to 12 months in prison, or both.

Part III.1 also sets duties that do not depend on AI: for employers, on pay information, Canadian experience, vacancies, and applicants interviewed (sections 8.2, 8.3, 8.5, and 8.6), and for operators of a job posting platform, on fraudulent postings (section 8.7, on which no complaint under section 96(1) can be filed). This annex only names them.

## Sector-specific: OSFI Guideline E-23 (financial institutions)

The **Office of the Superintendent of Financial Institutions (OSFI) Guideline E-23, Model Risk Management** applies to federally regulated financial institutions and governs model risk management across the model lifecycle, expressly covering artificial-intelligence and machine-learning models. It was published on 11 September 2025 and is **effective on 1 May 2027**; it is therefore a future-effective instrument that a federally regulated financial institution prepares for now. Its requirements (an enterprise model-risk-management framework, a model inventory of non-negligible-risk models, a quantitative-and-qualitative model risk rating, and lifecycle governance) are treated corpus-wide in the model-risk documents ([`ai/framework-ai-model-risk.md`](../framework-ai-model-risk.md) and [`ai/standard-ai-model-risk.md`](../standard-ai-model-risk.md)), sector-neutrally; this annex notes E-23 as the Canadian financial-services source.

## Voluntary standard: CAN/DGSI 101:2025

**CAN/DGSI 101:2025 (2nd edition), Ethical design and use of artificial intelligence by small and medium organizations**, is a voluntary national standard, oriented to small and medium organizations but broadly applicable, intended for conformity assessment. It adopts the OECD AI Principles frame and maps to the NIST AI RMF 1.0, and it defines the human-in-the-loop, human-on-the-loop, and human-out-of-the-loop models, an ethical impact assessment, and diverse-reviewer inputs.

## Adopter-role framing

- A **federal government institution subject to the Policy on Service and Digital**, or an agent of Parliament, that uses an automated decision system in production for administrative decisions or related assessments about a client is bound by the Treasury Board Directive and completes the AIA (others are encouraged to meet it as good practice). The Directive places its duties on the institution, not on a supplier; a supplier of a proprietary system can expect the institution to require the access, testing, and monitoring rights of section 6.2.6.
- An organization **developing or managing advanced generative AI** may commit to the ISED Voluntary Code (voluntary).
- A **federal government institution** adopting AI for its own operations follows the AI Strategy for the Federal Public Service 2025-2027 (a strategy and policy direction, not an obligation on an external adopter) and, if it is within the scope of the Policy on Service and Digital, the two notices above on Microsoft Copilot for Work and GCtranslate. The Government of Canada AI Register records AI systems that are or have been in use in federal institutions, but in its current minimum-viable-product form it is assembled from existing sources and not all entries are complete, so the register is not a complete inventory of an institution's AI systems.
- A **federally regulated financial institution** prepares for OSFI Guideline E-23 (effective 1 May 2027).
- An **Ontario public-sector entity** monitors the EDSTA AI provisions (in force since 29 January 2025; their AI duties apply and operate as the regulations prescribe).
- An **employer with 25 or more employees** that is subject to Ontario's Employment Standards Act, 2000 and uses AI to screen, assess, or select applicants discloses this in each publicly advertised posting for the position (in force since 1 January 2026).
- An **enterprise or public body in Quebec** that uses personal information for a decision based exclusively on automated processing tells the person so, at the latest with the decision, and, whether or not the person asks, gives them the chance to submit observations to staff who can review it (in a health or social services body, also a professional who practises there); on request, it also states the information used, the reasons and main factors, and the right to correction (private-sector act, CQLR c. P-39.1, section 12.1, with exceptions in sections 1 and 3; public-sector access act, CQLR c. A-2.1, section 65.2, with exceptions in sections 2 to 2.2, 55, 78, and 79; for health and social services bodies, CQLR c. R-22.1, section 65, with exceptions in sections 2 and 12).
- A **public body in Alberta** that must collect personal information directly from the person says in its collection notice if it intends to put the information into an automated system that generates content or makes decisions, recommendations, or predictions (Protection of Privacy Act, section 5(2)(d); exceptions in section 5(3) and (4)).
- Any organization may adopt **CAN/DGSI 101:2025** for conformity assessment (voluntary).
- No adopter is bound by AIDA (lapsed) or by AI for All (strategy).

## Relationship to Canadian privacy law

Canadian AI governance intersects with federal and provincial privacy law (the Personal Information Protection and Electronic Documents Act, the federal Privacy Act, Quebec's Law 25, and other provincial privacy statutes). Of these, the list above has only the Quebec duties to inform the person about an automated decision and to let them submit observations, and the Alberta duty to give notice of input into an automated system. Other duties apply, for example section 6 of Alberta's Protection of Privacy Act: a public body that uses personal information for a decision that directly affects the person, with or without an automated system, must do all it reasonably can to make sure that the information is accurate and complete, and keep it for at least one year after use, unless a shorter period is agreed in writing as the act allows. For that act, read its own text; other parts of the privacy layer are carried in [`privacy/jurisdictions/annex-privacy-canada.md`](../../privacy/jurisdictions/annex-privacy-canada.md), which this annex cross-references rather than duplicates; the Treasury Board Directive and the ISED Voluntary Code both tie into privacy obligations, so an adopter reads the two annexes together.

## Limitations

- This annex is a consolidating per-regime view, not a substitute for the instruments themselves or for legal advice; the text of each instrument cited controls.
- **Status to confirm upstream:** the **Artificial Intelligence and Data Act (AIDA)** lapsed and is not law; the **Ontario EDSTA AI provisions** are in force (proclaimed 29 January 2025 by Ontario OIC 361/2025), with AI duties that apply and operate as the prescribing regulations provide. **OSFI Guideline E-23** is published but not effective until 1 May 2027. These statuses are current-events facts; the adopter confirms them upstream before committing to a compliance milestone.
- The Treasury Board Directive dates are the Directive's own: effective 2019, compliance 2020, and a 24 June 2025 to 24 June 2026 compliance transition for the updated requirements. 24 June 2025 is not the Directive's in-force date.
- The Directive fixes its own scope in the primary text: it applies to institutions subject to the Policy on Service and Digital (section 8.1), to agents of Parliament (section 8.3), and to automated decision systems in production that are used for an administrative decision about a client or for a related assessment of that client (section 5.1), and it does not cover a system used only for research and experimentation, or one running in a test environment (section 5.2). National security systems are treated with the scope elements above. Interpretive guidance on applying that scope sits in Treasury Board guidance, and the EDSTA prescribed requirements sit in regulations; the adopter confirms the current position against the guidance and regulations as issued. (The impact-level requirement scaling itself is fixed in the Directive's Appendix C.)
- The corpus operational substance this annex references (the AI classification, impact-assessment, and model-risk workflow) is maintained in [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md) and the AI procedures and model-risk documents; on any divergence, those documents govern the operational procedure and this annex governs the per-regime framing.

## Framework alignment

| Requirement | Canada instrument | NIST AI RMF 1.0 | ISO/IEC 42001:2023 |
| --- | --- | --- | --- |
| Public-sector automated-decision governance and impact assessment | Treasury Board Directive on Automated Decision-Making; the Algorithmic Impact Assessment | Govern, Map, Measure | Clause 8 (impact assessment: Clause 8.4); Annex A.5 |
| Generative-AI governance (federal institutions) | TBS Guide on the Use of Generative AI (FASTER) | Govern | Annex A.8 |
| Federal public-service AI adoption (strategy and system inventory) | AI Strategy for the Federal Public Service 2025-2027; Government of Canada AI Register | Govern | Clause 5 |
| Responsible generative-AI development (industry) | ISED Voluntary Code of Conduct | Govern, Manage | Clause 8 |
| Financial-services model risk management | OSFI Guideline E-23 | Manage | Clause 8.3 |
| Provincial public-sector AI accountability | Ontario EDSTA, 2024 (in force 2025-01-29; AI duties per prescribing regulations) | Govern | Annex A.8 |
| Disclosure of AI use in job postings | Ontario Employment Standards Act, 2000, section 8.4; O. Reg. 476/24 (in force since 2026-01-01) | Govern | Annex A.8 |
| Ethical design and use of artificial intelligence | CAN/DGSI 101:2025 | Govern, Map, Measure, Manage | Clause 8 |

---

**End of Document**
