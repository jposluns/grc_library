# AI Evaluation Procedure

**Document Title:** AI Evaluation Procedure\
**Document Type:** Procedure\
**Version:** 1.2.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`ai/charter-ai-governance-council.md`](charter-ai-governance-council.md), [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md), [`ai/framework-ai-model-documentation-and-transparency.md`](framework-ai-model-documentation-and-transparency.md), [`ai/procedure-ai-model-lifecycle-management.md`](procedure-ai-model-lifecycle-management.md), [`security/policy-acceptance-into-service.md`](../security/policy-acceptance-into-service.md), [`ai/procedure-foundation-model-lifecycle.md`](procedure-foundation-model-lifecycle.md), [`ai/framework-ai-assurance-evidence.md`](framework-ai-assurance-evidence.md), [`ai/procedure-ai-system-impact-assessment.md`](procedure-ai-system-impact-assessment.md), [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material AI framework or regulatory change\
**Repository Path:** [`ai/procedure-ai-evaluation.md`](procedure-ai-evaluation.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## Purpose

This procedure defines the process for evaluating AI systems before initial deployment, after significant changes, and at scheduled review intervals. AI evaluation provides the evidence base for deployment approval, ongoing governance, and risk management decisions made by the AI Governance Council.

---

## Scope

Applies to all AI systems under consideration for deployment, as well as deployed AI systems undergoing major retraining or scope changes. Includes both internally developed models and third-party AI solutions.

---

## Roles and responsibilities

| Role | Responsibility |
| --- | --- |
| **AI Governance Council (AIGC)** | Reviews evaluation outcomes; approves or rejects High-risk AI deployments. |
| **AI System Owner** | Commissions evaluation; provides system access and documentation. |
| **AI Development / Data Science Teams** | Execute technical evaluation activities, except the security tests of a High-risk system. |
| **Independent security tester** | Produces the security evidence for a High-risk system, with technical skills relevant to it (section 5, item 4, of the [AI Assurance Evidence Framework](framework-ai-assurance-evidence.md)). |
| **CISO** | Reviews security evaluation outcomes. |
| **Data Protection Officer (DPO)** | Reviews privacy evaluation outcomes. |

---

## 1. Evaluation triggers

An AI evaluation is required when:

| Trigger | Evaluation Scope |
| --- | --- |
| New AI system proposed for deployment | Full evaluation |
| Any model retraining, whatever the share of changed data (section 5.2 of the [AI Model Lifecycle Management Procedure](procedure-ai-model-lifecycle-management.md) asks for the same testing as before deployment) | Full evaluation |
| New version of the model from its provider | Evaluation of the new version, compared with the current one over the same items, before it is used (Step 6 of the [Foundation Model Lifecycle Procedure](procedure-foundation-model-lifecycle.md)) |
| Deployment scope expansion (new use case or affected population) | Full evaluation |
| AI incident with material impact | Targeted evaluation of affected capability |
| Scheduled annual review | Abbreviated evaluation (performance and bias checks) |
| Regulatory or framework change affecting the system | Targeted compliance evaluation |

---

## 2. Evaluation dimensions

### 2.1 Technical performance

- Evaluate accuracy, precision, recall, F1, or relevant task-specific metrics against defined thresholds.
- Test on a held-out evaluation dataset representative of the deployment population.
- Evaluate performance consistency across input subgroups.
- Document performance degradation conditions and edge cases.
- Apply the AI quality-evaluation methods of ISO/IEC TS 25058:2024 §6.2 (metamorphic testing, benchmarking, scenario and simulated-environment testing, field trials, and a back-testing phase on a held-out dataset); a residual error rate is expected and may trade off against robustness and performance efficiency (ISO/IEC 25059:2023 §5.4).
- Report each quantitative result with the Section 5.6 reporting elements of [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md) required for the system's risk tier: the uncertainty statement (sample size, an uncertainty measure at the organization-set confidence level recorded before the evaluation runs, and the derivation method), the number of items for each subgroup (a subgroup that is too small is recorded as not measured, not as passed), run counts for non-deterministic systems, a paired comparison over the same items for any claim that one version is better or no worse than another, the contamination record, evaluator agreement where applicable, and the external validity statement, which says how the test conditions differ from the use in practice.

### 2.2 Fairness and bias

- Evaluate fairness with one or more ISO/IEC TR 24027:2021 Clause 7 metrics selected for the context: demographic parity (§7.5), equalized odds (§7.3), equality of opportunity (§7.4), or predictive equality (§7.6), across relevant protected groups.
- Quantify bias magnitude; compare against acceptable threshold.
- Validate effectiveness of bias mitigation techniques applied during training.
- Document residual bias with risk acceptance rationale.

### 2.3 Explainability

- Validate that explanations are generated for a representative sample of outputs.
- Assess explanation quality: are explanations meaningful to the intended audience (NIST IR 8312 §2.2)?
- Assess explanation accuracy (the explanation reflects the actual reason for the output, distinct from decision accuracy) and declare the model's knowledge limits (its operating conditions and the confidence threshold below which it should abstain or defer), per NIST IR 8312 §2.3 and §2.4.
- For High-risk systems: confirm explanation methodology meets applicable EU AI Act requirements and the organization's documented explainability criteria supporting ISO/IEC 42001:2023.

### 2.4 Security

- Adversarial robustness: test resistance to the NIST AI 100-2e2025 attack classes (for predictive AI, evasion, poisoning, and privacy attacks including model extraction; for generative AI, supply-chain poisoning, direct prompting, and indirect prompt injection), evaluating the model's ability to maintain functional correctness under adversarial and invalid inputs (ISO/IEC 25059:2023 §5.5).
- For generative AI: test for prompt injection, data leakage, and hallucination risks.
- Validate output filtering and guardrails where applicable.
- Confirm integration security: authentication, authorization, and API security controls.

### 2.5 Privacy

- Confirm personal data processing scope matches declared purpose.
- Validate data minimization and anonymization techniques.
- Assess re-identification risk for model outputs involving personal data.
- Confirm consent or legal basis for personal data used in training and inference.

### 2.6 Compliance

- Verify alignment with applicable regulations: GDPR, EU AI Act, U.S. state and municipal laws on AI (section 7.5 of the [AI Compliance Policy](policy-ai-compliance.md)), and the current Canadian AI instruments, among them the Treasury Board Directive on Automated Decision-Making (binding on federal institutions subject to the Policy on Service and Digital and on agents of Parliament, Directive sections 8.1 and 8.3, for systems in use, developed or procured after 1 April 2020, that make administrative decisions or related assessments about clients, or help to make them, sections 1.2 and 5 and Appendix A; for older systems, see section 7.2 of the [AI Compliance Policy](policy-ai-compliance.md)), the voluntary federal Code of Conduct on Generative AI, and, since 1 January 2026, section 8.4 of the Ontario Employment Standards Act, 2000, with O. Reg. 476/24. Under it, an employer with 25 or more employees on the day of the posting, as a rule counted together with associated or related businesses under section 4 of that act, must say in a public posting for a job to be performed in Ontario, or partly outside it where that part continues the work in Ontario, that it uses AI to screen, assess, or select applicants; for conditions and exceptions, such as employment under federal jurisdiction, see section 3 of that act and the [Canada annex](jurisdictions/annex-ai-canada.md). AIDA lapsed and is not in force.
- Confirm the organizational AI risk classification is current and accurate.
- Validate that required documentation (Model Card, AI-IA) is complete.

---

## 3. Evaluation process

### Step 1: Evaluation planning (5 business days before evaluation)

- Define evaluation scope, timeline, and responsible parties.
- Confirm test data, evaluation tooling, and access requirements.
- Notify AIGC of upcoming evaluation.

### Step 2: Technical evaluation (per agreed timeline)

- Execute all evaluation dimensions defined in Section 2.
- Document results with supporting evidence (test outputs, logs, screenshots).

### Step 3: Draft evaluation report (within 5 business days of evaluation completion)

Report includes:
- Executive summary.
- Scores for each evaluation dimension, each carrying the Section 5.6 reporting elements of the testing standard required for the system's risk tier, including the uncertainty statement (sample size, uncertainty measure, derivation method), the subgroup sizes, any paired comparison, and the external validity statement where the tier requires them.
- Pass, fail, or inconclusive status against defined thresholds; a result whose uncertainty range straddles its threshold is inconclusive and must not be reported as a pass (testing standard Section 5.7).
- Identified risks and recommended mitigations.
- Overall recommendation: Deploy / Deploy with conditions / Do not deploy.

### Step 4: AI governance council review

- Evaluation report submitted to AIGC for review.
- AIGC reviews within 10 business days for High-risk systems.
- AIGC issues approval, conditional approval, or rejection.
- An inconclusive result (testing standard Section 5.7) may proceed to conditional approval only with a recorded rationale and recorded conditions; otherwise the AIGC returns it for further evaluation.

### Step 5: Deployment or remediation

- Approved systems proceed through the Acceptance Into Service Policy.
- Conditionally approved systems address specified conditions before deployment.
- Rejected systems require material changes and full re-evaluation. "Material" is defined by the Material change thresholds table in [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md).

---

## 4. Evaluation report retention

Evaluation reports are retained in the compliance repository per the [Records Data Retention Schedule](../governance/register-data-retention-schedule.md), which is the single source of truth for the applicable retention floor (including the EU AI Act keeping period, where it applies, for a report that forms part of a high-risk AI system's Article 11 and Annex IV technical documentation).

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 42001:2023 | §8: Operation | AI system evaluation and deployment |
| ISO/IEC 42005:2025 | AI system impact assessment | Risk and bias evaluation |
| ISO/IEC TS 25058:2024 | §5 evaluation methodology; §6.2 functional test methods | AI quality-evaluation methods (Section 2.1) |
| ISO/IEC 25059:2023 | §5.4 functional correctness; §5.5 robustness | AI system quality model (Sections 2.1, 2.4) |
| NIST IR 8312 | §2.2 to §2.4 explainability principles | Explanation accuracy and knowledge limits (Section 2.3) |
| ISO/IEC TR 24027:2021 | Clause 7 fairness metrics | Fairness and bias evaluation (Section 2.2) |
| EU AI Act (2024) | Article 9: Risk Management System | Evaluation obligations for high-risk AI |
| NIST AI RMF 1.0 (2023) | MAP function; §5.3 MEASURE function narrative (performance assessment with associated measures of uncertainty and formalized reporting of results) | AI evaluation methodology and uncertainty reporting (Sections 2.1, 3) |
| OWASP LLM Top 10 | LLM-specific vulnerabilities | Generative AI security evaluation |

---

**End of Document**
