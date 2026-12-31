# Emergency Authority Standard

**Document Title:** Emergency Authority Standard\
**Document Type:** Standard\
**Version:** 0.4.0\
**Date:** 2026-12-31\
**Owner:** GRC Programme Manager\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`governance/standard-delegation-of-authority.md`](standard-delegation-of-authority.md), [`governance/principle-capability-is-not-authority.md`](principle-capability-is-not-authority.md), [`governance/register-role-authority.md`](register-role-authority.md), [`governance/policy-exception-and-risk-acceptance-management.md`](policy-exception-and-risk-acceptance-management.md), [`security/procedure-access-control.md`](../security/procedure-access-control.md), [`security/standard-privileged-access-management.md`](../security/standard-privileged-access-management.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`operations/procedure-change-management-and-configuration-control.md`](../operations/procedure-change-management-and-configuration-control.md), [`resilience/procedure-crisis-management-eoc-activation.md`](../resilience/procedure-crisis-management-eoc-activation.md), [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md), [`ai/plan-ai-incident-response.md`](../ai/plan-ai-incident-response.md), [`ai/standard-ai-human-oversight.md`](../ai/standard-ai-human-oversight.md), [`ai/standard-ai-access-and-agent-permissions.md`](../ai/standard-ai-access-and-agent-permissions.md), [`ai/framework-agentic-response-state-model.md`](../ai/framework-agentic-response-state-model.md)\
**Classification:** Public\
**Category:** Core Governance\
**Review Frequency:** Annual or as required by regulatory or framework change\
**Repository Path:** [`governance/standard-emergency-authority.md`](standard-emergency-authority.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

An emergency lets a person, a system, or an AI agent exercise authority it would not ordinarily hold, to prevent or limit harm when the normal approval path is too slow. The corpus already carries domain-specific emergency paths (break-glass access, emergency change, emergency patch, crisis activation, incident containment, precautionary suspension), each with its own approver and its own after-the-fact review. What it does not carry is the general construct those paths share: what makes an emergency grant valid, how it is bounded, when it expires, what triggers an independent review of its continuation, and how its use is judged for proportionality after the fact.

This standard states that construct once, so the domain procedures instantiate it rather than each reinventing a partial version. Not every domain procedure names the review of a renewal (section 4.5) and the review of proportionality (section 4.7). Where one does not, both are still due under this standard: the independent reviewer whom the organization designates (section 3) does them, and section 5 says what is kept as the record. It is the emergency counterpart to the [Delegation of Authority Standard](standard-delegation-of-authority.md): a delegation moves an authority the grantor holds to another subject under ordinary conditions; an emergency grant confers a temporary authority beyond the ordinary, justified by the emergency and surrendered when it ends.

## 2. Applicability

This standard applies to every temporary grant of authority beyond a subject's ordinary entitlements that is justified by an emergency, across all domains: emergency access and break-glass; emergency change, patch, and release; incident containment and isolation; crisis and continuity activation; precautionary access suspension; and the emergency authority of an AI agent. It applies whether the subject is a person, a role, a system, or an AI agent, and whether the grant is approved in advance for a defined class of emergency or declared in the moment.

It does not replace the domain procedures that carry the operational mechanics (who to call, which account to use, how to roll back); it states the authority rules those procedures apply. Where a domain procedure and this standard differ, the stricter of the two governs.

## 3. Relationship to other GRC documents

The [Capability Is Not Authority Principle](principle-capability-is-not-authority.md) fixes that an emergency grant, like any authority, comes from an explicit record and not from the ability to act; a sealed break-glass credential is capability, and its use is authorized only within a declared emergency. The [Delegation of Authority Standard](standard-delegation-of-authority.md) supplies the instrument shape this standard specializes, and the [Role Authority Register](register-role-authority.md) provides the role framework within which an adopter designates the emergency grantors and the independent reviewer this standard requires, since the register's own rows assign primary accountability and typical approval authority rather than these emergency roles. The [Exception and Risk Acceptance Management Policy](policy-exception-and-risk-acceptance-management.md) supplies the renewal-requires-fresh-review precedent this standard applies to emergency authority. The domain procedures listed in Related Documents carry the operational paths this standard governs.

## 4. Minimum requirements

### 4.1 The emergency-authority instrument and declaration trigger

An emergency grant is a recorded instrument, created at declaration or (for a pre-approved class) referenced at use, carrying at minimum: the declared emergency and the trigger that opened it; the role that declared the emergency and the role that conferred the specific authority (which may be one role or, per 4.2, two), each with the person who acted in it; the grantee (person, role, system, or AI agent); the specific authority granted, bounded to the minimum the emergency needs; the actions it permits; its expiry; and its unique identifier and lineage. A pre-approved emergency class (a documented break-glass path, a standing emergency-change category) is an advance approval of authority for a named trigger, distinct from the declaration that an actual emergency has occurred: activation requires the trigger to be evaluated and the emergency declared by an authorized party; for a narrow pre-approved autonomous class per 4.8, an externally enforced trigger evaluation activates the human-approved class rather than declaring the emergency itself, the human who approved the class remains the authority source, and the trigger evaluation and activation are recorded against the class with the authorizing subject and scope.

**Verbal grants.** Where the domain procedure allows a verbal grant, it is valid from the moment it is given, and the record follows within the time that this procedure sets: for emergency access, a ticket within 24 hours of the grant, or the access is revoked (sections 1.4.1 and 1.4.2 of the [Access Control Procedure](../security/procedure-access-control.md)); for an emergency change, a change request within 4 hours of the implementation (section 4 of the [Change Management Procedure](../operations/procedure-change-management-and-configuration-control.md)). Where a domain procedure sets no such time, the grant is recorded when it is given.

**Alert at the start.** When an emergency grant starts, an alert goes at once, also at night, to a person named in advance who did not declare the emergency and neither gives nor uses the authority. This can be the person who decides on renewals (section 4.5). Whoever gets the alert looks for misuse at once and can have the grant revoked (section 4.6). A later notice that a domain procedure sets does not replace this alert. For a cut that a security tool makes by itself under section 2.2 of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md), telling the SOC lead on duty at once takes the place of this alert.

