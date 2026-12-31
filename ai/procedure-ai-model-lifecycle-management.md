# AI Model Lifecycle Management Procedure

**Document Title:** AI Model Lifecycle Management Procedure\
**Document Type:** Procedure\
**Version:** 1.5.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`ai/charter-ai-governance-council.md`](charter-ai-governance-council.md), [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md), [`ai/procedure-ai-audit.md`](procedure-ai-audit.md), [`security/policy-acceptance-into-service.md`](../security/policy-acceptance-into-service.md), [`compliance/procedure-capa.md`](../compliance/procedure-capa.md), [`ai/standard-ai-model-succession-and-identity.md`](standard-ai-model-succession-and-identity.md), [`governance/standard-semantic-continuity-in-migration-and-retirement.md`](../governance/standard-semantic-continuity-in-migration-and-retirement.md), [`ai/policy-ai-compliance.md`](policy-ai-compliance.md), [`ai/checklist-ai-algorithmic-compliance.md`](checklist-ai-algorithmic-compliance.md), [`ai/plan-ai-incident-response.md`](plan-ai-incident-response.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`ai/procedure-foundation-model-lifecycle.md`](procedure-foundation-model-lifecycle.md), [`ai/standard-ai-model-risk.md`](standard-ai-model-risk.md), [`risk/annex-ai-risk-methodology.md`](../risk/annex-ai-risk-methodology.md), [`risk/procedure-risk-assessment-methodology.md`](../risk/procedure-risk-assessment-methodology.md), [`ai/jurisdictions/annex-ai-european-union.md`](jurisdictions/annex-ai-european-union.md), [`risk/procedure-risk-acceptance.md`](../risk/procedure-risk-acceptance.md), [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material AI framework or regulatory change\
**Repository Path:** [`ai/procedure-ai-model-lifecycle-management.md`](procedure-ai-model-lifecycle-management.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure defines the end-to-end lifecycle management process for AI models, from initial development or procurement through deployment, monitoring, retraining, and decommissioning. It ensures that every AI model in the organization's inventory is governed, documented, and reviewed throughout its operational life.

---

## Scope

Applies to all AI models and machine learning systems developed internally, procured from third parties, or operated as embedded components within business applications. Includes generative AI models, predictive models, classification systems, and automated decision engines. Models within the scope of the [Foundation Model Lifecycle Procedure](procedure-foundation-model-lifecycle.md) also follow that procedure; its Scope sends narrow, organization-trained, task-specific models to this procedure.

---

## Roles and responsibilities

| Role | Responsibility |
| --- | --- |
| **AI Governance Council (AIGC)** | Approves production deployment and decommissioning of AI models, and material changes to them (5.6); for the deployment of a model of Minimal or Limited risk, the AI Governance Approver acts for it (2.3); co-approves, with the CISO, the Acceptance Into Service submission for an AI model of any risk tier, as section 4.6.2 of the [Acceptance Into Service Policy](../security/policy-acceptance-into-service.md) requires; reviews lifecycle governance. |
| **AI System Owner** | Accountable for model currency, performance, and compliance throughout lifecycle. |
| **AI Development / Data Science Teams** | Execute development, testing, training, and retraining activities. |
| **CISO** | Reviews security requirements at deployment and retraining gates. |
| **AI System Inventory Keeper** | Owns and maintains the AI System Inventory (the authoritative system-of-record for all AI models and systems) and tracks lifecycle status. |

---

## 1. AI system inventory

1.1 The AI System Inventory Keeper owns and maintains the AI System Inventory, the authoritative system-of-record, covering all AI models in use or under development.

1.2 Inventory records include: model name, version, owner, organizational AI risk classification, deployment date, last review date, monitoring status, lifecycle stage, and the recorded performance thresholds (metric, floor value, and accountable owner) required at deployment by 4.5.

1.3 The inventory is reviewed and updated at minimum quarterly by the AI System Inventory Keeper.

---

## 2. Development and pre-deployment

2.1 New AI model development must be registered in the AI System Inventory at inception.

2.2 Development follows the AI Testing, Validation and Documentation Standard.

2.3 Mandatory pre-deployment gates:

| Gate | Requirement |
| --- | --- |
| Risk Classification | Organizational AI risk classification assigned by AIGC or delegated owner |
| AI Risk Assessment | AI risk assessment completed and approved before deployment, as the Pre-deployment gate row of the Integration with AI governance table in the [AI-Specific Risk Methodology Annex](../risk/annex-ai-risk-methodology.md) states; the CISO approves the AI risk assessment, as the Roles and responsibilities table of the [Risk Assessment Methodology Procedure](../risk/procedure-risk-assessment-methodology.md) states, and for a Tier 2 (High Risk) system the AIGC also reviews and approves it, as that Annex table's AIGC row states. A risk that remains is accepted before deployment only by the authority that section 6.3 of that procedure sets: for a High or Critical risk, the Executive Committee or the Board Risk Committee |
| AI Impact Assessment | Completed for every new AI system, whatever its tier, as "Trigger events" in the [AI System Impact Assessment Procedure](procedure-ai-system-impact-assessment.md) sets; for High-risk systems also reviewed. Where the system may process data relating to children, the safeguards of item B4 of the [compliance checklist](checklist-ai-algorithmic-compliance.md) are in place |
| Technical Validation | All testing requirements from the AI Standard passed |
| Security Review | CISO sign-off on security test results |
| Documentation | Model Card, Validation Report, Deployment Record complete |
| AIGC Approval | Required for High-risk systems; for Minimal/Limited, the AI Governance Approver approves for the AIGC. The delegation does not replace the Acceptance Into Service co-approval: for a model of any tier, the CISO and the AIGC co-approve the AI-related Acceptance Into Service submission, as section 4.6.2 of the Acceptance Into Service Policy requires |

2.4 Deployment to production must follow the Acceptance Into Service Policy.

---

## 3. Production deployment

3.1 Approved AI models are deployed via the change management process.

3.2 The Deployment Record is updated to include: deployment date, environment details, integration configuration, monitoring configuration, and rollback plan. The rollback plan is required by the Deployment Record row of section 4 of the AI Testing, Validation and Documentation Standard.

3.3 Monitoring alerts are configured per the AI Testing, Validation and Documentation Standard before go-live.

---

## 4. Ongoing monitoring

4.1 AI System Owners review model performance monitoring outputs at minimum monthly.

4.2 Monitoring covers: accuracy/performance metrics, bias drift, input distribution shift, and output anomalies.

4.3 Performance below defined thresholds triggers a model review. Outcomes are: continue (document rationale), retrain, restrict scope, or decommission.

4.4 Material monitoring findings are reported to the AIGC at the next quarterly meeting.

4.5 The performance thresholds referenced in 4.3 (and the retraining threshold in 5.1) are defined per model, the metric, the floor value, and the accountable owner, and are recorded in the model's entry in the AI System Inventory at deployment; a model with no recorded threshold does not enter production. This turns "defined thresholds" from an assumption into a deployment obligation, aligned with ISO/IEC 42001:2023 Annex A control A.6.2.6 (AI system operation and monitoring).

4.6 For deployments that apply automated continuous learning without human interaction, an automated rollback process is enabled at defined performance thresholds, defaulting to a safe alternative model on a threshold breach. This is this procedure's own requirement: ISO/IEC 5338:2023 clause 6.4.14.1 (continuous validation, purpose) recommends the automated rollback, and the safe-model default is a separate guard rail in clause 6.4.14.3 e).

4.7 Contingency plans for model unavailability, performance deterioration, or outright failure, with the associated escalation procedures, are defined and recorded.

---

## 5. Retraining and model updates

5.1 Retraining is triggered by: scheduled retraining cycle, performance drift below threshold, significant change in input data distribution, or post-incident review recommendation.

5.2 Retraining follows the same testing and validation requirements as pre-deployment.

5.3 Retrained models are versioned, documented, and subject to AIGC review where the model is High-risk. At every tier, where a retrained version would exercise standing the predecessor held, it does not inherit that standing by default: the standing is re-established by a fresh authorization grant or an authorized grantor's explicit re-confirmation (re-granted, not re-confirmed, where a change alters the risk basis of an approval, as section 5 states), and transfers only after the pause-and-compare validation, as sections 3, 4 and 5 of the [AI Model Succession and Identity Continuity Standard](standard-ai-model-succession-and-identity.md) state; access and delegations move to the successor only by re-issuance, scoped to the minimum the successor's task requires, with delegations re-created as fresh delegation instruments, and on successful transition the predecessor's access and delegations are revoked and the revocation confirmed, as its section 7 states.

5.4 The AI System Inventory is updated to reflect the new version and retraining date.

5.5 A model or system update, including a retraining, that changes training data, architecture, or output scope, and each other event listed in the section "AI risk review triggers" of the AI-Specific Risk Methodology Annex, triggers an unscheduled AI risk review, as that section requires.

5.6 The AIGC approves a material change to a deployed model or system, for example by retraining, before the change is made. The CIO proposes the change and carries it out after the approval. The "Material change thresholds" table in the [AI Governance and Risk Framework](framework-ai-governance-and-risk.md) says what is material. An automated rollback under 4.6, a stop under section 6A, and the immediate action in an emergency (`MODEL-GOV-02` in the [AI and Agentic Development Security Standard](standard-ai-and-agentic-development-security.md)) do not wait for this approval.

---

## 6. Annual review

6.1 AI models in production are reviewed at the cadence that the Required Controls column of the AI system risk classification table in the AI-Specific Risk Methodology Annex sets for their tier: a quarterly review for Tier 3 (Limited Risk) and an annual review for Tier 4 (Minimal Risk). For a Tier 2 (High Risk) model, that table's row sets ongoing monitoring and states no review period; this procedure keeps an annual review for Tier 2 models, in addition to ongoing monitoring under section 4.

6.2 Review assesses: continued business need, performance against current benchmarks, regulatory compliance status, and security posture. The AI risk assessment is reviewed at the same time, at least annually, as section 8.1 of the [Risk Assessment Methodology Procedure](../risk/procedure-risk-assessment-methodology.md) requires.

6.3 Review outcomes (continue, retrain, restrict scope, or decommission) are documented and reported to the AIGC.

---

## 6A. Stopping and restarting

6A.1 **Must it stop now?** Take the first row that fits. If a stop could hurt somebody, see 6A.3; row 1 stops in any case, because there running on is the greater danger. In an attack, section 2.2 of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md) replaces row 1 and decides on network cuts; the 24 hours in 6A.3 also hold in an attack.

| Sign | Action | Who |
| --- | --- | --- |
| 1. Running on is the greater danger to people, for example wrong doses | Stop at once; then the [AI Incident Response Plan](plan-ai-incident-response.md) | Whoever can reach the switch, without asking; otherwise the CISO |
| 2. A law bans it ([AI Compliance Policy](policy-ai-compliance.md), sections 4.1 and 7) | Off at once | The AI System Owner; the CISO if the owner does not act at once |
| 3. In doubt whether a law bans it | Off at once, until Legal answers (6A.4) | As row 2 |
| 4. Only the library's tiers ban it (Prohibited, Unacceptable) | Decision the same day (6A.4) | The AIGC and Legal |
| 5. In use without a tier | Write down at once what it does and to whom. No tier after five business days: row 3 | As row 2 |

6A.2 **How?**

- Rows 2 to 4: the finder tells the AIGC and Legal at once and logs the time.
- Whoever stops it tells the staff there, logs it, and leaves a note at the switch. The CISO's word by telephone is enough.
- If the banned function can be switched off alone, only that goes off. No switch: block your access and tell the supplier.
- If a stop could hurt somebody: before first use, write down the plan for the work by hand and test it. The plan names the person who decides if the work by hand cannot run.

6A.3 **What if a stop could hurt somebody?**

- **Rows 2 and 3:** everything stops at once, except the part that protects life or health. That part goes off when work by hand runs, at the latest 24 hours after the finding, also in an attack. If the work by hand cannot run, the person whom the plan names (6A.2) decides what happens within these hours; nobody can extend them. **This is no permission: these hours still break the law, such as the EU AI Act (no exception in Article 5), and can be fined (Article 99(3)), so a lawyer must look at this rule before anybody relies on it.** Legal Counsel is told at once, if possible before the part runs on. For row 2, the CISO, with Legal, tells the authority (6A.7) within these hours.
- **Row 4:** it stops only once that endangers nobody.

The person responsible for the work there (in a hospital, the clinical lead on duty), never an owner or somebody who depends on the system alone, says in writing that a stop endangers people, and until when, for rows 2 and 3 never beyond the 24 hours. Legal sees it the next working day. If they cannot be reached, people come first, within the same limits. Whoever row 2 names arranges the work by hand.

6A.4 **Who decides?** Whether a law bans it: Legal, in writing, within the same 24 hours, weekends included. No answer counts as a ban. If no law bans it, the AIGC and Legal decide that day whether it stops and how people stay safe. Undecided by the end of the next working day, it stops once that endangers nobody. For the AIGC, the Chair and two members decide, by phone or in writing; if the Chair cannot be reached or is responsible for the system, the Deputy Chair leads in place of the Chair. If this is also true of the Deputy Chair, the General Counsel leads, and another lawyer, whom Legal names in advance, gives Legal's answer. A Deputy Chair responsible for the system has a seat, but does not lead. The full council looks at the decision at its next meeting ("Urgent decisions" in its [charter](charter-ai-governance-council.md)).

6A.5 **Who lets it start again?** What a law or a tier bans: nobody. Anything else, also after Legal finds no ban, needs a tier and written permission, from the first that fits:

- the Chair alone, if it keeps people safe and, if High, had the AIGC's approval before;
- the AIGC, if it is High or the Approver is excluded;
- the Approver.

Whoever owns, bought, built, or first approved it is excluded, but not for an earlier AIGC vote. The request says why it stopped and what has changed. A system that was suspended because a legal duty was not met starts again only when the duty is met (point 2 under "Legal conditions outside the score" in the [compliance checklist](checklist-ai-algorithmic-compliance.md)).

6A.6 **Who stands in?** The CISO, the CIO, and the head of the organization each name a deputy in advance, and Legal a lawyer for weekends and for the time that the General Counsel leads the AIGC (6A.4). If the CISO owns or may not restart it, the CIO acts, also as Chair. The head takes a role that nobody holds, but never gives Legal's answer. Without permission, it stays off.

6A.7 **Law or our own rule?** Article 5 also bans the use of running systems, but names no duty to report them: that is our choice. For high-risk systems, Articles 26(5) (deployers) and 20 (providers) can require a stop and a report to the market surveillance authority (dates: policy, section 5). This lifts no legal duty. The hours, days, and roles are ours.

---

## 7. Decommissioning

7.1 Decommissioning is initiated when an AI model is: no longer required, replaced by a new model, or declared non-compliant and not remediable.

7.2 Decommissioning checklist:

- [ ] AI System Owner and AIGC confirm decommission decision.
- [ ] All dependent systems and integrations identified and updated or removed.
- [ ] Training data and model artefacts disposed of per the Data Retention Schedule.
- [ ] Model monitoring disabled and alerts removed.
- [ ] AI System Inventory status updated to Decommissioned.
- [ ] Decommission record retained for audit purposes.
- [ ] Where the retired model may serve as a benchmark or fallback, the model and its documentation are retained for a defined period before disposal.
- [ ] Data, access, integrations, logs, and supplier commitments addressed, as the Decommissioning row of the Control domains table in the [AI Governance and Risk Framework](framework-ai-governance-and-risk.md) states, and the retirement steps that section 3.9 (Retirement and deletion) of the [AI Model Risk Standard](standard-ai-model-risk.md) lists addressed.
- [ ] Before the end, internal teams whose systems depend on the model are told, and customers where the change is material or faces them, as Steps 6 and 7 of the [Foundation Model Lifecycle Procedure](procedure-foundation-model-lifecycle.md) ask for a foundation model.
- [ ] Where a successor replaces the model, the comparison method, the pre-declared tolerances, the divergences and their classifications, any section 5 acceptance and the retirement decision are recorded and retained at least until the successor's own next transition, as section 7 of the Semantic Continuity in Migration and Retirement Standard states, and the model is retired only after the recorded, meaning-preserving comparison that section 2 of the [Semantic Continuity in Migration and Retirement Standard](../governance/standard-semantic-continuity-in-migration-and-retirement.md) requires, or with a residual divergence accepted under its section 5 by the accountable approver and the AI governance forum, as that section names them for an AI model; where that gate fails and the divergence is not accepted, the model is not retired, as its section 6 states.

7.3 Training data and model artefacts containing personal data are disposed of per privacy obligations and the Records Retention and Destruction Standard.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 42001:2023 | §8: Operation | AI model lifecycle governance |
| ISO/IEC 42001:2023 | Annex A control A.6.2.6 (AI system operation and monitoring); §9.1 (Monitoring, measurement, analysis and evaluation); §10 (Improvement) | Model performance monitoring (A.6.2.6); management system monitoring and improvement (§9.1, §10) |
| ISO/IEC 5338:2023 | AI system life cycle processes; §6.4.14 continuous validation: §6.4.14.1 (automated rollback, a recommendation) and §6.4.14.3 e) (guard rails, including a safe-model default) | AI system lifecycle process model, automated rollback and safe-model default |
| OSFI Guideline E-23 (2025, effective 2027) | Model risk management: inventory, review triggers, decommission retention, unavailability contingency | Model-risk lifecycle governance, adopted sector-neutrally |
| EU AI Act (Regulation (EU) 2024/1689) | Article 9 (risk management system), for high-risk AI systems; it binds the provider (Article 16, point (a); section 5.5 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)), and for a deployer this procedure is a rule of this library; for the application dates set by Regulation (EU) 2026/1744, see the Applicability timeline section of [`ai/jurisdictions/annex-ai-european-union.md`](jurisdictions/annex-ai-european-union.md) | Risk management for models that are high-risk AI systems |
| NIST AI RMF 1.0 (2023) | GOVERN, MAP, MEASURE, MANAGE functions | End-to-end AI lifecycle |
| COBIT 2019 | BAI09: Managed Assets | AI asset lifecycle management |

---

**End of Document**
