# Security Incident Response Procedure

**Document Title:** Security Incident Response Procedure\
**Document Type:** Procedure\
**Version:** 2.4.1\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/policy-information-security.md`](policy-information-security.md), [`security/standard-logging-and-monitoring.md`](standard-logging-and-monitoring.md), [`security/standard-privileged-access-management.md`](standard-privileged-access-management.md), [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`operations/standard-production-security-requirements.md`](../operations/standard-production-security-requirements.md), [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md), [`governance/standard-emergency-authority.md`](../governance/standard-emergency-authority.md), [`security/standard-monitoring-integrity-and-coverage.md`](standard-monitoring-integrity-and-coverage.md), [`security/standard-soc-operating-model.md`](standard-soc-operating-model.md), [`security/sop-incident-escalation-matrix.md`](sop-incident-escalation-matrix.md), [`operations/framework-it-service-management.md`](../operations/framework-it-service-management.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material threat, framework, or regulatory change\
**Repository Path:** [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

> **Role-name convention:** This document uses **Data Protection Officer (DPO)** as the canonical privacy-lead role title. Adopters whose organization uses **Chief Privacy Officer (CPO)** for the same accountability set should substitute that title in their fork; adopters maintaining both DPO and CPO as distinct roles add a separate CPO entry to their copy of [`governance/register-role-authority.md`](../governance/register-role-authority.md). See the role authority register for the canonical role definition and adopter-customization guidance.

---

## 1. Purpose and scope

### 1.1 Purpose

This procedure defines the end-to-end lifecycle for managing information security incidents: from initial detection and triage through containment, eradication, recovery, regulatory notification, and post-incident review. It establishes mandatory roles, response timeframes, evidence-handling requirements, and escalation obligations that apply to all confirmed and suspected security incidents.

The procedure is aligned to the ISO/IEC 27035 series (Information security incident management) by part: ISO/IEC 27035-1:2023 (Part 1: Principles and process), ISO/IEC 27035-2:2023 (Part 2: Guidelines to plan and prepare for incident response) and ISO/IEC 27035-3:2020 (Part 3: Guidelines for ICT incident response operations). It is also aligned to NIST SP 800-61 Rev. 3 (Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile), COBIT 2019 DSS02, and the CSA CCM v4.1 Security Incident Management, E-Discovery, & Cloud Forensics (SEF) domain.

### 1.2 Scope

This procedure applies to:

- All employees, contractors, and third parties who detect, respond to, or are affected by a security incident.
- All systems, applications, endpoints, networks, cloud environments, identities, and data under organizational control. Sector-specific overlays (e.g., BASC-certified trade and customs systems, where the organization participates in that programme; PCI DSS-scope systems; OT/ICS) apply additional requirements documented in the relevant sector annex. For an OT/ICS incident, [`operations/ot/procedure-ot-incident-response.md`](../operations/ot/procedure-ot-incident-response.md) also applies: its joint containment decision (section 7.1, Containment decision framework) and its Process Safety Engineer approval for any containment action affecting SIS or shared SIS/BPCS infrastructure (section 7.2, Safety-instrumented system containment) govern containment of that incident.
- All incident types including but not limited to: unauthorized access, malware or ransomware, data exfiltration, privilege compromise, denial of service, supply chain compromise, privacy breaches, and AI system security events.

---

## 2. Governance

### 2.1 Roles and responsibilities

| Role | Responsibilities |
| --- | --- |
| **Incident Commander** | Assumes overall command and decision-making authority for P1 and P2 incidents. Approves containment actions, isolation decisions, and external communications other than regulatory notifications and other notices that a law requires, which route per section 6, and public statements, which the CEO approves (section 6.4). In an attack, the SOC lead on duty may cut a system off the network at once under section 2.2, without this direction. Otherwise, a system must not be isolated or reimaged without direction from the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2). The Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2) notifies Legal Counsel at once when an investigation under this procedure treats a device, its user, or its data as evidence, and again when it no longer does, so the designation is known to the hold check in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 2. |
| **Chief Information Security Officer (CISO)** | Accountable for the incident response programme. Notified immediately for all P1 incidents and for every confirmed or suspected personal data breach (section 4.10 of the [Privacy and Data Governance Policy](../privacy/policy-privacy-and-data-governance.md)), and within 1 hour for any other P2. For P1 and P2, is the interim technical authority, or relies on a pre-authorized duty delegate as that authority, until an Incident Commander is assigned (section 2.2). Where it relies on a duty delegate, delegates that authority in writing and makes sure the duty delegate is named in the IR Contact Register (section 2.2). Keeps the list that says in advance for each place whether Case A or Case B applies (section 2.2). Authorizes IR partner engagement. Coordinates with the DPO on regulatory notification, and submits a China Cybersecurity Law report, and the report on an incident in the provision of data abroad, where the incident involves no personal data (note 4 in section 6.1 and section 6.2). Where the organization is a manufacturer under the EU Cyber Resilience Act, sends the reports under its Article 14; a deputy named in advance does so when the CISO cannot, at night and on weekends too, and may also send a late report without the approval of Legal Counsel (sections 6.1 and 6.2). |
| **Chief Information Officer (CIO)** | Notified immediately for P1 incidents and for a confirmed P2 personal data breach. Provides executive oversight and approves communications to affected customers and partners, other than notices that a law requires, which route per section 6; the CEO approves public statements (section 6.4); the regulatory notifications that section 6.1 assigns (the personal data breach notifications, the China Cybersecurity Law report, and the EU Cyber Resilience Act reports) route through the DPO, or the CISO for an EU Cyber Resilience Act report and for a China Cybersecurity Law report or a report on data abroad (note 4 in section 6.1) on an incident that involves no personal data, with Legal Counsel content approval per the notification steps in this procedure. Any other regulatory notification is Legal Counsel's unless the applicable domain procedure assigns it elsewhere ([`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md), section "Joint command structure", Legal Lead row). |
| **Security Operations Centre (SOC)** | Operates SIEM and endpoint monitoring. Performs initial triage, severity classification, and evidence preservation. Executes containment and eradication steps under direction from the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2); in an attack, carries out at once what the SOC lead on duty decides under section 2.2. Maintains timestamped logs of all IR actions. Tells the CISO and the deputy named in advance at once, at night and on weekends too, of an actively exploited vulnerability in the organization's own product (section 6.2). |
| **SOC lead** | The SOC Manager, or a duty deputy the SOC Manager explicitly designates in the SOC on-call rota ([`security/standard-soc-operating-model.md`](standard-soc-operating-model.md) section 4 for the definition and section 10 for the rota). The SOC lead's incident authority and duties are only those given to the SOC lead in sections 2.1, 2.2, 5.1, 5.2, 5.4 and 7.2 of this procedure, in [`operations/ot/procedure-ot-incident-response.md`](../operations/ot/procedure-ot-incident-response.md) section 7.5, in [`security/policy-information-security.md`](policy-information-security.md) section 4.2.3, and in [`governance/standard-records-retention-and-destruction.md`](../governance/standard-records-retention-and-destruction.md) section 8. Those sections hold the full list; the SOC lead holds no other Incident Commander authority. The SOC lead holds that authority and those duties only while a security P3 or P4 incident has no Incident Commander assigned; once one is assigned, that Incident Commander acts instead. There are three exceptions: unknown devices on an ordinary day (section 4.2.3 of the Information Security Policy); steps on the signed plant list in an attack (section 7.5 of the OT Incident Response Procedure); and cutting a system off the network, or disabling a stolen administrator or service account, in an attack (section 2.2). The SOC lead on duty holds these three at any severity, also when an Incident Commander is assigned. The rule on P3 and P4 includes the section 7.2 post-incident review: for a security P3 or P4 incident that has one under section 7.1, the SOC lead conducts it only where no Incident Commander was assigned. |
| **IT Operations** | Supports containment and recovery activities. Executes technical remediation steps as directed by the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2). In an attack, carries out at once what the SOC lead on duty decides under section 2.2. |
| **Legal Counsel** | Decides, after the DPO's written advice, whether an authority is notified of a personal data breach and whether the people concerned are told (section 6.2 step 1). Advises on regulatory notification obligations (for example, GDPR, PIPEDA, PIPL, the China Cybersecurity Law; plus sector-programme regulatory obligations such as BASC where the organization participates). Provides guidance on evidence preservation, litigation hold, and third-party disclosure. |
| **IR Partner** | External incident response partner engaged by the CISO for P1 incidents. Contact details are maintained in the IR Contact Register. |
| **Data Protection Officer (DPO)** | Assesses privacy impact of incidents involving personal data. Advises Legal Counsel in writing on each notice about a personal data breach, and prepares and sends it (section 6.2). Coordinates regulatory breach notifications under GDPR, PIPEDA, Quebec Law 25, PIPL, and the China Cybersecurity Law where the incident involves personal data (the CISO reports an incident that involves none, section 6.2). |
| **All Employees** | Responsible for immediately reporting any suspected security incident to the SOC or security operations team. No silent remediation is permitted. |

