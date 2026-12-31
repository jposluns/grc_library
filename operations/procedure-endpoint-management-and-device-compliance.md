# Endpoint Management and Device Compliance Procedure

**Document Title:** Endpoint Management and Device Compliance Procedure\
**Document Type:** Procedure\
**Version:** 2.4.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/policy-information-security.md`](../security/policy-information-security.md), [`operations/standard-production-security-requirements.md`](standard-production-security-requirements.md), [`security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md), [`security/standard-authentication-and-password-management.md`](../security/standard-authentication-and-password-management.md), [`security/policy-byod.md`](../security/policy-byod.md), [`security/standard-endpoint-hardening.md`](../security/standard-endpoint-hardening.md), [`operations/procedure-patch-management.md`](procedure-patch-management.md), [`operations/procedure-media-handling-and-transport.md`](procedure-media-handling-and-transport.md)\
**Classification:** Public\
**Category:** Operations\
**Review Frequency:** Annual and upon material platform or regulatory change\
**Repository Path:** [`operations/procedure-endpoint-management-and-device-compliance.md`](procedure-endpoint-management-and-device-compliance.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

This procedure defines the end-to-end lifecycle for provisioning, hardening, monitoring, and decommissioning endpoints and servers to ensure that a consistent, auditable, and compliant device estate is maintained.

---

## 1. Purpose and scope

### 1.1 Purpose

To ensure that all organizational endpoints, including workstations, laptops, servers, and mobile devices, are enrolled, hardened, continuously monitored, and maintained in a compliant state throughout their operational lifetime, reducing the risk of compromise arising from misconfiguration, unpatched software, or unsanctioned devices accessing corporate resources.

### 1.2 Scope

1. Applies to all endpoints and servers owned or leased by the organization, including physical and virtual machines, on-premises and cloud-hosted servers, and organization-issued mobile devices.
2. Applies to personally-owned (BYOD) devices that access corporate systems, data, or networks.
3. Covers IT Operations, Security Operations, System Owners, and all employees or contractors using organization-managed or BYOD devices.
4. Includes cloud platform virtual machines and containerized workloads that carry an identifiable OS layer enrolled in endpoint management.

---

## 2. Governance

| Role | Responsibility |
| --- | --- |
| **CISO** | Owns this procedure; co-approves security-related exceptions (in an area of the CISO, the CISO's superior does) per the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md); receives monthly compliance metrics. |
| **IT Operations** | Manages the endpoint management platform; deploys and maintains endpoint protection and hardening baselines; maintains the asset register; executes decommissioning and disposal. |
| **Security Operations (SOC)** | Monitors endpoint protection alerts forwarded to the SIEM; triages endpoint-related security events; escalates confirmed incidents to the Incident Response Procedure. |
| **System Owners** | Accountable for the compliance status of servers and applications within their scope; coordinate patch and remediation activities within defined SLAs. |
| **All Employees and Contractors** | Responsible for adhering to device compliance requirements, reporting lost or stolen devices immediately (a remote worker no later than 1 hour after discovery, per Section 9.1.1 of the Remote Working Security Standard), and completing mandatory security awareness training covering endpoint obligations. |
| **Internal Audit** | Reviews programme effectiveness, coverage metrics, and exception governance annually. |

---

## 3. Device inventory and asset management

### 3.1 Mandatory registration before use

No endpoint or server may connect to the corporate network or access corporate resources before it is registered in the asset register. Enrolment in the endpoint management platform is also required before access, except for personally-owned devices using the approved MAM access path in §6.1. That path permits access only to the cloud productivity platform (email, collaboration, file storage) under the application-protection and identity-layer controls in the [BYOD Policy](../security/policy-byod.md) §5, without device enrolment. Asset registration does not constitute device enrolment or authorize device-level management under MAM.

The registration and enrolment requirements apply to:

- New organization-issued workstations and laptops before first use.
- New or replacement servers before promotion to any environment.
- BYOD devices using a full-device MDM or managed-work-profile route before accessing corporate systems (see §8).
- Temporary or loaner devices issued by IT Operations.

BYOD devices using the approved MAM access path remain subject to asset registration and the access restrictions in §6.1.

### 3.2 Asset register

IT Operations maintains a single authoritative asset register that includes, at minimum:

| Field | Requirement |
| --- | --- |
| Asset identifier | Unique tag or serial number |
| Asset type | Workstation / Laptop / Server / Mobile / Virtual |
| Assigned user or team | Named individual or functional team |
| OS version and patch level | Updated within 48 hours of change |
| Endpoint management platform enrolment status | Enrolled / Pending / Exempt |
| Endpoint protection status | Active / Alert / Offline |
| Compliance status | Compliant / Non-compliant / Exempt |
| Location | Physical site or cloud region |
| Acquisition and warranty dates | Including projected EOL date |

The asset register is reviewed quarterly to reconcile against the endpoint management platform inventory. Discrepancies are investigated and resolved within 5 business days. An unknown active device does not wait for this: it is handled at once under section 3.3. If it is still not cleared up after the 5 business days, it is also treated as a P2 security incident. That alone is not a sign of an attack and is no reason to cut the device off.

### 3.3 Automated discovery

The endpoint management platform performs automated device discovery to identify endpoints active on the network that are not enrolled. Discovery findings are reviewed weekly by IT Operations. Any unregistered device discovered on the network does not wait for the weekly review: it is handled at once under section 4.2.3 of [`security/policy-information-security.md`](../security/policy-information-security.md). In an attack, or at any sign of one, section 2.2 of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md) applies at once instead. Where care, safety, or a running machine depends on the device, or may depend on it, Case B in that section decides whether the device is cut off.

---

## 4. Endpoint protection deployment

### 4.1 Mandatory deployment

The enterprise endpoint detection and response (EDR) platform must be deployed on all managed devices, including:

- All organization-issued workstations and laptops.
- All on-premises and cloud platform servers (physical and virtual).
- All on-premises servers enrolled in cloud-based hybrid server management.

Endpoint protection deployment is validated as part of the pre-go-live security gate defined in the Production Security Requirements Standard §4.2 before any server is promoted to production.

### 4.2 Alert forwarding to SIEM

All endpoint protection alerts must be forwarded to the SIEM in near-real-time. Alert categories include but are not limited to: malware and ransomware detection, behavioural anomalies, credential theft attempts, lateral movement indicators, and tamper attempts against the endpoint protection agent itself. Alert forwarding is verified weekly; any gap in forwarding from a production endpoint is treated as a P2 incident.

### 4.3 Coverage targets

| Asset Type | Endpoint Protection Coverage Target |
| --- | --- |
| Organization-issued workstations and laptops | 100% |
| On-premises servers | 100% |
| Cloud platform virtual machines | 100% |
| Organization-issued mobile devices | 100% |

Coverage below 98% on any asset class triggers an immediate remediation plan and CISO notification. Any single unprotected Tier 0 or Tier 1 server is treated as a P2 incident.

### 4.4 Agent health monitoring

The endpoint management platform health dashboard is reviewed daily by IT Operations. Agents in an inactive, error, or tampered state are remediated within 4 hours for servers and 24 hours for workstations.

---

## 5. Configuration compliance

### 5.1 Hardening baselines

Approved hardening baselines are deployed to all managed device classes via the endpoint management platform. Baselines are aligned with CIS Benchmark recommendations at Level 1 (workstations) and Level 2 (servers). The following device classes have defined baselines:

| Device Class | Baseline Reference |
| --- | --- |
| Windows workstations and laptops | CIS Microsoft Windows Benchmark, Level 1 |
| Windows servers | CIS Microsoft Windows Server Benchmark, Level 2 |
| Linux servers | CIS Linux Benchmark, Level 2 |
| Mobile devices (corporate-issued) | CIS Mobile Benchmark, Level 1 |

Baselines are reviewed annually and updated within 30 days of a new CIS Benchmark release affecting an in-scope device class.

### 5.2 Configuration drift detection

The endpoint management platform performs continuous compliance assessment against deployed baselines. Configuration drift is reported in real time. Drift from the approved baseline is classified as non-compliant. High-risk drift, such as disabling screen lock, disabling endpoint protection, or removing required security policies, triggers an automated alert to Security Operations within 15 minutes.

### 5.3 Workstation screen lock

All managed workstations and laptops must lock automatically after a maximum of 5 minutes of inactivity. This control is enforced via endpoint management platform policy and verified as part of the compliance assessment cycle. Manual bypass or policy exception requires an exception approved through the formal exception process in [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (the Section 4.2.2 risk-tier approver, with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions).

### 5.4 Compliance remediation

Non-compliant devices detected by the endpoint management platform are subject to the following response:

| Non-compliance Type | Response |
| --- | --- |
| Missing baseline configuration item | Automatic re-application of policy via endpoint management platform; IT Operations notified. |
| Endpoint protection offline or tampered | IT Operations notified immediately; device flagged for investigation; policy-based access controls block access pending resolution. For a device that is part of safety or care, or that may be, Case B in section 2.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) comes first. |
| EOL OS detected | Escalated to System Owner and CISO; EOL handling per §5.5. |
| Unauthorized software installed | Alert raised; software quarantined if possible; IT Operations investigates. |

### 5.5 EOL operating system prohibition

No end-of-life operating system version is permitted in production. OS versions approaching EOL are tracked using the classification defined in the Vulnerability Management Procedure §5:

- At 180 days before EOL: upgrade plan initiated; owner and budget assigned.
- At 90 days before EOL: upgrade in active execution.
- At 30 days before EOL: emergency remediation; monthly status reported to the CIO.
- At EOL without remediation: immediate escalation; an exception approved through the formal exception process in [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (the Section 4.2.2 risk-tier approver, with CISO co-approval, or in an area of the CISO that of the CISO's superior, as a security-related exception) with documented compensating controls is mandatory before the system may continue operating. An exception permitting an EOL operating system to continue operating in production is rated at least High risk (running an unsupported operating system is a high-severity exposure), so the Section 4.2.2 risk-tier pathway routes its approval to the Executive Committee or Board Risk Committee. This is a risk-rating floor for EOL-in-production, not a per-document approver override.

### 5.6 Disk encryption

Full-disk encryption is enabled on every organization-issued workstation and laptop, and the recovery key is held in escrow through the endpoint management platform, never on the device that it opens (item 4.5.2 of the [Information Security Policy](../security/policy-information-security.md) and section 4 of the [Endpoint Hardening Standard](../security/standard-endpoint-hardening.md)). The compliance assessment checks it. A device without it is non-compliant and is blocked under section 6.1.

---

## 6. Conditional access enforcement

### 6.1 Compliance as an access condition

Device compliance status is evaluated by the enterprise identity provider at every authentication event for corporate resources. Except for the narrowly scoped MAM access path defined below, devices that are not enrolled in the endpoint management platform or that are marked as non-compliant are blocked from accessing:

- Corporate email and collaboration platforms.
- Internal applications and portals.
- VPN and remote access infrastructure.
- Cloud platform resources.

Personally-owned devices using the approved mobile application management (MAM) model defined in the [BYOD Policy](../security/policy-byod.md) §2 may access only the cloud productivity platform (email, collaboration, file storage), without device enrolment or endpoint-management device compliance, provided all application-protection and identity-layer controls in that policy's §5 are enforced. Access must be denied if those controls are not satisfied. This permission applies only to the cloud productivity platform subset of the resources listed above. MAM-model devices remain blocked from internal applications and portals, VPN and remote access infrastructure, and all other cloud or internal resources.

The MAM access path does not itself authorize access to Confidential or Restricted data; the classification restrictions and exception conditions in the BYOD Policy §§7 and 12 continue to apply. It must not be used to bypass a non-compliance block on an enrolled device. The enrolment grace period in §6.3 applies only to newly enrolled devices and does not provide a grace period for MAM application-protection or identity-layer controls.

The enterprise identity provider is the authoritative enforcement point for policy-based access controls. Application and infrastructure teams must not implement workarounds or exceptions to policy-based access controls without an exception approved through the formal exception process in [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (the Section 4.2.2 risk-tier approver, with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions).

### 6.2 Conditional access policy governance

Policy-based access controls are defined and owned by the CISO. All policy changes require a High-risk change request per the Change Management and Configuration Control Procedure; a policy change that meets that procedure's Emergency criteria (an unplanned change required to resolve or prevent a critical service outage or active security incident) follows its Emergency path for the immediate action, with its permanent follow-up submitted as a High-risk change. Changes to policy-based access controls are logged, reviewed at CAB, and subject to post-implementation review within the same or next business day (section 2.6 of that procedure), and never later than 48 hours after the change.

### 6.3 Grace period for newly enrolled devices

Newly enrolled devices are granted a grace period of up to 8 business hours from enrolment to achieve full compliance status before policy-based access controls restrictions are applied. Grace period extensions require an exception approved through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions).

---

## 7. Patch and vulnerability management for endpoints

### 7.1 Patch deployment

Endpoint and server patching follows the remediation SLAs defined in the Vulnerability Management Procedure and the Production Security Requirements Standard. Patches are deployed via the endpoint management platform using the following approach:

| Patch Category | Deployment Method |
| --- | --- |
| OS security updates | Automatic deployment via endpoint management platform policy within the applicable SLA |
| Application patches (managed software) | Deployed via endpoint management platform within the applicable SLA |
| Firmware and BIOS updates | Managed deployment via IT Operations with Change Management approval |
| Third-party application patches | Deployed via approved software catalogue or direct push within the applicable SLA |

### 7.2 Patch compliance reporting

The endpoint management platform generates a weekly patch compliance report. IT Operations reviews the report within 48 hours. Devices that have not received a critical or high patch within the applicable SLA are flagged as non-compliant and subject to policy-based access controls restriction until patched.

### 7.3 Patch testing

Patches are tested and approved as sections 2 and 3 of the [Patch Management Procedure](procedure-patch-management.md) set: every Standard patch is tested in staging before production. The testing window must not exceed 48 hours for critical patches, and no test extends the deadline in section 2 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md). An Emergency patch may proceed directly to production only as section 2.2 of the Patch Management Procedure allows, with the authorization of the CIO or equivalent and the approval of the CISO before deployment; the Change Manager is notified immediately.

---

## 8. Mobile and BYOD devices

### 8.1 Corporate-issued mobile devices

Organization-issued mobile devices are enrolled in the endpoint management platform and subject to all controls in this procedure, including:

- Remote wipe capability enabled.
- Encryption enabled (hardware-backed where supported). It counts as encryption at rest only under the conditions of "Phones and tablets" in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md).
- Minimum passcode, a limit on failed attempts to unlock, and an automatic erase after the last allowed attempt, as that section sets. No organizational data may exist only on the device.
- Screen lock enforced with a maximum 2-minute inactivity timeout.
- For a phone or tablet that operates or shows a machine in a plant, rule 9.1.4 of the [OT/ICS Security Standard](ot/standard-ot-ics-security.md) decides on the passcode, the screen lock, and the automatic erase instead.
- Access to corporate resources governed by policy-based access controls.

### 8.2 BYOD device requirements

Personally-owned devices using the approved MAM access path in §6.1 are governed by the application-protection and identity-layer controls in the [BYOD Policy](../security/policy-byod.md) §5, including minimum OS version and jailbreak or root detection. They are not enrolled in the endpoint management platform and are not subject to the device-level minimum requirements in the table below. Under MAM, the organization does not configure device-level password, encryption, or screen-lock settings, as specified in that policy's §6. MAM access remains limited to the cloud productivity platform (email, collaboration, file storage), subject to that policy's §§7 and 12 classification restrictions.

Personally-owned devices using a full-device MDM or managed-work-profile route must meet the following minimum device security requirements before access is permitted, subject to the newly enrolled device grace period in §6.3. The enterprise identity provider evaluates their device compliance at authentication via the endpoint management platform. The controls in section 5 of the [BYOD Policy](../security/policy-byod.md) apply on these two routes as well; the following table adds to them and applies only to the full-device MDM or managed-work-profile route:

| Requirement | Minimum Standard |
| --- | --- |
| OS version | Supported, non-EOL version |
| Screen lock | Enabled, maximum 5-minute timeout; on a phone or tablet, maximum 2 minutes |
| Passcode | On a phone or tablet: minimum passcode, limit on failed attempts to unlock, and automatic erase, as "Phones and tablets" in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets |
| Device encryption | Enabled (full-device or work profile). On a phone or tablet, it counts as encryption at rest only where every condition of "Phones and tablets" in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) is met; otherwise, that section limits what the device may store |
| Endpoint protection | Organization-approved app or OS-native security |
| OS patches | Current within 30 days |

