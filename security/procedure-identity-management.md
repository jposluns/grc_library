# Identity Management Procedure

**Document Title:** Identity Management Procedure\
**Document Type:** Procedure\
**Version:** 2.3.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`security/procedure-access-control.md`](procedure-access-control.md), [`security/procedure-onboarding-and-offboarding.md`](procedure-onboarding-and-offboarding.md), [`security/standard-privileged-access-management.md`](standard-privileged-access-management.md), [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material platform or regulatory change\
**Repository Path:** [`security/procedure-identity-management.md`](procedure-identity-management.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure defines the processes for managing digital identities throughout their lifecycle: creation, maintenance, authentication configuration, privileged access management, and termination. It ensures that every identity within the organization's systems is unique, accountable, appropriately privileged, and subject to regular review.

---

## Scope

Applies to all user identities, service accounts, and machine identities across all organizational platforms including on-premises systems, cloud platforms, applications, network devices, and development environments. Covers employees, contractors, temporary workers, and third-party service accounts.

---

## Roles and responsibilities

| Role | Responsibility |
| --- | --- |
| **CISO** | Owns identity governance policy; approves privileged identity changes. |
| **IT Operations: Identity Team** | Executes identity lifecycle operations; manages identity platform. |
| **HR / People Operations** | Initiates onboarding and offboarding notifications. |
| **Manager / People Leader** | Approves identity requests for their team; confirms offboarding completeness. |
| **Internal Audit** | Reviews identity inventory and access certification completeness annually. |

---

## 1. Identity creation

1.1 Identity creation is triggered by the approved onboarding workflow initiated by HR or People Operations.

1.2 Each user receives a unique identity. Shared accounts and shared credentials are prohibited, also for service accounts: each service account belongs to one entity, with a named owner (item 1.4), as item 4.2.4 of the [Identity and Access Management Policy](policy-identity-and-access-management.md) and item 2.4 of the [Access Control Procedure](procedure-access-control.md) set.

1.3 Identity creation includes:
- Unique username following the approved naming convention.
- Role-based group membership assignment aligned to job function.
- Multi-factor authentication (MFA) enrolment: mandatory before first login.
- Initial password set to a temporary value requiring change at first login. It is handed over only in one of the ways in item 5.2.1 of the [Onboarding and Offboarding Procedure](procedure-onboarding-and-offboarding.md), which say how the person's identity is checked.

1.4 Service account identities require:
- Named owner (role title).
- Documented business justification.
- Defined expiry date or review date.
- No interactive login: a managed identity or a dedicated non-interactive account, as section 4.2 of the [Privileged Access Management Standard](standard-privileged-access-management.md) requires. Anything else needs an approved exception under the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md).

1.5 All new identities are recorded in the identity management platform within 1 business day of creation.

---

## 2. Authentication standards

2.1 Multi-factor authentication (MFA) is mandatory for all interactive user accounts, on every system, and for all remote access, as item 4.3.2 of the [Information Security Policy](policy-information-security.md) sets. That includes:
- All cloud platform and cloud application access.
- All privileged and administrative accounts.
- All access to systems containing sensitive or personal data.

2.2 FIDO2 / passkey authentication is the preferred MFA method where supported. For a privileged account, a method that resists phishing is mandatory, and codes sent by SMS are not permitted (section 5 of the [Authentication and Password Management Standard](standard-authentication-and-password-management.md)).

2.3 Password requirements for accounts where password authentication applies:
- Minimum 14 characters for standard accounts; 20 characters for privileged accounts, per [`security/standard-authentication-and-password-management.md`](standard-authentication-and-password-management.md) (the authoritative password standard).
- Complexity: characters from at least three of upper case, lower case, numbers, special characters, per Section 4 of the authoritative standard.
- No reuse of the last 12 passwords.
- No periodic forced rotation of human (interactive) passwords unless compromise is suspected; service account passwords must be rotated as Section 7 of the authoritative standard requires (at least annually, upon a change of any person who knows the password, and immediately upon suspected compromise). Where safety or care depends on an account, or may depend on it, people come first, as the last paragraph of that section sets.
- Passwords must not appear in known breach databases (checked via enterprise password protection service).

2.4 Passwordless authentication is preferred and actively implemented for new systems.

---

## 3. Privileged identity management

3.1 Privileged identities (domain admin, cloud admin, root, sudo, security platform admin) are managed through the Privileged Identity Management (PIM) system.

3.2 PIM controls:
- Just-in-time activation required: no standing privileged access, except for the break-glass accounts in [procedure-access-control.md](procedure-access-control.md) 6.3, and except where just-in-time activation is genuinely unavailable and standing access is authorized through the formal exception process governed by the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (Section 4), per [procedure-access-control.md](procedure-access-control.md) 6.2.
- Time-limited sessions: the maximum duration of a privileged-role activation is governed by the [Privileged Access Management Standard](standard-privileged-access-management.md) §4.2 (the single authoritative source).
- Approval workflow required for activation. The approval is kept apart from the use and the setup of the access, as item 4.3.2 of the [Identity and Access Management Policy](policy-identity-and-access-management.md) (segregation of duties) requires for high-risk roles.
- Full session recording and logging.
- Quarterly access review, conducted by the System Owner and validated by the IAM Team (section 5 of the [Privileged Access Management Standard](standard-privileged-access-management.md)); in addition, the CISO reviews privileged activity each quarter (item 6.1 of the [Access Control Procedure](procedure-access-control.md)).

3.3 Privileged accounts are separate from day-to-day user accounts: no single account is used for both standard and privileged operations.

3.4 Privileged access for external vendors is time-limited and scoped to minimum required permissions.

---

## 4. Identity maintenance

4.1 Identity attributes (role, department, manager) are maintained by HR and updated within 1 business day of change.

4.2 Role changes trigger an automatic access review notification to the system owner and Identity Team. Privileged access of the former role is revoked within 2 hours of the effective date of the change, and all other access that the new role does not need is removed within 5 business days of the notification by HR (section 6.3 of the [Onboarding and Offboarding Procedure](procedure-onboarding-and-offboarding.md)).

4.3 Accounts inactive for 45 days are automatically disabled. Accounts inactive for 90 days are reviewed for deactivation.

4.4 Service accounts are reviewed annually; a privileged service account is reviewed quarterly, like every other privileged account (section 5 of the [Privileged Access Management Standard](standard-privileged-access-management.md)). Accounts with no activity in 90 days are disabled pending investigation.

---

## 5. Access certification

5.1 Access certifications confirm that each identity's access remains appropriate.

5.2 Certification frequency, as item 4.3.4 of the [Identity and Access Management Policy](policy-identity-and-access-management.md) sets (that item is authoritative):
- All accounts: at least annual certification.
- Access to high-sensitivity systems, as that item defines them: semi-annual certification.
- Privileged accounts: quarterly certification.
- Third-party accounts: on contract renewal and at minimum annually.

5.3 Certification is conducted by the account owner's manager and the system owner. For a privileged account, the System Owner conducts it and the IAM Team validates it (item 3.2).

5.4 Uncertified access is suspended pending confirmation and permanently revoked if not certified within 10 business days. Access that a review flags is removed sooner, and a privileged account that cannot be justified is revoked at once; item 4.5.2 of the [Identity and Access Management Policy](policy-identity-and-access-management.md) sets both.

---

## 6. Identity termination

6.1 Identity termination is triggered by the offboarding workflow.

6.2 Termination timeline:
- Voluntary departure: general access disabled at the end of the last working day; privileged access revoked within 2 hours of the departure notification, per [`security/standard-privileged-access-management.md`](standard-privileged-access-management.md) §5.
- Involuntary termination: privileged access revoked first, within 1 hour of the suspension instruction being received by IT Operations; the critical access-removal actions listed in [`security/procedure-onboarding-and-offboarding.md`](procedure-onboarding-and-offboarding.md) §8.2.1 are completed within the same 1-hour window; remaining actions follow that procedure's Section 11 checklist timelines.

6.3 Termination includes:
- Disabling the account in all identity systems.
- Removing all group memberships and role assignments.
- Revoking all active sessions and tokens.
- Revoking or transferring any certificates or keys owned by the identity.
- Transferring ownership of data and shared resources.

6.4 Identity records are retained per the Data Retention Schedule for audit purposes.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 27001:2022 | Annex A.5.15: Access control; A.5.16: Identity management; A.5.17: Authentication information; A.5.18: Access rights | Identity lifecycle governance |
| ISO/IEC 27002:2022 | §5.16: Identity management; §5.17: Authentication information | Identity and authentication controls |
| ISO/IEC 24760 (Parts 1 to 3, 2025) | A framework for identity management | Identity-management concepts, reference architecture, and practice |
| NIST SP 800-53 Rev. 5 | IA: Identification and Authentication Family | Identity assurance controls |
| NIST SP 800-63A-4 | Digital Identity Guidelines: Identity Proofing and Enrollment | Identity proofing and enrolment assurance |
| NIST SP 800-207 | Zero Trust Architecture | Continuous identity validation |
| COBIT 2019 | DSS05.04 | Identity security operations |
| CSA CCM v4.1 | IAM-01 through IAM-10, IAM-12 through IAM-15 | Cloud identity and access management |

---

**End of Document**
