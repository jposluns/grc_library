# AI Risk Register

**Document Title:** AI Risk Register\
**Document Type:** Register\
**Version:** 1.2.0\
**Date:** 2026-12-31\
**Owner:** GRC Programme Manager\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/charter-ai-governance-council.md`](charter-ai-governance-council.md), [`ai/procedure-ai-model-lifecycle-management.md`](procedure-ai-model-lifecycle-management.md), [`risk/procedure-risk-assessment-methodology.md`](../risk/procedure-risk-assessment-methodology.md), [`compliance/procedure-capa.md`](../compliance/procedure-capa.md), [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md), [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md), [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Quarterly and upon material AI system change or incident\
**Repository Path:** [`ai/register-ai-risk.md`](register-ai-risk.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This register defines the schema, governance, and representative risk entries for the AI Risk Register. The AI Risk Register is the central record of identified risks associated with AI systems deployed or under development by the organization. It supports the AI Governance Council's risk oversight function and feeds into the enterprise risk management process.

---

## Register schema

Each AI risk entry must contain the following fields:

| Field | Description |
| --- | --- |
| **Risk ID** | Unique identifier (format: AIR-YYYY-NNN) |
| **AI System** | Name and version of the affected AI system |
| **AI System Risk Classification** | Organizational AI risk classification of the affected AI system (Minimal / Limited / High / Unacceptable), as recorded in the Risk Classification field of the AI System Register, per the organizational AI risk taxonomy ([`ai/charter-ai-governance-council.md`](charter-ai-governance-council.md)) and its EU AI Act mapping in [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md) |
| **Risk Category** | Bias / Explainability / Security / Privacy / Safety / Performance / Compliance / Governance / Environmental and Sustainability |
| **Risk Description** | Clear statement of the risk event and its potential consequences |
| **Threat Source** | Technical failure / Human error / External threat / Regulatory change |
| **Affected Stakeholders** | Internal users / Customers / Other persons whom the outputs affect / Regulators / Third parties |
| **Inherent Likelihood** | 1 (Very Low) to 5 (Very High) |
| **Inherent Impact** | 1 (Negligible) to 5 (Catastrophic) |
| **Inherent Risk Score** | Likelihood × Impact |
| **AI Risk Modifiers** | Each risk modifier applied from the AI-specific dimensions, with its rationale, per the "AI risk assessment dimensions" and "Composite AI risk score" sections of [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md) |
| **Composite AI Risk Score** | min(25, (Likelihood + L-modifiers) × (Impact + I-modifiers)), per the "Composite AI risk score" section of [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md) |
| **Current Controls** | Description of controls currently in place |
| **Control Effectiveness** | Strong / Adequate / Weak / Untested, per [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md) Section 7.1 |
| **Likelihood (Residual)** | Score 1 to 5, per [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md) Section 7.1 |
| **Impact (Residual)** | Score 1 to 5, per [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md) Section 7.1 |
| **Residual Risk Score** | Calculated residual score after controls |
| **Risk Rating** | Low / Medium / High / Critical |
| **Treatment Option** | Avoid / Mitigate / Transfer / Accept / Exploit / Enhance |
| **Treatment Plan** | Actions to be taken, owner, and due date |
| **Treatment Status** | Pending / In Progress / Complete: the workflow state of the Treatment Option's execution, independent of the Status field, per [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md) Section 7.1 |
| **Risk Acceptance Decision** | Where a risk acceptance decision is made, that decision, documented in the register as [`risk/procedure-risk-assessment-methodology.md`](../risk/procedure-risk-assessment-methodology.md) Section 6.3 states; High and Critical acceptances require Executive Committee or Board Risk Committee approval (for a Critical acceptance, or its formally delegated executive risk authority), per the acceptance-authority chain that Section 6.3 names; the ERC reviews and recommends per its authority, as Section 6.3 states |
| **Risk Owner** | Role title of responsible party |
| **Status** | Open / Closed |
| **Review Date** | Date of next scheduled review |

---

## Risk categories

A register entry carried into the enterprise risk register is entered there under the AI category or the cluster-mapped category, per the AI risk taxonomy table and the "Integration with AI governance" section of [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md). The AI Risk Cluster column names the annex cluster whose description names the same risk, in whole or in part: the Privacy and Regulatory and Legal cluster descriptions name narrower risks than the Privacy and Compliance categories, so for those two categories the mapping covers only the risks those descriptions name; where it says "None named", the annex names no cluster for that category.

| Category | Description | AI Risk Cluster |
| --- | --- | --- |
| **Bias** | AI model outputs are unfairly influenced by protected characteristics or unrepresentative training data | Bias and Fairness |
| **Explainability** | AI decision-making cannot be sufficiently explained to affected individuals or regulators | Transparency and Explainability |
| **Security** | AI system is vulnerable to adversarial attacks, model extraction, prompt injection, or data poisoning | Security and Adversarial |
| **Privacy** | AI system processes or exposes personal data beyond declared purpose or in violation of privacy laws | Privacy |
| **Safety** | AI system behaviour, especially an action-capable or autonomous system, endangers human life, health, physical safety, property, or the environment (ISO/IEC 23894:2023 A.10; NIST AI RMF 1.0 Safe characteristic) | None named |
| **Performance** | AI model accuracy degrades to the point of causing operational or compliance failures | Technical Failure |
| **Compliance** | AI system fails to meet applicable regulatory requirements (EU AI Act, GDPR, the Treasury Board Directive on Automated Decision-Making, etc.) | Regulatory and Legal |
| **Governance** | AI system lacks adequate documentation, oversight, or lifecycle controls | None named |
| **Environmental and Sustainability** | The energy, carbon, and water footprint of training or operating the AI system imposes a material environmental cost that is not measured or weighed (ISO/IEC 23894:2023 A.5) | None named |

---

## Representative risk entries

The following entries represent the baseline risk register template. Each score is a Composite AI Risk Score: the AI risk modifiers of [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md) are added to likelihood and impact, for the Inherent Score and the Residual Score alike, and the product is capped at 25. The Rating is the [`risk/procedure-risk-assessment-methodology.md`](../risk/procedure-risk-assessment-methodology.md) Section 5.1 band of that Residual Score. The modifiers in the table follow from the words of each entry alone; an actual entry takes the modifiers of its own system, with the rationale for each, and can score higher or lower. Actual operational entries are maintained in the GRC platform and are updated quarterly by the GRC Programme Manager.

| Risk ID | AI System | Category | Risk Description | AI Risk Modifiers (L likelihood, I impact) | Inherent Score | Residual Score | Rating | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AIR-2026-001 | All deployed AI systems | Governance | AI systems lack complete model documentation, preventing regulatory audit | None named by the entry | 4×3=12 | 4×2=8 | Medium | Open |
| AIR-2026-002 | Decision-support AI | Bias | Automated recommendations exhibit demographic disparity due to unrepresentative training data | I +2: hard to reverse, such as a refused credit | 3×6=18 | 3×4=12 | High | Open |
| AIR-2026-003 | Generative AI tools | Security | Prompt injection attacks manipulate AI outputs or extract confidential training data | L +1: confidential data in training | 5×4=20 | 5×2=10 | High | Open |
| AIR-2026-004 | Decision-support AI | Explainability | Where AI produces solely automated decisions with legal or similarly significant effects for customers, the meaningful information about the logic involved required by GDPR Articles 13(2)(f), 14(2)(g), and 15(1)(h) is not provided, and the Article 22 protections (the right not to be subject to such a decision, with safeguards on its limited exceptions) are not met | L +3 and I +3: solely automated; I +2: hard to reverse; L +1: personal data | 7×8=56, capped at 25 | 7×7=49, capped at 25 | Critical | Open |
| AIR-2026-005 | All AI systems | Compliance | AI systems classified as High-risk under EU AI Act are not fully compliant with Annex IV documentation requirements | None named by the entry | 3×4=12 | 3×3=9 | Medium | Open |
| AIR-2026-006 | ML/prediction models | Performance | Model performance drift causes incorrect outputs over time without detection | None named by the entry | 3×3=9 | 3×1=3 | Low | Open |
| AIR-2026-007 | Third-party AI | Governance | Third-party AI embedded in procured software lacks transparency on training data or decision logic | None named by the entry | 4×3=12 | 4×2=8 | Medium | Open |
| AIR-2026-008 | Action-capable AI | Safety | An autonomous or action-capable AI system takes an irreversible action endangering safety, property, or the environment without adequate human determination | L +3 and I +3: acts without human oversight; I +3: irreversible | 7×10=70, capped at 25 | 7×8=56, capped at 25 | Critical | Open |
| AIR-2026-009 | Foundation and large models | Environmental and Sustainability | Training and high-volume inference impose a material energy, carbon, and water footprint that is not measured or weighed | None named by the entry | 2×3=6 | 2×2=4 | Low | Open |

---

## Governance and accountability

The AI Risk Register is reviewed quarterly by the GRC Programme Manager and presented to the AI Governance Council at its quarterly meeting.

High and Critical risks are reviewed monthly by the Risk Owner ([`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md) Section 8.1). High and Critical risks are handled by the Risk Owner per the risk tolerance matrix in [`risk/procedure-risk-assessment-methodology.md`](../risk/procedure-risk-assessment-methodology.md) Section 5.1, which sets ERC escalation for a Critical risk only. A Critical risk is treated immediately and escalated to the ERC within five business days of identification ([`risk/procedure-risk-assessment-methodology.md`](../risk/procedure-risk-assessment-methodology.md) Section 5.1; [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md) Section 8.2), and a High risk is treated, with corrective action required within 90 days ([`risk/procedure-risk-assessment-methodology.md`](../risk/procedure-risk-assessment-methodology.md) Section 5.1).

