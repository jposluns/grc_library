# Public Sector Compliance

**Document Title:** Public Sector Compliance README\
**Document Type:** Register\
**Version:** 1.0.7\
**Date:** 2026-12-30\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/README.md`](../README.md), [`compliance/public-sector/annex-public-sector-requirements.md`](annex-public-sector-requirements.md), [`compliance/public-sector/annex-canada-public-sector-requirements.md`](annex-canada-public-sector-requirements.md), [`compliance/public-sector/annex-fedramp-requirements.md`](annex-fedramp-requirements.md), [`compliance/public-sector/annex-eidas-requirements.md`](annex-eidas-requirements.md), [`governance/register-document-index-and-classification.md`](../../governance/register-document-index-and-classification.md)\
**Classification:** Public\
**Category:** Compliance: Public Sector\
**Review Frequency:** Annual and upon material change to a covered regulation\
**Repository Path:** [`compliance/public-sector/README.md`](README.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This directory contains public-sector compliance content of the library: sector-wide regulatory requirements that apply to government agencies, public bodies, and private organizations serving the public sector (for example, cloud-service providers to federal agencies under FedRAMP).

Content here is sector-conditional. Organizations outside the public sector and not providing services to the public sector can omit this directory, with one exception: the [page on the EU digital identity wallet](annex-eidas-requirements.md) also binds private organizations, for example banks and very large online platforms. Its section on applicability says who must read on.

---

## Applicability

This directory applies to organizations operating as any of the following:

- Government agencies and public bodies at any level (federal, national, regional, local).
- State-owned enterprises and public-sector corporations.
- Cloud-service providers offering services to government agencies (FedRAMP authorization, equivalent authorizations).
- Service providers and contractors to government agencies in scope of public-sector procurement and cyber-hygiene requirements.
- Private organizations that must accept the EU digital identity wallet or that provide a wallet or trust services, for the page on that wallet only.

---

## Documents in this directory

| Document | Type | Description |
| --- | --- | --- |
| [`annex-public-sector-requirements.md`](annex-public-sector-requirements.md) | Annex | Public-sector regulatory landscape across jurisdictions: procurement requirements, records management, freedom-of-information obligations, accessibility, and public-sector-specific cyber-hygiene frameworks. |
| [`annex-canada-public-sector-requirements.md`](annex-canada-public-sector-requirements.md) | Annex | Canada-specific public-sector GRC applicability foundation: federal, provincial, territorial, municipal, contractor, federally-regulated-financial-institution, and health-information boundaries, with an applicability decision tree and the section structure for the later domain clusters. |
| [`annex-fedramp-requirements.md`](annex-fedramp-requirements.md) | Annex | US Federal Risk and Authorization Management Program (FedRAMP) requirements for cloud-service providers to US federal agencies. |
| [`annex-eidas-requirements.md`](annex-eidas-requirements.md) | Annex | EU eIDAS (Regulation 910/2014 as amended by Regulation 2024/1183, the European Digital Identity Framework) requirements by role: wallet-relying party, private party that must accept the wallet, trust-service provider, public-sector body, and wallet provider. |

---

## Future-coverage placeholders

Country-level public-sector overlays. EU eIDAS now has a dedicated annex ([`annex-eidas-requirements.md`](annex-eidas-requirements.md)). Candidates for future addition include UK Government Cyber Security Strategy and GovAssure, Canada IT Standards for federal departments, Australia ISM (Information Security Manual) and PSPF (Protective Security Policy Framework), and other jurisdiction-specific frameworks as adopting organizations require.

---

## Relationship to the main library

The main library is sector-agnostic and applies to all adopting organizations. This directory's content extends but does not contradict the main library. Where a public-sector regulation requires specific control language, evidence formats, or operating cadences, the relevant annex states those requirements explicitly. Where the regulation's controls coincide with main-library controls, the main-library control remains the implementation; the annex documents how the implementation maps to the regulation's expectations.

Adopting organizations operating in the public sector or providing services to it consume:

1. The main library as the baseline.
2. The public-sector overview annex ([`annex-public-sector-requirements.md`](annex-public-sector-requirements.md)) for sector-wide requirements.
3. The regulation-specific annexes for the regulations the organization is in scope for (for example, FedRAMP for US federal cloud providers).

---

## Licence boundary

All original content is released under CC BY-SA 4.0. Annexes reference regulations and standards by name and section identifier; the underlying regulation text itself is not reproduced, except the short, attributed quotations that [`NOTICE.md`](../../NOTICE.md) allows or keeps under its transition clause (the Canada annex quotations were merged before the transition cutoff and are kept under that clause), each with its Licence basis statement as the licence compatibility rules of [`governance/specification-ingestion.md`](../../governance/specification-ingestion.md) define. Quoted text keeps its source licence and is not relicensed under CC BY-SA 4.0.

---

**End of Document**
