# AI System Impact Assessment Procedure

**Document Title:** AI System Impact Assessment Procedure\
**Document Type:** Procedure\
**Version:** 1.2.0\
**Date:** 2026-12-31\
**Owner:** AI Risk Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md), [`ai/template-ai-system-register.md`](template-ai-system-register.md), [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](../supply-chain/framework-supplier-and-cloud-governance.md), [`governance/procedure-continuous-improvement-register.md`](../governance/procedure-continuous-improvement-register.md), [`resilience/plan-it-disaster-recovery.md`](../resilience/plan-it-disaster-recovery.md), [`privacy/template-dpia.md`](../privacy/template-dpia.md), [`privacy/register-automated-decision-making.md`](../privacy/register-automated-decision-making.md), [`ai/procedure-integrated-ai-and-privacy-assessment.md`](procedure-integrated-ai-and-privacy-assessment.md), [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** 6 to 12 months and upon material AI risk or regulatory change\
**Repository Path:** [`ai/procedure-ai-system-impact-assessment.md`](procedure-ai-system-impact-assessment.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure defines a reusable method for assessing AI system impacts before approval, deployment, material change, expanded use, supplier onboarding, or retirement.

The assessment focuses on data lifecycle risk, security risk, privacy risk, operational impact, supplier dependency, human oversight, residual risk, and evidence sufficiency.

---

## Trigger events

An AI impact assessment is required when:

1. A new AI system is proposed.
2. An existing system adds AI capability.
3. A model, dataset, retrieval source, tool, integration, supplier, or operating context materially changes.
4. Sensitive or personal data is introduced.
5. The system is used in a regulated, high-impact, safety-relevant, financial, employment, security, legal, or customer-affecting process.
6. External users, customers, partners, or suppliers interact with the system.
7. The system can trigger actions, transactions, workflow changes, access changes, or operational decisions.
8. The system is retired and data, logs, model endpoints, retrieval stores, or supplier commitments require closure.

---

## Procedure

### Step 1: Register the system

Create or update the AI System Register entry with:

- System name using a generic or internal-safe identifier.
- Business purpose.
- System owner.
- Data owner.
- Supplier owner where applicable.
- Lifecycle status.
- Intended users.
- Deployment model.
- Data categories.
- Initial impact level.

### Step 2: Define the use case

Document:

- Intended use.
- Prohibited use.
- Output consumers.
- Decision impact.
- Human oversight model.
- Automation level.
- Criticality.
- Failure consequences.

### Step 3: Assess data lifecycle

Evaluate each lifecycle stage:

| Stage | Assessment Questions |
| --- | --- |
| Collection | What data is collected, from whom, under what authority, and for what purpose? |
| Annotation | Are labels, classifications, or human judgements controlled and quality-checked? |
| Storage | Where is data stored, who can access it, and how is it protected? |
| Processing | What transformations, embeddings, retrieval indexes, or derived datasets are created? |
| Training or Fine-Tuning | Is data used to train, fine-tune, improve, or adapt a model? |
| Retrieval | What stores, documents, databases, or memory sources can be retrieved? |
| Inference | What data is submitted in prompts, files, API requests, or context windows? |
| Monitoring | What prompts, outputs, logs, traces, feedback, or evaluation records are retained? |
| Retention | How long is each data class retained, and why? |
| Deletion | Can data, embeddings, logs, and supplier-held copies be deleted or rendered inaccessible? |

Document the dataset's data quality per ISO/IEC 42005:2025 Clause 6.4.3: which data-quality characteristics apply to the context; the data-quality requirements that are met; the plans for those not yet met; the use of a data-quality life cycle in development; and the approved use of the dataset by appropriate interested parties. The measurable targets, the acceptance criteria, and the readiness sign-off gate are owned by the [AI Data Quality and Readiness Validation Standard](standard-ai-data-quality-and-readiness-validation.md).

### Step 4: Assess threats and control exposure

Assess exposure to:

- Prompt injection.
- Indirect prompt injection.
- Unsafe tool use.
- Data poisoning.
- Retrieval leakage.
- Training data leakage.
- Model inversion.
- Membership inference.
- Cross-user or cross-tenant data exposure.
- Unauthorized model or dataset extraction.
- Shadow AI bypass.
- Excessive agency or automation.
- Supplier failure or terms change.

### Step 5: Assess privacy and legal context

Determine whether the system processes personal data, sensitive data, regulated data, employee data, customer data, confidential business data, or data subject to retention, transfer, or deletion obligations.

Record whether review is required from privacy, legal, compliance, labour, sector regulatory, procurement, or information security roles.

Where personal data is processed, route to the privacy-side instruments through the [Integrated AI and Privacy Assessment Procedure](procedure-integrated-ai-and-privacy-assessment.md): record the activity in the [automated decision-making register](../privacy/register-automated-decision-making.md) where any of its "Triggers for registration" is met (a decision with legal or similarly significant effect that is automated solely or for a substantial part; a category that authorities treat as high-risk, such as lending, employment, insurance, or access to essential services; a high-risk class under EU AI Act Annex III; or a decision of the Data Protection Officer), complete a privacy impact assessment for each new system, each major change, and each training of a model (section 4.5 of the [Privacy and Data Governance Policy](../privacy/policy-privacy-and-data-governance.md)), and complete a [DPIA](../privacy/template-dpia.md) on top where the Article 35 trigger is met.

Whether or not personal data is processed, check for every high-risk AI system if the EU AI Act asks for a fundamental rights impact assessment (FRIA). The test is in Article 27(1) and section 5.2 of the [AI Compliance Policy](policy-ai-compliance.md): it turns on who deploys the system and for what use. Where the test is met, the FRIA is complete before the system is deployed; section 5 of the policy gives the dates from which Article 27 applies, and section 5.2 the earlier date for real-time remote biometric identification by law enforcement. The FRIA does not substitute for the DPIA, and, under Article 27(4) as replaced by Regulation (EU) 2026/1744, the deployer may cross-reference the DPIA in the FRIA.

### Step 6: Assess supplier and external service dependency

For externally operated services, document:

- Provider role.
- Hosting location and data residency where known.
- Training or improvement use of submitted data.
- Retention commitments.
- Subprocessor or subcontractor exposure.
- Incident notification commitments.
- Audit or assurance evidence.
- Deletion capability.
- Exit capability.
- Availability and continuity commitments.

### Step 7: Assign impact level

Assign an impact level using criteria such as:

| Impact level | Description |
| --- | --- |
| Low | Limited internal use, low sensitivity data, no material decision impact, no external exposure. |
| Moderate | Business process support, controlled internal users, moderate sensitivity data, human review available. |
| High | Sensitive data, external users, regulated context, material business or individual impact, supplier dependency, or tool execution. |
| Critical | Safety, rights, access, employment, financial, security, legal, regulatory, or critical service impact with limited tolerance for failure. |

Score the impact operationally along the axes of the Canada Treasury Board Algorithmic Impact Assessment (AIA), whose Directive on Automated Decision-Making (in force since 2019, with updated requirements phased in over a 24 June 2025 to 24 June 2026 compliance transition that has since ended) grades an automated decision into four impact levels. Assess, for each of five impact areas, the impact on: the rights and freedoms of individuals; their equality, dignity, privacy, and autonomy; their health and well-being; their economic interests; and the ongoing sustainability of an environmental ecosystem. Assess the reversibility of the impacts (reversible, likely reversible, difficult to reverse, irreversible) and their duration (brief, lasting months, lasting years, perpetual). The composite yields a Treasury Board AIA impact level, which this procedure aligns to its own impact level:

| Treasury Board AIA impact level | Character (severity, reversibility, duration) | This procedure's impact level |
| --- | --- | --- |
| Level I | Little to no, easily reversible, brief impacts | Low |
| Level II | Moderate, likely reversible, short-term impacts | Moderate |
| Level III | High, difficult to reverse, potentially ongoing impacts | High |
| Level IV | Very high, irreversible, perpetual impacts | Critical |

Where this procedure's impact level and the Treasury Board AIA impact level differ, the higher of the two governs. ISO/IEC 42005:2025 §5.7 informs this impact-level approach: it directs an organization to define its own impact thresholds and impact scales for sensitive and restricted uses (it does not prescribe a fixed set of levels). The four-level model and its area, reversibility, and duration axes are the Treasury Board AIA's.

### Step 8: Define required controls

Define required controls for:

- Access control.
- Data minimization.
- Logging.
- Encryption.
- Prompt and retrieval controls.
- Tool permissions.
- Human oversight.
- Supplier controls.
- Testing.
- Monitoring.
- Incident response.
- Decommissioning.

### Step 9: Approve or reject

The approving authority must decide one of the following:

- Approved for use.
- Approved with conditions.
- Approved for pilot only.
- Deferred pending remediation.
- Rejected.
- Retired.

Approval must record residual risk, required conditions, control owner, review date, and exception reference where applicable.

### Step 10: Maintain evidence

Retain the assessment, approvals, test results, control evidence, supplier evidence, monitoring records, incident records, and decommissioning records according to defined retention rules. Monitor and review the assessment on the review cadence in the metadata block and when the system's functionality, scope, or risk materially changes, consistent with ISO/IEC 42005:2025 §5.12.

---

## Harms and benefits analysis

Assess both the harmful and the beneficial impacts of the AI system, not only its threats. This both-directions analysis complements Step 4 (threats and control exposure) and feeds the Step 7 impact scoring and the Step 8 control requirements. It follows the harms-and-benefits taxonomy of ISO/IEC 42005:2025 Annex C (informative), which groups reasonably foreseeable impacts under five objectives; for each, consider the potential harms and the potential benefits to every relevant interested party (individuals, groups, and society):

- **Accountability**: oversight of significant adverse impacts; fitness for purpose; data governance; human oversight and control.
- **Transparency and explainability**: explainability of the AI system; communication to relevant interested parties; disclosure that a person is interacting with an AI system.
- **Fairness**: consistency of the quality of service across groups; allocation of opportunity; minimization of stereotyping and demeaning representation.
- **Reliability**: handling of failures and remediations; monitoring, feedback, and evaluation.
- **Security and privacy**: privacy protection and compliance with legal obligations and policies; system security and compliance with legal obligations and policies.

Record the material harms and benefits identified under each objective and carry them into the Step 7 impact scoring and the Step 8 control requirements.

---

## Roles and responsibilities

- **AI Governance Lead** coordinates and performs the assessment steps (Steps 1 to 10), drawing on the system owner and relevant subject-matter contributors for the evidence each step depends on.
- **System owner** supplies the AI system register entry, the data-lifecycle assessment, and the control and supplier evidence the steps rely on, and owns the resulting control requirements and residual-risk items.
- **Approving authority** makes the Step 9 decision (approve, approve with conditions, pilot, defer, reject, or retire). For high-impact systems or unresolved high residual risk, the decision escalates to the **AI Governance Council**. Accepting a High or Critical risk also needs the approval of the Executive Committee or the Board Risk Committee, as section 6.3 of the [Risk Assessment Methodology Procedure](../risk/procedure-risk-assessment-methodology.md) sets.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 42005:2025 | §6.3: AI system information | System registration and use-case definition (Steps 1 to 2) |
| ISO/IEC 42005:2025 | §6.4: Data information and quality | Data-lifecycle assessment (Step 3) |
| ISO/IEC 42005:2025 | §5.7: Thresholds and impact scales | Impact-level approach (Step 7) |
| ISO/IEC 42005:2025 | Annex C: Harms and benefits taxonomy | Harms and benefits analysis |
| ISO/IEC 42005:2025 | §5.11 approval; §5.12 monitoring and review | Approval (Step 9); evidence retention and periodic review (Step 10) |
| Canada Treasury Board Directive on Automated Decision-Making | Algorithmic Impact Assessment impact levels (Appendix B and C) | Operational impact scoring (Step 7) |
| EU AI Act (2024) | Article 27: fundamental rights impact assessment | Fundamental-rights routing (Step 5) |

---

## Required outputs

- AI System Register entry.
- AI impact assessment record.
- Data lifecycle assessment.
- Impact-level decision.
- Control requirements.
- Supplier assessment where applicable.
- Approval or rejection decision.
- Residual risk statement.
- Next review date.

---

**End of Document**
