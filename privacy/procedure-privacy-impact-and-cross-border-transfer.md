# Privacy Impact and Cross-Border Transfer Procedure

**Document Title:** Privacy Impact and Cross-Border Transfer Procedure\
**Document Type:** Procedure\
**Version:** 3.3.1\
**Date:** 2027-01-01\
**Owner:** Data Protection Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`privacy/policy-privacy-and-data-governance.md`](policy-privacy-and-data-governance.md), [`privacy/template-dpia.md`](template-dpia.md), [`privacy/template-transfer-impact-assessment.md`](template-transfer-impact-assessment.md), [`ai/standard-ai-security-and-risk.md`](../ai/standard-ai-security-and-risk.md), [`security/policy-information-security.md`](../security/policy-information-security.md), [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`governance/register-role-authority.md`](../governance/register-role-authority.md), [`governance/policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md), [`privacy/annex-privacy-jurisdiction-index.md`](annex-privacy-jurisdiction-index.md), [`privacy/register-cross-border-data-flow.md`](register-cross-border-data-flow.md), [`privacy/jurisdictions/annex-privacy-china.md`](jurisdictions/annex-privacy-china.md), [`privacy/jurisdictions/annex-privacy-european-union.md`](jurisdictions/annex-privacy-european-union.md)\
**Classification:** Public\
**Category:** Privacy\
**Review Frequency:** Annual and upon material privacy, regulatory, or AI governance change\
**Repository Path:** [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](procedure-privacy-impact-and-cross-border-transfer.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This procedure defines the process for conducting Privacy Impact Assessments (PIAs), AI Impact Assessments (AI-IAs), and Cross-Border Data Transfer Assessments to identify, evaluate, and mitigate privacy and data protection risks associated with data processing activities, including AI training and inference operations.

---

## Scope

1. Applies to all projects, systems, products, and services that process personal data, sensitive data, or AI-related datasets.
2. Covers new or modified processing activities; AI model development, training, or inference affecting individuals' rights; and any transfer of data across national or regional boundaries.
3. Includes data from all regions where the organization operates (EU, Canada, US, China, Brazil, and APAC).

---

## Governance and accountability

| Role | Responsibility |
|---|---|
| Executive Committee | Accountable for PIAs and cross-border transfer reviews that comply with global privacy laws. |
| CIO | Carries out this work; the CIO's team prepares the PIAs and the transfer assessments; approves in writing a transfer to a jurisdiction that lacks adequate protection (Step 5.1). |
| Data Protection Officer (DPO) | Advises on PIAs and cross-border transfer reviews and checks that they are completed in compliance with global privacy laws. |
| CISO | Ensures that technical and organizational measures are implemented to mitigate identified risks. |
| AIGC | Reviews AI-related impact assessments for ethical, transparency, and accountability alignment. |
| Enterprise Risk Committee (ERC) | Oversight forum for high-risk processing activities; reviews escalations and monitors residual-risk acceptance decisions taken by the Executive Committee. |

High-risk processing activities require DPO review. Where the residual risk remains high or critical, or the DPO advises against the data use, the Executive Committee decides, with a written reason (Step 5.1). It accepts a risk per the canonical chain in [`governance/policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md).

---

## Procedure

### Step 1: Initiation

**Trigger events:**

- New system or product launch.
- Major changes to processing, purpose, or data categories.
- Introduction of AI or ML components.
- Expansion of processing to new jurisdictions.

The Project Owner must notify the DPO before data collection or processing begins. Where the processing is subject to GDPR (or an equivalent regime), the Project Owner must work through the Article 35(1) trigger checklist and the EDPB WP248 nine-criteria framework set out in Section 1 and Section 2 of [`privacy/template-dpia.md`](template-dpia.md) before concluding whether a DPIA is required. Where a law listed under "Triggers in other laws" in Section 1 of that template applies to the processing, the Project Owner must also complete the rows for that law; most of these triggers apply even where no high risk is likely.

---

### Step 2: Scoping and data mapping

Identify and document:

- Types of personal or sensitive data processed.
- Data sources, collection methods, and intended uses.
- Storage locations and data flows including cross-border transfers.
- Stakeholders, processors, and sub-processors.