Access to Restricted or Confidential data from a BYOD device is prohibited unless the device is enrolled in a managed work profile within the endpoint management platform, subject only to the Confidential-data exception in BYOD Policy sections 7 and 12. BYOD devices are not permitted to access the management VLAN, PAM infrastructure, or server administration interfaces under any circumstances.

### 8.3 Personal device separation

**Hold and investigation safeguard.** Every wipe authority and requirement in this document is subject to this safeguard, including selective, corporate-container and full-device wipes. Before initiating a wipe, IT Operations must confirm whether a legal hold or investigation applies to the device, its user, or the data on it, using the two-part confirmation in rule 2 of the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1. A check of the GRC platform and Records Register confirms only whether a hold is recorded. Under that rule, Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2) confirms whether an investigation under [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) treats the device, its user, or the data on it as evidence. Only Legal Counsel confirms whether an investigation by an external authority treats the device, its user, or the data on it as evidence, and whether a hold is required but not yet recorded. Where a legal hold or investigation applies, or its status cannot be confirmed, IT Operations must suspend the wipe and follow the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1 and its rules for non-destructive containment, evidence preservation and any later wipe. This includes remote lock or MAM application-layer containment within 1 hour, forensic acquisition wherever the device is reachable, only as far as rule 3 and applicable law permit, cancellation of queued wipes when a hold or investigation comes to apply, and no wipe until Legal Counsel, in writing, formally releases or narrows the hold as rule 8 requires. For an investigation without a legal hold, rule 8 requires Legal Counsel's written confirmation that the investigation no longer treats the device contents as evidence. An image, backup, owner's consent or immediate-wipe deadline does not override this safeguard. Preserve the management capability needed for containment and evidence acquisition; defer deprovisioning, profile removal, unenrolment, reassignment or disposal where it would destroy evidence or prevent required preservation. Corporate access revocation must still meet its existing deadline. Record the hold check, deferred actions and Legal Counsel's release or confirmation. Where no legal hold or investigation applies, the existing wipe triggers, scope, consent requirements and deadlines continue to apply.

