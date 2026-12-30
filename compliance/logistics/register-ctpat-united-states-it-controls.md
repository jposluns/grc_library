# US CTPAT IT and Cybersecurity Compliance Controls Register

**Document Title:** US CTPAT IT and Cybersecurity Compliance Controls Register\
**Document Type:** Register\
**Version:** 1.2.2\
**Date:** 2026-12-30\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/logistics/README.md`](README.md), [`compliance/logistics/annex-logistics-sector-requirements.md`](annex-logistics-sector-requirements.md), [`compliance/logistics/annex-aeo-united-kingdom-cybersecurity.md`](annex-aeo-united-kingdom-cybersecurity.md), [`compliance/logistics/register-ctpat-united-states-msc-controls.md`](register-ctpat-united-states-msc-controls.md), [`compliance/logistics/register-basc-it-responsibilities.md`](register-basc-it-responsibilities.md), [`compliance/policy-compliance-and-audit-management.md`](../policy-compliance-and-audit-management.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../policy-legal-and-regulatory-compliance.md), [`compliance/matrix-grc-compliance-alignment.md`](../matrix-grc-compliance-alignment.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](../../supply-chain/framework-supplier-and-cloud-governance.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../../risk/standard-third-party-and-supply-chain-risk.md), [`dev-security/standard-developer-security-requirements.md`](../../dev-security/standard-developer-security-requirements.md), [`dev-security/standard-devops-security-requirements.md`](../../dev-security/standard-devops-security-requirements.md), [`governance/framework-human-capital-and-ethical-conduct.md`](../../governance/framework-human-capital-and-ethical-conduct.md), [`operations/register-asset-inventory.md`](../../operations/register-asset-inventory.md), [`operations/register-it-security-operations.md`](../../operations/register-it-security-operations.md), [`resilience/plan-it-disaster-recovery.md`](../../resilience/plan-it-disaster-recovery.md), [`resilience/procedure-continuity-and-recovery-testing.md`](../../resilience/procedure-continuity-and-recovery-testing.md), [`resilience/procedure-cross-domain-incident-coordination.md`](../../resilience/procedure-cross-domain-incident-coordination.md), [`security/framework-cryptographic-key-lifecycle.md`](../../security/framework-cryptographic-key-lifecycle.md), [`security/policy-information-security.md`](../../security/policy-information-security.md), [`security/procedure-access-control.md`](../../security/procedure-access-control.md), [`security/procedure-identity-management.md`](../../security/procedure-identity-management.md), [`security/sop-incident-escalation-matrix.md`](../../security/sop-incident-escalation-matrix.md), [`security/standard-authentication-and-password-management.md`](../../security/standard-authentication-and-password-management.md), [`supply-chain/matrix-supply-chain-security-programme-alignment.md`](../../supply-chain/matrix-supply-chain-security-programme-alignment.md), [`supply-chain/procedure-supplier-due-diligence.md`](../../supply-chain/procedure-supplier-due-diligence.md)\
**Classification:** Public\
**Category:** Compliance: Logistics Sector\
**Review Frequency:** Annual and upon material CTPAT criteria update, audit finding, or certification renewal\
**Repository Path:** [`compliance/logistics/register-ctpat-united-states-it-controls.md`](register-ctpat-united-states-it-controls.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This register documents the organization's implementation status against the IT and cybersecurity-related minimum security criteria of the U.S. Customs-Trade Partnership Against Terrorism (CTPAT) programme. It supports CTPAT membership compliance, annual trade partner profile updates, and pre-certification readiness assessments.

**Programme authority:** U.S. Customs and Border Protection (CBP)\
**UK parallel programme:** Authorized Economic Operator Security and Safety (AEO-S), administered by HMRC\
**Mutual recognition:** A CTPAT and UK AEO-S mutual recognition arrangement is not confirmed by a held source: the WCO AEO Compendium (2020) lists US-United Kingdom only among MRAs being negotiated, so confirm its current status before relying on it. The concluded CTPAT arrangements the Compendium records include EU-US (2012) and Canada-US (June 2008). See [`compliance/logistics/annex-aeo-united-kingdom-cybersecurity.md`](annex-aeo-united-kingdom-cybersecurity.md) for AEO-S IT controls detail.

---

## Programme overview

CTPAT is a voluntary government-business partnership programme administered by U.S. Customs and Border Protection. Members who meet the minimum security criteria receive expedited cargo processing and reduced examination rates at US ports of entry. The held CBP criteria for U.S. Customs Brokers are dated March 2020 and place Cybersecurity as criteria category 4, in the Corporate Security focus area. The held CBP booklet for U.S. Customs Brokers says CTPAT recommends Members implement the new criteria in phases throughout 2019 and that validations based on them begin in early 2020, and the BASC International Norm (2022) refers to "the C-TPAT minimum security criteria adopted in 2020". The held CBP booklet for U.S. Customs Brokers states that the criteria fall into three focus areas holding 12 criteria categories that apply to each entity group eligible for CTPAT membership; the criteria text itself is held only for U.S. Customs Brokers. The grouping of the IT and cybersecurity criteria below is this register's own.

Membership tiers (the held CBP booklet for U.S. Customs Brokers names Tier 1, Tier 2 and Tier 3, the last marked "Importers Only", in its page 11 figure, which sets the labels Certified, Validated and Exceeded under them in that order, and does not define them; each description below is the register's own, so confirm each tier and its benefits against CBP before relying on them):
- **Tier 1: Certified:** Minimum criteria met; CTPAT membership active
- **Tier 2: Validated:** CBP Supply Chain Security Specialist (SCSS) has conducted on-site validation
- **Tier 3: Exceeded (Importers Only):** Consistently exceeds minimum criteria

---

## IT and cybersecurity minimum security criteria

The following table maps each CTPAT IT and cybersecurity minimum security criterion to the organization's control framework and implementation status. The library holds CBP's criteria text only for U.S. Customs Brokers: the CTPAT Minimum Security Criteria for U.S. Customs Brokers (March 2020, Publication Number 0990-0420) and the CTPAT Minimum Security Criteria Booklet for U.S. Customs Brokers (March 2020, CBP Publication # 1109-0520); its other held CBP source of CTPAT criteria text is a cybersecurity checklist job aid, which reflects only the cybersecurity criteria. Each CTPAT Requirement cell is the library's own summary: for U.S. Customs Brokers, confirm it against the held broker criteria before relying on it; for other entity types it is unverified against CBP wording.

**Status rule:** a Status of Implemented is the organization's own assertion and stands only when the Implementation Evidence names organization-specific evidence and Last Reviewed carries a date. Not assessed means no implementation is confirmed; record the evidence and the review date before changing it.

| Criterion ID | CTPAT Requirement | Control Reference | Implementation Evidence | Status | Last Reviewed |
|---|---|---|---|---|---|
| IT-1 | **Access Control**: Implement documented access control procedures limiting system access to authorized personnel. Enforce principle of least privilege. Disable or remove dormant accounts promptly. | [`security/procedure-access-control.md`](../../security/procedure-access-control.md), [`security/procedure-identity-management.md`](../../security/procedure-identity-management.md) | Access provisioning records; quarterly access reviews; account deactivation logs | Not assessed | |
| IT-2 | **Password and Authentication Management**: Enforce password complexity and minimum length. Change passwords as sections 4 and 7 of the [Authentication and Password Management Standard](../../security/standard-authentication-and-password-management.md) set: on suspected compromise, with no periodic change of people's passwords, and for service accounts also at least annually and when a person who knows the password changes. For U.S. Customs Brokers, the held CBP criterion 4.8 also asks for a change on evidence or reasonable suspicion of compromise, and names no interval. Prohibit sharing of credentials. Implement multi-factor authentication as rule 4.3.2 of the [Information Security Policy](../../security/policy-information-security.md) requires. | [`security/procedure-identity-management.md`](../../security/procedure-identity-management.md), [`security/policy-information-security.md`](../../security/policy-information-security.md) | MFA configuration records; password policy enforcement evidence; privileged account MFA attestation | Not assessed | |
| IT-3 | **Vulnerability and Security Management**: Conduct periodic vulnerability assessments or penetration tests. Apply security patches in a timely manner. Maintain current antivirus and endpoint protection. | [`dev-security/standard-developer-security-requirements.md`](../../dev-security/standard-developer-security-requirements.md), [`operations/register-it-security-operations.md`](../../operations/register-it-security-operations.md) | Vulnerability scan reports; patch management records; endpoint protection dashboard | Not assessed | |
| IT-4 | **IT Infrastructure and Network Management**: Deploy firewalls and intrusion detection or prevention systems. Segment networks carrying cargo and logistics data from general corporate traffic. Encrypt data in transit and at rest where operationally feasible. | [`security/framework-cryptographic-key-lifecycle.md`](../../security/framework-cryptographic-key-lifecycle.md), [`dev-security/standard-devops-security-requirements.md`](../../dev-security/standard-devops-security-requirements.md) | Firewall configuration review; network segmentation diagram; encryption-at-rest attestation | Not assessed | |
| IT-5 | **Incident Management and Response**: Maintain a documented cybersecurity incident response plan. Define escalation and notification procedures including notification to CBP when incidents affect supply chain integrity. | [`resilience/procedure-cross-domain-incident-coordination.md`](../../resilience/procedure-cross-domain-incident-coordination.md), [`security/sop-incident-escalation-matrix.md`](../../security/sop-incident-escalation-matrix.md) | Incident response plan; CBP notification runbook; incident logs (current year) | Not assessed | |
| IT-6 | **Cyber Threat Awareness Training**: Train personnel with system access, as applicable to their functions or positions, on the organization's cybersecurity policies and procedures, including the need to protect passwords, passphrases and computer access. For its own programme, BASC International Security Standard 6.0.3 requires the company to "establish and maintain a documented annual training program to make personnel aware of their responsibility to recognize potential security vulnerabilities related to the BASC CSMS", covering, among other items, "Prevention of cybercrimes" (clause 3.2.2); that annual training is BASC's requirement, not a CTPAT one. The held CTPAT job aid sets no training frequency (it lists upon hire, semi-annually, annually, only on cause and other as checklist answers). For U.S. Customs Brokers, the held CBP criteria require a security training and awareness program that covers all of CTPAT's security requirements and say, under 12.1, that security training must be provided to employees, as required, based on their functions and position on a regular basis, and that newly hired employees must receive this training as part of their orientation/job skills training, and, under 12.8, that personnel must be trained, as applicable to their functions or positions, on the company's cybersecurity policies and procedures, including the need to protect passwords/passphrases and computer access; the held booklet says wording such as "regular basis" is used to allow Members to customize their security programs. No held CBP text sets an interval for this training, so the interval is left to the organization's own training programme; for other entity types, confirm the timing against CBP before relying on it. Include phishing recognition, social engineering, and cargo diversion techniques. | [`governance/framework-human-capital-and-ethical-conduct.md`](../../governance/framework-human-capital-and-ethical-conduct.md) | Training completion reports; security awareness attestations | Not assessed | |
| IT-7 | **Hardware and Software Asset Management**: Maintain an inventory of IT hardware and software used in supply chain operations. Implement procedures for secure disposal of storage media containing trade or cargo data. | [`operations/register-asset-inventory.md`](../../operations/register-asset-inventory.md) | Asset inventory register; media disposal records; decommissioning certificates | Not assessed | |
| IT-8 | **Third-Party IT Access Controls**: Assess and manage IT security risks posed by third-party vendors and service providers with access to supply chain systems. Include cybersecurity requirements in vendor contracts. | [`risk/standard-third-party-and-supply-chain-risk.md`](../../risk/standard-third-party-and-supply-chain-risk.md), [`supply-chain/procedure-supplier-due-diligence.md`](../../supply-chain/procedure-supplier-due-diligence.md) | Vendor security assessment records; contract security clauses; third-party access logs | Not assessed | |
| IT-9 | **Business Continuity and Recovery**: Maintain documented procedures for recovering critical supply chain IT systems following a cyber incident or outage. Test recovery capability periodically. | [`resilience/plan-it-disaster-recovery.md`](../../resilience/plan-it-disaster-recovery.md), [`resilience/procedure-continuity-and-recovery-testing.md`](../../resilience/procedure-continuity-and-recovery-testing.md) | Recovery test reports; RTO/RPO records; backup validation logs | Not assessed | |
| IT-10 | **Logging and Monitoring**: Enable and retain audit logs for systems processing cargo, manifests, or trade data. Review logs for anomalous access or activity. | [`operations/register-it-security-operations.md`](../../operations/register-it-security-operations.md) | Log retention configuration; SIEM monitoring evidence; log review records | Not assessed | |

---

## CTPAT-AEO-S control alignment

That CTPAT and UK AEO-S require equivalent IT security controls is not confirmed by a held source. The table below cross-references CTPAT IT criteria with the organization's own AEO-S counterpart for each, its scoping rather than HMRC text, to identify candidate evidence overlaps, each subject to HMRC acceptance requirement by requirement. The held HMRC criteria (UK HMRC AEO security and safety criteria handbook, section 11) set out no IT control requirement: they name the computer system as an area the security and safety risk assessment is to address (section 11.2), and list software providers among the external service providers and expect the business's requirements to be stated in contracts (section 11.14), the held provision nearest to the IT-8 row. The IT security measures named in the held record keeping section (section 8) of the HMRC Customs Technical Handbook (AEO) sit under the record keeping criterion, which section 1.4 of that handbook lists among the AEO-S criteria: as a requirement, appropriate information technology security measures to protect computer systems from unauthorized intrusion and to secure documentation and data (section 8.1); and, as detail the record keeping section states not as a requirement but as what there should be, what procedures should include, what businesses should consider or what actions should normally include, access rights procedures, including the format for setting passwords (section 8.11), the held provision nearest to the IT-1 and IT-2 rows, where the format is among what it says access rights procedures should include; protection of computer systems, where the actions it says businesses should consider name firewalls, anti-virus and other malware protection, a business continuity or disaster recovery plan, back-up routines, logs of each user and their actions and periodic vulnerability management (section 8.10), the held provision nearest to the IT-3, IT-4, IT-9 and IT-10 rows; back-up, recovery, fallback and archiving, where it says there should be satisfactory procedures for archiving records and information and for protection against the loss of information and says what those procedures should include (section 8.9), also near the IT-9 row; and documentation security, where it says actions should normally include dealing with incidents which compromise document security (section 8.12), near the IT-5 row. No held HMRC section names multi-factor authentication or encryption; for U.S. Customs Brokers, the held CBP criteria do (the texts under 4.8 and 4.9 name multi-factor authentication, and criterion 4.12 says all sensitive and confidential data should be stored in an encrypted format).

| CTPAT Criterion | AEO-S Equivalent Requirement | Shared Evidence Possible |
|---|---|---|
| IT-1 Access Control | AEO-S: Appropriate access controls for trade systems | Candidate overlap, subject to HMRC acceptance |
| IT-2 Authentication | AEO-S: Password policy and privileged access management | Candidate overlap, subject to HMRC acceptance |
| IT-3 Vulnerability Management | AEO-S: Regular security reviews and patch management | Candidate overlap, subject to HMRC acceptance |
| IT-4 Network Security | AEO-S: IT infrastructure security including network controls | Candidate overlap, subject to HMRC acceptance |
| IT-5 Incident Response | AEO-S: security procedures reviewed and amended after an incident (handbook §11.4); how security incidents are reported and dealt with, with no recipient named (§11.8, building and boundary security); for cargo units, procedures for how incidents are reported and recorded and what action is to be taken, including reporting to law enforcement or senior management (§11.12, cargo security); notification to HMRC of all changes that may affect AEO status, including disclosure of security incidents, to the AEO Central Site as soon as the change is known or, at the latest, within 14 calendar days of the change, using form C122 (§12.4, notification of changes); under the record keeping criterion, among what the handbook says actions should normally include, dealing with incidents which compromise document security and documented remedial action taken as a result of any actual incidents if applicable (§8.12, documentation security), and among the actions it says businesses should consider, logs where each user and their actions are recorded (§8.10, protection of computer systems), neither stated as a requirement; the organization maps these to IT incidents as its own scoping | Candidate overlap, subject to HMRC acceptance; the HMRC notification (§12.4) is made on form C122, apart from any CBP notification |
| IT-6 Awareness Training | AEO-S: Security awareness training for relevant staff | Candidate overlap, subject to HMRC acceptance |
| IT-7 Asset Management | AEO-S: Documented IT asset inventory | Candidate overlap, subject to HMRC acceptance |
| IT-8 Third-Party Controls | AEO-S: IT security provisions in third-party contracts (the organization's scoping; handbook §11.14 lists software providers among external service providers and expects the business's requirements to be stated in contracts) | Candidate overlap, subject to HMRC acceptance |
| IT-9 Business Continuity | AEO-S: IT continuity provisions | Candidate overlap, subject to HMRC acceptance |
| IT-10 Logging | AEO-S: Audit trail maintenance for trade records | Candidate overlap, subject to HMRC acceptance; retention periods may differ |

See [`compliance/logistics/annex-aeo-united-kingdom-cybersecurity.md`](annex-aeo-united-kingdom-cybersecurity.md) for the organization's full AEO-S IT mapping and its self-assessment.

---

## CTPAT-BASC control alignment

BASC (Business Alliance for Secure Commerce) sets its own IT security requirements, for example in clause 5.2 (Cybersecurity and information technology) of BASC International Security Standard 6.0.3. See [`compliance/logistics/register-basc-it-responsibilities.md`](register-basc-it-responsibilities.md) for the detailed BASC IT mapping. The BASC International Norm (2022) says "The BASC Norm and International Standards Version 6 represents an updated version of our security standards and underlines the importance of our history of partnership with Customs by including all the C-TPAT minimum security criteria adopted in 2020" (held text, lines 191 to 194), but no held CBP text confirms that BASC's IT controls are comparable to CTPAT's; the table below lists candidate overlaps the organization identifies, each to be confirmed against the applicable BASC standard before evidence is reused:

| CTPAT Criterion | BASC Equivalent |
|---|---|
| IT-1 to IT-3 | BASC IT Security: access control, password management, vulnerability management |
| IT-5 | BASC: Incident management and reporting obligations |
| IT-6 | BASC: Information security awareness training requirements |
| IT-8 | BASC: Third-party supplier IT security requirements |

---

## Programme-wide alignment

For a consolidated view of how CTPAT IT controls map to other applicable trade programmes (BASC, PIP, AEO, AEO-S, NEEC, OEA) and to ISO 28000:2022, see [`supply-chain/matrix-supply-chain-security-programme-alignment.md`](../../supply-chain/matrix-supply-chain-security-programme-alignment.md).

The ISO 28000:2022 mapping is unverifiable. ISO 28000:2022 is not held in the reference base; confirm its requirements against the standard before treating an ISO 28000 attribution here as verified. <!-- ref-absence: ISO 28000:2022 -->

---

## Review and maintenance

| Activity | Frequency | Responsibility |
|---|---|---|
| Control status update | Quarterly | Trade Compliance Manager |
| Evidence refresh for annual CBP profile update | Annually (before profile submission deadline) | Chief Compliance Officer |
| Full register review after CTPAT criteria revision | Within 60 days of CBP publication | Chief Compliance Officer |
| Readiness check prior to CBP SCSS validation visit | On notice of scheduled visit | Trade Compliance Manager |

---

**End of Document**
