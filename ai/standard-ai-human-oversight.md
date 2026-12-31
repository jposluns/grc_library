# AI Human-Oversight Standard

**Document Title:** AI Human-Oversight Standard\
**Document Type:** Standard\
**Version:** 0.3.0\
**Date:** 2026-12-31\
**Owner:** AI Governance Lead\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/policy-ai-compliance.md`](policy-ai-compliance.md), [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md), [`ai/standard-ai-model-risk.md`](standard-ai-model-risk.md), [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md), [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md), [`ai/template-system-card.md`](template-system-card.md), [`ai/template-ai-system-register.md`](template-ai-system-register.md), [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md), [`ai/guideline-ethical-ai-use.md`](guideline-ethical-ai-use.md), [`privacy/register-automated-decision-making.md`](../privacy/register-automated-decision-making.md), [`governance/principle-capability-is-not-authority.md`](../governance/principle-capability-is-not-authority.md), [`ai/jurisdictions/annex-ai-european-union.md`](jurisdictions/annex-ai-european-union.md), [`ai/charter-ai-actor-role-and-forum-standing.md`](charter-ai-actor-role-and-forum-standing.md), [`governance/framework-human-capital-and-ethical-conduct.md`](../governance/framework-human-capital-and-ethical-conduct.md), [`security/standard-security-awareness-and-training.md`](../security/standard-security-awareness-and-training.md), [`privacy/jurisdictions/annex-privacy-european-union.md`](../privacy/jurisdictions/annex-privacy-european-union.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** 6 to 12 months and upon material AI, framework, or regulatory change\
**Repository Path:** [`ai/standard-ai-human-oversight.md`](standard-ai-human-oversight.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard consolidates the organization's human-oversight requirements for AI systems into one citable statement. Oversight obligations are otherwise scattered across the AI policy, several AI standards, the system-card template, the audit-and-certification framework, and the ethical-use guideline; a reader cannot see the whole obligation in one place, and the scattered forms risk drift. This standard states the consolidated requirement, defines a six-mode human-AI interaction taxonomy so an oversight design can be named precisely, and fixes the rules for override, automation-bias prevention, negative consent, and disclosure.

It consolidates the requirement; it does not remove the domain-specific clauses it draws together. Each contributing surface continues to apply its oversight requirement in context and is expected to reference this standard as the canonical statement.

## 2. Applicability

Applies to every AI system the organization builds, deploys, procures, or operates whose outputs or actions can affect a person's rights, eligibility, access, employment, finances, health, safety, legal exposure, or the organization's critical operations or regulatory reporting, and to every agentic AI system that can take actions with side effects. It binds the AI System Owner, the deployer of a high-risk system, the assigned human overseers, and the AI Governance function. Systems whose outputs are purely informational and carry none of the effects above apply this standard proportionately, per the risk classification in the AI compliance policy.

## 3. Relationship to other GRC documents

This standard is the canonical human-oversight requirement; the following surfaces instantiate it in their own scope, and their oversight clauses are read as applications of it rather than independent rules:

- [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) §5.3 (high-risk deployer oversight, EU AI Act Article 26(2));
- [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) §4.8 (oversight where outputs materially affect rights or operations);
- [`ai/standard-ai-model-risk.md`](standard-ai-model-risk.md) §3.6 (alignment and reviewer authority);
- [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md) §6.4 (human-in-the-loop confirmation modes for agent actions);
- [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md) §24 (approval boundaries and reversibility for agent actions);
- [`ai/template-system-card.md`](template-system-card.md) (oversight, user-disclosure, and output-verification documentation);
- [`ai/framework-ai-system-audit-certification.md`](framework-ai-system-audit-certification.md) §5.4 (oversight as an audit criterion);
- [`ai/guideline-ethical-ai-use.md`](guideline-ethical-ai-use.md) item 5, "Human in the loop for high-stakes decisions", under "Guidance for developers and data scientists" (ethical-use expectations);
- [`privacy/register-automated-decision-making.md`](../privacy/register-automated-decision-making.md) (the register of automated decisions, including the solely-automated decisions with legal or similarly significant effect subject to GDPR Article 22, and the other automated-decision regimes that its Purpose section lists).

It also depends on the access-governance principle that capability is not authority ([`governance/principle-capability-is-not-authority.md`](../governance/principle-capability-is-not-authority.md)): an overseer's ability to intervene is a capability, and the authority to override is conferred by the oversight assignment recorded under this standard.

## 4. Minimum requirements

### 4.1 Oversight assignment

For each system whose oversight design must name an interaction mode under section 4.2, human oversight is assigned to named natural persons who have the competence, training, authority, and organizational support to exercise it (EU AI Act Article 26(2)). The Article 26 statutory duty applies from 2 December 2027 for Article 6(2)/Annex III systems and 2 August 2028 for Article 6(1)/Annex I systems (Article 113, third paragraph, point (c), as replaced by Regulation (EU) 2026/1744); earlier assignment is an internal control. Articles 26(1), 26(5) (its monitoring duty) and 26(7) are stated in [`ai/jurisdictions/annex-ai-european-union.md`](jurisdictions/annex-ai-european-union.md) under its heading "High-risk obligation chain". Use under the instructions for use (Article 26(1)) includes the human oversight measures that those instructions name. Where there is reason to consider that use under the instructions may present a risk, the deployer suspends the use and informs the provider or distributor and the market surveillance authority without undue delay (Article 26(5); section 5 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)). The assignment records the overseer, the system, the oversight mode (section 4.2), and the scope of decisions the overseer may take; it is documented in the AI System Register and reviewed at least annually. An overseer's authority to override, interrupt, or disregard the system is part of the recorded assignment, not an inherent property of access.

### 4.2 The six-mode human-AI interaction taxonomy

The oversight design of every AI system within the mandatory conditions of section 4.3, or subject to another human-oversight or human-confirmation rule (section 5.3 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) for a high-risk system, section 3.6 of [`ai/standard-ai-model-risk.md`](standard-ai-model-risk.md), or `AUTON-SEC-01`, `AUTON-SEC-02`, `AGENT-PROD-01` or `AGENT-PROD-02` of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md) for an agent), names one or more of the six interaction modes below; for a system assessed as outside all of those, the AI System Register's Human Oversight field records `Not required` with the assessment rationale, as [`ai/template-ai-system-register.md`](template-ai-system-register.md) (Register fields, Human Oversight) provides. Five modes describe the overseer's position in the decision loop, ordered by increasing human involvement (Notification, Delegation, Consultation, Confirmation, Approval); Consent is a distinct dimension, the affected person's lawful basis for the processing, which can coexist with any loop position. The decision-right boundaries distinguish them: Consultation places the human as decision-maker with the system advising; Confirmation requires a human to verify a system-proposed output before it is relied on or executed; Approval requires a human to authorize each action before the system executes it. A system may use different modes for different action classes. For a remote biometric identification system (EU AI Act Annex III, point 1(a)), one human is not enough: the deployer acts or decides on an identification only after at least two natural persons with the necessary competence, training, and authority have separately verified and confirmed it (Article 14(5); for the exception, see "High-risk obligation chain" in [`ai/jurisdictions/annex-ai-european-union.md`](jurisdictions/annex-ai-european-union.md)).

| Mode | Human role | When required |
| --- | --- | --- |
| **Notification** | The system acts autonomously and informs a human after the fact. | Low-consequence, readily reversible actions only. |
| **Delegation** | The system acts semi-autonomously within a bounded scope, subject to section 4.4 (Override, intervention, and stop). | Bounded, monitored operation where a human can interrupt at any time. |
| **Consultation** | The system advises; a human makes the decision. | Decision-support where the human is the decision-maker (AI as adviser). |
| **Confirmation** | The system proposes; a human verifies the output before it is relied on or executed. | Sensitive or material actions; probabilistic outputs used as evidence. |
| **Consent** | An affected person affirmatively opts in to the processing and, where applicable, to a solely-automated decision. | Where consent is the selected Article 6 lawful basis for processing; where explicit consent is relied on as the Article 22(2)(c) exception for a solely-automated decision with legal or similarly significant effect; and for sensitive-data or minors' processing where opt-in is required. |
| **Approval** | A human authorizes each action before the system executes it. | Destructive, financially material, or irreversible actions, and every other class that item 8 of the Prohibited decisions section of [`ai/charter-ai-actor-role-and-forum-standing.md`](charter-ai-actor-role-and-forum-standing.md) lists for an AI actor: outward-facing actions, and the categories of `AUTON-SEC-02`. |

The agent-permissions standard (section 6.4) defines three human-in-the-loop confirmation modes for agent actions. Per-action confirmation (each action confirmed; standing approval prohibited), which it applies to destructive or financially material actions, is how the Approval mode is carried out for those actions, consistent with the per-action confirmation that [`ai/charter-ai-actor-role-and-forum-standing.md`](charter-ai-actor-role-and-forum-standing.md) and `AUTON-SEC-02` in section 30 of the agentic-development-security standard require for permanently human-confirmed action classes. The other two are forms of the Confirmation mode: per-session confirmation (scope confirmed at session start; deviations require new confirmation) for bulk operations, and asynchronous approval (the agent produces a plan; a separate human approves before execution) for queued workflow actions. For a per-action confirmation, the approvers that section 24 of the agentic-development-security standard sets confirm or, for an action class it does not list, the overseer named in the oversight assignment, never simply whoever is in the session (section 6.4 of the agent-permissions standard). A per-session confirmation confirms the scope only. It never covers an action that needs per-action confirmation, and it does not replace the check of an output before the output is relied on (section 4.2).

### 4.3 When oversight is required

Human oversight is mandatory where an AI output or action may materially affect a person's rights, eligibility, access, employment, finances, health, safety, or legal exposure, or the organization's critical operations or regulatory reporting. The oversight mode is chosen from section 4.2 in proportion to consequence and reversibility: the more consequential and less reversible the action, the further toward the Approval end of the spectrum the design sits.

### 4.4 Override, intervention, and stop

Assigned overseers can, in real time, disregard, override, or reverse the output of a high-risk AI system, and can interrupt it through a stop function or safe-halt procedure (EU AI Act Article 14(4)(d) and (e)). The intervention path is tested, and its authority is recorded in the oversight assignment. For agentic systems, and for every system in Delegation mode, which section 4.2 allows only where a human can interrupt at any time, the organization extends this to an immediate stop of the system. The stop brings the system to a safe state; the system card records how (its field Intervenability and Safe-State Transition). For agentic systems, the human approval boundaries in section 24 of the agentic-development-security standard and the rate and chain-length limits in section 6.5 of the agent-permissions standard bound what the system may do between interventions.

### 4.5 Automation-bias prevention

Overseers are equipped and empowered to challenge AI outputs, not merely to rubber-stamp them (EU AI Act Article 14): they receive enough context to interpret and contest an output, are trained on the system's capabilities and limitations, and are not led to treat a probabilistic output as authoritative evidence without verification. Each assigned overseer completes human-oversight competency training upon oversight assignment and annually thereafter, covering the assigned system's capabilities and limitations, the override, intervention, and safe-halt procedures, and how to recognize and avoid automation bias, as [`governance/framework-human-capital-and-ethical-conduct.md`](../governance/framework-human-capital-and-ethical-conduct.md) (sections 5 and 7) and [`security/standard-security-awareness-and-training.md`](../security/standard-security-awareness-and-training.md) (section 4.2) schedule it. Oversight designs avoid conditions that induce automation bias (for example, time pressure that makes confirmation perfunctory).

### 4.6 Negative consent and opt-out

Where an affected person has a right to object to or opt out of automated processing, the default is the more protective state and the opt-out is honoured without penalty. A solely-automated decision with legal or similarly significant effect requires an exception of GDPR Article 22(2) and, absent one, a genuine human-in-the-loop path. The exceptions are: the decision is necessary for a contract with the person; the law of the Union or of a Member State that binds the controller authorizes it and itself lays down suitable measures to safeguard the person's rights, freedoms, and legitimate interests (Article 22(2)(b)); or the person has given explicit consent. On the contract and consent grounds, the person can at least obtain human intervention, express their point of view, and contest the decision (Article 22(3)). On every ground, the decision is not based on special categories of personal data unless Article 9(2)(a) or (g) applies and suitable safeguards are in place (Article 22(4)). See [`privacy/jurisdictions/annex-privacy-european-union.md`](../privacy/jurisdictions/annex-privacy-european-union.md) under "GDPR obligations relevant to AI". The applicable exception or human-review path is recorded in the automated-decision-making register. The ethical-use guideline's red line on autonomous consequential decisions about individuals without any human review (item 1 under "Red lines: AI uses that are not permitted") applies in addition to this path, so an Article 22(2) exception does not lift it. For automated-decision regimes other than EU GDPR Article 22, see the regimes that the automated-decision-making register lists in its Purpose section.

### 4.7 Disclosure

Where a person interacts directly with an AI system, that fact is disclosed to them as section 9.1 of the [AI compliance policy](policy-ai-compliance.md) requires. That section makes no exception; the exceptions in EU AI Act Article 50(1) limit only the provider's duty under that Article. The deployer of a high-risk AI system referred to in Annex III that makes decisions, or assists in making decisions, related to natural persons informs them that they are subject to the use of the system (EU AI Act Article 26(11); for law enforcement purposes, Article 13 of Directive (EU) 2016/680 applies). The same policy states the EU AI Act Article 50(3) notice in its section 4.1, the timing and accessibility rules of Article 50(5) in its section 9.1, and the rights to an explanation and to human review, with Article 86, in its section 9.3; for the notice to workers (Article 26(7)), see section 4.1 of this standard. The organization additionally provides how to reach a human and how to contest an outcome where a contest right applies.

## 5. Evidence requirements

- The oversight assignment for each system whose oversight design section 4.2 requires to name an interaction mode (overseer, mode, scope, review date) in the AI System Register, or, for any other system, the AI System Register's Human Oversight field recording `Not required` with the assessment rationale.
- For each such system, the oversight-mode selection rationale, tied to the system's consequence-and-reversibility assessment.
- Records of intervention-path testing (override and stop) for agentic and high-risk systems.
- The applicable Article 22(2) exception (or, where none applies, the human-in-the-loop path) for each solely-automated decision with legal or similarly significant effect, in the automated-decision-making register; and, also where an exception applies, evidence of the human review that the red line named in section 4.6 requires.
- Disclosure artefacts (the notices presented to affected persons).
- Overseer competence and training records.

## 6. Compliance notes

Oversight is proportionate: a purely informational, low-consequence system is not burdened with per-action approval, and a destructive agentic action is not governed by after-the-fact notification. The taxonomy exists so the chosen point on the spectrum is explicit and defensible rather than implicit. This standard states the requirement; the enforcing checks live in the AI audit-and-certification framework and the per-system impact assessment, and the register gates record the evidence above.

## 7. Framework alignment

The alignment below is analogical (each row aligns with or is informed by the cited reference), not a prescriptive crosswalk; the referenced instruments govern AI-system behaviour and management, whereas this standard governs the organization's oversight of that behaviour. AI-assurance references are verified against the canonical-citations register, except the Singapore IMDA and Canada TBS agentic-AI rows, which are unregistered advisory comparators.

| Framework | Reference | Relevance |
| --- | --- | --- |
| EU AI Act (Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744) | Article 14 | Human oversight of high-risk AI: competence, override and interruption, automation-bias prevention (sections 4.1, 4.4, 4.5). |
| EU AI Act (Regulation (EU) 2024/1689) | Article 26(2) | Deployer duty to assign oversight to competent, supported natural persons (section 4.1). |
| EU AI Act (Regulation (EU) 2024/1689) | Article 50 | Transparency to a person interacting directly with an AI system (section 4.7). |
| EU AI Act (Regulation (EU) 2024/1689) | Article 26(11) | Deployer duty to inform the natural persons that Article 26(11) names (section 4.7). |
| EU GDPR (Regulation 2016/679) | Article 22 | Right not to be subject to a solely-automated decision with legal or similarly significant effect; the Article 22(2) exceptions (contractual necessity, authorizing law, or explicit consent), noting that the Article 22(3) human-intervention safeguard applies to the contract and explicit-consent exceptions while the authorizing-law exception relies on that law's own suitable safeguards (sections 4.2, 4.6). |
| ISO/IEC 42001:2023 | §8.1 (Operational planning and control); control A.9.3 (Objectives for responsible use of AI system), with its Annex B.9.3 implementation guidance on human-oversight objectives | Human oversight embedded in the AI management system's operating controls (sections 4.1 to 4.4). |
| NIST AI RMF 1.0 (2023) | Appendix C, item 1 (an issue the framework lists for further consideration, not a function requirement) | The standard's oversight assignment and oversight modes (sections 4.1, 4.2). |
| ISO/IEC 23894:2023 | Clause 4, Table 1 principle "Inclusive" (stakeholder involvement) | Stakeholder participation in identifying where human oversight is needed and in defining fairness and bias concerns (sections 4.1, 4.3). |
| ETSI EN 304 223 V2.1.1 | Provision 5.1.4-1 (a recommendation) and Provision 5.1.4-3 (a requirement, under the condition that provision states) (Principle 4) | The standard's oversight assignment and tested intervention path (sections 4.1, 4.4) |
| Singapore IMDA Model AI Governance Framework for Agentic AI (v1.5, 2026) | §2.2.2 (Design for meaningful human oversight) | Voluntary governance alignment for the standard's oversight-mode, overseer-competence, and automation-bias controls (sections 4.1, 4.2, 4.5); unregistered advisory comparator, not a registered canonical citation |
| Canada TBS Guide on the Use of Agentic Artificial Intelligence | §5(c), (f), (j) | Voluntary comparator for the standard's oversight-mode, oversight-assignment, and stop controls (sections 4.1, 4.2, 4.4); unregistered advisory comparator, not a registered canonical citation |

---

Human oversight is the organization's assurance that an AI system's capability is exercised under human authority; it composes with the capability-is-not-authority principle, which fixes that the ability to act is never, by itself, the authority to act.
