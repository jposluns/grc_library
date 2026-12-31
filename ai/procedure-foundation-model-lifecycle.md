# Foundation Model Lifecycle Procedure

**Document Title:** Foundation Model Lifecycle Procedure\
**Document Type:** Procedure\
**Version:** 0.5.0\
**Date:** 2026-12-31\
**Owner:** AI Governance Approver\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md), [`ai/standard-ai-model-risk.md`](standard-ai-model-risk.md), [`ai/procedure-ai-model-lifecycle-management.md`](procedure-ai-model-lifecycle-management.md), [`ai/procedure-ai-evaluation.md`](procedure-ai-evaluation.md), [`ai/register-model-registry.md`](register-model-registry.md), [`ai/template-ai-vendor-security-questionnaire.md`](template-ai-vendor-security-questionnaire.md), [`supply-chain/procedure-third-party-ai-due-diligence.md`](../supply-chain/procedure-third-party-ai-due-diligence.md), [`supply-chain/standard-cloud-exit-and-data-portability.md`](../supply-chain/standard-cloud-exit-and-data-portability.md), [`ai/standard-ai-model-succession-and-identity.md`](standard-ai-model-succession-and-identity.md), [`governance/standard-semantic-continuity-in-migration-and-retirement.md`](../governance/standard-semantic-continuity-in-migration-and-retirement.md), [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md), [`ai/standard-ai-inference-cost-governance.md`](standard-ai-inference-cost-governance.md), [`supply-chain/register-concentration-risk.md`](../supply-chain/register-concentration-risk.md), [`supply-chain/procedure-fourth-party-and-nth-party-risk.md`](../supply-chain/procedure-fourth-party-and-nth-party-risk.md), [`ai/guideline-ai-synthetic-content-provenance.md`](guideline-ai-synthetic-content-provenance.md), [`ai/policy-ai-compliance.md`](policy-ai-compliance.md), [`ai/jurisdictions/annex-ai-european-union.md`](jurisdictions/annex-ai-european-union.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material change to foundation-model providers, regulatory expectation, or risk posture\
**Repository Path:** [`ai/procedure-foundation-model-lifecycle.md`](procedure-foundation-model-lifecycle.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure governs the lifecycle of foundation and frontier models consumed by the organization: evaluation, supplier selection, contractual integration, deployment, ongoing monitoring, version-transition management, and exit. It complements the AI model lifecycle management procedure (which is generic) with the specific obligations and risk vectors of foundation-model consumption.

---

## Scope

This procedure applies to:

1. Large language models, vision-language models, audio models, image and video generation models, multimodal models, and other general-purpose AI systems consumed from an external provider.
2. Open-source foundation models adopted at scale, where the organization depends on the model's continued availability and integrity.
3. Significant fine-tunes of foundation models where the underlying foundation continues to drive the system behaviour.

It does not cover narrow, organization-trained, task-specific models; those follow the AI model lifecycle management procedure.

---

## Procedure

### Step 1: Identify the candidate foundation model

The AI System Inventory Keeper maintains a candidate list with the following per-candidate fields:

| Field | Description |
| --- | --- |
| Candidate name and provider | Specific version, modality, intended use |
| Provider type | Proprietary cloud-hosted, proprietary self-hosted, open-source self-hosted, open-source cloud-hosted |
| Use case | The organizational use this candidate supports |
| Risk classification | Per the AI governance framework |
| Decision-due date | When the candidate must be selected or rejected |

### Step 2: Pre-engagement evaluation

| Evaluation dimension | Required output |
| --- | --- |
| Capability evaluation | Pass against the candidate's intended use cases on the organization's eval suite, judged per [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md) Section 5.7: an inconclusive result must not be reported as a pass |
| Safety evaluation | Pass against the safety, refusal, and harmful-output evaluations including OWASP Top 10 for LLM Applications 2026 and MITRE ATLAS-aligned tests; as required for the system's risk tier (testing standard Section 8), each quantitative result relied on for a testing gate carries the uncertainty statement of the testing standard Section 5.6 and is judged per Section 5.7: an inconclusive result must not be reported as a pass |
| Adversarial evaluation | Pass against the adversarial test reference suite; as required for the system's risk tier (testing standard Section 8), each quantitative result relied on for a testing gate carries the uncertainty statement of the testing standard Section 5.6 and is judged per Section 5.7: an inconclusive result must not be reported as a pass |
| Fairness evaluation | Subgroup performance analysis appropriate to the use case; as required for the system's risk tier (testing standard Section 8), each quantitative result relied on for a testing gate reports its per-subgroup sample size and uncertainty per the testing standard Section 5.6 and is judged per Section 5.7: an inconclusive result must not be reported as a pass |
| Synthetic-content transparency testing | Before a synthetic-content transparency technique is relied on for a disclosure obligation, it should be verified against its stated false-positive and false-negative targets and its robustness assumptions, and the testing should be recorded alongside the model's other evaluation evidence, per [`ai/guideline-ai-synthetic-content-provenance.md`](guideline-ai-synthetic-content-provenance.md) (Testing and evaluating transparency techniques) |
| Data-handling assessment | Provider's data-handling commitments per the AI vendor security questionnaire |
| Training-data provenance | Provider's documented training data sources and any litigation or regulatory exposure; the provider's test-set contamination disclosure, or its absence recorded as a gap (testing standard Section 5.6) |
| Downstream documentation | Where the model comes under the EU AI Act: the information and documentation that the provider keeps for those who integrate the model (Article 53(1)(b), Annex XII), requested and on file, or a record that the open-source exception of Article 53(2) lifts that duty (section 6 of the [AI compliance policy](policy-ai-compliance.md)) |
| Privacy assessment | Personal-data exposure profile; cross-reference to a DPIA if required |
| Security assessment | Provider security questionnaire, supplier assurance evidence, threat model |
| Cost and rate-limit assessment | Inference and training cost, latency, capacity guarantees |
| Substitutability | Practical effort to migrate to an alternative provider or model |
| Exit plan feasibility | Documented exit strategy; cross-reference to the cloud exit standard |

The output is a recommendation memo to the AI Governance Council with a Go, Go-with-conditions, or No-go decision.

### Step 3: Contractual integration

For every externally contracted provider (proprietary cloud-hosted, proprietary self-hosted, and open-source cloud-hosted), the contract includes the following beyond the standard supplier security and privacy assurance terms, and every provision of [`procedure-third-party-ai-due-diligence.md`](../supply-chain/procedure-third-party-ai-due-diligence.md) Section 6, which applies to all contracts with AI suppliers, including the explainability service level agreements of Section 6.2 and the incident-notification content of Section 6.3:

| Clause | Required content |
| --- | --- |
| Data handling | No use of organizational data (including prompts, completions, fine-tuning data and any derived content) for external model training or provider improvement unless explicitly approved and documented, which is not possible for Restricted data, per [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) Section 4.2 |
| Data retention | Specific retention windows for prompts, completions, and telemetry; right to request deletion |
| Logging and observability | Provider commitments on log retention, access, and integrity, including retention of AI system audit logs for 7 years, or 5 years after the decommission of the system, whichever is longer, per section 7 of [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md); see also Section 6.5 of the [Third-Party AI Due Diligence Procedure](../supply-chain/procedure-third-party-ai-due-diligence.md) |
| Service-level commitment | Latency, availability, and capacity targets; service credits |
| Model version stability | Notice period for material model behaviour changes; separately, at least 30 days' advance notice of any major model version change that may materially affect system behaviour, accuracy, or compliance properties (due-diligence procedure Section 6.6); the provider's deprecation policy; delivery of a current model card or system card at contract execution and upon each major model version release, and the provider's commitment to maintain and update that documentation to reflect material capability or behavioural changes (due-diligence procedure Section 6.1) |
| Safety classifier coverage | The safety, content, or moderation classifiers running on the provider side |
| Subprocessor list and notification | As required under GDPR Article 28 where applicable |
| Cross-border transfer | Mechanism per Chapter V GDPR; data residency commitments |
| Indemnity for IP claims | Coverage for copyright claims arising from model outputs where the contract allows |
| Indemnity for personal data claims | Coverage where personal data is involved in training-data disputes |
| Audit and assurance | SOC 2 Type II, ISO/IEC 27001:2022, ISO/IEC 42001:2023 (when available) evidence cadence; right to audit AI system logs, decision records, and model behaviour reports (due-diligence procedure Section 6.5) |
| Incident notification | Provider-to-organization notification within 24 hours of discovery, uniform across AI suppliers per [`procedure-third-party-ai-due-diligence.md`](../supply-chain/procedure-third-party-ai-due-diligence.md) Section 6.3; this supplier notification clock is distinct from, and does not substitute for, the organization's own regulatory reporting obligations |
| Right to exit | Documented exit assistance, for a Tier 1 or Tier 2 supplier for at least 30 calendar days and with the organization's right to extend it once; data return and destruction obligations per the due-diligence procedure Section 6.4, including a data-export right for an agreed window of at least 30 calendar days following contract termination |
| Co-operation on regulatory enquiries | Provider's commitments where the organization faces a regulator under EU AI Act, NIS 2, sector regulator |

For open-source self-hosted models, the contractual layer is replaced by an internal acceptance memo that records: the licence, the weights provenance, the integrity verification (hash on download), and the secure-hosting plan.

### Step 4: Deployment

| Action | Required output |
| --- | --- |
| Impact assessment | A current AI impact assessment before production promotion, as the model registry requires (Lifecycle states, Staging gate; Integration with adjacent governance, AI impact assessment) |
| Register in the model registry | Production-state row with full metadata |
| Document in the AI System Register | One or more system rows pointing to this model |
| Produce model card and system card | Published per the documentation framework |
| Deployer duties | Where the system is high-risk under the EU AI Act: evidence for each duty of Article 26, and for the assessment and notice of Article 27 where it applies, as "High-risk obligation chain" in the [EU annex](jurisdictions/annex-ai-european-union.md) lists them, among them use under the instructions, competent oversight, suitable input data, monitoring and suspension, logs, and information to workers and to the persons concerned |
| Configure observability | Prompt logs, response logs, safety classifier outputs, tool invocation logs (where agentic), cost metrics |
| Configure safety guardrails | Input filters, output filters, retrieval guardrails (where applicable), agent permission enforcement |
| Acceptance into service | Per the acceptance policy |
| Customer-facing transparency | Privacy notice updates; algorithm transparency register entry if applicable |
| Rollback plan | Documented; tested in staging |

### Step 5: Ongoing monitoring

| Monitoring activity | Cadence |
| --- | --- |
| Eval suite regression run | At minimum quarterly for production foundation models; monthly where the eval-suite cost and infrastructure permit; on every provider version notification regardless of base cadence. The eval scope, sample size, and the metrics evaluated are documented per model so the cadence is substantive rather than nominal; results carry the uncertainty statement of the testing standard Section 5.6, as required for the system's risk tier. |
| Safety classifier review | Quarterly |
| Cost and capacity review | Monthly |
| Supplier incident monitoring | Continuous; subscribe to the provider's security advisory channel |
| Provider model-card or system-card update review | Per provider release |
| Regulatory or litigation environment review | Quarterly; legal counsel feeds material developments |
| Drift detection | Continuous where automatable |
| Bias drift and bias re-assessment | Monthly demographic parity review for high-risk systems (testing standard Section 6); at least annually, the AI Governance Council reviews or commissions a bias and fairness re-assessment for every supplier within the scope of the due-diligence procedure Section 7.2, which includes every supplier whose supplied model is a general-purpose AI model, using current operational data and reflecting any demographic shifts in the population served, as that section requires |
| Transparency-technique re-evaluation | On the review cadence recorded, per output surface, for the technique under [`ai/guideline-ai-synthetic-content-provenance.md`](guideline-ai-synthetic-content-provenance.md) (Choosing a technique: attributes and limitations; Testing and evaluating transparency techniques); the re-evaluation should be recorded alongside the model's other evaluation evidence |
| Customer-impact review | After each material customer feedback signal |

### Step 6: Version transition

Provider model version changes are managed through a defined transition window.

| Step | Action |
| --- | --- |
| Notification | Receive provider notice; record in the model registry on the existing version |
| Impact analysis | Run the eval suite on the new version; compare to the current version over the same evaluation items, reporting the difference with its uncertainty or an appropriate statistical test, as required for the system's risk tier (testing standard Section 5.6); equivalence thresholds and materiality classes are declared before the comparison is run, per the semantic-continuity standard Section 4. For a major model version update by a supplier, the OWASP LLM Top 10 re-evaluation of the due-diligence procedure Section 7.3 is also complete before the new version is approved for operational use, and so before the canary |
| Risk assessment | Document material behaviour changes; reassess risk classification; a current AI impact assessment for the new version before production promotion, as the model registry requires (Integration with adjacent governance, AI impact assessment) |
| Successor authorization | The new version does not inherit the prior version's approvals, delegations, access, or forum standing; each is re-established by a fresh authorization grant for the successor or an authorized grantor's explicit re-confirmation, on the evidence Section 4 requires (for a delegation, a fresh delegation instrument), and an approval whose risk basis a change alters is re-granted (Section 5 item 2), before the new version assumes any standing, per the succession standard Sections 3 to 5 |
| Stakeholder communication | Internal teams whose systems depend on the model; customers if material |
| Update model registry | Before the canary, a new version row exists, with lineage updated, and the new version is not deployed to a production environment without its row in Production state (model registry Operating expectations, item 1) |
| Staged rollout | Canary; ramp; full |
| Old version archive | Where the provider permits pinning, the prior version remains available for rollback for a defined window; the prior row moves to Deprecated and, once all consuming systems have migrated to the successor, to Retired, under the registry's Lifecycle states, and the prior version is retired only once the gate of the semantic-continuity standard (Sections 2 to 5) is met and, where pinning gives a rollback window, not before the end of that window |

If the version transition is involuntary (provider deprecates the prior version without offering continuity), the procedure escalates the supplier and concentration risk for the AI Governance Council. The transition is then fail-closed, per the succession standard Section 5: the new version does not assume standing by default on release, standing requires a fresh grant on heightened validation, and where that grant cannot be obtained the affected capability is paused rather than operated under unvalidated standing.

### Step 7: Exit

| Step | Action |
| --- | --- |
| Trigger | For providers within the scope of the cloud exit and data portability standard, its Section 7 exit triggers, under which an exit plan must be activated, including when contractual terms change materially and negotiation fails, when a security incident at the provider results in confirmed or suspected organizational data exposure, and when the CISO determines that continued use of the service presents unacceptable risk; in addition, provider failure, contractual breach, change in provider ownership creating restricted-list exposure, material behavioural change rendering the model unsuitable, organizational decision to consolidate providers |
| Successor selection | Per Step 1 and Step 2 |
| Migration | Per the cloud exit and data portability standard for cloud-hosted; per the open-source migration plan for self-hosted |
| Decommissioning | Where a successor takes over, the gate of the semantic-continuity standard (Sections 2 to 5) is met before the exited model is retired; if the model cannot be kept until then, this is escalated as Section 6 of that standard requires. Then per the decommissioning controls of [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) Section 4.11 and the decommissioning checklist of [`ai/procedure-ai-model-lifecycle-management.md`](procedure-ai-model-lifecycle-management.md) Section 7, including the AI System Owner and AI Governance Council confirmation of the decommission decision (Section 7.2); for an externally contracted provider, deletion of the provider-held and subprocessor-held organizational data, derived embeddings, fine-tuning artefacts and retrieval stores, and the supplier's deletion confirmation, follow the data return, export verification and export window of the due-diligence procedure Section 6.4 |
| Data return and destruction | Per the supplier offboarding evidence template; specific to AI artefacts include prompt logs, completions, fine-tuning data, derived embeddings, evaluation data |
| Customer communication | If the change is customer-facing |
| Closure record | Per the supplier offboarding evidence template |

---

## Provider systemic-risk expectations (GPAI models with systemic risk)

Where a candidate foundation model is a general-purpose AI model with systemic risk under EU AI Act Article 51 (the classification article), the EU GPAI Code of Practice (Safety and Security Chapter, July 2025), the Article 56 co-regulatory instrument for demonstrating Article 55 compliance, sets the authoritative expectations an adopter can require of and interrogate in the provider. The Code applies to the provider, not the adopting deployer, and adherence is voluntary (though it is the primary co-regulatory route to demonstrate Article 55 compliance until a harmonized standard is published, and a provider that does not adhere to an approved code or does not comply with a European harmonized standard must demonstrate alternative adequate means of compliance, Article 55(2)). The Commission assesses whether the codes cover Articles 53 and 55 (Article 56(6), as replaced by Regulation (EU) 2026/1744); they grant no presumption of conformity (recital 41 of that Regulation). The adopter uses the Code as a due-diligence lens:

- **Pre-engagement (Step 2):** obtain any summarized Safety and Security Framework and Model Report the provider has published (Code Measure 10.2, Commitment 10) and any independent external evaluation results the provider makes available, including any test-set contamination disclosure, to supplement the organization's own safety and adversarial evaluations. This does not replace item 15 of the [`procedure-third-party-ai-due-diligence.md`](../supply-chain/procedure-third-party-ai-due-diligence.md) Section 5 checklist: evidence of the systemic risk assessment and mitigation that EU AI Act Article 55(1)(b) requires of the provider, or that provider's summary of it, supported by documentation, is mandatory whether or not anything is published; a supplier that fails to provide satisfactory evidence for it must submit a documented remediation plan before engagement proceeds, and, where Section 5 requires, the engagement is escalated to the AI Governance Council for an engagement approval decision.
- **Contract (Step 3):** require that a systemic-risk provider maintains its Framework and Model Report (Commitments 1 and 7) and its serious-incident reporting to the AI Office (Commitment 9), tied to the incident-notification clause.
- **Monitoring (Step 5):** treat the provider's post-market monitoring (Measure 3.5) and serious-incident reporting (Commitment 9) as the provider-side analogue of the organization's supplier-incident monitoring, and cross-reference them.
- **Version transition (Step 6):** track the provider's Model Report update cadence (Measure 7.6) and its Framework-assessment triggers (Measure 1.3) as authoritative signals for the organization's version-transition impact analysis. Model Reports and their updates go to the AI Office, not to the adopter: the organization uses what the provider publishes and asks the provider for what has changed.

If the organization places its own fine-tune on the market as a general-purpose AI model with systemic risk, it acts as the provider of that model and is subject to the corresponding obligations, among them Articles 53 and 55 and, if it is established in a third country, Article 54 (see section 6 of the [AI compliance policy](policy-ai-compliance.md), also on when a fine-tune makes it a provider). Commitments 1 to 10 of the Safety and Security Chapter are then a voluntary route to demonstrate compliance with Article 55(1) and, for the documentation in Commitment 10, with Article 53(1)(a); they do not cover its other duties, such as the copyright policy (Article 53(1)(c)).

## Specific risk vectors and mitigations

| Risk | Mitigation |
| --- | --- |
| Provider trains on the organization's data | Contractual no-train clause; technical controls (zero-data-retention deployment options); periodic audit |
| Provider deprecates without notice | Contractual notice period; concentration analysis; pin where supported |
| Provider model behaviour changes silently | Eval-suite regression detection; provider release-note monitoring |
| Provider faces regulatory action affecting service | Geopolitical and regulatory environment review; pre-identified alternates |
| Provider faces IP litigation that disrupts service | Indemnity coverage; alternates |
| Provider security incident exposes the organization's prompts or completions | Incident response coordination; data-residency and tenant-isolation commitments |
| Provider concentration becomes a critical-ICT-third-party concern | Concentration register; DORA Oversight Framework where applicable |

---

## Generative-AI risk classes

Beyond the supplier-facing risks above, a foundation model carries the generative-AI risk classes of NIST AI 600-1 (the Generative AI Profile). Assess each class for the deployment and record the applicable mitigations in the AI System Register and the risk register:

| Risk class (NIST AI 600-1) | Mitigation direction |
| --- | --- |
| CBRN information or capabilities | Capability evaluations and red-teaming for chemical, biological, radiological, and nuclear uplift; refusal and content filters; restricted access for high-risk domains |
| Confabulation | Output grounding and retrieval, confidence signalling, human verification of consequential claims, factuality regression tests in the evaluation suite |
| Dangerous, violent, or hateful content | Content-safety classifiers, refusal policies, adversarial red-teaming, incident escalation |
| Data privacy | Minimization and filtering of personal data in training data and prompts, output privacy checks, de-identification, retention controls |
| Environmental impacts | Track training and inference compute and energy; efficiency measures; report per the [inference-cost-governance standard](standard-ai-inference-cost-governance.md) |
| Harmful bias or homogenization | Bias evaluation across affected groups, diverse data and review, monitoring for representational harm and output homogenization |
| Human-AI configuration | Disclose AI interaction, guard against over-reliance and automation bias, design human oversight, avoid inappropriate anthropomorphization |
| Information integrity | Provenance and labelling of synthetic content, misinformation-resistance evaluation, source attribution |
| Information security | Secure the model supply chain, adversarial-attack testing, guard against offensive-capability uplift and expanded attack surface |
| Intellectual property | Training-data provenance and licensing, output-similarity checks, indemnity where the model is externally sourced |
| Obscene, degrading, and/or abusive content | Detection and blocking of child sexual abuse material and non-consensual intimate imagery, content filters, legal-escalation paths |
| Value chain and component integration | Track upstream third-party components and their provenance, supplier due diligence, the AI System Register dependency fields |

---

## Operating expectations

1. Foundation-model selection is approved by the AI Governance Council with a documented Go decision.
2. Quarterly status reviews aggregate evaluation, monitoring, cost, and supplier-risk signals per provider.
3. Annual deep review revisits substitutability and exit-plan feasibility.
4. Every foundation-model provider has an identified alternate at one tier of substitution effort or better.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 42001:2023 | §8 operation, including §8.4; §7.5 documented information; §9 performance evaluation | AI management system |
| EU AI Act | Articles 26 (obligations of deployers of high-risk AI systems), 50 (transparency), 53 (general-purpose AI obligations) | Foundation-model regulation |
| EU GPAI Code of Practice (Safety and Security Chapter, July 2025) | Commitments 1 to 10 (systemic-risk Framework; risk identification, analysis, and acceptance; safety and security mitigations; Model Reports to the AI Office; systemic risk responsibility allocation; serious-incident reporting; additional documentation and transparency) | Article 56 co-regulatory instrument for demonstrating Article 55 compliance; provider expectation for GPAI models with systemic risk |
| NIST AI RMF 1.0 | All four functions | AI risk management |
| NIST AI 600-1 | Generative AI Profile: the generative-AI risk classes | Generative-AI risk taxonomy |
| ISO/IEC 5338:2023 | §6.4.14 continuous validation | Automated rollback for continuous-learning deployments |
| ISO/IEC 23894:2023 | AI risk management | Risk integration |
| OECD AI Principles | All five values | Foundational principles |
| G7 Hiroshima Process International Code of Conduct (2023) | Voluntary code of conduct for organizations developing advanced AI systems | Provider expectations |
| DORA | No article cited here; for DORA third-party alignment, see the concentration register ([`supply-chain/register-concentration-risk.md`](../supply-chain/register-concentration-risk.md)) and the fourth-party procedure ([`supply-chain/procedure-fourth-party-and-nth-party-risk.md`](../supply-chain/procedure-fourth-party-and-nth-party-risk.md)) | EU financial services |
| CSA AI Model Risk Management Framework (2024) | Model Deployment and Use, and Model Risk Assessment (pp. 10-11); Core Components maintained model cards (pp. 18-21) | Voluntary guidance for third-party model assessment, lifecycle controls, and maintained model documentation; does not establish contractual notice periods, indemnities, or provider incident deadlines |

---

## Limitations

This procedure is a CC BY-SA 4.0 baseline. Foundation-model lifecycle is rapidly evolving; specific provider terms, technical mitigations, and regulatory expectations change frequently. Adopting organizations confirm current provider terms, current regulatory positions, and current evaluation practice with subject-matter experts at every cycle.

---

**End of Document**
