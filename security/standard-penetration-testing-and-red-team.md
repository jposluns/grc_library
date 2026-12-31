# Penetration Testing and Red Team Standard

**Document Title:** Penetration Testing and Red Team Standard\
**Document Type:** Standard\
**Version:** 2.2.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/policy-information-security.md`](policy-information-security.md), [`security/procedure-vulnerability-management.md`](procedure-vulnerability-management.md), [`security/standard-logging-and-monitoring.md`](standard-logging-and-monitoring.md), [`operations/standard-production-security-requirements.md`](../operations/standard-production-security-requirements.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../risk/standard-third-party-and-supply-chain-risk.md), [`security/procedure-security-incident-response.md`](procedure-security-incident-response.md), [`ai/template-ai-red-team-report.md`](../ai/template-ai-red-team-report.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material threat, framework, or regulatory change\
**Repository Path:** [`security/standard-penetration-testing-and-red-team.md`](standard-penetration-testing-and-red-team.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard defines the requirements for the organization's penetration testing and red team programme. It establishes the minimum scope, frequency, methodology, and reporting requirements for both internal vulnerability assessment and externally conducted penetration testing.

The programme complements the Vulnerability Management Procedure and the Logging and Monitoring Standard by validating that controls are effective in practice, not merely in configuration. Vulnerability scanning identifies what is present; penetration testing determines what is exploitable. Together they provide assurance that the organization's defensive posture reflects its intended security architecture.

This standard supports the Information Security Policy and addresses NIST SP 800-53 Rev. 5 CA-8 (Penetration Testing).

---

## 2. Scope

1. Applies to all in-scope production systems, internet-facing services, internal network infrastructure, cloud environments (cloud platform, AWS, GCP), and enterprise identity provider configurations.
2. Covers external penetration testing (from an unauthenticated attacker perspective), internal network testing (lateral movement and privilege escalation), web and API application testing, and social engineering testing.
3. Applies to the infrastructure programme once systems are live in production.

---

## 3. Governance and accountability

| Role | Responsibility |
| --- | --- |
| **Chief Information Security Officer (CISO)** | Owns this standard; approves scope and Rules of Engagement for each engagement; reviews all findings. |
| **IT Operations** | Coordinates access and deconfliction; coordinates the remediation of findings. |
| **System Owners** | Accountable for remediating the findings in their systems within required timelines ([Vulnerability Management Procedure](procedure-vulnerability-management.md)). |
| **Testing Vendor / Red Team** | Conducts testing per agreed scope and Rules of Engagement; delivers findings report within agreed timelines. |
| **Internal Audit** | Reviews programme compliance and remediation tracking annually. |

---

## 4. Testing programme requirements

The need, scope, frequency, and type of security tests must be set from the risk assessment done under the [Risk Assessment Methodology Procedure](../risk/procedure-risk-assessment-methodology.md). The table below sets the minimum. Where the risk assessment shows a higher risk, the system must be tested more often, more widely, or with more types of test than the table asks. The risk assessment must not lower the minimum. Commission Implementing Regulation (EU) 2024/2690, Annex, point 6.5.2(a), requires the entities in its scope to set the need, scope, frequency, and type of security tests from their risk assessment. Points 6.5.2(b) to (d) also require a documented test method, a record of each test and its results, and mitigating action on critical findings.

| Test Type | Minimum Frequency | Scope |
| --- | --- | --- |
| **External penetration test** | Annual | All internet-facing services, perimeter, and cloud management interfaces |
| **Internal network penetration test** | Annual (may be combined with external engagement) | Internal network lateral movement, directory services and enterprise identity provider attack paths, segmentation validation |
| **Web and API application test** | Annual per material application; before major release for new applications | OWASP Top 10, authentication, authorization, injection, API security |
| **Social engineering test** | Annual (may be integrated with the security awareness programme) | Phishing, vishing, collaboration platform impersonation simulation |
| **Cloud configuration review** | Annual | Cloud platform and cloud productivity platform configuration assessed against CIS Benchmarks |

Where PCI DSS v4.0.1 applies:

- The organization must define, document, and use a penetration testing methodology that covers every element of Requirement 11.4.1. It must keep the results of the tests and of the corrections for at least 12 months.
- Internal and external penetration tests must be done at least once every 12 months and also after any significant infrastructure or application upgrade or change (Requirements 11.4.2 and 11.4.3).
- Where segmentation separates the cardholder data environment from other networks, penetration tests must also cover every segmentation control and method in use, at least once every 12 months and also after any change to them (Requirement 11.4.5). A service provider must do these segmentation tests at least once every six months and also after any change to the controls or methods (Requirement 11.4.6).
- The segmentation tests must follow the organization's defined penetration testing methodology. They must show that the controls and methods work, that they keep the cardholder data environment apart from every out-of-scope system, and that any isolation between systems of different security levels works.
- The organization must correct every exploitable vulnerability and security weakness that a penetration test finds, in line with its risk ranking under Requirement 6.3.1, and must test again to verify the correction (Requirement 11.4.4). The deadlines in section 7 also apply.
- A multi-tenant service provider must support its customers in their external penetration tests (Requirement 11.4.7).

---

## 5. Rules of engagement

Every engagement requires a signed Rules of Engagement (RoE) document before testing begins. The RoE must specify:

1. In-scope systems and services.
2. Explicitly out-of-scope systems (including any systems where testing would cause operational disruption).
3. Authorized testing techniques and any prohibited techniques.
4. Notification contacts to be reached immediately if a critical finding requiring immediate action is discovered during testing.
5. Test window: authorized dates, times, and any change freeze periods to avoid.

Testing against production systems without a signed RoE is prohibited. Discovery of a critical finding during testing, including but not limited to active compromise indicators, credentials exposed in cleartext, or a viable data exfiltration path to sensitive data, must be communicated to the CISO immediately, regardless of whether the agreed test window is ongoing. Signs of a real attack, such as active compromise indicators, are also reported to the SOC immediately, where the SOC lead on duty decides on a cut under section 2.2 of the [Security Incident Response Procedure](procedure-security-incident-response.md). For a threat-led test, the rule on secrecy in section 8.1 comes first.

---

## 6. Reporting

All penetration test results must be reported in writing. Each report must include:

1. Executive summary suitable for presentation to the CIO and senior leadership.
2. Methodology: testing approach, tools used, and phases conducted.
3. Findings with CVSS severity scores assigned to each finding.
4. Evidence: screenshots, proof-of-concept steps, and reproduction instructions.
5. Recommended remediation for each finding, including any quick-win mitigations for Critical and High findings.

Reports are classified Confidential and distributed only to the CIO, CISO, and relevant System Owners. Reports must not be forwarded or shared without CISO approval. A red team report on an AI system follows the [AI Red Team Report Template](../ai/template-ai-red-team-report.md) instead: it is classified Restricted by default, and section 8 there says who receives it.

Testing vendors must not destroy any copy of findings evidence, during or after their contract, until the organization has released that copy for destruction in writing. The organization gives the release only once it holds its own verified copy of all evidence that it still has to keep under the [Data Retention Schedule](../governance/register-data-retention-schedule.md) and, as the last check, the hold check in section 8 of the [Records Retention and Destruction Standard](../governance/standard-records-retention-and-destruction.md) is complete. A copy that a hold or investigation covers is not released. Where the evidence is relevant to a personal data breach, section 5.1 of the [Data Protection and Privacy Breach Response Procedure](../privacy/procedure-data-protection-and-privacy-breach-response.md) also applies.

Vendors must destroy all released copies that they retain within 30 days of report delivery unless a longer retention period is agreed in writing. If the release comes after that period, the vendor must destroy the copy without delay. The vendor must stop the destruction as soon as the organization recalls the release. The vendor must use a method that section 8.1 of the Records Retention and Destruction Standard accepts, and must confirm the method and the date of destruction in writing. The organization logs the destruction in the Destruction Register under section 8.2 of that standard. If the contract ends before the release, the vendor must return the evidence to the organization under Step 3 of the [Supplier Exit and Data Return Procedure](../supply-chain/procedure-supplier-exit-and-data-return.md).

Tester access is limited to the agreed scope and to the test window in the Rules of Engagement. It must be revoked when that window ends, or earlier if it is no longer needed, under sections 5 and 7 of the [Access Control Procedure](procedure-access-control.md).

---

## 7. Remediation timelines

Remediation timelines for penetration-test findings follow the remediation SLAs established in the [Vulnerability Management Procedure](procedure-vulnerability-management.md), which sets exploitation-conditional timelines for Critical findings (a shorter clock where a finding is actively exploited or has a public proof-of-concept) and severity-based timelines for High, Medium, and Low findings. Risk acceptances and exceptions follow that procedure's exception process.

Unresolved Critical and High findings beyond their required timelines are escalated to the CIO and logged in the Risk Register with a documented remediation plan.

---

## 8. Vendor selection and qualification

Every test in section 4, internal or external, must be done by qualified testers who are independent of the systems and teams that they test. Internal testers may do any test except the external penetration test. Where internal testers are used, the organization must give them sufficient resources and must avoid conflicts of interest in the design and the execution of the test. Regulation (EU) 2022/2554 (DORA), Article 24(4), requires independent testers, internal or external, of financial entities other than microenterprises. PCI DSS v4.0.1, Requirement 11.4.2, requires a qualified and organizationally independent tester for internal penetration tests.

External penetration testing must be conducted by a qualified third-party vendor. Vendors must:

1. Hold recognized industry certifications: OSCP, CREST, or equivalent.
2. Sign a non-disclosure agreement (NDA) before engagement commencement. The NDA must cover all findings, evidence, and system information obtained during testing.
3. Be selected through the Supplier Due Diligence Procedure.

The CISO retains final approval authority over vendor selection for all penetration testing engagements.

### 8.1 Threat-led penetration testing

This section applies only to a financial entity that its competent authority has identified for threat-led penetration testing (TLPT) under Article 26(8) of Regulation (EU) 2022/2554 (DORA). It adds to the other sections of this standard, except on secrecy. The scope and the frequency of TLPT are in Pillar 3 of the [DORA Implementation Annex](../compliance/financial-services/annex-dora-implementation.md).

**Secrecy.** Information about a planned or ongoing TLPT goes only to the control team, the management body, the testers, the threat intelligence provider, and the TLPT authority, and only as far as each needs it (Article 4(2)(a) of Commission Delegated Regulation (EU) 2025/1190). This comes before every section that would tell anyone else, such as sections 3, 5, 6, 7, and 9. A critical finding then goes to the control team at once. After the active red team testing phase, the control team lead tells the blue team that the TLPT took place, and the control team gives it the red team test report (Article 12(1) and (3)).

The same Regulation sets further rules for the testers and for each phase of the test. The financial entity must:

1. Contract testers in line with Article 27. If it uses internal testers, it must contract external testers every three tests. A credit institution classified as significant under Article 6(4) of Regulation (EU) No 1024/2013 must use external testers only (Article 26(8)).
2. Use only testers that meet all the conditions of Article 27(1). The testers must be of the highest suitability and reputability. They must have technical and organizational capabilities, and specific expertise in threat intelligence, penetration testing, and red team testing. They must be certified by an accreditation body in a Member State or adhere to formal codes of conduct or ethical frameworks. They must provide an independent assurance or an audit report on the sound management of the risks of the TLPT, including the protection of the entity's confidential information and redress for its business risks. They must be fully covered by professional indemnity insurance, including against misconduct and negligence.
3. Use internal testers only where three more conditions are met (Article 27(2)). The competent authority, or the single public authority designated for TLPT, has approved their use. The competent authority has verified that the entity has sufficient dedicated resources and avoids conflicts of interest in the design and the execution of the test. The threat intelligence provider is external to the entity.
4. Ensure that contracts with external testers require sound management of the TLPT results, and that no processing of the data, including its destruction, creates risks to the entity (Article 27(3)). Section 6 of this standard also applies to destruction.
5. Take the measures and safeguards needed to ensure that the ICT third-party service providers in scope take part in the TLPT. The entity keeps full responsibility for compliance at all times (Article 26(3)).
6. Apply effective risk management controls, with the cooperation of the ICT third-party service providers, the testers, and the other parties involved, but not the competent authorities. The controls must mitigate the risks of impact on data, damage to assets, and disruption to critical or important functions, services, or operations at the entity, its counterparts, or the financial sector (Article 26(5)).
7. Provide to the designated authority, once the reports and the remediation plans are agreed, a summary of the relevant findings, the remediation plans, and the documentation that shows that the TLPT met the requirements. Where external testers are used, they provide these together with the entity (Article 26(6)).
8. Notify the relevant competent authority of the attestation that the authorities provide for the test, the summary of the relevant findings, and the remediation plans (Article 26(7)).

---

## 9. Programme tracking and continuous improvement

1. Findings from all engagements are tracked in the organization's vulnerability and risk management tooling.
2. Year-over-year trend analysis (finding counts by severity, repeat findings, time-to-remediation) is presented to the CISO and CIO annually.
3. Repeat findings, vulnerabilities identified in a prior engagement that remain unremediated or have recurred, are escalated to the CIO and treated as at least High, regardless of their CVSS score. A shorter deadline that already applies, for example for a Critical finding, stays.
4. The CISO reviews the programme scope annually to ensure that emerging attack surfaces (new services, acquired systems, cloud workload growth) are incorporated.
5. After each test, the testers and the SOC compare the techniques used with what the SOC saw. The SOC puts each gap into its detection rules. For a TLPT, this waits until section 8.1 allows it.

---

## 10. Framework alignment

| Control Area | ISO/IEC 27001:2022 | NIST SP 800-53 Rev. 5 | CSA CCM v4.1 | Other |
| --- | --- | --- | --- | --- |
| Penetration testing programme | A.8.8 | CA-8 | TVM-07 | PTES; NIST SP 800-115 |
| Web application security testing | A.8.8 | CA-8 | TVM-07 | OWASP Testing Guide v4.2 |
| Rules of engagement and authorization | A.8.34 | CA-8 | TVM-07 | N/A |
| Remediation tracking | A.8.8, A.5.36 | SI-2 | TVM-08 | N/A |
| Vendor qualification | A.5.19 | SR-6 | STA-01 | N/A |

---

**End of Document**
