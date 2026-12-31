# AI Inference Cost Governance Standard

**Document Title:** AI Inference Cost Governance Standard\
**Document Type:** Standard\
**Version:** 0.1.0\
**Date:** 2026-12-31\
**Owner:** AI Governance Approver\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/framework-ai-governance-and-risk.md`](framework-ai-governance-and-risk.md), [`ai/standard-ai-security-and-risk.md`](standard-ai-security-and-risk.md), [`ai/standard-ai-and-agentic-development-security.md`](standard-ai-and-agentic-development-security.md), [`ai/standard-ai-access-and-agent-permissions.md`](standard-ai-access-and-agent-permissions.md), [`ai/register-model-registry.md`](register-model-registry.md), [`ai/procedure-foundation-model-lifecycle.md`](procedure-foundation-model-lifecycle.md), [`operations/standard-service-level-management.md`](../operations/standard-service-level-management.md), [`governance/framework-sustainability-and-responsible-technology.md`](../governance/framework-sustainability-and-responsible-technology.md), [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md), [`ai/standard-ai-total-cost-of-ownership-governance.md`](standard-ai-total-cost-of-ownership-governance.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material AI portfolio, provider-pricing, or capacity-planning change\
**Repository Path:** [`ai/standard-ai-inference-cost-governance.md`](standard-ai-inference-cost-governance.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard defines how the organization governs the cost of AI inference and training: budgeting, allocation, ceiling enforcement, model-choice criteria, monitoring, anomaly response, and reporting. AI costs are volatile and easily exceed forecasts; this standard ensures that AI use is economically rational and that runaway spend cannot occur silently.

---

## 2. Scope

This standard applies to:

1. **Inference cost** of foundation models consumed from external providers.
2. **Training and fine-tuning cost** for internally-trained, fine-tuned, or open-source-deployed models.
3. **Hosting cost** of self-hosted models including compute (GPU and accelerator), storage, and networking.
4. **Vector store and retrieval cost** where retrieval supports AI features.
5. **Tool-invocation cost** where AI agents trigger downstream paid APIs.
6. **Evaluation cost** where evaluation runs consume substantial inference or compute.

It does not duplicate the broader IT financial management standard; it overlays AI-specific requirements on cost ownership and control.

---

## 3. Principles

| Principle | Statement |
| --- | --- |
| Per-feature accountability | Every production AI feature has a named owning role accountable for its cost |
| Cost transparency | Inference cost is observable per request, per session, per feature, per customer where applicable |
| Cost ceilings | Every AI feature has a hard ceiling on cost per session or per defined unit; exceeded ceilings halt and report |
| Model-choice rigour | Model choice considers cost alongside capability, safety, and latency; the cheapest model that meets requirements is preferred |
| Anomaly response | Cost anomalies trigger investigation as a security signal (potential abuse or compromise) and as a financial signal |
| Sustainability | Inference and training compute is tracked for energy and carbon impact per the sustainability framework |

---

## 4. Budgeting and allocation

| Control area | Requirement |
| --- | --- |
| Annual budget | Each owning function commits to an annual AI cost budget, broken down by feature and by provider |
| Quarterly forecast | Forecast updated quarterly with variance analysis |
| Allocation model | Costs allocated to the owning function via showback at minimum; chargeback where the organization operates internal financial accountability at this granularity |
| Customer-level cost attribution | Where the AI feature is customer-facing and material, per-customer cost attribution supports product economics |
| Cost-tier classification | Each AI feature classified as High Cost, Medium Cost, Low Cost based on per-unit and aggregate spend; classification drives controls |

---

## 5. Cost ceilings and rate limits

Every production AI feature enforces:

| Control area | Requirement |
| --- | --- |
| Per-request ceiling | Maximum allowed cost per inference call; exceeded calls are short-circuited or downgraded to a cheaper model |
| Per-session ceiling | Maximum allowed cost per user session or per agent session; exceeded sessions halt with an alert and a user-visible message where appropriate |
| Per-feature daily ceiling | Maximum aggregate spend per feature per day; exceeded ceilings trigger an alert; persistent breach triggers feature suspension |
| Per-customer ceiling | Where applicable for customer-facing features; exceeded ceilings trigger account-level review |
| Hard kill switch | Each feature has a documented kill switch that disables AI processing while preserving non-AI service continuity |

The ceilings are configured per the cost-tier classification and reviewed at minimum quarterly.

### 5.1 Enforcement architecture

Cost ceilings are enforced at the most reliable point available; reliance on provider-side billing alone is not sufficient because billing data typically lags by hours to days. The standard recognizes four enforcement layers in decreasing reliability and ordering preference:

| Layer | Description | Notes |
| --- | --- | --- |
| Application middleware (per-request gating) | The application's AI client wraps each provider call with a request-cost estimator and a per-session running total; calls that would exceed a ceiling are short-circuited before the provider call is made | Required for every production AI feature; provides per-request and per-session enforcement |
| Provider rate-limit configuration | Provider-side rate limits configured to align with the organization's session and daily ceilings; provider rejects calls beyond the rate limit | Acts as a secondary safeguard; provider rate limits are coarser than middleware controls |
| Provider commitment ceiling | Provider account configured with a hard spend ceiling where the provider supports it; alternatively a tagged budget with auto-disable | Backstop for the day-level and feature-level ceilings |
| Post-billing reconciliation | Daily ingestion of provider billing data; comparison against the ceiling; manual remediation where automated layers were bypassed | Detective rather than preventive; the gap between automated enforcement and reality is documented as residual risk |

The hard kill switch is implemented in the application middleware (the same layer that enforces per-request gating). It is a feature-flag-style control that, when toggled, causes the AI client to return a documented fallback (non-AI response, cached value, or explicit "AI disabled" message) without invoking the provider. Kill-switch operation is tested per the resilience programme.

---

## 6. Model-choice criteria

When selecting a model for a use case, the model registry entry documents the rationale across these criteria:

| Criterion | Requirement |
| --- | --- |
| Capability fit | The model demonstrably passes the use-case eval suite |
| Safety profile | The model passes safety, refusal, and adversarial evaluations |
| Latency | The model meets the SLA committed to the user |
| Cost per unit | The model's cost per inference unit (token, image, second) under expected usage patterns |
| Cost predictability | Pricing stability and the provider's notice period for price changes |
| Substitutability | Effort to migrate to an alternative |
| Sustainability | Documented energy or emissions footprint where available |
| Restricted-data fit | The model's contractual and architectural fit for the data classification involved |

The standard prefers the smallest, fastest, cheapest model that meets the requirements. Use of frontier-class models for routine tasks requires documented justification. This preference is grounded in the sustainability rationale of the NIST AI Generative AI Profile (NIST AI 600-1) section 2.5 (Environmental Impacts): training, maintaining, and running inference on generative-AI systems are resource-intensive, with energy and carbon footprints that vary by task and model, and creating smaller versions of trained models through distillation or compression can reduce environmental impacts at inference time. The cost-efficiency and sustainability criteria therefore point the same way.

---

## 7. Monitoring and anomaly response

| Monitoring area | Requirement |
| --- | --- |
| Per-feature daily cost dashboard | Always-on; reviewed by owners weekly minimum |
| Token consumption per feature | Tracked; growth trends flagged |
| Prompt-length distribution | Tracked; sudden tail shifts investigated |
| Output-length distribution | Tracked |
| Rate-limit hits | Tracked; persistent hitting triggers capacity review |
| Cost anomaly alerts | Threshold-based; 2x daily baseline triggers investigation |
| Cost-per-customer outliers | Top decile reviewed monthly for legitimate use versus potential abuse |
| Training cost actuals vs forecast | Reviewed at training-run completion |
| Provider invoice reconciliation | Monthly reconciliation of metered usage against the provider's invoice |

Cost anomalies are dual-routed:

1. **Financial response.** Owner investigates; budget variance recorded; corrective action if persistent.
2. **Security response.** AI Security Maintainer investigates whether the anomaly indicates abuse, agent misbehaviour, or compromise. Cost runaway is a documented signal in the AI incident response plan, and corresponds to the OWASP Top 10 for LLM Applications 2026 risk LLM06:2026 Unbounded Consumption: its denial-of-wallet case, where a high volume of operations exploits the cost-per-use model of cloud-based AI services to impose an unsustainable financial burden, is the security rationale for the hard ceilings, rate limits, and kill switch in section 5.

---

## 8. Feature lifecycle controls

| Lifecycle stage | Cost control |
| --- | --- |
| Design | Cost forecast included in the design document; cost-tier classification proposed |
| Build | Cost telemetry instrumented from the first integration |
| Pre-production | Load-test results include cost projection at expected production volume |
| Acceptance into service | Cost ceiling, kill switch, and dashboard verified before go-live |
| Production | Monitored per §7; ceilings enforced |
| Material change | Cost-impact assessment for any change projected to alter per-unit or aggregate cost by 20% or more |
| Retirement | Final cost reconciliation; supplier obligations closed; cost attribution archived |

---

## 9. Agent and autonomous workflow controls

Agentic and autonomous workflows have outsized cost-runaway potential.

| Control area | Requirement |
| --- | --- |
| Chain-length limit | Maximum sequential tool invocations per agent session; exceeded chains halt |
| Cost-per-session ceiling | Halts session when reached |
| Recursive workflow detection | Workflows that invoke themselves directly or indirectly are flagged and require explicit approval; agents that call each other in a circle are prohibited (`ORCH-SEC-04` in section 31 of the [agentic development security standard](standard-ai-and-agentic-development-security.md)), and no approval under this row lifts that |
| Scheduled-task ceilings | Scheduled or background agents have daily and weekly aggregate cost ceilings |
| Idle-session timeout | Sessions with no user interaction for a defined period are closed even if technical liveness remains |

---

## 10. Customer-facing cost transparency

Where the AI feature is customer-facing and the cost is passed through or otherwise relevant to the customer:

| Requirement |
| --- |
| Customer-facing pricing is communicated in the product documentation and the customer agreement |
| Where AI feature usage is metered, the metric and the cost basis are explicit |
| Sudden customer-spend spikes are surfaced to customer success or account management |
| Customer-controllable cost limits are offered where the customer is otherwise exposed to runaway costs |

---

## 11. Provider-side cost-management

For external providers:

| Action | Requirement |
| --- | --- |
| Reserved-capacity or commit-based discounts | Where capacity is predictable, commit-based pricing is evaluated |
| Caching | Prompt and result caching where the use case allows |
| Cheaper-model fallback | Tiered routing: heavyweight model only where light-weight model is insufficient |
| Batch APIs | Use of provider batch APIs for non-interactive workloads |
| Off-peak scheduling | Non-interactive training and evaluation runs scheduled where compute is cheapest |

---

## 12. Reporting

| Report | Cadence | Audience |
| --- | --- | --- |
| Per-feature cost dashboard | Continuous | Owners, AI Governance Approver |
| Quarterly AI cost report | Quarterly | AI Governance Council, Finance |
| Annual AI cost report | Annual | Executive Sponsor, Board where required |
| Anomaly summary | Per anomaly | AI Governance Approver, AI Security Maintainer, Finance |
| Variance to forecast | Quarterly | Owners, Finance |
| Per-customer cost outliers | Monthly | Customer success, product, risk |

---

## 13. Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 42001:2023 | §8.1 (Operational planning and control), §9.1 (Monitoring, measurement, analysis and evaluation), A.4 (Resources for AI systems) | AI management system |
| ISO/IEC 5055 | Automated source code quality measures | Where applicable |
| NIST AI RMF 1.0 | MEASURE 1.1, MANAGE 2.1, MANAGE 4.1 | Risk and operational management |
| NIST AI 600-1 (Generative AI Profile) | §2.5 Environmental Impacts | AI-specific basis for tracking inference and training energy and carbon footprint; supports the smaller-model preference |
| OWASP Top 10 for LLM Applications 2026 | LLM06:2026 Unbounded Consumption (including Denial of Wallet) | Cost runaway as a security vulnerability; the rationale for ceilings, rate limits, and the kill switch |
| FinOps Foundation Framework | Principles and capabilities | Industry practice for cloud cost governance |
| ISO/IEC 30134 series | Data centre energy efficiency | Sustainability cross-walk |
| EU AI Act | Article 26 (deployer obligations); Articles 53, 55 (GPAI provider obligations, including the Annex XI technical documentation) | EU regulation |
| GHG Protocol | Scope 2 and Scope 3 emissions | Sustainability accounting |

---

## 14. Limitations

This standard is a CC BY-SA 4.0 baseline. AI provider pricing models, capability tiers, and platform features change frequently; specific commercial decisions belong to the procurement and finance functions. The standard provides the governance overlay; it does not substitute for FinOps practice, capacity planning, or specialist cost-engineering work.

---

**End of Document**
