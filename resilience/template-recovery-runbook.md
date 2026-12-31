# Recovery Runbook Template

**Document Title:** Recovery Runbook Template\
**Document Type:** Template\
**Version:** 1.4.0\
**Date:** 2026-12-31\
**Owner:** Resilience Owner\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`resilience/framework-business-continuity-and-resilience.md`](framework-business-continuity-and-resilience.md), [`resilience/standard-business-continuity-and-disaster-recovery.md`](standard-business-continuity-and-disaster-recovery.md), [`resilience/plan-it-disaster-recovery.md`](plan-it-disaster-recovery.md), [`resilience/procedure-backup-and-recovery.md`](procedure-backup-and-recovery.md), [`resilience/procedure-business-impact-analysis.md`](procedure-business-impact-analysis.md), [`resilience/procedure-continuity-and-recovery-testing.md`](procedure-continuity-and-recovery-testing.md), [`operations/procedure-change-management-and-configuration-control.md`](../operations/procedure-change-management-and-configuration-control.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`operations/framework-it-service-management.md`](../operations/framework-it-service-management.md), [`security/sop-incident-escalation-matrix.md`](../security/sop-incident-escalation-matrix.md), [`security/procedure-key-escrow-and-recovery.md`](../security/procedure-key-escrow-and-recovery.md), [`operations/standard-production-security-requirements.md`](../operations/standard-production-security-requirements.md), [`resilience/plan-business-continuity-and-crisis-management.md`](plan-business-continuity-and-crisis-management.md), [`resilience/plan-crisis-communication.md`](plan-crisis-communication.md)\
**Classification:** Public\
**Category:** Resilience\
**Review Frequency:** Annual and upon material change to the system, its dependencies, or its recovery objectives\
**Repository Path:** [`resilience/template-recovery-runbook.md`](template-recovery-runbook.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This template defines the structure of a recovery runbook for a single in-scope service, application, or platform. Each in-scope service has its own runbook instantiated from this template. The runbook is the authoritative operating document used by the recovery team during a degraded or failed state. It is not a strategy document; it is operational.

A populated runbook contains organization-specific system, supplier, and contact data and is sensitive operational material. This CC BY-SA 4.0 template intentionally contains no example values for any field.

---

## Scope

This template covers application and platform recovery from a degraded or failed state, returning the service to its declared recovery time and recovery point objectives. It does not cover:

1. Cross-system disaster recovery orchestration; that lives in [`resilience/plan-it-disaster-recovery.md`](plan-it-disaster-recovery.md).
2. Crisis-level governance; see [`resilience/plan-business-continuity-and-crisis-management.md`](plan-business-continuity-and-crisis-management.md).
3. Forensic preservation; the runbook integrates with the security incident response procedure where preservation is required.

---

## Runbook structure

Each runbook must include the following sections in this order.

### Section 1: System identification

| Field | Description |
| --- | --- |
| System name | Canonical name in the asset inventory |
| System owner role | Role accountable for the system |
| Service owner role | Role accountable for the customer-facing service this system supports |
| Criticality tier | Tier classification from the BIA |
| RTO | Recovery Time Objective (target time to restore service, measured from the point at which the disruption occurs) |
| RPO | Recovery Point Objective (maximum acceptable data loss measured in time) |
| MTD | Maximum Tolerable Disruption (this service's value from the BIA: the longest tolerable disruption before unacceptable impact) |
| Minimum service level | This service's minimum service level from the BIA (minimum operating capability during disruption) |
| Business acceptance criteria | Criteria on which the business accepts the recovered service, documented with this service's recovery objectives |
| Business impact summary | One paragraph describing the consequence of outage to customers, regulators, finances, safety |
| Runbook version | Version of this runbook |
| Approved by (role) and date | Role that approved this version of the runbook, and the date of approval |
| Last successful recovery test | Date and reference to the test record |

### Section 2: Dependencies

| Dependency type | Required content |
| --- | --- |
| Upstream systems | Systems this service consumes; per-dependency criticality and failure mode |
| Downstream systems | Systems that consume this service; per-consumer impact of outage |
| Third-party suppliers | Per-supplier service name, contract reference, contact path, SLA |
| Identity and access | Identity provider, secrets management, certificate authority |
| Data stores | Primary database, replicas, object storage, search indexes; per-store backup location |
| Network paths | VPN, private endpoints, egress gateways, DNS dependencies |
| Compute platform | Cloud provider, region, account or subscription, cluster |
| Monitoring and alerting | Dashboard URLs in internal use; alert routing |

### Section 3: Detection and declaration

| Field | Description |
| --- | --- |
| Detection signals | Specific alerts, thresholds, or external signals that indicate degradation or failure |
| Severity criteria | When to treat the event as P1, P2, P3 or P4: for an event within the criteria in section 3.1 of the [security incident response procedure](../security/procedure-security-incident-response.md), including a complete service outage caused or suspected to be caused by a security incident, on the severity levels in that section, with "security incident" in that outage trigger having the meaning that section "Incident severity levels" of the [incident escalation matrix](../security/sop-incident-escalation-matrix.md) gives it (the matrix paragraphs headed Meaning of "security incident" and Assessing whether an outage is security-related); for any other event, on the IT operations levels in sections "Service levels" and "1. Incident management" (under "Framework principles") of the [IT Service Management Framework](../operations/framework-it-service-management.md), as section 3.1 names them. As section 3.1 of the security incident response procedure states, a complete service outage caused or suspected to be caused by a security incident is a security P1, and any other complete service outage is an IT operations P1 handled under the IT Service Management Framework |
| Declaration authority | Role authorized to declare a recovery event |
| Declaration channel | Where the declaration is logged |
| Declaration time | Date and time the recovery event is declared, recorded separately from the time the disruption occurred; the RTO is measured from the disruption, not from declaration |
| Notification list | Roles to notify on declaration; expected notification times |

### Section 4: Pre-recovery checks

Before initiating recovery, confirm:

1. The event is confirmed as a real failure, not a false alarm.
2. The decision to recover (rather than wait, fail over, or roll back) has been made by the Declaration Authority. Where the recovery needs an Emergency change, which section 1 of the [change management procedure](../operations/procedure-change-management-and-configuration-control.md) defines as an unplanned change required to resolve or prevent a critical service outage or active security incident, and the change is to production infrastructure, applications, cloud configurations, network devices, security controls (identity, PAM, PKI, firewall), or operational data (the changes to which that procedure applies under its section "Scope" item 1), the change follows that procedure's section 4 emergency change process, including: the CIO or equivalent authorizes the change verbally or in writing, the change is implemented with all actions logged in real time, a retrospective CR is created in the ITSM platform within 4 hours of implementation, retrospective CAB review is held within 5 business days, any permanent configuration change resulting from the emergency change is submitted within 5 business days and classified per the change-type criteria in section 1 (a permanent change that meets the High-risk criteria is submitted as a High-risk change and carries CISO and CIO joint approval), and the CISO must be notified of the Emergency change within 1 hour of initiation. Under section 2.5 of that procedure, direct manual changes to production systems are prohibited except during declared incidents, and any manual change made during an incident must be codified in the IaC pipeline within 24 hours.
3. The hold and investigation safeguard in section "Phased recovery sequence" of the [IT disaster recovery plan](plan-it-disaster-recovery.md), which applies to every recovery under that plan whatever the trigger, including an isolated system failure, is applied: before any recovery step that rebuilds, reimages, re-flashes, wipes, restores over or otherwise overwrites the existing contents of a device or storage volume, the roles that safeguard names confirm, using the two-part confirmation it names, that no legal hold or investigation covers the device, its user, or its data. As that safeguard states, a check of the GRC platform and Records Register confirms only whether a hold is recorded; Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2) confirms whether an investigation under the [security incident response procedure](../security/procedure-security-incident-response.md) treats the device, its user, or its data as evidence; and only Legal Counsel confirms whether an investigation by an external authority treats the device, its user, or its data as evidence, and whether a hold is required but not yet recorded. Where a legal hold or investigation covers the device, or that status cannot be confirmed, the original device or storage volume is kept unaltered in custody until Legal Counsel releases or narrows the hold in writing as that safeguard sets out (for an investigation without a legal hold, that release is Legal Counsel's written confirmation that the investigation no longer treats the device or its contents as evidence), a forensic image does not substitute for keeping the original, and recovery proceeds onto replacement infrastructure (replacement hardware, a new instance, the recovery platform or restored copies), never over the held original. Where the recovery follows a security incident, §5.1 and §5.4 of the [security incident response procedure](../security/procedure-security-incident-response.md) also apply, and under its §5.1 evidence preservation takes priority over service recovery in the first hour.
4. The approval that the [change management procedure](../operations/procedure-change-management-and-configuration-control.md) asks for in this class of change is there. There is no waiver: for an Emergency change, item 2 applies, and the CAB reviews the change afterwards, within 5 business days; for a Normal or High-risk change, the approval, the CAB review included, comes before the start (sections 1 and 2.3 of that procedure).
5. Communication channels are open to customers, internal teams, and the regulator if applicable.

### Section 5: Recovery steps

Each step is concrete and reproducible. Steps are numbered, owned by a specific role, and have an expected outcome, a verification step, an expected duration, and an escalation path.

| Step | Action | Owner | Expected outcome | Verification | Expected duration | Escalation |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Concrete command or task | Role | What success looks like | How to verify | Time the step is expected to take | Role to escalate to, and the condition that triggers escalation (for example, the step is not completed within its expected duration, or fails) |
| 2 | ... | ... | ... | ... | ... | ... |

Steps include all of:

1. Pre-flight validation (credentials, access, target state of dependencies).
2. Stopping the failed service cleanly where possible.
3. Restoring data from the backup or replica chosen by the Declaration Authority. For a financial entity to which DORA Article 12 applies: when it restores backup data using its own systems, it uses ICT systems that are physically and logically segregated from the source ICT system, and that are securely protected from any unauthorized access or ICT corruption (Article 12(3)).
4. Bringing the service back online in the correct dependency order, outside production service, for validation in step 5 and the re-enabling of monitoring in step 6 before step 7 returns it to production service.
5. Validating data integrity post-restore.
6. Re-enabling monitoring and alerting.
7. Resuming customer traffic in a controlled manner (canary, ramp, full), only after the first two gates below are met; the third applies before normal operations resume.

The first two gates below precede step 7; the third applies before normal operations resume:

- No production system is restored to service until the conditions in section "Pre-conditions for service restoration" of the [IT disaster recovery plan](plan-it-disaster-recovery.md) are confirmed, as that section states.
- Where the recovery follows a security incident, §5.4 item 2 of the [security incident response procedure](../security/procedure-security-incident-response.md) applies before returning systems to production: the verification that all SIEM alert categories and monitoring rules are operational.
- Before normal operations resume, the CIO approves return to normal operations and the CISO approves the formal "Return to Normal Operations" sign-off, as section "Governance and accountability" of the [IT disaster recovery plan](plan-it-disaster-recovery.md) assigns; where the recovery follows a security incident, §5.4 item 4 of the [security incident response procedure](../security/procedure-security-incident-response.md) also applies: the formal sign-off from the roles that item names.

### Section 6: Validation

Recovery is not complete until validation passes. The runbook defines specific validation tests covering:

| Validation area | Required content |
| --- | --- |
| Functional smoke tests | Specific user journeys or API calls that demonstrate the service is operating |
| Data integrity tests | Specific queries or hashes that confirm data is consistent. For a financial entity to which DORA Article 12 applies: when it recovers from an ICT-related incident, it performs the necessary checks, including any multiple checks and reconciliations, so that the highest level of data integrity is maintained; it performs them also when it reconstructs data from external stakeholders, so that all data are consistent between systems (Article 12(7)) |
| Performance check | Response time, throughput, or capacity check against an acceptance threshold |
| Security check | Authentication, authorization, encryption-in-transit confirmation |
| Customer experience check | External monitor or canary user confirmation |

### Section 7: Communications

| Communication | Channel | Audience | Timing |
| --- | --- | --- | --- |
| Internal status updates | Operations channel | Internal responders | Every 30 minutes during active recovery |
| Customer notification | Status page; email if material | Customers | At declaration; at material milestones; at resolution |
| Regulator notification | Per regulator | Supervisory authority | Per the applicable regulatory window |
| Executive briefing | Email or call | Executive Sponsor | At declaration; hourly during P1 |
| Post-recovery report | Email | Recipients per incident report distribution | Within 5 business days of closure |

The cadence above is the recovery-runbook view of communications. Align message content, spokesperson designation, and the approval chain with [`plan-crisis-communication.md`](plan-crisis-communication.md) (the organization's authoritative crisis-communications plan) so the runbook and the crisis-communication plan do not drift.

### Section 8: Rollback

If recovery fails or introduces a worse state, the rollback procedure restores the prior degraded state cleanly.

1. Criteria for invoking rollback.
2. Authority to invoke rollback.
3. Rollback steps with owner, expected outcome, verification.
4. Communication on rollback to the same audiences.
5. Record of each restoration activity, also of one that failed or was rolled back, with the fields in Section 9, item 3.

### Section 9: Closure and learning

After successful recovery and validation:

1. Confirm full service restoration with the service owner. The gates that apply before the system is returned to production service are in Section 5, before step 7. Where the recovery follows a security incident, §5.4 item 3 of the [security incident response procedure](../security/procedure-security-incident-response.md) applies after recovery: restored systems are monitored with enhanced logging and alerting for a minimum of 14 days post-recovery.
2. Document the timeline, deviations from the runbook, and the cause analysis.
3. Record each restoration activity with the fields that section 5 of the [backup and recovery procedure](procedure-backup-and-recovery.md) requires: trigger and authorization; affected service or data set; recovery point selected; restoration steps; validation method; actual recovery time; actual data loss or recovery point; exceptions encountered; business acceptance; and residual risk.
4. If a post-recovery backup of the recovered system was taken under the [backup and recovery procedure](procedure-backup-and-recovery.md), record its date and reference. For key material that the [key escrow and recovery procedure](../security/procedure-key-escrow-and-recovery.md) bars from backup or whose backup it conditions, see its section "Scope" and Section 9, items 4 and 5.
5. Feed corrective actions into the corrective action register.
6. Update this runbook if the recovery exposed gaps or process improvements.

### Section 10: Test history

Each recovery test against this runbook is recorded with date, scope (full or partial), outcome, deviations, and corrective actions. The test history is reviewed annually as input to the BIA refresh.

---

## Operating expectations

1. Each in-scope service has its own runbook instantiated from this template before the service goes live.
2. The runbook is owned by the service owner and reviewed annually.
3. The runbook is tested per the resilience testing procedure: at minimum quarterly for a production system, as section 3 of the [Production Security Requirements](../operations/standard-production-security-requirements.md) requires, and at minimum annually for any other system, whatever its tier, as section "Runbook references" of the [IT disaster recovery plan](plan-it-disaster-recovery.md) requires. It is also tested after material changes, as section 2.7 of the [BC/DR standard](standard-business-continuity-and-disaster-recovery.md) requires; for a financial entity, DORA Article 11(6)(a) also requires a test in the event of any substantive change to ICT systems supporting critical or important functions.
4. Runbook changes follow the change management procedure if material.
5. The populated runbook is stored in a location accessible to responders during an event; offline copy is maintained where the platform itself could be unavailable.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO 22301:2019 | §8.4 Business continuity procedures | Operational recovery |
| ISO/IEC 27031:2025 | §10.3.5 Response and recovery procedures | IT recovery |
| NIST SP 800-34 Rev. 1 | §4.3.1, §4.3.2, §4.4 (recovery sequence, procedures, reconstitution) | US federal recovery planning |
| DORA | Article 11(6)(a) testing of ICT response and recovery plans; Article 12, including Article 12(3) and 12(7), backup, restoration and recovery | Financial sector testing of ICT response and recovery plans (Article 11(6)(a)); financial sector backup, restoration and recovery (Article 12, 12(3) and 12(7)) |
| NIS 2 | Article 21(2)(c) Business continuity | EU essential and important entity recovery |
| ITIL 4 | Service continuity management | Practice alignment |

---

## Limitations

This template is a CC BY-SA 4.0 structural baseline. Recovery runbooks are inherently system-specific; the operational fidelity of any given runbook depends on the service owner's diligence in populating it and on testing the populated runbook end to end. The template is not a substitute for testing or for the BIA-driven recovery objectives.

---

**End of Document**