Sector-conditional roles (for example, a BASC Regional Compliance Officer who is notified for any incident affecting trade, customs, or cargo systems and coordinates sector-programme reporting and corrective actions) apply where the organization participates in a covered sector programme; see [`compliance/`](../compliance/).

### 2.2 Cutting a system off the network, and incident commander authority

**In an attack.** When a system poses a material threat, the SOC lead on duty decides on cutting it off the network, at any hour and any severity. On an ordinary day, section 4.2.3 of [`security/policy-information-security.md`](policy-information-security.md) applies to an unknown device.

- **Case A: the CISO's list (below) says that no physical safety, medical, or machine-control devices are there.** Cut the system off at once, an unknown device too, without asking. If a device of these three kinds turns out to be there, it is Case B.
- **Case B: such devices are there, or nobody knows (no list, or the place is not on it).**
  - **A system that is part of safety or care, or that may be:** make the milder cut around it at once. Cut the system itself off only when a compensating control keeps people from harm and the place has said yes (both below).
  - **Any other system there:** cut it off at once, as in Case A.
- **In both cases, at the same time:** tell the Incident Commander (where one is assigned), the CISO, and the CIO. Tell the people who work with the system what the attack may do there and how to reach the SOC lead.

**A stolen administrator account.** The SOC lead has it disabled at once, with its keys, tokens, and sessions, as soon as another administrator account is confirmed to work, such as the tested emergency account kept offline. If none works, the account stays, and the SOC lead cuts off, as above, the systems where the attacker uses it. Disabling counts as a cut in this section, under Case B if the account is used in a Case B place or nobody knows where. It is undone only with new credentials (in Case B, made ready beforehand), logged, by a role named in advance. The same holds for a stolen service account, except that no second administrator account has to be confirmed first; in Case B, the compensating control and the yes still come first.

**What is part of safety or care.** A system that protects, treats, or monitors people, that controls a machine in a plant, a building, or a vehicle or shows its state, or that such a system needs to work (for example a switch or a sign-in server). A system may be part of it if it is an unknown device, if the place is not on the list and nobody on duty can say what needs the system, or if its name, its record, or somebody there says that it is. In a place on the list, any other registered system that the list does not name is not part of it. In Case B, an administrator account is part of it if such a system runs on it; a service account, or an account that the list does not name, counts as part of it until the SOC has checked, within minutes, that no such system runs on it.

**The yes in Case B.** This binds everyone who decides to cut off, switch off, or reimage such a system, or to change the password or keys of such an account or a key that such a system needs, whatever another page says, except for an AI system that a law bans or may ban ("Still no yes, or a no" below). The SOC lead never gives the yes.

- **Who:** the role that the list names for the place, for patients the person in charge of their care at that time. The SOC lead calls that role back at the number in the list. If the list names nobody, it is the person in charge of the place (in an empty building, whoever is on call for it), called back at a number already held. If several places need the system, each must say yes.
- **What they say:** which compensating control is in place, what they checked, how they work meanwhile, and until when. The SOC logs it place by place, with who said it and when. For an unknown device, it is enough that they looked at it and say that no safety or care depends on it.
- **No answer in the time that the list sets:** the role that the list names for this, such as the clinical lead on duty, or its deputy, says yes for that place, but only after somebody there has seen that the compensating control works.
- **Still no yes, or a no:** the place stays connected, alone where the network allows it; otherwise the whole system does. The SOC goes on calling, also the CIO and the CEO, who cannot say yes for the place, and asks somebody on site to go there. For an AI system that a law bans or may ban, section 6A.3 of the [AI Model Lifecycle Management Procedure](../ai/procedure-ai-model-lifecycle-management.md) sets the end, also without a yes: everything stops at once except the part that protects life or health, and that part goes off when work by hand runs, at the latest 24 hours after the finding.
- **Danger from the device itself:** the person in charge there may take it off at once, without asking, and then tells the SOC.
- **Plants and buildings:** sections 2.3, 3.1, 7.1, and 7.2 of [`operations/ot/procedure-ot-incident-response.md`](../operations/ot/procedure-ot-incident-response.md) and section 4.1 of [`operations/ot/annex-bms-overlay.md`](../operations/ot/annex-bms-overlay.md) also apply. A step on the signed plant list (section 7.5 of that procedure) needs no further yes.

**The milder cut.** Block only what is known not to carry safety or care: an infected computer nearby, the way to the internet, or an address that the attacker alone uses, confirmed by a second sign. Blocking an address that others share or may share, such as a cloud provider's, counts as cutting the system off.

**After every cut.**

- **Safety or care needs the system after all, the yes is taken back, or the compensating control fails:** the SOC reconnects the system at once, unless another compensating control is already in place, and makes the milder cut around it.
- **End:** the SOC lead logs until when the cut lasts: at most 24 hours, at most 12 hours for a system that is part of safety or care or that may be, and never longer than the yes. Before a yes ends, the SOC lead asks the place again; if the compensating control cannot go on, the first point above applies. Before the cut ends, the Resilience Owner, who leads business continuity, or a deputy, but nobody who gave the yes, checks whether the cut stays. If it stays, the same longest times hold again. When the time is over, nothing reconnects by itself and nothing is extended silently: without a decision, the SOC alerts the CEO or the CEO's deputy. The hours are the organization's own numbers.
- **Limits:** the SOC lead only cuts network connections and disables stolen administrator and service accounts, and does not switch off, reimage, or disable anything else under this rule. The Incident Commander or the CISO can change or end the cut, within Case B.
- **Evidence:** the cut does not wait for the capture that sections 4.2 and 5.1 require. The log says what is missing.
- **Approvals and review:** the SOC lead's decision takes the place of the direction and authorization in sections 2.1, 5.1, and 5.2 and in section 3.1 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md), whose consultation of the Data Protection Officer follows right after the cut. It also takes the place of the CIO's prior approval of an emergency change in sections 1 and 4 of [`operations/procedure-change-management-and-configuration-control.md`](../operations/procedure-change-management-and-configuration-control.md), and wherever another page repeats that approval; the change record follows within the 4 hours of that section 4. Each cut is reviewed afterwards under section 4.7 of [`governance/standard-emergency-authority.md`](../governance/standard-emergency-authority.md).

**The CISO's list.** The CISO keeps it and agrees it with the System Owners and the Resilience Owner. For each place (a site, a part of its network, a cloud service, or a supplier's connection), it says Case A or Case B; an office network can be Case A although the building's doors and alarms, on a separate network, are Case B. A place is Case A only if no such device is there and no such device elsewhere needs a system there. For Case B, it names the systems that are part of safety or care, each administrator account and whether such a system runs on it, the role that says yes, the time after which a place counts as silent, and the role that then says yes, with phone numbers. It is reviewed at least once a year and whenever a system or an administrator account is added, and can be read without the network.

**Incident Commander authority.** The Incident Commander has authority to perform the actions below. For the first two, authority rests with the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority described below. In an attack, none of this holds up the SOC lead on duty, who cuts a system off or disables a stolen administrator or service account as set out above, also when one of these roles is in place. The Incident Commander or the CISO can then change or end the cut, within Case B.

- Direct all technical and operational response activities.
- Approve or defer system isolation, service suspension, or credential revocation. A deferral does not override a mandatory revocation deadline that another corpus document sets, such as key revocation under section 8 (Key compromise response) of [`security/procedure-cryptographic-key-operations.md`](procedure-cryptographic-key-operations.md). For a key on which safety or care depends, or may depend, and for the keys of an account that is part of safety or care, Case B above comes before such a deadline.
- Engage external forensic or IR support. For a P1 incident, the CISO engages the IR partner (section 2.1).
- Authorize or restrict communications to third parties during an active incident (regulatory notifications and other notices that a law requires route per section 6 and are not restricted by this authority).

During a declared P1 incident, the Incident Commander is the CIO or CISO unless delegated in writing.

