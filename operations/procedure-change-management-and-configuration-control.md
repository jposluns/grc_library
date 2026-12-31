# Change Management and Configuration Control Procedure

**Document Title:** Change Management and Configuration Control Procedure\
**Document Type:** Procedure\
**Version:** 2.2.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`operations/standard-production-security-requirements.md`](standard-production-security-requirements.md), [`security/policy-information-security.md`](../security/policy-information-security.md), [`security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md), [`dev-security/standard-devops-security-requirements.md`](../dev-security/standard-devops-security-requirements.md), [`governance/standard-emergency-authority.md`](../governance/standard-emergency-authority.md), [`operations/framework-it-service-management.md`](framework-it-service-management.md), [`operations/standard-network-security-and-segmentation.md`](standard-network-security-and-segmentation.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`operations/ot/procedure-ot-change-management.md`](ot/procedure-ot-change-management.md), [`operations/procedure-patch-management.md`](procedure-patch-management.md), [`operations/procedure-security-monitoring-and-alert-management.md`](procedure-security-monitoring-and-alert-management.md), [`operations/standard-certificate-authority-management.md`](standard-certificate-authority-management.md)\
**Classification:** Public\
**Category:** Operations\
**Review Frequency:** Annual and upon material platform or regulatory change\
**Repository Path:** [`operations/procedure-change-management-and-configuration-control.md`](procedure-change-management-and-configuration-control.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

This procedure defines the end-to-end process for classifying, approving, scheduling, implementing, and reviewing changes to production infrastructure, applications, and security configurations.

---

## Purpose

To ensure that changes to production systems are controlled, traceable, and reversible, minimizing disruption to services and preventing unauthorized modifications to security-critical configurations.

---

## Scope

1. Applies to all changes to production infrastructure, applications, cloud configurations, network devices, security controls (identity, PAM, PKI, firewall), and operational data.
2. Applies to IT Operations, Development Teams, Cloud Engineers, Security Engineering, and any third party with access to production environments.
3. Covers on-premises, cloud platform, and hybrid environments.
4. Does not govern changes to development or test environments unless those changes are promoted to production via a deployment pipeline.
5. Changes to operational technology (OT) follow the [OT Change Management Procedure](ot/procedure-ot-change-management.md) wherever it differs from this one, for example on who authorizes an emergency change, on testing, and on maintenance windows. The joint approval of the CISO and the CIO for a High-risk change holds there too (its section 5.6).

---

## Governance and accountability

| Role | Responsibility |
| --- | --- |
| **CIO** | Approves Emergency and High-risk changes; chairs or delegates CAB chair. |
| **CISO** | Co-approves High-risk changes (identity, PAM, PKI, production network, firewall rule bases, security monitoring; see section 1); reviews security impact of Normal changes. |
| **Change Manager** | Administers the change process; chairs the CAB; maintains the change schedule; ensures that rollback plans are present. |
| **Change Advisory Board (CAB)** | Reviews and approves Normal and High-risk changes; validates rollback plans. |
| **IT Operations / Engineering** | Submits change requests; implements approved changes; executes post-implementation reviews. |
| **System Owners** | Validate impact scope of changes affecting their systems. |
| **Internal Audit** | Reviews change process compliance and segregation of duties annually. |

---

## 1. Change classification

All changes must be classified before submission to the change process.

| Change Type | Description | Approval Authority | CAB Review |
| --- | --- | --- | --- |
| **Standard** | Pre-approved, low-risk, repeatable changes following a documented procedure (e.g., OS patch from approved list, password reset, user provisioning via standard role). | Team Lead | No |
| **Normal** | Any change not pre-approved that does not meet Emergency or High-risk criteria. | Delegated authority (typically IT Operations Manager) | Yes |
| **Emergency** | Unplanned change required to resolve or prevent a critical service outage or active security incident. | CIO or equivalent; for cutting a system off the network or disabling a stolen administrator or service account in an attack, the SOC lead on duty under section 2.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), wherever this procedure asks for this approval; for a cut that a security tool makes by itself under that section, the CISO's approval of the trigger in advance; such a cut needs no change request, no notice under section 4, no review under section 2.6, and no CAB review | Retrospective within 5 business days |
| **High-risk** | Changes to identity systems, PAM, PKI, production network topology, firewall rule bases, or security monitoring infrastructure. | CISO and CIO (joint approval) | Yes |

**Security monitoring:** a change to a critical detection rule, its threshold included, is High-risk. In an emergency it follows section 4, and no role in the SOC approves it alone (section 9.1 of the [Security Monitoring and Alert Management Procedure](procedure-security-monitoring-and-alert-management.md)).

**PKI:** a change to the hierarchy of certificate authorities, to the trust boundary, or to the root CA is High-risk. The approval that section 3 of the [Certificate Authority Management Standard](standard-certificate-authority-management.md) asks of the CISO is part of the joint approval and does not replace that of the CIO. The renewal of a certificate under an approved profile is no such change: it follows the table in section 8 of that standard, where the CIO and the CISO approve a root CA certificate.

---

## 2. Change lifecycle

### 2.1 Request

The change initiator submits a Change Request (CR) via the ITSM platform, including:

- Description of the change and business justification.
- Systems and services affected.
- Change type classification.
- Implementation plan with step-by-step actions.
- Tested rollback plan (mandatory for all CAB-reviewed changes, except where the CAB approves documented compensating controls under section 6).
- Risk assessment (impact and likelihood of failure or disruption).
- Scheduled implementation window.
- Post-implementation review plan.

### 2.2 Assessment

The Change Manager reviews the CR for completeness and correct classification. Security Engineering reviews changes with security impact. The CISO reviews all High-risk changes before CAB submission.

### 2.3 Approval

| Change Type | Approval Path |
| --- | --- |
| Standard | Team Lead approves from the standard change catalogue; no CAB required. |
| Normal | Change Manager confirms completeness; CAB votes at weekly CAB meeting. |
| Emergency | CIO or equivalent (for cutting a system off or disabling a stolen account in an attack, the SOC lead on duty, and for a security tool's own cut, the CISO in advance, see section 1) approves verbally or by written authorization; retrospective CAB held within 5 business days, but not for a security tool's own cut. |
| High-risk | CISO and CIO provide written approval; CAB reviews and confirms. |

### 2.4 Scheduling

Approved Normal and High-risk changes are placed on the forward schedule of change (FSC). Standard maintenance windows are defined per environment and published. Changes outside maintenance windows require additional justification.

### 2.5 Implementation

Changes must be implemented exactly as described in the approved CR. All production changes must be executed through the approved infrastructure-as-code (IaC) pipeline. Direct manual changes to production systems are prohibited except during declared incidents; any manual change made during an incident must be codified in the IaC pipeline within 24 hours.

### 2.6 Post-implementation review (PIR)

Within the same or next business day following implementation, the implementer completes a PIR confirming:

- Change implemented as planned.
- Service functionality verified.
- Monitoring confirms expected behaviour.
- Rollback was not required, or if it was, the cause is documented.

Failed changes that required rollback are escalated for root cause analysis.

---

## 3. Change advisory board (CAB)

### 3.1 Composition

The CAB includes: Change Manager (chair); CISO or Security Engineering representative; IT Operations representative; relevant System Owners for changes on the agenda; and Business stakeholder representatives for user-impacting changes.

### 3.2 Meeting cadence

The CAB meets weekly. An emergency CAB can be convened within 4 hours for urgent Normal changes or retrospective Emergency change reviews.

### 3.3 Decision criteria

The CAB evaluates each CR against:

- Is the implementation plan complete and unambiguous?
- Is the rollback plan tested and viable? If it is not tested, are the conditions and the compensating controls of section 6 met?
- Is the scheduled window appropriate?
- Has the security impact been assessed?
- Are affected parties notified?

A majority vote approves the change. The CISO holds a veto for changes with unresolved security concerns.

---

## 4. Emergency change process

Emergency changes follow an accelerated path. This section does not apply to a cut that a security tool makes by itself (section 1).

1. CIO or equivalent authorizes the change verbally or in writing.
2. The change is implemented with all actions logged in real time.
3. A retrospective CR is created in the ITSM platform within 4 hours of implementation.
4. Retrospective CAB review is held within 5 business days.
5. Any permanent configuration change resulting from an emergency change must be submitted within 5 business days and classified per the change-type criteria in section 1; a permanent change that meets the High-risk criteria (for example a firewall, PAM, PKI, identity-system, or production-network change) is submitted as a High-risk change and carries CISO and CIO joint approval.
6. The log records how the change can be undone or, where it cannot, that it is irreversible, and why it was needed (section 4.3 of the [Emergency Authority Standard](../governance/standard-emergency-authority.md)).
7. When the emergency ends, every access, session, and credential opened for it is closed, and the closing is confirmed, not assumed (section 4.6 of that standard).

When an emergency change starts, an alert goes at once to somebody independent who is named in advance (section 4.1 of the [Emergency Authority Standard](../governance/standard-emergency-authority.md)). The CISO must be notified of all Emergency changes within 1 hour of initiation. An Emergency patch needs more: the approval of the CISO before it is deployed, and a notice to the CAB within 2 hours after it (section 3 of the [Patch Management Procedure](procedure-patch-management.md)).

---

## 5. Iac and configuration baseline

### 5.1 Infrastructure-as-code requirement

All production infrastructure configurations must be managed as code in the approved IaC repository. No production resources may exist outside the IaC baseline without a documented exception.

### 5.2 Configuration drift management

Automated configuration drift detection compares deployed configuration against the IaC baseline. Detected drift is alerted to IT Operations and Security Engineering. High-risk drift (critical security control disabled or authentication bypass introduced) is classified as a P2 incident and must be remediated within 48 hours (section 7 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md)). Every other drift is a change that nobody approved: it is reverted to the baseline, or it is submitted as a change request under section 2, or it is covered by a documented exception (section 5.1).

### 5.3 Baseline documentation

The following must be maintained as living artefacts and updated within 30 days of any change:

- Network architecture diagram and VLAN/subnet register.
- ACL and firewall rule register with business justification and owner.
- Server and VM inventory with OS version and patch level.
- Certificate inventory with expiry dates.

Section 8 of the [Production Security Requirements](standard-production-security-requirements.md) holds the full list. It adds the endpoint protection status in the server inventory, the backup coverage register, the PAM account register, the SIEM alert rule register, and the DR runbook with its last test date; the 30 days hold for these too.

---

## 6. Rollback planning

Every CAB-reviewed change must include a documented rollback plan that has been tested before CAB submission. A review of its viability alone is not a test. The rollback plan must specify:

- Trigger conditions for initiating rollback.
- Step-by-step rollback actions.
- Estimated rollback duration.
- Responsible person.
- Verification steps to confirm successful rollback.

Rollback plans that have not been tested must be explicitly flagged in the CR; the CAB defers approval pending testing, except as the next paragraph allows.

Where deferral is not operationally feasible (for example, a time-sensitive security patch or a regulatory deadline) and the rollback plan cannot be fully tested before the change window, the CAB may instead approve the change with documented compensating controls in place of completed rollback testing, rather than defer. Compensating controls include, for example: a staged or canary rollout that limits blast radius; enhanced monitoring during and after the change window; a standby rollback team for the duration of the window; an extended maintenance window; or a verified point-in-time backup that enables restoration if rollback fails. The CAB records the compensating controls, the residual risk, and the named approver in the change record. The CISO veto for unresolved security concerns (§3.3) continues to apply. This pathway does not waive the rollback-plan requirement; it provides a risk-managed alternative to outright deferral where deferral itself carries unacceptable risk.

---

## 7. Records and evidence

All change records must be retained in the ITSM platform and archived for a minimum of 3 years. A change request that is itself the record of an emergency grant is kept for 7 years after the grant ends (section 5 of the [Emergency Authority Standard](../governance/standard-emergency-authority.md)). Required evidence includes: the approved CR with all attachments; CAB meeting minutes and vote records; implementation log with timestamps; PIR sign-off; and rollback evidence where applicable.

---

## 8. Metrics

The following metrics are reported to the CISO and CIO monthly:

| Metric | Target |
| --- | --- |
| Change success rate (no rollback required) | ≥ 95% |
| Emergency change percentage of total changes | ≤ 5% |
| Changes with tested rollback plan | 100% of CAB-reviewed changes, excluding changes approved with documented compensating controls under section 6 |
| CAB cycle time (CR submission to approval) | ≤ 5 business days for Normal |
| Post-implementation review completion rate | 100% |

---

## Framework alignment

| Control Area | ISO/IEC 20000-1:2018 | ISO/IEC 27001:2022 | COBIT 2019 | CSA CCM v4.1 | NIST |
| --- | --- | --- | --- | --- | --- |
| Change management | §8.5.1 | A.8.32 | BAI06.01, BAI06.03, BAI06.04 | CCC-01 to CCC-04, CCC-09 | SP 800-128 §3.3 |
| Configuration management | §8.2.6 | A.8.9 | BAI10.01, BAI10.02, BAI10.03, BAI10.04, BAI10.05 | CCC-06 | SP 800-128 §3 |
| Emergency change | §8.5.1 | A.8.32 | BAI06.02 | CCC-08 | SP 800-128 §3.3 |
| CAB governance | §8.5.1 | A.8.32 | BAI06.01 | CCC-01 | SP 800-128 §2.3.3 |
| IaC and drift | §8.2.6 | A.8.9 | BAI10.02, BAI10.03, BAI10.05 | CCC-07 | SP 800-128 §3.2, §3.4 |



**End of Document**