This safeguard does not cover the automatic erase of a phone or tablet after too many failed attempts to unlock it, because the device starts that erase itself. "Phones and tablets" in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) governs it. The erase stays on also under a legal hold or an investigation; "Devices under a legal hold or an investigation" in that section says how such a device is removed from service.

The wipe of a device that is not lost or stolen also destroys the keys on it, so it needs the approval of the CISO before it starts. Section 7.3 of the [Cryptographic Key Operations Procedure](../security/procedure-cryptographic-key-operations.md) says for which phones one standing approval is enough.

Where a managed work profile is deployed to a BYOD device, corporate data is containerized and isolated from personal data. Subject to the hold and investigation safeguard in §8.3, IT Operations may remotely wipe the managed work profile without affecting personal data. Managed-work-profile wipe must remain limited to the corporate container. Full-device wipe must not occur without the device owner's written consent, except where required by law; full-device MDM enrolment must record that consent.

---

## 9. Decommissioning and disposal

### 9.1 Decommissioning process

**Hold and investigation safeguard for sanitization and disposal.** Before any sanitization, erasure or destruction under this document, including reuse, reassignment and disposal, IT Operations and the Data Owner must confirm whether a legal hold or investigation applies to the device or media, its user, or its data. The check uses the two-part confirmation in rule 2 of the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1. A check of the GRC platform and Records Register confirms only whether a hold is recorded. Under that rule, Legal Counsel or the Incident Commander or, for security P3 and P4 where no Incident Commander is assigned, the SOC lead, or, for security P1 and P2 before an Incident Commander is assigned, the interim technical authority (Security Incident Response Procedure §2.2) confirms whether an investigation under [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) treats the device or media, its user, or its data as evidence. Only Legal Counsel confirms whether an investigation by an external authority treats the device or media, its user, or its data as evidence, and whether a hold is required but not yet recorded. Where a legal hold or investigation applies, or that status cannot be confirmed, preserve the device or media and its contents in secure custody and defer sanitization, erasure, destruction and any transfer that would prevent evidence preservation. No destructive action may proceed until Legal Counsel, in writing, formally releases the hold or narrows it so that it no longer covers the affected contents. For an investigation without a legal hold, no destructive action may proceed until Legal Counsel confirms in writing that the investigation no longer treats those contents as evidence, consistent with rule 8 of the lost or stolen device decision table in [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md) §5.2.1. A backup, migration or forensic image does not itself authorize destruction. Record the check, deferral and Legal Counsel's release or confirmation. Where no legal hold or investigation applies, the existing retention, sanitization and disposal requirements continue to apply.

