# Patch Management Procedure

**Document Title:** Patch Management Procedure\
**Document Type:** Procedure\
**Version:** 1.3.0\
**Date:** 2026-12-31\
**Owner:** IT Operations Lead\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`operations/standard-production-security-requirements.md`](standard-production-security-requirements.md), [`security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md), [`operations/procedure-change-management-and-configuration-control.md`](procedure-change-management-and-configuration-control.md), [`security/policy-information-security.md`](../security/policy-information-security.md), [`operations/procedure-release-management.md`](procedure-release-management.md), [`operations/ot/procedure-ot-change-management.md`](ot/procedure-ot-change-management.md), [`operations/ot/standard-ot-ics-security.md`](ot/standard-ot-ics-security.md)\
**Classification:** Public\
**Category:** Operations Security\
**Review Frequency:** Annual and upon material threat, framework, or regulatory change\
**Repository Path:** [`operations/procedure-patch-management.md`](procedure-patch-management.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This procedure defines the end-to-end process for identifying, classifying, testing, authorizing, deploying, and verifying security patches and software updates across the organization's technology estate. It operationalizes the patch remediation SLAs established in the Production Security Requirements Standard and the Vulnerability Management Procedure, translating policy obligations into repeatable operational steps.

Effective patch management reduces the window of exposure between public vulnerability disclosure and remediation, limits the attack surface available for exploitation, and demonstrates measurable compliance with regulatory and framework obligations.

---

## Scope

1. Applies to all managed assets including: endpoints (workstations, laptops, mobile devices); servers (physical and virtual); network devices (firewalls, switches, routers, load balancers); cloud workloads (virtual machines, container images, serverless functions); applications (first-party and third-party); firmware (hardware management controllers, network device firmware); and third-party and open-source software libraries.
2. Applies to production, staging, and development environments. Non-production environments are not exempt from patch SLAs where they share infrastructure with production or process sensitive data.
3. Applies to IT Operations, Cloud Engineers, Development Teams, and any System Owner accountable for an in-scope asset.
4. Patches of operational technology (OT) go another way, because a patch can stop or disturb a running machine. The change path, the approvals (OT-CAB), and emergency patches follow the [OT Change Management Procedure](ot/procedure-ot-change-management.md); the test before production, the timing by planned maintenance windows, and the controls where no patch is possible follow section 9.2 of the [OT/ICS Security Standard](ot/standard-ot-ics-security.md). The path through the CAB, automated deployment, and the direct deployment in section 2.2 do not apply to OT. The check of source and integrity in section 2 and the NERC CIP times in section 1 do.

---

## Governance and accountability

| Role | Responsibility |
| --- | --- |
| **IT Operations Lead** | Owns the patch management programme; operates the patching infrastructure; produces compliance reports. |
| **Chief Information Security Officer (CISO)** | Sets patch SLAs; co-approves security-related exceptions (in an area of the CISO, the CISO's superior does) per the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md); approves emergency patches; receives monthly compliance reporting. |
| **Change Advisory Board (CAB)** | Authorizes Standard Critical and Standard High patch deployments as Normal changes; receives post-notification for Emergency patches. |
| **System Owners** | Accountable for ensuring patches are applied to their assets within defined SLAs; raise deferrals where operationally required. |
| **Development Teams** | Responsible for patching application dependencies and open-source libraries; integrate SCA tooling into CI/CD pipelines. |
| **Internal Audit** | Reviews programme compliance, exception governance, and SLA adherence annually. |

---

## 1. Patch classification

Every patch or update is classified on receipt to determine the required deployment pathway and timeline. Classification is based on CVSS score and active exploitation status. Independently of this classification, any patch that meets the change management procedure's Emergency criteria (an unplanned change required to resolve or prevent a critical service outage or active security incident) is an Emergency change. Otherwise, patch classification sets deployment urgency; it is separate from the change class under the [change management procedure](procedure-change-management-and-configuration-control.md): Standard Critical and Standard High patches deploy as Normal changes (CAB-reviewed), Standard Medium and Low patches deploy as Standard changes only where they match an approved standard-change template (for example an OS patch from the approved list) applied within a pre-approved maintenance window, and otherwise as Normal changes. An Emergency-classified patch (an actively exploited vulnerability requiring deployment within 24 hours) meets those Emergency criteria and is an Emergency change; where its remediation is instead planned in advance (for example after an approved deferral), it is deployed as a Normal or High-risk change. A patch that changes the configuration or behaviour of identity, PAM, PKI, production network, firewall, or security monitoring infrastructure follows the High-risk approval path; an emergency patch of such a system follows the Emergency path for the immediate action, with its permanent follow-up classified as High-risk.

| Classification | Trigger Condition | Deployment Timeline | Authorization |
| --- | --- | --- | --- |
| **Emergency** | Actively exploited vulnerability (CISA KEV listed or credible equivalent intelligence) | Deploy within 24 hours | CIO or equivalent authorization (Emergency change) and CISO approval; CAB post-notification |
| **Standard Critical** | CVSS ≥ 9.0; publicly disclosed with a proof-of-concept available, not yet actively exploited | Deploy within 72 hours | CAB approval via Normal change |
| **Standard Critical** | CVSS ≥ 9.0; no known active exploitation or public proof-of-concept | Deploy within 7 days | CAB approval via Normal change |
| **Standard High** | CVSS 7.0 to 8.9 | Deploy within 14 days | CAB approval via Normal change |
| **Standard Medium** | CVSS 4.0 to 6.9 | Deploy within 30 days | Standard change (approved template) in a scheduled maintenance window; otherwise Normal change |
| **Standard Low** | CVSS < 4.0 | Deploy within 90 days | Standard change (approved template) in a scheduled maintenance window; otherwise Normal change |
| **Vendor-Recommended Update** | Vendor advisory without CVE assignment | Deploy at next maintenance window unless reclassified higher | Standard change where it matches an approved standard-change template; otherwise Normal change |

The Deployment Timeline column operationalizes the severity-based remediation SLAs in [`../security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md) section 2 (the single source of truth); that procedure governs on any discrepancy, and the Trigger Condition and Authorization columns add the operational detail this procedure owns.

