# Incident Escalation Matrix

**Document Title:** Incident Escalation Matrix\
**Document Type:** SOP\
**Version:** 2.3.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md), [`resilience/procedure-security-incident-reporting-and-escalation.md`](../resilience/procedure-security-incident-reporting-and-escalation.md), [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md), [`resilience/plan-business-continuity-and-crisis-management.md`](../resilience/plan-business-continuity-and-crisis-management.md), [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md), [`operations/procedure-security-monitoring-and-alert-management.md`](../operations/procedure-security-monitoring-and-alert-management.md), [`operations/framework-it-service-management.md`](../operations/framework-it-service-management.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual or following significant organizational or contact change\
**Repository Path:** [`security/sop-incident-escalation-matrix.md`](sop-incident-escalation-matrix.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This SOP defines the incident escalation matrix for security incidents. It specifies severity levels, notification paths, timelines, and responsible parties to ensure that every incident is escalated to the right people at the right time. It is a companion document to the Security Incident Response Procedure and the Security Incident Reporting and Escalation Procedure. Those documents govern the full IR lifecycle; this SOP provides a quick-reference escalation guide for the SOC and IR team. Where this SOP and the Security Incident Response Procedure ([`security/procedure-security-incident-response.md`](procedure-security-incident-response.md)) differ on the severity of an incident, the procedure governs.

---

## Incident severity levels

| Level | Severity | Definition |
| --- | --- | --- |
| **P1** | Critical | Active or confirmed breach; ransomware deployment, whether executing, staged or dormant; data exfiltration, whether active or completed; confirmed or suspected privileged account compromise; complete service outage caused or suspected to be caused by a security incident; or threat actor present in production environment or active anywhere else in the environment. Each listed trigger is P1 whatever its scope. Each additional P1 indicator listed in section 7.2 (P1 escalation decision) of the [Security Monitoring and Alert Management Procedure](../operations/procedure-security-monitoring-and-alert-management.md) is also a P1 trigger, however the case came in. In the outage trigger, "security incident" has the meaning given in this section. Otherwise, a complete service outage is an IT operations P1 handled under the [IT Service Management Framework](../operations/framework-it-service-management.md), sections "Service levels" and "1. Incident management" (under "Framework principles"), not the security incident-response procedure. |
| **P2** | High | Suspected breach; significant security event with potential for serious impact; confirmed security incident with limited blast radius, potential data exposure, or multi-system compromise, other than a P1 trigger; malware detected but not yet confirmed active, or active malware needing containment, other than ransomware deployment or an additional P1 indicator named in the P1 row (P1); phishing with credential capture (P1 where the captured credential is privileged); or significant control failure. Significant operational risk. |
| **P3** | Medium | Anomalous activity requiring or under investigation, or an anomaly requiring containment that meets no P1 or P2 criterion (a suspected breach is P2); or policy violation (a minor procedural violation with no data or system impact and no potential security significance is P4). |
| **P4** | Low | Informational alert or informational security event with no confirmed harm; failed security scan; false positive confirmed after investigation; or minor procedural violation with no data or system impact and no potential security significance. |

Where a case meets the criteria of more than one level, the more severe level applies.

**Meaning of "security incident".** In the P1 trigger "complete service outage caused or suspected to be caused by a security incident", "security incident" has the meaning of "information security incident" in ISO/IEC 27035-1:2023, clause 3.1.5: one or more related and identified information security events that can harm the organization's assets or compromise its operations. An information security event is an occurrence indicating a possible breach of information security or failure of controls (clause 3.1.4). A security incident can be deliberate, accidental (for example, caused by inadvertent human error) or environmental (for example, caused by fire or flood), and can include the unavailability of information (clause 4.1). Malicious activity is not required.

**Assessing whether an outage is security-related.** When the SOC learns of a complete service outage, it assesses whether a security incident caused or is suspected to have caused it. The test is whether the evidence indicates a possible breach of information security or a failure of information security controls, whatever the cause. An absence of signs of malicious activity is not, on its own, enough to rule out a security incident. The SOC reassesses as new information becomes available; if a security incident is later identified or suspected as the cause, the outage becomes a security P1 under this SOP.

---

## Escalation matrix

| Severity | Initial Detection | First Escalation (within) | Second Escalation (within) | Executive Notification |
| --- | --- | --- | --- | --- |
| **P1, Critical** | SOC / any staff | SOC Manager, immediate | Incident Commander, CISO, and CIO: immediate (per section 3.1 of the incident response procedure, for all P1 incidents). The CISO engages the external IR partner | CEO and ELT: within 1 hour |
| **P2, High** | SOC | SOC Manager, within 30 minutes | CISO: within 1 hour; for a personal data breach, immediately | CIO: within 2 hours; for a confirmed personal data breach, immediately; CEO if significant |
| **P3, Medium** | SOC | SOC lead, within 4 hours; where the organization is a network operator under the China Cybersecurity Law and the incident endangers network security, also the CISO at once, whether this shows at the first classification or later ([`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) section 6.2 step 1) | CISO: within 24 hours if not resolved | CIO: if unresolved after 24 hours |
| **P4, Low** | SOC | SOC lead, within 24 hours; where the organization is a network operator under the China Cybersecurity Law and the incident endangers network security, also the CISO at once, whether this shows at the first classification or later ([`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) section 6.2 step 1) | None required unless escalation triggered | None unless pattern identified |

---

## Notification method

| Recipient | Primary Contact Method | Backup Method |
| --- | --- | --- |
| SOC Manager | Collaboration platform / phone | Email |
| CISO | Phone / collaboration platform | Email + SMS |
| CIO | Phone | Email + SMS |
| CEO | Phone | Email + personal mobile |
| Legal Counsel | Email / phone; for a report with a legal limit in hours, phone to the lawyer on call, day and night | Collaboration platform |
| Data Protection Officer (DPO) | Email / collaboration platform; phone for a supplier's breach notice outside business hours | Phone |
| External IR Partner | Hotline | Partner portal |

Actual contact details (names, numbers, emails) are maintained in the confidential IR Contact Register held by the CISO. This SOP references roles only.

---

## Special escalation triggers

| Trigger | Additional Notifications Required |
| --- | --- |
| Incident that involves or may involve personal data held or processed by the organization, its processors, or its sub-processors, whatever its severity | Data Protection Officer (DPO), referred without delay for breach assessment, per the Security Incident Response Procedure ([`security/procedure-security-incident-response.md`](procedure-security-incident-response.md)) section 4.2 step 6. A supplier's notice of a personal data breach goes to the DPO at once, with the time when the organization, not the SOC, first received it (step 1 there). The times of the severity run from the first SOC awareness, for a notice from the moment the SOC receives it (section 4.3 there), not from the end of an assessment |
| Confirmed or suspected personal data breach | Data Protection Officer (DPO) and CISO, both immediately, whatever the severity (section 4.10 of [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md)); CIO, immediately for a P1 and a confirmed P2 (section 2.1 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md)); Legal Counsel; initiate regulatory notification assessment |
| Incident that may have to be reported under a rule outside privacy law that applies or may apply to the organization, whatever its severity. Examples: an incident that may be significant under Article 23(3) of the NIS 2 Directive (Directive (EU) 2022/2555); an incident that may be a major ICT-related incident under Article 19 of DORA (Regulation (EU) 2022/2554); an incident that may be graded 较大 (relatively major) or above under the National Cybersecurity Incident Reporting Measures of China (国家网络安全事件报告管理办法, Art. 4); an incident that a sector rule may require the organization to report | CISO and Legal Counsel, both notified at once, also for a P3 or P4. Legal Counsel starts the assessment of reporting duties at once; under the China Cybersecurity Law, the CISO makes it for an incident without personal data and the DPO for one with personal data ([`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) section 6.2, step 1). Time limits can run from the moment the organization becomes aware, so the assessment does not wait for containment. Where the limit is in hours, under any law, call the lawyer on call and, if the CISO does not answer, also the CISO's deputy named in advance, at once, day and night; the report goes out before the limit ends even without an answer (section 6.2, steps 1 and 2 of that procedure). **In China, the limit for an incident graded 较大 or above is hours:** 1 hour where critical information infrastructure is involved, 2 hours for a department of the central Party and State organs or a unit directly under it, and 4 hours for any other network operator, counted from discovering or learning of the incident (note 6 in section 6.1 of that procedure). Legal Counsel owns the notification unless the applicable domain procedure assigns it elsewhere ([`compliance/policy-legal-and-regulatory-compliance.md`](../compliance/policy-legal-and-regulatory-compliance.md) section 8.1). For the criteria and time limits, see the [NIS 2 annex](../compliance/annex-nis-2-implementation.md), the [DORA annex](../compliance/financial-services/annex-dora-implementation.md) and the sector annexes in [`compliance/`](../compliance/); for an OT incident, see also [`operations/ot/procedure-ot-incident-response.md`](../operations/ot/procedure-ot-incident-response.md) section 11.2 |
| Ransomware deployment | CEO, CFO, Board notification pathway; the CISO engages the external IR partner immediately |
| Threat actor present in production environment or active anywhere else in the environment | The CISO engages the external IR partner. The SOC lead on duty decides at once on cutting affected systems off: see "Cutting affected systems off the network" below this table |
| Customer or partner impacted, also a partner in the supply chain: its system, its data, or a service it depends on | Legal Counsel for contract obligations review; customer or partner notification assessment. The CIO approves messages to affected customers and partners, other than notices that a law requires ([`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) section 2.1) |
| More than one response stream involved (for example security and privacy, a supplier, or AI), or a condition in section "Activation criteria" of the [Business Continuity and Crisis Management Plan](../resilience/plan-business-continuity-and-crisis-management.md) met | The [Cross-Domain Incident Coordination Procedure](../resilience/procedure-cross-domain-incident-coordination.md) applies. For a P1, the Incident Coordinator and the Executive Sponsor are notified within 15 minutes of declaration, and the Joint Command convenes within 1 hour of declaration (its section "Joint command structure") |
| Sector-programme data involved, or a security incident or suspicious activity that may affect operations or a supply chain that the programme covers (where the organization participates in a covered programme) | Sector-conditional role per the relevant sector annex (for example, a BASC Regional Compliance Officer for trade or customs data), notified in the time that the annex states; see [`compliance/`](../compliance/). For a BASC trade data breach, that officer is notified immediately ([`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) section 5.2). Where no sector annex defines the role, the time or the escalation path, those that the Chief Compliance Officer defines and records in the Compliance Obligations Register apply ([`compliance/policy-legal-and-regulatory-compliance.md`](../compliance/policy-legal-and-regulatory-compliance.md) section 8.2). The sector-conditional role coordinates the notices that the programme requires, and Legal Counsel advises ([`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) section 2.1). For BASC, these include timely notice to the competent authorities and the interested parties involved (BASC International Security Standard 6.0.2, clause 2.4, or 6.0.3, clause 2.2). For a CTPAT member, they include, as applicable, reports to its Supply Chain Security Specialist, the closest port of entry, any pertinent law enforcement agencies, and business partners that may be part of the affected supply chain. Notice to U.S. Customs and Border Protection (CBP) is given as soon as feasible and before any conveyance or instrument of international traffic crosses the border (CTPAT Minimum Security Criteria for U.S. Customs Brokers, March 2020, criterion 7.23; other entity types confirm their criteria with CBP) |
| Media or external parties involved | Communications Director and CEO manage all external statements. The CEO approves every public statement, after advice from Legal Counsel. This does not hold back a notice that a law requires: it follows section 6.2 of [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) and does not wait for the CEO (section 6.4 there) |

**Cutting affected systems off the network:**

- **Who decides:** in an attack, the SOC lead on duty, at once, under [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) section 2.2. The Incident Commander, the CISO, and the CIO are told at the same time, at any severity; the cut does not wait for them. The same section covers disabling a stolen administrator or service account, and says when a security tool may cut a device off by itself and who ends such a cut. Once a week, the SOC lead looks through all laptops and PCs that are still cut off by a tool. Once a month, the CISO looks at all cuts by tools together. Any other isolation needs the direction of the role that holds this authority under that section.
- **Safety and care:** Case B in that section binds every role that decides. For a system that is part of safety or care, or that may be, the milder cut around it comes first, at once. The system itself is cut off only when a compensating control keeps people from harm and the place has said yes.
- **Evidence:** it is captured before any containment action that could alter system state, as section 5.1 of that procedure requires. Cutting a system off under section 2.2 does not wait for capture.
- **OT incident:** [`operations/ot/procedure-ot-incident-response.md`](../operations/ot/procedure-ot-incident-response.md) also governs: safety first (section 3.1), the joint containment decision (section 7.1), the Process Safety Engineer's approval for safety-instrumented systems (section 7.2), evidence during containment (section 7.4), and the plant list (section 7.5).

---

## Out-of-hours escalation

For P1 incidents occurring outside business hours, the SOC must attempt phone contact with the CISO/CIO immediately. If unreachable within 15 minutes, escalate to the CEO. These calls do not hold up cutting a system off: section 2.2 of [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md) lets the SOC lead on duty do that at once, and says when people's safety or care comes first.

On-call responsibility rotates as documented in the IR Contact Register. The P2 notification clocks in the escalation matrix must continue outside business hours: SOC Manager within 30 minutes, CISO within 1 hour, and CIO within 2 hours, or immediately where the matrix says so for a personal data breach. Only non-urgent follow-up investigation and remediation may wait until business hours when containment is confirmed, provided monitoring continues and applicable response and reporting deadlines are met; if containment is not confirmed, the team works on through the night until the attack is stopped. The incident keeps its level, which rises only if the case meets a P1 criterion (section 3.1 of the [Security Incident Response Procedure](procedure-security-incident-response.md)).

---

## Escalation review

Any incident where escalation did not occur within the required timeline must be reviewed in the post-incident review. Escalation failures are documented in the CAPA Register and contribute to SOC performance metrics. The exercises that section "Joint exercises" of the [Cross-Domain Incident Coordination Procedure](../resilience/procedure-cross-domain-incident-coordination.md) requires at least once a year test these escalation paths too.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 27035-1:2023 | Information security incident management, Part 1: Principles and process | Incident classification and escalation |
| NIST SP 800-61r3 | Incident Response Recommendations and Considerations for Cybersecurity Risk Management (CSF 2.0 Community Profile) | Escalation and notification guidance |
| COBIT 2019 | DSS02: Managed Service Requests and Incidents | Incident management governance |
| CSA CCM v4.1 | SEF-07: Incident Management and Response; SEF-03: Incident Response Plans; SEF-08: Security Breach Notification | Cloud incident escalation |

---

**End of Document**
