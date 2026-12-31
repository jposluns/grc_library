# AI System Audit and Certification Framework

**Document Title:** AI System Audit and Certification Framework\
**Document Type:** Framework\
**Version:** 2.1.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/policy-ai-compliance.md`](policy-ai-compliance.md), [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/checklist-ai-algorithmic-compliance.md`](checklist-ai-algorithmic-compliance.md), [`ai/procedure-ai-system-impact-assessment.md`](procedure-ai-system-impact-assessment.md), [`ai/template-ai-system-register.md`](template-ai-system-register.md), [`ai/template-model-card.md`](template-model-card.md), [`ai/template-system-card.md`](template-system-card.md), [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](../supply-chain/framework-supplier-and-cloud-governance.md), [`ai/standard-ai-human-oversight.md`](standard-ai-human-oversight.md), [`ai/jurisdictions/annex-ai-european-union.md`](jurisdictions/annex-ai-european-union.md), [`ai/procedure-ai-audit.md`](procedure-ai-audit.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** 6 to 12 months and upon material AI governance or regulatory change\
**Repository Path:** [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose and scope

### 1.1 Purpose

This framework defines the audit and certification approach for AI systems within the organization. It establishes the audit programme structure, evidence requirements, audit frequency by audit tier, the certification pathway to ISO/IEC 42001:2023, post-market monitoring obligations, conformity assessment requirements for EU AI Act high-risk systems, and the integration of audit findings into the corrective and preventive action (CAPA) process.

The framework draws on ISO/IEC 42001:2023 §9.2 to 9.3 (internal audit and management review), EU AI Act Chapter IX (post-market monitoring and serious incident reporting), NIST AI RMF 1.0 Measure and Manage functions, ISO/IEC 42006:2025 (requirements for bodies providing third-party audit and certification of an AI management system), and the Cloud Security Alliance AI Controls Matrix (CSA AICM v1.1).

### 1.2 Scope

This framework applies to all AI systems in production or entering production. It covers:

- Internally developed AI systems.
- Procured or third-party AI systems that the organization deploys and operates.
- AI systems embedded within third-party services that the organization configures and is responsible for deploying.
- General-purpose AI models integrated into the organization's products, services, or operational processes.

This framework complements the Supplier Third-Party AI Due Diligence Procedure (see [`supply-chain/procedure-third-party-ai-due-diligence.md`](../supply-chain/procedure-third-party-ai-due-diligence.md)) for external AI services where the organization is not the technical operator. That procedure applies at the point of supplier selection and periodic supplier review; this framework applies to systems once they are in production.

---

## 2. Governance

### 2.1 AIGC: audit programme owner

The AI Governance Council (AIGC) owns the AI audit programme. It approves the annual AI audit plan, whose internal audits are also part of the Annual Audit Plan that the Board Audit Committee approves ([`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 4.1). It reviews audit findings, tracks CAPA completion, and escalates unresolved material findings to the Board or appropriate Board committee. It does not approve remediation plans (Section 9.1), but it sees each plan and can vote against it. How it votes, and what follows, stands in its [charter](charter-ai-governance-council.md) (Responsibilities, 3. Audit and assurance).

### 2.2 Internal Audit: audit lead; CISO: technical part

Internal Audit leads internal AI audits, issues their findings, and tracks closure ([`ai/procedure-ai-audit.md`](procedure-ai-audit.md), Roles and responsibilities). It sets the scope and picks the team of each audit. Within Internal Audit, the Chief Audit Executive or, where there is none, the GRC Programme Manager, who then heads the internal audit function, decides on scope, team, dates, and resources ([`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Sections 2.1 and 6.1).

Internal Audit presents an AI audit summary to the AIGC each quarter ([`ai/procedure-ai-audit.md`](procedure-ai-audit.md) Section 7.1). It confirms each repair with objective evidence. The GRC Programme Manager, who tracks the findings in the CAPA Register, then closes the CAPA; [`ai/procedure-ai-audit.md`](procedure-ai-audit.md) Section 6.5 says who does so where that manager also heads Internal Audit.

The CISO does the technical part of internal AI audits. The CISO never does it for an area, process, or control that the CISO runs or is responsible for, and does not engage the auditor for it. For such an area, the Chief Audit Executive or, where there is none, the GRC Programme Manager appoints another person for the technical part ([`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 2.3 c). This person:

- Does not report to the CISO, directly or through others.
- Has no direct operational responsibility for the area ([`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 2.3 a).
- Is a qualified external auditor or peer reviewer where nobody in the organization meets these two conditions ([`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 2.3 d).

Within these limits, the CISO is also responsible for:

- Maintaining the AI audit evidence repository.
- Engaging independent third-party auditors for high-risk system audits. For an internal audit, these are the auditors that Internal Audit has put on the team.

### 2.3 Independent auditor for high-risk systems

High-risk AI systems (EU AI Act Annex III) require an independent auditor who is not involved in the development or operation of the system under review. For a system that is High-risk under Section 4 of the [AI Compliance Policy](policy-ai-compliance.md), this auditor is a third party, and the audit takes place at least once a year (Section 8.2 of that policy); this is a rule of this library, not of the EU AI Act. For systems requiring EU AI Act conformity assessment by a third-party notified body, the engagement and output of that assessment satisfies the independent audit requirement for that assessment cycle.

---

## 3. AI system audit classification and frequency

All AI systems are assigned an audit tier at the time of classification (see [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) Section 4). Audit tier determines the frequency, audit type, and evidence requirements.

| Audit Tier | System Classification | Audit Frequency | Audit Type | Primary Evidence Required |
|---|---|---|---|---|
| **Audit Tier 1: High-Risk** | systems high-risk under EU AI Act Article 6 (Annex III use cases after the Article 6(3) derogation, which never applies where the system performs profiling of natural persons, or products and safety components covered by Article 6(1) and Annex I); safety-critical AI; AI making or materially influencing decisions with significant impact on individuals | Annual | Full technical audit by independent auditor; includes conformity assessment alignment check | Model card; system card; training data provenance; bias and fairness test results; explainability documentation; human oversight records; incident register entries; post-market monitoring data; FRIA (where the Article 27(1) deployer test is met) |
| **Audit Tier 2: General-Purpose** | GPAI models integrated into products or operations; large language models; foundation models | Every 18 months | Internal audit led by Internal Audit, with the technical part as Section 2.2 sets; supplemented by provider's published transparency documentation | Model card; system card; provider transparency documentation; use case assessment; incident register entries; copyright and licensing records |
| **Audit Tier 3: Standard** | AI systems with limited decision-making impact; AI tools used for operational support without individual impact | Every 24 months (biennial) | Internal audit | AI System Register entry; model card (if applicable); access control review; incident log review |
| **Audit Tier 4: Low-Risk** | Minimal-risk AI tools; AI-assisted productivity tools without personal data processing or individual impact | Every 24 months (biennial); triggered review if risk profile changes | Desk-based review | AI System Register entry; confirmation of current classification; access log review |

The class under Section 4 of the [AI Compliance Policy](policy-ai-compliance.md), which the AI System Register records, leads to the tier as follows. Where the words of the table above put a system in a stricter tier, for example a safety-critical one in Audit Tier 1, the stricter tier applies.

| Class in the AI Compliance Policy | Audit tier |
|---|---|
| Prohibited | None: the system is not used |
| High-risk | Audit Tier 1 |
| General-purpose AI model, standard or with systemic risk | Audit Tier 2 |
| Limited-risk | Audit Tier 3 |
| Minimal-risk | Audit Tier 4 |

---

## 4. Audit evidence catalogue

The following evidence must be available for each audit tier. Evidence gaps identified during the pre-audit documentation review are recorded as preliminary findings and must be remediated before the audit proceeds, unless the auditor determines a compensating assessment is adequate.

### 4.1 Audit tier 1 (high-risk): full evidence requirements

| Evidence Item | Description | Responsible Party |
|---|---|---|
| Model card | Completed model card per [`ai/template-model-card.md`](template-model-card.md); current version reflecting the model in production | AI System Owner |
| System card | Completed system card per [`ai/template-system-card.md`](template-system-card.md); includes deployment context, human oversight design, and limitations | AI System Owner |
| Training data provenance | Documentation of training data sources, data quality measures, data governance agreements, and any data exclusions | AI System Owner / Data Owner |
| Bias and fairness test results | Results of bias testing performed before deployment and at the most recent periodic re-assessment; methodology documented | CISO / AI System Owner |
| Explainability documentation | Description of explainability approach; output of explainability testing; documentation of any inherent explainability limitations | AI System Owner |
| Human oversight records | Evidence that designated human overseers exist; training completion records (anonymized); evidence of override capability testing; evidence that overseers hold the necessary competence and authority and receive the necessary support (Article 26(2)) | AI System Owner / Business Unit Owner |
| Deployer duty records | Where the organization is the deployer: evidence for each Article 26 duty that applies to it, under the conditions that [`ai/jurisdictions/annex-ai-european-union.md`](jurisdictions/annex-ai-european-union.md) lists (High-risk obligation chain). This includes use in accordance with the instructions for use (Article 26(1)); relevant and sufficiently representative input data, to the extent the organization controls it (Article 26(4)); logs under its control, kept as Article 26(6) requires (at least six months, unless other applicable law provides otherwise); as an employer, information to workers' representatives and affected workers before use at the workplace (Article 26(7)); and, for an Annex III system that makes or helps to make decisions about natural persons, information to those persons (Article 26(11)); where a data protection impact assessment is required, use of the information from the provider for it (Article 26(9)); and cooperation with the competent authorities (Article 26(12)) | AI System Owner / Business Unit Owner |
| Fundamental rights impact assessment (FRIA) | Completed FRIA where required per [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) Section 5.2 (Article 27(1) deployer test); evidence of Data Protection Officer review; notice of the results to the market surveillance authority with the filled-out template, unless exempt (Article 27(3)) | Data Protection Officer / AI System Owner |
| Incident register entries | Extract from the AI Incident Register for incidents involving this system in the preceding audit period | CISO |
| Post-market monitoring data | Monitoring plan; performance metrics including accuracy trend, drift metrics, and bias drift; alerts generated and resolved | AI System Owner |
| Conformity assessment records | EU AI Act Annex IV technical documentation; prior conformity assessment report if applicable | CISO / Legal |

### 4.2 Audit tier 2 (general-purpose): evidence requirements

Model card; system card; provider-published transparency and capability documentation; use case scope assessment; copyright and licensing records; incident register entries for the system for the preceding 18 months.

### 4.3 Audit tier 3 (standard) and audit tier 4 (low-risk): evidence requirements

AI System Register entry (current); model card if the system uses a trained model; access control configuration review output; incident log review for the system for the preceding audit period.

---

## 5. Internal audit process

### 5.1 Scoping

Internal Audit sets the scope and picks the team. At least four weeks before the audit commences, the Chief Audit Executive or, where there is none, the GRC Programme Manager confirms, in consultation with the relevant domain owners ([`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 6.1):

- The AI system(s) to be audited.
- The audit tier and applicable evidence requirements.
- The audit team composition (internal auditors; independent auditor for Audit Tier 1, who is a third party for a High-risk system, Section 2.3), and who does the technical part under Section 2.2.
- The audit period covered.
- The audit objectives and any specific focus areas identified from the previous audit, incident register, or post-market monitoring signals.

### 5.2 Pre-audit documentation review

The auditor conducts a desk-based review of all evidence items listed in Section 4. Gaps and deficiencies are logged in a pre-audit findings list and communicated to the AI System Owner. The AI System Owner has 10 business days to remediate or provide a written explanation for any gap before the on-site or technical review phase begins.

### 5.3 Technical review checklist

During the technical review phase, the auditor verifies:

- AI system configuration matches the system card description.
- Access controls are consistent with the principle of least privilege; privileged access is logged.
- Human oversight mechanism functions as documented; override capability is testable.
- Monitoring and alerting are active and alert thresholds are documented.
- AI-generated content labelling is implemented where required.
- Output validation controls are in place before downstream use.
- Security controls align with the AI Algorithmic Compliance Checklist ([`ai/checklist-ai-algorithmic-compliance.md`](checklist-ai-algorithmic-compliance.md)).

### 5.4 Human oversight observation

For Audit Tier 1 systems, the auditor conducts a structured observation of the human oversight process, confirming that designated overseers understand the system's limitations, are capable of interpreting outputs, and can exercise the override capability documented in the system card.

### 5.5 Bias re-assessment

At each audit of an Audit Tier 1 system, bias testing is re-run against the current production model. Results are compared, over the same evaluation items, with the baseline recorded in the training data provenance and original deployment documentation. Statistically significant increases in bias across protected characteristics are recorded as High findings. The comparison reports the measured difference and its uncertainty at the organization-set confidence level recorded before the evaluation runs ([`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md) Section 5.6). The threshold decision follows its Section 5.7: a result passes only when its whole reported uncertainty range lies on the passing side of the threshold. A result whose range straddles the threshold is inconclusive and must not be reported as a pass, even where a decision rule was recorded before the evaluation runs. As this framework's own additional requirement, the statistical test to be applied and the minimum sample size for the comparison are also recorded before the audit run.

### 5.6 Incident log review

The auditor reviews all AI Incident Register entries for the system covering the audit period, assessing whether:

- Incidents were classified correctly.
- Response timelines were met.
- Root cause analysis was completed.
- Corrective actions were implemented and verified.
- External reporting obligations were met where applicable.

---

## 6. ISO/IEC 42001:2023 certification roadmap

| Stage | Activity | Description |
|---|---|---|
| **Stage 1: Gap Assessment** | Gap assessment against ISO/IEC 42001:2023 | Conducted by a qualified assessor; outputs a gap report identifying missing policies, procedures, records, and governance structures |
| **Stage 2: AIMS Design** | AI management system (AIMS) design and documentation | Policies, procedures, registers, roles, and governance structures developed or updated to address gaps |
| **Stage 3: Stage 1 Audit** | Documentation review by certification body | External certification body reviews AIMS documentation for completeness and adequacy; issues a Stage 1 report identifying areas to address before Stage 2 |
| **Stage 4: Stage 2 Audit** | On-site or remote audit by certification body | Certification body verifies that the AIMS is implemented and operating effectively; interviews staff; reviews evidence; assesses conformity with ISO/IEC 42001:2023 |
| **Stage 5: Certification** | ISO/IEC 42001:2023 certificate issued | Issued upon satisfactory completion of Stage 2 audit; typically valid for three years subject to annual surveillance |
| **Stage 6: Annual Surveillance** | Annual surveillance audits | Certification body conducts annual surveillance to confirm ongoing conformity; findings are reported and remediated |
| **Stage 7: Recertification** | Three-year recertification audit | Full recertification audit every three years; scope may be broadened to include new AI systems or capabilities added since initial certification |

### 6.1 Certification body requirements (ISO/IEC 42006:2025)

Stages 3 to 7 are performed by an external certification body, whose competence and conduct are governed by ISO/IEC 42006:2025, which adds requirements to ISO/IEC 17021-1:2015 for bodies auditing and certifying an AI management system against ISO/IEC 42001:2023. When selecting and engaging a certification body, the organization confirms:

- **Impartiality and no consulting (ISO/IEC 42006:2025 §5.2.2).** The body must not have provided the organization consulting on AI, information security, data protection, or risk management, and must not have carried out the organization's internal audits; the internal-audit restriction cannot be circumvented by renaming the activity.
- **Auditor competence and qualification (§7.1.3, §7.2.2).** The audit team collectively must be competent across artificial intelligence, the audited activity, management systems, and auditing principles; individual auditors must meet the standard's education, workplace-experience, training, and prior-audit thresholds.
- **Audit time (Annex A, normative).** The body sets audit duration per the Annex A calculation (scaled by the number of persons in the AI life cycle and the AIMS role, and adjusted for regulatory frameworks, the number and risk of the AI systems, third-party agreements, and the Statement of Applicability control count); the total audit time cannot be reduced by reallocating it within the audit team. Surveillance is approximately one third, and recertification at least two thirds, of the initial audit time.
- **Two-stage initial audit (§9.3.2).** Stage 3 (documentation review) and Stage 4 (implementation audit) above correspond to the standard's stage 1 and stage 2; the body reviews the stage 1 report before proceeding to stage 2, and stage 2 confirms that the AIMS is effectively implemented and that the organization adheres to its own policies, objectives, and procedures.

An ISO/IEC 42001:2023 AIMS certificate issued under ISO/IEC 42006 is a management-system certification. It is distinct from, and does not substitute for, the EU AI Act per-system conformity assessment in Section 7, and the AIMS certificate does not authorize product, process, or service conformity labelling.

---

## 7. High-risk AI act conformity assessment

### 7.1 Self-assessment vs. third-party notified body

Under EU AI Act Art. 43, the conformity-assessment route for high-risk AI systems depends on the category. The first route below prevails over the other two:

- For AI systems covered by the Union harmonization legislation listed in Section A of Annex I, also where they fall within Annex III, the provider follows the conformity assessment procedure of that legislation (Article 43(3), as replaced by Regulation (EU) 2026/1744). The requirements of Chapter III, Section 2 are part of that assessment, the quality management system (Article 17) is also assessed, and points 3, 4.3, 4.4, and 4.5, the fifth paragraph of point 4.6, and point 5 of Annex VII apply. Article 43(3) also sets when a manufacturer may use a route without a third party.
- For AI systems in Annex III point 1 (biometrics), where the provider has applied the relevant harmonized standards or, where applicable, common specifications, the provider must choose either internal control (Annex VI) or an assessment involving a notified body (Annex VII), per Article 43(1). Notified-body assessment (Annex VII) is instead mandatory in any of the four Article 43(1) cases: the harmonized standards do not exist and common specifications are not available; the provider has not applied, or has applied only part of, the harmonized standard; applicable common specifications exist but have not been applied; or a harmonized standard has been published with a restriction, for the restricted part.
- For AI systems in Annex III points 2 to 8, internal control (Annex VI) is the default; the Commission may, by delegated act under Article 43(6), subject those categories to Annex VII assessment or parts of it.

Internal control (Annex VI, points 2 to 4) asks the provider to do three things: verify that its quality management system complies with Article 17; examine the technical documentation to assess whether the system complies with Chapter III, Section 2; and verify that the design and development process and the post-market monitoring (Article 72) are consistent with the technical documentation.

The EU AI Act duties in Sections 7 and 8 do not apply to systems that are high-risk under Article 6(1) and relate to products covered by the legislation listed in Section B of Annex I (Article 2(2), as replaced by Regulation (EU) 2026/1744). The controls that this framework sets on its own account still apply to them.

Where the organization acts as a deployer of a high-risk system rather than the provider, it relies on the provider's conformity assessment documentation, supplemented by its own deployer obligations assessment.

### 7.2 Documentation requirements: EU AI act annex IV

For high-risk AI systems where the organization is the provider, the technical documentation must contain, at a minimum, every element that Annex IV sets, as applicable to the system (Article 11(1), as amended by Regulation (EU) 2026/1744). Under the same provision, small and medium-sized enterprises, start-ups included, and small mid-cap enterprises may give these elements in a simplified manner. They then use the form that the Commission sets up for this. The list below is a summary and is not complete. It leaves out, for example, the cybersecurity measures (Annex IV, point 2(h)), relevant changes through the lifecycle (point 6), the list of harmonized standards applied (point 7), and the post-market monitoring plan (point 9):

- A general description of the AI system, its intended purpose, and the version.
- A description of the system's design, including model architecture, training methodology, and key design choices.
- A description of the training, validation, and testing data and procedures.
- A description of the risk management system applied throughout the lifecycle.
- A description of human oversight measures and their implementation.
- Performance metrics and results of validation and testing.
- A declaration of conformity.

The CISO is responsible for ensuring Annex IV documentation is maintained and updated following any substantial modification.

### 7.3 Registration in the EU database

EU AI Act Article 49 sets who registers what, and where:

- **Provider.** Before a high-risk system listed in Annex III is placed on the market or put into service, the provider or, where applicable, its authorized representative registers itself and the system in the EU database (Articles 49(1) and 71). The same applies to a system that the provider has concluded is not high-risk under Article 6(3) (Article 49(2)).
- **Public deployer.** Before it puts into service or uses a high-risk system listed in Annex III, a deployer that is a public authority or a Union institution, body, office, or agency, or a person acting on its behalf, registers itself, selects the system, and registers its use in the EU database (Article 49(3)). Where such an authority or body finds that a high-risk system it envisages using is not registered in the EU database, it does not use the system and informs the provider or the distributor (Article 26(8)).
- **Critical infrastructure.** High-risk systems referred to in Annex III, point 2 are registered at national level. Articles 49(1) and 49(3) do not apply to them (Article 49(5)).
- **Non-public section.** For high-risk systems referred to in Annex III, points 1, 6, and 7, in the areas of law enforcement, migration, asylum, and border control management, the registration is in a secure non-public section of the EU database (Article 49(4)).

The AI System Owner initiates and maintains each registration that the organization has to make, with Legal support. Article 26(8) applies from the dates in Section 8.2. The held texts do not settle whether Article 49 reaches a given system before those dates, so Legal confirms the position.

---

## 8. Post-market monitoring obligations

### 8.1 Monitoring plan

Each high-risk AI system in production must have a documented post-market monitoring plan. Where the organization is the provider, the plan is part of the Annex IV technical documentation, and the post-market monitoring system is based on it (Article 72(3), as replaced by Regulation (EU) 2026/1744). The plan specifies:

- Where the organization is the provider, how it actively and systematically collects, documents, and analyzes relevant data on the performance of the system throughout its lifetime, from deployers or other sources, to evaluate continuous compliance with Chapter III, Section 2. Where relevant, this includes an analysis of the interaction with other AI systems. It does not cover sensitive operational data of deployers that are law enforcement authorities (Article 72(2)).
- Performance metrics to be monitored (accuracy, precision, recall, F1, or task-appropriate equivalents).
- Drift detection thresholds for data drift and concept drift.
- Bias monitoring approach including protected characteristics monitored and alerting thresholds.
- Monitoring frequency and tooling.
- The responsible party for reviewing monitoring outputs.
- Escalation path when thresholds are breached.

### 8.2 Serious incident reporting

Where post-market monitoring or any other signal identifies a serious incident as defined under EU AI Act Art. 3(49), the following reporting timeline applies. Article 73 is in Chapter IX, which follows the general application date of 2 August 2026 (Article 113, second paragraph). The amended Article 113, third paragraph, point (c), defers only Chapter III, Sections 1 to 3 (except Article 6(5)): to 2 December 2027 for Article 6(2)/Annex III systems and to 2 August 2028 for Article 6(1)/Annex I systems. Article 73 binds providers of high-risk AI systems placed on the Union market, and the Article 6 classification rules are in the deferred Section 1. The held texts do not settle whether Article 73 reaches a given system before those dates, so Legal confirms the position, and until then the organization applies this timeline to every serious incident. The deployer's Article 26(5) notification, and its fallback to Article 73 when the provider cannot be reached, are Chapter III, Section 3 duties that apply from those dates; before then, deployer escalation is an organizational control.

Where the organization acts as a deployer of a high-risk AI system and identifies a serious incident, it immediately notifies first the provider, then the importer or distributor and the relevant market surveillance authorities under Article 26(5); the duty does not cover sensitive operational data of deployers that are law enforcement authorities (Article 26(5)); whether this also limits a fallback report made under Article 73 is not settled by the held text, and Legal confirms it. If the organization cannot reach the provider, the Article 73 procedure applies to it mutatis mutandis (Article 26(5)), and, as reasoning rather than express text, applying Article 73(1) mutatis mutandis (Article 26(5)), it reports, subject to the separate-entity case below, to the market surveillance authorities of the Member States where the incident occurred. Article 26(5) applies Article 73 without limiting it to particular paragraphs, so Article 73(10) also applies: where the high-risk AI system is a safety component of a device, or is itself a device, covered by Regulations (EU) 2017/745 and (EU) 2017/746, the organization's fallback notification is limited to the serious incidents referred to in Article 3, point (49)(c), and, subject to the separate-entity case below, is made to the national competent authority chosen for that purpose by the Member States where the incident occurred. For the same reason Article 73(9) also applies, although its condition concerns the provider: where the high-risk AI system is referred to in Annex III and is placed on the market or put into service by a provider subject to Union legislative instruments laying down reporting obligations equivalent to those set out in the EU AI Act, the organization's fallback notification is limited to the serious incidents referred to in Article 3, point (49)(c); Article 73(9) names no recipient, so the fallback report goes to the recipient set out in this paragraph, subject to the separate-entity case below. The Article 75(1a) route set out here names providers; Article 75(1) applies the AI Office's exclusive competence for supervision and enforcement to the deployers of the systems it lists "only when they are also the provider or form part of the same undertaking as the provider"; as reasoning, since Article 75(1a) names only providers, a deployer's fallback report follows Article 73 (Article 26(5)), subject to the separate-entity case below. Where the organization is itself the provider, it reports as provider on whichever provider route applies (for a high-risk AI system placed on the Union market and outside the AI Office's Article 75(1) competence, to the market surveillance authorities of the Member States where the incident occurred, Article 73(1), subject to the Article 73(10) and 73(9) limits below; for a system subject to the AI Office's competence under Article 75(1), to the AI Office by way of derogation from Article 73, with Article 73(2) to (9) applying mutatis mutandis and the AI Office promptly transmitting the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated, Article 75(1a)); where neither applies, for example a system it only puts into service for its own use outside the AI Office's Article 75(1) competence, Legal confirms the route. For a deployer of a system within the AI Office's Article 75(1) competence that is a separate entity in the provider's undertaking, the held texts do not state the recipient of a fallback report; Legal confirms it. Providers of high-risk AI systems placed on the Union market otherwise report to the market surveillance authorities of the Member States where the incident occurred (Article 73(1)), while, by way of derogation from Article 73, a provider of a high-risk AI system subject to the AI Office's competence under Article 75(1) reports any serious incident to the AI Office, with Article 73(2) to (9) applying mutatis mutandis (Article 75(1a)). The AI Office promptly transmits the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated. For providers of high-risk AI systems placed on the Union market that report under Article 73(1), where the high-risk AI system is a safety component of a device, or is itself a device, covered by Regulations (EU) 2017/745 and (EU) 2017/746, the notification is limited to the serious incidents referred to in Article 3, point (49)(c), and is made to the national competent authority chosen for that purpose by the Member States where the incident occurred (Article 73(10)). For providers of high-risk AI systems placed on the Union market that report under Article 73(1), where the system is referred to in Annex III and the provider placing it on the market or putting it into service is subject to Union legislative instruments laying down reporting obligations equivalent to those set out in the EU AI Act, the notification of serious incidents is limited to those referred to in Article 3, point (49)(c) (Article 73(9)); Article 73(9) names no recipient, so the report goes to the recipient that Article 73(1) or, where it applies, Article 73(10) names. Article 75(1a) applies Article 73(2) to (9) mutatis mutandis, so Article 73(9) also applies on the Article 75(1a) route, where the notification still goes to the AI Office. The recipient column distinguishes the provider and deployer routes:

| Incident Type | Reporting Deadline | Report Recipient (subject to the Article 73(10) and 73(9) limits in the note below the table) |
|---|---|---|
| Serious incident, general case (serious harm to a person's health; infringement of obligations under Union law protecting fundamental rights; serious harm to property or the environment) | Immediately after establishing a causal link, or its reasonable likelihood, and no later than 15 days of becoming aware, the period taking account of the severity of the serious incident (Art. 73(2)) | Provider of a high-risk AI system subject to the AI Office's competence under Article 75(1): AI Office, by way of derogation from Article 73, with Article 73(2) to (9) applying mutatis mutandis and the AI Office promptly transmitting the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated (Article 75(1a)); any other provider of a high-risk AI system placed on the Union market: market surveillance authorities of the Member States where the incident occurred (Article 73(1)). Deployer fallback, as reasoning (Article 73(1) applied mutatis mutandis by Article 26(5)): those market surveillance authorities (where the deployer is itself the provider, whichever provider route applies, or, where neither applies, the route Legal confirms; for a separate deployer in the provider's undertaking of a system within Article 75(1) competence, Legal confirms the recipient). |
| Widespread infringement, or a serious and irreversible disruption of the management or operation of critical infrastructure (Art. 3(49)(b)) | Immediately, and no later than 2 days of becoming aware (Art. 73(3)) | Provider of a high-risk AI system subject to the AI Office's competence under Article 75(1): AI Office, by way of derogation from Article 73, with Article 73(2) to (9) applying mutatis mutandis and the AI Office promptly transmitting the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated (Article 75(1a)); any other provider of a high-risk AI system placed on the Union market: market surveillance authorities of the Member States where the incident occurred (Article 73(1)). Deployer fallback, as reasoning (Article 73(1) applied mutatis mutandis by Article 26(5)): those market surveillance authorities (where the deployer is itself the provider, whichever provider route applies, or, where neither applies, the route Legal confirms; for a separate deployer in the provider's undertaking of a system within Article 75(1) competence, Legal confirms the recipient). |
| Death of a person | Immediately after establishing, or as soon as suspecting, a causal relationship, and no later than 10 days of becoming aware (Art. 73(4)) | Provider of a high-risk AI system subject to the AI Office's competence under Article 75(1): AI Office, by way of derogation from Article 73, with Article 73(2) to (9) applying mutatis mutandis and the AI Office promptly transmitting the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated (Article 75(1a)); any other provider of a high-risk AI system placed on the Union market: market surveillance authorities of the Member States where the incident occurred (Article 73(1)). Deployer fallback, as reasoning (Article 73(1) applied mutatis mutandis by Article 26(5)): those market surveillance authorities (where the deployer is itself the provider, whichever provider route applies, or, where neither applies, the route Legal confirms; for a separate deployer in the provider's undertaking of a system within Article 75(1) competence, Legal confirms the recipient). |
| Near-miss or significant malfunction that could lead to a serious incident if not addressed | Internal escalation without undue delay. A risk within the meaning of Article 79(1) is also reported outside the organization before any harm occurs, as "Risk before harm" below the table sets out. If the event develops into a serious incident, the rows above apply | If escalated to a serious incident: a provider of a high-risk AI system subject to the AI Office's competence under Article 75(1) reports to the AI Office, by way of derogation from Article 73, with Article 73(2) to (9) applying mutatis mutandis and the AI Office promptly transmitting the relevant information to the market surveillance authority of the Member State in whose territory the provider or its legal representative is situated (Article 75(1a)); any other provider of a high-risk AI system placed on the Union market reports to the market surveillance authorities of the Member States where it occurred (Article 73(1)); deployer fallback, as reasoning (Article 73(1) applied mutatis mutandis by Article 26(5)), reports to those market surveillance authorities (where the deployer is itself the provider, whichever provider route applies, or, where neither applies, the route Legal confirms; for a separate deployer in the provider's undertaking of a system within Article 75(1) competence, Legal confirms the recipient). |

For a high-risk AI system that is a safety component of a device, or is itself a device, covered by Regulations (EU) 2017/745 and (EU) 2017/746, Article 73(10) limits the provider's Article 73(1) route in the table and, as reasoning through Article 26(5) applying Article 73 mutatis mutandis, the deployer's fallback, as stated above: only Article 3, point (49)(c) incidents are notified, to the national competent authority chosen for that purpose by the Member States where the incident occurred (for a separate deployer in the provider's undertaking of a system within Article 75(1) competence, Legal confirms the recipient). For a high-risk AI system referred to in Annex III that is placed on the market or put into service by a provider subject to Union legislative instruments laying down reporting obligations equivalent to those set out in the EU AI Act, Article 73(9) limits the provider's Article 73(1) route and, because Article 75(1a) and Article 26(5) apply Article 73 as stated above, the provider's Article 75(1a) route and the deployer's fallback to Article 3, point (49)(c) incidents; Article 73(9) names no recipient, so the recipient column applies or, where Article 73(10) applies, the national competent authority it names, with the same separate-entity exception.

**Risk before harm.** Articles 20 and 26(5) set duties that do not wait for a serious incident. They are in Chapter III, Section 3 and apply from the dates stated above; the internal escalation in the last row of the table applies now.

- **As deployer.** Where the organization has reason to consider that use in accordance with the instructions may result in the high-risk AI system presenting a risk to health, safety, or fundamental rights within the meaning of Article 79(1), it informs the provider or distributor and the relevant market surveillance authority without undue delay, and suspends the use of the system (Article 26(5)). The duty does not cover sensitive operational data of deployers that are law enforcement authorities.
- **As provider.** Where the organization becomes aware that its high-risk AI system presents such a risk, it immediately investigates the causes, with the reporting deployer where applicable. It also immediately informs the market surveillance authorities competent for the system and, where applicable, the notified body that issued the certificate (Article 20(2)). Where it has reason to consider that the system is not in conformity with the EU AI Act, it immediately takes the corrective action and informs the parties that Article 20(1) names.

The CISO is responsible for preparing and submitting reports, in coordination with Legal. Reports are logged in the AI Incident Register. A report does not settle whether the system may stay in use: after a breach of a legal duty, "Breach of a legal duty" in Section 9.1 applies too.

Where timely reporting needs it, a first report may be incomplete, and a complete report follows (Article 73(5)). After it has reported a serious incident, the organization as provider investigates the incident and the system without delay, including a risk assessment and corrective action. It cooperates with the competent authorities and, where relevant, the notified body. It does not alter the system in a way that may affect a later evaluation of the causes before it has informed the competent authorities (Article 73(6)). Section 5 (Eradicate) of [`ai/plan-ai-incident-response.md`](plan-ai-incident-response.md) applies this rule, also where the organization reports as deployer because it cannot reach the provider.

### 8.3 Substantial modification

A substantial modification is a change after the system was placed on the market or put into service that the initial conformity assessment did not foresee or plan, and that affects compliance with Chapter III, Section 2 or modifies the intended purpose assessed (Article 3, point (23)). A change to the training data or model architecture can be one. A high-risk AI system that has already been subject to a conformity assessment procedure then undergoes a new one, also where the current deployer continues to use it (Article 43(4)). The CISO is responsible for starting it and must not replace it with a targeted assessment.

Where a notified body issued a Union technical documentation assessment certificate, the provider informs that body before it makes a change that could affect compliance or the intended purpose, and as soon as it learns that such a change has happened in another way. The notified body, not the organization, decides whether a new conformity assessment is required or a supplement to the certificate is enough (Annex VII, point 4.7).

---

## 9. Audit findings and CAPA integration

### 9.1 Findings classification

| Finding Classification | Definition | Required Response |
|---|---|---|
| **Critical** | A finding that indicates a high likelihood of serious harm to individuals, a breach of a mandatory regulatory obligation, or a systemic failure of a key control | Deployment must be suspended or human oversight significantly increased pending remediation; more human oversight does not replace a suspension, corrective action, or notice that Article 20 or Article 26(5) requires (Section 8.2, "Risk before harm"), or the stop in section 6A.1, row 1, of [`ai/procedure-ai-model-lifecycle-management.md`](procedure-ai-model-lifecycle-management.md), and is not enough after a breach of a legal duty (see "Breach of a legal duty" below the table); CAPA raised within 2 business days; remediation plan with target date approved as for a High finding; AIGC notified; a material compliance breach also goes to the Chief Compliance Officer and the Audit Committee within two business days ([`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md) Section 4.6.2) |
| **High** | A significant control gap or evidence of non-compliance that materially increases risk but does not require immediate suspension | CAPA raised within 2 business days; remediation plan with target date approved by the CISO, or, for a finding in an area of the CISO, as set out below the table; a remediation plan for a finding of any other class is approved in the same way; the AIGC sees each plan and can vote against it (its [charter](charter-ai-governance-council.md) says how, and what follows); progress reported to AIGC at next scheduled meeting |
| **Medium** | A control weakness or documentation deficiency that could lead to a higher finding if not addressed | CAPA raised within 10 business days; resolved within agreed timeline not exceeding 90 days |
| **Low** | An observation or improvement opportunity with limited risk impact | Noted in the audit report; assigned to AI System Owner for resolution within the time stated below the table |

**Names of the classes.** Auditors classify a finding by Section 7 of [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) ([`ai/procedure-ai-audit.md`](procedure-ai-audit.md) Section 4.1). Critical and High have the same names there; Medium here is its class Moderate, and Low here covers its classes Low and Observation. For its class Low, the 180 days of its Section 7.4 apply; for an Observation, a cure is optional (its Section 7.5). A finding that meets the definition of Critical in the table gets the response of that row, whatever its class there (Section 6.1 of the same procedure).

**Breach of a legal duty.** Where a finding of any class shows that a system in use does not meet a legal duty, or where it is in doubt whether a law forbids its use, the steps under "Legal conditions outside the score" in the [AI Algorithmic Compliance Checklist](checklist-ai-algorithmic-compliance.md) apply from the time of the finding. The AIGC and Legal decide that day whether the system is suspended. Without a decision by the end of the next working day, it is suspended. If they let it run until a set date, point 2 of those steps says when it stops. Where a law forbids the use, or this is in doubt, it is suspended at once. Accepting the risk changes none of these steps, does not move that date, and does not permit the use. The checklist gives the few exceptions that protect people, and "Scoring and disposition guidance" there covers prohibited systems.

**Finding in an area of the CISO.** The CISO never approves the remediation plan for a finding, whatever its class, in an area, process, or control that the CISO runs or is responsible for. Where such a finding calls for a remediation plan:

1. Internal Audit says in writing, for each point of the finding, whether the plan answers it. The time limit for this advice in [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 6.3 ("Area of the CISO") applies.
2. The CISO's superior then approves the plan with its target date, or sends it back. An approval against the advice of Internal Audit needs written reasons.
3. A risk that remains is recorded in the AI risk register ([`ai/register-ai-risk.md`](register-ai-risk.md)).
4. If the superior is involved in the finding, for example because the superior took the decision that the finding is about, the next level above decides. If there is no such level, or the CISO has no superior, the body that oversees audits decides: the Board Audit Committee or, where there is none, the board or its equivalent ([`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 2.3 b). The CISO takes no part in that decision.

The advice, the decision, and the reasons are kept in the CAPA record. A later change of the plan or its target date goes through the same steps. The person or body that decides then takes the place of whoever approves the change under [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 6.3: the CISO for a Critical finding, the GRC Programme Manager for the others. The ceiling on extensions in its Section 6.3.1 stays. If the AIGC votes against the plan, its [charter](charter-ai-governance-council.md) says who answers and who reviews refused and undecided points. No suspension or other urgent measure waits for the approval.

### 9.2 CAPA process

Each finding classified as Critical, High, or Medium generates a formal CAPA record. The CAPA record documents:

- The finding, including the control or requirement that was not met.
- Root cause analysis.
- Proposed corrective action and target completion date.
- Responsible owner.
- Verification method: how Internal Audit will confirm, with objective evidence, that the corrective action has been implemented and is effective, before the GRC Programme Manager closes the CAPA ([`ai/procedure-ai-audit.md`](procedure-ai-audit.md) Section 6.5; [`compliance/standard-internal-audit.md`](../compliance/standard-internal-audit.md) Section 6.9), and how the effect is validated within 90 days of implementation ([`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 7.5).

CAPAs are tracked in the organization's CAPA management system and reviewed at each AIGC quarterly meeting. Overdue CAPAs follow [`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 9.1: Critical and High ones are escalated to the CISO (for security and privacy domains; in an area of the CISO, to the CISO's superior) or the relevant domain executive, then to the Enterprise Risk Committee.

---

## 10. Framework alignment

| Framework / Standard | Relevant Requirements | Section Addressed |
|---|---|---|
| ISO/IEC 42001:2023 §9.2.1-9.2.2 | Internal audit programme; audit criteria, scope, frequency, and methods | 3, 5 |
| ISO/IEC 42001:2023 §9.3.2 | Inputs to the management review of the AIMS, such as audit results, incidents, and performance data; this page holds no management review | 2.1, 8 |
| ISO/IEC 42006:2025 §5.2, §7.1.2-7.1.3, §9.1.4, §9.3.2 | Requirements for bodies certifying an AIMS: impartiality and no consulting, auditor competence and qualification, audit time, two-stage certification audit | 6.1 |
| EU AI Act Chapter IX | Post-market monitoring; serious incident reporting; market surveillance | 7, 8 |
| NIST AI RMF 1.0: MEASURE 1.1, 2.9, 2.11 | Metrics and methods for assessing AI risk; bias and fairness evaluation; explainability | 4, 5.5 |
| NIST AI RMF 1.0: MANAGE 1.2, 1.4, 4.1, 4.3 | Risk treatment; incident response; CAPA; residual risk documentation | 9 |
| CSA AICM v1.1 A&A-01 through A&A-06 | Audit and assurance controls: independent assessments, risk-based planning, compliance verification | 3, 4, 5 |

---

**End of Document**