### 4.2 Grantor standing, grantee identity, scope, and separation of duties

The authority to declare the emergency and the authority to confer the specific power need not rest in one role, and several domain procedures deliberately split them (an incident is opened and classified by one role, and the emergency access or change is approved by another). An emergency grant is valid only if the declaration is made by a role with standing to declare the emergency, the specific power is conferred by a role with standing to confer it, the authority is one that may be granted under emergency, and the grant is no broader than the emergency requires. Nobody gives emergency authority to themselves: the person who confers it is never the one who receives it. Separation of duties is preserved: the subject that declares the emergency is not, by that act alone, the independent reviewer of its renewal or the sole judge of its proportionality afterwards.

### 4.3 The least-harmful, reversible-action rule

Emergency authority is exercised through the least-harmful action that is effective, preferring a reversible action over an irreversible one where both would serve. Where only an irreversible action would be effective, it is taken under the emergency grant and recorded as irreversible with its justification. This rule is general: it holds across access, change, containment, and continuity, not only where a single domain procedure happens to state it.

### 4.4 Duration, automatic expiry, and return to ordinary authority

An emergency grant is time-bounded and expires automatically at a defined point, at the latest 24 hours after it was conferred, or on the resolution of the emergency, whichever is first; it does not persist by inertia. It lasts longer than 24 hours only if it is extended before then, each time by 24 hours at most: the first two times by the independent person named in advance, and from the third time on by the Executive Committee (section 4.5). On expiry, the subject returns to its ordinary authority, and any capability opened for the emergency (an unsealed account, a widened rule, a suspended control) is closed or restored. A permanent change made under emergency authority is converted to the ordinary change path rather than left standing on the emergency grant. A cut under section 2.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) does not reconnect by itself at expiry; that section says who then decides. The times in this section do not apply to a cut that a security tool makes by itself under that section: it lasts until the SOC lead on duty, the Incident Commander, or the CISO ends it. Section 4.1 asks for no expiry for such a cut either, and the rule in section 2 that the stricter page governs does not bring one back.