Every Tier 2 and Tier 3 AI system must have entries in this register, and AI risks rated High or Critical must be in the enterprise risk register, entered under the AI category or the cluster-mapped category per the annex's AI risk taxonomy table, with the AI Flag set either way, as the "Integration with AI governance" section of [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md) requires.

Risk treatment actions are tracked in the CAPA Register with defined owners and due dates. Control gaps identified during periodic risk assessment or residual risk reviews enter the CAPA process through its "Risk register reviews" source ([`compliance/procedure-capa.md`](../compliance/procedure-capa.md) Section 1.2), and the CAPA's Risk Level is set by that procedure's Section 5 classification.

The register is updated within 5 business days of any:
- New AI system deployment.
- Material change to an existing AI system.
- AI-related security or compliance incident.
- Material regulatory development affecting AI governance.

The Risk Owner also updates the register within 5 business days of any unscheduled AI risk review that an event listed in the "AI risk review triggers" section of [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md) starts.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 42001:2023 | §6.1: Actions to address risks and opportunities; §8.2: AI risk assessment; §8.3: AI risk treatment | AI risk identification and treatment |
| ISO/IEC 42001:2023 | §9: Performance Evaluation | AI risk monitoring |
| EU AI Act (2024) | Article 9: Risk Management System | Risk management system in relation to high-risk AI systems; it binds the provider (Article 16, point (a); section 5.5 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)), and for a deployer this register is a rule of this library |
| NIST AI RMF 1.0 (2023) | MAP and MEASURE functions; trustworthiness characteristics (including Safe) | AI risk mapping, measurement, and risk-category coverage |
| ISO/IEC 23894:2023 | Annex A (informative), Objectives (11: A.2 to A.12, including A.5 Environmental impact and A.10 Safety) | Risk-category coverage |
| NIST IR 8312 | Four principles of explainable AI | Explainability category |
| NIST SP 1270 | Systemic, statistical, and human bias | Bias category |
| NIST IR 8596 (Cyber AI Profile), Initial Preliminary Draft (DRAFT-WATCH) | CSF 2.0-organized profile; three focus areas (Secure, Defend, Thwart) | Emerging NIST AI-security profile; draft-watch see-also only, re-point to a normative citation on finalization |
| OWASP Top 10 for Agentic Applications (2026) | ASI01-ASI10 | Agentic-AI risk taxonomy (agent goal hijack, tool misuse, identity and privilege abuse, agentic supply chain, unexpected code execution, memory and context poisoning, insecure inter-agent communication, cascading failures, human-agent trust exploitation, rogue agents); risk-category coverage for agentic systems |
| ISO/IEC TR 24027:2021 | Clause 6: Sources of unwanted bias in AI systems; Clause 7: Assessment of bias and fairness in AI systems | Bias category |
| ISO 31000:2018 | Risk Management Guidelines | Enterprise risk register methodology |

---

**End of Document**
