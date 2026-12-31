# Personnel Security Screening Standard

**Document Title:** Personnel Security Screening Standard\
**Document Type:** Standard\
**Version:** 1.2.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/policy-information-security.md`](policy-information-security.md), [`security/policy-identity-and-access-management.md`](policy-identity-and-access-management.md), [`security/standard-privileged-access-management.md`](standard-privileged-access-management.md), [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../risk/standard-third-party-and-supply-chain-risk.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material threat, framework, or regulatory change\
**Repository Path:** [`security/standard-personnel-security-screening.md`](standard-personnel-security-screening.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard defines the organization's minimum requirements for personnel security screening. It governs pre-employment background verification for all employees and contractors, with heightened requirements for roles with access to sensitive systems, data, or privileged accounts.

A representative scenario, in which a departed individual's still-active account is exploited, underscores the critical importance of sound identity lifecycle controls. Personnel screening is the first preventive layer; it must be paired with rigorous onboarding and offboarding procedures to ensure that access rights accurately reflect current employment status throughout the personnel lifecycle.

This standard supports the Identity and Access Management Policy, the Information Security Policy, and personnel security requirements under CTPAT Minimum Security Criteria and the Canada Partners in Protection (PIP) programme.

---

## 2. Scope

1. Applies to all new hires, contractors, and consultants prior to onboarding.
2. Applies to existing personnel when promoted or reassigned into security-sensitive roles.
3. Does not apply to existing employees in their current role unless re-screening is triggered by a role change or a specific risk event, or item 5 of section 6 applies.

---

## 3. Governance and accountability

| Role | Responsibility |
| --- | --- |
| **Human Resources** | Initiates and manages the screening process; maintains screening records; notifies the Hiring Manager of any adverse finding, and the CISO only of those that item 2 of section 7 names. A finding about the CISO goes to the CISO's superior instead. |
| **Chief Information Security Officer (CISO)** | Defines screening requirements for security-sensitive roles; reviews the adverse findings that item 2 of section 7 names, except one about the CISO. |
| **Hiring Manager** | Confirms role classification and security sensitivity before hire; approves any conditional onboarding pending screening completion. |
| **Legal Counsel** | Advises on applicable legal constraints (privacy, police-record-check, and consumer-reporting law) on background check scope by jurisdiction. |

---

## 4. Screening requirements by role tier

All personnel must be screened to the tier corresponding to their role classification. Where a role spans multiple tiers, the higher tier applies.

| Role Tier | Examples | Required Screening Elements |
| --- | --- | --- |
| **Tier 1: Standard** | All employees and contractors with system access | Identity verification; employment history confirmation; right-to-work verification |
| **Tier 2: Elevated** | Finance, HR, payroll, legal, procurement | All Tier 1 requirements; criminal record check (where permitted by jurisdiction); reference checks (minimum 2) |
| **Tier 3: Privileged** | IT Operations, system administrators, developers with production access, security personnel | All Tier 2 requirements; enhanced reference checks; verification of relevant qualifications or certifications where claimed |
| **Tier 4: Executive / High-Trust** | CxO, ELT, roles with board or audit committee access | All Tier 3 requirements; media and regulatory screening where applicable and permitted |

---

## 5. Jurisdiction constraints

Background check scope varies by jurisdiction. Criminal record checks and certain credit-related checks are subject to applicable provincial law (Quebec Law 25 for privacy; Ontario's Police Record Checks Reform Act, 2015 for police record checks), US state-level restrictions, and applicable local law in Latin American and European locations. Legal Counsel must confirm the permitted scope for each jurisdiction before screening is conducted. Screening must not exceed what is authorized by applicable law. Where legal constraints prohibit a required screening element, Human Resources must document the limitation and notify the CISO before onboarding proceeds.

---

## 6. Screening timing

1. Screening must be initiated before an offer of employment is finalized.
2. Screening must be substantially complete before the individual is granted access to company systems.
3. Conditional access pending screening completion requires written CISO approval and must be documented with a defined completion deadline.
4. Access is not granted until the minimum Tier 1 requirements are verified.
5. Before somebody who already works for the organization gets administrator (privileged) rights, Human Resources looks at the earlier screening. Within the limits of section 5, the CISO sees every adverse finding in it, also an old one, before the rights are given. For people who may need such rights in an emergency, this is done in advance where possible. In an emergency, as section 1.4 of the [Access Control Procedure](procedure-access-control.md) defines it, the CISO or the Delegated Security Lead (the CISO's deputy in that procedure) may give the rights without this check, but never to themselves, and only for the time of the emergency. The rights end with it. Once they are given, Human Resources looks at the earlier screening without delay, and the CISO sees every adverse finding in it, within the same limits. In the normal case and in an emergency, a finding about the CISO goes to the CISO's superior instead, as item 2 of section 7 says.

---

## 7. Adverse findings

1. Adverse findings are reviewed by Human Resources and the relevant Hiring Manager.
2. The CISO is notified of every adverse finding about a person who has, or is to receive, administrator (privileged) rights, whatever the role tier. For everybody else in a Tier 3 or Tier 4 role, the CISO is notified of any adverse finding related to fraud, computer crime, or breach of trust, and of no other finding. A finding about the CISO goes to the CISO's superior instead, who also reviews it.
3. Human Resources manages the decision on offer withdrawal or role reassignment in consultation with Legal Counsel.
4. Adverse finding decisions and the rationale for each outcome are documented and retained in accordance with the Records Retention and Destruction Standard.
5. Adverse findings do not automatically disqualify a candidate; decisions must be proportionate to the nature of the finding and the sensitivity of the role.

---

## 8. Contractor and third-party screening

1. Contractors and third-party personnel must provide evidence of background screening conducted by their employer or agency before being granted access to the organization's systems or facilities.
2. Where a third-party employer cannot confirm that screening has been conducted, the organization may:
 a. Conduct its own screening at the contractor's expense; or
 b. Restrict the contractor to lower-risk system access with appropriate technical controls applied.
3. Third-party screening requirements are included in supplier contracts per the Third-Party Risk Standard.
4. Spot-check audits of contractor screening compliance are conducted annually by Human Resources in coordination with the CISO.

---

## 9. Records retention

Screening records, adverse finding decisions, and conditional access approvals are retained in accordance with the Records Retention and Destruction Standard. Minimum retention is seven years after employment, contract, or engagement ends, or five years from the date of the screening outcome, whichever is longer (aligned with the Records Retention and Destruction Standard).

---

## 10. Framework alignment

| Requirement Area | ISO/IEC 27001:2022 | NIST SP 800-53 Rev. 5 | CSA CCM v4.1 | CTPAT / PIP / BASC |
| --- | --- | --- | --- | --- |
| Pre-employment screening | A.6.1 | PS-3 | HRS-01 | CTPAT Personnel Security; Canada PIP: Personnel and Staffing; BASC International Security Standard 6.0.2/6.0.3 §3.1.1 |
| Contractor screening | A.6.1 | PS-7 | HRS-01 | CTPAT Personnel Security |
| Role-based access consideration | A.5.15 | PS-2 | IAM-06 | N/A |
| Records and accountability | A.5.33 | SI-12 | HRS-09 | N/A |

---

**End of Document**