### 4.5 Renewal and the independent review it triggers

Continuing an emergency grant beyond its expiry is a renewal, not a continuation, and a renewal triggers a review independent of the original grantor before the authority continues. The organization names in advance the person who does this review and decides on the first two renewals, also at night. From the third renewal on, the Executive Committee does the review and decides. Whoever asks for a third or later renewal asks the Committee early enough that it can decide before the grant ends; without a decision, the grant lapses at expiry. Each renewal lasts 24 hours at most. The review confirms the emergency still holds, the authority is still the minimum needed, and the least-harmful-action rule is still being met. A later renewal thus gets a higher review than an earlier one, as the exception policy also requires for its renewals. An emergency grant that is not renewed through this review lapses at expiry. For a cut under section 2.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), the check that section sets before the cut ends is this review for the first two renewals; from the third on, the Executive Committee decides here too. A cut that a security tool makes by itself under that section needs no renewal, so this section does not apply to it.

### 4.6 Revocation, hand-back, and propagation

The grantor, or the independent reviewer, can revoke an emergency grant before expiry, with the revocation taking effect promptly. On revocation or expiry, the propagation is demonstrable: every credential, entitlement, session, and onward grant opened under the emergency instrument (its lineage) is closed, and the closure is confirmed rather than assumed. An emergency grant is also revoked automatically on a lifecycle event of the person who conferred it or of the grantee, appropriate to the type (a person's role change or separation, a role's reassignment, a system's or AI agent's decommissioning or scope change), as section 4.4 of the [Delegation of Authority Standard](standard-delegation-of-authority.md) sets for every delegation. If the emergency goes on, a role with standing under 4.2 confers the authority anew.

**Onward grants.** A grantee passes emergency authority on only if the instrument expressly allows it, never with a broader scope or a later expiry than its own grant, and only to the depth that the instrument permits (section 4.3 of that standard). Without such words, an onward grant is prohibited.

### 4.7 Retrospective proportionality review

Every exercise of emergency authority is reviewed for proportionality within 5 business days after the grant ends, independently of the subject that exercised it. The review judges necessity (was the emergency real), alternatives (was a less-harmful effective action available), scope (was the authority the minimum needed), duration (was it surrendered promptly), resulting harm (what the action cost), and restoration (was ordinary authority and control restored). This is distinct from the effectiveness or lessons-learned review a domain procedure already runs: it judges whether the emergency power was proportionate, not only whether it worked. A finding of disproportionate use routes to the responsible governance authority. A cut that a security tool makes by itself under section 2.2 of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md) needs no such review; once a month, the CISO looks at all such cuts together, as that section says.

### 4.8 AI-agent emergency authority

An AI agent can hold emergency authority only under the rules above, tightened at the points where an agent's capability could substitute for a grant. An agent never declares its own emergency, expands its own scope, selects its own approver, renews its own authority, or suppresses its own review; each of those is a grant act reserved to an authorized human grantor, and the authority is enforced outside the model, not by the model's own restraint. Pre-approved autonomous action in an emergency is limited to narrow, tested, reversible fail-safe or containment classes, as the [Agentic Response State Model](../ai/framework-agentic-response-state-model.md) already governs for agent containment; an irreversible emergency action retains per-action human approval per the [AI Human-Oversight Standard](../ai/standard-ai-human-oversight.md). On expiry the agent's capability scope is restored automatically, and the agent, its human grantor and accountable owner, the trigger, the actions, the results, any reversals, and the renewal decisions all remain reconstructable. This section adds the emergency-authority lifecycle (declaration, expiry, independent renewal review, retrospective proportionality) that the existing agentic containment model does not itself provide.

## 5. Evidence requirements