---

### Step 3: Risk identification and evaluation

Evaluate risks to data subjects:

- Unauthorized access, disclosure, modification, loss, or misuse.
- Assess likelihood and impact using the organization's risk criteria, defined in line with ISO 31000:2018 clause 6.3.4.

For AI systems, identify risks related to:

- Bias and model opacity.
- Data poisoning.
- Cross-border AI model export or data residency violations.

Assign risk level: **Low**, **Medium**, **High**, or **Critical**.

---

### Step 4: Control selection and mitigation

Define and implement:

- Data minimization, pseudonymization, encryption, RBAC, and privacy-by-design features.

For cross-border transfers, first apply the originating jurisdiction's own pre-transfer requirements, then select and run the destination regime's operational sequence. Transfer legality is governed by the originating jurisdiction as well as the destination, and an originating jurisdiction can impose mandatory pre-transfer gates that are independent of the destination mechanism: for example, Quebec Law 25 (s. 17) requires, before any communication of personal information outside Quebec, a privacy impact assessment establishing that the information would receive adequate protection and a written agreement reflecting that assessment; and India's Digital Personal Data Protection Act (s. 16) with the 2025 Rules requires that any transfer meet the conditions the Central Government may specify on making personal data available to a foreign State or its agencies (rule 15), and that a Significant Data Fiduciary keep Central-Government-specified personal data and its traffic data within India (rule 13(4)). Identify every originating jurisdiction, apply its transfer gates through the applicable [jurisdiction annex](annex-privacy-jurisdiction-index.md) and the [cross-border transfer register](register-cross-border-data-flow.md), and only then select and run the destination regime's operational sequence. The European Union (GDPR Chapter V and Schrems II) and China (PIPL) sequences are detailed below. For a destination without a dedicated sequence, use an EU adequacy framework where one applies, or Standard Contractual Clauses (SCCs) or APEC CBPR as the baseline, supplemented by a transfer risk assessment.

**For transfers from China (PIPL Articles 38 to 40).**

PIPL governs outbound transfer of personal information from China through a three-mechanism gate (Article 38), a separate-consent requirement (Article 39), and special obligations for Critical Information Infrastructure Operators and processors handling personal information at regulated quantities (Article 40). The CAC **Provisions on Promoting and Regulating the Cross-Border Flow of Data** (effective 22 March 2024) revised thresholds and introduced safe-harbor exemptions; the workflow below reflects the post-March-2024 regime. Consult [`privacy/jurisdictions/annex-privacy-china.md`](jurisdictions/annex-privacy-china.md) for the authoritative thresholds and amendments. Cybersecurity Law article numbers in this procedure follow the amended numbering in force 1 January 2026, under the NPC Standing Committee amending decision of 28 October 2025.

**Step A: PIPL applicability and CIIO status assessment.**

| Trigger | Determination |
|---|---|
| Is the controller (handler) a Critical Information Infrastructure Operator (CIIO)? Answer on the controller's confirmed CIIO status: the Cybersecurity Law does not say who identifies a particular operator as a CIIO (Cybersecurity Law Article 33; see Step D) | Yes / No |
| Does the transfer involve "important data" under the Data Security Law (DSL)? | Yes / No |
| Number of individuals whose non-sensitive personal information goes abroad, cumulative from 1 January of the current year | Count |
| Number of individuals whose sensitive personal information goes abroad, cumulative from 1 January of the current year | Count |
| Is it necessary to send the personal information abroad on one of these grounds (Article 5(1) to (3) of the 2024 Provisions): to conclude or perform a contract to which the individual is a party; for cross-border HR management of employees under lawfully formulated labour rules and lawfully concluded collective contracts; or in an emergency, to protect the life, health, or property of a natural person? | Yes / No, with the ground and its evidence |

