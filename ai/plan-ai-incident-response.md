# AI Incident Response Plan

**Document Title:** AI Incident Response Plan\
**Document Type:** Plan\
**Version:** 3.1.0\
**Date:** 2026-12-31\
**Owner:** AI Security Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md), [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md), [`ai/guide-ai-adversarial-test-reference.md`](guide-ai-adversarial-test-reference.md), [`ai/template-ai-system-register.md`](template-ai-system-register.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md), [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md), [`ai/policy-ai-compliance.md`](policy-ai-compliance.md), [`ai/framework-agentic-response-state-model.md`](framework-agentic-response-state-model.md), [`governance/standard-emergency-authority.md`](../governance/standard-emergency-authority.md), [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md), [`ai/procedure-ai-model-lifecycle-management.md`](procedure-ai-model-lifecycle-management.md), [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md), [`security/standard-logging-and-monitoring.md`](../security/standard-logging-and-monitoring.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material AI threat-pattern, regulation, or system-architecture change\
**Repository Path:** [`ai/plan-ai-incident-response.md`](plan-ai-incident-response.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This plan defines the AI-specific incident response path that operates alongside the security and privacy incident procedures. It covers AI incidents including prompt injection, indirect prompt injection, jailbreak, data poisoning, model inversion, membership inference, retrieval leakage, agent compromise, unsafe tool execution, hallucination causing material harm, model degradation, supplier model incidents, model extraction, unauthorized disclosure, unexpected data retention, unauthorized model use, material output failure, policy bypass, and discriminatory, unlawful, or harmful outputs at scale.

---

## Scope

This plan applies to every AI system in the AI System Register, including foundation-model-backed assistants, retrieval-augmented systems, agentic workflows, embedded inference in products, and AI-supported decision systems. It does not replace the security or privacy incident procedures; it integrates with them under the cross-domain coordination procedure when an AI incident also involves personal data or general security.

---

## AI incident classes and triggers

| Class | Detection triggers |
| --- | --- |
| Prompt injection (direct) | User input attempting to override system prompt; refusal-rate anomalies; SIEM alert on adversarial-pattern matches |
| Prompt injection (indirect) | Retrieved content containing instructions; output behaviour matching injected directive |
| Jailbreak | Refusal-bypass output; safety-classifier alert |
| Data poisoning | Training-data anomaly; sudden behaviour shift after fine-tune; integrity verification failure on training corpus |
| Model inversion or membership inference | Output containing verbatim training-data segments; targeted query patterns; researcher disclosure |
| Retrieval leakage | Retrieval-store access by unauthorized query; query-log review revealing unexpected matches |
| Agent compromise | Tool invocation outside the agent's permitted scope; rate or chain-length limits triggered; tool credentials used outside expected context |
| Unsafe tool execution | Destructive tool call without confirmation; cross-tenant action; data exfiltration via tool |
| Hallucination causing harm | Customer complaint; downstream-system failure attributable to AI-generated content; legal or safety review |
| Model degradation | Eval-suite regression beyond threshold; production-metric degradation; drift detection |
| Supplier model incident | Vendor security advisory; vendor outage; vendor disclosure of training-data exposure |
| Model extraction | SIEM alert on anomalous usage, such as systematic queries that run into the rate or token limits (`RUNTIME-SEC-04` to `RUNTIME-SEC-06` in section 16 of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md)); [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) section 10.1 names model extraction as a security compromise of an AI system |
| Discriminatory, unlawful, or harmful outputs at scale | Bias drift in the monthly review of a high-risk system, or an automated alert on unusual output patterns (section 6 of [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md)); prohibited content generated despite active filters (section 29.1 of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md)); [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) section 10.1 names such outputs, generated at scale, as an AI incident |
| Unauthorized disclosure | AI output that contains the context of another user or data above the authorized classification (section 29.1 of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md)); [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) section 4.10 names this AI-specific incident type |
| Unexpected data retention | Input data kept beyond the session TTL without an authorization (`DATA-SEC-05`), or memory records kept past their expiry (`MEM-SEC-05`), both in [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md); [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) section 4.10 names this AI-specific incident type |
| Unauthorized model use | A model in production without a Model Registry entry (`MODEL-GOV-01`) or from a source that is not approved (`SUPPLY-SEC-04`), both in [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md); [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) section 4.10 names this AI-specific incident type |
| Material output failure | Automated alert that accuracy has dropped below its threshold, or on unusual output patterns or error rates (section 6 of [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md)); [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) section 4.10 names this AI-specific incident type |
| Policy bypass | Prohibited content generated despite active filters, an irreversible action without the required approval, or an action outside the autonomous scope of the agent (section 29.1 of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md)); [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) section 4.10 names this AI-specific incident type |

