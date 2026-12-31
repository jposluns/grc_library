# NIS 2 Implementation Annex

**Document Title:** NIS 2 Implementation Annex\
**Document Type:** Annex\
**Version:** 1.4.1\
**Date:** 2026-12-31\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/README.md`](README.md), [`compliance/policy-legal-and-regulatory-compliance.md`](policy-legal-and-regulatory-compliance.md), [`compliance/register-global-regulatory-applicability.md`](register-global-regulatory-applicability.md), [`compliance/matrix-grc-compliance-alignment.md`](matrix-grc-compliance-alignment.md), [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../risk/standard-third-party-and-supply-chain-risk.md), [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`resilience/framework-business-continuity-and-resilience.md`](../resilience/framework-business-continuity-and-resilience.md), [`compliance/public-sector/annex-eidas-requirements.md`](public-sector/annex-eidas-requirements.md)\
**Classification:** Public\
**Category:** Compliance: Sector-Specific\
**Review Frequency:** Annual and upon material national NIS 2 transposition, supervisory guidance, or sector designation change\
**Repository Path:** [`compliance/annex-nis-2-implementation.md`](annex-nis-2-implementation.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex describes how an entity in scope of EU Directive (EU) 2022/2555 (NIS 2) can use the core GRC library to implement the cybersecurity risk-management measures and the incident reporting obligations the directive imposes. It identifies the entity classification, the article-by-article mapping to library artefacts, the management body responsibilities, and the supplementary documentation that NIS 2 transposing laws require beyond the library baseline.

This annex does not reproduce NIS 2 article text or national transposition law. Adopting entities consume those from EUR-Lex and the national supervisor.

---

## Entity classification (Articles 2 to 3 and Annexes I to II)

NIS 2 introduces a size-cap scope rule (Article 2) and two classes of in-scope entity, essential and important (Article 3). The class does not follow the sector annex. An entity of a type in Annex I is an essential entity where it exceeds the ceilings for medium-sized enterprises provided for in Article 2(1) of the Annex to Commission Recommendation 2003/361/EC (Article 3(1)(a)). Qualified trust service providers (see the [eIDAS requirements annex](public-sector/annex-eidas-requirements.md)), top-level domain name registries, and DNS service providers are essential regardless of size (Article 3(1)(b)). Providers of public electronic communications networks or of publicly available electronic communications services are essential where they qualify as medium-sized enterprises (Article 3(1)(c)); larger providers are caught by Article 3(1)(a). Essential status also attaches to the public administration entities referred to in Article 2(2), point (f)(i), to entities a Member State identifies as essential under Article 2(2), points (b) to (e), to critical entities under Directive (EU) 2022/2557, and, where the Member State so provides, to entities it identified before 16 January 2023 as operators of essential services under NIS 1 or national law (Article 3(1)(d) to (g)). Every other in-scope entity of a type in Annex I or II is an important entity (Article 3(2)). Adopting entities first confirm whether they fall in scope, then derive their class from Article 3; the library is relevant where the entity is classified essential or important.

| NIS 2 annex | Sectors (illustrative) |
| --- | --- |
| Annex I (sectors of high criticality) | Energy, transport, banking, financial market infrastructures, health (hospitals, laboratories, manufacturers of medicinal products), drinking water, waste water, digital infrastructure (DNS service providers, TLD name registries, cloud computing service providers, data centre service providers, content delivery network providers, trust service providers, providers of public electronic communications networks or services), ICT service management (managed service providers, managed security service providers), public administration entities, space |
| Annex II (other critical sectors) | Postal and courier services, waste management, manufacture, production and distribution of chemicals, food, manufacturing (medical devices, computers and electronics, machinery, motor vehicles, transport equipment), digital providers (online marketplaces, online search engines, social networking services platforms), research |

Article 2(1) size cap: entities of a type referred to in Annex I or II that qualify as medium-sized enterprises, or that exceed the ceilings for medium-sized enterprises defined in Article 2 of the Annex to Commission Recommendation 2003/361/EC, and that provide their services or carry out their activities within the Union, are in scope by default; micro and small enterprises fall below the cap and are out of scope by size alone. Regardless of size, entities of a type referred to in Annex I or II are also in scope where the specific conditions in Article 2(2) apply, and the Directive applies regardless of size to entities identified as critical entities under Directive (EU) 2022/2557 (Article 2(3)) and to entities providing domain name registration services (Article 2(4)).

---

## DORA and sector-specific lex specialis (Article 4)

Where a sector-specific Union legal act requires essential or important entities to adopt cybersecurity risk-management measures or to notify significant incidents, and those requirements are at least equivalent in effect to the obligations of this Directive, the corresponding NIS2 provisions, including the supervision and enforcement provisions of Chapter VII, do not apply to those entities (Article 4(1)). Equivalence means that the sector-specific risk-management measures are at least equivalent in effect to those in Article 21(1) and (2), or that the incident-notification requirements are at least equivalent in effect to those in Article 23(1) to (6) with the appropriate access for the CSIRTs, competent authorities, or single points of contact (Article 4(2)).

For financial entities, the EU Digital Operational Resilience Act (Regulation (EU) 2022/2554, DORA) is the sector-specific act (NIS2 recital 28). A financial entity in scope of DORA therefore follows DORA for the equivalent ICT risk-management and incident-reporting requirements, and NIS2 Articles 21 and 23 and the Chapter VII supervision and enforcement provisions do not apply to it to that extent. The [DORA implementation annex](financial-services/annex-dora-implementation.md) carries the DORA-side treatment and the reciprocal statement of this boundary.

This is a scoped lex-specialis displacement of the equivalent obligations, not a blanket exemption: NIS2 continues to apply to entities in a NIS2 sector that the sector-specific act does not cover (Article 4(1), second sentence), and to any NIS2 obligation not met by an at-least-equivalent sector-specific requirement.

---

## Article 21 cybersecurity risk-management measures

Article 21 sets ten categories of cybersecurity risk-management measures. The table names the library artefacts that support each; where a row names a gap, the adopting entity closes it where Article 21 requires the measure of it. Three rules go with the table:

- The measures follow an all-hazards approach and also protect the physical environment of the systems (Article 21(2)).
- For (d), the entity takes into account the specific vulnerabilities of each direct supplier and service provider, the overall quality of their products and cybersecurity practices, including secure development, and the results of the coordinated risk assessments of critical supply chains under Article 22(1) (Article 21(3)).
- An entity that finds that it does not comply with the measures takes the necessary, appropriate, and proportionate corrective measures without undue delay (Article 21(4)).

For the specific digital-infrastructure and digital-service entity types within its scope (DNS providers and TLD name registries, cloud, data-centre and content-delivery-network providers, managed-service and managed-security-service providers, online marketplaces, online search engines, social-networking platforms, and trust-service providers), Commission Implementing Regulation (EU) 2024/2690 specifies the technical and methodological requirements of these Article 21(2) measures; it does not bind all NIS2 entities. Where its Annex sets a requirement only where appropriate, where applicable, or to the extent feasible, and the entity considers that this is not the case, the entity documents its reasoning in a comprehensible manner (Article 2(2) of that Regulation).

| NIS 2 Article 21.2 sub-measure | Library artefact | Evidence class |
| --- | --- | --- |
| (a) Policies on risk analysis and information system security | [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md), [`security/policy-information-security.md`](../security/policy-information-security.md) | Approved policy with version; risk register; risk assessment outputs; management-body sign-off record |
| (b) Incident handling | [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md), [`resilience/procedure-cross-domain-incident-coordination.md`](../resilience/procedure-cross-domain-incident-coordination.md), [`security/sop-incident-escalation-matrix.md`](../security/sop-incident-escalation-matrix.md) | Incident register; post-incident reviews; escalation logs; Article 23 reporting evidence |
| (c) Business continuity, including backup management and disaster recovery, and crisis management | [`resilience/framework-business-continuity-and-resilience.md`](../resilience/framework-business-continuity-and-resilience.md), [`resilience/standard-business-continuity-and-disaster-recovery.md`](../resilience/standard-business-continuity-and-disaster-recovery.md), [`resilience/procedure-backup-and-recovery.md`](../resilience/procedure-backup-and-recovery.md), [`resilience/plan-business-continuity-and-crisis-management.md`](../resilience/plan-business-continuity-and-crisis-management.md), [`resilience/plan-crisis-communication.md`](../resilience/plan-crisis-communication.md) | BCP and DR plans; backup test results; tabletop exercise records; recovery time and recovery point measurements |
| (d) Supply chain security including security-related aspects concerning relationships between each entity and its direct suppliers or service providers | [`risk/standard-third-party-and-supply-chain-risk.md`](../risk/standard-third-party-and-supply-chain-risk.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](../supply-chain/framework-supplier-and-cloud-governance.md), [`supply-chain/standard-supplier-security-and-privacy-assurance.md`](../supply-chain/standard-supplier-security-and-privacy-assurance.md), [`supply-chain/procedure-supplier-due-diligence.md`](../supply-chain/procedure-supplier-due-diligence.md) | Supplier risk register; due-diligence assessments; supplier contract security clauses; ongoing monitoring evidence |
| (e) Security in network and information systems acquisition, development, and maintenance, including vulnerability handling and disclosure | [`dev-security/policy-secure-development-and-engineering.md`](../dev-security/policy-secure-development-and-engineering.md), [`dev-security/standard-developer-security-requirements.md`](../dev-security/standard-developer-security-requirements.md), [`dev-security/standard-software-composition-analysis.md`](../dev-security/standard-software-composition-analysis.md), [`security/procedure-vulnerability-management.md`](../security/procedure-vulnerability-management.md), [`security/policy-acceptance-into-service.md`](../security/policy-acceptance-into-service.md). Sections 3.2 and 3.3 of the vulnerability procedure give a short process for reports of vulnerabilities from outside and for coordinated disclosure. Gap: the library holds no disclosure policy and no contact address of the entity (item 8 of the library gaps below) | SDLC artefacts (SAST, SCA, DAST results); vulnerability register; patch-management records; coordinated-disclosure log |
| (f) Policies and procedures to assess the effectiveness of cybersecurity risk-management measures | [`compliance/procedure-control-testing.md`](procedure-control-testing.md), [`compliance/standard-internal-audit.md`](standard-internal-audit.md), [`governance/procedure-grc-programme-management-and-annual-review.md`](../governance/procedure-grc-programme-management-and-annual-review.md) | Control-testing reports; internal audit reports; annual programme review records; remediation tracking |
| (g) Basic cyber hygiene practices and cybersecurity training | [`security/standard-security-awareness-and-training.md`](../security/standard-security-awareness-and-training.md) | Training completion records; phishing-simulation results; awareness campaign artefacts; management-body training evidence |
| (h) Policies and procedures regarding the use of cryptography and, where appropriate, encryption | [`security/policy-encryption-and-key-management.md`](../security/policy-encryption-and-key-management.md), [`security/framework-cryptographic-key-lifecycle.md`](../security/framework-cryptographic-key-lifecycle.md), [`security/procedure-cryptographic-key-operations.md`](../security/procedure-cryptographic-key-operations.md) | Cryptographic-controls inventory; key-management procedure records; HSM logs; algorithm-compliance attestations |
| (i) Human resources security, access control policies, and asset management | [`security/standard-personnel-security-screening.md`](../security/standard-personnel-security-screening.md), [`security/policy-identity-and-access-management.md`](../security/policy-identity-and-access-management.md), [`operations/register-asset-inventory.md`](../operations/register-asset-inventory.md), [`security/procedure-onboarding-and-offboarding.md`](../security/procedure-onboarding-and-offboarding.md) | Personnel screening records; access-review reports; asset inventory; onboarding/offboarding ticket records |
| (j) The use of multi-factor or continuous authentication solutions, secured voice, video and text communications and secured emergency communication systems within the entity, where appropriate | [`security/standard-authentication-and-password-management.md`](../security/standard-authentication-and-password-management.md), [`security/policy-network-communications-security.md`](../security/policy-network-communications-security.md). Gap: the library sets no rule of its own for secured voice and video communications or for secured emergency communication systems | MFA enrollment records; authentication logs; secure-communications configuration evidence; emergency-communication system test records |

---

## Article 20 management body responsibilities

NIS 2 places direct accountability on the management body. Member States must ensure that the management bodies of essential and important entities can be held liable for the entity's infringements of Article 21, without prejudice to national rules on liability in public institutions and on the liability of public servants and elected or appointed officials. Under Article 20 the management body must:

1. Approve the cybersecurity risk-management measures.
2. Oversee implementation.
3. Have its members follow training to gain sufficient knowledge and skills to identify risks and assess cybersecurity risk-management practices and their impact on the services provided by the entity.

Article 20(2) also requires Member States to encourage essential and important entities to offer similar training to their employees on a regular basis; this is an encouragement, not a mandatory duty of the management body.

Library support: [`governance/register-role-authority.md`](../governance/register-role-authority.md) gives the general oversight role of the governing body and the board; [`governance/framework-human-capital-and-ethical-conduct.md`](../governance/framework-human-capital-and-ethical-conduct.md) and [`security/standard-security-awareness-and-training.md`](../security/standard-security-awareness-and-training.md) give the general training. Gap: none of them provides for the management body's approval of the Article 21 measures, or for training of its members with the content of item 3. Each adopting entity adds both and keeps the evidence.

---

## Article 23 incident reporting

NIS 2 mandates a tiered incident-notification regime to the CSIRT or, where applicable, the competent authority of the Member State under whose jurisdiction the entity falls (Article 26, see the Jurisdiction, registration, and notices section below).

| Phase | Window | Content |
| --- | --- | --- |
| Early warning | Entities must submit without undue delay and in any event within 24 hours of becoming aware of the significant incident (Article 23(4)(a)) | Where applicable, an indication of whether the incident is suspected of being caused by unlawful or malicious acts or could have a cross-border impact |
| Incident notification | Entities must submit without undue delay and in any event within 72 hours of becoming aware of the significant incident (Article 23(4)(b)); by derogation, without undue delay and in any event within 24 hours of becoming aware of the significant incident for a trust service provider, for significant incidents that have an impact on the provision of its trust services (Article 23(4), second subparagraph) | Where applicable, an update of the information given in the early warning and an initial assessment of the incident, including its severity and impact; and, where available, the indicators of compromise |
| Intermediate report | Upon the request of a CSIRT or, where applicable, the competent authority | Update on the situation |
| Final report | Within one month of submitting the incident notification | Detailed description of the incident, including its severity and impact; type of threat or root cause; applied and ongoing mitigation; and, where applicable, cross-border impact |
| Progress report, then deferred final report (Article 23(4)(e)) | Where the incident is still ongoing when the final report falls due: a progress report at that point, and the final report within one month of the entity's handling of the incident | Progress report on the state of the incident; the final report then carries the Article 23(4)(d) content above |

Significance threshold (Article 23(3)): the incident has caused or is capable of causing severe operational disruption of the services or financial loss for the entity concerned; or the incident has affected or is capable of affecting other natural or legal persons by causing considerable material or non-material damage. For the entity types within its scope, Commission Implementing Regulation (EU) 2024/2690 (adopted under Article 23(11)) specifies the concrete significant-incident parameters (its Articles 3 to 14; for example, a cloud computing service completely unavailable for more than 30 minutes, its Article 7(a)), so for those entities the directive's general criterion above is not the only rule.

Recipients of the services: where appropriate, the entity also notifies them, without undue delay, of a significant incident that is likely to adversely affect the provision of those services (Article 23(1)). Where applicable, it tells the recipients who are potentially affected by a significant cyber threat, without undue delay, which measures or remedies they can take in response and, where appropriate, tells them of the threat itself (Article 23(2)).

Library coverage: [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md) provides the lifecycle; [`resilience/procedure-security-incident-reporting-and-escalation.md`](../resilience/procedure-security-incident-reporting-and-escalation.md) provides the internal escalation. An incident that may be significant under Article 23(3) goes at once to the CISO and Legal Counsel and, if the CISO does not answer, also to the CISO's deputy named in advance, whatever its severity level, also as a P3 or P4 ([`security/sop-incident-escalation-matrix.md`](../security/sop-incident-escalation-matrix.md), Special escalation triggers). Legal Counsel starts the assessment at once, without waiting for containment, and owns the notification unless the applicable domain procedure assigns it elsewhere. A lawyer is on call day and night for these limits, and the early warning and the notification go out before their limit ends even without an answer (section 6.2, step 2 of the Security Incident Response Procedure). Adopting entities encode the NIS 2 windows in their severity playbooks and ensure that the early-warning and final-report templates are pre-prepared per national-CSIRT requirements.

---

## Supervision and penalties (Articles 32 to 34)

NIS2 supervision differs by entity class. Essential entities are subject to a comprehensive regime combining proactive and reactive measures: competent authorities may conduct on-site inspections, off-site supervision, and regular targeted security audits without a triggering precondition (Article 32). Important entities are subject to a lighter, reactive regime: competent authorities act only when provided with evidence, indication, or information that the entity does not comply, in particular with Articles 21 and 23, through ex-post supervisory measures (Article 33). The directive frames this comprehensive-ex-ante-and-ex-post versus light-ex-post-only distinction in recital 122.

Administrative fines (Article 34) are set at directive-level floors that each Member State's transposition must at least meet (the directive states "a maximum of at least"). For an infringement of Article 21 or 23, an essential entity is subject to a maximum of at least EUR 10 000 000 or at least 2 % of the total worldwide annual turnover in the preceding financial year of the undertaking to which it belongs, whichever is higher (Article 34(4)); an important entity to a maximum of at least EUR 7 000 000 or at least 1,4 % of that turnover, whichever is higher (Article 34(5)). The applied maxima and the procedural regime are set by national transposition law (transposition deadline 17 October 2024; national measures applied from 18 October 2024).

---

## Jurisdiction, registration, and notices to the competent authority (Articles 3 and 26 to 29)

**Which Member State (Article 26).** An entity falls under the jurisdiction of the Member State in which it is established, with three exceptions (Article 26(1)): a provider of public electronic communications networks or of publicly available electronic communications services falls under that of each Member State in which it provides its services; a provider listed in Article 26(1)(b) under that of its main establishment in the Union, as Article 26(2) defines it; and a public administration entity under that of the Member State that established it. Article 26(1)(b) lists DNS service providers, TLD name registries, entities providing domain name registration services, providers of cloud computing, data centre, and content delivery network services, managed service and managed security service providers, and providers of online marketplaces, online search engines, and social networking services platforms. A listed provider that is not established in the Union but offers services there designates a representative in one of the Member States where it offers them, and falls under the jurisdiction of that State (Article 26(3)).

**What the entity tells the competent authority.** National law transposes these duties and sets the channel:

| Who | What | By when |
| --- | --- | --- |
| Essential and important entities, and entities providing domain name registration services | Name, address, contact details with IP ranges, and, where applicable, sector and the Member States served (Article 3(4)) | First submission as national law sets; any change without delay and within two weeks of it |
| Providers listed in Article 26(1)(b) | The information of Article 27(2), including the main establishment or the representative | First submission was due by 17 January 2025; any change without delay and within three months of it (Article 27(3)), or within two weeks where Article 3(4) also covers the detail |
| Essential and important entities in a cybersecurity information-sharing arrangement | That they take part, and that they withdraw (Article 29(4)) | On entering the arrangement; on withdrawal, once it takes effect |

**Domain name registration data (Article 28).** TLD name registries and entities providing domain name registration services keep accurate and complete registration data in a dedicated database, with due diligence and, for personal data, in accordance with Union data protection law (Article 28(1)), and publish their verification and disclosure policies and, without undue delay after a registration, the data that are not personal data. To a legitimate access seeker who makes a lawful and duly substantiated request, they give access to specific registration data, in accordance with Union data protection law. They reply to every request for access without undue delay and in any event within 72 hours of its receipt (Article 28(5)).

---

## Library gaps requiring additional documentation

1. **Management body records**: the approval of the Article 21 measures (Article 20(1)), and a training register with specific NIS 2 content and frequency (Article 20(2)).
2. **CSIRT contact register** with the national CSIRT and the cross-border CSIRTs of jurisdictions where the entity operates.
3. **Incident reporting templates** in the format the national CSIRT publishes.
4. **Cybersecurity certification** evidence where a Member State (Article 24(1)) or a delegated act (Article 24(2)) requires certified products, services, or processes.
5. **Information exchange arrangements** with peer entities under Article 29 where the entity participates, and the notices of Article 29(4) to the competent authority.
6. **National transposition specifics**: the applied supervisory procedures, the transposed fine maxima (the directive-level Article 34 floors are stated in the Supervision and penalties section above), and the channel and first date for registration with the competent authority (the duties of the directive are stated in the Jurisdiction, registration, and notices section above).
7. **Secured voice, video, and emergency communications** within the entity, where appropriate (Article 21(2)(j)).
8. **Vulnerability disclosure**: the entity's own policy on coordinated disclosure and its contact address for reports from outside (Article 21(2)(e)); the vulnerability procedure names both (section 3.3) but holds neither.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| NIS 2 Directive | (EU) 2022/2555 | Primary directive |
| NIS 2 Implementing Acts | Commission Implementing Regulation (EU) 2024/2690 (Article 21(5) and 23(11)) | Technical and methodological specifications for the Article 21(2) measures and the significant-incident parameters, binding the digital-infrastructure and digital-service entity types in its scope (not all NIS2 entities); reasons are documented where a conditional requirement is not applied (its Article 2(2)) |
| ENISA guidelines | Multiple | Practical guidance |
| EU Cyber Resilience Act | Where products are placed on the EU market | Complementary obligation |
| EU Cybersecurity Act | (EU) 2019/881 | Certification framework |
| ISO/IEC 27001:2022 | Annex A | Underlying control catalogue |
| NIST CSF 2.0 | All functions | Cross-walk |

---

## Limitations

This annex is a CC BY-SA 4.0 navigation aid. NIS 2 compliance requires conformance with the national transposition law of each Member State under whose jurisdiction the entity falls (Article 26, see the Jurisdiction, registration, and notices section above), registration with the competent authority, certification where a Member State or a delegated act requires it (Article 24), and supervisory engagement. Adopting entities consult the national transposition law, the competent authority's guidance, and ENISA's practical guidelines. This annex is not legal advice and does not establish compliance.

---

**End of Document**