Each Deployment Timeline uses the clock and Emergency classification and reclassification rules in [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) section 2, including retention of any earlier deadline. The pre-deployment staging and regression testing required for Standard classifications by this procedure's section 2 is completed within the Deployment Timeline; it does not start or restart the clock. Emergency retrospective staging validation follows this procedure's section 2.2 and is completed within 72 hours of production deployment.

IT Operations reviews newly published CISA KEV entries daily and acts immediately on receipt of a KEV listing or credible equivalent intelligence establishing active exploitation of an in-scope vulnerability. Record receipt and classify or reclassify to Emergency under [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) section 2 regardless of CVSS score; a scheduled review does not postpone the governing clock.

The internal Emergency tier and its clock, including initial classification and reclassification, are governed by [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) section 2. These internal tiers do not establish equivalence to, or stricter deadlines than, CISA BOD 26-04. That directive binds US Federal Civilian Executive Branch agencies and sets its own remediation timelines and clock start: the earlier of KEV listing or agency enumeration or identification of the vulnerability on an asset together with the required CDM dashboard update. Federal adopters subject to the directive follow it wherever it is stricter, for both KEV and non-KEV vulnerabilities; internal confirmation and assignment do not postpone the directive's clock.

**Power grid systems (NERC CIP).** This paragraph binds a Responsible Entity under NERC Reliability Standard CIP-007, for its high and medium impact Bulk Electric System (BES) Cyber Systems and their associated electronic access control or monitoring systems, physical access control systems, and protected cyber assets. Under CIP-007-7.1, it also covers the Shared Cyber Infrastructure (SCI) that supports any of these.