The controller's confirmed CIIO status (Step A; Cybersecurity Law Article 33) OR "important data" presence forces the CAC Security Assessment mechanism regardless of volume, unless an exemption in Articles 3 to 6 of the 2024 Provisions applies (Article 7 of those Provisions). No Article 5 exemption covers important data, and the volume exemption (Article 5(4)) does not cover a CIIO. **CIIO, the organization's own rule:** Whether a CIIO may use any of these exemptions is a question for a lawyer for Chinese law: ask one now. Until the lawyer has answered, a CIIO uses none of them and passes the full CAC Security Assessment for every transfer of personal information or important data.

**Step B: Mechanism selection (PIPL Article 38).** Select the lowest-burden applicable mechanism. A transfer that meets any condition of the CAC Security Assessment row needs that assessment, also where it meets the Standard Contract row too, unless Articles 3 to 6 of the 2024 Provisions provide otherwise (Articles 7 and 8 of those Provisions). All volumes in the table are numbers of individuals, cumulative from 1 January of the current year; its article numbers are those of the 2024 Provisions. For details, and for the duties that apply whatever the mechanism, see [Cross-border transfer mechanisms in the China annex](jurisdictions/annex-privacy-china.md#cross-border-transfer-mechanisms):

| Volume / category | Required mechanism |
|---|---|
| Safe-harbor (CAC 2024 Provisions): below 100,000 non-sensitive in calendar year, no sensitive, non-CIIO, no important data | No formal mechanism required; document the safe-harbor analysis and the controller's PIA |
| Safe-harbor (Article 5(1) to (3)): transfer necessary on a contract, HR, or emergency ground in Step A, no important data; not for a CIIO (Step A) | No formal mechanism required; document the ground, why the transfer is necessary, and the controller's PIA |
| Other exemptions: data from activities such as international trade, transport, academic cooperation, manufacturing, or marketing, with no personal information or important data (Article 3); personal information collected abroad and only processed in China, with no personal information or important data from China added (Article 4); data outside the negative list of a pilot free trade zone, sent by a handler in that zone (Article 6); for a CIIO, see Step A | No formal mechanism required; document the exemption and, for personal information, the controller's PIA |
| No exemption above and no condition of the CAC Security Assessment row met: 100,000 to fewer than 1,000,000 non-sensitive in calendar year (non-CIIO), OR sensitive personal information of fewer than 10,000 individuals in calendar year (non-CIIO) | **PIPL Standard Contract** signed with recipient + filing of signed contract and PIA with provincial-level CAC |
| 1,000,000 or more non-sensitive in calendar year (non-CIIO), OR sensitive personal information of 10,000 or more individuals in calendar year, OR any transfer of personal information or important data by a CIIO, OR any transfer of "important data", in each case with no exemption above (a CIIO uses none: Step A) | **CAC Security Assessment** (mandatory); 3-year validity per 2024 Provisions |
| Same cases as the Standard Contract row | **Third-party certification** by a recognized professional institution (alternative to the Standard Contract, not to the CAC Security Assessment; Article 8) |

**Step C: PIPL Article 39 separate consent.** Independent of the mechanism in Step B, and also for an exempt transfer (Article 10 of the 2024 Provisions), the controller must notify each data subject and obtain their **separate, informed consent** before the cross-border transfer. The notice and the consent record must include:

1. The name and contact details of the overseas recipient.
2. The purposes and methods of the processing.
3. The categories of personal information being transferred.
4. The methods and procedures by which the data subject may exercise PIPL rights against the overseas recipient.
5. The fact that the data subject has the right to withdraw consent at any time (the right itself is in Article 15).

Article 39 consent is **separate** from any general processing consent under Article 13; bundling fails the Article 39 standard.

Whether data may leave before the person has consented where a life is in danger is a question for a lawyer for Chinese law: ask one now. Until the lawyer has answered, no data leaves before the consent.

**Step D: PIPL Article 40 CIIO and regulated-quantity obligations.** Where the controller is a CIIO or processes personal information at regulated quantities:

| Obligation | Source |
|---|---|
| Personal information must be stored within the territory of the People's Republic of China by default | Article 40 sentence 1 |
| Outbound transfer is permitted only where truly necessary and after passing a CAC security assessment, unless laws, administrative regulations, or CAC provisions (such as Articles 3 to 6 of the 2024 Provisions) waive the assessment; the organization's own rule for a CIIO stands in Step A | Article 40 sentence 2 |
| For any controller: where a treaty or agreement that China has concluded or joined sets conditions for the transfer, those conditions may be followed | Article 38 paragraph 2 |

The Cybersecurity Law of China leaves the specific scope of, and the security protection measures for, critical information infrastructure to the State Council (关键信息基础设施的具体范围和安全保护办法由国务院制定, Cybersecurity Law Article 33; English rendering of the Chinese text, which is authoritative) and does not say who identifies a particular operator as a CIIO, so the controller confirms its CIIO status directly before relying on any non-CIIO threshold or exemption in Step B. The 2024 Provisions do not exempt CIIOs from Article 40's domestic-storage default.

**Step E: PIA for the transfer.** Regardless of mechanism, conduct a personal-information impact assessment (PIPL Article 55) before the transfer. The PIA documents the lawful basis, the purposes, the categories, the volumes, the recipient's protection measures, and the risk to the data subject. The PIA is part of the Standard Contract filing under Step B and is retained for at least 3 years (PIPL Article 56).

**Step F: Documentation and re-assessment.**

| Requirement | Cadence |
|---|---|
| Maintain the chosen mechanism's evidence (security-assessment report, signed Standard Contract, certification, or safe-harbor analysis) | Throughout the transfer |
| Re-assess the volume thresholds | At least quarterly (volumes accumulate from 1 January of the current year; threshold crossings trigger mechanism upgrade) |
| Extend or re-conduct the security assessment | Where nothing requires a new assessment, apply for an extension within the 60 working days before the 3-year validity expires (Article 9 of the 2024 Provisions); re-conduct on material change to processing |
| Where a data security incident has occurred or may occur in the transfer, take remedial measures and report to the CAC office at provincial level or above and to the other competent departments (Article 11 of the 2024 Provisions; for other incident duties, see the China annex). For a personal data breach, the DPO sends the report, as section 2.3 of the [Data Protection and Privacy Breach Response Procedure](procedure-data-protection-and-privacy-breach-response.md) sets. For an incident without personal data, the CISO sends it, and Legal Counsel approves the text (note 4 in section 6.1 of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md)) | Promptly |
| Update Article 39 consent | On material change to recipient, purpose, method, or categories |
| Cross-reference China annex | On amendments to PIPL, DSL, or CAC implementing regulations |