Where preservation is required, defer management-platform removal and policy removal below if they would prevent containment or evidence acquisition; corporate access revocation must continue.

When an endpoint or server is retired, the following steps must be completed before the device leaves IT custody:

1. Confirm active data backup or migration of any data required for retention under the Records Retention and Destruction Standard.
2. Revoke the device from the endpoint management platform and enterprise identity provider.
3. Remove the device from any active policy-based access controls or policy assignments.
4. Subject to the hold and investigation safeguard in §9.1, perform media sanitization per §9.2.
5. Update the asset register to reflect decommissioned status with the date and method of disposal.
6. Obtain a Certificate of Destruction where required by §9.3.

### 9.2 Media sanitization

Subject to the hold and investigation safeguard in §9.1, all storage media must be sanitized before a device leaves IT custody, consistent with the Media Handling and Transport Procedure and NIST SP 800-88 Rev. 2 guidelines:

| Media Type | Required Method |
| --- | --- |
| Solid-state drives (SSD) | The method in the solid-state drives (SSD) and flash media row of §7.1 of [`operations/procedure-media-handling-and-transport.md`](procedure-media-handling-and-transport.md), applied here to devices leaving IT custody, including its cryptographic erase prerequisites and its Destruct fallback |
| Hard disk drives (HDD) | The method in the hard disk drives row of §7.1 of [`operations/procedure-media-handling-and-transport.md`](procedure-media-handling-and-transport.md), applied here to devices leaving IT custody, using the highest classification of data the drive has held (§7.1), applying the multiple-classification rule in §3 of that procedure |
| Non-erasable or damaged media | The destruction method in §7.2 of [`operations/procedure-media-handling-and-transport.md`](procedure-media-handling-and-transport.md) (IEEE 2883-2022 Destruct), applied here to devices leaving IT custody |
| Mobile device storage | The method in the mobile device storage row of §7.1 of [`operations/procedure-media-handling-and-transport.md`](procedure-media-handling-and-transport.md), applied here to devices leaving IT custody, including its reviewed Purge procedure, removable storage treatment and Destruct fallback |