- **Times:** at least once every 35 calendar days, the entity evaluates whether newly released security patches from its documented sources apply. Within 35 calendar days of completing that evaluation, it applies each applicable patch, creates a dated mitigation plan, or revises an existing one. The plan states the planned actions and a timeframe, and is carried out in that timeframe unless the CIP Senior Manager or delegate approves a revision or an extension (Requirement R2, Parts 2.1 to 2.4, with the same times in CIP-007-6 and CIP-007-7.1).
- **Start of CIP-007-7.1:** under its implementation plan, CIP-007-7.1 takes effect on the first day of the first calendar quarter that is 24 months after the effective date of the order by which the governmental authority approves it. Where no such approval is required, the 24 months run from the adoption by the NERC Board of Trustees. The authority or the jurisdiction may set another date. In the United States, the Federal Energy Regulatory Commission issued its order on 2026-03-19.
- **Until then:** until CIP-007-7.1 takes effect, the entity must comply with CIP-007-6, or with CIP-007-7.1 from one of the early adoption dates that the plan offers. An entity that selects such a date notifies the applicable Regional Entities within 15 calendar days after it. The entity checks which version is in force for it.
- **With the timelines above:** these times apply in addition to the Deployment Timelines: the earlier deadline governs, and a mitigation plan does not replace an exception under section 4.

---

## 2. Patch testing

**Source and integrity check.** Before a patch is tested or deployed, confirm that it comes from a trusted source and check its integrity, for example against the publisher's signature or hash. This applies to every patch, Emergency patches included. A patch that fails the check is not tested or deployed. For security patches, the check is a legal duty for the entities within the scope of Implementing Regulation (EU) 2024/2690 (Annex, point 6.6.1(c)), which the [NIS 2 Implementation Annex](../compliance/annex-nis-2-implementation.md) names. For all others it is the organization's own rule, in line with NIST SP 800-40 Rev. 4, sections 2.3.1 and 2.3.2. For OT patches, section 11.2.2 of the [OT/ICS Security Standard](ot/standard-ot-ics-security.md) also applies.

**Further duties of the entities within the scope of Implementing Regulation (EU) 2024/2690** (Annex, points 6.6.1 and 6.6.2), Emergency patches included:

- They apply each security patch within a reasonable time after it becomes available (point 6.6.1(a)). The Deployment Timelines in section 1 set the latest time.
- They test each security patch before it is applied in a production system (point 6.6.1(b)). Section 2.2 does not lift this duty. The point does not say how long or how deep the test must be, so an Emergency patch can get a short test that fits the 24 hours.
- Where no patch is available, or they choose not to apply one because its disadvantages outweigh its cybersecurity benefits, they take additional measures and accept the residual risk (point 6.6.1(d)). They document and substantiate the reasons for not applying a patch (point 6.6.2). Section 4 applies.

### 2.1 Staging requirement

Standard patch classifications (Critical, High, Medium, Low) require deployment to a staging environment before production. The staging environment must be representative of the production configuration being patched.

Patches of operating systems and applications are deployed automatically where possible, as item 4.6.3 of the [Information Security Policy](../security/policy-information-security.md) requires, after the tests of this section. An asset that has to be patched by hand is marked as such and tracked in the compliance dashboard (section 7.1).

### 2.2 Emergency patch exception

Emergency patches may be deployed directly to production without prior staging when the 24-hour window makes staging impractical. The entities within the scope of Implementing Regulation (EU) 2024/2690 still test the patch before production, as the start of section 2 sets. Direct-to-production Emergency deployments must include:

1. Pre-deployment backup or snapshot of affected systems.
2. Rollback plan documented before deployment commences.
3. Enhanced post-deployment monitoring for a minimum of 24 hours.
4. Retrospective staging validation completed within 72 hours of production deployment.

### 2.3 Regression testing

Before any Standard patch is promoted to production, IT Operations and the relevant System Owner must complete the following regression-testing checklist and record the result against each item:

| # | Check | Pass / Fail | Notes |
| --- | --- | --- | --- |
| 1 | Service availability: critical functions operational post-patch | | |
| 2 | Integration points: downstream and upstream dependencies unaffected | | |
| 3 | Security configuration: patch has not altered security-relevant settings | | |
| 4 | Performance baseline comparison (where applicable) | | |