**Step G: Coordinated triggers across regimes.** Where the same transfer is also subject to GDPR (e.g., the data is also EU-subject data flowing through a China branch), the GDPR Chapter V mechanisms (Articles 44-49) apply in parallel; the strictest applicable regime governs. Where the transfer triggers Article 36 prior consultation, follow Step 5.2 below in addition to the PIPL mechanism.

**For transfers from the European Union (GDPR Chapter V, Articles 44 to 49; Schrems II, CJEU Case C-311/18, judgment of 16 July 2020).**

GDPR Chapter V permits a transfer of personal data to a third country only under an adequacy decision, an appropriate-safeguard tool, or a narrow derogation. The Schrems II judgment held that an appropriate-safeguard tool, such as Standard Contractual Clauses, is lawful only where the destination's law and practice afford protection essentially equivalent to that guaranteed within the European Union, assessed case by case and backed by supplementary measures where the tool alone is insufficient; where essential equivalence cannot be achieved, the transfer is suspended. The sequence below runs that assessment through the shipped [Transfer Impact Assessment template](template-transfer-impact-assessment.md) (which encodes the six-step methodology) and the [EU jurisdiction annex](jurisdictions/annex-privacy-european-union.md) transfer-mechanism inventory; it references both rather than restating either.

**Step EU-1: Transfer-tool selection (GDPR Chapter V ladder).** Select the lowest-burden lawful tool for the destination, in order:

| Order | Tool | Condition |
|---|---|---|
| 1 | Adequacy decision (Article 45) | The destination is covered by a current EU adequacy decision; no further transfer safeguard is required. Confirm the destination's adequacy status is in force at transfer time against the [EU annex adequacy list](jurisdictions/annex-privacy-european-union.md), since adequacy decisions are adopted, amended, and can be invalidated. |
| 2 | Appropriate safeguards (Article 46) plus a TIA | No adequacy decision: use the 2021 European Commission Standard Contractual Clauses, or Article 47 Binding Corporate Rules for intra-group transfers, and complete a Transfer Impact Assessment (Step EU-2). |
| 3 | Derogation (Article 49) | Only as a narrow, non-routine last resort (explicit consent, contract performance, legal claims, and the other Article 49 grounds); not a standing transfer mechanism. |

**Step EU-2: Run the Schrems II six-step assessment via the TIA.** Where an Article 46 tool is used, complete [Transfer Impact Assessment template](template-transfer-impact-assessment.md) Sections 1 to 7: map the transfer and identify the tool, assess the destination's law and government-access practice against the essential-equivalence standard, select supplementary measures, take the procedural steps, re-evaluate at the defined cadence, and record the outcome. The procedure references the TIA sections by number rather than restating them.

**Step EU-3: Supplementary-measures selection.** Where the destination's law or government-access regime would undermine the Article 46 tool, select supplementary measures per TIA Section 4: technical (for example strong encryption with keys held in the European Economic Area, or pseudonymization where re-identification requires information kept in the European Economic Area), contractual, and organizational. Record the conclusion on whether essential equivalence is achieved with the measures in place.

**Step EU-4: Suspend-or-notify.** Where essential equivalence cannot be achieved even with supplementary measures, do not proceed: pause or suspend the transfer (the TIA Section 7 verdict), and notify or consult the competent supervisory authority where the GDPR requires it. This is the Schrems II hard stop that a bare Standard-Contractual-Clauses posture omits.

**Step EU-5: Re-assessment triggers.** Re-run the Transfer Impact Assessment on any of: a change to the destination's adequacy status (adoption, amendment, or invalidation of an adequacy decision); a material change to the destination's law or government-access practice; a change to the transfer tool (for example a new European Commission Standard Contractual Clauses decision); and the TIA Section 6 periodic re-evaluation cadence.

For EU transfers involving AI systems:

- Document compliance with EU Data Act (Regulation (EU) 2023/2854) data-sharing and access obligations (the Act governs obligations on data holders for fair access and use; it does not impose general "export requirements"). For a provider of data processing services, such as a cloud provider, also document the measures against access by governments outside the EU to non-personal data held in the EU, and against its transfer to them, where that would conflict with the law of the EU or of the Member State concerned (Article 32; see the [EU Data Act Annex](../compliance/annex-eu-data-act.md)).

---

### Step 5: Consultation and approval

This step has **two distinct pathways**: an internal governance pathway and a regulatory pathway. The pathways may apply independently or in combination; the regulatory pathway is mandatory when its trigger criteria are met and is NOT substituted by the internal pathway.

#### Step 5.1: Internal escalation pathway (organization governance)

- The DPO reviews all completed PIAs and transfer assessments. The DPO's advice is always recorded.
- Whoever is responsible for the data use approves its assessment, except where the Executive Committee decides (last point).
- For AI systems or high-risk processing, the AIGC conducts additional review per ISO/IEC 42005:2025. For a high-risk AI system under the EU AI Act, this review also looks at three points: the technical documentation (Annex IV), as far as the organization has it; whether the DPIA uses the information that the provider gives under Article 13 (Article 26(9)); and whether a fundamental rights impact assessment is due (Article 27; see the [Integrated AI and Privacy Assessment Procedure](../ai/procedure-integrated-ai-and-privacy-assessment.md)).
- A transfer to a jurisdiction that lacks adequate protection starts only with additional safeguards and the written approval of the CIO (section 4.6 of the [Privacy and Data Governance Policy](policy-privacy-and-data-governance.md)). The CIO's team prepares the transfer assessment and the safeguards for this approval, and the DPO checks them. The CIO gives or refuses the approval in writing. Where the Executive Committee decides (last point), its decision takes the place of this approval.
- If residual risk remains **high** or **critical**, or the DPO advises against the data use, the DPO provides a written advisory opinion and the Executive Committee decides before go-live, with a written reason. Accepting a high or critical residual risk also needs Legal Counsel sign-off (the ERC monitors the escalation).