Sanitization must be verified and documented before the asset register is updated to "disposed."

### 9.3 Certificate of destruction

A Certificate of Destruction is required for:

- All devices that held Confidential or Restricted data.
- All servers and managed workstations.
- Any mobile device enrolled in the endpoint management platform.

Certificates of Destruction are retained for a minimum of 7 years per the Records Retention and Destruction Standard.

### 9.4 Secure disposal vendor

Where a third-party vendor sanitizes or destroys devices or media, the vendor must meet section 9.2 of the [Media Handling and Transport Procedure](procedure-media-handling-and-transport.md): documented and current accreditation (e.g., R2, e-Stewards, ADISA, or equivalent); a data processing or confidentiality agreement signed before it receives any media; and a Certificate of Destruction for each disposal event, itemized to the asset or batch level. IT Operations and the CISO review the vendor and the contract terms annually.

---

## 10. Metrics

The following metrics are reported to the CISO monthly and reviewed at the quarterly security review:

| Metric | Target |
| --- | --- |
| Endpoint protection coverage (all asset classes) | 100% |
| Configuration compliance rate (compliant / total enrolled) | ≥ 98% |
| Patch SLA adherence: Critical | 100% |
| Patch SLA adherence: High | ≥ 95% |
| Asset register reconciliation pass rate | 100% quarterly |
| Non-compliant devices blocked by policy-based access controls (count) | Reviewed; zero tolerance for unresolved > 24 hours |
| Devices with EOL OS in production (count) | Zero; any exception reported to CISO immediately |
| Disposal events with Certificate of Destruction | 100% of qualifying disposals |

