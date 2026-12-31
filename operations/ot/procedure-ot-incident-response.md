# OT Incident Response Procedure

**Document Title:** OT Incident Response Procedure\
**Document Type:** Procedure\
**Version:** 3.3.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`operations/ot/README.md`](README.md), [`operations/ot/annex-ot-security-overview.md`](annex-ot-security-overview.md), [`operations/ot/standard-ot-ics-security.md`](standard-ot-ics-security.md), [`operations/ot/procedure-ot-change-management.md`](procedure-ot-change-management.md), [`operations/ot/annex-bms-overlay.md`](annex-bms-overlay.md), [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md), [`security/sop-incident-escalation-matrix.md`](../../security/sop-incident-escalation-matrix.md), [`resilience/procedure-cross-domain-incident-coordination.md`](../../resilience/procedure-cross-domain-incident-coordination.md), [`resilience/procedure-security-incident-reporting-and-escalation.md`](../../resilience/procedure-security-incident-reporting-and-escalation.md), [`resilience/standard-business-continuity-and-disaster-recovery.md`](../../resilience/standard-business-continuity-and-disaster-recovery.md), [`resilience/template-lessons-learned.md`](../../resilience/template-lessons-learned.md), [`risk/procedure-risk-register.md`](../../risk/procedure-risk-register.md), [`compliance/procedure-capa.md`](../../compliance/procedure-capa.md), [`compliance/annex-nis-2-implementation.md`](../../compliance/annex-nis-2-implementation.md), [`compliance/energy-and-utilities/annex-energy-and-utilities-sector-requirements.md`](../../compliance/energy-and-utilities/annex-energy-and-utilities-sector-requirements.md), [`governance/register-canonical-citations.md`](../../governance/register-canonical-citations.md), [`governance/register-glossary.md`](../../governance/register-glossary.md), [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../../privacy/procedure-data-protection-and-privacy-breach-response.md)\
**Classification:** Public\
**Category:** Operations: Operational Technology\
**Review Frequency:** Annual and following any material OT incident or change to IEC 62443 / NIST SP 800-82\
**Repository Path:** [`operations/ot/procedure-ot-incident-response.md`](procedure-ot-incident-response.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This procedure defines the operational sequence for responding to security incidents in Operational Technology (OT) environments. It extends the general security incident response procedure ([`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md)) with OT-specific considerations: safety-first decision-making, vendor coordination, longer recovery windows, and integration with safety management.

The procedure applies to any incident affecting an OT zone, conduit, or supporting infrastructure under the OT/ICS Security Standard ([`operations/ot/standard-ot-ics-security.md`](standard-ot-ics-security.md)). Where a cyber incident has potential safety consequences, this procedure governs the cyber response while the organization's safety-management procedure governs the safety response; the two run in parallel with the safety procedure taking precedence on any conflict.

---

## 2. Scope

### 2.1 In scope

- Confirmed or suspected cyber compromise of any OT zone, conduit, engineering workstation, HMI, historian, controller, SIS, or BMS asset.
- Unexpected behaviour in OT systems that may indicate compromise (anomalous process values, unexpected commands, configuration changes outside the change record, alarm flooding).
- Detected adversary presence in IT zones that have a conduit to any OT zone.
- OT vendor or integrator incidents (compromise of vendor systems, supply-chain incidents) where the vendor has access to or supplies systems for the organization's OT environment.
- Loss-of-view or loss-of-control events with potential cyber causation.

### 2.2 Out of scope

- Pure IT incidents with no OT conduit (governed by the base security incident response procedure).
- Process-safety incidents with no cyber causation suspected (governed by the safety-management procedure, with this procedure invoked only if cyber causation becomes a hypothesis during investigation).
- Physical-security incidents at OT facilities without cyber overlap (governed by physical-security and facility-management procedures).

### 2.3 Precedence

Where this procedure conflicts with the safety-management procedure, the safety procedure takes precedence. Where it conflicts with sector-regulator-mandated reporting timelines (NERC CIP, NIS 2 Article 23 reporting, sector-specific), the regulator timeline takes precedence.

---

## 3. Guiding principles

The following principles apply throughout the procedure and override individual step instructions where a conflict arises.

### 3.1 Safety first

If at any time during response the responder believes that continuing a containment, eradication, or recovery action could create a safety hazard, the action is paused immediately and escalated to the Process Safety Engineer. Production-safety risk is not exchanged for cyber-containment speed.

### 3.2 Availability constraints

OT systems often cannot be taken offline for forensic preservation in the way IT systems can. Forensic actions must be planned to minimize production disruption. Where preservation conflicts with availability, the OT Security Lead documents the decision and the trade-off accepted.

### 3.3 Vendor coordination

Many OT systems are vendor-controlled. Vendor involvement is often mandatory for diagnostic access and recovery. Vendor coordination must begin early, ideally at first triage, not at the recovery stage.

### 3.4 Evidence preservation

Volatile OT evidence (memory state of controllers, transient communications, alarm queues) is lost rapidly. Where lawful and operationally feasible, preserve volatile evidence before issuing containment commands that may alter system state.

### 3.5 No silent remediation

Operators, engineers, or vendors who observe suspected compromise must report rather than attempt silent fix. The procedure depends on early reporting.

---

## 4. Roles

| Role | OT incident responsibility |
| --- | --- |
| **Incident Commander (CISO or a delegate appointed in writing; for a P1, the CIO or CISO unless delegated in writing, per [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §2.2)** | Overall response leadership; authorizes declaration, escalation, containment actions with production impact, and recovery sign-off. |
| **OT Security Lead** | OT-specific triage and technical response; primary interface to the IT SOC and to Control System Engineers. Reports to Incident Commander. |
| **Plant Manager / Operations Director** | Accountable for production state during the incident; authorizes any production-impacting containment action; coordinates manual fallback if invoked. |
| **Process Safety Engineer** | Accountable for safety state; authorizes any action that could affect safety-instrumented functions; consulted on every containment action affecting SIS or shared SIS/BPCS infrastructure. |
| **Control System Engineer** | Executes technical actions on OT systems under direction from OT Security Lead; provides system-state information; coordinates with vendor. |
| **IT Security Operations Centre (SOC)** | Provides initial detection and triage; correlates OT alerts with IT-side telemetry; supports forensics on IT-side conduit endpoints. |
| **Vendor Liaison** | OT vendor or integrator point-of-contact; coordinates vendor diagnostic and recovery activity per the standard's vendor remote-access controls. |
| **Communications Owner** | Manages internal and external communications including regulatory notifications, except the personal data breach notifications, for which [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../../privacy/procedure-data-protection-and-privacy-breach-response.md) §2.1 and §2.3 set who decides and who sends. For every other notification for the same incident, see section 11.2. |
| **Legal Counsel** | Advises on regulatory notification obligations, evidence handling, vendor contractual cooperation. |
| **External IR Partner** | Engaged by the CISO for P1 incidents ([`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §2.1); the Incident Commander says whether specialist OT-IR capability is needed. |

---

## 5. Severity classification

OT incident severity uses the severity levels and criteria in [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §3.1 as a floor, and the OT-specific triggers below add to them. An OT case is never classified lower than those criteria would classify it. Where a case meets the criteria of more than one level, under those criteria or the triggers below, the more severe level applies.

| Severity | OT-specific trigger criteria |
| --- | --- |
| **P1: Critical** | Confirmed adversary presence in a production OT zone. Compromise of a SIS or potential to affect safety. Loss-of-view or loss-of-control on a production process. Cyber-related production outage of a critical site. Confirmed compromise in an OT DMZ. |
| **P2: High** | Suspected adversary presence in a production OT zone. Anomalous control commands not attributable to scheduled changes. Cyber compromise of an OT vendor with active access. Compromise of an engineering workstation with no evidence of further movement (P1 where any base P1 criterion is met, for example privileged credential compromise). Loss-of-view or loss-of-control on a non-critical process. |
| **P3: Medium** | Unauthorized configuration change detected post-event. Failed authentication storm against an OT identity surface. Policy violation (for example, unsanctioned removable media use) with no compromise evidence. |
| **P4: Low** | Single suspicious event without corroboration. |

An incident in a building management system (BMS) that may affect fire protection or life safety is P1 by default ([Building Management Systems Overlay](annex-bms-overlay.md)).

Classification is initial; severity is re-evaluated at each phase of the procedure.

---

## 6. Phase 1: Detection and triage

### 6.1 Detection sources

OT incidents may be detected through:

- SIEM alerts on OT-aware telemetry (per the OT/ICS Security Standard section 10).
- Plant operator reports of unexpected behaviour (alarm flooding, unexplained setpoint changes, HMI display anomalies).
- Control System Engineer reports of configuration drift or unexplained changes.
- Vendor notification of a relevant vulnerability or vendor-side compromise.
- External threat intelligence indicating a campaign relevant to the OT environment.
- Regulator or sector-coordinator (for example, E-ISAC for North American electricity) notification.

### 6.2 Initial triage

6.2.1 Within 15 minutes of detection of a candidate OT incident (the Detection timestamp defined in [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §4.3; for a report from a party outside the SOC, the time the SOC received it. That party reports to the IT SOC immediately, and the time it first noticed the activity is recorded as evidence), the IT SOC or detecting party:

- Records the detection in the incident-tracking system.
- Assigns an initial severity using the criteria in section 5.
- Notifies the OT Security Lead and, where the alert cannot be resolved in that time and shows production-impacting indicators, the Plant Manager too (section 10.1.3 of the [OT/ICS Security Standard](standard-ot-ics-security.md)).
- For a P1, notifies the Incident Commander, CISO and CIO immediately, per [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §3.1.
- Where a law or a sector rule may require a report, whatever the severity and also when this shows only later, tells the Communications Owner, the CISO, and Legal Counsel at once. If the Communications Owner or the CISO does not answer and a limit in hours may apply, calls the deputy whom that role has named in advance at once, at night and on weekends too (section 11.2.1).

6.2.2 The OT Security Lead within 30 minutes of notification:

- Confirms or revises severity (a downgrade from P1 needs the Incident Commander's approval after consulting the appropriate roles, per [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §3.2).
- Notifies the Plant Manager of the affected facility, unless the SOC has already done so under 6.2.1.
- For P2 incidents, notifies the Incident Commander and the CISO, per [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §3.1.
- Where the severity is revised to P1, from any level, notifies the Incident Commander, CISO and CIO immediately, per [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §3.1 (an initial P1 is notified under 6.2.1).
- For incidents affecting safety-instrumented systems or with potential safety consequence, notifies the Process Safety Engineer immediately regardless of severity.

### 6.3 Initial situational awareness

Within the first hour of confirmed incident classification, the OT Security Lead determines:

- Which OT zones and conduits are affected.
- Whether SIS or other safety-critical functions are involved.
- Whether the production process is currently controllable (loss-of-view / loss-of-control assessment).
- Whether the suspected vector is internal, vendor-related, or supply-chain-related.
- What vendor coordination is likely to be required.

This situational awareness drives the containment plan in Phase 2.

---

## 7. Phase 2: Containment

### 7.1 Containment decision framework

Containment actions in OT carry production-impact risk that does not arise in IT. The Incident Commander, OT Security Lead, Plant Manager, and (where safety is implicated) Process Safety Engineer must jointly decide between containment options. In an attack, there are two exceptions: a step on the signed plant list (section 7.5) and, under section 2.2 of [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md), the milder cut and the cut of a system, or the disabling of a stolen administrator or service account, that is not part of safety or care. For both exceptions, the Incident Commander's and the Plant Manager's authorizations in section 4 are not needed either; section 7.2 always applies.

| Option | When appropriate | Trade-offs |
| --- | --- | --- |
| **Isolate at conduit** | Adversary movement contained; production continues on isolated zone. | May lose IT-side visibility into OT state; vendor remote access may be impacted. |
| **Block specific protocols or commands** | Adversary technique is protocol-specific; broader connectivity acceptable. | Requires protocol-aware enforcement; legitimate traffic may be inadvertently blocked. |
| **Revoke compromised credentials** | Identity-based compromise. | Active operator sessions may be terminated; production handover required. |
| **Move to manual control** | Confidence that automated control is compromised; manual fallback exists. | Production rate typically reduced; safety review required before invoking. |
| **Controlled shutdown** | Continued operation would create unsafe condition or unacceptable adversary persistence. | Production loss; restart costs; safety-sequence compliance required. |
| **Take no immediate action; monitor closely** | Containment risk exceeds incident risk in the short term; need for evidence preservation. | Adversary may progress; requires intensive monitoring. |

### 7.2 Safety-instrumented system containment

7.2.1 Any containment action affecting SIS or shared SIS/BPCS infrastructure requires explicit Process Safety Engineer approval before execution.

7.2.2 SIS bypass conditions detected during the incident are documented and reported in safety-management channels in addition to the security incident record.

7.2.3 In a building, a containment action that could affect the transmission of a fire alarm, the signals for an evacuation, or the emergency lighting is not permitted without explicit authorization from facilities management and, where required, from the authority for fire protection (the Authority Having Jurisdiction, AHJ). For any containment action that affects fire protection or life safety, the Facilities Manager and, where local rules require it, the AHJ are notified (section 4.1 of the [Building Management Systems Overlay](annex-bms-overlay.md)).

### 7.3 Vendor remote-access containment

7.3.1 On declaration of any P1 or P2 incident, vendor remote-access sessions to the affected zones are terminated and re-establishment is prohibited until the Incident Commander approves resumption and the OT Security Lead and the affected Plant Manager have approved the access under section 7.4.1 of the [OT/ICS Security Standard](standard-ot-ics-security.md). This rule also holds in recovery (section 9.2.1, item 5). A session on which safety or care depends, or may depend, ends only under Case B in section 2.2 of [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md).

7.3.2 Vendor remote-access logs covering the period of suspected compromise are preserved before terminating sessions where possible.

### 7.4 Evidence preservation during containment

7.4.1 Before issuing containment commands that may alter OT state, the Control System Engineer attempts (where lawful and operationally safe) to:

- Capture controller state dumps using vendor-supported methods.
- Capture HMI screen state.
- Capture network-traffic snapshots from conduit boundaries.
- Document the alarm queue contents.

7.4.2 Where preservation and containment conflict on time, the Incident Commander decides, by the rule in section 5.1 of [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md): containment goes first only where waiting would let serious harm go on, and the log says what evidence is missing. The decision is documented in the incident record. The exceptions in section 7.1 do not wait for this capture.

7.4.3 Evidence is stored per the records retention standard ([`governance/standard-records-retention-and-destruction.md`](../../governance/standard-records-retention-and-destruction.md)) with longer retention for safety-implicated incidents per applicable safety regulation.

### 7.5 Plant list: steps agreed in advance for an attack

7.5.1 In an attack, the SOC lead on duty may take a step on the signed plant list without the joint decision in section 7.1. The signatures on the list give the approvals that sections 4 and 7.1 require, for that step only. A step that is not on the list still needs the joint decision, apart from the other exception in section 7.1.

7.5.2 The plant list:

- names each piece of equipment one by one, with the step that may be taken, the compensating control in place that keeps people from harm, the way back, and who carries out the way back;
- names the states of the plant in which the step may not be taken, and the visible sign by which the SOC lead confirms the state. A step without such a sign is not listed;
- says for each workstation whether it shows the operators the process, even if it looks like an ordinary one;
- holds no step that affects a safety-instrumented system: section 7.2 always applies there;
- is signed by the Plant Manager and, where a step can affect safety, by the Process Safety Engineer. A signature ends when the signer leaves the role;
- has an end date. An expired list counts as no list;
- is also kept as a copy outside the network.

7.5.3 The plant can strike a step from the list at once, at any time, and tells the SOC lead on duty, who strikes it on every copy that the SOC holds.

7.5.4 Before taking a step, the SOC lead tries the control room first. If the control room says no, the step is not taken. If nobody there answers, the SOC lead takes the step only after confirming the state of the plant by the sign on the list. The OT Security Lead reviews each use within 24 hours.

---

## 8. Phase 3: Eradication

### 8.1 Adversary removal

8.1.1 Eradication of adversary presence from OT zones must be planned with vendor involvement where the affected components are vendor-controlled. Direct unilateral remediation on vendor-controlled systems risks voiding support contracts and may introduce safety hazard.

8.1.2 Before any eradication or cleanup under 8.1.1 or this clause that would alter an original component or its storage, apply the hold and investigation safeguard in 8.1.3, including its check and release requirements. Where preservation is required, keep the original unaltered and perform eradication or cleanup on replacement infrastructure. The safety precedence in §2.3 and §3.1 and the safety exception in 8.1.3 continue to apply.

Eradication actions must consider:

- Whether compromised firmware on PLCs, controllers, or RTUs requires re-flashing from known-good images, subject to 8.1.3.
- Whether configuration of engineering workstations, HMIs, and historians requires rebuild from baselines, subject to 8.1.3.
- Whether credentials (operator, engineer, service-account, vendor) need rotation.
- Whether network controls (firewall rules, segmentation policies) need tightening to prevent recurrence.

8.1.3 Before re-flashing, rebuilding, reimaging or wiping a component, confirm that no legal hold or investigation applies to it, its user, or its data, using the two-part confirmation in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 2. A check of the GRC platform and Records Register confirms only whether a hold is recorded. Under that rule, Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2) confirms whether an investigation under [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) treats the component, its user, or its data as evidence. Only Legal Counsel confirms whether an investigation by an external authority treats the component, its user, or its data as evidence, and whether a hold is required but not yet recorded. Where a legal hold or investigation applies, or that status cannot be confirmed, keep the original component and its storage unaltered in custody until Legal Counsel, in writing, releases or narrows the hold under [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 rule 8. For an investigation without a legal hold, that release is Legal Counsel's written confirmation that the investigation no longer treats the component or its contents as evidence. A forensic image or controller state dump does not substitute for keeping the original. Restore service on replacement hardware, a spare controller, or a new instance loaded from known-good images; never re-flash, rebuild, reimage or wipe the held original in place. Evidence capture otherwise follows [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §5.2 and §8.1. This clause does not override the safety precedence in §2.3 and §3.1. Where safety requires restoring a held component, such as a controller, in place, the safety-management procedure governs, Legal Counsel is notified at once, and the decision is documented in the incident record.

### 8.2 Verification before recovery

8.2.1 Before exiting eradication, the OT Security Lead verifies:

- No indicators of compromise remain in the affected zones (forensic verification).
- All credentials with potential exposure have been rotated.
- All vendor remote-access paths used during the incident have been disabled or re-secured.
- Configuration baselines have been restored on affected hosts.
- Detection coverage for the observed adversary techniques has been added or tuned.

8.2.2 For SIS-affecting incidents, additional verification by the Process Safety Engineer is required before any safety function is returned to service.

---

## 9. Phase 4: Recovery

### 9.1 Recovery decision authority

9.1.1 Recovery of production OT systems to service requires Incident Commander approval. For incidents affecting safety, joint approval by Incident Commander and Process Safety Engineer is required.

9.1.2 The Plant Manager confirms operational readiness for recovery (manual-control handover completed, recovery procedures rehearsed, operators briefed).

### 9.2 Recovery procedure

9.2.1 Recovery proceeds in a sequence that minimizes safety risk:

1. Verify SIS functions are operational and uncompromised.
2. Verify monitoring and alerting are restored.
3. Verify control system integrity (configuration match to known-good baselines).
4. Restore communications conduits in a controlled sequence.
5. Restore vendor remote access only after the approvals in section 7.3.1, the explicit approval of the Incident Commander among them, and with re-secured access controls.
6. Re-enable automated control on a phased basis with manual oversight initially.
7. Confirm process stability for a defined observation period before declaring full recovery.

9.2.2 The recovery sequence is documented in the incident record. Any deviation from the sequence requires Incident Commander approval.

### 9.3 Recovery time expectations

9.3.1 OT recovery is typically longer than IT recovery for the same severity class. Recovery objectives accepted for planning purposes:

| OT scenario | Indicative recovery window |
| --- | --- |
| Engineering workstation rebuild from baseline | Hours |
| HMI rebuild and reconfiguration | Hours to a day |
| Controller firmware re-flash (vendor coordination required) | Days |
| Multi-site OT compromise (full recovery) | Days to weeks |
| SIS-implicated incident (with safety-engineering re-verification) | Days minimum |

These windows are indicative; the resilience domain's BC/DR standard ([`resilience/standard-business-continuity-and-disaster-recovery.md`](../../resilience/standard-business-continuity-and-disaster-recovery.md)) governs: the recovery time and recovery point objectives set for each critical service under its section 2.2 are the binding ones.

---

## 10. Phase 5: Post-incident

### 10.1 Lessons learned

10.1.1 The Incident Commander convenes a lessons-learned review, for P1 and P2 within 5 business days and for P3 within 10 business days of incident closure (section 7.1 of [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md)), and in any case no later than 10 business days after recovery, using the template at [`resilience/template-lessons-learned.md`](../../resilience/template-lessons-learned.md). The review must include the OT Security Lead, Plant Manager, Process Safety Engineer, Control System Engineer involved, IT SOC analyst lead, and Vendor Liaison.

10.1.2 The review specifically considers:

- Detection: was the incident detected at the earliest possible point?
- Triage: was severity classified correctly?
- Decisions: were containment and recovery decisions documented with rationale?
- Coordination: did the OT, IT, safety, and vendor teams coordinate effectively?
- Outcome: was production restored safely and within objective windows?
- Standards: do any controls in [`operations/ot/standard-ot-ics-security.md`](standard-ot-ics-security.md) need revision in light of the incident?

10.1.3 The review's output feeds into the CAPA register ([`compliance/procedure-capa.md`](../../compliance/procedure-capa.md)) for tracked remediation actions and into the enterprise risk register ([`risk/procedure-risk-register.md`](../../risk/procedure-risk-register.md)) for residual risk re-assessment.

### 10.2 Safety review integration

10.2.1 Where the incident had or could have had safety consequences, the lessons-learned output also feeds into the next scheduled HAZOP and LOPA reviews for the affected process. Cyber threat vectors identified become initiating events in the safety analysis.

10.2.2 SIS modifications identified as necessary follow the safety-management change-control process in addition to the [OT Change Management Procedure](procedure-ot-change-management.md) (its sections 2.3 and 5.5); the safety process takes precedence on any conflict.

10.2.3 A change made as an emergency change during the incident is recorded when it is made, and the OT-CAB reviews it within 5 business days (section 5.3 of the same procedure).

### 10.3 Standards and library updates

10.3.1 Where the incident demonstrates that a library standard, procedure, or guideline requires update, the Document Owner of the affected artefact files an issue and proposes a revision.

10.3.2 Glossary, canonical-citations, or coverage-gap register updates triggered by the incident are filed at the same time.

### 10.4 Exercises and upkeep of the plan

10.4.1 This procedure is exercised at least once a year as part of the joint exercises that the [Cross-Domain Incident Coordination Procedure](../../resilience/procedure-cross-domain-incident-coordination.md) requires (its section "Joint exercises"), wherever the organization operates OT.

10.4.2 A Responsible Entity under NERC CIP-008 has further duties for its high and medium impact systems. In the words of CIP-008-7.1, it tests its plan at least once every 15 calendar months (Requirement R2, Part 2.1). No later than 90 calendar days after a test or an actual reportable incident, it documents the lessons learned or that there are none, updates the plan with them, and notifies each person or group with a defined role in it (Part 3.1). No later than 60 calendar days after a change of roles or technology that it determines would affect its ability to carry out the plan, it updates the plan and notifies the same people (Part 3.2). Its plan also holds the criteria for an attempt to compromise (Part 1.2.1).

---

## 11. Communications

### 11.1 Internal communications

11.1.1 Internal communications during OT incidents are governed by the cross-domain incident coordination procedure ([`resilience/procedure-cross-domain-incident-coordination.md`](../../resilience/procedure-cross-domain-incident-coordination.md)). OT-specific additions:

- Plant operations leadership is notified at incident declaration regardless of severity.
- Safety management is notified within 1 hour for any SIS-implicated or safety-consequential incident.
- Executive leadership is notified for P1 and P2 incidents per the incident escalation matrix ([`security/sop-incident-escalation-matrix.md`](../../security/sop-incident-escalation-matrix.md)).

11.1.2 No public-facing statement about an OT incident is issued until the CEO has approved it, after advice from Legal Counsel. The Communications Owner prepares and issues it.

### 11.2 External communications

11.2.1 Regulatory reporting obligations vary by jurisdiction and sector. The Communications Owner and Legal Counsel determine applicability and timing for each incident. Where a law sets a limit in hours, a lawyer is on call day and night, and the report goes out before the limit ends even without an answer ([`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §6.2 step 2); here, the Communications Owner, or the deputy named in advance, who can be reached at night and on weekends too, sends it, unless this section or section 4 names somebody else. In a joint incident, for example in a plant and in office IT, the CISO or the CISO's deputy sends it instead (Legal Lead row in section "Joint command structure" of the [Cross-Domain Incident Coordination Procedure](../../resilience/procedure-cross-domain-incident-coordination.md)). Personal data breach notifications follow the Communications Owner row in section 4. The Communications Owner and Legal Counsel keep every other notification for the same incident, such as the NIS 2 Article 23 report below, except a China Cybersecurity Law report, or a report on an incident in the provision of data abroad, where the incident involves no personal data, which the CISO makes ([`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md) §§6.1 and 6.2). Common OT reporting obligations and related guidance:

- **NERC Reliability Standards, including CIP** (North American electricity): EOP-004-4 event reporting; CIP-008 cyber security incidents. Under EOP-004-4, a Responsible Entity has an event reporting plan (Requirement R1). It reports each event of Attachment 1 to the organizations named in that plan **within 24 hours** after it recognizes that the event meets the threshold, or by the end of its next business day (4 p.m. local time) if that is later (Requirement R2). Examples from Attachment 1: damage to its facility from actual or suspected intentional human action, a suspicious device or activity at its facility, and complete loss of monitoring or control capability at a staffed control centre for 30 continuous minutes or more. Which entity reports which event is set there. Under CIP-008, a Responsible Entity must notify the E-ISAC and, if subject to the jurisdiction of the United States, CISA, unless prohibited by law: **within one hour** after it determines that there is a Reportable Cyber Security Incident, and by the end of the next calendar day after it determines that an incident was an attempt to compromise an applicable system. It sends updates within seven calendar days after it determines that there is new or changed information on the functional impact, the attack vector, or the level of intrusion (CIP-008-7.1, Requirement R4, Parts 4.1 to 4.3). The entity checks which version of each standard is in force for it.
- **EU NIS 2** (essential or important entities subject to Article 23): Entities must submit to the CSIRT or, where applicable, the competent authority: early warning without undue delay and in any event within 24 hours of becoming aware of the significant incident, incident notification with an initial assessment without undue delay and in any event within 72 hours of becoming aware of the significant incident, except that a trust service provider must notify without undue delay and in any event within 24 hours of becoming aware of significant incidents that have an impact on the provision of its trust services (Article 23(4), second subparagraph), an intermediate report on relevant status updates upon request of a CSIRT or, where applicable, the competent authority (Article 23(4)(c)), final report within one month after submission of the incident notification (or, where the incident is still ongoing at that point, a progress report then and the final report within one month of handling, Art 23(4)(e)) per the NIS 2 implementation annex ([`compliance/annex-nis-2-implementation.md`](../../compliance/annex-nis-2-implementation.md)). That annex also says when an incident is significant (Article 23(3)), and when the entity tells the recipients of its services: of a significant incident that is likely to affect the service, and, for a significant cyber threat, which measures they can take (Article 23(1) and (2)).
- **EU critical entities** (Directive (EU) 2022/2557, Article 15, as national law sets it): notify the competent authority without undue delay of an incident that significantly disrupts, or may significantly disrupt, an essential service; unless operationally unable to do so, the first notice goes no later than 24 hours after becoming aware of the incident, followed, where relevant, by a detailed report no later than one month after that. This duty does not apply to critical entities in banking, financial market infrastructure, and digital infrastructure, unless national law provides otherwise (Article 8).
- **Sector-specific transport requirements and guidance**: TSA pipeline directives (US; the reference base holds SD Pipeline-2021-01G, effective January 16, 2026 through January 15, 2027, and SD Pipeline-2021-02G, effective May 3, 2026 through May 2, 2027; covered owner/operators confirm applicability against the directives; under SD Pipeline-2021-01G, Section II.C, they report a cybersecurity incident to CISA as soon as practicable, but no later than 72 hours after they identify it, and send information that was still missing within 24 hours of it becoming available), maritime cyber risk management guidance (IMO MSC-FAL.1/Circ.3/Rev.4: high-level recommendations, Annex paragraph 1.1; it sets no reporting time frame of its own, and its Respond functional element calls for reporting incidents to necessary parties within required time frames as defined by the Administration, Annex paragraph 3.5), aviation cybersecurity guidance (the non-binding ICAO Aviation Cybersecurity Strategy, October 2019).
- **Privacy regulators**: where the OT incident affects personal data (operator credentials, employee records on engineering workstations) per the privacy breach response procedure ([`privacy/procedure-data-protection-and-privacy-breach-response.md`](../../privacy/procedure-data-protection-and-privacy-breach-response.md)).

11.2.2 Reporting to the E-ISAC is mandatory for a Responsible Entity in the cases and the times in the NERC bullet of 11.2.1. Other reports to a sector coordinator (WaterISAC for US water sector; equivalent ISACs by sector) are voluntary but encouraged and may be required by sector-specific obligations the adopter participates in.

### 11.3 Vendor communications

11.3.1 Vendor notification of incidents affecting their supplied systems is required per contractual obligations established in the OT/ICS Security Standard section 11.3.

11.3.2 Where the vendor itself is the source or vector (vendor system compromise, supply-chain incident), vendor incident response cooperation is invoked per contract.

---

## 12. Forensics in OT

### 12.1 Constraints

OT forensics operates under constraints that do not apply to IT forensics:

- **Production cannot generally be paused for imaging.** Forensic capture must be planned to occur within available maintenance windows or on isolated representative systems.
- **Vendor-controlled systems may not permit deep forensic access** without vendor support. Vendor cooperation is part of the forensic plan.
- **Some OT components have no persistent storage to image.** Forensic evidence comes from network traffic captures, alarm-and-event logs, and configuration snapshots rather than disk images.
- **Volatile evidence is the rule, not the exception.** Capture is opportunistic; lost evidence is lost forever.

### 12.2 Acceptable forensic actions

12.2.1 Network-traffic capture at conduit boundaries is acceptable during incidents without operational impact.

12.2.2 Configuration snapshots of PLCs, HMIs, and engineering workstations using vendor-supported tools are acceptable without operational impact.

12.2.3 Memory or disk imaging of OT components that requires the component to be taken offline must be planned with Plant Manager approval and (for safety-critical components) Process Safety Engineer approval.

12.2.4 Where deep forensics requires sending components to a third-party laboratory, the vendor and the safety regulator (where applicable) must be consulted.

### 12.3 Chain of custody

12.3.1 OT forensic evidence is subject to the same chain-of-custody discipline as IT evidence per the base incident response procedure. The OT Security Lead is the custodian of OT-specific evidence.

12.3.2 Evidence retention duration is governed by the records retention standard with safety-regulation precedence where applicable.

---

## 13. Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| IEC 62443-2-1 | Establishing an IACS security programme | Incident management within IACS programme; IEC 62443-2-1 is not held in the reference base, so adopters confirm its current text directly <!-- ref-absence: IEC 62443-2-1 --> |
| NIST SP 800-82 Rev. 3 | Guide to Operational Technology (OT) Security | Incident handling guidance for OT |
| NIST SP 800-61 Rev. 3 | Incident Response Recommendations and Considerations for Cybersecurity Risk Management (CSF 2.0 Community Profile) | Rev. 3 reorganizes incident response around the six NIST CSF 2.0 Functions (Govern, Identify, Protect, Detect, Respond, Recover), retiring the previous preparation/detection/containment/eradication/post-incident life-cycle model; incident-handling recommendations for OT cybersecurity risk management |
| ISO/IEC 27035-1:2023, ISO/IEC 27035-2:2023 | Information security incident management | Broader incident management framework |
| ISO/IEC 27037:2012 | §6.1: Chain of custody; §6.8: Prioritizing collection and acquisition | Volatile-evidence prioritization before state-altering actions and chain of custody for OT forensic evidence |
| IEC 61511 | Functional safety: Safety instrumented systems for the process industry sector | Safety-management precedence on SIS-implicated incidents; IEC 61511 is not held in the reference base, so adopters confirm its current text directly <!-- ref-absence: IEC 61511 --> |
| NERC CIP-008 | Cyber security incident reporting and response planning | North American electricity reporting requirements |
| EU NIS 2 Directive | Article 23: Reporting obligations | EU essential and important entity reporting timelines |
| Security Directive Pipeline-2021-01 | Enhancing Pipeline Cybersecurity (SD Pipeline-2021-01G) | Owner/Operators of TSA-designated hazardous liquid and natural gas pipelines or liquefied natural gas facilities; held in the reference base, effective January 16, 2026 through January 15, 2027 |
| TSA Pipeline Security Directive | Pipeline Cybersecurity Mitigation Actions, Contingency Planning, and Testing (SD Pipeline-2021-02G) | Owner/Operators of TSA-designated hazardous liquid and natural gas pipelines or liquefied natural gas facilities; held in the reference base, effective May 3, 2026 through May 2, 2027 |
| IMO MSC-FAL.1/Circ.3/Rev.4 | Maritime cyber risk management | Maritime sector incident considerations |

---

**End of Document**
