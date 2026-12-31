# Security Baseline and Standards Reference

**Document Title:** Security Baseline and Standards Reference\
**Document Type:** Standard\
**Version:** 3.3.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Officer\
**Approving Authority:** Chief Information Officer\
**Related Documents:** [`dev-security/standard-developer-security-requirements.md`](standard-developer-security-requirements.md), [`dev-security/standard-devops-security-requirements.md`](standard-devops-security-requirements.md), [`dev-security/standard-security-quick-reference.md`](standard-security-quick-reference.md), [`security/policy-information-security.md`](../security/policy-information-security.md), [`governance/charter-governance-library.md`](../governance/charter-governance-library.md), [`security/roadmap-post-quantum-cryptography.md`](../security/roadmap-post-quantum-cryptography.md), [`security/policy-encryption-and-key-management.md`](../security/policy-encryption-and-key-management.md), [`dev-security/guideline-ai-coding-assistant-security.md`](guideline-ai-coding-assistant-security.md), [`security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md), [`operations/standard-production-security-requirements.md`](../operations/standard-production-security-requirements.md), [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md), [`privacy/jurisdictions/annex-privacy-canada.md`](../privacy/jurisdictions/annex-privacy-canada.md), [`governance/policy-exception-and-risk-acceptance-management.md`](../governance/policy-exception-and-risk-acceptance-management.md), [`security/standard-authentication-and-password-management.md`](../security/standard-authentication-and-password-management.md)\
**Classification:** Public\
**Category:** Developer Security\
**Review Frequency:** Annual or upon material threat, regulatory, or framework change\
**Repository Path:** [`dev-security/standard-security-baseline-and-standards-reference.md`](standard-security-baseline-and-standards-reference.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose and scope

This document establishes the security framework, governing principles, data classification model, identity architecture, and network security model applicable to all computing environments, development programmes, and activities within an organization's security boundary. It applies to all cloud environments, all internal and outsourced development, and all personnel, contractors, and service providers with access to organizational systems, data, or code repositories.

All requirements in the developer security requirements, DevOps security requirements, and production security requirements standards flow from this document. When this document conflicts with any subordinate standard, this document takes precedence.

---

## 2. Governing framework hierarchy

In the event of conflict, higher layers take precedence.

### 2.1 Layer 1: statute and regulation

| Obligation | Jurisdiction | Relevance |
| --- | --- | --- |
| PIPEDA / Quebec Law 25 | Canada | Personal data processing, breach notification, cross-border transfer accountability |
| Canada AI governance (Treasury Board Directive on Automated Decision-Making; AIDA lapsed) | Canada | AI system governance; high-impact AI (AIDA not in force; the Treasury Board Directive on Automated Decision-Making is binding on federal institutions subject to the Policy on Service and Digital and on agents of Parliament, Directive sections 8.1 and 8.3, for systems in use, developed or procured after 1 April 2020, that make administrative decisions or related assessments about clients, or help to make them, sections 1.2 and 5 and Appendix A; for older systems, see section 7.2 of the [AI Compliance Policy](../ai/policy-ai-compliance.md)) |
| Criminal Code of Canada (cybercrime provisions) | Canada | Unauthorized access, data destruction |
| State and provincial breach notification laws | Multiple | Customer and partner data exposure |
| GDPR (Article 3 territorial scope) | EU | Processing in the context of an EU establishment of the controller or processor, wherever the processing takes place (Art. 3(1)); processing of personal data of data subjects who are in the Union by a controller or processor not established there, where it relates to offering them goods or services or monitoring their behaviour within the Union (Art. 3(2)); processing by a controller not established in the Union, in a place where Member State law applies by virtue of public international law (Art. 3(3)) |
| Union Customs Code (Regulation (EU) No 952/2013), Articles 38 and 39 | EU | Authorized Economic Operator (AEO) status and criteria where the organization holds or applies for AEO status |
| UK AEO legislation | UK | Where the organization holds or applies for AEO status in the UK, apply the Taxation (Cross-Border Trade) Act 2018 and the Customs (Import Duty) (EU Exit) Regulations 2018 for customs simplification (AEOC). For security and safety (AEOS), apply the Union Customs Code (Regulation (EU) No 952/2013), Commission Delegated Regulation (EU) 2015/2446 and Commission Implementing Regulation (EU) 2015/2447 as assimilated law under the European Union (Withdrawal) Act 2018 and as amended by the Customs Safety and Security Procedures (EU Exit) Regulations 2019. For AEOC and AEOS in Northern Ireland, the Union Customs Code and those two Commission Regulations apply under the Windsor Framework and the European Union (Withdrawal) Act 2018 (HMRC Customs Technical Handbook (AEO), section 1.7). |
| EU AI Act (Regulation (EU) 2024/1689) | EU | Providers, deployers, importers, distributors, and others that Article 2(1) names, in some cases also outside the EU; for exceptions, duties, and dates, see the [EU annex](../ai/jurisdictions/annex-ai-european-union.md) |

This table is not complete. Other laws on security can bind an organization that they cover, for example:

- in the EU, [NIS 2](../compliance/annex-nis-2-implementation.md), through national law, and, for financial entities and ICT third-party service providers, [DORA](../compliance/financial-services/annex-dora-implementation.md);
- in the United States, the [HIPAA Security Rule](../compliance/healthcare/annex-healthcare-united-states.md) (45 CFR Part 164, Subpart C); for those who hold or need an authorization under the banking, insurance, or financial services law of New York, 23 NYCRR Part 500; and, for businesses under the FTC that are significantly engaged in financial activities, such as tax preparation or a retailer's own credit card, the FTC Safeguards Rule, 16 CFR Part 314 (see the [financial services annex](../compliance/financial-services/annex-financial-services-sector-requirements.md)).

For more Canadian rules on AI, see section 5.4.

### 2.2 Layer 2: primary security frameworks

| Framework | Version | Role |
| --- | --- | --- |
| CSA Cloud Controls Matrix (CCM) | v4.1.0 | Primary cloud security control framework. 207 controls across 17 domains. |
| CSA AI Controls Matrix (AICM) | v1.1.0 | AI-specific controls. Mandatory for all AI/ML workloads. |
| COBIT | 2019 | IT governance framework. Process-level traceability for audit and board reporting. |
| ISO/IEC 27001:2022 | 2022 | Information Security Management System (ISMS). |
| ISO/IEC 27002:2022 | 2022 | Security controls implementation guidance. |
| NIST SSDF | SP 800-218 Version 1.1 and SP 800-218A (Secure Software Development Practices for Generative AI and Dual-Use Foundation Models: An SSDF Community Profile) | Secure-by-design development. Mandatory for all net-new development. SP 800-218A applies to all AI and ML workloads. |
| OWASP ASVS | v5.0.0 | Application security testing baseline. |
| NIST FIPS 203 (2024), NIST FIPS 204 (2024) and NIST FIPS 205 (2024) | August 2024 | Post-quantum cryptography standards: ML-KEM key encapsulation, ML-DSA digital signatures, and SLH-DSA stateless hash-based digital signatures, respectively. |

### 2.3 Layer 3: internal governance documents

The governance library includes authoritative artefacts in the following areas: information security policy; secure development and engineering policy; acceptance into service policy; identity and access management policy; privileged access management standard; authentication and password management standard; encryption and key management policy; privacy and data governance policy; network security and segmentation standard; logging and monitoring standard; physical security of IT infrastructure standard; remote working security standard; penetration testing and red team programme standard; bring-your-own-device policy; media handling and transport procedure; cloud exit and data portability standard; change management procedure; vulnerability management procedure; incident response procedure; AI compliance policy; AI governance and ethics framework; AI security and risk standard; post-quantum cryptography readiness roadmap.

### 2.4 Layer 4: architectural standards

Current architectural authority documents define infrastructure delivery standards, network design, and approved tooling. Adopting organizations should maintain a current-state register of approved platforms, tooling, and vendor assignments.

### 2.5 Participation-based programme obligations

Participation in the programmes below is voluntary. Programme requirements set in statute or regulation belong in Layer 1 (for example, EU Authorized Economic Operator status and criteria under Articles 38 and 39 of the Union Customs Code). Apply other programme requirements where the organization participates, subject to applicable statute and regulation. Participation obligations bind participating organizations only within the programme's scope and carry no general precedence over Layer 2, Layer 3 or Layer 4. Refer any actual conflict with any of those layers to the Chief Information Officer as owner of this standard.

| Obligation | Jurisdiction | Relevance |
| --- | --- | --- |
| Sector programme obligations (for example, the BASC International Standard) | Latin America / Global | Customs and trade security where the organization participates in a sector programme (for example, Latin American operations under BASC) |
| Trade-facilitation programme obligations (for example, a programme under the WCO SAFE Framework) | Global | Customs data integrity and trade security where the organization participates in a programme under the WCO SAFE Framework (for example, an Authorized Economic Operator programme). The statutory criteria for the EU and UK AEO programmes are in Layer 1. |
| Trusted-trader programme obligations (for example, CTPAT) | USA | Cross-border trade security where the organization participates in CTPAT |
| Voluntary codes of conduct (for example, the Voluntary Code of Conduct on the Responsible Development and Management of Advanced Generative AI Systems) | Canada | Generative AI development and management where the organization is a signatory; the code binds only its signatories, by their commitment, and does not change existing legal obligations |

---

## 3. Core security principles

Deviations require a formal exception through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md), with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions in addition to, not in place of, the risk-tier approver.

| Principle | Statement |
| --- | --- |
| **Secure by Design** | Security controls are built in from the first design decision. Not added after build. |
| **Zero Standing Privilege** | No person or service account holds permanently elevated access, except for the monitored break-glass accounts. All other privileged access is time-bound, approved, and recorded. |
| **Least Privilege** | Every identity receives only the permissions required to perform its defined function. |
| **Default Deny** | All access, network flows, and service-to-service communication is denied by default. Only explicitly approved flows are permitted. |
| **Separation of Environments** | Production, Test, and Dev are distinct environments with dedicated identity domains, network segments, and access controls. No shared credentials or paths between them. |
| **Immutable and Auditable** | All significant actions generate audit records that cannot be deleted by the actor. Logs are forwarded to the SIEM immediately. Backup repositories use immutable (WORM) storage. |
| **Data Residency First** | Data of every classification in section 4 is hosted in primary cloud regions by default. Non-default hosting requires a risk assessment, an exception through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) with Legal sign-off, and privacy impact assessment where personal data is involved. |
| **Encryption Everywhere** | Data in transit of every classification, and data at rest, must be encrypted as rule 4.7.2 of the [Information Security Policy](../security/policy-information-security.md) sets. That rule also sets which algorithms, keys, and cryptographic modules may be used, how an exception is approved, and the limit for a system bound by the Australian ISM (June 2025). Section 8 of the [Network Communications Security Policy](../security/policy-network-communications-security.md) also applies to network traffic; where it names another protocol than the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md), that row governs. Data in use must be protected through secure enclaves or hardware encryption where supported, as the In Use row of that section sets. TLS must be version 1.3 (or stronger); its post-quantum key exchange follows the hybrid position, the key combiner rule and the ISM applicability limits of the Target PQC algorithms section, and the new-build requirement of the Phase 3: Pilot and new systems section, of the [Post-Quantum Cryptography Readiness Roadmap](../security/roadmap-post-quantum-cryptography.md). Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of that roadmap governs. RC4, 3DES, SSL and TLS 1.0/1.1/1.2 must not be used; for 3DES in an old IPsec tunnel, that In Transit row sets the only way to an exception. NTLMv1 must not be used. |
| **Supply Chain Integrity** | All third-party code, libraries, models, and services are evaluated before use. Software Bill of Materials (SBOM) maintained for all applications. |
| **Privacy by Design** | Personal data processing is minimized and purposeful. Privacy Impact Assessments (PIAs) completed before any new system processing personal data is deployed. |
| **Crypto-Agility** | Cryptographic implementations must be crypto-agile as section 5.1 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) and the Crypto-agility section of the [Post-Quantum Cryptography Readiness Roadmap](../security/roadmap-post-quantum-cryptography.md) set, including the remediation route for a system that cannot rotate an algorithm by configuration; this baseline does not restate those rules. |

---

## 4. Data classification

| Classification | Description | Examples |
| --- | --- | --- |
| **Public** | Approved for unrestricted external disclosure. | Marketing materials, public website content |
| **Controlled** | May be shared externally on demand where disclosure poses low risk. | Product overviews, proposals, general client communications |
| **Internal** | For organizational internal use only. | Operational procedures, internal reports |
| **Confidential** | Sensitive business data requiring controlled access. | Customer records, financial data, contracts, trade data, personnel information |
| **Restricted** | Highest sensitivity; access strictly controlled. | Credentials, encryption keys, audit logs with PII, investigation materials |

Always classified as Confidential or Restricted regardless of context: personal identifiable information (PII); payment data; customs declarations; salary and HR data; credentials and API keys; architecture diagrams containing security controls; incident response documentation; AI training datasets containing personal data.

---

## 5. Regulatory obligations

This section does not cover every law. Section 2.1 names others that can apply.

### 5.1 Canadian privacy law

Quebec Law 25 requires: a privacy impact assessment before any project to acquire, develop, or overhaul an information system or electronic service delivery system involving the collection, use, communication, keeping, or destruction of personal information (s. 3.3) and before communicating personal information outside Quebec (s. 17); prompt breach notification to the provincial privacy regulator for a breach presenting a risk of serious injury (the Act's standard is promptness; it sets no fixed hour-count); a person in charge of the protection of personal information (s. 3.1, held by the person exercising the highest authority, who may delegate the function in writing). See the privacy management programme charter for the full privacy governance model.

### 5.2 Trade security compliance (sector programmes such as BASC)

Where the organization participates in a sector programme for trade security (for example, BASC), the IT obligations of that programme apply; for BASC, the BASC International Security Standard provisions the organization reviewed (6.0.2/6.0.3 (2022)) cover, within the certified scope, documented access controls to logistics and trade systems, protection of customs and shipment data, supply chain integrity controls, and incident response and reporting for trade operations. Confirm them against the programme's current standard and the organization's certified scope; IT responsibilities should be mapped in a dedicated compliance register.

### 5.3 Trusted-trader programmes (for example, CTPAT)

Where the organization participates in a trusted-trader programme (for example, CTPAT), that programme's requirements apply; for CTPAT, examples reported from its criteria include a documented cybersecurity programme, password and access control standards, periodic security assessments, and business partner vetting, and the criteria vary by entity type. The CTPAT Minimum Security Criteria for U.S. Customs Brokers (March 2020, Publication Number 0990-0420) are held in the reference base, but the criteria for other entity types are not held in the reference base; confirm the current criteria for the organization's entity type against the programme directly before treating this reference as verified. <!-- ref-absence: CTPAT Minimum Security Criteria - Air Carriers | CTPAT Minimum Security Criteria - Mexican Long Haul Highway Carriers | CTPAT Minimum Security Criteria - Rail Carriers | CTPAT Minimum Security Criteria - U.S. Exporters | CTPAT Minimum Security Criteria - Third Party Logistics Providers | CTPAT Minimum Security Criteria - Sea Carriers | CTPAT Minimum Security Criteria - U.S. Importers | CTPAT Minimum Security Criteria - Consolidators | CTPAT Minimum Security Criteria - U.S. Highway Carriers | CTPAT Minimum Security Criteria - Foreign Manufacturers | CTPAT Minimum Security Criteria - U.S. Marine Port Authority & Terminal Operators --> Refer to the authentication and password management standard and the penetration testing programme standard.

### 5.4 AI regulation

Canada has no in-force federal AI statute. AIDA (proposed as Part 3 of Bill C-27) lapsed at the January 2025 prorogation and is not in force; treat it as a lapsed planning indicator, not a compliance target. For the EU AI Act, U.S. state and municipal laws, and other laws on AI, see section 7 of the [AI Compliance Policy](../ai/policy-ai-compliance.md). The current Canadian instruments include the Treasury Board Directive on Automated Decision-Making (binding on federal institutions subject to the Policy on Service and Digital and on agents of Parliament, Directive sections 8.1 and 8.3, for systems in use, developed or procured after 1 April 2020, that make administrative decisions or related assessments about clients, or help to make them, sections 1.2 and 5 and Appendix A; for older systems, see section 7.2 of the [AI Compliance Policy](../ai/policy-ai-compliance.md)), the federal Voluntary Code of Conduct on Generative AI (voluntary), and, since 1 January 2026, section 8.4 of the Ontario Employment Standards Act, 2000, with O. Reg. 476/24. Under it, an employer with 25 or more employees on the day of the posting, as a rule counted together with associated or related businesses under section 4 of that act, must say in a public posting for a job to be performed in Ontario, or partly outside it where that part continues the work in Ontario, that it uses AI to screen, assess, or select applicants; for conditions and exceptions, such as employment under federal jurisdiction, see section 3 of that act and the [Canada annex](../ai/jurisdictions/annex-ai-canada.md). PIPEDA remains the in-force federal private-sector privacy law. Had AIDA been enacted (it lapsed and, per a June 2025 ministerial statement not held in the reference base, is reported not to return in its original form, which an adopter confirms directly), it would have required, in accordance with regulations, an assessment of whether an AI system was high-impact, risk-identification and mitigation measures for high-impact systems, transparency, and record-keeping (not the Treasury Board algorithmic impact assessment process); monitor for any successor AI-governance instrument. Refer to the AI and agentic development security standard for AI security requirements. <!-- ref-absence: AIDA ministerial statement | Artificial Intelligence and Data Act ministerial statement -->

---

## 6. Cloud hosting policy

**Default:** Primary cloud region designated by the organization.

**Non-default hosting process:** Initiate data residency risk assessment; Legal and Compliance review; PIA where personal data is involved; approval through the §4.2.2 risk-tier pathway of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) with Legal sign-off; recorded in Exception Register; the exception's term and renewal follow section 4.3 of the [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md).

**Multi-cloud:** Multiple cloud platforms may be approved for specific workloads. All multi-cloud workloads must comply with this security baseline and be included in SIEM monitoring.

**AI service residency:** Some AI services may not be available in preferred cloud regions. Any project using such a service must complete the non-default hosting exception process before deployment. For an AI coding assistant, where the vendor cannot satisfy data residency for a project, the AI tool must not be used on that project, as the Vendor telemetry inventory section of the [AI Coding Assistant Security Guideline](guideline-ai-coding-assistant-security.md) states. Adopting organizations should identify approved fallback services for workloads with contractual data residency requirements.

**Cloud exit:** All cloud services must have a documented exit plan. Section 5 of the [Cloud Exit and Data Portability Standard](../supply-chain/standard-cloud-exit-and-data-portability.md) sets the rules for the plan. Where that section only recommends a plan, this baseline still requires one.

---

## 7. Identity and access architecture

### 7.1 Identity authority

An enterprise identity provider (IdP) serves as the authoritative identity authority for all environments. On-premises identity domains should be separate security boundaries from resource domains. Administrative access must not cross trust boundaries.

### 7.2 Authentication standards

Multi-factor authentication (MFA) is mandatory for all human access; exceptions exist only via the exception path in [`security/standard-authentication-and-password-management.md`](../security/standard-authentication-and-password-management.md) Section 8 (documented compensating control, remediation target date). MFA for privileged accounts, including all Tier 0, Tier 1 and Tier 2 access in section 7.3, must be phishing-resistant (e.g., FIDO2 or certificate-based), as section 5 of the [Authentication and Password Management Standard](../security/standard-authentication-and-password-management.md) and section 4.3.2 of the [Information Security Policy](../security/policy-information-security.md) require. Service accounts must use managed identities, workload identities, or certificate-based authentication wherever technically feasible; a password-based service account is permitted only where no alternative exists and must be documented as an exception with a compensating control and a remediation target date, as section 7 of the [Authentication and Password Management Standard](../security/standard-authentication-and-password-management.md) sets. LDAPS (port 636) is the only permitted directory integration protocol. Kerberos AES-256 is required; RC4 Kerberos must not be used.

### 7.3 Privileged access management

Just-in-time privileged access, approval workflows, and audit trails must be implemented for all privileged access; only the break-glass accounts may hold standing access. PAM tiers:

| Tier | Assets | Controls |
| --- | --- | --- |
| **Tier 0** | Domain Controllers, PKI, PAM, identity services | Privileged access workstation (PAW) only. Phishing-resistant MFA mandatory. Approval mandatory. Session recording mandatory. Rotate every checkout, max 24 hours. |
| **Tier 1** | Hypervisor, storage, backup, virtualization infrastructure | No Tier 0 access. Phishing-resistant MFA and session recording mandatory. Rotate every 24 to 48 hours. |
| **Tier 2** | Application and database servers | No Tier 0/1 access unless explicitly approved. Phishing-resistant MFA mandatory. Rotate every 7 days. |

### 7.4 Service identities

Service identities must be named per approved convention, hold minimum required permissions, be registered in the PAM vault or managed identity registry, and be reviewed quarterly. No service identity may hold standing domain administrator membership. Within the service-account rule of section 7.2, cloud workloads should use platform managed identity for all service-to-service authentication wherever technically feasible.

---

## 8. Network security architecture

All inter-segment communication is default-deny. Production, Test, and Dev are fully segregated with separate identity domains, network segments, and access controls. Storage segments are non-routable. Database segments have no outbound internet access. DMZ systems cannot initiate connections to database, storage, or backup segments. All administrative access is from a privileged access workstation (PAW) or approved jump host only. Perimeter controls include a cloud-based web application firewall (WAF) and next-generation firewalls enforcing north-south traffic policy.

Applications must document required network flows before deployment. No access control list (ACL) or firewall change is permitted without a documented, approved change request; an Emergency change is authorized by the CIO or equivalent before implementation, with the change request created retrospectively per the change management procedure.

---

## 9. Logging and monitoring

Logging is mandatory and is not a post-deployment activity. A SIEM is the primary platform for log aggregation and alerting across Production and Test environments. All systems must forward logs to the SIEM.

### 9.1 Minimum log retention

| Environment | Hot Retention | Archive |
| --- | --- | --- |
| Production / Test | 90 days | 12 months |
| Dev | 30 days | N/A |
| Security logs | The period of the [Data Retention Schedule](../governance/register-data-retention-schedule.md) for that kind of log. In the SIEM: the row for SIEM event logs there (1 year hot and 2 years cold), but workforce network-monitoring telemetry, deep-packet-inspection, application-usage, presence, and device-to-person records keep the period of their own row, and copies that belong to a security incident or an active investigation follow "Workforce monitoring records in the SIEM" there. A kind without a row, outside the SIEM: 12 months minimum; cloud activity logs that are forwarded to the SIEM: 90 days minimum on the platform. A longer period set for that same kind of log, in its own row of the schedule, on another page of this library, or by law, comes first, and so does a legal hold; the general default periods of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md) do not count. A shorter limit set by law, for example for logs that identify a person, stays | Included in the period on the left; for a kind without a row, outside the SIEM, 24 months recommended |

### 9.2 Required log sources: all systems

Authentication events; privileged access events; administrative actions; network boundary events; application errors and security exceptions; backup events; certificate lifecycle events.

### 9.3 Applications additionally log

All authentication attempts; all authorization decisions; all Confidential/Restricted data access events; all API calls with caller, endpoint, response code, and timestamp; significant configuration changes.

### 9.4 Log integrity

Logs must not be modifiable by the actor that generated them. SIEM workspace deletion is restricted to break-glass roles only.

---

## 10. Incident response obligations

- Report any suspected incident immediately to the security team. No silent remediation.
- Preserve evidence. Do not reimage, restart, or modify affected systems without IR team instruction.
- A designated SOC/IR partner or internal incident response capability should be engaged by the CIO/CISO for Priority 1 incidents.
- Limit the harm at once. Under Quebec Law 25 this is a duty of its own, beside the notices: after a confidentiality incident, the organization must take reasonable measures to reduce the risk of injury and to prevent new incidents of the same nature (CQLR c. P-39.1, s. 3.5). The measures follow the containment steps of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md).
- Regulatory breach notification under PIPEDA and Quebec Law 25 is time-critical: as soon as feasible after the organization determines the breach has occurred under PIPEDA (s. 10.1(2) and (6)), and promptly under Quebec Law 25 (neither statute sets a fixed hour-count). The notification triggers, notice to the individual (PIPEDA s. 10.1(3)) and to the persons concerned (Act respecting the protection of personal information in the private sector, CQLR c. P-39.1, as amended by S.Q. 2021, c. 25 (Law 25), s. 3.5, second paragraph), and the breach register are set by sections 6.2 and 9.1 of the [Data Protection and Privacy Breach Response Procedure](../privacy/procedure-data-protection-and-privacy-breach-response.md); this standard does not restate them. The federal breach record follows SOR/2018-64, s. 6, which the Operational requirements (PIPEDA) section of the [Canada privacy annex](../privacy/jurisdictions/annex-privacy-canada.md) describes. The DPO must be notified immediately on any suspected breach involving personal data.

---

## 11. Framework and runtime end-of-life policy

Running application frameworks, language runtimes, or middleware that have reached vendor End-of-Life (EOL) is a security risk. EOL runtimes do not receive security patches. CVEs identified after the EOL date will remain unmitigated permanently. This policy applies to all runtimes including .NET, Node.js, Java, Python, OS versions, database engines, and on-premises middleware.

### 11.1 EOL classification and remediation SLA

| Class | Definition | Remediation SLA | Interim Controls |
| --- | --- | --- | --- |
| **Class 1: Critical** | Runtime EOL for more than 12 months AND a CVE rated CVSS 7.0 or above published against it since EOL | 30 days, or the deadline in section 2 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) for a vulnerability in the runtime, whichever ends first. No extension without an exception approved through the formal exception process in [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (the Section 4.2.2 risk-tier approver, with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions) and documented compensating controls. | Network isolation where feasible; enhanced monitoring; no new features on the affected service. |
| **Class 2: High** | Runtime EOL date has passed and the runtime is not Class 1, OR runtime reaches EOL within 90 days | 90 days for already-EOL, or the deadline in section 2 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) for a vulnerability in the runtime, whichever ends first. For imminent EOL, upgrade in active execution from the 90-day pre-EOL milestone in section 5 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md). | Upgrade plan documented; milestone tracking from the 90-day pre-EOL milestone, as section 5 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) sets. Interim monitoring in place. |
| **Class 3: Medium** | Runtime reaches EOL within 180 days and is not Class 2 | Upgrade plan initiated, with budget and owner assigned, by the 180-day pre-EOL milestone in section 5 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md), and for production systems no later than section 5 of the [Production Security Requirements](../operations/standard-production-security-requirements.md) sets. | Planning and procurement only. |

### 11.2 EOL tracking and enforcement

The infrastructure lead maintains the runtime EOL tracking register, reviewed at each quarterly security review, as section 5 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) states and, for all on-premises and production systems, section 11 of the [Production Security Requirements](../operations/standard-production-security-requirements.md) also states. SIEM alerts fire at 180 days, 90 days, and 30 days before any runtime reaches EOL. DevOps teams must apply cloud governance policy enforcement at management group or subscription level, and CI/CD pipelines must not deploy to EOL runtime versions; sections 6 and 12 of the [DevOps Security Requirements](standard-devops-security-requirements.md) require both controls, and one does not substitute for the other. The cloud governance policy must also block deployment to EOL runtime versions at the subscription or organizational level, subject to a waiver under this section. Policy exceptions require a documented waiver with a maximum 30-day duration, approved through the formal exception process in [Exception and Risk Acceptance Management Policy](../governance/policy-exception-and-risk-acceptance-management.md) (the Section 4.2.2 risk-tier approver, with CISO co-approval, or in an area of the CISO that of the CISO's superior, for security-related exceptions). An exception permitting an EOL runtime, operating system, middleware, or database in production, or an exception permitting, in any environment, any Class 1 EOL runtime (see the table in section 11.1) or any runtime past its end of life with a published CVE rated CVSS 7.0 or above, is rated at least High risk (running unsupported software, especially with an active high-severity vulnerability, is a high-severity exposure), so the Section 4.2.2 risk-tier pathway routes its approval to the Executive Committee or Board Risk Committee. This is a risk-rating floor for end-of-life exceptions, not a per-document approver override.

---

## 12. Framework alignment

| Control Area | ISO/IEC 27001:2022 / ISO/IEC 27002:2022 | CSA CCM v4.1 | NIST SP 800-218 Version 1.1 | OWASP ASVS | Regulatory |
| --- | --- | --- | --- | --- | --- |
| Security governance and principles | A.5 | GRC-01 to 06 | PO.1.1, PO.1.2 | N/A | ISO 37301:2021, COBIT 2019 |
| Data classification | A.5.10 to 5.13 | DSP-01 to 07 | N/A | V14 | PIPEDA, Law 25, GDPR |
| Identity and access | A.5.15 to 5.18 | IAM-01 to 10, IAM-12 to 15 | N/A | V6, V8 | PIPEDA; BASC where the organization participates (example sector programme) |
| Network security | A.8.20 to 8.23 | I&S-03, I&S-09 | N/A | V12 | CTPAT where the organization participates (example trusted-trader programme) |
| Logging and monitoring | A.8.15 to 8.16 | LOG-01 to LOG-07, LOG-09 to LOG-13 | N/A | V16 | Quebec Law 25 |
| Cryptography | A.8.24 | CEK-01 to CEK-07, CEK-09 to CEK-21 | N/A | V11 | FIPS 140-3 guidance |
| Incident response | A.5.26 | SEF-01 to 06 | N/A | N/A | PIPEDA, Law 25 |
| Supplier and third-party | A.5.19 to 5.22 | STA-01 to STA-03, STA-05 to STA-09 | N/A | N/A | Sector and trusted-trader programmes where the organization participates (for example, CTPAT, BASC or WCO SAFE) |
| EOL and vulnerability management | A.8.8 | TVM-01 to 10 | PW.4.4, RV.2.1, RV.2.2 | N/A | BASC where the organization participates (example sector programme) |

---

**End of Document**