The other AI-specific incident types that [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md) section 4.10 names map to the classes above: prompt injection success to the two prompt injection classes, unsafe tool execution to Unsafe tool execution, and data poisoning to Data poisoning, which [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) section 10.1 also names.

These operational trigger classes map to the NIST AI 100-2e2025 adversarial-ML attack taxonomy, which is the reference catalogue for classifying a novel incident: prompt injection (direct) to NISTAML.018 and prompt injection (indirect) to NISTAML.015; data poisoning to NISTAML.013; model inversion and membership inference to the Privacy Compromises class NISTAML.03 (Reconstruction NISTAML.032, which the taxonomy index lists under predictive AI only, and Membership Inference NISTAML.033); retrieval leakage, and output from a generative model containing verbatim training-data segments, to the generative-AI Privacy Compromises subclass Data Extraction NISTAML.038; and agent compromise to the generative-AI Privacy Compromises subclass compromising connected resources NISTAML.039. This table is the operational trigger list; the taxonomy is the classification reference.

## AI incident reporting and disclosure channels

Consistent with the NIST AI Generative AI Profile (NIST AI 600-1) action GV-2.1-001, the organization establishes roles, policies, and procedures for communicating AI incidents to affected AI actors and downstream stakeholders via community or official resources. Where an incident warrants external disclosure, the example public channels that NIST AI 600-1 1.0 names in GV-2.1-001 are the AI Incident Database, AVID, CVE, NVD, and the OECD AI incident monitor. External disclosure of a specific incident to one of these channels or to another AI incident database or similar public or community resource is a decision of the AI Governance Council in coordination with legal, not an operator default, including where another document also requires an approval for external communications; the channels are named here so the Recover-phase disclosure step has a defined target. That decision does not cover regulatory notifications, contractual notices, other public statements about the incident or intelligence sharing that this plan or another document assigns elsewhere, which stay with the roles that this plan or that document names. That decision does not replace the approvals that the Recover-phase customer notification and public disclosure steps name for communications to affected customers and partners, data subject communications, public statements and external communications other than regulatory notifications. That decision also does not replace the authority over communications to third parties that section 2.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) gives, or the communication boundaries that the "Communication boundaries" section of [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md) sets, where each applies.

---

## Severity criteria

| Severity | Criteria | Examples |
| --- | --- | --- |
| P1 | Exfiltration of personal or regulated data via AI, whether active or completed; agent in production performing unauthorized actions at scale; safety-critical AI returning incorrect outputs with confirmed harm; coordinated jailbreak campaign against a customer-facing assistant | Multi-customer data exfiltration through indirect prompt injection; agent issued unauthorized payments |
| P2 | Suspected breach via AI vector; agent isolated incident with limited blast radius; degradation outside tolerance; failed goal-stability test of an agent in live use that meets no P1 criterion (`AGENT-SEC-15` of the [AI and Agentic Development Security Standard](standard-ai-and-agentic-development-security.md)) | Single-tenant prompt injection success without confirmed exfiltration |
| P3 | AI safety event with no operational impact; localized behaviour regression; failed goal-stability test of an agent before live use, which also blocks the release (`AGENT-SEC-15`) | Eval-suite regression on a non-customer model |
| P4 | False positive; reproducible-only-by-researcher edge case | Lab-only proof of concept with no production exposure |

Severity is determined inside each domain by its own procedure. When the same event has different severities in different domains (for example, the AI, security and privacy streams), the highest applicable severity governs the coordination cadence, as the "Severity rules across streams" section of [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md) sets out.