This is the organization's internal governance check. It is necessary but not sufficient where the Article 36 regulatory pathway in Step 5.2 also applies.

#### Step 5.2: GDPR Article 36 prior consultation with the supervisory authority (regulatory)

**Trigger.** Article 36(1) requires the controller to consult the supervisory authority prior to processing where a DPIA conducted under Article 35 indicates that the processing would result in a **high risk to the rights and freedoms of natural persons in the absence of measures taken by the controller to mitigate the risk**. In operational terms, if the DPIA's *residual* risk after the controller's planned mitigations remains **high** or **critical**, Article 36 prior consultation is mandatory before processing begins. The level Critical is this procedure's own; for Article 36, it counts as a high risk.

The Article 36 trigger is distinct from the internal Step 5.1 trigger. The internal trigger is the organization's risk-appetite threshold for executive escalation; the Article 36 trigger is the regulatory threshold for supervisory-authority consultation. A processing activity may trigger one, the other, or both.

**Consultation content (Article 36(3)).** The consultation packet provided to the supervisory authority must include:

| Item | Article 36(3) reference |
|---|---|
| Responsibilities of the controller, joint controllers, and processors (in particular within a group of undertakings) | (a) |
| The purposes and means of the intended processing | (b) |
| The measures and safeguards provided to protect the rights and freedoms of data subjects | (c) |
| Where applicable, the contact details of the DPO | (d) |
| The DPIA report itself | (e) |
| Any other information requested by the supervisory authority | (f) |

**Timeline (Article 36(2)).** The supervisory authority must provide written advice where it is of the opinion that the intended processing would infringe the GDPR, in particular where the controller has insufficiently identified or mitigated the risk. It does so within **up to 8 weeks** of receipt of the consultation request. The period may be extended by **6 weeks**, taking into account the complexity of the intended processing; the supervisory authority must inform the controller of any extension within **1 month** of receipt of the request, with the reasons for the delay. These periods may be suspended until the supervisory authority has obtained the information that it asked for. The GDPR does not say that silence is an approval. **During the consultation period, the controller must not commence the processing.**

**Supervisory authority powers.** Where the supervisory authority is of the opinion that the intended processing would infringe the GDPR, it must give the written advice above, and may also use any of its powers in Article 58 (for example warnings, orders, processing bans, fines).

**Interaction with the internal escalation pathway (Step 5.1).** The order of operations for a processing activity that triggers both pathways:

1. DPIA complete with residual-risk assessment.
2. Where residual risk is high or critical, the DPO initiates Article 36 prior consultation with the lead supervisory authority (per the one-stop-shop mechanism for cross-border processing, or with each affected supervisory authority for processing not subject to the one-stop-shop).
3. Where the supervisory authority finds that the processing would infringe the GDPR, it responds with written advice, and with corrective measures where it uses them, within the Article 36(2) timeline.
4. Controller adjusts the processing per the supervisory authority's response, or decides to abandon the processing.
5. Internal Executive Committee acceptance of the adjusted processing for go-live (Step 5.1).

The Article 36 pathway is regulatory and external; the internal escalation pathway is governance and organizational. Both must be cleared before processing with a high or critical residual risk begins.

