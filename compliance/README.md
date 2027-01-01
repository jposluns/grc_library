# Compliance Domain

**Document Title:** Compliance Domain README\
**Document Type:** Register\
**Version:** 1.7.1\
**Date:** 2027-01-01\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`README.md`](../README.md), [`governance/register-document-index-and-classification.md`](../governance/register-document-index-and-classification.md), [`compliance/policy-compliance-and-audit-management.md`](policy-compliance-and-audit-management.md), [`compliance/logistics/README.md`](logistics/README.md), [`compliance/financial-services/README.md`](financial-services/README.md), [`compliance/healthcare/README.md`](healthcare/README.md), [`compliance/energy-and-utilities/README.md`](energy-and-utilities/README.md), [`compliance/telecommunications/README.md`](telecommunications/README.md), [`compliance/public-sector/README.md`](public-sector/README.md)\
**Classification:** Public\
**Category:** Compliance Management\
**Review Frequency:** Annual and upon material regulatory or framework change\
**Repository Path:** [`compliance/README.md`](README.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This directory contains compliance management policies, registers, audit governance artefacts, cross-sector regulation annexes, and industry-sector compliance sub-directories. All original content is released under CC BY-SA 4.0; a quotation that [`NOTICE.md`](../NOTICE.md) allows or keeps under its transition clause keeps its source licence and is not relicensed under CC BY-SA 4.0.

---

## Structure

The compliance domain has two layers:

1. **Root-level core compliance content**: policies, standards, procedures, registers, a matrix, and templates that apply across all sectors and organizations, and annexes on laws that span several sectors.
2. **Sector sub-directories**: sector-conditional content for organizations operating in a specific industry. Most organizations adopt only the sub-directories matching their sector.

Cross-sector horizontal regulations that span multiple industries (for example, EU NIS 2, the EU Cyber Resilience Act, and the EU Data Act) stay at the root.

---

## Core compliance documents (root)

| Type | Title | Path |
| --- | --- | --- |
| Policy | Compliance, Audit, and CAPA Management Policy | [`compliance/policy-compliance-and-audit-management.md`](policy-compliance-and-audit-management.md) |
| Policy | Legal and Regulatory Compliance Policy | [`compliance/policy-legal-and-regulatory-compliance.md`](policy-legal-and-regulatory-compliance.md) |
| Register | Global Regulatory Applicability Register | [`compliance/register-global-regulatory-applicability.md`](register-global-regulatory-applicability.md) |
| Register | Compliance Obligations Register Template | [`compliance/register-compliance-obligations-template.md`](register-compliance-obligations-template.md) |
| Matrix | GRC Library Compliance Alignment | [`compliance/matrix-grc-compliance-alignment.md`](matrix-grc-compliance-alignment.md) |
| Standard | Internal Audit Standard | [`compliance/standard-internal-audit.md`](standard-internal-audit.md) |
| Standard | Sanctions and Export-Control Screening Standard | [`compliance/standard-sanctions-and-export-control-screening.md`](standard-sanctions-and-export-control-screening.md) |
| Procedure | Audit Planning Procedure | [`compliance/procedure-audit-planning.md`](procedure-audit-planning.md) |
| Procedure | Corrective and Preventive Action (CAPA) Procedure | [`compliance/procedure-capa.md`](procedure-capa.md) |
| Procedure | Control Testing Procedure | [`compliance/procedure-control-testing.md`](procedure-control-testing.md) |
| Procedure | Mergers and Acquisitions Due Diligence Procedure | [`compliance/procedure-mergers-acquisitions-due-diligence.md`](procedure-mergers-acquisitions-due-diligence.md) |
| Procedure | EU Data Act Requests Procedure | [`compliance/procedure-eu-data-act-requests.md`](procedure-eu-data-act-requests.md) |
| Template | Regulator Interaction Templates | [`compliance/template-regulator-interaction.md`](template-regulator-interaction.md) |
| Template | Audit Evidence Package Template | [`compliance/template-audit-evidence-package.md`](template-audit-evidence-package.md) |
| Annex | NIS 2 Implementation Annex (cross-sector EU) | [`compliance/annex-nis-2-implementation.md`](annex-nis-2-implementation.md) |
| Annex | EU Cyber Resilience Act Annex (cross-sector EU) | [`compliance/annex-eu-cyber-resilience-act.md`](annex-eu-cyber-resilience-act.md) |
| Annex | EU Data Act Annex (cross-sector EU) | [`compliance/annex-eu-data-act.md`](annex-eu-data-act.md) |

---

## Sector sub-directories

| Sector | Path | Coverage |
| --- | --- | --- |
| Logistics | [`compliance/logistics/`](logistics/) | Transportation, warehousing, freight forwarding, customs brokerage; trusted-trader programmes (BASC, CTPAT, PIP, UK AEO). |
| Financial Services | [`compliance/financial-services/`](financial-services/) | Banks, investment firms, insurers, payment institutions, financial-market infrastructures; DORA (EU), SOX (US). Also any organization that handles payment card data, or could affect its security (PCI DSS). |
| Healthcare | [`compliance/healthcare/`](healthcare/) | Healthcare providers, payers, medical-device manufacturers, healthcare technology platforms. |
| Energy and Utilities | [`compliance/energy-and-utilities/`](energy-and-utilities/) | Electricity, gas, water, district heating, renewable-energy operators; ICS/OT-centric regulations. |
| Telecommunications | [`compliance/telecommunications/`](telecommunications/) | Telecom network operators, ISPs, internet exchange points, electronic communications service providers. |
| Public Sector | [`compliance/public-sector/`](public-sector/) | Government agencies, public bodies, and cloud-service providers to public sector; FedRAMP (US). |

Each sub-directory has its own README listing the artefacts within and the regulations covered.

### Logistics sub-directory artefacts

| Type | Title | Path |
| --- | --- | --- |
| Annex | Logistics Sector GRC Requirements Annex | [`compliance/logistics/annex-logistics-sector-requirements.md`](logistics/annex-logistics-sector-requirements.md) |
| Annex | BASC Programme Overview Annex | [`compliance/logistics/annex-basc-programme-overview.md`](logistics/annex-basc-programme-overview.md) |
| Policy | BASC Information Security Policy | [`compliance/logistics/policy-basc-information-security.md`](logistics/policy-basc-information-security.md) |
| Register | BASC IT and Information Security Responsibilities | [`compliance/logistics/register-basc-it-responsibilities.md`](logistics/register-basc-it-responsibilities.md) |
| Register | BASC IT Compliance Monitoring and KPIs | [`compliance/logistics/register-basc-it-compliance-kpis.md`](logistics/register-basc-it-compliance-kpis.md) |
| Annex | UK AEO-S IT and Cybersecurity Requirements | [`compliance/logistics/annex-aeo-united-kingdom-cybersecurity.md`](logistics/annex-aeo-united-kingdom-cybersecurity.md) |
| Procedure | UK AEO IT Self-Assessment Procedure | [`compliance/logistics/procedure-aeo-united-kingdom-self-assessment.md`](logistics/procedure-aeo-united-kingdom-self-assessment.md) |
| Register | US CTPAT IT and Cybersecurity Compliance Controls Register | [`compliance/logistics/register-ctpat-united-states-it-controls.md`](logistics/register-ctpat-united-states-it-controls.md) |
| Register | US CTPAT Minimum Security Criteria Controls Register | [`compliance/logistics/register-ctpat-united-states-msc-controls.md`](logistics/register-ctpat-united-states-msc-controls.md) |
| Register | Canada PIP IT and Cybersecurity Compliance Controls Register | [`compliance/logistics/register-pip-canada-controls.md`](logistics/register-pip-canada-controls.md) |
| Template | Trade Compliance Programme Gap Assessment Template | [`compliance/logistics/template-trade-compliance-gap-assessment.md`](logistics/template-trade-compliance-gap-assessment.md) |

### Financial-services sub-directory artefacts

| Type | Title | Path |
| --- | --- | --- |
| Annex | Financial Services Sector GRC Requirements Annex | [`compliance/financial-services/annex-financial-services-sector-requirements.md`](financial-services/annex-financial-services-sector-requirements.md) |
| Annex | DORA Implementation Annex | [`compliance/financial-services/annex-dora-implementation.md`](financial-services/annex-dora-implementation.md) |
| Annex | MiCA Implementation Annex | [`compliance/financial-services/annex-mica-implementation.md`](financial-services/annex-mica-implementation.md) |
| Annex | SOX IT General Controls Annex | [`compliance/financial-services/annex-sox-itgc.md`](financial-services/annex-sox-itgc.md) |

### Healthcare sub-directory artefacts

| Type | Title | Path |
| --- | --- | --- |
| Annex | Healthcare Sector GRC Requirements Annex | [`compliance/healthcare/annex-healthcare-sector-requirements.md`](healthcare/annex-healthcare-sector-requirements.md) |
| Procedure | HIPAA Operational Compliance Procedure | [`compliance/healthcare/procedure-hipaa-operational-compliance.md`](healthcare/procedure-hipaa-operational-compliance.md) |
| Annex | United States HIPAA Sector Requirements Annex | [`compliance/healthcare/annex-healthcare-united-states.md`](healthcare/annex-healthcare-united-states.md) |

### Energy-and-utilities sub-directory artefacts

| Type | Title | Path |
| --- | --- | --- |
| Annex | Energy and Utilities Sector Requirements Annex | [`compliance/energy-and-utilities/annex-energy-and-utilities-sector-requirements.md`](energy-and-utilities/annex-energy-and-utilities-sector-requirements.md) |

### Telecommunications sub-directory artefacts

| Type | Title | Path |
| --- | --- | --- |
| Annex | Telecommunications Sector Requirements Annex | [`compliance/telecommunications/annex-telecommunications-sector-requirements.md`](telecommunications/annex-telecommunications-sector-requirements.md) |

### Public-sector sub-directory artefacts

| Type | Title | Path |
| --- | --- | --- |
| Annex | Public Sector GRC Requirements Annex | [`compliance/public-sector/annex-public-sector-requirements.md`](public-sector/annex-public-sector-requirements.md) |
| Annex | Canada Public Sector GRC Requirements Annex | [`compliance/public-sector/annex-canada-public-sector-requirements.md`](public-sector/annex-canada-public-sector-requirements.md) |
| Annex | FedRAMP Requirements Annex | [`compliance/public-sector/annex-fedramp-requirements.md`](public-sector/annex-fedramp-requirements.md) |
| Annex | eIDAS Sector Requirements Annex | [`compliance/public-sector/annex-eidas-requirements.md`](public-sector/annex-eidas-requirements.md) |

---

## Domain coverage

The compliance domain covers:

- **Compliance management systems**: obligations registers, legal and regulatory tracking, compliance risk assessment, and performance reporting.
- **Internal audit governance**: audit planning, audit execution criteria, independence requirements, finding classification, corrective and preventive action (CAPA) lifecycle.
- **Cross-sector horizontal regulations**: regulations that span multiple sectors (for example, the EU NIS 2 Directive, the EU Cyber Resilience Act, and the EU Data Act).
- **Industry-sector compliance**: six sector sub-directories hosting sector overviews, programme overlays (CTPAT, BASC, PIP, AEO), and regulation-specific annexes (DORA, SOX, FedRAMP, etc.) for organizations operating in those sectors.
- **AI and algorithmic compliance auditing**: audit trails, transparency, bias assessment, and regulatory alignment for AI systems.
- **Regulatory applicability analysis**: structured approach to determining which legal regimes apply across jurisdictions, data categories, and processing roles.

---

**End of Document**