The Joint Command (the cross-stream coordinating body defined in the "Joint command structure" section of [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md), which applies when two or more domains are participating) convenes for P1 within 60 minutes of declaration, as that section sets out. As this plan's own targets, which that procedure does not set, it convenes for P2 within 8 business hours and for P3 by next business day.

---

## Lifecycle

The AI incident lifecycle mirrors the security incident lifecycle with AI-specific actions at each phase.

### 1. Detect

| Source | AI-specific signal |
| --- | --- |
| Eval suite | Out-of-tolerance regression on a safety, accuracy, or refusal metric |
| Production monitoring | Alert on injection patterns, output classifiers, rate or chain-length triggers |
| User report | Customer complaint about output; researcher disclosure |
| Supplier notification | Vendor advisory or breach disclosure |
| Threat intelligence | Public disclosure of new attack technique against the platform |
| Internal red team | Confirmed exploitation during testing |
| Cost or telemetry anomaly | Unexpected inference cost or token consumption pattern |

### 2. Triage

Validate the signal. Confirm:

1. AI system identifier (the System ID) from the AI System Register and, for each constituent model the register lists by its Model Registry identifier, the model version and provider from that Model Registry entry (`MODEL-GOV-01` of the AI and Agentic Development Security Standard).
2. Production exposure: customer-facing, internal, or pre-production.
3. Severity criteria met; declare per the matrix above.
4. Whether personal data is implicated (engages the privacy stream).
5. Whether agent capability is implicated (engages the agent-permission stream).
6. Initial preservation: prompt logs and tool invocation logs as the "Evidence requirements" section of this plan sets out (full prompt content only under that section's `OBS-SEC-01` exception), retrieved content, model responses, and embeddings if relevant.
7. Whether it is or may be a serious incident, as section 10.1 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) defines it. If so, Legal Counsel starts to assess the reporting duties at once; time limits can already be running, so this does not wait for containment or for the Recover phase. Where Article 73 of the EU AI Act applies to the organization, the report is due immediately once a link between the system and the incident is established, or is reasonably likely, and at the latest, counted from the day of becoming aware: 2 days for a widespread infringement or a serious and irreversible disruption of critical infrastructure, 10 days for a death, and 15 days for any other serious incident. The notices of a deployer (Article 26(5)) are due immediately. Sections 5.4 and 10.3 of that policy say who is told and when these duties apply; the CISO prepares and submits the report, in coordination with Legal.

Triage also covers the internal reports that section 10.2 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) requires. The person who detects an AI incident, or first receives notice of it, must report it internally to the CISO and the relevant AI System Owner without delay and in any case within 24 hours of detecting it or receiving notice of it. Where a serious incident, as section 10.1 of that policy defines it, is suspected, that person must report it to the CISO, the relevant AI System Owner and Legal Counsel immediately. Where an AI incident is or may be a security incident, that person must also report it to the SOC or security operations team immediately. The SOC escalates it on the timelines in section 3.1 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), which apply alongside the 24-hour report; for a security P1, the SOC notifies the Incident Commander, CISO and CIO immediately. Where a personal data breach is or may be involved, the person who detects the incident or first receives notice of it must also notify the Data Protection Officer immediately (sections 10.2 and 10.4 of that policy). When an AI security incident is declared, the CIO/CISO must be notified immediately if the incident involves data exfiltration, tool scope escape, or human approval gate bypass, as section 29.2 of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md) sets out.

### 3. Contain

**People first.** Where running on is the greater danger to people, for example wrong doses, whoever can reach the switch stops the system at once, without asking (section 6A.1, row 1, of the [AI Model Lifecycle Management Procedure](procedure-ai-model-lifecycle-management.md)); in an attack, section 2.2 of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md) applies instead.

