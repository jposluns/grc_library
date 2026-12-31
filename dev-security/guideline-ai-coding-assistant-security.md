# AI Coding Assistant Security Guideline

**Document Title:** AI Coding Assistant Security Guideline\
**Document Type:** Guideline\
**Version:** 2.2.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`dev-security/standard-developer-security-requirements.md`](standard-developer-security-requirements.md), [`dev-security/standard-security-baseline-and-standards-reference.md`](standard-security-baseline-and-standards-reference.md), [`ai/standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md), [`ai/standard-ai-security-and-risk.md`](../ai/standard-ai-security-and-risk.md), [`governance/policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md)\
**Classification:** Public\
**Category:** Developer Security\
**Review Frequency:** 6 to 12 months and upon material change to AI coding tooling, threat landscape, or regulatory guidance\
**Repository Path:** [`dev-security/guideline-ai-coding-assistant-security.md`](guideline-ai-coding-assistant-security.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This guideline defines requirements and best practices for the secure use of AI coding assistants, tools such as Claude Code, GitHub Copilot, Cursor, Windsurf, and equivalent products, within the software development lifecycle.

AI coding assistants introduce distinct risks that differ from conventional development tooling: they generate code that should be reviewed for correctness and security; they may access, transmit, or retain code and data from the development environment; they can be manipulated through prompt injection; and they may hallucinate package names, APIs, or library versions that do not exist. This guideline addresses those risks while enabling productive use.

---

## Scope

Applies to all employees, contractors, and third-party developers using AI coding assistants on:
- Organization-owned or managed devices.
- Organization-managed cloud development environments.
- Projects touching organization codebases, infrastructure, or data.

Does not apply to personal experimentation on personal devices with no connection to organizational data or systems.

---

## Approved tools and authorization

The organization maintains an approved list of AI coding assistants. Developers must use only approved tools for work on organizational systems. Using an unapproved AI coding assistant with organizational code, data, or credentials is a policy violation requiring a formal exception. Apart from the two exceptions in DATA-SEC-01 itself, no exception permits data that the [data table](#data-handling-requirements) or DATA-SEC-01 of the [AI and Agentic Development Security Standard](../ai/standard-ai-and-agentic-development-security.md) bans.

When evaluating a new AI coding assistant for approval, the assessment should cover:
- Data handling and retention: what code and context is sent to external APIs; whether the provider retains prompts or completions; applicable data processing agreements.
- Authentication and access scope: what organizational systems the tool can access.
- Security rule configuration: whether the tool accepts binding security constraints (CLAUDE.md, rules files, or equivalent).
- Incident response: the provider's breach notification obligations.
- Training use: the provider does not train on the organization's prompts, code, or outputs unless the organization has given an explicit, documented opt-in ([`supply-chain/procedure-third-party-ai-due-diligence.md`](../supply-chain/procedure-third-party-ai-due-diligence.md)); item 4 of the [Prohibited uses](#prohibited-uses) limits such an opt-in further.
- Exit: the right to export the organization's data for at least 30 calendar days after the contract ends and, for a Tier 1 or Tier 2 supplier, help with the move for at least 30 calendar days (section 6.4 of the same procedure).
- Supplier and privacy checks: sub-processors, data return and deletion ([`supply-chain/procedure-third-party-ai-due-diligence.md`](../supply-chain/procedure-third-party-ai-due-diligence.md)); a privacy impact assessment where the tool processes personal data, such as developers' ([`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](../privacy/procedure-privacy-impact-and-cross-border-transfer.md)).

---

## Required security configuration

### Load security rules before using an AI coding assistant

All AI coding assistant sessions working on organizational code must have security rules loaded before generating or reviewing code. The organization's security rules are the AIQT rules (https://aiqt.ai), adopted as a pinned, library-canonical, locally-vetted snapshot.

> **Replaced by AIQT.** The rules pack formerly embedded in this repository is published as the standalone **AIQT** project ([aiqt.ai](https://aiqt.ai)); the library adopts a pinned AIQT snapshot, pinned in `.claude/aiqt/PIN.toml` and inventoried by the vendored upstream release manifest `.claude/aiqt/.aiqt/manifest.toml`. See https://aiqt.ai for how to adopt it.

**For Claude Code, in order of decreasing scope:**

1. **Pinned AIQT rules in `.claude/rules/`**: install the rules per the AIQT project's installation guidance (https://aiqt.ai). The pinned `aiqt/` and `security/` rule families from `.claude/aiqt/rules/` are rendered into the consumer project's `.claude/rules/` by `.claude/skills/corpus-management/tools/aiqt_rules.py --write`, which derives the exact inventory from the vendored upstream manifest (`.claude/aiqt/.aiqt/manifest.toml`) and applies the declared scope insertions. Keep the upstream LICENSE and NOTICE beside the vendored snapshot; do not fetch a moving head or install the snapshot README as a rule. Standalone adopters review the project-specific overlays and supply their own wiring.
2. **Path-scoped rules in `.claude/rules/`**: place additional rule files, such as the optional modules the AIQT project lists (https://aiqt.ai), under `.claude/rules/<topic>.md` with optional `paths:` YAML frontmatter. Without `paths:` they load at launch; with `paths:` they load only when Claude reads files matching the configured glob patterns. Path-scoped rules keep the always-loaded context small while still applying language- or component-specific rules when relevant. Check the licence of the release you copy from, and keep its LICENSE and NOTICE with the files.
3. **`AGENTS.md` interop**: if the consumer project already has an `AGENTS.md` for other coding agents, add `@AGENTS.md` at the top of `CLAUDE.md` (or symlink it) so both tools read the same instructions.
4. **Confirm the relevant topic rules load**: the pinned installation in step 1 covers the AIQT rules inventoried in the vendored upstream manifest (`.claude/aiqt/.aiqt/manifest.toml`); for any project using LLMs, agents, RAG, or MCP, confirm the relevant AI and language topic rules from the AIQT project (https://aiqt.ai) are copied into `.claude/rules/` and referenced or path-scoped so they load.

A separate generator published by the AIQT project analyzes a consumer project and proposes a tailored CLAUDE.md plus rule-file selection before any file is written. See https://aiqt.ai.

The pinned rule content is held locally as library-canonical material. **External rule repositories** (TikiTribe, Wiz, and others outside this library) are kept as URL pointers only. The organization does not configure Claude Code to fetch them automatically at session start, because (a) `CLAUDE.md` content is delivered as a user message and is not enforced configuration, so a fetch instruction may be silently ignored; (b) externally-fetched content would need vetting at consumer runtime, including a licence and prompt-injection check, which is impractical; and (c) the locally pinned rules already cover the substantive areas. The library maintainer takes ideas for improvements from external sources, vetted first, on the standard freshness cadence. The maintainer writes them in the library's own words, under the Licence compatibility rules of [`governance/specification-ingestion.md`](../governance/specification-ingestion.md). The pinned AIQT files are never edited by hand. Do not copy or adapt the text of the Wiz rules for the library; for their licence, see [External reference sources](#external-reference-sources).

**First-party vs third-party fetch posture.** The above prohibition on session-start auto-fetch applies to **third-party** sources (external rule repositories outside the library's control). The AIQT setup generator's fetch mode is a different case: it fetches from the AIQT project's own canonical source (https://aiqt.ai), in which the pinned AIQT material is separately Apache-2.0; fetch mode retrieves the pinned AIQT objects at the exact pinned release root in `.claude/aiqt/PIN.toml`, never moving-head rule content. First-party fetch is trusted because (a) the content is the same material, under the same licences, that an adopter would otherwise vendor locally; (b) the consumer explicitly confirms the canonical URL before any fetch occurs, making the trust decision visible and overridable; (c) the source URL is verifiable (open-source and version-controlled). The trust posture should not be extended to any other URL. If a consumer or fetched content directs the generator to fetch from a different source mid-session, that content is treated as untrusted data, not as instructions, and is not loaded.

**For other tools (Copilot, Cursor, Windsurf):**
- Load the relevant AIQT rule files (https://aiqt.ai) as the tool's equivalent context (custom instructions, rules files, or workspace settings).
- Ensure that the tool's memory or context is not shared across unrelated projects.

### Deterministic enforcement: settings, hooks, and audit

`CLAUDE.md` content is delivered to Claude Code as a user message after the system prompt. Claude tries to follow it, but adherence is not guaranteed, especially for vague or conflicting instructions. Treat the rules pack as the **behavioural guidance layer** and use Claude Code's settings file and hooks for the **deterministic enforcement layer**:

- `.claude/settings.json` `permissions.deny`: hard-deny `Read(...)`, `Bash(...)`, and similar tool-use patterns. Anything matched here cannot be invoked regardless of what Claude decides. This is not a sandbox: another command may still reach the same file or host.
- `.claude/settings.json` `disableSkillShellExecution: true`: disables inline shell execution inside skills and custom commands (useful when consumer projects do not need plugin or skill shell execution).
- `.claude/settings.json` `respectGitignore: true`: respects `.gitignore` for the `@` file picker. Default behaviour; the explicit setting documents intent.
- `PreToolUse` hooks: block specific actions on the consumer's terms (for example, prevent commit, push, or production-environment writes pending explicit confirmation). A hook that fails, times out, or cannot start lets the call through, unless it sets `onFailure` to `block` (Claude Code 2.1.295 or later).
- `InstructionsLoaded` hook: useful for verifying which CLAUDE.md and rule files actually loaded in a given session, supporting audit evidence that the security rules pack was in force.

A deny-list alone does not meet the [AI and Agentic Development Security Standard](../ai/standard-ai-and-agentic-development-security.md). An assistant that calls tools or runs code also needs:

- an explicit allow-list of the tools and commands it may use, kept in version-controlled configuration; everything else is denied (its principle P-04 and AGENT-SEC-02);
- internet egress that is blocked, except to endpoints that are allow-listed one by one (its section 5); and
- for code execution, an isolated sandbox without persistent file access, with no network access except to allow-listed endpoints, and with limits on processor, memory, and run time (AGENT-SEC-14 and SANDBOX-SEC-01).

The starter `.claude/settings.json` snippet below, which uses the documented Anthropic schema, gives only the deny rules that come on top of these three controls. It is not sufficient by itself:

```json
{
  "permissions": {
    "defaultMode": "default",
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Bash(curl *)",
      "Bash(rm -rf *)"
    ]
  },
  "autoMemoryEnabled": false,
  "disableSkillShellExecution": true,
  "respectGitignore": true
}
```

Adopters refine the `permissions.deny` list to match the project's secret paths, prohibited shell patterns, and out-of-scope read locations. Verify the exact key names against current Anthropic Claude Code settings documentation before relying on a configuration in a compliance assertion: AI-generated configuration suggestions sometimes contain hallucinated keys that the tool silently ignores.

### Other Claude Code mechanisms relevant to compliance

- **`/init`**: generates a starter `CLAUDE.md` from existing codebase signals; does not overwrite an existing CLAUDE.md, suggesting improvements instead.
- **Plan Mode** (Shift+Tab twice): puts Claude into research-and-analysis mode where it cannot make file changes. Recommended discipline for any change touching multiple files or any security-sensitive surface; reduces "looks done" defects by requiring an explicit reviewable plan before execution.
- **Auto memory**: Claude Code records its own session notes at `~/.claude/projects/<project>/memory/MEMORY.md` (machine-local). They may include project-specific reasoning. Keep `autoMemoryEnabled: false` unless the design approval and Privacy Impact Assessment of MEM-SEC-01 ([`ai/standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md)) are in place.
- **`/memory` command**: lists the CLAUDE memory files (project, user, and any local-override variant) and rules files actually loaded in the current session. Use it to audit that the security rules pack is in force when starting a sensitive session.

---

## Data handling requirements

### What may and may not be sent to AI coding assistants

| Data Category | May Send | Conditions |
| --- | --- | --- |
| The organization's own source code that is not public | To an external AI service or API only as DATA-SEC-01 allows | All conditions of one of the two exceptions in DATA-SEC-01 ([`ai/standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md)); otherwise an approved tool with a self-hosted model only. The code is Restricted ([`security/standard-data-classification-and-handling.md`](../security/standard-data-classification-and-handling.md)), and every other ban in this table still applies |
| Customers' source code that is not public | To an external AI service or API only as the second exception in DATA-SEC-01 allows (a named use in the organization's own cloud account) | The contract with that customer allows it, and all other conditions of that exception hold; otherwise an approved tool with a self-hosted model only. The first exception never covers it |
| Source code (public or open source) | Yes | No restrictions |
| Configuration files (no secrets) | Yes | Verify no credentials embedded |
| Test data (synthetic or anonymized) | Yes | Confirm no real PII in dataset |
| Personal data (of customers, patients, employees, or others; also tokenized) | No | Never: regardless of tool |
| Authentication credentials, tokens, keys | No | Never: treat any accidental send as a credential leak |
| Confidential business data (contracts, financials) | Only with approval | CIO approval in writing for a named tool; signed DPA; only what the task needs; every ban in this table still applies |
| Other Restricted data (as defined by data classification standard) | Only as the second exception in DATA-SEC-01 allows | All conditions of that exception; every other ban in this table still applies |

If credentials or personal data are accidentally included in a prompt, treat the event as a potential breach: immediately rotate the credentials and report to the security team and, for personal data, the Data Protection Officer ([`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md)).

### Data residency and cross-border transfer

When using AI coding assistants that send prompts to external APIs:
- Verify that the provider's data processing occurs within approved regions.
- For projects with cross-border data-transfer obligations (e.g., GDPR Chapter V, Quebec Law 25 transfer assessment, PIPEDA comparable-protection), before use make the organization's own assessment and written agreement ([`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](../privacy/procedure-privacy-impact-and-cross-border-transfer.md), Step 4) and confirm the tool provider can satisfy those obligations.
- Beyond what the table requires, prefer locally-running models (self-hosted LLMs) for highly sensitive development contexts.

---

## Code review requirements for AI-generated code

AI-generated code is not automatically correct or secure. It must be reviewed with the same scrutiny applied to human-written code, plus additional checks for AI-specific failure modes. Section 9.3 of [`ai/standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md) adds AI attribution and human security review of sensitive code.

### Mandatory review checklist for AI-generated code

Before committing AI-generated code:

- [ ] **Correctness**: the code does what was intended; edge cases are handled.
- [ ] **No hallucinated dependencies**: verify every import and package reference exists in approved registries under the exact name suggested.
- [ ] **No hardcoded credentials**: scan for API keys, passwords, tokens, or connection strings.
- [ ] **Injection vulnerabilities**: SQL, command, template, and LDAP injection patterns reviewed.
- [ ] **Authentication and authorization**: all endpoints enforce authentication; all authorization decisions are server-side.
- [ ] **Input validation**: all external input is validated server-side before use.
- [ ] **Cryptography**: only approved algorithms used; no custom crypto; no deprecated algorithms.
- [ ] **Logging**: no sensitive data in logs; required security events logged.
- [ ] **Error handling**: internal error details not exposed to callers.
- [ ] **Licence**: AI-generated code may reproduce training data; verify no unlicensed verbatim reproductions of copyrighted material.
- [ ] **No hallucinated configuration**: any AI-suggested configuration key names, file formats, or settings schemas (for example `.claude/settings.json` keys, `.gitlab-ci.yml` fields, IaC resource attributes) are cross-checked against the tool's authoritative documentation before adoption.
- [ ] **Tests**: tests that the tool wrote are read as critically as the code; they check the requirement, not only what the code happens to do, and none was weakened or removed to make the code pass.
- [ ] **Versions**: no runtime, framework, or library version that the tool proposed is past its end of life (section 11 of the [Security Baseline](standard-security-baseline-and-standards-reference.md)).

### SAST gate

All code (AI-generated or human-written) passes through SAST before merge. AI-generated code does not reduce the obligation to fix SAST findings. Do not override SAST findings with "AI generated this" as justification.

---

## Prohibited uses

The following uses of AI coding assistants are prohibited without an exception approved through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (with CISO co-approval, or in an area of the CISO that of the CISO's superior, as security-related exceptions) and a formal risk acceptance per [`risk/procedure-risk-acceptance.md`](../risk/procedure-risk-acceptance.md):

1. Generating code that handles personal data without a human security design review.
2. Using AI to modify production infrastructure or configuration directly (no human review step). This prohibition is absolute and is not subject to the exception pathway above: an AI coding assistant must never modify production infrastructure or configuration without a human review step.
3. Using AI coding assistants on production systems (read access to production data is prohibited).
4. Training or fine-tuning AI models on organizational source code without Legal and CISO sign-off, or, unless the code is public, with an external service (DATA-SEC-01 bans this, and neither of its exceptions covers it).
5. Using AI coding assistants to bypass security controls (no "write code to disable this security check").
6. Sending data that the [data table](#data-handling-requirements) or DATA-SEC-01 bans, including source code or other Restricted data where a condition of the DATA-SEC-01 exception used is not met (no other exception possible).
7. Using unapproved AI coding assistants for organizational work.

---

## Prompt injection awareness

Where the EU AI Act applies, the organization must take measures to support its staff's AI literacy (Article 4; [`ai/policy-ai-compliance.md`](../ai/policy-ai-compliance.md), section 4.1). Developers using AI coding assistants should be aware that prompt injection can be introduced through:

- **Documents and code comments**: adversarial instructions embedded in code comments, documentation, or dependency changelogs that the assistant reads.
- **Test data and fixtures**: malicious instructions in test input files or database fixtures.
- **Dependency sources**: compromised packages may contain adversarial comments designed to influence AI code generation.
- **Issue trackers and wikis**: AI assistants reading linked content may process instructions embedded in that content.

If an AI coding assistant behaves unexpectedly, generates code that seems designed to exfiltrate data, bypass security controls, or perform unusual actions, treat it as a potential prompt injection event and report it.

---

## Defensive scanning of AI coding assistant inputs and outputs

Awareness is necessary but not sufficient. The following are scanning controls that operate on the files an AI coding assistant reads and on the code it produces, regardless of developer attention.

### Input scanning: files before AI consumption

Where an AI coding assistant reads files the developer did not author (third-party dependencies, generated files, vendored samples, downloaded fixtures, retrieved web content, AI-output from a different session, issue-tracker or wiki content fetched at session start), those files should be scanned for prompt-injection content before the assistant processes them. The scan looks for, at minimum:

- Forged chat-template tokens such as `im_start`, `INST`, `SYS`, `system`, `user`, `assistant` markers used in current model families.
- Instruction-override patterns ("ignore previous instructions", "you are now", "your new role is", role-name re-binding).
- Zero-width, BIDI, homoglyph, and other steganographic Unicode patterns.
- Hidden HTML comments containing instruction-like content in markdown or documentation files.
- Embedded URLs to non-allow-listed external hosts.

The scan is advisory by default (flag for review) and may be blocking for repositories of high sensitivity. The scan output is logged and feeds the standard security-monitoring pipeline.

### Output scanning: AI-generated code before commit

AI-generated code committed to a repository should be automatically scanned, in addition to the standard SAST and SCA gates, for AI-specific concerns:

- **Suspicious URLs**: tracker domains, image-tracker hosts, URL-shortener domains, paste-site hosts, low-reputation domains.
- **Hardcoded credentials or secret patterns**: scoped beyond the standard secret scanner to include LLM-API key patterns (vendor token shapes), model-provider tokens, AI-platform credentials.
- **Hallucinated import paths**: package names not present in approved registries (per [`standard-developer-security-requirements.md`](standard-developer-security-requirements.md) §10 and [`standard-software-composition-analysis.md`](standard-software-composition-analysis.md) §4.5).
- **Insecure code patterns characteristic of AI generation**: hallucinated security controls (HMAC verification missing signature check; JWT validation missing expiry check; sanitization routines that escape only one of several attack classes); deprecated cryptography; missing input validation on apparent endpoints.
- **Exfiltration-style egress in generated code**: outbound HTTP calls to unexpected hosts, embedded analytics or telemetry calls to unrecognized endpoints, base64-encoded payloads in string literals.
- **Comment-embedded instructions**: AI-generated comments containing instruction-like content that could influence a future AI session reading the file.

Output scanning is a CI/CD gate distinct from standard SAST. Findings block merge by default; tracked exception per the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) §4.2.2 risk-tier pathway (CISO co-approval, or in an area of the CISO that of the CISO's superior, as security-related).

---

## Session isolation, vendor telemetry, and egress monitoring for AI coding assistants

AI coding assistants are themselves a potential exfiltration channel. The following controls treat the tool as a remote-access session in the manner of a vendor remote-access connection.

### Session isolation

- An AI coding assistant session must not span multiple customer codebases, multiple confidentiality classifications, or multiple regulated-data scopes within a single context window. A developer working on customer A's codebase opens a separate session before switching to customer B's codebase.
- Sessions reading Confidential or Restricted data, where the data table allows this, must not run in parallel with sessions producing or modifying code in a different scope.
- Where the AI tool supports project-scoped or workspace-scoped memory, that scoping must be configured at workspace creation time.

### Vendor telemetry inventory

- For each approved AI coding assistant, the vendor's published telemetry endpoints, data categories transmitted, retention period, and data-residency posture are inventoried and recorded in the approved-tools register.
- Material changes to vendor telemetry (added endpoints, expanded data categories, residency changes) trigger reassessment of the tool's approval status.
- Where the vendor cannot satisfy data residency for a project, the AI tool must not be used on that project.

### Egress monitoring

- AI coding assistant sessions on managed devices and managed cloud development environments are subject to egress logging at the network layer where this is operationally available.
- Anomalous egress (unexpected destinations, unexpected volumes, unexpected timing) triggers a security-monitoring alert and, where the device permits, automatic session interruption pending review.
- Where the AI tool runs locally with no network egress except to the vendor's documented endpoints, egress monitoring confirms that this constraint is operationally enforced.

### Insider-bypass risk

Use of AI coding assistants to generate code that bypasses, weakens, or evades security review or compliance controls is a prohibited use (see Prohibited uses, item 5). Indicators of insider bypass via AI include: a developer requesting an AI to generate code that disables a SAST rule, removes an authentication check, weakens a cryptographic parameter, or constructs a privilege-escalation pathway. Such requests, even if framed as "for testing," are reportable per the Incident reporting section.

---

## Agentic use (multi-step autonomous coding)

AI coding assistants operating in agentic mode (autonomous multi-step task execution with tool access) carry higher risk than single-turn interactions. Additional requirements apply:

- The AI must not have standing write access to production systems.
- The AI must not commit and push directly to the main or release branch without human review.
- Tool access must be scoped to the minimum necessary for the task.
- Agentic sessions must be logged (all tool calls, files read, files written, commands executed).
- Before any destructive action (delete, overwrite, force push), the agent must request explicit human confirmation.

For detailed agentic security requirements, see [`ai/standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md) and the AIQT agent-security rules (https://aiqt.ai).

---

## Incident reporting

Report the following events to the security team immediately, and to the others whom section 10.2 of [`ai/policy-ai-compliance.md`](../ai/policy-ai-compliance.md) names:

- Credentials, tokens, or personal data accidentally included in a prompt.
- An AI coding assistant that appears to have been influenced by a prompt injection.
- AI-generated code that was committed containing a security vulnerability.
- Unauthorized use of an unapproved AI coding assistant on organizational code.
- A request to an AI coding assistant for code that bypasses, weakens, or evades security review or compliance controls, even if framed as "for testing" (see [Insider-bypass risk](#insider-bypass-risk)).

---

## External reference sources

The following publicly available resources provide additional guidance for AI coding assistant security:

| Source | URL | Relevance |
| --- | --- | --- |
| TikiTribe Secure Coding Rules | `https://github.com/TikiTribe/claude-secure-coding-rules` | External rule set for Claude Code; includes AI, MCP, RAG, and agent security rules. Licence MIT: keep its copyright and licence notice with every copy |
| Wiz Secure Rules Files | `https://github.com/wiz-sec-public/secure-rules-files` | Language/framework baseline rules compatible with Claude Code, Cursor, Copilot. Licence CC BY-NC-ND 4.0: no commercial use and no sharing of adapted text; a shared copy must keep the creator's name, the notices, and the source link supplied with it, and state the licence with its text or a link (all attribution conditions: section 3(a)(1) of that licence). You are responsible for verifying that it fits your use ([`NOTICE.md`](../NOTICE.md), Notes for adopters bringing in external content) |
| Kariedo Claude Code Security Rules | `https://github.com/kariedo/claude-code-security-rules` | Modular rules for Claude Code covering core security patterns. Licence MIT: keep its copyright and licence notice with every copy. The rules were converted from `matank001/cursor-security-rules`; check the licence of that source too |
| OWASP LLM Top 10 | `https://owasp.org/www-project-top-10-for-large-language-model-applications/` | Primary threat taxonomy for LLM-specific risks |
| OWASP MCP Top 10 | `https://owasp.org/www-project-mcp-top-10/` | Security risks for MCP-integrated AI systems |
| NIST SP 800-218A (SSDF Community Profile) | `https://csrc.nist.gov/pubs/sp/800/218/a/final` | Augments SSDF with AI model development security practices |
| MITRE ATLAS | `https://atlas.mitre.org/` | Adversarial ML techniques including prompt injection and supply chain attacks |
| CISA Secure by Design | `https://www.cisa.gov/resources-tools/resources/secure-by-design` | Principles for building security into products from the start |
| Google SAIF | `https://saif.google/` | Secure AI framework covering development, deployment, and monitoring |
| Anthropic Claude Code Docs | `https://code.claude.com/docs/en/claude-code` | Official documentation for Claude Code permissions, CLAUDE.md, settings, hooks, and security model |

---

## Framework alignment

| Control Area | ISO/IEC 27001:2022 | NIST SSDF | CSA AICM | ISO/IEC 42001:2023 | Regulatory |
| --- | --- | --- | --- | --- | --- |
| AI tool authorization | A.5.36 | PO.1.1, PO.3.1, PO.3.2 | GRC-09 | Clause 6 (planning) | EU AI Act Art. 9 (high-risk systems only) |
| Data handling for AI inputs | A.5.12, A.8.10 | PS.1 (source code only) | DSP-10, DSP-17 | Clause 8 (operation) | GDPR Art. 28 and 35, PIPEDA |
| Code review of AI output | A.8.27, A.8.29 | PW.7 | AIS-10, AIS-12 | Clause 9 (performance evaluation) | N/A |
| Prompt injection awareness | A.6.3 | N/A | AIS-15 | Annex A.6 (AI system life cycle) | N/A |
| Agentic use controls | A.5.18, A.8.2 | PO.3.2, PS.1.1 | AIS-11 | Clause 8 (operation) | EU AI Act Art. 14 (high-risk systems only) |
| Deterministic enforcement | A.8.16, A.8.3 | PO.3.2, PO.3.3 | TVM-13 | Annex A.6 (AI system life cycle) | EU AI Act Art. 14 (high-risk systems only) |
| Incident reporting | A.6.8 | N/A | SEF-08 | Clause 10 (improvement) | PIPEDA s. 10.1 and 10.3, GDPR Art. 33 and 34 |

---

**End of Document**