**Non-EU equivalents.** Other jurisdictions have analogous prior-consultation regimes; consult the per-jurisdiction triggers and timelines in [`privacy/annex-privacy-jurisdiction-index.md`](annex-privacy-jurisdiction-index.md). Notable example: UK GDPR Article 36 (the post-Brexit retained prior-consultation provision). Most non-EU regimes rely on impact-assessment duties rather than a mandatory prior-consultation step: under LGPD Article 38 the ANPD may require a data-protection impact report (RIPD) on the controller's processing operations, and under Article 10, paragraph 3, it may ask for one where the processing is based on legitimate interest; PIPL Article 55 requires an internal personal-information protection impact assessment before sensitive personal information is handled, personal information is used for automated decision-making, its handling is entrusted to another party, it is provided to another handler or made public, it is provided abroad, or it is handled in any other way with a major influence on individuals' rights and interests (PIPL's cross-border transfer mechanisms, including the CAC security assessment, sit in Articles 38 to 40). The trigger thresholds, content requirements, and timelines vary by regime.

#### Step 5.3: Documentation requirements

Both pathways must be evidenced. Records retained per Step 6:

| Pathway | Required records |
|---|---|
| Step 5.1 (internal escalation) | For every assessment, the DPO's advice and the approval of whoever is responsible for the data use, or the decision of the Executive Committee. Where the Executive Committee decides, also: ERC meeting minutes recording the processing with a high or critical residual risk; the DPO's written advisory opinion; the written reason for the decision; for an accepted high or critical risk, the Legal Counsel sign-off memo and the acceptance signature by the Executive Committee; for a transfer to a jurisdiction that lacks adequate protection, the written approval of the CIO or the decision of the Executive Committee |
| Step 5.2 (Article 36 prior consultation) | Article 36(3) consultation packet as sent to the supervisory authority; supervisory authority's written response (advice or corrective measures); the controller's response to the supervisory authority (adjustments made or decision to abandon); evidence of adjustment to processing prior to go-live |

---

### Step 6: Record keeping and documentation

Maintain in the compliance repository:

- Completed PIA/AI-IA report. Where the assessment is a GDPR Article 35 DPIA, use [`privacy/template-dpia.md`](template-dpia.md) for the structural shape, including the Article 35(7) content checklist.
- Data flow diagrams and jurisdiction maps.
- Cross-border transfer assessment logs.
- Mitigation plan and residual risk summary.
- Approvals and sign-off documentation.

All records retained for a minimum of **7 years, or 5 years after the associated system's decommission, whichever is longer** (matching the retention schedule register, [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md)).

---

### Step 7: Review and update

PIAs are reviewed:

- Annually.
- Upon significant change to processing or system configuration.
- Upon introduction of new jurisdictions or AI models.

Cross-border transfer records follow the cadence of the [Cross-Border Data Flow Register](register-cross-border-data-flow.md#register-governance): event-driven updates on each change trigger it names and a full review quarterly, with each quarterly and out-of-cycle review entered in its review log (see its Register governance section).

---

## Children's data protection

Processing of children's personal data requires enhanced safeguards including verifiable parental consent and restricted access controls. AI models trained on data from minors must be clearly segregated and subject to periodic bias and risk reviews. Marketing and profiling using children's data is prohibited unless expressly authorized by applicable law. There is one exception to the ban on profiling: behaviour may be used to find out how old a user is, where "Estimation from behaviour" under [Age assurance in the Children's Data Framework](framework-childrens-data.md#age-assurance) allows it. It serves only to find the age: nothing else is learned from these data. They are deleted once the age is settled. Nothing of them is kept but the estimated age, with one exception: a legal hold. Data under a legal hold are kept until Legal Counsel releases the hold in writing, and are used for nothing else. Local law can be stricter, so Legal Counsel first confirms in writing which law governs, as that section sets out.

---

## Framework alignment

| Requirement | Reference |
|---|---|
| Privacy Impact Assessment Requirements | ISO/IEC 27701:2025 Annex A.1.2.6 |
| Data Protection Impact Assessments | GDPR Article 35 |
| Technical Documentation of High-Risk AI Systems | EU AI Act Annex IV |
| Use of the Provider's Information for the DPIA (Article 26(9)) | EU AI Act |
| Fundamental Rights Impact Assessment (Article 27) | EU AI Act |
| AI and automated-decision impact obligations (Canada) | Treasury Board Directive on Automated Decision-Making, section 6.1 (Algorithmic Impact Assessment; federal institutions subject to the Policy on Service and Digital and agents of Parliament); Quebec Law 25 (CQLR c. P-39.1) sections 3.3 and 12.1 (private sector) |
| Privacy Impact and Risk Assessment Control | CSA CCM v4.1 DSP-09 |
| Cross-Border Data Transfer Control | CSA CCM v4.1 DSP-10 |
| AI Impact Assessment | ISO/IEC 42005:2025 |

---

**End of Document**