The completed checklist is retained with the change record.

---

## 3. Deployment authorization

Authorization follows the change class determined in section 1, including its Emergency and High-risk rules; the pathways below apply to patches that those rules do not reclassify.

| Classification | Authorization Pathway |
| --- | --- |
| **Emergency** | Emergency change per the change management procedure: CIO or equivalent authorization and CISO approval (verbal or written) before deployment; CAB notified post-deployment within 2 hours; retrospective CAB review within 5 business days |
| **Standard Critical** | CAB approval via Normal change request; expedited CAB review within 24 hours of submission |
| **Standard High** | CAB approval via Normal change request; standard review cycle |
| **Standard Medium / Low** | Standard change request or inclusion in scheduled maintenance window; CAB approval not required where the patch matches an approved standard-change template within a pre-approved maintenance window |

All deployments, regardless of classification, must be documented in the ITSM platform with the patch identifier, affected systems, deployment timestamp, and post-deployment verification result.

Where an emergency kept an entity within the scope of Implementing Regulation (EU) 2024/2690 from following the regular change management procedures, it also documents there the result of the change and why the procedures could not be followed (Annex, point 6.4.3).

---

## 4. Exceptions and deferrals

Where an operational dependency prevents patching within the required SLA, for example, system stability risk, vendor-imposed patching constraints, or application compatibility issues, a formal exception must be raised before the SLA deadline lapses.