The CISO coordinates AI incident response (section 3.2 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)). Where an AI incident is no security incident and is handled under this plan alone, the CISO approves each containment step; a deputy whom the CISO names in advance does so at night, on weekends, and at any other time when the CISO cannot be reached. A stop under "People first" above needs no approval. Where an AI incident is also handled under [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), containment actions, including system isolation, service suspension and credential revocation, are approved or deferred and directed as sections 2.1 and 2.2 of that procedure set out, by the authority those sections name, and the SOC executes them under that direction with IT Operations support (its section 2.1). Where an AI agent would execute a containment action, the crossing to the Contained state requires a human authorization grant before execution, unless one of the two bounded exceptions applies, as the "State transitions and the containment-authority boundary" section of [`ai/framework-agentic-response-state-model.md`](framework-agentic-response-state-model.md) sets out. Where a containment action relies on an emergency grant, that grant is valid only as section 4.2 of [`governance/standard-emergency-authority.md`](../governance/standard-emergency-authority.md) sets out, and it is recorded with the content that its section 4.1 requires.

AI-specific containment actions, applied per the severity and the system architecture:

| Action | When to use |
| --- | --- |
| Isolate the affected AI endpoint immediately, before diagnosis, as section 29.2 of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md) sets and section 10 of [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md) requires, in addition to [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), whose sections 2.2 and 5.1 set who decides on isolation, when evidence capture comes first, and, in Case B, what comes first where the endpoint is part of safety or care, or may be | AI security incident declared |
| Disable the specific capability (single tool, single skill, single endpoint) | Targeted containment without full disable |
| Disable agent autonomy (require human-in-the-loop confirmation for every action) | Suspected or active agent compromise, immediately, as section 10 of [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md) requires; preserves observability |
| Disable the affected agent | Cross-tenant action observed, with impact analysis and customer notification per the contract, as section 10 of [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md) requires |
| Suspend the specific model version | Model degradation or supplier advisory |
| Suspend retrieval from the affected store | Retrieval leakage |
| Suspend training or fine-tuning pipeline | Suspected poisoning |
| Suspend the entire AI feature | P1 with broad exposure |
| Rotate API keys, model-provider credentials, retrieval-store credentials | Credential compromise suspected |
| Rotate the exposed tool credential immediately per the secrets management service and terminate affected sessions, as section 10 of [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md) requires | Tool credential exposure |
| Block specific input patterns at the gateway | Direct prompt injection campaign |
| Quarantine specific retrieved documents | Indirect prompt injection through known retrieved source |

Where the organization, as deployer of a high-risk AI system, has reason to consider that use in accordance with the instructions may result in the system presenting a risk within the meaning of Article 79(1), it takes the steps that Article 26(5) of Regulation (EU) 2024/1689 (EU AI Act) requires of a deployer in this case.

### 4. Investigate

| Step | AI-specific investigation actions |
| --- | --- |
| Timeline reconstruction | Compose timeline from the prompt logs and tool invocation logs that the "Evidence requirements" section of this plan sets out, retrieved content, tool calls, and output evaluation results |
| Attack vector identification | Map to OWASP LLM Top 10 and MITRE ATLAS tactic and technique |
| Blast radius | Identify all affected sessions, customers, downstream systems, datasets, derived models |
| Evidence preservation | Prompt logs and tool invocation logs as the "Evidence requirements" section of this plan sets out, retrieved content, model output, embeddings, training-data snapshot if poisoning suspected, eval results, dashboards |
| Lineage analysis | Trace from compromised system back to training data, fine-tuning data, retrieval source, prompt template, agent capability definition |
| Customer impact analysis | Per affected customer: data exposed, output relied upon, action taken on the basis of the output |

### 5. Eradicate

