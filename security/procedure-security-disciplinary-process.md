# Security Disciplinary Process Procedure

**Document Title:** Security Disciplinary Process Procedure\
**Document Type:** Procedure\
**Version:** 1.0.9\
**Date:** 2027-01-01\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md), [`security/standard-personnel-security-screening.md`](standard-personnel-security-screening.md), [`security/procedure-onboarding-and-offboarding.md`](procedure-onboarding-and-offboarding.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../compliance/policy-legal-and-regulatory-compliance.md), [`governance/procedure-whistleblower-and-incident-reporting.md`](../governance/procedure-whistleblower-and-incident-reporting.md), [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md), [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md), [`security/framework-insider-risk-programme.md`](framework-insider-risk-programme.md), [`security/policy-acceptable-use.md`](policy-acceptable-use.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material HR, legal, or regulatory change\
**Repository Path:** [`security/procedure-security-disciplinary-process.md`](procedure-security-disciplinary-process.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure defines the process for investigating and responding to security policy violations, including graduated disciplinary actions proportionate to severity. It ensures that security breaches, misuse of assets, and non-compliance events are handled consistently, fairly, and in accordance with employment law and regulatory obligations.

---

## Scope

Applies to all employees, contractors, temporary workers, and third parties who access organizational systems or data and who are subject to the organization's security policies. Covers violations of any security policy, standard, or procedure within the GRC library. It also covers retaliation against a whistleblower, which section 2 of the [Whistleblower and Incident Reporting Procedure](../governance/procedure-whistleblower-and-incident-reporting.md#2-whistleblower-protections) makes a disciplinary offence.

Staff and third-party workers learn of this process from section 8 of the [Acceptable Use Policy](policy-acceptable-use.md). They acknowledge that policy before they get access (items 4.2.4 and 9.6 of the [IT Onboarding and Offboarding Procedure](procedure-onboarding-and-offboarding.md)) and then once a year (section 9 of the policy).

---

## Roles and responsibilities

| Role | Responsibility |
| --- | --- |
| **CISO** | Initiates security investigations; determines severity classification; advises HR on security context. |
| **HR / People Operations** | Owns the disciplinary process; ensures that procedural fairness and legal compliance are maintained. |
| **Legal Counsel** | Advises on employment law and regulatory obligations; decides on a referral to law enforcement that no law requires (section 5.1). |
| **Manager / People Leader** | Participates in disciplinary meetings; implements agreed outcomes. |
| **Contract Owner** | For contractors and third-party workers, holds the non-disclosure, policy-acknowledgement and exit-reminder responsibilities in items 4.2.4, 7.1.3 and 8.4.3 of the [IT Onboarding and Offboarding Procedure](procedure-onboarding-and-offboarding.md) (item 9.6 there); is heard before HR ends their contract or engagement (section 4.4). |
| **Internal Audit** | Reviews disciplinary process adherence and documents systemic issues. |

---

## 1. Violation categories

Security violations are classified by severity:

| Severity | Examples | Typical Outcome |
| --- | --- | --- |
| **Low** | Unintentional policy breach with no data exposure; failure to complete required training; minor acceptable-use violation | Informal warning; mandatory training |
| **Medium** | Intentional policy bypass; sharing credentials; accessing data outside role; failure to report a suspected incident | Formal written warning; additional training; access restriction |
| **High** | Deliberate data exfiltration; installing unauthorized software that creates material risk; repeated medium violations; failure to report a known breach; retaliation by which a whistleblower neither lost their job nor was threatened | Final written warning; suspension; access revocation |
| **Critical** | Insider threat; sabotage; fraud; criminal conduct; wilful exposure of sensitive data; retaliation by which a whistleblower lost their job or was threatened | Summary dismissal (section 4.3); possible referral to law enforcement (section 5.1 says who decides) |

---

## 2. Incident detection and referral

2.1 Security violations may be detected via: SIEM alerts, DLP triggers, access control anomalies, manager or colleague reports, self-disclosure, or audit findings.

2.2 The detecting party refers the matter to the CISO and HR immediately. If the case comes from a whistleblower's report, the person who handles that report, not the reporter, tells the CISO, HR, and the SOC at once. They pass on only the facts, and never to a person whom the report names. Without the reporter's explicit consent, they pass on nothing that could show who made the report (sections 1.1 and 2 of the [Whistleblower and Incident Reporting Procedure](../governance/procedure-whistleblower-and-incident-reporting.md#2-whistleblower-protections)).

**Telling an authority never waits for this procedure.** If personal data may be affected, or a law may ask for a report for another reason:

- **Report it at once.** Whoever finds the case also reports it at once to the Security Operations Centre (SOC), as section 2.1 of the [Security Incident Response Procedure](procedure-security-incident-response.md) asks. A whistleblower does not have to do this: the person who handles the whistleblower's report does it (section 2.2). For personal data, the CISO and the Data Protection Officer start the breach response at once (section 2.2 of the [Data Protection and Privacy Breach Response Procedure](../privacy/procedure-data-protection-and-privacy-breach-response.md)).
- **Act as if the legal time is already running.** Under many laws, it starts when the organization becomes aware. It never waits for the end of the assessment, the investigation, or the hearing below. For example, a notice that GDPR Article 33(1) requires is due without undue delay and, where feasible, within 72 hours of becoming aware of the breach.
- **Others decide.** For a personal data breach, section 2.3 of that breach procedure says who decides on the notice and who sends it. Every other report to an authority, also one to the police that a law requires, is the task of Legal Counsel, unless the procedure for that field names someone else (sections 2.1 and 6 of the Security Incident Response Procedure).

2.3 The CISO performs an initial assessment within 2 business days to determine:
- Whether a violation occurred.
- Preliminary severity classification.
- Whether immediate access suspension is required to protect systems or evidence.
- Before any measure, whether the act was a report or public disclosure that section 2 of the [Whistleblower and Incident Reporting Procedure](../governance/procedure-whistleblower-and-incident-reporting.md#2-whistleblower-protections) protects (Directive (EU) 2019/1937, Articles 15(1) and 21(2)). While that protection lasts, no measure is taken for the report or disclosure itself, and no access is suspended because of it (section 2.4). The same holds for the way the person got the information, unless that was a criminal offence in its own right (Article 21(3)). Anyone whom the report names takes no part in any step of this procedure, and the person who acts under section 1.1 of that procedure does their tasks or gives them to an impartial person. Section 2 there also says who can end the protection and how the identity of the reporter stays confidential.

2.4 Immediate access suspension does not constitute a disciplinary action and must be communicated as a precautionary measure.

---

## 3. Investigation

3.1 The CISO leads the security investigation. HR participates where the investigation may lead to disciplinary action.

3.2 Investigation activities may include:
- Log and audit trail review.
- Device or endpoint forensic review.
- Interviews with relevant parties.
- Review of access records.
- Review of data movement and DLP events.

Evidence is collected, stored, and recorded as the first three points of section 8.1 of the [Security Incident Response Procedure](procedure-security-incident-response.md) set out, so that it can be shown later that nobody changed it. Before a device is wiped, the hold and investigation safeguard in section 7.4 of the [IT Onboarding and Offboarding Procedure](procedure-onboarding-and-offboarding.md) applies.

The content of messages is read only with the approval that section 4, item 6, of the [Workforce Network Monitoring Policy](policy-workforce-network-monitoring.md) asks for. This also holds for an investigation under the [Insider Risk Programme Framework](framework-insider-risk-programme.md) (row "Reading messages" of its safeguards). In all other points, such an investigation follows the safeguards and exclusions of that framework instead of those of the policy. The content of legally privileged or protected messages is never read.

3.3 Investigation findings are documented in a confidential investigation report. Where possible, only the people who work on the case know whom it is about. The subject is not told who made a whistleblower's report. The people who work on the case are not told either (section 2.2).

3.4 The subject of investigation is informed of the investigation before it commences, unless doing so would compromise evidence integrity. In that case, they are informed as soon as practicable.

3.5 Investigation timelines. Both periods start when the CISO finishes the initial assessment of section 2.3:
- Initial findings: within 5 business days.
- Full investigation report: within 15 business days. HR may extend this period for complex cases, in writing and with a reason.

---

## 4. Disciplinary hearing

4.1 HR initiates the disciplinary process, in accordance with employment law, only when the investigation report documents a finding that a violation has occurred. A suspicion is not enough. The finding does not decide the outcome: the subject still answers it at the hearing. HR tells the CISO and Legal Counsel within 1 business day after the process starts, with the name of the person and the reason. Apart from the subject (section 4.2), HR tells nobody else unless they need it for their task.

4.2 The subject receives written notice of the allegation, supporting evidence, and the right to be accompanied by a colleague or representative.

4.3 A disciplinary hearing is held where the subject may respond to findings. This holds for a critical case too: summary dismissal means dismissal without a notice period, never without a hearing or without the appeal in section 6.

4.4 HR makes the disciplinary determination with security input from the CISO. A material insider-risk case first goes through the joint review in Pillar 3 of the [Insider Risk Programme Framework](framework-insider-risk-programme.md). Before HR ends the contract or engagement of a contractor or another third-party worker, it must hear the Contract Owner and Legal Counsel. The decision stays with HR.

4.5 HR gives the subject the decision in writing, with the reason and the way to appeal (section 6).

---

## 5. Disciplinary outcomes

5.1 Outcomes are proportionate to severity and circumstances. The circumstances include whether the act was deliberate, whether it was the first one, and whether the person had been properly trained:

| Outcome | Trigger |
| --- | --- |
| No action / coaching | Violation not established or was minor and unintentional |
| Informal warning | Low-severity first offence |
| Formal written warning | Medium-severity or repeated low-severity violations |
| Final written warning | High-severity first offence or repeated medium violations |
| Dismissal | Critical violation or repeated high-severity violations |
| Referral to law enforcement | Criminal conduct, if Legal Counsel decides so (see below) |

For criminal conduct, Legal Counsel, not HR, decides on a referral to law enforcement that no law requires, after hearing HR and the CISO. If there is no referral, Legal Counsel records the reason.

A notice that a law requires is not an outcome of this process: it follows section 2 from the moment of detection.

With a dismissal, HR starts section 8 of the [IT Onboarding and Offboarding Procedure](procedure-onboarding-and-offboarding.md), so that all access ends in time. For a contractor or another third-party worker, the end of the contract or engagement takes the place of dismissal, and section 9 of that procedure applies too.

5.2 All disciplinary outcomes are documented and retained by HR per the Data Retention Schedule.

---

## 6. Appeal

6.1 The subject has the right to appeal any formal disciplinary outcome within 5 business days after they receive the written decision.

6.2 Appeals are heard by a senior leader not involved in the original investigation.

6.3 The appeal decision is final and documented.

---

## 7. Post-action security controls

7.1 Following any formal disciplinary action, the CISO reviews whether additional access controls, monitoring, or remediation steps are required.

7.2 Systemic issues identified through disciplinary proceedings are documented in the CAPA Register (section 8 of the [Corrective and Preventive Action Procedure](../compliance/procedure-capa.md#8-capa-register)) and considered in the next security awareness programme review.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 27001:2022 | Annex A.6.4: Disciplinary Process | Security disciplinary requirements |
| ISO/IEC 27002:2022 | §6.4: Disciplinary Process; §5.28: Collection of evidence | Disciplinary process controls; evidence for disciplinary action |
| NIST SP 800-53 Rev. 5 | PS-8: Personnel Sanctions | Personnel security sanctions |
| COBIT 2019 | APO07.04, activity 8 | A disciplinary process that is in place and communicated |
| EU Whistleblowing Directive (Directive (EU) 2019/1937) | Article 15(1): Public disclosures; Article 16(1): Duty of confidentiality; Article 21(2) and (3): Protection against retaliation | No measure for a protected report or disclosure (section 2.3); identity of the reporter (sections 2.2 and 3.3) |
| GDPR (Regulation (EU) 2016/679) | Article 33(1): Notification to the supervisory authority | The time for the notice runs from awareness, not from the outcome of this process (section 2) |

---

**End of Document**
