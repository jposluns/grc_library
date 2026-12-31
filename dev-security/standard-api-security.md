# API Security Standard

**Document Title:** API Security Standard\
**Document Type:** Standard\
**Version:** 0.3.1\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`dev-security/policy-secure-development-and-engineering.md`](policy-secure-development-and-engineering.md), [`dev-security/standard-developer-security-requirements.md`](standard-developer-security-requirements.md), [`dev-security/standard-devops-security-requirements.md`](standard-devops-security-requirements.md), [`dev-security/standard-software-composition-analysis.md`](standard-software-composition-analysis.md), [`dev-security/standard-quality-assurance-and-testing.md`](standard-quality-assurance-and-testing.md), [`security/policy-identity-and-access-management.md`](../security/policy-identity-and-access-management.md), [`security/policy-encryption-and-key-management.md`](../security/policy-encryption-and-key-management.md), [`security/standard-logging-and-monitoring.md`](../security/standard-logging-and-monitoring.md), [`security/standard-data-loss-prevention.md`](../security/standard-data-loss-prevention.md), [`security/framework-zero-trust-architecture.md`](../security/framework-zero-trust-architecture.md), [`ai/standard-ai-access-and-agent-permissions.md`](../ai/standard-ai-access-and-agent-permissions.md), [`architecture/standard-api-design.md`](../architecture/standard-api-design.md), [`governance/policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md), [`security/register-approved-key-agreement-protocols.md`](../security/register-approved-key-agreement-protocols.md)\
**Classification:** Public\
**Category:** Developer Security\
**Review Frequency:** Annual and upon material change to API portfolio, threat-pattern, or platform-native posture\
**Repository Path:** [`dev-security/standard-api-security.md`](standard-api-security.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard defines the minimum security controls for every API the organization produces, exposes, or consumes. It covers REST, GraphQL, gRPC, WebSocket, and event-driven APIs. It applies whether the API is internal, partner-facing, or public.

---

## 2. Scope

This standard applies to every API designed, implemented, deployed, or consumed by the organization. It does not duplicate the underlying developer security or DevOps security standards; it overlays API-specific requirements on the engineering baseline.

It does not cover legacy SOAP integrations operating under a separate maintenance regime; each of those runs until its retirement only under an exception approved through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md), with the term, the renewals, and the ceiling that section 4.3 of that policy sets.

### 2.1 Relationship to the API design standard and approval sequence

This standard (CISO-owned) covers API security controls. The architecture API design standard ([`architecture/standard-api-design.md`](../architecture/standard-api-design.md)) (CTO-owned) covers design choices: style (REST/RPC/GraphQL), versioning, identifiers, error model, schema, longevity.

For material new APIs the approval sequence is:

1. **Design choice gate** - the architecture review forum reviews style, schema, and contract per the API design standard. The proposer brings a draft contract and the rationale for the style choice.
2. **Threat-model gate** - the security architecture forum (or the secure code review path for routine APIs) reviews the threat model and the security controls per this standard. Inputs include the contract from step 1.
3. **Implementation** - proceeds once both gates pass.

Where step 2 surfaces a finding that requires reshaping the contract (for example, an identifier-design change to avoid enumeration), the design returns to step 1. The conditional endorsement and request-revision dispositions in the architecture review procedure handle this loop.

For routine changes within an existing API contract, the security controls in this standard apply through the secure code review procedure; the architecture review forum is not engaged.

---

## 3. Lifecycle gates

| Stage | Required gate |
| --- | --- |
| Design | Threat model produced; data classification of inputs and outputs; lawful basis confirmed where personal data flows; ADM register entry if the API drives an automated decision |
| API specification | OpenAPI, GraphQL schema, or Protobuf definition under version control; security schemes documented; deprecation policy stated |
| Build | Static analysis runs include API-specific rules; secret detection runs |
| Test | API-specific security tests including authentication, authorization, input fuzzing, business-logic abuse |
| Pre-deployment | Gateway configuration review; rate-limit and quota review; observability verified |
| Production | Continuous monitoring; anomaly detection; per-API SLO including error rate and latency |
| Deprecation | Public notice period; sunset header in production; migration path documented |

---

## 4. Authentication

| Control area | Requirement |
| --- | --- |
| No anonymous APIs | Every API requires authentication; anonymous-access exceptions are approved through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (CISO co-approval, or in an area of the CISO that of the CISO's superior, as security-related), run for the term that section 4.3 of that policy sets, and are public-only by data classification |
| Federated identity | Human-driven APIs authenticate via the enterprise identity provider with OAuth 2.0 / OpenID Connect; user-delegated flows use PKCE (section 13 of the [Developer Security Requirements](standard-developer-security-requirements.md)) |
| Service-to-service | OAuth 2.0 client credentials (section 13 of the [Developer Security Requirements](standard-developer-security-requirements.md)) or workload identity where the platform supports it; mTLS is required for high-sensitivity service-to-service traffic ([Zero Trust Architecture Framework](../security/framework-zero-trust-architecture.md)) and used for other service-to-service traffic where the network allows |
| Token formats | JWT or platform-native; encrypted JWTs (JWE) where the token transits networks the organization does not control |
| Token validation | Signature, issuer, audience, expiry (`exp`), and, where present, not-before (`nbf`) validated; algorithm allow-list enforced; `none` algorithm rejected. The type and purpose of the token are checked: only an access token authorizes a call. Verification keys come only from sources configured in advance for the issuer; key locations in the token header (`jku`, `x5u`, `jwk`) are checked against an allow-list. A tolerance for clock differences is small, fixed, and documented. The nonce is checked in ID tokens, against the value sent in the authentication request. These checks follow OWASP ASVS v5 (V9.1, V9.2, and V10.5.1), which statement 4.3.1 of the [Secure Development and Engineering Policy](policy-secure-development-and-engineering.md) requires. **Algorithm-key-type binding** required per RFC 8725 (BCP 225, the JSON Web Token Best Current Practices): validators must verify that the JWT `alg` header value is consistent with the key type used (e.g., RS256 with an RSA public key); a single key MUST NOT accept multiple algorithm families. HS256 is used only where a third-party interface mandates it, and only within that interface (Message authentication row in section 6 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md)). This prevents the RSA-public-key-as-HMAC-secret confusion attack. |
| Refresh tokens | Bound to client and device; rotated on use; revocable centrally |
| API keys | An additional layer only, never the sole authentication mechanism (section 3.5 of the [Developer Security Requirements](standard-developer-security-requirements.md)); permitted only for low-trust scenarios; kept in the secrets management service; rate-limited; rotated; bound to source |
| MFA propagation | High-sensitivity API operations require step-up authentication signalled through the access token claims |

---

## 5. Authorization

| Control area | Requirement |
| --- | --- |
| Least privilege | Each operation declares the scope or permission it requires; the gateway and the application both enforce |
| Object-level authorization | Per-object authorization checks on every request that accesses or modifies a resource (mitigates BOLA / IDOR) |
| Function-level authorization | Sensitive operations checked against the caller's role and the operation's required permission |
| Attribute-based access | Where the use case warrants, ABAC policy evaluated alongside role-based checks |
| Tenant isolation | Multi-tenant APIs enforce tenant boundaries server-side; client-supplied tenant identifiers are not trusted |
| Privilege escalation prevention | The API rejects operations that would assign privileges higher than the caller's |
| Sensitive operation confirmation | High-impact actions (payments, deletion, configuration change) require step-up or out-of-band confirmation per the data classification |

---

## 6. Input validation and output handling

| Control area | Requirement |
| --- | --- |
| Schema validation | Every request validated against the published schema; unknown fields rejected by default |
| Type and range validation | All numeric, string, and enumerated values validated against expected types and ranges |
| Mass-assignment prevention | The API binds only explicitly-allowed fields; bulk binding from request body to model object prohibited |
| Injection prevention | Parameterized queries for SQL and NoSQL; sanitization for shell, LDAP, XPath, header, log, and template contexts |
| Server-side request forgery (SSRF) prevention | Where a client or a webhook subscriber supplies a target address, outbound requests go only to allow-listed protocols, domains, paths, and ports, and metadata endpoints are blocked (Category B of the [Secure Code Review Procedure](procedure-secure-code-review.md); OWASP ASVS v5, V1.3.6) |
| Output minimization | Responses include only fields necessary for the caller's role; sensitive fields suppressed for lower-trust callers |
| Content type enforcement | Content-Type header validated; mismatches rejected |
| Body size limits | Per-endpoint maximum body size; oversize requests rejected before parsing; collections are returned in pages (section 12 of the [API Design Standard](../architecture/standard-api-design.md)) |
| File uploads | File type, size, and scanning per the data classification; uploads stored in dedicated storage; never executed |

---

## 7. Transport and message security

| Control area | Requirement |
| --- | --- |
| TLS | TLS 1.3 or stronger (aligned to [`security/policy-encryption-and-key-management.md`](../security/policy-encryption-and-key-management.md) §4 (Encryption standards) canonical mandate); HSTS for browser-driven APIs; approved key-agreement protocols per the [Approved Key-Agreement Protocols Register](../security/register-approved-key-agreement-protocols.md) |
| Cipher suite | TLS 1.3 AEAD cipher suites: `TLS_AES_256_GCM_SHA384` (preferred by the organization) and `TLS_AES_128_GCM_SHA256`, both listed in NIST SP 800-52 Rev. 2 §3.3.1.2, together with `TLS_CHACHA20_POLY1305_SHA256` (a TLS 1.3 cipher suite defined in RFC 9846, which obsoletes RFC 8446; an organizational approval, because SP 800-52 Rev. 2 §3.3.1 does not allow suites that it does not list). A system bound by the Australian ISM (June 2025) uses only `TLS_AES_256_GCM_SHA384`: control ISM-1369 requires AES-GCM for TLS, and section 6 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) requires AES-256. Older cipher suites (RC4, 3DES, MD5-based, CBC-mode without AEAD, RSA key-exchange without forward secrecy, anonymous DH) rejected. |
| Certificate management | Per the cryptographic key lifecycle framework |
| mTLS | Required for high-sensitivity service-to-service traffic and high-sensitivity partner integrations; for other service-to-service traffic, as the Service-to-service row of section 4 sets |
| WebSocket | Same authentication and authorization as the equivalent REST endpoint; ping-pong heartbeats with idle timeout |
| Message integrity | Where the API supports signed message payloads, signatures are validated; replay attacks are mitigated via nonce or timestamp |

---

## 8. Rate limiting, quotas, and abuse prevention

| Control area | Requirement |
| --- | --- |
| Per-client rate limit | Enforced at the gateway; tuned to the API's expected pattern |
| Per-operation rate limit | More restrictive on sensitive or expensive operations |
| Quotas | Per-client daily and monthly quotas where appropriate |
| Bot and abuse detection | Behavioural detection where the API faces public traffic |
| Cost-bound operations | AI-backed or expensive operations have a cost ceiling per session enforced |
| Auto-mitigation | Sustained abuse triggers automated mitigation: IP block, token revocation, account isolation; mitigation logged and reviewed; where safety or care depends on a system, or may depend on it, blocking an address that others share or may share follows section 2.2 of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md) |
| Distributed-denial-of-service protection | Edge protection in place for public APIs |

---

## 9. Logging, monitoring, and observability

| Control area | Requirement |
| --- | --- |
| Request and response logging | Logged at a level appropriate to the data classification; passwords, tokens, keys, payment data, and full personal records are never logged (section 11.3 of the [Developer Security Requirements](standard-developer-security-requirements.md)); other sensitive content masked |
| Authentication and authorization events | Logged: success, failure, step-up, denial reasons |
| Errors | Structured error logs; stack traces never returned to clients in production |
| Correlation | Correlation IDs propagated across calls |
| SIEM integration | Logs forwarded per the logging standard |
| Anomaly detection | Behavioural baselines per API; sudden volume, latency, error-rate, or distinct-caller changes alerted |
| Per-API SLO | Availability, error rate, and latency SLOs published and monitored |

---

## 10. API gateway and management

| Control area | Requirement |
| --- | --- |
| Gateway-fronted | Production APIs are fronted by an API gateway with policy enforcement |
| Catalogue | Every API registered in the API catalogue with owner role, data classification, lifecycle stage, dependent services |
| Versioning | Semantic versioning of public APIs; deprecation through sunset headers; version EOL documented |
| Documentation | Up-to-date documentation generated from the schema; security scheme documented |
| Discoverability | Internal discoverability through the catalogue; public discoverability limited per the publishing policy |
| Developer portal | Where the organization operates a developer portal, the portal enforces the same authentication and authorization as the runtime |

---

## 11. Third-party API consumption

| Control area | Requirement |
| --- | --- |
| Third-party API inventory | All consumed third-party APIs inventoried with owner, supplier, scope, data exchanged |
| Credential storage | Third-party credentials in the secrets management service; per-environment isolation |
| Supplier assurance | The supplier of the API is assessed under the [Supplier Due Diligence Procedure](../supply-chain/procedure-supplier-due-diligence.md) |
| Data received | Data from a third-party API is external input: it is validated under section 6, and redirects are followed only where that is intended (OWASP ASVS v5, V15.3.2) and only to allow-listed targets |
| Resilience | Timeouts, retries, and circuit breakers configured per the resilience programme |
| Data minimization | Only the data necessary for the use case is sent to the third party |
| Personal data handling | DPIA and ROPA updated where personal data is sent to a third-party API |
| Cost monitoring | Per the AI inference cost governance standard where the third party is an AI provider |

---

## 12. AI-exposed APIs

Where an API is exposed to AI agents (organization-internal or third-party):

| Control area | Requirement |
| --- | --- |
| Documentation for agents | OpenAPI schema annotated with semantic descriptions consumable by AI agents |
| Capability classification | API operations classified per the agent-permissions standard (Read-only Low, Write Low, Write Sensitive, Destructive) |
| Confirmation mode | Destructive or Sensitive operations require human-in-the-loop confirmation per the agent-permissions standard, with the exceptions that standard sets |
| Rate and chain-length limits | Aligned with the agent-permissions standard; agent caller identity propagated |
| Indirect prompt injection mitigations | API responses that may flow into a model prompt are delimited and identified as untrusted where the caller is an agent |

---

## 13. GraphQL-specific controls

| Control area | Requirement |
| --- | --- |
| Schema introspection | Disabled on every production endpoint: on a public-facing one always, on an internal one unless the API is meant to be used by other parties (OWASP ASVS v5, V4.3.2) |
| Query depth limit | Enforced |
| Query complexity scoring | Enforced; expensive queries rejected |
| Persisted queries | Preferred for public clients; ad-hoc queries restricted |
| Batching limits | Per-batch maximum enforced |
| Field-level authorization | Per the authorization requirements above; per-field checks where roles differ |

---

## 14. Event-driven and webhook APIs

| Control area | Requirement |
| --- | --- |
| Webhook signing | Webhooks signed with a shared secret or asymmetric key; recipients validate signatures. With a shared secret, the algorithm is HMAC-SHA-512, HMAC-SHA-384, or KMAC256 with a key of at least 256 bits; another algorithm is used only where an external interface mandates it (Message authentication row in section 6 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md)). **Canonical string** for signing defined per signature scheme (typical: HTTP method + canonical URL path + canonical query string + canonical headers + body hash); both sender and receiver derive the same canonical string from the request before signing / verifying. **Constant-time comparison** required for signature verification (e.g., `hmac.compare_digest` in Python; `crypto.timingSafeEqual` in Node) to prevent timing-attack key recovery. |
| Replay prevention | Timestamp plus nonce; recipients enforce freshness. **Replay window** explicit and bounded: receivers reject requests whose timestamp is more than 5 minutes (or a documented service-specific value) outside the receiver's current time, accounting for clock skew. Receivers maintain a short-lived seen-nonce cache for the duration of the replay window. |
| Idempotency | Receivers handle duplicate delivery without side effects |
| Authentication on subscribe | Subscriptions to event streams authenticated and authorized |
| Topic isolation | Multi-tenant event systems enforce per-tenant topic isolation |
| Dead-letter handling | Failed messages routed to a dead-letter queue with monitoring |

---

## 15. Operating expectations

1. Every production API has an owning role accountable for posture against this standard.
2. The API catalogue is treated as a production artefact; drift between the catalogue and deployed reality is a defect.
3. Annual API security review covers the catalogue and a sampled subset of production APIs.
4. Pen tests include API-specific scenarios for each material application at least annually and before the major release of a new application (section 4 of the [Penetration Testing and Red Team Standard](../security/standard-penetration-testing-and-red-team.md)), and after a major update (statement 4.6.2 of the [Secure Development and Engineering Policy](policy-secure-development-and-engineering.md)).

---

## 16. Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| OWASP API Security Top 10 (2023) | API1 to API10 | Authoritative API threat taxonomy |
| OWASP ASVS v5 | V1, V2 (input validation), V4 (API and web service), V5 (file handling), V6 (authentication), V8 (authorization), V9 (self-contained tokens), V10 (OAuth and OIDC), V11 (cryptography), V12 (secure communication), V13 (configuration and secret management), V14 (data protection), V15 (secure coding and architecture), V16 (security logging) | Application security baseline |
| NIST SP 800-204; NIST SP 800-204D | Microservices security strategies; DevSecOps software supply chain | US baseline |
| ISO/IEC 27001:2022 | A.5.10, A.5.14, A.8.21, A.8.23 to A.8.28 | Information transfer, network security, secure development |
| NIST SP 800-95 | Section 3 (web service security functions and related technologies), Section 6.4 (security testing: tools and techniques) | Web services foundation |
| RFC 6749, 7519, 8725, 9068 | OAuth 2.0, JWT, JWT BCP, OAuth 2.0 access tokens | Token standards |
| OpenID Connect Core 1.0 | OIDF | Identity layer |
| FAPI 2.0 | OIDF | Financial-grade API profile |
| CSA Cloud Controls Matrix v4.1 | AIS, IAM, I&S, LOG | Cross-walk |

---

## 17. Limitations

This standard is a CC BY-SA 4.0 baseline. Specific API platform configurations vary; the standard expresses control requirements rather than vendor-specific settings. Highly-regulated APIs (open banking, healthcare interoperability, electronic identity) follow sector-specific profiles in addition to this standard.

---

**End of Document**