| Requirement | Detail |
| --- | --- |
| **Approval authority** | Approval through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md), with CISO co-approval, or in an area of the CISO that of the CISO's superior, for all (security-related) exceptions in addition to, not in place of, the risk-tier approver. |
| **Risk rating** | A deferral of an Emergency-severity item (an actively exploited vulnerability) is assigned at least a High risk rating, so the risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (§4.2.2) routes its approval to the Executive Committee or Board Risk Committee. This is a risk-rating floor for actively-exploited items, not a per-document approver override, and it is at least as strong as any prior fixed sign-off. |
| **Documentation** | Business justification; risk assessment; compensating controls implemented; target remediation date. |
| **Maximum deferral** | Per the exception maximums in [`procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md) section 6 (the single source of truth): 30 days for Emergency (mapped to Critical for exception duration), Critical and High; 90 days for Medium and for Low. The same limit holds for the first term and for each renewal. |
| **NERC CIP systems** | An exception or deferral does not extend the NERC CIP times in section 1. |
| **Compensating controls** | Required for all Critical and High deferrals. Examples: network isolation, WAF rule, egress restriction, enhanced monitoring. |
| **Register** | All exceptions logged in the Exception Register with status and review dates tracked. |
| **Review** | Open exceptions reviewed monthly by IT Operations and the CISO. A deferral extended beyond its class maximum is a renewal under §4.3.5 of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (original approving authority, then ERC, for a High or Critical exception with the original approving authority again, then Board Risk Committee) and must stay within the §4.3.4 cumulative ceiling. |

---

## 5. End-of-life system management

End-of-life (EOL) systems no longer receive security patches from vendors. No EOL system is permitted in production without an exception approved through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (with CISO co-approval, or in an area of the CISO that of the CISO's superior, as a security-related exception), consistent with the Production Security Requirements Standard. Such an exception is rated at least High risk, so that pathway routes its approval to the Executive Committee or Board Risk Committee (section 11 of the [Production Security Requirements](standard-production-security-requirements.md)), and each term is at most 30 days (section 11.2 of the [Security Baseline and Standards Reference](../dev-security/standard-security-baseline-and-standards-reference.md)).

Upon a system reaching EOL status:

1. IT Operations immediately notifies the relevant System Owner and the CISO.
2. An EOL system in production is escalated to the CIO immediately, as section 5 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) requires.
3. The exception must be approved by the EOL date. Without it, the system does not stay in production after that date: it is upgraded, replaced, or taken out of service. A plan to decommission it is documented within 30 days; that time does not replace the exception.
4. Where the exception is approved, enhanced compensating controls are mandatory: network segmentation, access restriction, and continuous monitoring.
5. EOL status and associated exceptions are reviewed monthly until the system is decommissioned or replaced.

EOL tracking is maintained in the asset register, with automated alerts at 180, 90, and 30 days before each asset's EOL date as specified in the Vulnerability Management Procedure.

---

## 6. Third-party and open-source library patching

Application dependencies, including open-source libraries, third-party SDKs, and container base images, are subject to the same patch SLA table as infrastructure assets.

1. **Software Bill of Materials (SBOM):** Development Teams maintain an SBOM for each production application. SBOMs are updated on every release and reviewed for newly published vulnerabilities weekly.
2. **SCA pipeline integration:** Software Composition Analysis (SCA) tooling is integrated into the CI/CD pipeline. Builds that introduce or fail to remediate High or Critical dependency vulnerabilities are blocked from promotion to production. The only way past the block is an exception approved under section 4 before the promotion; this is the exception that the row "Vulnerability gate" of the [Release Management Procedure](procedure-release-management.md) means. That procedure sets how a release is deployed.
3. **SAST integration:** Static Application Security Testing (SAST) is run on every commit. Findings are triaged and remediated under the same severity classification and SLA framework as infrastructure patches.
4. **Container base images:** Container images are rebuilt against patched base images within the same SLA timelines as server-class systems. Deployed container images are rescanned weekly.

---

## 7. Monitoring and reporting

### 7.1 Patch compliance dashboard

IT Operations maintains a real-time patch compliance dashboard covering all in-scope assets. The dashboard displays:

- Assets patched within SLA vs. overdue, by classification.
- Open exceptions count and age.
- EOL assets in production.
- Emergency patch deployment status and post-deployment verification state.

### 7.2 SIEM alerting

The SIEM generates an alert if a Critical or High patch has not been deployed within its SLA. Alerts are routed to IT Operations and the CISO. Unacknowledged alerts escalate to the CIO after 4 hours for Critical and 24 hours for High.

### 7.3 Reporting

| Report | Frequency | Audience |
| --- | --- | --- |
| Patch compliance report | Monthly | CISO |
| Exception status review | Monthly | CISO, relevant System Owners |
| Programme effectiveness summary | Quarterly | Enterprise Risk Committee (ERC) |
| Annual programme review | Annual | CISO, CIO, Internal Audit |

### 7.4 Key metrics

| Metric | Target |
| --- | --- |
| Emergency patch deployment by the deadline defined in [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) section 2, including its initial classification and reclassification rules | 100% |
| Critical patch deployment within classification SLA | 100% |
| High patch deployment within 14 days | ≥ 95% |
| Medium patch deployment within 30 days | ≥ 90% |
| EOL assets in production without approved exception | 0 |
| Open Critical/High exceptions beyond maximum deferral | 0 |

---

## 8. Evidence retention

| Record Type | Retention Period |
| --- | --- |
| Patch deployment records (ITSM tickets, change records, verification evidence) | 3 years |
| Exception records (approvals, risk assessments, compensating control documentation) | 7 years |
| Emergency patch authorization records | 7 years |
| EOL risk acceptance records | 7 years from date of decommission or acceptance |

Retention timelines are subject to the Records Retention and Destruction Standard. Records must be retrievable for audit purposes within 5 business days of a request.

---

## Framework alignment

The NIST SSDF v1.1 column maps the software development and maintenance activities within each control area, including application and dependency vulnerabilities; it does not establish coverage of infrastructure-only activities or complete implementation of each cited task.

| Control Area | NIST SP 800-40r4 | NIST SSDF v1.1 | ISO/IEC 27001:2022 | CSA CCM v4.1 | CIS Controls v8.1 | COBIT 2019 |
| --- | --- | --- | --- | --- | --- | --- |
| Patch planning and classification | SP 800-40r4 §2.3.1, §3.2 to 3.4 (prioritization; inventory; risk-response scenarios; maintenance groups) | RV.2.1 | A.8.8 | TVM-08, TVM-01 | Control 7.1 | DSS05.07 |
| Patch testing | SP 800-40r4 §2.3.1 (Prepare to deploy the patch) | N/A | A.8.8 | CCC-02 | N/A | BAI07.03, BAI07.04, BAI07.05 |
| Deployment authorization | SP 800-40r4 §2.3.1, §2.3.2 (scheduling through enterprise change management; deploy the patch) | RV.2.2 | A.8.8 | TVM-08, CCC-01 | Control 7.3 | BAI06.01 |
| Exception governance | SP 800-40r4 §3.5.5 (Exceptions to maintenance plans) | RV.2.2 | A.5.36 | GRC-04 | Control 7.2 | APO12.06 |
| EOL lifecycle management | SP 800-40r4 §3.5.4 (Maintenance plans for Scenario 4, unpatchable assets) | PW.4.4, RV.2.2 | A.8.8 | DCS-07 | 2.2 | BAI09.03, DSS05.07 |
| Third-party / library patching | SP 800-40r4 §3.7 (Consider software maintenance in procurement) | RV.1.1, RV.2.2 | A.8.8 | TVM-06 | 16.4, 16.5, 7.7 | DSS05.07 |
| Monitoring and reporting | SP 800-40r4 §2.3.4, §3.6 (Monitor deployed patches; actionable enterprise-level patching metrics) | N/A | A.8.8 | TVM-11 | Control 7.7 | MEA01.04 |

The **Treasury Board of Canada Secretariat Patch Management Guidance** (held text marked as modified 2025-12-08) is the parallel Government of Canada reference, paraphrased here. Its §3 sets out a six-phase lifecycle (notification, assessment, acquisition, testing, deployment and validation). Table 3-1, in the §3 deployment schedule subsection that its §4 numbers 3.2.1, summarizes a CCCS suggested schedule: extreme priority as an emergency within 48 hours, high within two weeks, medium at the next major update or within three months, and low at the next major update or within one year. The guidance says the schedule only suggests timelines and that an organization should weigh its risk tolerance, exposure and threat profile, and its Figure 3-2 flowchart keeps the 48-hour emergency schedule for extreme-impact vulnerabilities with a risk of significant collateral damage. Its priorities come from a risk assessment, while section 1 of this procedure classifies by CVSS score and exploitation status, so no classification here is claimed to be equivalent to a Table 3-1 priority. Its §4 (Emergency patch management) ties government-wide emergency patching to the GC Cyber Security Event Management Plan, starting from a CCCS Cyber Flash after which departments are required to assess their exposure, and its §6 lists sample key performance indicators (for example, automated-patching coverage and the share of patches deployed within the suggested schedule) comparable to section 7.4. CCCS ITSB-96 (Security Vulnerabilities and Patches Explained), which the guidance names as the source of Table 3-1 and of its patch-priority factors, is not held in the reference base; confirm its timelines against the bulletin before relying on them. <!-- ref-absence: ITSB-96 | Security Vulnerabilities and Patches Explained -->

The Treasury Board Directive on Security Management (held text marked as modified 2019-07-01), Appendix B, requires change management to consider the security impacts of proposed changes (B.2.3.3.1) and requires corrective actions, such as patches and updates, within defined timelines and on an emergency basis where required (B.2.3.7.3). For small and medium organizations, the CCCS Baseline Cyber Security Controls for Small and Medium Organizations (held text V1.2, dated February 2020) §3.2 recommends automatic patching for all software and hardware or a full vulnerability and patch management solution (BC.2.1), and a risk assessment on replacing anything that cannot update automatically, with a business process for regular manual updates of anything kept (BC.2.2). Vulnerability identification, risk assessment and time-limited risk acceptance under the Government of Canada Guideline on Vulnerability Management are mapped in the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md). A Government of Canada reference here does not establish implementation, conformity or compliance.

---

**End of Document**
