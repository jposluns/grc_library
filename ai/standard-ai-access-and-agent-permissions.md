# AI Access and Agent Permissions Standard

**Document Title:** AI Access and Agent Permissions Standard\
**Document Type:** Standard\
**Version:** 0.4.0\
**Date:** 2026-12-31\
**Owner:** AI Security Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md), [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md), [`ai/register-mcp-server.md`](register-mcp-server.md), [`ai/register-model-registry.md`](register-model-registry.md), [`ai/plan-ai-incident-response.md`](plan-ai-incident-response.md), [`security/policy-identity-and-access-management.md`](../security/policy-identity-and-access-management.md), [`security/standard-privileged-access-management.md`](../security/standard-privileged-access-management.md), [`security/procedure-access-control.md`](../security/procedure-access-control.md), [`security/standard-logging-and-monitoring.md`](../security/standard-logging-and-monitoring.md), [`ai/standard-ai-human-oversight.md`](standard-ai-human-oversight.md), [`ai/charter-ai-actor-role-and-forum-standing.md`](charter-ai-actor-role-and-forum-standing.md), [`ai/standard-ai-model-succession-and-identity.md`](standard-ai-model-succession-and-identity.md), [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`ai/matrix-etsi-sai-baseline-alignment.md`](matrix-etsi-sai-baseline-alignment.md), [`governance/standard-delegation-of-authority.md`](../governance/standard-delegation-of-authority.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material agent capability, threat-pattern, or supplier integration change\
**Repository Path:** [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard defines the access governance for AI systems and agents: who can use which AI capability, what an AI agent is permitted to do on the user's behalf, how identity propagates through agentic actions, and how access is reviewed. It extends the identity and access management policy to the AI-specific surface where the actor is not a person but a model invoking tools.

---

## 2. Scope

This standard applies to:

1. **Human access to AI capabilities.** Who can use an AI feature; what data flows into the model; what outputs the user receives.
2. **Service-to-AI access.** Backend systems invoking a model API; the identity, scope, and rate limits of the calling service.
3. **AI-to-tool access (agentic).** A model invoking external tools or APIs on a user's or service's behalf.
4. **AI-to-data access (retrieval and context).** A model retrieving documents, embeddings, or other context from data stores.
5. **AI-to-AI access.** A model invoking another model (orchestration, classifier cascades, ensembles).

It does not replace the general IAM policy and standards; it overlays them where the actor or the action is AI-mediated.

---

## 3. Principles

| Principle | Statement |
| --- | --- |
| Least privilege | Each AI system, each agent capability, and each tool invocation operates with the narrowest set of permissions sufficient for the task. |
| Separation of identities | AI agents have distinct service identities from the users they serve; the agent's identity does not impersonate the user end-to-end. |
| Bounded autonomy | Agentic actions outside a defined safe envelope require human confirmation; the envelope is explicit and minimal. |
| Auditable propagation | Every tool invocation is logged with the agent identity, the user identity on whose behalf the agent acted, the tool name, a hash of the arguments in place of their values (section 6.6), and the outcome. |
| Default deny | New tools, new data scopes, new model capabilities are unavailable until explicitly approved. |
| Symmetric controls | Permissions for AI actors are reviewed and re-certified on the same cadence as human privileged access. |

---

## 4. Human access to AI capabilities

| Control area | Requirement |
| --- | --- |
| AI feature access | Per-feature access is granted by role per the AI System Register; access reviews follow the IAM access review cadence |
| Sensitive AI features | AI features that operate on Confidential or Restricted data require additional approval per the data classification standard |
| Personal data input restrictions | Users entering personal data into an AI feature must be informed per the privacy notice; the feature must indicate the supported data classes |
| Data egress controls | DLP controls apply to AI-feature interactions; sensitive content is detected at the boundary |
| Audit | All user-AI interactions on production features are logged at the metadata level; full-content logging is restricted per privacy and risk policy |
| Termination handling | Access to AI features is revoked at the same cadence as other access on termination or transfer |

---

## 5. Service-to-AI access

Backend services that invoke a model on behalf of the organization:

| Control area | Requirement |
| --- | --- |
| Service identity | Each calling service has its own identity; no shared service identities across systems |
| Credential lifecycle | API keys and tokens are managed in the secrets management service; rotation per the cryptographic key lifecycle framework |
| Scope binding | The service identity is scoped to specific endpoints, models, or capabilities; cross-scope use requires explicit permission |
| Rate and cost limits | Each service identity has a rate limit and a cost ceiling consistent with capacity planning and cost governance |
| Tenancy | Where the AI provider is multi-tenant, the service identity ensures that tenant isolation holds end to end |
| Network controls | Egress from the service to the AI provider is constrained to the provider's documented endpoints |

---

## 6. AI-to-tool access (agentic systems)

Agentic systems where a model invokes tools (functions, APIs, scripts) on behalf of a user or service.

### 6.1 Tool allow-list

| Requirement |
| --- |
| Each agent has an explicit tool allow-list; tools not in the allow-list cannot be invoked |
| The allow-list is reviewed at minimum quarterly and at every material capability change, including every release that adds tools |
| Tools are classified by risk into this standard's own four classes (Read-only Low; Write Low; Write Sensitive; Destructive). Read-only Low: the tool only reads. Write Low: every change that it can make is classified as low-risk and reversible in the agent's governance documentation (`AGENT-SEC-06`). Destructive: it can delete, truncate, or change in mass (`AGENT-SEC-10`), or do anything that remains Irreversible (`AGENT-PROD-02`). Write Sensitive: every other write. In doubt, the higher class applies. For the agentic development security standard's `AGENT-SEC-11` (section 10), each class maps to that control's action classes: Read-only Low to Read; Write Low, Write Sensitive and Destructive to Write, Send, Execute or Deploy, according to the action the tool performs; the approval rule `AGENT-SEC-11` sets for the class applies, together with `AGENT-SEC-06` for every write tool; that control's low-risk and reversible exception does not reach a tool that performs an action that standard's principle P-05 lists; for database writes, its `AGENT-SEC-10` applies instead of both |
| Every action in a class that remains Irreversible under the agentic development security standard's `AGENT-PROD-02` (section 35), every action in a category listed in its `AUTON-SEC-02` (section 30), and every other outward-facing action requires per-action human confirmation (section 6.4) whatever its tool risk class; such an action is never covered by per-session confirmation or a standing grant, consistent with item 8 of the Prohibited decisions section of [`ai/charter-ai-actor-role-and-forum-standing.md`](charter-ai-actor-role-and-forum-standing.md) |
| An outward-facing action is an act with effect outside the organization: sending a message to somebody outside, making a payment, placing an order, publishing a post, or sending the organization's data out. A search, or another request that only reads, is not one. But if its words hold personal data, or data classified Confidential or Restricted, it counts as sending data out, and a person confirms it each time. The runtime or gateway (section 6.1.1), not the model, checks the words before they leave; where it cannot tell, a person confirms. "Outward-facing" in item 8 of that Prohibited decisions section is read in the same way. What this row says of a search or another request that only reads also holds for sending data outside the organizational cloud tenant in `AUTON-SEC-02`; apart from that, every category there applies in full. A confirmation lifts no ban, such as the one on secrets and personal data in tool calls in principle P-08 (section 4) of the agentic development security standard |
| Other tools rated Write Sensitive or Destructive require human confirmation per invocation, except a Write Sensitive tool that makes only routine database writes (`AGENT-SEC-10`), or one the agent's governance documentation explicitly classifies as low-risk and reversible under `AGENT-SEC-06` (section 10 of the agentic development security standard) and that performs no action that standard's principle P-05 lists; a Destructive tool has no such exception, consistent with item 8 of the charter's Prohibited decisions section |
| Tool definitions explicitly document expected input schema, side effects, and a reversibility classification (Reversible, Compensable, or Irreversible) per the agentic development security standard's `AGENT-PROD-02`; Reversible and Compensable tools document their reversal or compensating mechanism |

#### 6.1.1 Agent self-protection (defence in depth)

The tool allow-list is enforced outside the model, not by the model. Prompt injection can attempt to convince a model to call tools outside its declared list; the controls below assume the model may be coerced and therefore enforce the allow-list at a layer the model cannot bypass:

| Control area | Requirement |
| --- | --- |
| Allow-list enforcement point | Enforced at the agent-runtime or gateway layer that mediates between the model and the tool; not by the model itself |
| Tool registration | Tools are registered out-of-band; the agent cannot register or expand its own tool set at runtime |
| Schema validation | The runtime validates every tool invocation's arguments against the registered schema; arguments outside the schema are rejected |
| Untrusted-content marker | Content that originated outside the trusted prompt boundary (retrieved documents, user uploads, web content) is marked as untrusted; tool invocations derived from instructions inside untrusted content are blocked or require step-up |
| Cross-tool data flow | Data returned by one tool is not silently fed as instructions to the next; the runtime treats inter-tool data as content, not instruction |
| Privilege escalation | The agent cannot upgrade its own scope (Bounded → Operational → Cross-system) at runtime; scope is set at session start and is immutable until the next approval |
| Logging | Attempts to invoke tools outside the allow-list, attempts to construct out-of-schema arguments, and prompt-injection markers are logged at high priority and route to security monitoring |
| Execution isolation | Code-executing agents run in an isolated sandbox as `AGENT-SEC-14` (section 10 of the agentic development security standard) sets for code-executing agents: no network access except to explicitly allow-listed endpoints, and no persistence between sessions |

See also the OWASP MCP Top 10 (2025, Beta) categories MCP02:2025 Privilege Escalation via Scope Creep, MCP03:2025 Tool Poisoning, and MCP10:2025 Context Injection & Over-Sharing, and the AI agent threat model in the agentic development security standard, whose threat category TC-09 (MCP-Specific Threats) is the source of the terms tool poisoning, context contamination and permission escalation.

### 6.2 Agent capability scopes

Each agent runs within a defined capability scope. Three levels are recognized:

| Scope | Definition | Approval |
| --- | --- | --- |
| Bounded | Read-only operations on a defined dataset; output to the user only | Service-owner approval |
| Operational | Read and write within a single system; defined safe actions only | AI Security Maintainer plus service-owner approval |
| Cross-system | Read or write across multiple systems; capability to chain actions | AI Security Maintainer plus CISO approval; impact assessment required |

Cross-system agents must additionally satisfy these controls of the agentic development security standard, which keep duties apart: an agent never changes its own permission grants, which takes a separate privileged process with human approval (`AGENT-SEC-03`); a called agent checks the caller and the parameters itself (`AGENT-SEC-04`); and the approvers of section 24 are people, two of them where that table names two.

Operational and Cross-system scope is granted only after the production-authority precondition (`AGENT-PROD-01` in the agentic development security standard) is satisfied and evidenced: permission boundaries, immutable auditability, tested reversibility, and named human accountability are designed, tested, and governed before autonomous or semi-autonomous production execution is authorized. Bounded (read-only) scope is exempt.

For an action-capable agent (an AI actor under [`ai/charter-ai-actor-role-and-forum-standing.md`](charter-ai-actor-role-and-forum-standing.md)), its capability scope, tool allow-list and other access grants are revoked when they are no longer needed, when the agent's version or scope changes, when the person who granted them or the agent's accountable owner changes role or leaves, when the agent is taken out of use (section 4.4 of the [Delegation-of-Authority Standard](../governance/standard-delegation-of-authority.md)), or when a review finds them unwarranted; revocation takes effect promptly and its downstream effects are confirmed, as that charter's Operating procedures section sets for an AI actor's grants. A successor version does not inherit them: access moves to the successor by re-issuance to the successor's identity, scoped to the minimum its task requires, and, on successful transition, the predecessor's access is revoked and the revocation confirmed, per section 7 of [`ai/standard-ai-model-succession-and-identity.md`](standard-ai-model-succession-and-identity.md). The IT Operations / Identity Team performs each revocation and re-issuance named above, as it provisions and deprovisions access under the Roles and responsibilities section of [`security/procedure-access-control.md`](../security/procedure-access-control.md); a re-issuance is approved as the scope table above sets for the scope re-issued, subject to the production-authority precondition (`AGENT-PROD-01`) above where it applies; any other access grant re-issued is approved as section 1 (Access request and approval) of that procedure sets for that access, and any privileged access re-issued, within a capability scope or not, also as that section sets for privileged access. Where a grant is a delegation, the grantor can revoke it, as section 4.4 of [`governance/standard-delegation-of-authority.md`](../governance/standard-delegation-of-authority.md) sets, and a successor's delegation is a fresh delegation instrument naming the successor as grantee, from a grantor who actually holds the authority, as section 4.2 of that standard and section 7 of the succession standard set.

### 6.3 Identity propagation

| Control area | Requirement |
| --- | --- |
| User on whose behalf the agent acts | Identity captured at session start; propagated to every downstream call |
| Authorization check at the tool boundary | The downstream tool authorizes against the user's identity, not the agent's; the agent is the channel, not the principal |
| Agent identity for unauthenticated paths | Where the agent acts without a user (scheduled tasks, autonomous workflows), the agent has its own service identity scoped per the operational or cross-system rules above |
| Token forwarding restrictions | The agent does not pass bearer tokens beyond what the downstream tool requires |
| Sensitive credential handling | The agent does not store credentials beyond a session; secrets are retrieved from the secrets management service per invocation |

#### 6.3.1 Identity propagation mechanics

The high-level requirements above are realized by one of the following patterns; each agent's choice is documented in its architecture record.

| Mechanism | Description | When appropriate |
| --- | --- | --- |
| Token exchange (OAuth 2.0 Token Exchange, RFC 8693) | The agent exchanges its own credential for a downscoped, user-bound token at the tool boundary | The downstream tool supports token exchange and the user's authentication context is rich enough to authorize the downscoped token |
| On-behalf-of (OBO) | The agent forwards a user-authenticated token (with the agent as the OBO principal) to the downstream tool | The downstream tool authenticates against the same identity provider as the user |
| Workload-identity-with-claim-propagation | The agent authenticates as itself; the user identity is carried as a verified claim in a service-mesh header or signed envelope; the downstream tool re-authorizes against that claim | High-throughput internal service-mesh deployments |
| Step-up at the boundary | The downstream tool challenges for a fresh user authentication; the agent does not propagate identity at all | Highly sensitive actions where the cost of an explicit user prompt is acceptable |

Validation at the tool boundary:

| Element | Requirement |
| --- | --- |
| Signature and issuer | Verified against an allow-listed issuer set |
| Audience | The token's audience matches the tool's expected audience |
| Lifetime | Tokens are short-lived; renewal is explicit |
| Subject | The subject is the user, not the agent (or the agent identity is recorded as a separate claim alongside the user subject) |
| Tenant scoping | Multi-tenant tools verify the token's tenant claim against the resource's tenant; cross-tenant operations are not implicit |
| Replay protection | Per the API security standard's replay-protection controls |

Token format defaults to JWT with signature verification per RFC 7519 and JWT BCP per RFC 8725; alternative formats (e.g. PASETO, opaque tokens with introspection) are permitted where the platform supports them.

### 6.4 Human-in-the-loop confirmation

Sensitive or destructive actions require explicit human confirmation as section 6.1 sets. The standard recognizes three confirmation modes:

| Mode | Use case | Requirement |
| --- | --- | --- |
| Per-action confirmation | Destructive or financially material actions, and every action section 6.1 requires per-action confirmation for | The approver or approvers that section 24 of the agentic development security standard sets as the minimum approval for the action class confirm each action explicitly, together with any further per-action approval that the oversight assignment under section 4.1 of [`ai/standard-ai-human-oversight.md`](standard-ai-human-oversight.md) requires, as item 8 of the charter's Prohibited decisions section sets; for an action class section 24 does not list, the overseer named in that oversight assignment confirms it, where the assignment covers that decision, and where it does not, the action does not proceed until an oversight assignment covers it; in neither case does whichever user is in the session confirm; standing approval is prohibited |
| Per-session confirmation | Bulk operations within a single session, excluding every action the Per-action confirmation row covers | The user confirms the scope at session start, except for an action class that section 24 of the agentic development security standard lists, such as a change of infrastructure or code run in production: there, the approver or approvers that it names confirm the scope; the agent operates within the scope; deviations require new confirmation |
| Asynchronous approval | Workflow actions queued for later human approval | The agent produces the action plan; a separate human approves before execution |

### 6.5 Rate and chain-length limits

| Control area | Requirement |
| --- | --- |
| Rate limit per tool per session | Enforced at the agent boundary; configurable per tool classification |
| Chain-length limit | Maximum sequential tool invocations per agent session; exceeded chains halt and request human input |
| Cost ceiling per session | Inference and tool-execution cost capped per session; exceeded ceilings halt and report |
| Time-out per session | Sessions that exceed a wall-clock limit halt automatically |

### 6.6 Logging

Every agent tool invocation logs:

| Field | Description |
| --- | --- |
| Session ID | Stable identifier for the agent session |
| Trace ID | The correlating identifier (`trace_id`) of the tool-invocation event, per section 20 of the agentic development security standard |
| Agent identity | The agent's service identity |
| User identity | The user on whose behalf the agent acts; null for autonomous agents |
| Tool name | The invoked tool |
| Tool arguments | A hash of the parameters, not their values (`parameter_hash`), per the tool-invocation row of section 20 of the agentic development security standard |
| Tool outcome | Success, failure with reason, partial |
| Confirmation evidence | Where applicable; the identity of the person who confirmed (section 6.4) |
| Timestamp | UTC |
| Cost | Inference cost plus tool cost where applicable |

The logs are immutable and delete access to them is prohibited, per `LOG-SEC-03` (section 28 of the agentic development security standard).

Logs are retained per the logging and monitoring standard (clause 4.4.1) with a minimum AI-specific retention of 7 years, or 5 years after the associated system's decommission, whichever is longer, per the AI decision and detection logs row in [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md).

---

## 7. AI-to-data access (retrieval and context)

Retrieval-augmented generation and other context-injection patterns:

| Control area | Requirement |
| --- | --- |
| Retrieval scope binding | The retrieval scope is bound to the user's identity; users cannot retrieve documents they would not otherwise be authorized to read |
| Embedding-store access control | The embedding store applies the same access control as the source documents; deleted or restricted documents propagate to embeddings within a defined window |
| Indirect prompt injection mitigations | Retrieved content is delimited and identified as untrusted in the prompt template |
| Personal data in retrieval | Personal data presence is detected; redaction or refusal applies per the consent management framework |
| Audit | Retrieval queries and returned chunks are logged per the logging standard |
| Search-result poisoning | Where retrieval consumes external content (web search, third-party knowledge bases), the content is identified as external and subjected to the same indirect-injection mitigations |

---

## 8. AI-to-AI access

| Control area | Requirement |
| --- | --- |
| Model-to-model invocation | Each downstream model invocation carries its own identity; orchestration is logged at every hop |
| Classifier cascade | Safety classifiers running on input or output operate on their own scope and do not see content beyond their need |
| Ensemble or routing | Routing decisions are recorded with the chosen model and the rationale |
| MCP server access | Where models access MCP servers, the access follows the MCP server register's permitted-capability list |

---

## 9. Access review

| Review type | Cadence |
| --- | --- |
| Human access to AI features | At the IAM cadence; quarterly for privileged AI features |
| Service-to-AI service identities | Quarterly |
| Agent tool allow-lists | Quarterly; at every material capability change, including every release that adds tools |
| Agent capability scopes | Quarterly for all agents, also those that only read, the cadence at which system owners review privileged access under section 3.1 of [`security/procedure-access-control.md`](../security/procedure-access-control.md) |
| Retrieval scope bindings | Annually; ad-hoc at every material data store change |
| MCP server permitted-capability lists | Per the MCP server register |
| Logging coverage | Annually |

---

## 10. Incident-time controls

| Trigger | Required action |
| --- | --- |
| Suspected agent compromise | Immediate suspension of the agent's autonomy; human-in-the-loop confirmation required for every action; coordination per the AI incident response plan |
| AI security incident declared | The affected AI endpoint is isolated immediately, before diagnosis, as section 29.2 of the agentic development security standard sets when an AI security incident is declared, in addition to the [Security Incident Response Procedure](../security/procedure-security-incident-response.md), whose sections 2.2 and 5.1 set who directs isolation; its evidence capture before containment (sections 4.2, step 3, and 5.1) does not delay a cut under section 2.2 in an attack, and where safety or care depends on the system, or may depend on it, Case B in section 2.2 comes first; the actions of any other row whose trigger also applies continue to apply |
| Tool credential exposure | Immediate rotation per the secrets management service; affected sessions terminated |
| Retrieval-store leak | Affected store quarantined; embeddings invalidated where required |
| Cross-tenant action observed | Affected agent disabled; impact analysis; customer notification per the contract |
| Cost or chain-length runaway | Session terminated by limits; alert generated; capability scope reviewed |

---

## 11. Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 42001:2023 | §8.1 (Operational planning and control) | AI operational controls |
| EU AI Act (Regulation (EU) 2024/1689, as amended by Regulation (EU) 2026/1744) | Articles 14, 15, 26 | Human oversight, accuracy and security, deployer obligations |
| NIST AI RMF 1.0 | MANAGE 2.4, MANAGE 4.1 | Risk management of operational AI |
| OWASP LLM Top 10 | LLM10:2026 Improper Output Handling; LLM03:2026 Excessive Agency; LLM09:2026 Vector and Embedding Weaknesses | Agentic and retrieval risks |
| MITRE ATLAS | Tactics relating to tool abuse and credential access | Adversarial ML threat catalogue |
| NIST SP 800-53 Rev. 5 | AC-2 (Account Management), AC-3 (Access Enforcement), AC-6 (Least Privilege), AC-24 (Access Control Decisions) | Access control baseline |
| ISO/IEC 27001:2022 | A.5.15 to A.5.18, A.8.2 | Access control and privileged access |
| ETSI EN 304 223 V2.1.1 (2025-12) | Provision 5.1.2-6 (Principle 2); Provision 5.2.2-1 and 5.2.2-3 (Principle 6), partial alignment only | Least-privilege permissions on other systems (5.1.2-6); 5.2.2-1 and 5.2.2-3 are partial alignment only, as [`ai/matrix-etsi-sai-baseline-alignment.md`](matrix-etsi-sai-baseline-alignment.md) rates them |
| Singapore IMDA Model AI Governance Framework for Agentic AI (v1.5, 2026) | Agent identity: unique identities, scoped authorizations, and delegation bounded by human permissions | Voluntary governance alignment for scoped agent authorization and bounded delegation |
| CSA AICM v1.1.0 | AIS-11 Agents Security Boundaries | Agent security-boundary enforcement |
| CSA AICM v1.1.0 | IAM-18 Agent Access Restriction | Per-agent tool and plugin restriction on need-to-know and least privilege |
| CSA AICM v1.1.0 | IAM-16 Knowledge Access Control - Need to Know | Need-to-know retrieval and embedding-store access control |
| CSA CCM v4.1 | IAM-01 Identity and Access Management Policy and Procedures | AI-specific IAM overlay |
| CSA CCM v4.1 | IAM-15 Authorization Mechanisms | Authorization of AI/agent access to tools, data, and functions |
| CSA CCM v4.1 | AIS-08 API Security | API security for agent and tool invocation boundaries |
| Canada TBS Guide on the Use of Agentic AI (comparator) | Bounded autonomy (labelled activity-permission levels such as read-only or draft-only; tight, explicit tool, data, and scope limits; designated accountable agent owners) and recoverability (agents pausable and returnable to a safe state; all agent actions logged where the agent cannot alter them) | Canadian public-sector agentic-AI guidance; advisory, not binding on an external adopter |
| OWASP AI Exchange | Least model privilege | Least-privilege scoping of the actions and data an agent can reach; task-based minimization; partial alignment only: sandboxing of code-executing agents (section 6.1.1) |
| SANS Critical AI Security Guidelines v1.4 | Limit Model Behavior: Employ the Principle of Focused Functionality | Limited agent functionality through the tool allow-list and capability scopes (sections 6.1 and 6.2) |
| SANS Critical AI Security Guidelines v1.4 | Secure Agentic Systems and AI Autonomy Controls | Defined function scope and allowlist-gated function calls for agent tool access; partial alignment only: execution isolation for code-executing agents (section 6.1.1) |

---

## 12. Limitations

This standard is a CC BY-SA 4.0 baseline. Agentic capability is rapidly evolving; the standard expects to be revised more frequently than mature security standards. Adopting organizations adapt the tool allow-list approach, capability scopes, and human-in-the-loop confirmation modes to their specific agent platform and use cases. The standard is not a substitute for per-system threat modelling and impact assessment.

---

**End of Document**