**Interim technical authority for P1 and P2.** From the time an incident is first classified as P1 or P2 until an Incident Commander is assigned, the CISO, or a duty delegate the CISO has authorized in advance, is the interim technical authority. Where the CISO relies on a duty delegate, the CISO delegates that authority in writing and the duty delegate is named in the IR Contact Register, which the CISO holds and where on-call duty rotates ([`security/sop-incident-escalation-matrix.md`](sop-incident-escalation-matrix.md), sections "Notification method" and "Out-of-hours escalation"). The interim technical authority holds the authority in the first two bullets above. Wherever this procedure, or [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) through its references to this procedure, requires the Incident Commander to direct, authorize, or confirm containment, isolation, reimaging, or evidence capture, or to confirm whether an investigation treats a device, its user, or its data as evidence, the interim technical authority does so until the Incident Commander is assigned. The interim technical authority also gives the notices to Legal Counsel set out in the Incident Commander row of section 2.1. When the Incident Commander is assigned, the interim technical authority hands over to the Incident Commander and records the handover in the incident record, including the actions taken, evidence status, and pending decisions. From then on, the Incident Commander acts instead.

---

## 3. Incident severity classification

### 3.1 Severity levels

| Severity | Criteria | Examples | Response SLA | Escalation |
| --- | --- | --- | --- | --- |
| **P1: Critical** | Active or confirmed breach; ransomware deployment, whether executing, staged or dormant; data exfiltration, whether active or completed; confirmed or suspected privileged account compromise; complete service outage caused or suspected to be caused by a security incident; or threat actor present in production environment or active anywhere else in the environment. Each listed trigger is P1 whatever the incident's scope. Each additional P1 indicator listed in section 7.2 (P1 escalation decision) of [`operations/procedure-security-monitoring-and-alert-management.md`](../operations/procedure-security-monitoring-and-alert-management.md) is also a P1 trigger, whatever the intake path that surfaced the case (any detection source, including those section 4.1 (Detection sources) of this procedure lists, for example a SIEM alert, an EDR detection, a user report or a third-party notification). In the outage trigger, "security incident" has the meaning given in [`security/sop-incident-escalation-matrix.md`](sop-incident-escalation-matrix.md), section "Incident severity levels". Otherwise, a complete service outage is an IT operations P1 handled under the [IT Service Management Framework](../operations/framework-it-service-management.md), sections "Service levels" and "1. Incident management" (under "Framework principles"), not this procedure. | Ransomware executing on production systems; ransomware staged on a single endpoint but not yet executed; confirmed exfiltration of customer PII or trade data; domain administrator credential confirmed compromised; active threat actor in the environment. | Immediate (within 15 minutes of first SOC awareness, the Detection timestamp) | Incident Commander, CISO, and CIO notified immediately. IR partner engagement by the CISO (section 2.1). All IR actions logged with timestamps. |
| **P2: High** | Suspected breach; significant security event with potential for serious impact; confirmed security incident with limited blast radius, potential data exposure, or multi-system compromise, other than a P1 trigger; malware detected but not yet confirmed active, or active malware needing containment, other than ransomware deployment or an additional P1 indicator referenced in the P1 row (P1); phishing with credential capture (P1 where the captured credential is privileged); or significant control failure. Significant operational risk. | Malware detected on a critical server; malware on a single endpoint, blocked or quarantined with no sign of spread; suspicious lateral movement observed in SIEM that involves no Tier 0 or Tier 1 asset; failed restore test on production backup. | Within 1 hour of first SOC awareness, the Detection timestamp | CISO notified within 1 hour, or immediately for a personal data breach (section 2.1). Incident Commander assigned. |
| **P3: Medium** | Anomalous activity requiring or under investigation, or an anomaly requiring containment that meets no P1 or P2 criterion (a suspected breach is P2); or policy violation (a minor procedural violation with no data or system impact and no potential security significance is P4). | User account exhibiting anomalous access patterns; unauthorized software detected on production system; failed authentication threshold exceeded; minor acceptable use policy violation with no data or system impact. | Within 8 business hours of first SOC awareness | SOC lead notified. Security team investigation initiated. |
| **P4: Low** | Informational alert or informational security event with no confirmed harm; failed security scan; false positive confirmed after investigation; or minor procedural violation with no data or system impact and no potential security significance. | Failed patch scan; expired certificate on non-critical system; minor misconfiguration with no exploitation evidence. | Within 5 business days of first SOC awareness | Assigned to SOC queue. Standard change or remediation process. |

Where a case meets the criteria of more than one level, the more severe level applies.

### 3.2 Severity escalation

Severity classification must be reassessed as new information becomes available. Any analyst may escalate severity upward without management approval. Downgrading severity from P1 requires Incident Commander approval, after consulting the appropriate roles (for example whichever of the CIO and CISO is not the Incident Commander and, where personal data is involved, the Data Protection Officer). The initial classification is recorded and retained even if subsequently revised.

---

## 4. Detection and triage

### 4.1 Detection sources

Security incidents may be detected from any of the following sources:

| Source | Examples |
| --- | --- |
| SIEM alerts | Brute-force authentication, privileged access outside change windows, mass file encryption, large outbound data transfers, emergency account usage, PAM bypass, trust and directory changes. |
| Endpoint detection and response (EDR) | Malware detection, suspicious process execution, lateral movement indicators, ransomware behaviour patterns. |
| Vulnerability scanners | Critical vulnerability actively exploited in the environment. |
| User reports | Employee or contractor reporting suspicious activity, phishing, unauthorized access, or missing data. |
| Third-party or supplier notification | Supplier reporting a breach affecting shared systems or data. |
| Threat intelligence | External notification of credentials in breach databases; indicators of compromise matching organizational assets. |
| Audit and compliance reviews | Control failures discovered during audit that indicate an active or historical breach. |
| Sector-programme monitoring | Anomalies flagged by sector-programme monitoring where the organization participates (e.g., BASC for cargo, customs, and trade systems; PCI DSS file-integrity monitoring; OT historian anomalies). |

### 4.2 Triage process

Upon receipt of an alert or report, the SOC analyst must:

1. **Validate** the event: confirm it is not a false positive by corroborating evidence from at least one additional source. A supplier's notice of a personal data breach does not wait for this: it goes to the DPO at once, outside business hours by phone, with the time when the organization, not the SOC, first received it.
2. **Classify severity** using the criteria in Section 3.
3. **Preserve evidence immediately**: capture log snapshots, SIEM query results, endpoint telemetry, and network flows before any containment action is taken. Cutting a system off or disabling a stolen account under section 2.2 does not wait for this, nor for the second source in step 1; section 5.1 has one more exception, for serious harm that goes on. Evidence preservation takes priority over service recovery in the first hour.
4. **Assign an Incident ID** and open a formal incident record in the ticketing system.
5. **Notify** the appropriate roles per Section 3.1 escalation requirements and section "Special escalation triggers" of [`security/sop-incident-escalation-matrix.md`](sop-incident-escalation-matrix.md) and, for a P3 or P4 incident that endangers network security where the organization is a network operator under the China Cybersecurity Law, the CISO at once per section 6.2 step 1. A notification that Section 3.1 requires immediately (for example, for a P1), or section 6.2 step 1 at once, is made without waiting for the incident record in step 4.
6. **Refer without delay to the Data Protection Officer (DPO)** any incident that involves or may involve personal data held or processed by the organization, its processors, or its sub-processors, whatever its severity, so that the DPO can assess whether it is a confirmed or suspected personal data breach within the scope of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) section 1.2. This referral applies alongside the Section 3.1 escalation notifications and does not replace them. Where an incident is found to involve or possibly involve personal data only after triage, the SOC must make the referral as soon as that is known.
7. **Brief the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2)** with: what is known, what systems and data are affected, what the suspected attack vector is, and what immediate containment options are available.

### 4.3 Triage record fields

| Field | Required Content |
| --- | --- |
| Incident ID | Unique identifier |
| Detection timestamp | UTC timestamp of first SOC awareness: for an automated alert, the earliest time the alert was available to the SOC in any of its tooling, whether generated there or delivered there, not the time an analyst first viewed it; for a report, the time the SOC received it; for a finding the SOC makes itself, the time the SOC first noticed the activity, not the time it concluded that the activity was an incident; where more than one applies, the earliest. It is the end point of mean time to detect (MTTD) and the start point of mean time to initiate (MTTI); see §10 |
| Detection source | SIEM, EDR, user report, third party, etc. |
| Initial severity | P1 / P2 / P3 / P4 |
| Affected systems | Hostnames, IPs, cloud resources |
| Affected data classes | PII, trade data, credentials, etc. |
| Suspected vector | Phishing, vulnerability exploit, insider, etc. |
| Evidence preserved | List of artefacts captured |
| Analyst name and role | Identifying the triage analyst |
| Escalation actions | Roles notified and timestamps |

