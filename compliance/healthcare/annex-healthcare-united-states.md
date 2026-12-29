# United States HIPAA Sector Requirements Annex

**Document Title:** United States HIPAA Sector Requirements Annex\
**Document Type:** Annex\
**Version:** 0.1.0\
**Date:** 2026-12-29\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/README.md`](../README.md), [`compliance/healthcare/README.md`](README.md), [`compliance/healthcare/annex-healthcare-sector-requirements.md`](annex-healthcare-sector-requirements.md), [`compliance/healthcare/procedure-hipaa-operational-compliance.md`](procedure-hipaa-operational-compliance.md), [`privacy/jurisdictions/annex-privacy-united-states.md`](../../privacy/jurisdictions/annex-privacy-united-states.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../policy-legal-and-regulatory-compliance.md), [`security/policy-information-security.md`](../../security/policy-information-security.md), [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md)\
**Classification:** Public\
**Category:** Compliance: Sector-Specific\
**Review Frequency:** Annual and upon material HIPAA rule (Security, Privacy, Breach Notification) or HHS OCR guidance change\
**Repository Path:** [`compliance/healthcare/annex-healthcare-united-states.md`](annex-healthcare-united-states.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex describes how an organization subject to the US Health Insurance Portability and Accountability Act (HIPAA) can use the core GRC library to meet HIPAA's operational obligations, and where HIPAA requires artefacts and processes the library does not itself produce. It deepens the sector-generic [healthcare annex](annex-healthcare-sector-requirements.md) into a rule-by-rule operational view: role determination, the Security Rule safeguard families, the Privacy Rule use-and-disclosure core, the Breach Notification Rule mechanics and timelines, the enforcement and penalty structure, and the mapping of the Security Rule safeguards to library documents through the NIST SP 800-66r2 implementation crosswalk, which addresses only the Security Rule and does not directly address the Privacy, Breach Notification or Enforcement Rules.

This annex does not reproduce the text of 45 CFR Parts 160, 162, and 164, the HHS Office for Civil Rights (OCR) guidance, or the NIST SP 800-66r2 crosswalk tables. Adopting organizations consume those from the official source. The annex cites obligations by their regulatory section identifier so a reader can locate the controlling text.

Two boundaries keep this annex from duplicating content the library already holds:

- The **HIPAA regulatory landscape and overview** (the three rules, the HITECH Act, and the pending Security Rule Notice of Proposed Rulemaking) live in the sector-generic [healthcare annex](annex-healthcare-sector-requirements.md). This annex references that overview and does not restate it.
- The **privacy-law framing of HIPAA** (covered-entity and business-associate status as it bears on the US privacy-law landscape, cross-border transfer, and the interaction with state privacy statutes) lives in the [US privacy jurisdiction annex](../../privacy/jurisdictions/annex-privacy-united-states.md). This annex treats HIPAA at the healthcare-operational level and cross-references the privacy annex for the privacy-law view.

The individual-rights response clocks, the Notice of Privacy Practices and minimum-necessary duties, the six-year documentation-retention schedule, the four-factor breach-determination test, and the business associate agreement content requirement are operationalized step-by-step in the [HIPAA Operational Compliance Procedure](procedure-hipaa-operational-compliance.md); this annex is the regime map, and the procedure is the executable detail.

---

## Applicability triggers

The library is relevant to HIPAA where the organization:

1. Is a **covered entity**: a health plan, a health care clearinghouse, or a health care provider that transmits health information electronically in connection with a HIPAA transaction.
2. Is a **business associate**: a person or entity that creates, receives, maintains, or transmits protected health information (PHI) on behalf of a covered entity, or that provides services to a covered entity involving PHI.
3. Is a **subcontractor** of a business associate that creates, receives, maintains, or transmits PHI on the business associate's behalf (bound through the flow-down at 45 CFR 164.308(b) and 164.314(a)).

The library is not relevant to HIPAA where the organization neither handles PHI nor provides a PHI-touching service to a covered entity or business associate. HIPAA applicability is independent of, and additional to, any state privacy-law obligation; an organization can be subject to both.

---

## Role determination

The obligations that attach to an organization depend on its HIPAA role, so role determination is the first operational step.

| Role | Test | Principal obligations |
| --- | --- | --- |
| Covered entity | Health plan, clearinghouse, or provider transmitting health information electronically for a HIPAA transaction | The Privacy Rule (45 CFR 164 Subpart E), the Security Rule (Subpart C), and the Breach Notification Rule (Subpart D) in full; execute business associate agreements with each business associate. A clearinghouse that acts as a business associate of another covered entity has only the Privacy Rule duties that 164.500(b)(1) lists |
| Business associate | Creates, receives, maintains, or transmits PHI for a covered entity | The Security Rule in full; the Breach Notification Rule obligation to notify the covered entity (164.410); the Privacy Rule duties that apply to it directly, among them the limits on use and disclosure, the required disclosures, and minimum necessary (164.502(a)(3) and (4), 164.502(b)); and the terms of the business associate agreement (164.314(a), 164.504(e)) |
| Subcontractor | Handles PHI on a business associate's behalf | The same business-associate obligations, bound through the flow-down agreement the business associate must obtain (164.308(b), 164.314(a)) |

A single organization can hold more than one role for different data flows (for example, a covered entity for its own members and a business associate for another covered entity's members); role determination is per data flow, not per organization.

---

## Obligations by rule

This section states the obligations at the rule and safeguard-family level and cites the controlling section. It does not reproduce the regulatory text.

### Security Rule (45 CFR 164 Subpart C)

The Security Rule protects electronic PHI (ePHI). Its general-requirements standard (164.306) requires covered entities and business associates to protect the confidentiality, integrity, and availability of all ePHI they hold, and adopts a **flexibility-of-approach** model: the safeguards are scaled to the organization's size, complexity, capabilities, technical infrastructure, cost, and the probability and criticality of the risks. Each implementation specification is marked **Required** or **Addressable**; an addressable specification must be implemented where reasonable and appropriate, or, where it is not, the organization documents why and adopts an equivalent alternative measure where reasonable and appropriate. Addressable does not mean optional.

The safeguards fall in three families plus an organizational and a documentation standard:

| Safeguard family | Section | Scope |
| --- | --- | --- |
| Administrative safeguards | 164.308 | The Security Management Process (including the risk analysis and risk management that anchor the rule), workforce security, information-access management, awareness and training, incident procedures, contingency planning, evaluation, and business associate contracts |
| Physical safeguards | 164.310 | Facility access controls, workstation use and security, and device and media controls |
| Technical safeguards | 164.312 | Access control, audit controls, integrity, person-or-entity authentication, and transmission security |
| Organizational requirements | 164.314 | Business associate contract content and group-health-plan provisions |
| Policies, procedures, and documentation | 164.316 | Reasonable and appropriate policies and procedures, with documentation retained for six years from creation or last-effective date, whichever is later |

The safeguard tables in the [healthcare sector annex](annex-healthcare-sector-requirements.md) (HIPAA security rule section) name a library page for most safeguards. The table below lists the duties that those tables leave out or cover only in part, each with its library page; a few rows repeat a duty that those tables also cover. "None" means that no library page carries the duty, so the organization writes its own text.

| Section | Duty | Library page |
| --- | --- | --- |
| 164.308(a)(1)(ii)(C) | Sanction workforce members who break the security policies and procedures (Required) | [Security Disciplinary Process Procedure](../../security/procedure-security-disciplinary-process.md) |
| 164.308(a)(1)(ii)(D) | Regularly review records of system activity, such as audit logs, access reports, and security incident tracking reports (Required) | [Logging and Monitoring Standard](../../security/standard-logging-and-monitoring.md), section 4.8 |
| 164.308(a)(2) | Identify the security official who is responsible for the Security Rule policies and procedures (standard) | [Information Security Policy](../../security/policy-information-security.md), section 3 (the CISO) |
| 164.308(a)(3)(ii)(B) | Determine that a workforce member's access to ePHI is appropriate (Addressable) | [Personnel Security Screening Standard](../../security/standard-personnel-security-screening.md); [Access Control Procedure](../../security/procedure-access-control.md), section 3 |
| 164.308(a)(3)(ii)(C) | End access to ePHI when the work ends or the access is no longer appropriate (Addressable) | [IT Onboarding and Offboarding Procedure](../../security/procedure-onboarding-and-offboarding.md) |
| 164.308(a)(4)(ii)(A) | Protect the ePHI of a clearinghouse from the larger organization that it is part of (Required) | [Network Security and Segmentation Standard](../../operations/standard-network-security-and-segmentation.md); [Access Control Procedure](../../security/procedure-access-control.md) |
| 164.308(a)(4)(ii)(B) and (C) | Grant access under a policy; establish, document, review, and modify each user's right of access (Addressable) | [Access Control Procedure](../../security/procedure-access-control.md), sections 1 to 5 |
| 164.308(a)(5)(ii)(A) | Give periodic security updates to the workforce (Addressable) | [Security Awareness and Training Standard](../../security/standard-security-awareness-and-training.md) |
| 164.308(a)(5)(ii)(B) | Guard against, detect, and report malicious software (Addressable) | [Endpoint Hardening Standard](../../security/standard-endpoint-hardening.md), section 6 |
| 164.308(a)(5)(ii)(C) | Monitor log-in attempts and report discrepancies (Addressable) | [Security Monitoring and Alert Management Procedure](../../operations/procedure-security-monitoring-and-alert-management.md) |
| 164.308(a)(5)(ii)(D) | Create, change, and safeguard passwords (Addressable) | [Authentication and Password Management Standard](../../security/standard-authentication-and-password-management.md) |
| 164.308(a)(7)(ii)(D) | Periodically test and revise the contingency plans (Addressable) | [Continuity and Recovery Testing Procedure](../../resilience/procedure-continuity-and-recovery-testing.md) |
| 164.308(a)(7)(ii)(E) | Assess how critical each application and its data are for the contingency plans (Addressable) | [Business Impact Analysis Procedure](../../resilience/procedure-business-impact-analysis.md) |
| 164.310(a)(1), (a)(2)(ii) and (iii) | Limit physical access to systems and the facility (standard); safeguard the facility and its equipment against unauthorized access, tampering, and theft (Addressable); control and validate access by role, including visitors, and control access to software programs for testing and revision (Addressable) | [Physical Security of IT Infrastructure Standard](../../operations/standard-physical-security-of-it-infrastructure.md), for IT rooms and equipment; the rest of the facility: none |
| 164.310(a)(2)(i) | Allow access to the facility to restore lost data in an emergency (Addressable) | None |
| 164.310(a)(2)(iv) | Document repairs and changes to the parts of the facility that concern security, such as doors, locks, walls, and hardware (Addressable) | None |
| 164.310(b) | Specify the functions, the manner of use, and the surroundings of workstations that can access ePHI (standard) | [Acceptable Use Policy](../../security/policy-acceptable-use.md), for use; [Remote Working Security Standard](../../security/standard-remote-working-security.md), section 6, for remote surroundings; surroundings on site: none |
| 164.310(c) | Physically restrict every workstation that accesses ePHI to authorized users (standard) | [Physical Security of IT Infrastructure Standard](../../operations/standard-physical-security-of-it-infrastructure.md), for IT areas; other areas: none |
| 164.310(d)(1) and (d)(2)(iii) | Govern the receipt, removal, and movement of hardware and media with ePHI (standard); record the movements and the person responsible (Addressable) | [Media Handling and Transport Procedure](../../operations/procedure-media-handling-and-transport.md), section 4.2; [Physical Security of IT Infrastructure Standard](../../operations/standard-physical-security-of-it-infrastructure.md), section 8 |
| 164.310(d)(2)(ii) | Remove ePHI from media before re-use (Required) | [Media Handling and Transport Procedure](../../operations/procedure-media-handling-and-transport.md), section 7.1 |
| 164.310(d)(2)(iv) | Make a retrievable, exact copy of ePHI, when needed, before equipment is moved (Addressable) | [Backup and Recovery Procedure](../../resilience/procedure-backup-and-recovery.md), for backups; the copy before a move: none |
| 164.312(a)(2)(ii) | Have a procedure to obtain necessary ePHI in an emergency (Required) | [Access Control Procedure](../../security/procedure-access-control.md), sections 1.4 and 6.3 |
| 164.312(a)(2)(iii) | End a session after a set time of inactivity (Addressable) | [Authentication and Password Management Standard](../../security/standard-authentication-and-password-management.md); [Endpoint Hardening Standard](../../security/standard-endpoint-hardening.md), section 3 |
| 164.312(c)(1) and (2) | Protect ePHI from improper alteration or destruction (standard); confirm by electronic means that it was not altered or destroyed (Addressable) | [Encryption and Key Management Policy](../../security/policy-encryption-and-key-management.md), section 6, for the algorithms; [Backup and Recovery Procedure](../../resilience/procedure-backup-and-recovery.md), section 3, for backups; other checks: none |
| 164.312(d) | Verify that a person or entity seeking access to ePHI is the one claimed (standard) | [Authentication and Password Management Standard](../../security/standard-authentication-and-password-management.md) |
| 164.312(e)(2)(i) | Make sure that transmitted ePHI is not improperly modified without detection (Addressable) | [Network Communications Security Policy](../../security/policy-network-communications-security.md), section 8 |
| 164.314(a)(2)(i) | The business associate contract has the associate comply with the Security Rule, bind its subcontractors by contract, and report every security incident of which it becomes aware, including breaches (Required) | [HIPAA Operational Compliance Procedure](procedure-hipaa-operational-compliance.md), section 8 |
| 164.314(b) | The plan documents of a group health plan have the plan sponsor safeguard ePHI, support the required separation with security measures, bind its agents, and report security incidents; the section names the exceptions (Required) | None |
| 164.316(a) and (b)(1) | Have policies and procedures for the Security Rule, and keep them and each required record in writing, which may be electronic (standard) | [Information Security Policy](../../security/policy-information-security.md) |
| 164.316(b)(2) | Retain this documentation for six years, make it available to the persons who carry out the procedures, and review and update it (Required) | [HIPAA Operational Compliance Procedure](procedure-hipaa-operational-compliance.md), section 6 |

The currently-in-force Security Rule is the 2003 rule as amended by HITECH (2009) and the Omnibus Rule (2013). A Notice of Proposed Rulemaking to strengthen the Security Rule (HHS OCR) was published in the Federal Register on 6 January 2025. The evidence on its status goes up to 19 November 2026; on that day it was still proposed and not finalized. If finalized it would materially change the safeguard obligations (proposed mandatory encryption and multi-factor authentication among them). The proposal is described in the [healthcare sector annex](annex-healthcare-sector-requirements.md); adopters track its status and do not implement to a proposed rule as though it were in force.

### Privacy Rule (45 CFR 164 Subpart E)

The Privacy Rule governs the use and disclosure of PHI in all forms. Its operational core, treated here and framed for privacy law in the [US privacy jurisdiction annex](../../privacy/jurisdictions/annex-privacy-united-states.md), comprises: the permitted uses and disclosures and the minimum-necessary standard (164.502, 164.514); the treatment, payment, and health-care-operations uses (164.506); authorizations for other uses (164.508); the Notice of Privacy Practices (164.520); the individual rights of access, amendment, and an accounting of disclosures (164.524, 164.526, 164.528), and the rights to request a restriction of uses and disclosures and to request confidential communications (164.522); and the administrative requirements including the six-year retention of privacy documentation (164.530). The response clocks and content requirements for these rights are executed in the [HIPAA Operational Compliance Procedure](procedure-hipaa-operational-compliance.md).

The final rule of 19 November 2026 (91 FR 74848) amends the Privacy Rule. It takes effect on 19 January 2027, and compliance is mandatory from 19 July 2027. An organization may comply early. The main changes are:

| Subject | Until the change | Amended rule |
| --- | --- | --- |
| Access requests (164.524) | Act within 30 days, with one extension of no more than 30 days | Act as soon as practicable and within 15 calendar days, with one extension of no more than 30 calendar days |
| Copy sent to a person the individual designates (164.524(d)) | A signed written request; a 2020 court decision limits the right to an electronic copy of PHI in an electronic health record | A clear, conspicuous, and specific request; the rule itself states the same limit |
| Fees for access (164.524(c)(4)) | A reasonable, cost-based fee for copies; inspection is free | The same principle with fewer permitted costs, and no fee for internet-based access; inspection stays free |
| Fee schedule (164.525) | No duty | A covered entity that charges fees for copies posts a fee schedule and makes it available |
| Requests and identity checks (164.524(b)(1), 164.514(h)(2)(v)) | A written request may be required; identity is verified | The same, but without measures that impede access when a less burdensome one is practicable |
| Notice of Privacy Practices (164.520) | Present header and content; inmates are excepted | New header, rights statements, and contact details; the exception for inmates is removed |
| Acknowledgment of the notice (164.520(c)(2)(ii)) | A provider with a direct treatment relationship makes a good faith effort to obtain it, until 18 January 2027 | No duty from 19 January 2027; the duty to provide the notice remains |
| Existing business associate agreements (164.532(e)) | Present contract requirements | Agreements that meet the conditions count as compliant until 18 January 2028 at the latest |

The rule also states or widens some permissions. They cover disclosure to social services agencies and similar organizations for the care coordination and case management of one individual (164.506(c)(6)), Uniformed Services personnel (164.512(k)(1)), and telecommunications relay services (164.512(m) and the business associate definition in 160.103). The minimum-necessary standard (164.502(b)) is not changed.

### Breach Notification Rule (45 CFR 164 Subpart D)

A breach is an acquisition, access, use, or disclosure of PHI not permitted under the Privacy Rule that compromises the security or privacy of the PHI. An event that the Privacy Rule does not permit is presumed to be a breach unless one of the three exclusions in the definition applies, or a risk assessment of at least four factors shows a low probability that the PHI was compromised (164.402). The notification obligation covers only **unsecured** PHI. PHI is unsecured if it has not been made unusable, unreadable, or indecipherable to unauthorized persons through a technology or methodology the Secretary has specified; securing PHI to that standard removes the notification obligation (the encryption safe harbour). A breach is treated as discovered on the first day it is known, or by reasonable diligence would have been known, to the organization, including any workforce member or agent other than the person who committed it (164.404(a)(2), 164.410(a)(2)).

| Notification | Recipient | Timing |
| --- | --- | --- |
| Individual notice (164.404) | Each affected individual | Without unreasonable delay and in no case later than 60 calendar days after discovery, subject to the law-enforcement delay below |
| Media notice (164.406) | Prominent media serving the State or jurisdiction, for a breach involving more than 500 residents of that State or jurisdiction | Without unreasonable delay and in no case later than 60 calendar days after discovery, subject to the law-enforcement delay below |
| Secretary notice (164.408) | HHS, via the HHS website | For 500 or more individuals, contemporaneously with the individual notice (164.408(b)); for fewer than 500, logged and reported not later than 60 days after the end of each calendar year, for breaches discovered during the preceding calendar year (164.408(c)); both subject to the law-enforcement delay below |
| Business associate notice (164.410) | The covered entity | Without unreasonable delay and in no case later than 60 calendar days after discovery, subject to the law-enforcement delay below |

A law enforcement official's statement that a notification, notice, or posting would impede a criminal investigation or cause damage to national security delays every timing in the table (164.412). A written statement that specifies the time for which a delay is required delays it for the period the official specifies. An oral statement must be documented, including the identity of the official making it, and delays it temporarily and no longer than 30 days from the date of the oral statement, unless a written statement as described above is submitted during that time. The organization carries the burden of proof to show that the required notifications were made, or that the use or disclosure did not constitute a breach (164.414). The step-by-step application of the four-factor determination test that decides whether notification is required is in the [HIPAA Operational Compliance Procedure](procedure-hipaa-operational-compliance.md).

---

## Library coverage and gaps

The library provides the control baselines that implement most HIPAA safeguards. Adopting organizations implement and evidence the controls; the library is not a substitute for the organization's own risk analysis, policies, and documentation, which HIPAA requires the organization to produce and retain. NIST SP 800-66r2 (Implementing the HIPAA Security Rule, February 2024) is the implementation bridge: its Section 5.1 maps to the 164.308 administrative safeguards, Section 5.2 to the 164.310 physical safeguards, and Section 5.3 to the 164.312 technical safeguards.

| HIPAA obligation | Library coverage |
| --- | --- |
| Administrative safeguards (164.308), including the Security Management Process risk analysis | [`security/policy-information-security.md`](../../security/policy-information-security.md), [`risk/procedure-risk-assessment-methodology.md`](../../risk/procedure-risk-assessment-methodology.md), [`security/procedure-access-control.md`](../../security/procedure-access-control.md), [`security/standard-security-awareness-and-training.md`](../../security/standard-security-awareness-and-training.md) |
| Physical safeguards (164.310) | [`operations/standard-physical-security-of-it-infrastructure.md`](../../operations/standard-physical-security-of-it-infrastructure.md), [`operations/procedure-media-handling-and-transport.md`](../../operations/procedure-media-handling-and-transport.md) |
| Technical safeguards (164.312) | [`security/policy-identity-and-access-management.md`](../../security/policy-identity-and-access-management.md), [`security/standard-authentication-and-password-management.md`](../../security/standard-authentication-and-password-management.md), [`security/standard-logging-and-monitoring.md`](../../security/standard-logging-and-monitoring.md), [`security/policy-encryption-and-key-management.md`](../../security/policy-encryption-and-key-management.md) |
| Breach Notification Rule (164 Subpart D) | [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md), [`operations/procedure-security-monitoring-and-alert-management.md`](../../operations/procedure-security-monitoring-and-alert-management.md), and the four-factor determination in [`compliance/healthcare/procedure-hipaa-operational-compliance.md`](procedure-hipaa-operational-compliance.md) |
| Privacy Rule (164 Subpart E) | [`privacy/jurisdictions/annex-privacy-united-states.md`](../../privacy/jurisdictions/annex-privacy-united-states.md), [`privacy/policy-privacy-and-data-governance.md`](../../privacy/policy-privacy-and-data-governance.md), and the individual-rights clocks in [`compliance/healthcare/procedure-hipaa-operational-compliance.md`](procedure-hipaa-operational-compliance.md) |

Obligations the adopter meets outside the library:

1. **The organization's HIPAA risk analysis and risk management** (164.308(a)(1)). The library's risk-assessment methodology is the input; the HIPAA-specific analysis, and its documentation, are the organization's own artefact.
2. **The business associate agreement** (164.314(a), 164.504(e)). A per-relationship contract; the library does not ship a BAA template.
3. **The HHS OCR breach-portal submission** (164.408). An external process on the HHS website.
4. **The Notice of Privacy Practices** (164.520). A published, organization-specific notice. A version that meets the amended rule is in effect no later than 19 July 2027.
5. **Six-year documentation retention** (164.316(b), 164.530(j)). The library's records-retention standard is the mechanism; the HIPAA-specific retention schedule is applied on top.
6. **The fee schedule** (164.525). No later than 19 July 2027, for a covered entity that charges fees for copies of PHI.
7. **The Security Rule duties without a library page** (164.310, 164.312, 164.314). The table in the Security Rule section marks them "none".

---

## Enforcement and penalties

HHS OCR enforces HIPAA. Civil money penalties are set on a four-tier culpability structure (45 CFR 160.404):

| Tier | Culpability |
| --- | --- |
| 1 | The organization did not know, and by exercising reasonable diligence would not have known, of the violation |
| 2 | The violation was due to reasonable cause and not to willful neglect |
| 3 | The violation was due to willful neglect but was corrected within the 30-day period beginning when the organization knew or should have known of it |
| 4 | The violation was due to willful neglect and was not corrected within that 30-day period |

Under 45 CFR 102.3, regulatory calendar-year caps for identical violations are the same across all four tiers; the 2019 enforcement-discretion annual caps rise by tier. See the [US privacy annex HIPAA section](../../privacy/jurisdictions/annex-privacy-united-states.md#hipaa) for amounts and the distinction between base and adjusted values. In determining an amount, the Secretary weighs the factors at 160.408 (the nature and extent of the violation and of the resulting harm, the organization's compliance history, its financial condition, and other matters justice may require). An affirmative defense is available where the violation was not due to willful neglect and was corrected within the 30-day period, or within an additional period that the Secretary determines to be appropriate (160.410(c)).

---

## Operating expectations

1. The organization completes and maintains a current HIPAA risk analysis (164.308(a)(1)) and drives its safeguard implementation from it; the library's risk-assessment methodology is the input, not a substitute.
2. Each safeguard implementation traces to a library document and to any organization-specific extension, using the NIST SP 800-66r2 crosswalk as the bridge from the Security Rule standard to the control.
3. Business associate agreements are executed before PHI is shared, and flow-down agreements are obtained from subcontractors (164.308(b), 164.314(a)).
4. The incident-response process recognizes the HIPAA breach-determination test and the 60-day and 500-individual notification thresholds, and the 164.412 law-enforcement delay, layered on the library's incident lifecycle.
5. HIPAA documentation is retained for six years from creation or last-effective date, whichever is later (164.316(b), 164.530(j)).
6. The organization tracks the status of the proposed Security Rule revision and does not implement to it as though it were in force until it is finalized.
7. The organization changes over to the amended Privacy Rule (91 FR 74848) no later than 19 July 2027, as the [HIPAA Operational Compliance Procedure](procedure-hipaa-operational-compliance.md) sets out.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| HIPAA Security Rule | 45 CFR 164 Subpart C | Safeguard obligations for ePHI |
| HIPAA Privacy Rule | 45 CFR 164 Subpart E | Use-and-disclosure and individual-rights obligations |
| HIPAA Breach Notification Rule | 45 CFR 164 Subpart D | Breach determination and notification |
| HIPAA Enforcement / Civil Money Penalties | 45 CFR 160 Subparts C and D | Investigation and penalty structure |
| HIPAA Administrative Simplification identifiers | 45 CFR 162 | Transactions, code sets, and the National Provider Identifier |
| HITECH Act | 42 U.S.C. 17921 et seq. | Strengthens HIPAA; breach notification; enhanced penalties |
| NIST SP 800-66r2 | Implementing the HIPAA Security Rule (February 2024) | Security Rule implementation crosswalk |
| NIST SP 800-53 Rev. 5 | Security and Privacy Controls | Underlying control catalogue the library baselines align with |

---

## Limitations

This annex is a CC BY-SA 4.0 navigation aid. HIPAA compliance requires the organization's own risk analysis, policies, business associate agreements, Notice of Privacy Practices, and retained documentation, none of which this library produces on the organization's behalf. The annex states obligations by section identifier and does not reproduce the regulatory text; adopting organizations consult 45 CFR Parts 160, 162, and 164, the HHS OCR guidance, the inflation-adjusted penalty figures at 45 CFR part 102, and the status of the proposed Security Rule revision before relying on any obligation stated here. This annex is not legal advice.

---

**End of Document**
