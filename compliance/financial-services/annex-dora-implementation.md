# DORA Implementation Annex

**Document Title:** DORA Implementation Annex\
**Document Type:** Annex\
**Version:** 0.0.19\
**Date:** 2027-01-01\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/README.md`](../README.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../policy-legal-and-regulatory-compliance.md), [`compliance/register-global-regulatory-applicability.md`](../register-global-regulatory-applicability.md), [`compliance/financial-services/annex-financial-services-sector-requirements.md`](annex-financial-services-sector-requirements.md), [`risk/standard-enterprise-risk-management.md`](../../risk/standard-enterprise-risk-management.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../../risk/standard-third-party-and-supply-chain-risk.md), [`resilience/framework-business-continuity-and-resilience.md`](../../resilience/framework-business-continuity-and-resilience.md), [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md), [`supply-chain/standard-supplier-security-and-privacy-assurance.md`](../../supply-chain/standard-supplier-security-and-privacy-assurance.md), [`operations/standard-network-security-and-segmentation.md`](../../operations/standard-network-security-and-segmentation.md), [`security/procedure-access-control.md`](../../security/procedure-access-control.md)\
**Classification:** Public\
**Category:** Compliance: Sector-Specific\
**Review Frequency:** Annual and upon material DORA Regulatory Technical Standards (RTS), Implementing Technical Standards (ITS), or supervisory guidance change\
**Repository Path:** [`compliance/financial-services/annex-dora-implementation.md`](annex-dora-implementation.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex describes how a financial entity in scope of the EU Digital Operational Resilience Act (Regulation (EU) 2022/2554) can use the core GRC library to implement the five DORA pillars. The annex maps the library to each pillar, identifies the supplementary supervisory artefacts DORA requires, and notes the obligations specific to critical ICT third-party service providers.

This annex does not reproduce DORA articles, RTS, or ITS text. Adopting financial entities consume those from the official EUR-Lex and ESA sources.

---

## Applicability triggers

DORA applies to a broad set of financial entities established in the EU. The library is relevant where the entity is one of the in-scope categories:

1. Credit institution, payment institution, electronic money institution, account information service provider.
2. Investment firm, central securities depository, central counterparty, trading venue.
3. Trade repository, securitization repository, credit rating agency, administrator of critical benchmarks, crowdfunding service provider, crypto-asset service provider (authorized under the Markets in Crypto-Assets Regulation), and issuer of asset-referenced tokens.
4. Insurance and reinsurance undertaking, insurance intermediary, reinsurance intermediary, ancillary insurance intermediary, institution for occupational retirement provision.
5. Manager of alternative investment fund, management company, data reporting service provider.
6. ICT third-party service provider (point (u)); those the ESAs designate as Critical (CTPPs) are additionally subject to the EU Oversight Framework.

**Not in scope.** DORA does not apply to the entities in Article 2(3). Among them are insurance, reinsurance, and ancillary insurance intermediaries that are microenterprises or small or medium-sized enterprises, and institutions for occupational retirement provision whose pension schemes together have no more than 15 members. A Member State may also exclude the entities that Article 2(4) names, so check the national law.

**Lighter rules.** Two groups have them, and they are not the same:

- **Microenterprises.** Article 3, point (60), sets the thresholds: fewer than 10 persons, and an annual turnover and/or annual balance sheet total of at most EUR 2 million. A trading venue, a central counterparty, a trade repository, or a central securities depository never counts as one. Each article says what it leaves out for them.
- **Entities with the simplified ICT risk management framework.** Article 16(1) lists them by kind, not by a threshold, for example small and non-interconnected investment firms. Articles 5 to 15 do not apply to them; Article 16 and Title III of Delegated Regulation (EU) 2024/1774 do.

---

## Relationship to NIS2 (lex specialis)

DORA is a sector-specific Union legal act in relation to the NIS2 Directive (Directive (EU) 2022/2555) for financial entities (NIS2 recital 28). Under NIS2 Article 4, where a sector-specific act's requirements are at least equivalent in effect to the corresponding NIS2 obligations, those NIS2 obligations, including the supervision and enforcement provisions of NIS2 Chapter VII, do not apply to the covered entities. DORA's ICT risk-management, ICT-related-incident-reporting, resilience-testing, information-sharing, and ICT third-party-risk requirements therefore apply to financial entities in place of the equivalent NIS2 obligations; a financial entity in scope of DORA follows this annex for those requirements rather than the NIS2 annex. See the [NIS2 implementation annex](../annex-nis-2-implementation.md) for the NIS2 side of this boundary. This is a scoped lex-specialis displacement of equivalent obligations, not a blanket exemption; a financial entity remains subject to any NIS2 obligation not covered by an at-least-equivalent DORA requirement.

---

## Pillar 1: ICT risk management framework (Articles 5 to 16)

DORA requires a documented ICT risk management framework that the management body approves (Article 5(2)). It is reviewed at least once a year, after each major ICT-related incident, and when supervisors, tests, or audits call for it (Article 6(5)). Microenterprises (Article 6(5)) and the entities of Article 16(1) (Article 16(2)) review theirs periodically instead of yearly. Except in a microenterprise, internal auditors also audit it regularly (Article 6(6)); the entities of Article 16(1) follow Article 16 instead. Critical audit findings are followed up in a formal process (Article 6(7)). The library supports this with:

| DORA element | Library artefact |
| --- | --- |
| Management body responsibility and oversight (Article 5(2)) | Gap: no page of the library holds all these duties. [`risk/policy-enterprise-governance-and-risk-management.md`](../../risk/policy-enterprise-governance-and-risk-management.md) covers a part: approval of the risk appetite (section 4.4) and risk reporting to the Board Risk Committee (section 4.8) |
| Digital operational resilience strategy (Article 6(8)) | Gap: the library has no such strategy |
| ICT risk management framework | [`risk/standard-enterprise-risk-management.md`](../../risk/standard-enterprise-risk-management.md), [`risk/procedure-risk-assessment-methodology.md`](../../risk/procedure-risk-assessment-methodology.md), [`risk/procedure-risk-register.md`](../../risk/procedure-risk-register.md) |
| ICT systems, protocols, and tools | [`operations/framework-it-service-management.md`](../../operations/framework-it-service-management.md), [`operations/register-asset-inventory.md`](../../operations/register-asset-inventory.md) |
| Information security policy | [`security/policy-information-security.md`](../../security/policy-information-security.md), supporting standards across `security/` |
| Identification and classification of ICT-supported business functions | [`operations/register-asset-inventory.md`](../../operations/register-asset-inventory.md), [`risk/procedure-risk-register.md`](../../risk/procedure-risk-register.md) |
| Continuous monitoring of ICT-related risks | [`security/standard-logging-and-monitoring.md`](../../security/standard-logging-and-monitoring.md), [`operations/procedure-security-monitoring-and-alert-management.md`](../../operations/procedure-security-monitoring-and-alert-management.md), [`operations/procedure-threat-intelligence-and-siem-operations.md`](../../operations/procedure-threat-intelligence-and-siem-operations.md) |
| ICT business continuity, response, and recovery (Article 11) | [`resilience/policy-business-continuity-and-disaster-recovery.md`](../../resilience/policy-business-continuity-and-disaster-recovery.md), [`resilience/plan-it-disaster-recovery.md`](../../resilience/plan-it-disaster-recovery.md), [`resilience/procedure-business-impact-analysis.md`](../../resilience/procedure-business-impact-analysis.md); for what is missing, see item 6 of the library gaps below |
| Backup, restoration, and recovery (Article 12) | [`resilience/procedure-backup-and-recovery.md`](../../resilience/procedure-backup-and-recovery.md); check it against Article 12, for example the separate systems for restoring backups (Article 12(3)) |
| Internal audit of the framework and its follow-up (Article 6(6) and (7)) | [`compliance/standard-internal-audit.md`](../standard-internal-audit.md), [`compliance/procedure-capa.md`](../procedure-capa.md) |
| Learning and evolving | [`governance/procedure-continuous-improvement-register.md`](../../governance/procedure-continuous-improvement-register.md), [`compliance/procedure-capa.md`](../procedure-capa.md) |

The details are in Delegated Regulation (EU) 2024/1774, Title II (Title III for the entities of Article 16(1)). Title II sets fixed periods, among them: a review of accepted residual ICT risks at least yearly (its Article 3); for ICT systems supporting critical or important functions, a check of firewall rules and connection filters at least every six months (its Article 13); and an update of access rights where changes are necessary and at least yearly, or at least every six months for ICT systems supporting critical or important functions (its Article 21). Section 5.2 of the [Network Security and Segmentation Standard](../../operations/standard-network-security-and-segmentation.md) contains the six months for firewall rules. The yearly access review for general systems in section 3.1 of the [Access Control Procedure](../../security/procedure-access-control.md) is not enough for a system that supports a critical or important function; that section has the six months for such a system.

Gap: DORA-specific RTS templates for the simplified ICT risk management framework (for in-scope smaller entities) require their own evidence outside the library.

---

## Pillar 2: ICT-related incident reporting (Articles 17 to 23)

DORA requires classification, management, and reporting of major ICT-related incidents, and provides for voluntary notification of significant cyber threats (Article 19(2)).

| DORA element | Library artefact |
| --- | --- |
| Incident management process | [`security/procedure-security-incident-response.md`](../../security/procedure-security-incident-response.md), [`resilience/procedure-cross-domain-incident-coordination.md`](../../resilience/procedure-cross-domain-incident-coordination.md) |
| Incident classification (Article 18 criteria) | The library provides severity criteria; entities add the criteria of Article 18(1): clients, financial counterparts, and transactions affected; reputational impact; duration and downtime; geographical spread; data losses; criticality of the services affected; economic impact. An incident is major only if it has affected critical services and also meets one of the two threshold conditions in Article 8(1) of Delegated Regulation (EU) 2024/1772. Incidents that recur can count together as one, except for microenterprises and the entities of Article 16(1) (its Article 8(2)) |
| Reporting to competent authority | Library does not provide the regulator-specific reporting template; entities use the ITS-defined forms (initial, intermediate, final notification) within DORA-defined windows |
| Significant cyber threat voluntary reporting | Gap: [`operations/procedure-threat-intelligence-and-siem-operations.md`](../../operations/procedure-threat-intelligence-and-siem-operations.md) finds and describes threats, but has no step for telling the financial authority. An entity that finds a threat relevant to the financial system, service users, or clients may notify the same authority as for a major incident (Article 19(2)), on the form in Annex III of Implementing Regulation (EU) 2025/302, filled in as its Annex IV says |
| Information about clients and counterparts | [`resilience/plan-crisis-communication.md`](../../resilience/plan-crisis-communication.md) |

DORA-mandated reporting windows (the reporting obligation is Article 19; the content and time limits are set by the RTS in Commission Delegated Regulation (EU) 2025/301 and the standard forms by the ITS in Commission Implementing Regulation (EU) 2025/302, both adopted under Article 20): the initial notification is due as early as possible and in any case within 4 hours of the incident's classification as major AND no later than 24 hours from the moment the entity became aware of the incident (or, where the incident is classified as major only after that 24-hour window, within 4 hours of that later classification); the intermediate report at the latest within 72 hours of the initial notification; and the final report no later than one month after the intermediate report, or the latest updated intermediate report where applicable. An updated intermediate report is due without undue delay, and in any case when regular activities are back (Article 5(1)(b) of that RTS). An entity that cannot keep a time limit tells the authority so, with the reasons, without undue delay and at the latest when that limit ends (its Article 5(3)). Its Article 5(4) to (6) says who may report later when a limit ends on a weekend or a bank holiday. Adopting entities encode these limits and the classification criteria above in their per-incident severity playbooks.

**Who reports, and to whom.** Legal Counsel reports, with a lawyer on call day and night. If no lawyer answers in time, the CISO or the deputy named in advance sends the report before the limit ends (sections 2.1 and 6.2 of the [Security Incident Response Procedure](../../security/procedure-security-incident-response.md)). It goes to the competent authority that Article 46 names or, where several national authorities supervise the entity, to the one that the Member State designates. A significant credit institution reports to its national authority, which passes the report on to the European Central Bank at once. National law may also require the report to go to the NIS2 authority or CSIRT (all Article 19(1)). The entity uses the secure electronic channel that the authority provides or, if it cannot, other secure means agreed with the authority (Article 4 of Implementing Regulation (EU) 2025/302).

---

## Pillar 3: Digital operational resilience testing (Articles 24 to 27)

DORA requires a comprehensive digital operational resilience testing programme. The library supports this with:

| DORA element | Library artefact |
| --- | --- |
| ICT testing programme | [`resilience/procedure-continuity-and-recovery-testing.md`](../../resilience/procedure-continuity-and-recovery-testing.md), [`resilience/register-resilience-metrics-and-testing-log.md`](../../resilience/register-resilience-metrics-and-testing-log.md) |
| Vulnerability assessments, scans, source code reviews | [`security/procedure-vulnerability-management.md`](../../security/procedure-vulnerability-management.md), [`dev-security/standard-software-composition-analysis.md`](../../dev-security/standard-software-composition-analysis.md), [`dev-security/procedure-secure-code-review.md`](../../dev-security/procedure-secure-code-review.md) (if adopted) |
| Network security assessments, gap analyses, performance testing | [`operations/standard-network-security-and-segmentation.md`](../../operations/standard-network-security-and-segmentation.md), [`security/standard-penetration-testing-and-red-team.md`](../../security/standard-penetration-testing-and-red-team.md) |
| End-to-end testing | Gap: no page of the library sets such a test for a business service; the test types of [`resilience/procedure-continuity-and-recovery-testing.md`](../../resilience/procedure-continuity-and-recovery-testing.md) do not include it |
| Threat-led penetration testing (TLPT) | [`security/standard-penetration-testing-and-red-team.md`](../../security/standard-penetration-testing-and-red-team.md) section 8.1: testers, providers, summary, attestation, and secrecy. The method of each phase is in Delegated Regulation (EU) 2025/1190, which was drafted in line with the TIBER-EU framework (its recital 1) |

**Every year.** Every entity except a microenterprise ensures that appropriate tests are done at least yearly on all ICT systems and applications that support critical or important functions (Article 24(6)). This holds with or without a TLPT.

TLPT-scope entities are those identified by competent authorities based on their importance to the financial sector (Article 26(8), applying the Article 4(2) criteria). Microenterprises and the entities of Article 16(1) do not have to do a TLPT (Article 26(1)). Each test covers several or all of the entity's critical or important functions and is performed on live production systems, with the precise scope validated by the competent authority (Article 26(2)). Frequency: at minimum every three years, which the competent authority may reduce or increase for a given entity based on its risk profile (Article 26(1)).

---

## Pillar 4: Managing ICT third-party risk (Articles 28 to 44)

This pillar materially extends standard third-party risk management. The library supports this with:

| DORA element | Library artefact |
| --- | --- |
| Third-party risk strategy | [`risk/standard-third-party-and-supply-chain-risk.md`](../../risk/standard-third-party-and-supply-chain-risk.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](../../supply-chain/framework-supplier-and-cloud-governance.md) |
| ICT third-party register | [`supply-chain/register-supplier-risk-template.md`](../../supply-chain/register-supplier-risk-template.md), [`supply-chain/register-subprocessor-template.md`](../../supply-chain/register-subprocessor-template.md) |
| Pre-contractual analysis | [`supply-chain/procedure-supplier-due-diligence.md`](../../supply-chain/procedure-supplier-due-diligence.md), [`supply-chain/procedure-supplier-onboarding-security-review.md`](../../supply-chain/procedure-supplier-onboarding-security-review.md) |
| Mandatory contract clauses (Article 30) | [`supply-chain/standard-supplier-security-and-privacy-assurance.md`](../../supply-chain/standard-supplier-security-and-privacy-assurance.md) covers a part only; it has no clause on service levels or on an exit strategy, for example. Entities check each contract against the full list under "DORA Contract Provisions (Art 30)" in the [sector annex](annex-financial-services-sector-requirements.md): the terms of Article 30(2) for every ICT contract, and also those of Article 30(3) for services supporting critical or important functions |
| Concentration risk assessment | [`supply-chain/register-concentration-risk.md`](../../supply-chain/register-concentration-risk.md) supplies concentration information as an input to the entity's Article 29(1) consideration; the entity performs that consideration outside the register |
| Exit strategies (Article 28(8)) | [`supply-chain/procedure-supplier-exit-and-data-return.md`](../../supply-chain/procedure-supplier-exit-and-data-return.md) for carrying out an exit, [`supply-chain/standard-cloud-exit-and-data-portability.md`](../../supply-chain/standard-cloud-exit-and-data-portability.md) for exit plans of Tier 1 and Tier 2 cloud services. Neither sets an exit strategy: for each ICT service that supports a critical or important function, entities add an exit strategy and, where they have no tested exit plan yet, such a plan |
| Ongoing monitoring | [`supply-chain/procedure-supplier-ongoing-monitoring.md`](../../supply-chain/procedure-supplier-ongoing-monitoring.md) |

**Register of information (Article 28(3)).** In-scope financial entities maintain and update a register of all contractual arrangements for the use of ICT services, at entity, sub-consolidated, and consolidated levels, documented so as to distinguish arrangements that support critical or important functions from those that do not, and report at least yearly to the competent authority on the number of new arrangements, the categories of ICT third-party service providers, the types of contractual arrangement, and the ICT services and functions provided. They also tell the authority in a timely manner about each planned contract for ICT services supporting critical or important functions, and when a function has become critical or important. The library's supplier risk register template ([`supply-chain/register-supplier-risk-template.md`](../../supply-chain/register-supplier-risk-template.md)) records per-supplier details (supplier identification, services provided, geographic scope, and contract reference, dates, and key SLAs) that an entity can draw on when populating that register; it does not record every element the register requires. The concentration risk register ([`supply-chain/register-concentration-risk.md`](../../supply-chain/register-concentration-risk.md)) records concentration findings, not contractual arrangements, and is not an input to the register of contractual arrangements. The DORA register itself is a supervisory artefact the entity maintains at the regulation's granularity and produces to the competent authority on request.

### Critical ICT third-party service providers

Designated providers are designated by the ESAs, through the Joint Committee and on a recommendation from the Oversight Forum, following an assessment against the Article 31(2) criteria: the systemic impact of a large-scale operational failure of the provider, the systemic character or importance of the financial entities relying on it, the reliance on the provider for critical or important functions, and the degree of substitutability. For each designated provider the ESAs appoint a Lead Overseer (the ESA responsible for the financial entities holding the largest share of total assets among those using the provider, Article 31(1)(b)), which has powers to request information and documentation and to conduct general investigations and inspections (Article 35, exercised through Articles 37 to 39). A provider established in a third country and designated as critical under Article 31(1)(a) may be used by a financial entity only if the provider has established a subsidiary in the Union within the 12 months following the designation (Article 31(12)). The consequence for an adopter: a financial entity relying on a designated critical provider verifies the Union-subsidiary condition, maintains the Article 30 contractual arrangements and an exit strategy for the provider ([`supply-chain/procedure-supplier-exit-and-data-return.md`](../../supply-chain/procedure-supplier-exit-and-data-return.md)), and carries the provider in its Article 28 register. It also takes into account the risks that the oversight recommendations to the provider identify, of which the competent authority informs it (Article 42(3)). If it does not do so sufficiently, the authority may, after a notice and as a last resort, require it to stop using the service for a time, in part or completely, or, where necessary, to end the contract (Article 42(4) and (6)).

---

## Pillar 5: Information and intelligence sharing (Article 45)

Voluntary; DORA encourages financial entities to share cyber threat information and intelligence including indicators of compromise, tactics, techniques, and procedures. Sharing takes place only in trusted communities of financial entities, under rules that protect confidentiality, personal data, and competition (Article 45(1)). An entity that joins or leaves an arrangement notifies the competent authority: of its participation once its membership is validated, and of the end of its membership once that takes effect (Article 45(3)). The library supports this through:

| DORA element | Library artefact |
| --- | --- |
| Threat intelligence operations | [`operations/procedure-threat-intelligence-and-siem-operations.md`](../../operations/procedure-threat-intelligence-and-siem-operations.md) |
| Confidentiality, protection of personal data, antitrust safeguards | Library privacy and compliance artefacts |

---

## Library gaps requiring additional documentation

1. **Register of all contractual arrangements** in the format and granularity DORA requires (Article 28(3)); financial entities maintain and update it using the templates in Annexes I to IV of Commission Implementing Regulation (EU) 2024/2956, the applicable implementing technical standards. Entities keep it as a separate register in these templates, and fill it from the library's supplier risk register as far as that goes.
2. **Per-CTPP concentration fields.** The concentration risk register has an intra-group dimension and links a concentration subject to a CTPP designation, but defines no fields for the designation date, the Lead Overseer, or the entity's contractual position with the CTPP; entities that need these add them as their own extension.
3. **Incident reporting templates:** the forms in the annexes of Commission Implementing Regulation (EU) 2025/302. Annex I, with the instructions in Annex II, is for major incidents; Annex III, with those in Annex IV, is for significant cyber threats.
4. **TLPT scoping documentation** under Delegated Regulation (EU) 2025/1190; TIBER-EU can be used as far as it is consistent with DORA and that regulation (its recital 1).
5. **Evidence of the review** of the ICT risk management framework, as often as Pillar 1 says, and of its approval by the management body (Article 5(2)). The authority can ask for a report on the review.
6. **ICT business continuity policy and plans** at the level of detail Article 11 requires beyond the library baseline. Check the yearly tests in the [IT disaster recovery plan](../../resilience/plan-it-disaster-recovery.md) against Article 11(6): it asks for a test at least yearly for the ICT systems of all functions, and one after each substantive change to an ICT system that supports a critical or important function.
7. **The other gaps in the tables above:** the digital operational resilience strategy (Article 6(8)), the duties of the management body (Article 5(2)), a step for telling the authority about a significant cyber threat (Article 19(2)), and end-to-end tests (Article 25(1)).

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| DORA | Regulation (EU) 2022/2554 | Primary regulation |
| DORA RTS and ITS | Multiple, adopted by the Commission on ESA drafts; the ICT risk management framework is in Delegated Reg (EU) 2024/1774; the incident-reporting set is Delegated Reg (EU) 2024/1772 (classification and materiality thresholds), Delegated Reg (EU) 2025/301 (report content and time limits), and Implementing Reg (EU) 2025/302 (report forms and templates); threat-led penetration testing is in Delegated Reg (EU) 2025/1190; the templates of the register of information are in Implementing Reg (EU) 2024/2956 | Implementing detail |
| TIBER-EU | ECB framework | Threat-led penetration testing |
| EBA Guidelines on outsourcing arrangements | EBA/GL/2019/02 | Predecessor framework, partially superseded by DORA but retained where in force |
| EIOPA Guidelines on ICT security and governance (revoked 17 January 2025, superseded by DORA; historical) | EIOPA-BoS-20-600 | Insurance sector |
| ISO/IEC 27001:2022 | Annex A | Underlying control catalogue |
| NIST CSF 2.0 | All functions | Cross-walk |

---

## Limitations

This annex is a CC BY-SA 4.0 navigation aid. DORA compliance requires regulator-specific reporting, contractual language verified against Article 30, evidence at the granularity required by RTS and ITS, and supervisory engagement. Adopting financial entities consult the regulation, the published RTS and ITS, and the ESA and competent-authority guidance applicable to their entity type. This annex is not legal advice and does not establish compliance.

---

**End of Document**