---

## 5. Containment, eradication, and recovery

### 5.1 Containment principles

- **In an attack, the SOC lead on duty may cut a system off the network at once under section 2.2. Otherwise, do not isolate or reimage systems without direction from the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2).** Case B in section 2.2, on systems that are part of safety or care, binds all of these roles. Outside section 2.2, premature isolation may destroy volatile evidence or alert the threat actor. The authority in section 2.2 applies whatever a trigger in section "Special escalation triggers" of [`security/sop-incident-escalation-matrix.md`](sop-incident-escalation-matrix.md) says. Before rebuilding, reimaging, re-flashing or wiping a device or storage volume, confirm that no legal hold or investigation covers the device, its user, or its data, using the two-part confirmation in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 2. A check of the GRC platform and Records Register confirms only whether a hold is recorded. Under that rule, Legal Counsel or the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2) confirms whether an investigation under this procedure treats the device, its user, or its data as evidence. Only Legal Counsel confirms whether an investigation by an external authority treats the device, its user, or its data as evidence, and whether a hold is required but not yet recorded. Where a legal hold or investigation covers the device, or that status cannot be confirmed, keep the original device or storage volume unaltered in custody until Legal Counsel, in writing, releases or narrows the hold under [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 8. For an investigation without a legal hold, that release is Legal Counsel's written confirmation that the investigation no longer treats the device or its contents as evidence. A forensic image does not substitute for keeping the original. Recover service on replacement hardware, a new instance, or restored copies; never rebuild, reimage, re-flash or wipe the held original in place.
- **Evidence preservation takes priority over service recovery in the first hour.** Capture memory dumps, running process lists, active network connections, and relevant log exports before any containment action that could alter system state. Cutting a system off or disabling a stolen account under section 2.2 does not wait for capture. Other containment does not wait for it either where waiting would let serious harm go on: the role that authorizes the containment decides this, and the log says what is missing.
- All containment actions must be logged with the UTC timestamp, the identity of the person taking the action, and authorization from the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2).

### 5.2 Containment phases

| Phase | Actions | Authorization |
| --- | --- | --- |
| **Short-term containment** | Network segmentation of affected systems; block suspected attacker IP ranges at the firewall; disable suspected compromised credentials; revoke active sessions. | For cutting a system off or disabling a stolen administrator or service account in an attack, also the SOC lead on duty (section 2.2). Otherwise, Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2) |
| **Evidence capture** | Memory acquisition; disk image of affected systems; export of relevant SIEM queries; preservation of authentication logs and EDR telemetry. | SOC, under direction from the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2) |
| **Long-term containment** | Maintain affected systems in a contained state while investigation continues; deploy enhanced monitoring; restrict privileged access to the affected environment. | Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2) |

### 5.3 Eradication

Before any eradication or cleanup that would alter an original device or storage volume, apply the hold and investigation safeguard in §5.1, including its check and release requirements. Where preservation is required, keep the original unaltered and perform eradication or cleanup on replacement infrastructure.

Once the scope of compromise is confirmed, the SOC and IT Operations must, subject to that safeguard:

1. Remove all identified malware, persistence mechanisms, backdoors, and unauthorized accounts.
2. Revoke and rotate all credentials that were or may have been exposed, including service accounts, API keys, and certificates. For an account that is part of safety or care, or that may be, Case B in section 2.2 comes first.
3. Patch or mitigate the vulnerability or control weakness that allowed the incident to occur.
4. Validate eradication with a follow-on scan or forensic review before proceeding to recovery.

### 5.4 Recovery

1. Restore affected systems from known-good backups or clean-rebuilt images, verified against integrity hashes, subject to the following safeguard. Before rebuilding, reimaging, re-flashing or wiping a device or storage volume, confirm that no legal hold or investigation covers the device, its user, or its data, using the two-part confirmation in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 2. A check of the GRC platform and Records Register confirms only whether a hold is recorded. Under that rule, Legal Counsel or the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for P1 and P2 before an Incident Commander is assigned, the interim technical authority (section 2.2) confirms whether an investigation under this procedure treats the device, its user, or its data as evidence. Only Legal Counsel confirms whether an investigation by an external authority treats the device, its user, or its data as evidence, and whether a hold is required but not yet recorded. Where a legal hold or investigation covers the device, or that status cannot be confirmed, keep the original device or storage volume unaltered in custody until Legal Counsel, in writing, releases or narrows the hold under [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 8. For an investigation without a legal hold, that release is Legal Counsel's written confirmation that the investigation no longer treats the device or its contents as evidence. A forensic image does not substitute for keeping the original. Recover service on replacement hardware, a new instance, or restored copies; never rebuild, reimage, re-flash or wipe the held original in place.
2. Verify that all SIEM alert categories and monitoring rules are operational before returning systems to production.
3. Monitor restored systems with enhanced logging and alerting for a minimum of 14 days post-recovery.
4. Obtain formal sign-off from the Incident Commander or, for P3 and P4 where no Incident Commander is assigned, the SOC lead, and from the relevant System Owner before resuming normal operations.
5. Document the return-to-service date and the basis for confirming that the threat has been eradicated.

---

## 6. Regulatory notification

### 6.1 Notification obligations summary

| Regulation | Trigger | Notification Deadline | Notifying Authority |
| --- | --- | --- | --- |
| **GDPR (EU)** | Personal data breach within the GDPR's territorial scope, unless unlikely to result in a risk to individuals' rights and freedoms (Art. 33(1)); for a processor, any personal data breach (Art. 33(2): note 1 below) | To the supervisory authority: without undue delay, and where feasible within 72 hours of becoming aware (Art. 33(1)). To individuals (Art. 34(1)) and, from a processor, to the controller (Art. 33(2)): without undue delay | DPO to relevant supervisory authority (CISO coordinating); individuals where high risk, or where the authority requires it (Art. 34); where the organization is a processor, the controller (Art. 33(2)): note 1 below |
| **PIPEDA (Canada)** | Breach of security safeguards involving personal information under the organization's control, where it is reasonable in the circumstances to believe it creates a real risk of significant harm to an individual (PIPEDA s. 10.1(1)) | As soon as feasible after the organization determines that the breach has occurred (PIPEDA s. 10.1(2); no fixed hour or day limit) | DPO to Privacy Commissioner of Canada; each affected individual for whom the same reasonable-belief test is met, on the same clock, unless otherwise prohibited by law (s. 10.1(3) and (6)); when an individual is notified, also any body that may be able to reduce the harm (s. 10.2: note 2 below) |
| **Quebec Law 25** | Confidentiality incident (access, use or communication of personal information not authorized by law, its loss, or any other breach of its protection; CQLR c. P-39.1, s. 3.6) that presents a risk of serious injury (s. 3.5), with the risk of injury assessed as s. 3.7 requires. Whom the Act binds, and service providers: note 3 below | Promptly to the Commission d'accès à l'information (no fixed statutory hour-count); promptly to the persons concerned, as programme policy (the Act sets no time limit) | DPO to the Commission d'accès à l'information; any person whose personal information is concerned by the incident (s. 3.5), except so long as that notice could hamper an investigation of crime or statutory offences (note 3 below) |
| **PIPL (China)** | A leak, tampering (distortion), or loss of personal information that has occurred or may occur (PIPL Art. 57; whom it binds: note 4 below) | No fixed deadline (PIPL Art. 57 requires remedial measures immediately and notification of the departments, but sets no separate fixed time limit for notification); without delay, as programme policy. A network operator can also have a limit of hours for the same incident: see the Cybersecurity Law row | DPO to the PIPL Art. 60 departments (CISO coordinating) and, for an incident in the provision of data abroad, also to the CAC office at provincial level or above (note 4 below); individuals, unless the Art. 57 exception applies and the departments do not require the notice (note 4 below; for a network operator, see the Cybersecurity Law row) |
| **Cybersecurity Law (China)** (for providers of network products or services, also note 5 below), with the National Cybersecurity Incident Reporting Measures (note 6 below) | For network operators (网络运营者, which the law defines as the owners and managers of networks and network service providers, CSL Art. 78): a leak, damage, or loss of personal information that has occurred or may occur (CSL Art. 44 para. 2); an incident endangering network security (CSL Art. 27). The limits in hours apply to an incident graded 较大 (relatively major) or above (Measures Art. 4: note 6 below). CSL article numbers follow the amended numbering in force 1 January 2026; English rendering of the Chinese text, which is authoritative | **The limit is hours for an incident graded 较大 (relatively major) or above** (Measures Art. 4, in force since 1 November 2025). The report goes as soon as possible, and at the latest within 1 hour where critical information infrastructure is involved, 2 hours for a department of the central Party and State organs or a unit directly under it, and 4 hours for any other network operator. Count from the moment the organization discovers or learns of the incident (note 6 below). The CSL itself sets no fixed time limit; it requires reporting as provided (按照规定) (CSL Art. 44 para. 2 requires remedial measures immediately and notifying users and reporting to the relevant departments in charge promptly as provided; CSL Art. 27 requires activating the network security incident response plan immediately, taking corresponding remedial measures and reporting to the relevant departments in charge as provided). Any other report under the CSL goes without delay, as programme policy. The hours come from the National Cybersecurity Incident Reporting Measures (国家网络安全事件报告管理办法) of the CAC; note 6 links the official text | For an incident that involves personal information: DPO, with the CISO coordinating, to the relevant departments in charge (有关主管部门): under CSL Art. 44 para. 2 where a leak, damage, or loss of personal information has occurred or may occur, and under CSL Art. 27 where the incident endangers network security, with or without such a leak, damage, or loss; users promptly as provided where CSL Art. 44 para. 2 applies, with no exception stated. For an incident endangering network security that involves no personal information: CISO to the relevant departments in charge (有关主管部门, CSL Art. 27). For an incident graded 较大 or above, note 6 names the authority that receives the report. Legal Counsel approves content in each case, and section 6.2 step 1 routes a P3 or P4 incident endangering network security to the CISO |
| **Cyber Resilience Act, Regulation (EU) 2024/2847 (EU)** | Only for a manufacturer of products with digital elements (the [EU Cyber Resilience Act Annex](../compliance/annex-eu-cyber-resilience-act.md) says who is one): an actively exploited vulnerability in its product (Art. 14(1)), or a severe incident that has an impact on the security of its product (Art. 14(3) and (5)) | Three steps (Art. 14(2) and (4)). (1) Early warning: without undue delay, and within 24 hours of becoming aware. (2) Notification: without undue delay, and within 72 hours of becoming aware. (3) Final report: for a vulnerability, within 14 days after a corrective or mitigating measure is available; for an incident, within one month after step 2. Step 2 or 3 falls away where its information has already been given. An intermediate report, if the CSIRT asks for one (Art. 14(6)) | CISO, or the deputy named in advance, to the CSIRT designated as coordinator and, at the same time, to ENISA, through the single reporting platform (Art. 14(1), (3) and (7); Art. 16(1)); the annex says which CSIRT and what each step contains. The affected users, and where appropriate all users, are informed too (Art. 14(8)) |

**The table is not complete.** Section 6.2 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) lists more privacy laws, and the sector annexes in [`compliance/`](../compliance/) hold sector rules, for example the [healthcare annex](../compliance/healthcare/annex-healthcare-sector-requirements.md) for HIPAA and the [eIDAS annex](../compliance/public-sector/annex-eidas-requirements.md). Two more rules outside privacy law have short periods:

- **NIS 2 Directive (EU) 2022/2555, Article 23(4), as national law applies it:** for a significant incident, an early warning without undue delay and within 24 hours of becoming aware, and an incident notification without undue delay and within 72 hours of becoming aware (24 hours for a trust service provider whose trust services are affected). A final report follows within one month after that notification. If the incident is still ongoing then, a progress report is due at that time, and the final report within one month of handling the incident. See the [NIS 2 annex](../compliance/annex-nis-2-implementation.md).
- **DORA, Regulation (EU) 2022/2554, Article 19(4), with Delegated Regulation (EU) 2025/301, Article 5:** for a major ICT-related incident, an initial notification as early as possible, within 4 hours of classifying it as major and within 24 hours of becoming aware. If it is classified as major only after those 24 hours, the 4 hours alone apply. An intermediate report follows within 72 hours of the initial notification, and a final report within one month after the last intermediate report. See the [DORA annex](../compliance/financial-services/annex-dora-implementation.md).

**Notes to the table:**

- **Note 1, GDPR.** Where the organization processes the data for a controller, it notifies that controller of any personal data breach, without undue delay after it becomes aware of it (Art. 33(2)). The risk exception and the 72 hours in the row belong to the controller's notice to the supervisory authority, not to this notice. Where the risk is high, there are only three cases in which the notice to individuals is not required (Art. 34(3)): the controller had applied appropriate technical and organizational protection measures to the affected data, in particular measures that make it unintelligible to any unauthorized person, such as encryption; later measures of the controller ensure that the high risk is no longer likely to materialize; or the notice would involve disproportionate effort. In the third case, a public communication or similar measure that informs the individuals equally effectively is made instead. If the individuals have not been told, the supervisory authority, having considered how likely a high risk is, may require the notice or may decide that one of the three cases applies (Art. 34(4)).
- **Note 2, PIPEDA.** An organization that notifies an individual must also notify any other organization, or any government institution or part of one, that it believes may be able to reduce the risk of harm or mitigate the harm. The same duty applies if a prescribed condition is met. This notice is due as soon as feasible after the organization determines that the breach has occurred (s. 10.2(1) and (2)).
- **Note 3, Quebec.** Only the notice to the persons concerned may wait, and only so long as it could hamper an investigation by a person or body that the law makes responsible for preventing, detecting or repressing crime or statutory offences. The notice to the Commission does not wait. The organization may also notify a person or body that could reduce the risk. Without the consent of the person concerned, it gives them only the personal information necessary for that purpose, and the person in charge of the protection of personal information records the communication (s. 3.5). The Act binds a person carrying on an enterprise and, to the extent that s. 1 states, a professional order, a political party, and an independent Member or candidate. Sections 1 and 3 of the Act state what it leaves out, such as a public body and information held on its behalf; check which other law applies there.
- **Note 3, service providers in Quebec.** Whoever carries out a mandate or a service contract for an enterprise, with personal information that the enterprise passed on for it, tells the enterprise's person in charge of the protection of personal information without delay of any violation or attempted violation of confidentiality, whatever the risk (s. 18.3; check its last paragraph for a public body or a member of a professional order).
- **Note 4, PIPL.** Art. 57 binds the personal information handler, which decides the purpose and means of the handling itself (Art. 73). A party entrusted to process for a handler secures the information and assists the handler in its duties (Art. 59). The Art. 57 exception covers only the notice to individuals, and only where the handler's measures can effectively avoid the harm. The departments may still require that notice where they consider that harm may result. Where a data security incident has occurred or may occur in the provision of data abroad, the handler also takes remedial measures and reports promptly to the CAC office at provincial level or above and to the other competent departments (Art. 11 of the Provisions on Promoting and Regulating the Cross-Border Flow of Data, issued 22 March 2024). The DPO sends this report where the incident involves personal data. Where it involves none, the CISO sends it, as well as the Cybersecurity Law report, and Legal Counsel approves the text.
- **Note 5, Cybersecurity Law Art. 24.** A provider of network products or services (网络产品、服务的提供者) that finds a security flaw, vulnerability or similar risk in them must take remedial measures immediately, and must promptly tell users and report to the relevant departments in charge, as provided (按照规定). The article does not require that an incident has occurred. Where there is none, this notice is Legal Counsel's, unless the applicable domain procedure assigns it elsewhere (section 2.1, Chief Information Officer row).
- **Note 6, National Cybersecurity Incident Reporting Measures** (国家网络安全事件报告管理办法, [Chinese text on the site of the CAC](https://www.cac.gov.cn/2025-09/15/c_1759583017717009.htm), which is authoritative; the English is a rendering). In force since 1 November 2025 (Art. 14).
  - **Who is bound:** network operators (网络运营者: owners and managers of networks, and network service providers) that build or operate networks, or provide services through networks, within China (Arts. 2 and 12).
  - **Which incidents:** the operator grades the incident under the annex to the Measures (网络安全事件分级指南). The limits apply to the three upper grades: 特别重大 (especially major), 重大 (major) and 较大 (relatively major). They do not apply to 一般 (general). The usual thresholds are in the [China annex](../privacy/jurisdictions/annex-privacy-china.md#national-cybersecurity-incident-reporting-measures); for example, a leak of the personal information of 1 million people or more is usually 较大 at least. The grade does not follow from P1 to P4 in section 3.1.
  - **From when:** Art. 4 ties the duty to grade and report to discovering or learning of the incident (发现或获知). It gives no extra time for grading. So count from that moment, not from the end of the assessment.
  - **To whom, and by when at the latest (Art. 4):** where critical information infrastructure (关键信息基础设施) is involved, to the department responsible for its protection (保护工作部门) and to the police (公安机关), 1 hour. For a department of the central Party and State organs or a unit directly under it, to that department's own cyberspace affairs office (网信工作机构), 2 hours. For any other network operator, to the provincial cyberspace administration of its place (属地省级网信部门), 4 hours. Where the sector has its own rules, the operator also reports as its sector regulator requires. Where unlawful or criminal conduct is suspected (涉嫌违法犯罪), not only a crime, the operator also reports it to the police promptly.
  - **What the authorities do next (Art. 4):** for the two highest grades, the department responsible for the protection of the critical information infrastructure passes the report on within half an hour of receiving it; this limit is not set for the police, who also receive the report. In the other two cases, the office or administration that received the report passes it on within 1 hour, and the provincial administration at the same time informs the departments concerned at its own level. These limits bind the authorities, not the operator.
  - **First report (Art. 7):** (1) the name of the unit and basic facts on the system or facility; (2) when and where the incident was discovered or occurred, its type and grade, the impact and harm so far, and the measures taken and their effect, and for ransomware also the amount, method and date of the ransom demanded; (3) the likely development and further harm; (4) a first view of the cause; (5) leads for tracing the source, such as the possible attacker, the attack path and vulnerabilities; (6) the next measures planned and any support requested; (7) how the scene is preserved; (8) anything else that must be reported. If the cause, the impact or the trend cannot be determined in time, items 1 and 2 may go first, and the rest follows promptly. Important new facts, or progress in the investigation, are reported promptly too.
  - **Final report (Art. 8):** within 30 days after the handling of the incident ends, a summary report through the same channel: cause, emergency measures, harm, accountability, corrections and lessons.
  - **Service providers (Art. 5):** the operator requires, by contract or similar means, that those who provide it with services such as network security or system operation and maintenance promptly report to it the incidents they detect, and help it to report.

**Record of every breach.** A personal data breach is recorded even when no notice is due (GDPR Art. 33(5); PIPEDA s. 10.3; Quebec Act, s. 3.8). Section 9.1 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) sets the register.

Sector-programme notification obligations (for example, BASC requirements for trade, cargo, or customs anomalies meeting the BASC breach threshold) apply where the organization participates in a covered sector programme. The relevant sector annex states the trigger, timeframe, and notification path; see [`compliance/`](../compliance/).

**Government of Canada institutions.** Where the adopter is a government institution, see PIPEDA paragraph 4(2)(a) for the limit on Part 1, and so on the PIPEDA row, for a government institution to which the Privacy Act applies. The Federal public-sector privacy baseline in [`compliance/public-sector/annex-canada-public-sector-requirements.md`](../compliance/public-sector/annex-canada-public-sector-requirements.md) (section "Federal public-sector privacy baseline") sets out the Privacy Act and the Treasury Board Policy on Privacy Protection for a government institution. An institution to which that Policy applies (its section 6) must report each material privacy breach to the Treasury Board of Canada Secretariat and the Office of the Privacy Commissioner of Canada no later than seven days after it determines that the breach is material (Policy on Privacy Protection 4.2.12). It makes efforts to contain, assess, and mitigate the breach before it reports; these efforts do not extend the seven days. Such an institution must also notify the Treasury Board of Canada Secretariat of any potential or confirmed privacy breach that could affect multiple institutions (4.2.13); that duty is not limited to material breaches.

### 6.2 Regulatory notification process

1. The DPO assesses whether the incident involves personal data and whether the notification trigger of each law that applies is met (section 6.1), including any risk threshold that the law sets, and advises Legal Counsel in writing. For a personal data breach, section 2.3 of [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) sets who decides on a notice to an authority or to the people concerned, who sends it, and when it goes out without a decision; that section goes before every other rule of this procedure on notices. No risk threshold applies to a processor's notice to the controller (GDPR Art. 33(2)), to a service provider's notice under s. 18.3 of the Quebec Act (note 3 in section 6.1), or to the notice to the departments under PIPL Art. 57. Under the China Cybersecurity Law (CSL), the DPO assesses whether a report is required on an incident that involves personal data: under CSL Art. 44 para. 2 where a leak, damage, or loss of personal information has occurred or may occur, and under CSL Art. 27 where the incident endangers network security, with or without such a leak, damage, or loss. For an incident endangering network security that involves no personal data, the CISO assesses whether the CSL requires a report (CSL Art. 27; see section 6.1). CSL Art. 27 sets no severity threshold, and section 3.1 notifies the CISO only of P1 and P2 incidents, so where the organization is a network operator under the CSL (CSL Art. 78), the SOC refers to the CISO at once any P3 or P4 incident that endangers network security, whether this shows at the first classification or later; the CISO makes the Art. 27 assessment where the incident involves no personal data and passes the incident to the DPO where it involves or may involve personal data. The one who assesses also grades the incident under the National Cybersecurity Incident Reporting Measures (note 6 in section 6.1). The limit there is 1, 2 or 4 hours, and it runs while the incident is still being classified and assessed. So the SOC tells the CISO and Legal Counsel at once of an incident that may have to be reported, also a P3 or P4 (section "Special escalation triggers" of [`security/sop-incident-escalation-matrix.md`](sop-incident-escalation-matrix.md)). Under the EU Cyber Resilience Act, the SOC tells the CISO and the deputy named in advance at once, at night and on weekends too, of an actively exploited vulnerability in the organization's own product, and the CISO or the deputy assesses with Legal Counsel whether a report is due (section 6.1).
2. Legal Counsel reviews and approves notification content before submission. For a report under the National Cybersecurity Incident Reporting Measures, the whole time for assessment, review and sending is 1, 2 or 4 hours (note 6 in section 6.1). The section 2.3 that step 1 names sets when a notice on a personal data breach goes out without this approval. A report under the EU Cyber Resilience Act that Legal Counsel has not approved 12 hours before its legal time ends goes out without this approval too: the CISO or the deputy sends it then, at night and on weekends too.
3. The DPO submits the regulatory notification, sends any notice on a personal data breach to the people concerned, and retains copies in the incident record; for a China Cybersecurity Law report, or a report on an incident in the provision of data abroad, where the incident involves no personal data, the CISO does so, and for an EU Cyber Resilience Act report, the CISO or the deputy.
4. If notification cannot be completed within the regulatory window, the delay must be documented with reasons, and partial information submitted where permitted. Under the GDPR, the rest of the information follows without undue further delay (Art. 33(4)), and a notification to the supervisory authority made after the 72 hours must itself give the reasons for the delay (Art. 33(1)). Under the National Cybersecurity Incident Reporting Measures, items 1 and 2 of the report may go first where the cause, the impact or the trend cannot be determined in time, and the rest follows promptly (Art. 7: note 6 in section 6.1).

### 6.3 Sector-programme anomalies

Where the organization participates in a sector programme that defines elevated-trigger anomaly categories (for example, BASC for cargo, customs, or trade systems with an organization-set 2-hour initial-response SLA for unauthorized access to shipment data, tampering with customs records, or suspected cargo integrity compromise), the corresponding sector annex states the triage timeframe, the sector-conditional role notified, and the supplementary documentation maintained. See [`compliance/`](../compliance/).

### 6.4 Notification confidentiality

Regulatory notifications are Restricted classification materials. Content must not be shared externally beyond regulators, the DPO, Legal, the CIO, and the CISO without written authorization. No public statement about the incident is made until the CEO has approved it, after advice from Legal Counsel. Neither rule holds back a notice that a law requires, whether it goes to an authority, the people concerned, another organization, or the public: it follows section 6.2 and needs neither this authorization nor the approval of the CEO.

---

## 7. Post-incident review

### 7.1 PIR requirements

| Severity | PIR Required | Deadline |
| --- | --- | --- |
| P1: Critical | Mandatory | Within 5 business days of incident closure |
| P2: High | Mandatory | Within 5 business days of incident closure |
| P3: Medium | Required | Within 10 business days of incident closure |
| P4: Low | At SOC discretion; the role that section 7.2 names records the root cause and the lessons learned in every case | Within 10 business days of incident closure |

### 7.2 PIR process

For P1/P2, the PIR must be conducted by the Incident Commander. For P3/P4, it must be conducted by the Incident Commander where one was assigned, or otherwise by the SOC lead. The PIR must address:

1. **Timeline reconstruction**: complete chronological sequence from initial indicator to closure, with timestamps.
2. **Root cause analysis**: the fundamental control failure, vulnerability, or process gap that enabled the incident.
3. **Detection effectiveness**: how the incident was detected; whether automated controls fired correctly; mean time to detect (MTTD).
4. **Containment effectiveness**: adequacy and timeliness of containment actions.
5. **Recovery effectiveness**: time to restore services; completeness of eradication.
6. **Regulatory and legal compliance**: whether all notification obligations were met within required timeframes.
7. **Control gaps**: specific controls that failed, were absent, or were insufficient.
8. **Corrective actions**: named owners, deadlines, and tracking mechanism for each gap.
9. **Risk register update**: confirm whether existing risks require re-scoring or new risks require addition.

### 7.3 PIR output

The PIR report is a Restricted document. It is provided to the CISO, CIO, and Internal Audit. Corrective actions are tracked in the security remediation register and reported at the quarterly security governance review.

---

## 8. Evidence and documentation requirements

### 8.1 Evidence preservation

All evidence collected during an incident must be:

- Captured as close to the time of discovery as possible.
- Stored in a tamper-evident location (WORM storage or write-protected media) separate from the affected systems.
- Documented in an evidence index with: item description, source, collection method, UTC timestamp of collection, and custodian identity.
- Retained for a minimum of 7 years, or longer if subject to litigation hold or regulatory request.

The 7-year minimum applies to every incident handled under this procedure, including an AI system security event (section 1.2), in line with the Security incident records row (7 years) in section 3 (Information security records) of [`governance/register-data-retention-schedule.md`](../governance/register-data-retention-schedule.md). Where the AI incident records row of that schedule sets a later expiry for an AI system security event, the later expiry applies.

The following evidence classes must be preserved for any P1 or P2 incident:

| Evidence Class | Description |
| --- | --- |
| SIEM logs | Relevant queries and exports from the detection period |
| EDR telemetry | Process trees, network connections, file events for affected hosts |
| Authentication logs | Successful and failed authentication events for implicated accounts |
| Network flow data | NetFlow or equivalent for suspected C2 or exfiltration traffic |
| Memory dump | Volatile memory image from affected live systems where feasible |
| Disk image | Forensic image of affected systems where justified by incident severity |
| Containment records | Timestamped log of all containment actions taken |
| Communications | All internal communications related to the incident, including approvals |

### 8.2 Mandatory incident record fields

Every incident, regardless of severity, must have a completed incident record containing:

| Field | Description |
| --- | --- |
| Incident ID | Unique identifier |
| Severity (initial and final) | P1 to P4 with rationale |
| Detection timestamp | UTC; first SOC awareness (§4.3) |
| Detection source | SIEM, EDR, user, external, etc. |
| Affected systems and data | Hostnames, data classifications, record count where known |
| Timeline | Key events with UTC timestamps |
| Containment actions | What was done, by whom, when, and under whose authorization |
| Eradication actions | Steps taken to remove the threat |
| Recovery actions | Steps taken to restore service |
| Regulatory notifications | Regulations triggered, dates notified, references |
| Evidence index | List of artefacts preserved |
| PIR completion date | Date PIR was completed |
| Corrective actions | Summary list with owners and deadlines |
| Closure approval | Name, role, and date |

---

## 9. Incident-command execution checklist

This one-page checklist summarizes the time-phased actions for a declared P1 or P2 incident. It is a quick-reference companion to the detailed mechanics in Sections 4 to 7, not a replacement for them. All actions are logged with UTC timestamps under Incident Commander direction (§5.1). Until an Incident Commander is assigned, the interim technical authority gives that direction in the Incident Commander's place, within its §2.2 authority.

**First 60 minutes: detect, declare, contain**

- Validate the event against at least one corroborating source (§4.2).
- Classify severity per §3.1 (P1 response SLA: immediate, within 15 minutes of first SOC awareness).
- In an attack, the SOC lead on duty decides at once whether to cut a system off the network or disable a stolen administrator or service account (§2.2, Case A or Case B).
- Preserve evidence before any other containment action: log snapshots, SIEM results, EDR telemetry, network flows (§4.2; §5.1 has the exception for serious harm that goes on).
- Assign an Incident ID and open the formal incident record (§4.2).
- Notify per §3.1: for a P1, the Incident Commander, CISO, and CIO immediately; the IR partner by the CISO. An immediate notification is made without waiting for the incident record (§4.2 step 5).
- Refer the incident to the DPO for breach assessment if it involves or may involve personal data (§4.2 step 6).
- Where a law or a sector rule may require a report, notify the CISO and Legal Counsel at once (§4.2 step 5). Time limits can already be running, so this assessment does not wait for containment (§6). In China, the limit can be 1, 2 or 4 hours (§6.1, note 6).
- Until an Incident Commander is assigned, the CISO or a pre-authorized duty delegate, delegated in writing and named in the IR Contact Register, acts as interim technical authority; record the handover in the incident record when the Incident Commander is assigned (§2.2).
- Brief the Incident Commander or, until one is assigned, the interim technical authority (§2.2), on what is known, the affected systems and data, the suspected vector, and the containment options (§4.2).
- Begin the other short-term containment under the direction of the Incident Commander or, until one is assigned, the interim technical authority (segmentation, block attacker IPs, disable compromised credentials, revoke sessions); outside §2.2, do not isolate or reimage without that direction (§5.1, §5.2).

**By 4 hours: confirm containment, begin eradication**

- Confirm containment (the P1 mean-time-to-contain target is under 4 hours; see §10).
- Complete evidence capture: memory acquisition, disk images, SIEM exports, authentication and EDR telemetry (§5.2, §8.1).
- Begin eradication once scope is confirmed: remove malware, persistence mechanisms, backdoors, and unauthorized accounts; rotate exposed credentials, API keys, and certificates; patch the root vulnerability (§5.3).
- For a P1, confirm that the CISO has engaged the IR partner (§2.1).
- If personal data is involved, the DPO assesses impact, advises Legal Counsel in writing on notices (§6.2), and coordinates with the breach-response procedure (§2.1; see [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md)).

**By 24 hours: recover, engage notification, track closure**

- Validate eradication with a follow-on scan or forensic review before recovery (§5.3).
- Recover: before rebuilding, reimaging, re-flashing or wiping a device or storage volume, confirm that no legal hold or investigation covers the device, its user, or its data, using the two-part confirmation in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 2. The GRC platform and Records Register check alone does not complete it. Where a legal hold or investigation covers the device, or that status cannot be confirmed, keep the original unaltered in custody until Legal Counsel's written release or narrowing under [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 8; a forensic image does not substitute. Recover service on replacement hardware, a new instance, or restored copies, never on the held original in place. Restore from known-good backups or clean-rebuilt images verified against integrity hashes; confirm monitoring rules are operational; apply enhanced monitoring for at least 14 days; obtain Incident Commander and System Owner sign-off (§5.4).
- Where a notification trigger in §6.1, or in another law that applies, is met, initiate and track the notification clocks per §6 (for example, GDPR without undue delay and, where feasible, within 72 hours of becoming aware; see §6.1); for a personal data breach, Legal Counsel decides on each notice after the DPO's written advice, and no notice waits longer than the section that §6.2 step 1 names allows; Legal Counsel approves the content and the DPO submits a notification that §6.1 assigns to the DPO, or the CISO for a China Cybersecurity Law report, or a report on an incident in the provision of data abroad, where the incident involves no personal data, and the CISO or the deputy for an EU Cyber Resilience Act report (§6).
- Document the return-to-service date and the basis for confirming eradication (§5.4).
- Initiate the post-incident review track, mandatory for P1 and P2, due within 5 business days of closure, and for P3 within 10 (§7.1).

---

## 10. Metrics

The SOC must track and report the following metrics at the monthly security operations review and quarterly governance review:

| Metric | Definition | Target |
| --- | --- | --- |
| **Mean Time to Detect (MTTD)** | Time from incident onset to first SOC awareness | By SOC capability tier, as defined in [`security/standard-soc-operating-model.md`](standard-soc-operating-model.md) §3; that standard's §11 sets these targets and governs: Tier A: best effort; Tier B: under 4 hours for P1/P2; Tier C: under 1 hour for P1/P2 |
| **Mean Time to Initiate (MTTI)** | Time from first SOC awareness (the Detection timestamp) to formal incident declaration and Incident Commander assignment | P1: < 15 minutes; P2: < 1 hour |
| **Mean Time to Contain (MTTC)** | Time from incident declaration to confirmed containment | P1: < 4 hours; P2: < 8 hours |
| **Mean Time to Recover (MTTR)** | Time from incident declaration to confirmed service restoration and closure | P1: < 24 hours; P2: < 72 hours |
| **SLA Adherence** | Percentage of incidents where notification and response SLAs were met | ≥ 95% |
| **Regulatory Notification Timeliness** | Percentage of notifiable breaches where regulatory notification was submitted within the required window | 100% |
| **PIR Completion Rate** | Percentage of P1/P2 incidents with PIR completed within 5 business days | ≥ 95% |
| **Repeat Incidents** | Number of incidents sharing the same root cause as a prior incident in the past 12 months | Target: 0 for P1/P2 root causes |

---

## 11. Framework alignment

| Control Area | ISO/IEC 27035-1:2023 | ISO/IEC 27035-2:2023 | ISO/IEC 27035-3:2020 | NIST SP 800-61 Rev. 3 | ISO/IEC 27001:2022 | COBIT 2019 | CSA CCM v4.1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Incident management policy and planning | Clause 5.2 | Clauses 4 to 11 | N/A | §2.3, §3.1 | A.5.24 | DSS02.01 | SEF-01, SEF-03 |
| Detection and reporting | Clause 5.3 | N/A | Clauses 7, 8 and 12 | §3.2 | A.6.8 | DSS02.02 | SEF-06 |
| Triage and classification | Clause 5.4 | Clause 6.5 | Clauses 9 and 10 | §3.2 (RS.MA-02, RS.MA-03, RS.MA-04) | A.5.25 | DSS02.02 | SEF-06 |
| Incident command and IR partner engagement | Clauses 4.5.3 and 5.5 | Clauses 7.3 and 8.3 | N/A | §3.2 (RS.MA-01) | A.5.24, A.5.26 | DSS02.04 | SEF-07 |
| Containment and evidence preservation | Clause 5.5 | N/A | Clause 11.2 | §3.2 (RS.MI-01, RS.AN-06, RS.AN-07) | A.5.26 | DSS02.04 | SEF-07, SEF-09 |
| Eradication and recovery | Clause 5.5 | N/A | Clauses 11.3 and 11.4 | §3.2 (RS.MI-02, RS.MA-05, RC.RP-01, RC.RP-02, RC.RP-03, RC.RP-04, RC.RP-05) | A.5.26 | DSS02.05 | SEF-07 |
| Regulatory notification | Clause 5.5 j), l) | N/A | Clause 12.3 | §3.2 (RS.CO-02) | A.5.5 | MEA03.01, MEA03.02 | SEF-08 |
| Post-incident review | Clause 5.6 | Clause 12 | N/A | §3.1 | A.5.27 | DSS02.06 | SEF-07, SEF-09 |
| Evidence handling | Clauses 5.3 d), i); 5.4 i), l); 5.5 f), j), m) | N/A | Clause 10.6 | §3.2 (RS.AN-06, RS.AN-07) | A.5.28 | DSS02.04 | SEF-09 |
| Incident response metrics | Clause 5.6 | Clause 12.1 | N/A | §3.1 | Clause 9.1 | MEA01.02, MEA01.03, MEA01.04 | SEF-05 |