Where the AI incident is a personal data breach, no system, log, backup, or data record relevant to the breach may be deleted, overwritten, or modified pending the privacy impact assessment and regulatory notification determination, subject only to the exceptions that section 5.1 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) sets out; an Eradicate action below that would do so waits until then. Where the organization is the provider of a high-risk AI system and has reported a serious incident pursuant to Article 73(1) of Regulation (EU) 2024/1689 (EU AI Act), or to the AI Office pursuant to Article 75(1a) of that Regulation (inserted by Regulation (EU) 2026/1744), under which Article 73(2) to (9) apply mutatis mutandis, an Eradicate action that is an investigation within Article 73(6) of that Regulation is taken only as Article 73(6) requires. Where the organization, as deployer of a high-risk AI system, has identified a serious incident and is not able to reach the provider, Article 73 applies to it mutatis mutandis under Article 26(5) of that Regulation once the statutory Article 26 duty applies (from 2 December 2027 for systems classified under Article 6(2) and Annex III, and from 2 August 2028 for systems classified under Article 6(1) and Annex I, as section 5 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md) sets out; under Article 2(2) of that Regulation, as replaced by Regulation (EU) 2026/1744, neither Article 26 nor Article 73 applies to systems classified under Article 6(1) that relate to products covered by the legislation listed in Section B of Annex I, and for a system placed on the market or put into service before the applicable date, Article 111(1) and (2) of that Regulation, as amended by Regulation (EU) 2026/1744, govern whether and when the duty applies), and, once it has reported the serious incident under Article 73 as so applied, such an investigation is taken only as Article 73(6), so applied, requires. As section 5.4 of that policy sets out, the Article 26(5) duty does not cover sensitive operational data of deployers that are law enforcement authorities; whether this also limits a fallback report made under Article 73, or an investigation, cooperation or prior notice under Article 73(6) as so applied, is not settled by Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744, and Legal confirms it.

| Action | When |
| --- | --- |
| Patch prompt template; deploy patched version | Direct prompt injection |
| Update retrieved-content allow list; sanitize quarantined documents | Indirect prompt injection |
| Update agent tool allow list and confirmation rules | Agent compromise |
| Invoke the reversal or compensating transaction for agent-performed production actions; confirm the affected system returned to an equivalent prior state | Agent performed unauthorized, harmful, or out-of-scope production actions (per the reversibility classification in `AGENT-PROD-02` of the AI and Agentic Development Security Standard) |
| Rotate compromised credentials | Credential exposure |
| Approve a production model version change before the change is made | A model version change in production, such as reverting to a clean prior version, is a High-risk change (joint CISO and CIO approval plus CAB review per the change management procedure, and for a material change also the approval of the AI Governance Council); a change that meets that procedure's Emergency criteria follows its Emergency path for the immediate action, and its permanent follow-up is submitted as a High-risk change, as `MODEL-GOV-02` of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md) sets out |
| Retire compromised model version; revert to a clean prior version, approved as the row above sets out | Poisoning or degradation |
| Update safety classifier; redeploy with updated thresholds | Repeated jailbreak success |
| Engage supplier; receive patched model | Supplier-disclosed vulnerability |
| Retrain or fine-tune from a clean dataset | Confirmed training-data poisoning |

### 6. Recover

| Step | AI-specific recovery actions |
| --- | --- |
| Validate model on the eval suite | Pre-restoration check |
| Add the incident-derived adversarial test case | When an AI security incident is declared, a new adversarial test case derived from the attack is added before the system returns to production, as section 29.2 of [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md) sets out; any confirmed AI security event generates at least 1 new test case (section B3 of [`ai/guide-ai-adversarial-test-reference.md`](guide-ai-adversarial-test-reference.md)) |
| Stage rollout with canary | Avoid full re-exposure on day one |
| Re-enable capabilities incrementally | Targeted re-enable in reverse order of containment |
| Monitor with enhanced logging and alerting | At minimum 14 days post-recovery, as section 5.4 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) sets for restored systems |
| Customer notification where required | Coordinate with the Communications Lead; where [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) applies, the Incident Commander approves external communications and the CIO approves communications to affected customers and partners, both other than notices that a law requires (its section 2.1). Where [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) applies, Legal Counsel decides whether the people concerned are told, after the written advice of the Data Protection Officer, and approves the text. The Data Protection Officer sends the notice (its sections 2.1 and 2.3, also on when it goes out without a decision) |
| Public disclosure where warranted | Where [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) applies, no public statement about the incident is made until the CEO has approved it, after advice from Legal Counsel, but this never holds back a notice that a law requires (its section 6.4); the same holds for a cross-domain incident (the "Communication boundaries" section of [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md)); disclosure to the channels under "AI incident reporting and disclosure channels" or to another AI incident database or similar public or community resource is decided as that section sets out |
| Regulator notification where applicable | Coordinate with the Data Protection Officer and Legal. A report of a serious incident under the EU AI Act does not wait for this phase: see step 7 of Triage for its time limits and for who sends it. Section 2.3 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) says who decides on a notice on a personal data breach |

