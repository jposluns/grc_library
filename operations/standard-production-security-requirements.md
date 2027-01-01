# Production Security Requirements

**Document Title:** Production Security Requirements\
**Document Type:** Standard\
**Version:** 2.4.2\
**Date:** 2027-01-01\
**Owner:** Chief Information Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`dev-security/standard-devops-security-requirements.md`](../dev-security/standard-devops-security-requirements.md), [`dev-security/standard-security-quick-reference.md`](../dev-security/standard-security-quick-reference.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md)\
**Classification:** Public\
**Category:** Operations\
**Review Frequency:** Annual and upon material platform or regulatory change\
**Repository Path:** [`operations/standard-production-security-requirements.md`](standard-production-security-requirements.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard defines security requirements for production infrastructure and operations. It covers the controls that govern how production systems are secured, monitored, changed, and recovered. For deployment pipeline and DevOps controls, see the DevOps Security Requirements Standard.

---

## 2. Network security operations

**VLAN and ACL compliance:** The current infrastructure Low Level Design is the authoritative network baseline. No ACL or firewall changes are permitted without a documented change request reviewed by the network and security teams; an Emergency change is authorized by the CIO or equivalent before implementation, with the change request created retrospectively and reviewed per the change management procedure, and its permanent follow-up submitted as a High-risk change. For cutting a system off the network in an attack, and for no other change, the SOC lead's decision under section 2.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) takes the place of that authorization; for a cut that a security tool makes by itself, the CISO's approval of the trigger under the same section does, and the cut needs no change request. All rule changes are logged with business justification, approver, and effective date. Each firewall and ACL rule has a named owner and a date for its next review, and all rules are reviewed at least annually; a rule without a current owner or justification is disabled pending review (section 5.2 of the [Network Security and Segmentation Standard](standard-network-security-and-segmentation.md)).

**DNS security:** Internal DNS must have query logging enabled and forwarded to the SIEM.

**TLS certificate management:** Internal services use an internal PKI (two-tier hierarchical CA). External-facing services use an approved external CA: a jurisdiction-appropriate CA is preferred for data residency alignment. Self-signed certificates are prohibited in Production. A certificate inventory must be maintained. Alerts fire at 60 days and 30 days before expiry. Certificate expiry in production is a critical incident.

**Remote access:** All on-premises remote administration must originate from a Privileged Access Workstation (PAW) or approved jump host on the Management VLAN. Direct RDP/SSH from general workstations is prohibited. External vendor access must use the approved path or VPN with MFA, subject to PAM workflow.

**Framework:** CSA CCM I&S-03, I&S-08, I&S-09

---

## 3. Backup and recovery operations

**Infrastructure:** Dedicated backup infrastructure with a hardened, immutable repository is required. All production workloads must be covered by active backup jobs. Coverage is audited monthly.

**Targets:** RPO 1 hour. RTO 4 hours baseline. Application-specific targets must be confirmed with application owners and documented.

**Immutability:** The primary backup repository must have immutability enforced. Attempted deletions must be blocked and alerted in the SIEM. An off-site copy must also be immutable. Backup admin identities must not be Domain Admins and must be vaulted in PAM.

**Restore testing:** Automated restore tests for production workloads must run at minimum weekly, consistent with the criticality-tiered baseline in [`resilience/procedure-backup-and-recovery.md`](../resilience/procedure-backup-and-recovery.md) Section 4. Evidence must be retained. A failed restore test is a P2 incident. The DR runbook must be tested quarterly.

**Framework:** CSA CCM BCR-08, BCR-09, BCR-10

---

## 4. Security monitoring and incident response

### 4.1 SIEM alert coverage

The following alert categories must be configured and tested before any system goes to production:

- Failed authentication (brute-force threshold)
- Privileged access outside approved change windows
- Multiple failed PAM login attempts
- Emergency account usage
- PAM bypass
- New admin account creation
- Directory service and trust changes (GPO, FSMO, trust modifications)
- Firewall rule changes
- Backup failure
- Certificate near-expiry (60 and 30 days)
- Endpoint protection alerts
- DNS anomalies

### 4.2 Pre-go-live security validation

The following must be evidenced before any system promotes to production. These criteria apply to any infrastructure programme or platform deployment regardless of scale.

1. **Trust configuration:** SID filtering confirmed, selective authentication confirmed, Kerberos-first confirmed.
2. **NTLM audit:** No NTLMv1; NTLM fallback restricted.
3. **Tier isolation:** Cross-tier logon attempts denied.
4. **PAM workflow:** Approval, credential injection, rotation, and session recording confirmed.
5. **Network segmentation:** Allow-listed flows succeed; blocked flows verified blocked.
6. **Backup immutability:** Deletion blocked; restore test successful.
7. **SIEM:** Critical event categories visible with correct alert routing.
8. **Break-glass:** Emergency accounts functional; alerts fire on use.
9. **Endpoint protection:** Agent deployed and reporting; alerts reach the SIEM (section 4 of the [Endpoint Management and Device Compliance Procedure](procedure-endpoint-management-and-device-compliance.md)).

**Framework:** CSA CCM LOG-01 through LOG-07, LOG-09 through LOG-14, SEF-01 through SEF-10

### 4.3 Incident response obligations

In an attack, the SOC lead on duty may cut a system off the network at once under section 2.2 of [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md); Case B in that section protects systems that are part of safety or care. A security tool may cut a device off by itself only as that section allows. Otherwise, do not isolate or reimage systems without direction from the role that holds this authority under that section. Evidence preservation takes priority over service recovery in the first hour. Report to the SOC immediately. Escalate to the CIO and security leadership by the level of the incident, in the times of section 3.1 of that procedure and of the [Incident Escalation Matrix](../security/sop-incident-escalation-matrix.md): for a P1, the Incident Commander, the CISO, and the CIO at once; for a P2, the CISO within 1 hour and the CIO within 2 hours. A personal data breach follows section 2.1 of that procedure. The CISO engages the IR partner (where contracted) for P1 incidents: current partner details are maintained in the operational state register. All IR actions must be logged with timestamps.

---

## 5. Patch and vulnerability management

Vulnerability-remediation SLAs by severity, including the Critical exploitation-status grading (actively exploited, publicly disclosed, otherwise), are governed by [`../security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md) section 2, the single source of truth; that procedure governs on any discrepancy.

Authenticated vulnerability scans must run at minimum weekly, except for OT assets: see item 5 of the Scope of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md). Results must be reviewed within 48 hours, but a finding under active exploitation is confirmed and assigned within 24 elapsed hours (section 3.1 of that procedure), and any other Critical finding within 48 elapsed hours after it has reached the organization or was rated Critical later; otherwise its remediation time starts by itself at the end of these hours (section 2 of that procedure). Critical findings trigger immediate alert. No EOL OS, middleware, database, or runtime versions are permitted in production without the approved exception and compensating controls that section 11 describes. Upgrade plans must be initiated at minimum 180 days before any EOL date; the upgrade is in active execution at 90 days, in emergency remediation at 30 days, and at the EOL date the system is escalated to the CIO immediately (the milestones in section 5 of that procedure).

**Framework:** CSA CCM TVM-03 through TVM-12

---

## 6. Change management

| Change Type | Approval | CAB Review |
| --- | --- | --- |
| Standard (pre-approved, low-risk) | Team lead | No |
| Normal | Delegated authority | Yes |
| Emergency | CIO or equivalent | Retrospective within 5 business days |
| High-risk (identity, PAM, PKI, production network, firewall rule bases, security monitoring) | CISO and CIO (joint approval) | Yes |

All production changes must be executed through the approved IaC pipeline. Direct manual production changes are prohibited except in declared incidents and must be codified within 24 hours. A change to a critical detection rule of the SIEM, its threshold included, counts as a change to security monitoring (section 9.1 of the [Security Monitoring and Alert Management Procedure](procedure-security-monitoring-and-alert-management.md)), and a change to a rule between network zones counts as a change to a firewall rule base: both are High-risk, and in an emergency both follow the Emergency row, with the permanent follow-up submitted as High-risk. Every CAB-reviewed change must include a tested rollback plan, unless deferral is not operationally feasible, the rollback plan cannot be fully tested before the change window, and the CAB approves documented compensating controls under the change management procedure.

**Framework:** CSA CCM CCC-01 through CCC-04, CCC-06 through CCC-09

---

## 7. Infrastructure programme security gate requirements

Any infrastructure programme delivering or replacing production infrastructure must produce evidence against the following security acceptance criteria at defined phase gates before proceeding to the next phase.

| Phase | Description | Security Acceptance Criteria |
| --- | --- | --- |
| Mobilization | Access and governance established | Access controls confirmed; security responsibilities assigned; governance documentation in place |
| Core platform | Compute, storage, and network baseline operational | Hypervisor or compute cluster operational; storage redundancy confirmed; VLANs and ACL baseline applied; PAW/jump host paths operational |
| Identity baseline | Directory and authentication services live | Directory services live; GPOs applied; LDAP signing enforced; admin tier separation verified; MFA enforced at all access points |
| Application readiness | Application platforms and data tiers in place | Database and application tiers deployed; backup hooks active; audit logging confirmed; database audit logging enabled |
| Security baseline sign-off | GO/NO-GO gate before production | All items in §4.2 evidenced; segmentation validated; SIEM ingestion confirmed; PAM workflow validated; backup immutability validated; break-glass accounts tested |
| Production go-live | Production cutover | UAT signed off; change window approved; rollback plan confirmed |

---

## 8. Documentation requirements

The following must be maintained as living artefacts:

- Network architecture diagram (updated within 30 days of any change)
- VLAN and subnet register
- ACL and firewall rule register with business justification
- Server and VM inventory with OS version, patch level, and endpoint protection coverage status
- Certificate inventory with expiry dates
- Backup coverage register
- PAM account register
- SIEM alert rule register
- DR runbook with last tested date

---

## 9. Cloud security configuration

**Subscription and tenant governance:** All cloud subscriptions must be under the enterprise identity provider tenant. Cloud policy enforces mandatory configurations including encryption, tagging, allowed regions, and network restrictions. Resource locks must be applied to critical production infrastructure.

**Conditional Access:** All Conditional Access policies are defined and enforced centrally by the enterprise identity platform. Application and infrastructure teams must not design around Conditional Access.

**RBAC:** Custom roles are preferred over built-in where built-in roles grant excess permissions. Owner/Contributor at subscription level must be minimized. All assignments must use Privileged Identity Management (PIM) eligible (just-in-time) assignments; apart from the monitored break-glass accounts, standing assignment is permitted only where just-in-time activation is genuinely unavailable, through the formal exception process in [`policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md) (the Section 4.2.2 risk-tier approver, with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions), and is time-bound with a mandatory quarterly review. That exception is not open for tenant administrator, privileged role administrator, and cloud resource Owner roles: for them, standing assignment is prohibited, except for the monitored break-glass accounts (section 4.3 of the [Cloud Security Configuration Baseline](standard-cloud-security-configuration-baseline.md)).

**Secrets management:** Every application has its own secrets vault. No cross-application sharing for Confidential or Restricted secrets. Soft delete and purge protection must be enabled. Diagnostic logs must be forwarded to the SIEM. Firewall rules must restrict network access.

**Endpoint protection and SIEM:** Enterprise endpoint protection must be deployed on all servers. For hosts of operational technology, section 9.3 of the [OT/ICS Security Standard](ot/standard-ot-ics-security.md) applies instead: protection where it does not disturb safety or control, and otherwise detection at the zone boundary and control of removable media. Hybrid server management is required for all on-premises servers enrolled in cloud management. All endpoint protection alerts must be forwarded to the SIEM. SIEM workspace deletion is restricted to break-glass roles.

**Framework:** CSA CCM I&S-01 through I&S-05, I&S-07 through I&S-09, LOG-01 through LOG-07, LOG-09 through LOG-14

---

## 10. On-premises middleware security

This section applies to all on-premises middleware platforms, message brokers, integration servers, EDI platforms, and equivalent, regardless of vendor or product.

### 10.1 Service account isolation

Each functional role within a middleware platform must use a dedicated, purpose-specific service account. No single service account may span multiple functional roles (inbound processing, outbound delivery, orchestration, tracking, and administrative functions must each have their own account). All middleware service account credentials must be stored in the PAM vault and subject to the standard rotation schedule.

### 10.2 Database access

Middleware platforms that use dedicated databases for message routing, configuration, tracking, and business activity data must enforce least-privilege database access per component. Runtime processing accounts must not hold administrative database permissions. Administrative accounts for middleware configuration databases must be separate from runtime service accounts. Database authentication must use Windows Authentication (Kerberos) or Managed Identity where supported. Username/password database authentication for middleware service accounts is prohibited.

### 10.3 Inbound adapter security

All receive locations or inbound adapters serving external or non-internal sources must enforce authentication. Anonymous inbound connections from external sources are prohibited. File transfer receive adapters must use SFTP or explicit FTPS. HTTP/SOAP adapters must enforce TLS 1.3 minimum. TLS 1.0, 1.1, and 1.2 must be disabled at the OS level.

### 10.4 Partner and certificate management

Third-party integration certificates (AS2, SFTP, TLS mutual auth) must have a documented renewal process initiated at minimum 60 days before expiry. SIEM alerts must fire at 60 and 30 days before expiry. Certificates must be stored in the approved certificate or PAM vault, not hardcoded in application configuration. The private key of such a certificate is stored as section 5.3 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets. Where old middleware can keep the key only in a file on the server, "Private keys for partner connections" in section 5 of that policy sets the one exception, its conditions, and its latest end, 31 December 2027. It also recommends a gateway in front of the old middleware.

### 10.5 Administrative access

Middleware management consoles and administrative interfaces must be restricted to named administrators, accessed from PAW or jump host only. Administrative group membership must be reviewed quarterly. Direct access from general workstations is prohibited.

### 10.6 Monitoring and observability

All middleware servers must be enrolled in endpoint protection tooling and onboarded to cloud-based hybrid server management. Event logs must be forwarded to the SIEM. Health, activity, and tracking databases must be monitored for anomalous patterns.

### 10.7 Migration to cloud integration platforms

When migrating from on-premises middleware to cloud integration platforms:

- All migrated workflows must comply with developer security requirements from day one; no legacy credential patterns carry over.
- Partner certificates and agreements must be migrated to the approved cloud certificate and integration store.
- Parallel operation of on-premises and cloud paths during transition must have a documented cutover date and rollback plan: indefinite parallel operation is not permitted.

---

## 11. EOL: production obligations

The EOL classification policy and remediation SLAs are defined in the Security Baseline Standard. Production and infrastructure obligations:

- The infrastructure lead maintains the runtime EOL tracking register for all on-premises and production systems, reviewed at each quarterly security review.
- SIEM analytics rules must fire at 180 days, 90 days, and 30 days before any runtime reaches EOL. Each milestone has its required action, and so has the EOL date itself: section 5 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md).
- For on-premises systems (database servers, OS, middleware): upgrade plans must be initiated at the 180-day pre-EOL milestone. Runtimes graded Class 1 (Critical) under the baseline EOL risk-severity classification (more than 12 months past EOL with a CVSS 7.0-or-above CVE since EOL) must be on emergency remediation with monthly status reported to the CIO.
- No EOL OS, middleware, database, or runtime versions are permitted in production without a documented exception approved through the formal exception process in [`policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md) (the Section 4.2.2 risk-tier approver, with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions) and compensating controls.
- An exception permitting an EOL operating system, middleware, database, or runtime in production is rated at least High risk (running unsupported software is a high-severity exposure), so the Section 4.2.2 risk-tier pathway routes its approval to the Executive Committee or Board Risk Committee. This matches the EOL risk-rating floor in the governing Security Baseline Standard (its section 11.2), and is a risk-rating floor for EOL-in-production, not a per-document approver override.

---

## 12. Framework alignment

| Control Area | ISO/IEC 27001:2022 | CSA CCM v4.1 | NIST SP 800-53 Rev. 5 | NIST SSDF |
| --- | --- | --- | --- | --- |
| Network security | A.8.20 to 8.22 | I&S-01 to I&S-05, I&S-07 to I&S-09 | SC-7, SC-8 | N/A |
| Backup and recovery | A.8.13 to 8.14 | BCR-08 to 10 | CP-9, CP-10 | N/A |
| Monitoring and incident response | A.8.15 to 8.16, A.5.24 to 5.28 | LOG-01 to LOG-07, LOG-09 to LOG-14, SEF-01 to 10 | IR-4 to IR-6, SI-4 | N/A |
| Vulnerability management | A.8.8 | TVM-03 to 12 | RA-5, SI-2 | RV.1, RV.2 |
| Change management | A.8.32 | CCC-01 to CCC-04, CCC-06 to CCC-09 | CM-3, CM-5 | N/A |
| Certificate management | A.8.24 | CEK-01 to CEK-07, CEK-09 to CEK-21 | SC-12, SC-17 | N/A |
| Access control | A.5.15 to 5.18 | IAM-01 to 10, IAM-12 to 15 | AC-2, AC-6 | N/A |
| EOL and lifecycle | A.8.8 | TVM-01 | SA-22 | RV.2.1, RV.2.2 |



**End of Document**