---

## 11. Framework alignment

| Control Area | ISO/IEC 27001:2022 | NIST SP 800-124 | CSA CCM v4.1 | COBIT 2019 |
| --- | --- | --- | --- | --- |
| Asset inventory and lifecycle | A.5.9, A.8.1 | SP 800-124 Rev. 2 §5.1.2 Survey Current Inventory | UEM-04 | BAI09.01, BAI09.03 |
| Endpoint protection deployment | A.8.7 | SP 800-124 Rev. 2 §4.2 Enterprise Mobile Security Technologies | UEM-09 | DSS05.03 |
| Configuration compliance and hardening | A.8.9 | SP 800-124 Rev. 2 §5.3.3 Set Policy, Device Configuration, and Provision | UEM-05, UEM-02 | DSS05.03 |
| Policy-based access-control enforcement | A.5.15 | SP 800-124 Rev. 2 §5.3.2 Integration of EMM into the Enterprise Service Infrastructure | UEM-05 | DSS05.04 |
| Patch and vulnerability management | A.8.8 | SP 800-124 Rev. 2 §4.3.6 Rapid Adoption of Software Updates | UEM-07, TVM-03, TVM-08 | DSS05.07 |
| Mobile and BYOD | A.8.1, A.6.7 | SP 800-124 Rev. 2 §5.1.3 Choose Deployment Model | UEM-01 | DSS05.03 |
| Decommissioning and media sanitization | A.8.10 | SP 800-124 Rev. 2 §5.5 Dispose of and/or Reuse Device | DSP-02 | BAI09.03 |

---

*This document is released under CC BY-SA 4.0.*



**End of Document**
