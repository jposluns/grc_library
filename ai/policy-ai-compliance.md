# AI Compliance Policy

**Document Title:** AI Compliance Policy\
**Document Type:** Policy\
**Version:** 1.0.54\
**Date:** 2026-12-02\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md), [`ai/checklist-ai-algorithmic-compliance.md`](checklist-ai-algorithmic-compliance.md), [`ai/procedure-ai-system-impact-assessment.md`](procedure-ai-system-impact-assessment.md), [`ai/template-ai-system-register.md`](template-ai-system-register.md), [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md), [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md), [`compliance/register-global-regulatory-applicability.md`](../compliance/register-global-regulatory-applicability.md), [`ai/standard-ai-human-oversight.md`](standard-ai-human-oversight.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`ai/plan-ai-incident-response.md`](plan-ai-incident-response.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** 6 to 12 months and upon material AI governance or regulatory change\
**Repository Path:** [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose and scope

### 1.1 Purpose

This policy establishes the organization's obligations and commitments for AI regulatory compliance. It defines the classification of AI systems, the governance structures accountable for compliance, the obligations that apply to the organization as an AI deployer and, where relevant, as a provider, and the obligations that arise under applicable national and international AI governance frameworks.

The policy is grounded in the EU AI Act 2024, ISO/IEC 42001:2023, NIST AI Risk Management Framework 1.0 (with the AI 600-1 Generative AI Profile), the OECD AI Principles (2019 Recommendation as updated 2024), and the UK's principles-based AI regulation framework (the CP 815 white paper and the CP 1019 government response). Canada's proposed Artificial Intelligence and Data Act (AIDA) is retained only as a lapsed planning indicator: AIDA lapsed with Bill C-27 at the January 2025 prorogation and, per a June 2025 ministerial statement not held in the reference base, is reported not to return in its original form (an adopter confirms the current position directly). Adopting entities monitor for a successor and align in the meantime to the in-force Canadian instruments in Section 7.2. <!-- ref-absence: AIDA ministerial statement | Artificial Intelligence and Data Act ministerial statement -->

### 1.2 Scope

This policy applies to:

- All AI systems deployed, operated, procured, or materially configured by the organization.
- All employees, contractors, and third parties who develop, deploy, manage, or use AI systems on behalf of the organization.
- All AI system lifecycle phases: design, development, acquisition, deployment, monitoring, and retirement.
- All geographies in which the organization operates or where AI outputs are used, with specific obligations triggered by EU, UK, and Canadian jurisdictional presence.

This policy does not replace privacy, information security, or supplier governance policies. Those policies apply concurrently and their requirements must be met alongside the obligations set out here.

---

## 2. Policy statement

Senior leadership recognizes that AI systems present opportunities to improve operational efficiency, decision quality, and service delivery, and also introduce risks to individuals, society, and the organization if deployed without adequate governance.

The organization commits to:

- Deploying AI systems in a manner that is lawful, transparent, accountable, and respectful of fundamental rights.
- Classifying AI systems according to applicable regulatory risk tiers before deployment.
- Meeting all obligations applicable to the organization as a deployer of AI systems, and where applicable as a provider.
- Maintaining governance structures that can demonstrate compliance to regulators, customers, and other stakeholders.
- Embedding human oversight into high-risk AI deployments and ensuring that individuals affected by AI-assisted decisions have meaningful recourse.
- Reporting serious AI incidents to competent authorities within the timeframes prescribed by applicable law.
- Pursuing ISO/IEC 42001:2023 certification as the organization's AI management system standard.

---

## 3. Governance

### 3.1 AI governance council (AIGC)

The AI Governance Council is the organization's primary body for AI compliance oversight. It is chaired by the CISO and includes representation from the Data Protection Officer, CIO, Legal, and representatives from business functions that deploy or use AI systems. The AIGC meets at least quarterly.

### 3.2 Accountability table

| Role | AI Compliance Responsibilities |
|---|---|
| AI Governance Council (AIGC) | Owns the AI compliance programme; approves AI system classifications; reviews annual AI compliance audit findings; escalates material non-compliance to the Board |
| Chief Information Security Officer (CISO) | Leads technical AI compliance; chairs the AIGC; ensures that AI security controls align with regulatory obligations; co-ordinates AI incident response |
| Data Protection Officer | Ensures that privacy impact assessments are completed for high-risk AI systems and that fundamental rights impact assessments are completed where required under EU AI Act Article 27(1); advises on GDPR Art. 22 (automated decision-making) and Art. 33 (personal data breach) interactions with AI incidents |
| Chief Information Officer (CIO) | Accountable for AI system infrastructure compliance; ensures that AI systems are registered and lifecycle-managed; approves significant AI system changes |
| Legal | Interprets regulatory obligations; advises on jurisdiction-specific compliance; reviews AI-generated content labelling and transparency disclosures |
| Business Unit Owners | Designate an AI system owner for each AI system under their control; ensure that staff complete required AI training; escalate AI compliance concerns to the AIGC |
| AI System Owner | Maintains the AI System Register entry; ensures that the model card and system card are current; coordinates with CISO and Data Protection Officer on impact assessments; monitors for post-market issues |

---

## 4. AI system classification

All AI systems must be classified before deployment. Classification determines the regulatory obligations and internal controls that apply. The organization uses the EU AI Act risk tier framework as the primary classification model; for systems not subject to EU AI Act jurisdiction, the organization applies its own risk-tiering informed by the NIST AI RMF 1.0, which provides risk-management functions (Govern, Map, Measure, Manage) rather than a prescribed risk-tier taxonomy or risk tolerance.

### 4.1 Classification table

| EU AI Act Risk Tier | EU AI Act Scope | Regulatory Obligations | Organization Approach |
|---|---|---|---|
| **Prohibited** | AI systems involving a practice prohibited under EU AI Act Article 5 (Chapter II), including, non-exhaustively: social scoring of natural persons or groups leading to detrimental treatment in social contexts unrelated to where the data was collected, or to detrimental treatment that is unjustified or disproportionate (Article 5(1)(c)); real-time remote biometric identification in publicly accessible spaces for the purposes of law enforcement, except where strictly necessary for the narrow exceptions in Article 5(1)(h); exploitation of vulnerabilities due to age, disability, or a specific social or economic situation, where its objective or effect is to materially distort behaviour in a manner that causes or is reasonably likely to cause significant harm (Article 5(1)(b)); inference of the emotions of a natural person in the areas of workplace and education institutions, except where the system is intended to be put in place or placed on the market for medical or safety reasons (Article 5(1)(f)); biometric categorization systems that categorize individual natural persons based on their biometric data to deduce or infer their race, political opinions, trade-union membership, religious or philosophical beliefs, sex life, or sexual orientation, other than the labelling or filtering of lawfully acquired biometric datasets or the categorization of biometric data in the area of law enforcement (Article 5(1)(g)); and subliminal, purposefully manipulative, or deceptive techniques whose objective or effect is to materially distort behaviour by appreciably impairing informed decision-making, thereby causing a decision that would not otherwise have been taken in a manner that causes or is reasonably likely to cause significant harm (Article 5(1)(a)). Regulation (EU) 2026/1744 inserted two further practices in Article 5(1), first subparagraph: AI systems that generate or manipulate realistic images, videos, audio or similar material of an identifiable natural person's intimate parts, or of an identifiable natural person engaged in sexually explicit activities, without that person's freely-given, specific, informed, unambiguous and explicit consent for that generation or manipulation (Article 5(1)(ba)); and AI systems that generate or manipulate material or performance within the meaning of Article 2, points (c) and (e), of Directive 2011/93/EU, except where a "without right" defence applies under national law (Article 5(1)(bb)). Both points are subject to Article 5(1a) and, for point (ba), Article 5(1b), and apply, with those paragraphs, from 2 December 2026 | Deployment prohibited | The organization does not deploy prohibited AI systems. Any proposed use case that may fall within this tier must be referred to the AIGC and Legal before any procurement or development activity |
| **High-risk** | AI systems that are high-risk under the EU AI Act: systems within the Annex III use cases, subject to the Article 6(3) non-high-risk derogation (an AI system referred to in Annex III that performs profiling of natural persons is always considered to be high-risk), including AI in biometrics, in so far as its use is permitted under relevant Union or national law (Annex III point 1, which includes emotion recognition and biometric categorization according to sensitive or protected attributes or characteristics based on the inference of those attributes or characteristics, where Article 5(1)(f) or (g) does not prohibit the use); critical infrastructure; educational or vocational training decisions; employment and workforce management; access to essential services; law enforcement; migration and border control; administration of justice; and AI that is, or is a safety component of, an Annex I regulated product subject to third-party conformity assessment (Article 6(1), as bounded by Article 6(1a) to (1c), inserted by Regulation (EU) 2026/1744: an AI system solely used for non-safety-related aspects of user assistance, performance optimization, service efficiency, automation, convenience or quality control is not a safety component unless its failure or malfunctioning would endanger health and safety, and a product that requires third-party conformity assessment solely for risks other than to health and safety does not meet the Article 6(1)(b) condition) | Conformity assessment; registration as required under Article 49; fundamental rights impact assessment (where the Article 27(1) deployer test is met); human oversight; technical documentation (Annex IV); logging; post-market monitoring; serious incident reporting; for an emotion recognition or biometric categorization system, the Article 50(3) deployer disclosure, with processing of the personal data in accordance with Regulations (EU) 2016/679 and (EU) 2018/1725 and Directive (EU) 2016/680, as applicable, as an additional duty, except for a system permitted by law to detect, prevent or investigate criminal offences, subject to appropriate safeguards for the rights and freedoms of third parties and in accordance with Union law | Full compliance programme applies; AI System Impact Assessment required before deployment; annual audit; human oversight mandatory; incident reporting pathway established |
| **General-purpose AI (GPAI) model with systemic risk** | GPAI models designated by the European Commission, whatever their training compute, either ex officio or following a qualified alert from the scientific panel, as having capabilities or an impact equivalent to high-impact capabilities, having regard to the criteria set out in Annex XIII (Article 51(1)(b), with the designation procedure in Article 52(4)), or as a model presenting systemic risks of which the Commission has not been notified (Article 52(1)), and GPAI models that meet the condition in Article 51(1)(a) (high-impact capabilities, presumed where cumulative training compute exceeds 10^25 FLOPs under Article 51(2)), however that condition is shown (EU AI Act Chapter V). The provider of a model that meets the Article 51(1)(a) condition may present, with its notification, sufficiently substantiated arguments that, although it meets that condition, the model exceptionally does not present systemic risks due to its specific characteristics (Article 52(2)). Where the Commission concludes that those arguments are not sufficiently substantiated and the provider was not able to demonstrate that the model does not present, due to its specific characteristics, systemic risks, it rejects them and the model is considered to be a GPAI model with systemic risk (Article 52(3)). Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744 names no pending state and sets no procedure for accepting the arguments; as this policy's reading rather than express text, such a model stays in this row while those arguments are pending, because Article 51(1) classifies a model that meets the Article 51(1)(a) condition and no provision of Article 52 suspends that classification, and it moves to the standard row only once the Commission has accepted them and only if it is not designated | In addition to the Article 53 and 54 obligations (Article 55(1)): model evaluation in accordance with standardized protocols and tools reflecting the state of the art, including conducting and documenting adversarial testing to identify and mitigate systemic risks (Article 55(1)(a)); assessment and mitigation of possible systemic risks at Union level, including their sources (Article 55(1)(b)); tracking, documenting, and reporting without undue delay to the AI Office and, as appropriate, national competent authorities relevant information about serious incidents and possible corrective measures (Article 55(1)(c)); and an adequate level of cybersecurity protection for the model and its physical infrastructure (Article 55(1)(d)). The model's known or estimated energy consumption is an Annex XI technical-documentation item under Article 53(1)(a), not an Article 55 duty; it applies to every GPAI model with systemic risk, and to other GPAI models except those within the Article 53(2) free and open-source exception | Where the organization deploys or integrates a GPAI model classified as a GPAI model with systemic risk under this row, it ensures that the provider's obligations are met and documents its own deployer obligations |
| **General-purpose AI (GPAI) model: standard** | GPAI models not classified as GPAI models with systemic risk under the preceding row: a model that neither meets the Article 51(1)(a) condition nor is designated, and a model that meets the Article 51(1)(a) condition, is not designated, and whose provider's Article 52(2) arguments the Commission has accepted | Technical and copyright compliance documentation; transparency obligations (Article 53(1)). The Article 53(1)(a) and (b) documentation duties do not apply to a model released under a free and open-source licence that allows for the access, usage, modification, and distribution of the model, and whose parameters, including the weights, the information on the model architecture, and the information on model usage, are made publicly available (Article 53(2)); that exception does not apply to a GPAI model with systemic risk | Transparency and documentation obligations met; AI System Register entry required |
| **Limited-risk** | AI systems that are neither prohibited nor high-risk and carry one or more specific transparency obligations (EU AI Act Art. 50): chatbots; AI-generated content; emotion recognition or biometric categorization systems that carry the Article 50(3) duty | Disclose AI interaction to users; label AI-generated content; for an emotion recognition or biometric categorization system, inform the natural persons exposed to it of the operation of the system and process the personal data in accordance with Regulations (EU) 2016/679 and (EU) 2018/1725 and Directive (EU) 2016/680, as applicable (Article 50(3)), except for a system permitted by law to detect, prevent or investigate criminal offences, subject to appropriate safeguards for the rights and freedoms of third parties and in accordance with Union law | User notification implemented; AI-generated content labelling policy applied |
| **Minimal-risk** | All other AI systems: neither prohibited nor high-risk, and carrying no Article 50 transparency obligation | No high-risk or Article 50 obligations arise for a system in this tier (a system outside the prohibited and high-risk tiers that carries an Article 50 obligation is Limited-risk), but the cross-cutting Article 4 AI-literacy duty (Article 4 as replaced by Regulation (EU) 2026/1744; on providers and deployers of AI systems) still applies | Best-practice governance applied; AI System Register entry still required; periodic review conducted |

Article 50(3) requires the deployer of an emotion recognition or biometric categorization system to inform the natural persons exposed to it of the operation of the system, and to process the personal data in accordance with Regulations (EU) 2016/679 and (EU) 2018/1725 and Directive (EU) 2016/680, as applicable. The obligation does not apply to AI systems used for biometric categorization and emotion recognition that are permitted by law to detect, prevent or investigate criminal offences, subject to appropriate safeguards for the rights and freedoms of third parties and in accordance with Union law. That disclosure is an additional duty and does not set the tier. Such a system is Prohibited where Article 5(1)(f) or (g) applies, and otherwise High-risk where it falls within Annex III point 1(b) or (c), subject to the Article 6(3) derogation. A system that is neither, such as biometric categorization that is not according to sensitive or protected attributes or characteristics, falls in the Limited-risk tier because of its Article 50(3) duty. The exception removes only the Article 50(3) duty, so an exempt system is still Prohibited or High-risk where those tests are met. An exempt system that is neither carries no Article 50(3) duty, so that duty does not place it in the Limited-risk tier, which the table above defines by an Article 50 obligation the system carries: it is Limited-risk where another Article 50 obligation applies to it, and otherwise Minimal-risk.

### 4.2 Classification process

1. The AI System Owner completes an initial classification using the classification table above, informed by the risk identification and analysis of the NIST AI RMF 1.0 Map function (the AI RMF organizes risk-management activities and does not itself prescribe risk tiers).
2. The AIGC reviews and approves the classification before deployment.
3. Classification is re-assessed when the system undergoes a substantial modification, is deployed in a new context, or when applicable regulations are updated.

---

## 5. Deployer obligations for high-risk AI systems

Where the organization deploys a high-risk AI system (as classified under Section 4), the following obligations apply.

The Chapter III, Sections 1 to 3 statutory obligations cited in this section (except Article 6(5)) apply from 2 December 2027 for systems classified under Article 6(2) and Annex III, and from 2 August 2028 for systems classified under Article 6(1) and Annex I (Article 113, third paragraph, point (c), as replaced by Regulation (EU) 2026/1744). The organization may implement the controls earlier as internal policy; an early control does not imply that its statutory deadline has arrived.

### 5.1 Registration

High-risk AI systems used in contexts covered by EU AI Act Annex III must be registered in the EU database of high-risk AI systems by the deployer, where required by the applicable provision. The AI System Owner is responsible for initiating and maintaining this registration, with Legal support.

### 5.2 Fundamental rights impact assessment (FRIA)

A Fundamental Rights Impact Assessment (FRIA) is required under EU AI Act Article 27(1) prior to deploying a high-risk AI system referred to in Article 6(2), with the exception of systems intended to be used in the Annex III point 2 (critical infrastructure) area, where the organization is a body governed by public law, a private entity providing public services, or a deployer of a high-risk AI system referred to in Annex III point 5(b) (creditworthiness evaluation and credit scoring) or 5(c) (risk assessment and pricing in life and health insurance). Where the organization is such a deployer, the FRIA must:

- Describe the deployer's processes in which the high-risk AI system will be used in line with its intended purpose (Article 27(1)(a)).
- Describe the period and frequency with which each high-risk AI system is intended to be used (Article 27(1)(b)).
- Identify the categories of natural persons and groups likely to be affected by its use in the specific context (Article 27(1)(c)).
- Identify the specific risks of harm likely to affect those categories, taking into account the information provided by the provider under Article 13 (Article 27(1)(d)).
- Describe the human oversight measures to be implemented according to the instructions for use (Article 27(1)(e)).
- Set out the measures to be taken if those risks materialize, including internal-governance arrangements and complaint mechanisms (Article 27(1)(f)).

Once the assessment has been performed, the organization notifies the market surveillance authority of its results, submitting the filled-out Article 27(5) template (Article 27(5) as replaced by Regulation (EU) 2026/1744), unless exempt under Article 46(1) (Article 27(3)). Consultation with the Data Protection Officer and affected stakeholders is maintained as an organizational internal control rather than an Article 27(1) statutory element.

The FRIA is documented as part of the AI System Impact Assessment (see [`ai/procedure-ai-system-impact-assessment.md`](procedure-ai-system-impact-assessment.md)) and retained as part of the system's compliance documentation.

### 5.3 Human oversight

High-risk AI systems must be deployed with appropriate human oversight mechanisms that:

- Ensure that human oversight is assigned to natural persons who have the necessary competence, training, and authority, as well as the necessary support (EU AI Act Article 26(2)).
- Allow designated individuals to understand the system's capabilities and limitations.
- Allow designated individuals to correctly interpret outputs before relying on them for decisions.
- Allow designated individuals to disregard, override, or interrupt the system.
- Prevent automation bias by ensuring human reviewers are equipped and empowered to challenge AI outputs.

Human oversight assignments must be documented in the AI System Register and reviewed annually.

### 5.4 Incident reporting

Where the organization, acting as a deployer, identifies a serious incident involving a high-risk AI system, it immediately informs first the provider, and then the importer or distributor and the relevant market surveillance authorities under EU AI Act Article 26(5); the duty does not cover sensitive operational data of deployers that are law enforcement authorities (Article 26(5)); whether this also limits a fallback report made under Article 73 is not settled by Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744, and Legal confirms it. If the organization cannot reach the provider, the Article 73 procedure in Section 10 applies to it mutatis mutandis (Article 26(5)), and, as reasoning rather than express text, applying Article 73(1) mutatis mutandis (Article 26(5)), it reports, subject to the separate-entity case below, to the market surveillance authorities of the Member States where the incident occurred. Article 26(5) applies Article 73 without limiting it to particular paragraphs, so Article 73(10) also applies: where the high-risk AI system is a safety component of a device, or is itself a device, covered by Regulations (EU) 2017/745 and (EU) 2017/746, the organization's fallback notification is limited to the serious incidents referred to in Article 3, point (49)(c), and, subject to the separate-entity case below, is made to the national competent authority chosen for that purpose by the Member States where the incident occurred. For the same reason Article 73(9) also applies, although its condition concerns the provider: where the high-risk AI system is referred to in Annex III and is placed on the market or put into service by a provider subject to Union legislative instruments laying down reporting obligations equivalent to those set out in the EU AI Act, the organization's fallback notification is limited to the serious incidents referred to in Article 3, point (49)(c); Article 73(9) names no recipient, so the fallback report goes to the recipient set out in this paragraph, subject to the separate-entity case below. The Article 75(1a) route set out here names providers; Article 75(1) applies the AI Office's exclusive competence for supervision and enforcement to the deployers of the systems it lists "only when they are also the provider or form part of the same undertaking as the provider"; as reasoning, since Article 75(1a) names only providers, a deployer's fallback report follows Article 73 (Article 26(5)), subject to the separate-entity case below. Where the organization is itself the provider, it reports as provider on whichever provider route applies (for a high-risk AI system placed on the Union market and outside the AI Office's Article 75(1) competence, to the market surveillance authorities of the Member States where the incident occurred, Article 73(1), subject to the Article 73(10) and 73(9) limits in Section 10.3; for a system subject to the AI Office's competence under Article 75(1), to the AI Office by way of derogation from Article 73, with Article 73(2) to (9) applying mutatis mutandis and the AI Office promptly transmitting the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated, Article 75(1a)); where neither applies, for example a system it only puts into service for its own use outside the AI Office's Article 75(1) competence, Legal confirms the route. For a deployer of a system within the AI Office's Article 75(1) competence that is a separate entity in the provider's undertaking, Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744 does not state the recipient of a fallback report; Legal confirms it. Other AI-related incidents involving high-risk AI systems are reported in accordance with Section 10 of this policy. The statutory Article 26 duty follows the application dates in Section 5; earlier internal escalation remains required.

---

## 6. General-purpose AI model obligations

Where the organization deploys, integrates, fine-tunes, or builds upon a general-purpose AI (GPAI) model, the following obligations apply.

### 6.1 Transparency documentation

The organization must maintain or obtain from the model provider documentation covering:

- The model's intended use and known limitations.
- Training data sources and, where available, data governance measures applied by the provider.
- The model's performance characteristics across relevant tasks.
- Technical safeguards against misuse.

This documentation is recorded in the model card ([`ai/template-model-card.md`](template-model-card.md)) associated with the relevant AI System Register entry.

### 6.2 Copyright compliance

Where the organization fine-tunes a GPAI model using proprietary, licensed, or third-party data, the Legal team must confirm that the use of that data for training is lawful and that any applicable text and data mining exemptions or licenses are documented.

Where the organization is itself a provider placing a general-purpose AI model on the EU market, it must put in place a policy to comply with Union copyright law under EU AI Act Article 53(1)(c), including identifying and complying with machine-readable rights reservations (text-and-data-mining opt-outs) expressed under Article 4(3) of Directive (EU) 2019/790. The organization may demonstrate this compliance by adhering to the EU GPAI Code of Practice (Copyright Chapter, July 2025), the Article 56 co-regulatory instrument for that purpose; adherence to the Code is not by itself conclusive evidence of AI Act compliance, and does not constitute compliance with Union copyright law (whose interpretation and enforcement rest with the Member State courts and, ultimately, the Court of Justice of the European Union).

### 6.3 Systemic risk assessment

Where a GPAI model is identified as presenting systemic risk under EU AI Act Chapter V (Articles 51 to 56, general-purpose AI models) (whether because it has high-impact capabilities under Article 51(1)(a), a condition its provider notifies to the Commission under Article 52(1), or because the European Commission has designated it, either as a model presenting systemic risks of which the Commission was not notified (Article 52(1)) or, ex officio or following a qualified alert from the scientific panel, as having capabilities or an impact equivalent to high-impact capabilities, having regard to the criteria set out in Annex XIII (Article 51(1)(b), with the designation procedure in Article 52(4))), the organization must assess and document:

- The nature of the systemic risks introduced by the model in its deployment context.
- Adversarial testing results or, where the organization is relying on the provider's testing, the provider's testing summary.
- Cybersecurity measures applied to protect the model from adversarial manipulation.
- Incident reporting arrangements to the AI Office.

---

## 7. National and regional compliance

### 7.1 EU AI act

The EU AI Act applies to AI systems placed on the market or put into service in the EU, and to outputs of AI systems used in the EU, regardless of where the deployer or provider is established. Where the organization is a third-country provider or deployer and the output produced by the AI system is used in the Union, the obligations of the EU AI Act apply (Article 2(1)(c)); the Regulation separately brings affected persons located in the Union within its scope (Article 2(1)(g)). For the threshold question of what qualifies as an AI system (Article 3(1)) and for the scope of the Article 5 prohibitions, the organization treats the Commission's interpretive guidelines, C(2025) 5053 final (definition of an artificial intelligence system) and C(2025) 5052 final (prohibited artificial intelligence practices), both dated 29 July 2025, as authoritative non-binding guidance; the binding text remains the AI Act and its annexes.

Key compliance obligations:

- AI system classification per Section 4 of this policy.
- Deployer obligations for high-risk systems per Section 5.
- Transparency and labelling obligations per Section 9.
- Serious incident reporting per Section 10.
- Post-market monitoring for high-risk systems per [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md).

### 7.2 Canada: automated decision-making governance

Canada has no in-force federal AI statute. The Artificial Intelligence and Data Act (AIDA), introduced as Part 3 of Bill C-27, lapsed when that bill died at the January 2025 prorogation. Per a June 2025 ministerial statement not held in the reference base, AIDA is reported not to return in its original form; an adopter confirms the current position directly (Section 1.1). Pending a successor, where the organization operates in Canada or processes data in connection with Canadian operations it aligns to the in-force Canadian instruments: <!-- ref-absence: AIDA ministerial statement | Artificial Intelligence and Data Act ministerial statement -->

- **Treasury Board Directive on Automated Decision-Making**, the mandatory federal instrument governing automated decision systems. It binds federal government institutions subject to the Policy on Service and Digital; other organizations use it as a leading-practice benchmark. Where the organization is such an in-scope institution or delivers automated decisions on behalf of one, it complies with the Directive's requirements, using the **Algorithmic Impact Assessment (AIA)** tool to classify and document each automated decision system by impact level.
- **ISED Voluntary Code of Conduct on the Responsible Development and Management of Advanced Generative AI Systems (2023)**, the voluntary code for advanced generative-AI systems. The organization adopts its commitments (accountability; safety; fairness and equity; transparency; human oversight and monitoring; and validity and robustness) for generative-AI systems it develops or manages, pending binding legislation.
- The federal Personal Information Protection and Electronic Documents Act (PIPEDA) remains the private-sector privacy law governing personal data used in AI systems.

The AIGC is responsible for monitoring AIDA-successor legislation and updating this policy and associated procedures when a binding federal AI statute is enacted.

### 7.3 United Kingdom: principles-based AI regulation

The UK has no single AI statute. Its framework, set out in the government's AI regulation white paper (CP 815, March 2023) and confirmed in the government's response to the consultation on it (CP 1019, February 2024), is five non-statutory cross-sectoral principles (safety, security and robustness; appropriate transparency and explainability; fairness; accountability and governance; and contestability and redress) that existing sector regulators interpret and apply within their remits. The principles create no legal duty for the organization directly; its binding UK obligations remain those of existing law and of each sector regulator. Specific commitments:

- AI systems that process personal data comply with the UK GDPR and Data Protection Act 2018, and the organization considers the Information Commissioner's Office guidance on AI and data protection.
- The organization maps the five principles to its AI-governance controls and applies the AI guidance its sector regulators issue under the framework.
- The organization monitors UK AI regulatory developments, including any statutory duty on regulators and any targeted binding requirements for developers of highly capable general-purpose AI, and participates in relevant consultation processes where material to operations.

The framework is policy that the government has said it will revisit, so it is version-sensitive. The AI Safety Institute that the government response records was renamed the AI Security Institute on 14 February 2025. See [`ai/jurisdictions/annex-ai-united-kingdom.md`](jurisdictions/annex-ai-united-kingdom.md).

### 7.4 ISO/IEC 42001:2023 certification roadmap

ISO/IEC 42001:2023 specifies requirements for an AI management system (AIMS). The organization's certification roadmap is:

| Stage | Activity | Target |
|---|---|---|
| 1 | Gap assessment against ISO/IEC 42001:2023 requirements | Completed prior to first annual AIGC review |
| 2 | AIMS design and documentation (policies, procedures, registers, governance structures) | Within 6 months of gap assessment |
| 3 | Stage 1 documentation review by certification body | Within 12 months of gap assessment |
| 4 | Stage 2 on-site audit by certification body | Within 18 months of gap assessment |
| 5 | Certification to ISO/IEC 42001:2023 | Upon successful Stage 2 audit |
| 6 | Annual surveillance audits | Annually post-certification |
| 7 | Three-year recertification audit | Every 3 years post-certification |

### 7.5 United States: state and municipal AI laws

The United States has no comprehensive federal AI statute; federal executive-branch AI policy binds federal agencies and reaches their AI vendors through contract terms (see the federal bullet below), and specific AI uses are governed by state and municipal laws that apply where the organization operates in, or makes covered decisions affecting individuals in, the relevant jurisdiction:

- **Colorado Artificial Intelligence Act** (Senate Bill 24-205, C.R.S. 6-1-1701 et seq.), the first US-state AI law of its kind, imposing a duty of reasonable care on developers and deployers of high-risk AI systems to protect consumers from algorithmic discrimination in consequential decisions. Colorado has repealed and re-enacted this part, with substantial amendments, as the Automated Decision-Making Technology in Consequential Decisions act (Senate Bill 26-189). The effective-date sequence and litigation status are version-sensitive; the organization tracks them via [`ai/jurisdictions/annex-ai-us-colorado.md`](jurisdictions/annex-ai-us-colorado.md) and applies the requirements in force for each covered decision.
- **New York City Local Law 144 (2021)** on automated employment decision tools requires that an automated employment decision tool (AEDT) used to screen candidates or employees for a role in New York City undergo an independent bias audit within one year of use, that a summary of the audit results be published, and that affected candidates receive notice; an AEDT may not be used if its most recent bias audit is more than one year old (New York City Department of Consumer and Worker Protection rule, 6 RCNY 5-300 to 5-304). The effective and enforcement dates are version-sensitive; the organization tracks them via [`ai/jurisdictions/annex-ai-us-new-york-city.md`](jurisdictions/annex-ai-us-new-york-city.md).
- **California CCPA Automated Decisionmaking Technology (ADMT) regulations** (California Privacy Protection Agency, 11 CCR Division 6 Chapter 1, Article 11, sections 7200 to 7222), which bind a business that uses automated decisionmaking technology to make a significant decision concerning a consumer, imposing a pre-use notice, a consumer opt-out, and a consumer access right. The same regulations' Article 10 (sections 7150 to 7157) separately requires a documented risk assessment before initiating in-scope processing, which includes using ADMT for a significant decision (section 7150(b)(3)) and processing personal information to train such ADMT or covered recognition/profiling technology (section 7150(b)(6)); the assessment is due before the processing begins (section 7155(a)(1)), with processing initiated before 1 January 2026 and continuing after that date assessed no later than 31 December 2027. The regulations are the final consolidated text effective 1 January 2026, with ADMT compliance deferred to 1 January 2027 (section 7200(b)); these compliance dates are version-sensitive, and the organization tracks them via [`ai/jurisdictions/annex-ai-us-california.md`](jurisdictions/annex-ai-us-california.md).
- **Texas Responsible Artificial Intelligence Governance Act (TRAIGA)** (House Bill 149, 89th Texas Legislature 2025; Texas Business and Commerce Code Chapters 551 and 552), a comprehensive state AI-governance statute that binds a person who conducts business in Texas, produces a product or service used by Texas residents, or develops or deploys an artificial-intelligence system in Texas. It prohibits developing or deploying an AI system that intentionally aims to incite a person to self-harm, to harm another, or to engage in criminal activity, and one developed or deployed with intent to unlawfully discriminate against a protected class; it separately bars a governmental entity from using AI to assign a social score to a natural person; and it carries biometric-identifier provisions. The Texas Attorney General has exclusive enforcement authority, except to the extent Section 552.106 ([Texas annex](jurisdictions/annex-ai-us-texas.md)) provides for state-agency sanctions, with no private right of action. Effective 1 January 2026; the effective date is version-sensitive. See [`ai/jurisdictions/annex-ai-us-texas.md`](jurisdictions/annex-ai-us-texas.md) for the per-regime detail.
- **Illinois House Bill 3773 (Public Act 103-0804)** amends the Illinois Human Rights Act (775 ILCS 5/2-101 and 5/2-102) to make it a civil-rights violation for an employer to use artificial intelligence that has the effect of discriminating against employees on a protected basis, or to use zip codes as a proxy for a protected class, in recruitment, hiring, promotion, discharge, discipline, or the terms and conditions of employment, and to fail to notify an employee that AI is used for those purposes. It is enforced by the Illinois Department of Human Rights through the Human Rights Act charge process, and parallels the New York City automated-employment-decision-tool law above in subject. Effective 1 January 2026; the effective date is version-sensitive. See [`ai/jurisdictions/annex-ai-us-illinois.md`](jurisdictions/annex-ai-us-illinois.md) for the per-regime detail.

- **Federal executive-branch AI policy (OMB M-25-21, M-25-22, and M-26-04)** directs federal agencies, not the public: M-25-21 sets agency AI governance and minimum risk management practices for high-impact AI, M-25-22 directs agencies to include contract terms on IP rights and lawful use of government data, privacy, testing access, vendor lock-in, and high-impact compliance, and M-26-04 directs agencies to write the Unbiased AI Principles into LLM contracts and to request minimum transparency artefacts in LLM solicitations. A covered agency applies them directly; an organization that sells AI to a covered agency meets them as contract terms. Executive Order 14365 separately directs federal action against state AI laws, including litigation and preemption proceedings, so the state-law position below is version-sensitive, as are the memoranda (M-26-04 sunsets on 11 December 2027 unless extended). See [`ai/jurisdictions/annex-ai-us-federal.md`](jurisdictions/annex-ai-us-federal.md) for the per-regime detail.

Where the organization deploys AI in hiring, lending, housing, insurance, or other consequential decisions affecting United States residents, it assesses applicability against these and successor state laws and applies the classification and oversight controls in Sections 4 and 5.

### 7.6 South Korea: AI Basic Act

South Korea's Framework Act on the Development of Artificial Intelligence and Establishment of Trust (the "AI Basic Act", Law No. 20676), in force since 22 January 2026, is a comprehensive national AI statute that applies extraterritorially to acts abroad affecting the Korean market or users. It classifies "high-impact AI" across critical sectors (including employment and lending assessments) and imposes transparency duties (advance notice of AI use and of generative-AI use, and synthetic-content labelling), compute-threshold safety measures with results reported to the Ministry of Science and ICT, advance high-impact review, and high-impact operator measures including human oversight; a foreign operator above decree-set user and revenue thresholds must appoint a domestic representative. Where the organization develops or deploys AI reaching Korean users, it assesses high-impact classification and applies the classification and oversight controls in Sections 4 and 5. See [`ai/jurisdictions/annex-ai-south-korea.md`](jurisdictions/annex-ai-south-korea.md) for the per-regime detail.

### 7.7 Malaysia: National Guidelines on AI Governance and Ethics

Malaysia's National Guidelines on AI Governance and Ethics (AIGE), issued by the Ministry of Science, Technology and Innovation, are voluntary: they set seven AI principles (fairness; reliability, safety and control; privacy and security; inclusiveness; transparency; accountability; and the pursuit of human benefit and happiness) for adoption by developers and deployers of AI alongside existing law, with guidance for end users, policy makers, and developers and suppliers. They create no legal duty; the organization's binding Malaysian obligations for personal data remain those of the Personal Data Protection Act. The Guidelines call themselves a living document and the published edition has been revised since launch, so the edition is version-sensitive. See [`ai/jurisdictions/annex-ai-malaysia.md`](jurisdictions/annex-ai-malaysia.md) for the per-framework detail.

---

## 8. AI compliance audit and review

### 8.1 Annual AIGC review

The AIGC conducts an annual AI compliance review that covers:

- The current state of the AI System Register, including all systems in production.
- Compliance status for each AI system against applicable regulatory obligations.
- AI incident register summary for the preceding 12 months.
- Post-market monitoring findings for high-risk systems.
- Status of open corrective and preventive actions (CAPAs) arising from prior audits or incidents.
- Changes in applicable regulations or guidance that require policy or procedure updates.

The AIGC produces a written annual review report. The CISO presents a summary to the Board or appropriate Board committee.

### 8.2 Third-party audit for high-risk deployments

High-risk AI systems must be subject to an independent third-party audit at least annually. The audit scope, evidence requirements, and findings management process are defined in [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md).

### 8.3 Continuous monitoring

AI System Owners maintain continuous monitoring of AI system performance, including accuracy, drift, bias drift, and incident signals, as defined in the post-market monitoring plan for each high-risk system.

---

## 9. AI transparency and disclosure

### 9.1 User notification

Where individuals interact with an AI system, including chatbots, automated response systems, or AI-assisted advisory tools, the system must clearly disclose that they are interacting with an AI system and not a human. This disclosure must be made at the point of first interaction or before the individual provides information to the system.

### 9.2 AI-generated content labelling

AI-generated content, including text, images, audio, and video produced or substantially modified by an AI system, must be labelled as AI-generated where:

- The content is published externally or shared with third parties.
- The content could reasonably be mistaken for human-created content.
- The EU AI Act Art. 50 obligation applies, including for deep fakes and AI-generated media.

The labelling mechanism must be technically implemented and documented in the relevant system card; see the [AI Synthetic-Content Provenance Guideline](guideline-ai-synthetic-content-provenance.md) for the technique selection (digital watermarking, metadata recording, detection) and the EU AI Act Article 50 implementation detail.

### 9.3 Explainability for individuals

Where an AI system makes or materially contributes to a decision that significantly affects an individual, including employment, financial, or service access decisions, the individual has the right to:

- Be informed that an AI system was involved in the decision.
- Receive a meaningful explanation of the factors that influenced the decision.
- Request human review of the decision.

Business unit owners are responsible for implementing and communicating these rights in their AI-assisted processes.

---

## 10. AI incident reporting

### 10.1 Incident classification

An AI incident is any unintended behaviour of an AI system, or an event resulting from AI system operation, that:

- Causes or risks causing serious harm to individuals.
- Results in a significant deviation from the AI system's intended purpose.
- Involves a security compromise of an AI system (including adversarial attacks, data poisoning, or model extraction).
- Generates discriminatory, unlawful, or harmful outputs at scale.
- Constitutes a "serious incident" under EU AI Act Art. 3(49): an incident or malfunctioning that directly or indirectly leads to any of (a) the death of a person or serious harm to a person's health; (b) a serious and irreversible disruption of the management or operation of critical infrastructure; (c) the infringement of obligations under Union law intended to protect fundamental rights; or (d) serious harm to property or the environment.

### 10.2 Internal reporting

The person who detects an AI incident, or first receives notice of it, must report it internally to the CISO and the relevant AI System Owner without delay and in any case within 24 hours of detecting it or receiving notice of it. Where a serious incident under EU AI Act Art. 3(49), as defined in Section 10.1, is suspected, that person must report it to the CISO, the relevant AI System Owner and Legal Counsel immediately. Where an AI incident is or may be a security incident, including a security compromise of an AI system (Section 10.1), that person must also report it to the SOC or security operations team immediately. The SOC escalates it on the timelines in [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) Section 3.1, which apply alongside the 24-hour report; for a P1, the SOC notifies the Incident Commander, CISO and CIO immediately. Where a personal data breach is or may be involved, the person who detects the incident or first receives notice of it must also notify the Data Protection Officer immediately (Section 10.4). The CISO assesses the incident and, in consultation with Legal Counsel and, where personal data is involved, the Data Protection Officer, determines whether external reporting obligations are triggered; for a personal data breach, the Data Protection Officer's determination governs the personal data breach notifications, including the GDPR notifications under Section 10.4.

### 10.3 External reporting: EU AI act

For a serious incident involving a high-risk AI system, the organization's primary duty as a deployer is the Article 26(5) notification described in Section 5.4, when that duty applies; the duty does not cover sensitive operational data of deployers that are law enforcement authorities (Article 26(5)); whether this also limits a fallback report made under Article 73 is not settled by Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744, and Legal confirms it. If the organization cannot reach the provider, the Article 73 procedure applies to it mutatis mutandis (Article 26(5)), and, as reasoning rather than express text, applying Article 73(1) mutatis mutandis (Article 26(5)), it reports, subject to the separate-entity case below, to the market surveillance authorities of the Member States where the incident occurred. Article 26(5) applies Article 73 without limiting it to particular paragraphs, so Article 73(10) also applies: where the high-risk AI system is a safety component of a device, or is itself a device, covered by Regulations (EU) 2017/745 and (EU) 2017/746, the organization's fallback notification is limited to the serious incidents referred to in Article 3, point (49)(c), and, subject to the separate-entity case below, is made to the national competent authority chosen for that purpose by the Member States where the incident occurred. For the same reason Article 73(9) also applies, although its condition concerns the provider: where the high-risk AI system is referred to in Annex III and is placed on the market or put into service by a provider subject to Union legislative instruments laying down reporting obligations equivalent to those set out in the EU AI Act, the organization's fallback notification is limited to the serious incidents referred to in Article 3, point (49)(c); Article 73(9) names no recipient, so the fallback report goes to the recipient set out in this paragraph, subject to the separate-entity case below. The Article 75(1a) route set out here names providers; Article 75(1) applies the AI Office's exclusive competence for supervision and enforcement to the deployers of the systems it lists "only when they are also the provider or form part of the same undertaking as the provider"; as reasoning, since Article 75(1a) names only providers, a deployer's fallback report follows Article 73 (Article 26(5)), subject to the separate-entity case below. Where the organization is itself the provider, it reports as provider on whichever provider route applies (for a high-risk AI system placed on the Union market and outside the AI Office's Article 75(1) competence, to the market surveillance authorities of the Member States where the incident occurred, Article 73(1), subject to the Article 73(10) and 73(9) limits below; for a system subject to the AI Office's competence under Article 75(1), to the AI Office by way of derogation from Article 73, with Article 73(2) to (9) applying mutatis mutandis and the AI Office promptly transmitting the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated, Article 75(1a)); where neither applies, for example a system it only puts into service for its own use outside the AI Office's Article 75(1) competence, Legal confirms the route. For a deployer of a system within the AI Office's Article 75(1) competence that is a separate entity in the provider's undertaking, Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744 does not state the recipient of a fallback report; Legal confirms it. Providers of high-risk AI systems placed on the Union market report to the market surveillance authorities of the Member States where the incident occurred under Article 73(1), while, by way of derogation from Article 73, a provider of a high-risk AI system subject to the AI Office's competence under Article 75(1) reports any serious incident to the AI Office, with Article 73(2) to (9) applying mutatis mutandis (Article 75(1a)). The AI Office promptly transmits the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated. For providers of high-risk AI systems placed on the Union market that report under Article 73(1), where the high-risk AI system is a safety component of a device, or is itself a device, covered by Regulations (EU) 2017/745 and (EU) 2017/746, the notification is limited to the serious incidents referred to in Article 3, point (49)(c), and is made to the national competent authority chosen for that purpose by the Member States where the incident occurred (Article 73(10)). For providers of high-risk AI systems placed on the Union market that report under Article 73(1), where the system is referred to in Annex III and the provider placing it on the market or putting it into service is subject to Union legislative instruments laying down reporting obligations equivalent to those set out in the EU AI Act, the notification of serious incidents is limited to those referred to in Article 3, point (49)(c) (Article 73(9)); Article 73(9) names no recipient, so the report goes to the recipient that Article 73(1) or, where it applies, Article 73(10) names. Article 75(1a) applies Article 73(2) to (9) mutatis mutandis, so Article 73(9) also applies on the Article 75(1a) route, where the notification still goes to the AI Office. The Article 73 deadlines are:

- **Immediately** after establishing a causal link, or its reasonable likelihood, between the AI system and the incident, and in any event **within 15 days** of becoming aware of it, the period taking account of the severity of the serious incident (EU AI Act Art. 73(2)).
- **Immediately, and no later than 2 days** after becoming aware of it, where the serious incident is a widespread infringement or a serious and irreversible disruption of the management or operation of critical infrastructure (Art. 73(3), referencing Art. 3(49)(b)).
- In the event of the death of a person, **immediately** after establishing, or as soon as suspecting, a causal relationship between the system and the incident, and no later than **10 days** after becoming aware of it (Art. 73(4)).

The CISO is responsible for preparing and submitting the report, in coordination with Legal.

### 10.4 Co-ordination with privacy officer: GDPR art. 33

Where an AI incident involves a personal data breach (as defined under GDPR Art. 4(12)), the Data Protection Officer must be notified immediately. The Data Protection Officer determines whether:

- A GDPR Art. 33 notification to the supervisory authority is required without undue delay and, where feasible, within 72 hours of becoming aware.
- A GDPR Art. 34 notification to affected individuals is required.

The AI incident report and the GDPR personal data breach report are managed as parallel but co-ordinated obligations. The CISO and Data Protection Officer jointly own the co-ordination process.

### 10.5 Incident register

All AI incidents, whether or not they meet the threshold for external reporting, must be recorded in the AI Incident Register maintained by the CISO. The register records incident description, affected systems, timeline, response actions, root cause, and outcome.

---

## 11. Non-compliance consequences

Failure to comply with this policy may result in:

- Regulatory investigation, enforcement action, and financial penalties under applicable AI legislation (EU AI Act penalties of up to EUR 35 million or 7% of annual global turnover for the most serious violations).
- Reputational damage and loss of customer and partner trust.
- Suspension of AI system deployment pending remediation.
- Internal disciplinary action, up to and including termination of employment or contract.
- Requirement to complete mandatory AI governance training.

Material non-compliance must be reported to the AIGC by the relevant business unit owner or the CISO. The AIGC determines appropriate remediation and escalation.

---

## 12. Related documents and framework alignment

| Framework / Regulation | Relevance | Primary Policy Section |
|---|---|---|
| EU AI Act 2024 | AI system classification; deployer obligations; GPAI obligations; transparency; incident reporting; post-market monitoring | 4, 5, 6, 7.1, 9, 10 |
| ISO/IEC 42001:2023 | AI management system requirements; governance; risk management; audit | 3, 7.4, 8 |
| NIST AI RMF 1.0: Govern function | AI governance structure; accountability; policy | 3 |
| NIST AI RMF 1.0: Map/Measure/Manage | AI risk classification; control effectiveness; incident response | 4, 5, 10 |
| OECD AI Principles (2019 Recommendation as updated 2024) | Responsible AI development; human oversight; transparency; accountability | 2, 5.3, 9 |
| UK AI regulation white paper (CP 815, 2023) and government response (CP 1019, 2024) | Principles-based, regulator-led AI regulation; five non-statutory cross-sectoral principles | 7.3 |
| Canada: TBS Directive on Automated Decision-Making; ISED Voluntary Code (2023) | Federal automated-decision governance; algorithmic impact assessment; voluntary generative-AI commitments | 7.2 |
| Colorado AI Act (SB24-205, re-enacted SB26-189) | High-risk AI developer and deployer duties; algorithmic-discrimination protection in consequential decisions | 7.5 |
| NYC Local Law 144 (2021) | Automated employment decision tools; bias audit; candidate notice | 7.5 |
| California CCPA ADMT and risk-assessment regulations (11 CCR Div 6 Ch 1 Arts 10-11) | Automated decisionmaking technology (pre-use notice, opt-out, and access for significant decisions), plus Article 10 risk assessments before in-scope processing under the section 7150(b) triggers (including processing personal information to train significant-decision ADMT or covered recognition/profiling technology, section 7150(b)(6)) | 7.5 |
| Texas TRAIGA (HB 149, 2025) | Comprehensive state AI governance; prohibited uses (behavioural manipulation to harm, social scoring, unlawful discrimination); Attorney-General enforcement | 7.5 |
| Illinois HB 3773 (PA 103-0804) | AI in employment; civil-rights violation for discriminatory AI use and failure to notify | 7.5 |
| US OMB M-25-21, M-25-22, M-26-04 | Federal agency AI governance and high-impact minimum practices; AI acquisition contract terms; Unbiased AI Principles in LLM contracts | 7.5 |
| South Korea AI Basic Act (Law No. 20676, 2025) | Comprehensive national AI statute; high-impact AI duties, transparency and labelling, compute-threshold safety measures, domestic representative | 7.6 |
| Malaysia AIGE (MOSTI, 2024; revised November 2024) | Voluntary national AI governance and ethics guidelines; seven principles | 7.7 |
| GDPR (UK and EU) | Personal data processing; automated decision-making; breach reporting | 5.2, 9.3, 10.4 |

### Related GRC library documents

- [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md)
- [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md)
- [`ai/checklist-ai-algorithmic-compliance.md`](checklist-ai-algorithmic-compliance.md)
- [`ai/procedure-ai-system-impact-assessment.md`](procedure-ai-system-impact-assessment.md)
- [`ai/template-ai-system-register.md`](template-ai-system-register.md)
- [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md)
- [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md)
- [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md)
- [`compliance/register-global-regulatory-applicability.md`](../compliance/register-global-regulatory-applicability.md)
- [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md)
- [`ai/plan-ai-incident-response.md`](plan-ai-incident-response.md)

---

**End of Document**