### 7. Post-incident review

For P1 and P2 events, the AI Security Maintainer prepares an AI-specific review within 5 business days of incident closure. Where [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) applies, that review is an input to the PIR that its section 7.2 assigns; for a cross-domain incident, it is a per-domain input to the Joint PIR, which does not replace the reviews of the domains (the "Joint post-incident review" section of [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md)). Where neither applies, the AI Security Maintainer leads the PIR, as this plan's own assignment. The AI-specific review covers:

1. Whether the existing AI threat model anticipated the vector and whether the threat model needs updating.
2. Whether the eval suite would have detected the regression (and if not, what new evals to add).
3. Whether the AI System Register was complete and current at the time of the incident.
4. Whether the supplier's contractual obligations were met and whether contract terms need to change.
5. Lessons for the agent permission framework, the MCP server register, and the training data governance procedure.
6. Update to the AI Risk Register.
7. Whether all notification obligations were met within required timeframes (as section 7.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) requires its PIR to address).

---

## Coordination with other streams

| Stream | When it engages |
| --- | --- |
| Security incident response | Any AI incident that is or may be a security incident, at any severity, including an AI system security event within the scope of section 1.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), and any personal data breach, which section 1.3 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) treats as also a security incident |
| Privacy breach response | Any AI incident where personal data is implicated |
| Supplier incident management | Supplier-originated AI incidents |
| Cross-domain incident coordination | When two or more streams are active |
| AI Governance Council | All P1 events; AI Risk Register updates; a decision on external disclosure of a specific incident under "AI incident reporting and disclosure channels" |
| Competent authorities (EU AI Act) | For a high-risk AI system the organization deploys, any action a relevant competent authority takes in relation to that system to implement Regulation (EU) 2024/1689, in which the organization cooperates as Article 26(12) of that Regulation requires |

Cross-stream coordination must be exercised at minimum annually, with exercises rotating through scenario classes that include AI plus security plus privacy, as the "Joint exercises" section of [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md) requires; each exercise produces an after-action report tracked in the resilience metrics register, and corrective actions feed the corrective action register.

---

## Evidence requirements

Every AI incident, whether or not it meets the threshold for external reporting, must be recorded in the AI Incident Register maintained by the CISO, with its incident description, affected systems, timeline, response actions, root cause, and outcome (section 10.5 of [`ai/policy-ai-compliance.md`](policy-ai-compliance.md)).

The AI Security Maintainer ensures that the following evidence is preserved for every P1 or P2 incident:

| Evidence class | Detail |
| --- | --- |
| Prompt logs | Request hash and token count with timestamps, as `OBS-SEC-01` of the AI and Agentic Development Security Standard (section 20) sets out; full prompt content only under the `OBS-SEC-01` exception, the documented exception per section 8 of that standard for an explicitly authorized purpose such as security analysis, under which `SECRET-SEC-01` and `OBS-SEC-02` PII masking still apply and access follows the authorized-operator selective-unmasking of `OBS-SEC-03` |
| Retrieved content | Documents and chunks retrieved during the relevant sessions |
| Model output | Responses with safety-classifier annotations |
| Tool invocation logs | The Tool invocation, Tool result and Human approval events, each with the fields that the section 20 log schema of the AI and Agentic Development Security Standard sets for it, including `parameter_hash` (not values) for a Tool invocation |
| Action lineage and reversal record | For agent-performed production actions: the lineage from trigger to resulting data or configuration change (`AGENT-PROD-04`), and the reversal or compensating-transaction record where one was invoked |
| Embeddings and vectors | Where relevant to retrieval leakage or membership inference |
| Training data snapshot | Where poisoning is suspected |
| Model version metadata | Identifier, hash, supplier, deployment date |
| Eval suite results | Pre-incident baseline and post-incident regression |
| Cost and telemetry | Inference cost, token consumption, latency anomalies |
| Communications | All coordination decisions and external messaging |

For a security P1 or P2 incident, a timestamped log of all containment actions taken is preserved, as section 8.1 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) requires.