- The emergency-authority instrument for each grant (the fields in 4.1, including identifier and lineage), retained under the `Governance authorization and delegation records` category in the Data Retention Schedule ([`governance/register-data-retention-schedule.md`](register-data-retention-schedule.md)): 7 years after expiry or revocation. This also holds where a change request or an access ticket serves as the instrument, even if its own procedure keeps such records for a shorter time.
- Evidence that the declaring role held the standing to declare the emergency, and that the conferring role held the standing to confer the specific authority (recorded separately where 4.2 splits them).
- The expiry and the record of return to ordinary authority, including closure or restoration of any capability opened.
- The alert at the start of each grant: when it was sent, and to whom.
- The independent-review record for each renewal.
- Revocation records, including the propagation confirmation that downstream credentials, entitlements, sessions, and onward grants were closed.
- The retrospective proportionality review for each exercise of emergency authority that needs one (section 4.7).

## 6. Compliance notes

Emergency authority is proportionate to the harm it averts: a short break-glass read is lighter than an emergency change to a safety-critical system, which carries tighter scope, a shorter expiry, and closer review. This standard states the authority rules; the enforcing mechanics live in the access-control, privileged-access, incident-response, change-management, and crisis procedures, and the records-retention schedule governs how long the instruments are kept. Nothing here lowers a domain procedure's stricter requirement.

## 7. Framework alignment

The alignment below is analogical (each row aligns with or is informed by the cited reference) and at the control-family and category level, not a prescriptive crosswalk. Control identifiers are verified against the held source texts. The standard's distinctive rules, the least-harmful reversible-action rule (4.3), the independent renewal review (4.5), and the retrospective proportionality review (4.7), are locally derived: the references below inform the adjacent access, change, incident, and recovery concepts and do not themselves prescribe those rules.

| Requirement | CSA CCM v4.1.0 | CSA AICM v1.1.0 | NIST SP 800-53 Rev. 5 | ISO/IEC 27001:2022 | NIST CSF 2.0 |
| --- | --- | --- | --- | --- | --- |
| Emergency authority is a scoped, time-bounded grant with a declaration trigger | CCC-08 (Exception Management); IAM-10 (Management of Privileged Access Roles) | n/a | AC-2(2) (Automated Temporary and Emergency Account Management) | A.8.2 (Privileged access rights); A.5.15 (Access control) | GV.RR (Roles, Responsibilities, and Authorities); PR.AA |
| Least privilege for the granted authority | IAM-05 (Least Privilege) | n/a | AC-6 (Least Privilege) | A.5.18 (Access rights) | PR.AA |
| Time-bounded, reviewed privileged access | IAM-10 (Management of Privileged Access Roles) | n/a | AC-6(7) (Review of User Privileges) | A.5.18 (Access rights) | PR.AA |
| Rollback and recovery to a known-good state | CCC-09 (Change Restoration); BCR-09 (Disaster Response Plan) | n/a | CP-10 (System Recovery and Reconstitution) | A.8.13 (Information backup) | RC.RP |
| Incident response and containment | SEF-07 (Incident Management and Response); SEF-03 (Incident Response Plans) | n/a | IR-4 (Incident Handling); IR-4(5) (Automatic Disabling of System) | A.5.26 (Response to information security incidents) | RS.MA; RS.MI |
| Incident records and post-incident learning | SEF-09 (Incident Records Management) | n/a | IR-4 (Incident Handling) | A.5.27 (Learning from information security incidents) | ID.IM (Improvement) |
| AI-agent emergency authority (4.8) | n/a | GRC-15 (Human supervision); IAM-18 (Agent Access Restriction) | n/a | n/a | GV.RR (Roles, Responsibilities, and Authorities) |

---

## 8. Limitations

This standard is a CC BY-SA 4.0 baseline. It states the authority rules for emergencies; the operational paths, approvers, and rollback mechanics live in the domain procedures it governs, and an adopter makes the grantors, the independent reviewer, and the expiry windows, within the 24 hours of section 4.4, definitive in its own authority schedule. The standard is not a substitute for those procedures or for per-system emergency planning.

---

**End of Document**