Beyond the incident-lifecycle mappings above, this procedure aligns with NIST SP 800-184 (Guide for Cybersecurity Event Recovery) for the recovery phase, and with NIST SP 800-86 (Guide to Integrating Forensic Techniques into Incident Response) and ISO/IEC 27037:2012 (Guidelines for identification, collection, acquisition and preservation of digital evidence) for evidence handling and digital forensics. Where the IR partner or another organization takes part in the response, the procedure also draws on ISO/IEC 27035-4:2024 (Part 4: Coordination), Clauses 4.3.2 and 5.5, as guidance for coordinating with that organization; the standard recommends defining each participating party's roles and responsibilities and identifying which organization leads the response.

**Canadian federal public sector.** Where the adopter is a Government of Canada (GC) organization (see [`compliance/public-sector/annex-canada-public-sector-requirements.md`](../compliance/public-sector/annex-canada-public-sector-requirements.md)), the following held texts bear on this procedure. Each is cited at the edition held, and its currency is to be confirmed upstream before reliance. Plans and guidance are cited as such, not as statutory duties.

- **Policy on Government Security** (held text: in effect since 1 July 2019, amended effective 6 January 2025). It makes the deputy head responsible for ensuring that security incidents and other security events are assessed, investigated, documented, acted on and reported to the appropriate authority and to affected stakeholders (4.1.7). The Policy, and the Directive below, apply to the departments and entities that section 6.1 of the Policy names, unless a specific act, regulation or order in council excludes them.
- **Directive on Security Management** (held text: in effect since 1 July 2019). It makes senior officials responsible for establishing processes to monitor, respond to and report threats, vulnerabilities, security incidents and other security events in their area of responsibility (4.2.8). Its mandatory procedures for security event management control direct the department, among other duties, to designate an official departmental contact for government-wide communications (G.2.2.2), to test its security event management processes (G.2.2.6), to report events that affect or may affect government-wide preparedness, response or recovery to the appropriate lead security agency or central agency (G.2.3.2), to report all suspected criminal activity to the appropriate law enforcement authority, with all relevant documents, materials and details and under protocols that preserve evidence (G.2.3.3), to inform other departments and stakeholders, including suppliers and other partners, when there is reason to believe that an event came from them or could affect them (G.2.3.4), and to communicate the results of post-event analysis to the appropriate lead security agency or central agency, as applicable and based on the severity and scope of the event (G.2.6.1). Such reports and information go only to authorized users who are security-screened at the appropriate level and need them, by means that protect them, and only as the laws, policies and other obligations that apply allow (G.2.3.1).
- **GC Cyber Security Event Management Plan (GC CSEMP)** (held text: date modified 2026-05-20). It states that GC organizations must report all cyber security incidents to the Canadian Centre for Cyber Security (Cyber Centre), and that departments are expected to report within its Table 2-1 timeframes: an initial report as soon as possible and not more than 1 hour after initial detection, and a detailed report within 24 hours after detection, which should include likely or potential business impact where possible (§2.3.1.2). For an incident that affects a service of an internal enterprise service organization, the organization that detects it first reports it; if that is a department that uses the service, it also tells the service organization, and if it is the service organization, it also informs the affected departments and agencies (§2.3.1.2). Departments are also to notify the Cyber Centre immediately of any potential cyber events that may affect GC information systems (Table C-5). The plan also expects departments to report cyber incidents to the police of jurisdiction (§2.3.1.3), states that departments remain accountable for ensuring that security and privacy incidents involving third-party suppliers are identified, escalated and reported (§2.3.1.5), and sets four GC response levels, from a departmental response to an emergency (crisis) response, which the Office of the Chief Information Officer of the Treasury Board of Canada Secretariat and the Cyber Centre declare after their initial assessment (§2.3.2 and §2.3.2.1), except Level 4, whose declaration they may recommend to Public Safety (Table 2-2; see also Table F-1). These timeframes run alongside the severity clocks in section 3 and the regulatory clocks in section 6; they do not replace either.
- **CCCS Developing Your Incident Response Plan (ITSAP.40.003)** (held text: January 2026, awareness series). This is advisory guidance. It lists nine preparation steps for an incident response plan, the last being exercises to test the plan and the response (Main steps in your incident response plan, Preparation, steps 1 to 9), and advises testing, revisiting and revising the plan annually.
- **CCCS Baseline Cyber Security Controls for Small and Medium Organizations V1.2** (held text: February 2020). Its incident-response controls say that organizations should have a basic plan for responding to incidents of varying severity, including what to do about incidents that they cannot manage on their own (BC.1.1), and a written incident response plan that names who handles incidents and holds contact information for external parties, stakeholders and regulators, with an up-to-date hard copy available for when soft copies are not (BC.1.2), and should consider cyber security insurance that covers incident response and recovery or give a rationale for not buying it (BC.1.3).

The Directive on Security Management's Appendix I, Standard on Security Event Reporting, to which its G.2.3 refers, is not held in the reference base; confirm its reporting requirements against the official text before relying on them. <!-- ref-absence: Standard on Security Event Reporting --> The intake pointer for federal reporting is in [`resilience/procedure-security-incident-reporting-and-escalation.md`](../resilience/procedure-security-incident-reporting-and-escalation.md), and the treatment of incidents involving personal information is in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §12.

---

## Licence

This document is released under the **CC BY-SA 4.0** licence. See [`LICENSE`](../LICENSE) in the repository root.

---

**End of Document**