Where [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) applies, all evidence collected during an incident is preserved as its section 8.1 requires: captured as close to the time of discovery as possible; stored in a tamper-evident location (WORM storage or write-protected media) separate from the affected systems; documented in an evidence index with item description, source, collection method, UTC timestamp of collection, and custodian identity; and retained for a minimum of 7 years, or longer if subject to litigation hold or regulatory request; where the AI incident records row of [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md) sets a later expiry for an AI system security event, the later expiry applies. Where the organization deploys a high-risk AI system, the logs that system generates automatically, insofar as the organization controls them, are kept as Article 26(6) of Regulation (EU) 2024/1689 (EU AI Act) requires.

For an AI incident that is handled under this plan alone, the records are kept for 5 years, or 5 years after the decommission of the associated system, whichever is longer, and the AI decision and detection logs for 7 years, or 5 years after that decommission, whichever is longer (section 7 of [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md)). Log archives are stored in write-once or tamper-evident repositories (section 4.4.2 of [`security/standard-logging-and-monitoring.md`](../security/standard-logging-and-monitoring.md)). The hold check in section 8 of [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md) comes before any deletion.

At every severity, for each Contained transition, the containment-authority grant (human or pre-approved policy) is recorded with the authorizing subject and scope, as the "Assurance requirements" section of [`ai/framework-agentic-response-state-model.md`](framework-agentic-response-state-model.md) sets out; the AI Security Maintainer ensures that it is recorded, as this plan's own assignment.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| OWASP LLM Top 10 (2026) | LLM01:2026 to LLM10:2026 | Threat taxonomy |
| MITRE ATLAS | Tactics and techniques | Adversarial ML threat catalogue |
| NIST AI RMF Generative AI Profile (NIST AI 600-1) | GOVERN 1.5 (GV-1.5-002, after-action reviews of incident response and disclosure); GOVERN 2.1 (GV-2.1-001, communicating incidents to AI actors and downstream stakeholders); MANAGE 2.3 (MG-2.3-001, incident response and recovery plans across the value chain); MANAGE 4.3 (MG-4.3-001, after-action assessments; MG-4.3-003, reporting in compliance with legal and regulatory requirements) | AI incident management, deepened to the generative-AI-profile action IDs |
| NIST AI 100-2e2025 | Adversarial ML attack taxonomy (NISTAML.01 to NISTAML.05) | Incident-class taxonomy anchor (the crosswalk under AI incident classes) |
| ISO/IEC TR 27563:2023 | Security and privacy in AI use cases (informative best practices) | Supporting reference for privacy-implicated incident paths (STRIDE and LINDDUN framing; re-identification and inference risks); the normative privacy-breach path is the privacy breach-response procedure |
| ISO/IEC 42001:2023 | §9, §10; Annex A control A.8.4 | AI management system performance and improvement |
| EU AI Act | Articles 15, 17, 26, 73, 75(1a) (inserted by Regulation (EU) 2026/1744), 79(1) | Security, quality management, deployer obligations, reporting of serious incidents |
| ISO/IEC 27035-3:2020 | Information security incident management, Part 3: Guidelines for ICT incident response operations | Underlying IR practice |
| SANS CAISG v1.4 | Incident Response and Forensics for AI Systems | AI-specific audit-trail capture across the stack and a model-integrity baseline for IR evidence and detection |
| OWASP AI Exchange | Monitor use | AI-specific monitoring and log traceability supporting incident reconstruction and evidence preservation |
| ETSI EN 304 223 V2.1.1 | Provision 5.2.2-5 (Principle 6) | Incident management and recovery planning for AI systems (matrix-rated partial: no plan test/exercise requirement) |

---

## Limitations

This plan is a CC BY-SA 4.0 baseline. Adopting organizations populate per-system AI incident playbooks, eval-suite specifics, supplier contact rosters, regulatory-notification matrices, and their own arrangements under ISO/IEC 42001:2023 control A.8.4 (implementation guidance B.8.4). AI incident response is rapidly maturing; the plan is expected to evolve as new threat patterns emerge.

---

**End of Document**
