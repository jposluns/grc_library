# Coverage Gap Analysis Register

**Document Title:** Coverage Gap Analysis Register\
**Document Type:** Register\
**Version:** 1.4.5\
**Date:** 2027-01-01\
**Owner:** Governance Library Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`governance/register-document-index-and-classification.md`](register-document-index-and-classification.md), [`governance/register-canonical-citations.md`](register-canonical-citations.md), [`governance/register-glossary.md`](register-glossary.md), [`README.md`](../README.md), [`.working/TODO.md`](../.working/TODO.md)\
**Classification:** Public\
**Category:** Core Governance\
**Review Frequency:** Quarterly, and upon completion of any phase that closes a recorded gap\
**Repository Path:** [`governance/register-coverage-gaps.md`](register-coverage-gaps.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This register is the library's honest disclosure of what it does **not** yet cover. It exists so that adopting organizations can determine whether the library addresses their domain, sector, jurisdiction, or regulatory regime before they invest in adoption, and so contributors know where additions would have the most impact.

Coverage is recorded along five dimensions:

1. **Industry sectors**: vertical industry domains the library has or has not yet addressed.
2. **Jurisdictions**: country, regional, and supra-national regulatory regimes.
3. **Regulations and frameworks**: specific named instruments referenced in the library, with the depth of treatment recorded.
4. **Cloud and platform providers**: major hyperscalers and SaaS platforms.
5. **Technical capability areas**: domains within technology and operations.

Gaps may be **deliberately deferred** (recorded in [`.working/TODO.md`](../.working/TODO.md)), **out of scope** (not planned at all), or **in flight** (in active development on a feature branch).

This register is the source of truth for "is X covered?" questions. Where the library has substantive content, this register references it. Where it does not, this register says so.

---

## Conventions

For each entry:

- **Coverage**: one of *Substantive*, *Partial*, *Referenced*, *None*.
  - *Substantive*: one or more dedicated documents address the topic with sufficient depth for adoption.
  - *Partial*: materially addressed by documents in the library, broader or adjacent dedicated, while the row's named ask is not yet in the library.
  - *Referenced*: named or cited but without operational detail.
  - *None*: not covered.
- **Status**: *In library*, *Planned*, *Deferred*, *Out of scope*.
- **Planned target**: phase number, a stable TODO backlog topic (`TODO backlog: <topic>`), a backlog candidate not currently scheduled (`Backlog candidate: <topic>`), or "n/a".

---

## 1. Industry sectors

Industry sectors covered by `/compliance/<sector>/` sub-directories or otherwise addressed in the library.

| Sector | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| Logistics (transportation, warehousing, freight forwarding, customs brokerage) | Substantive | In library | n/a | [`compliance/logistics/`](../compliance/logistics/) with BASC, CTPAT, AEO-UK, PIP overlays |
| Financial services (banks, investment, insurance, payment, FMI) | Substantive | In library | n/a | [`compliance/financial-services/`](../compliance/financial-services/) with DORA, SOX |
| Healthcare (providers, payers, medtech, healthcare platforms) | Substantive | In library | n/a | [`compliance/healthcare/`](../compliance/healthcare/) |
| Energy and utilities (electricity, gas, water, renewables) | Substantive | In library | n/a | [`compliance/energy-and-utilities/`](../compliance/energy-and-utilities/) |
| Telecommunications (telcos, ISPs, IXPs, electronic communications) | Substantive | In library | n/a | [`compliance/telecommunications/`](../compliance/telecommunications/) |
| Public sector (government agencies, public bodies, CSPs to public sector) | Substantive | In library | n/a | [`compliance/public-sector/`](../compliance/public-sector/) with FedRAMP |
| Manufacturing (industrial, automotive, consumer goods) | Partial | Deferred | Backlog candidate: manufacturing sector overlay (not currently scheduled in TODO) | The operations OT suite (six documents plus README, graded Substantive in section 5) addresses industrial and ICS environments within broader and adjacent dedicated documents; the manufacturing sector overlay itself remains the gap. Likely cross-cuts with logistics |
| Retail and consumer goods | None | Deferred | Backlog candidate: retail sector overlay (not currently scheduled in TODO) | E-commerce-specific compliance, payment, consumer protection |
| Hospitality and travel | None | Deferred | Backlog candidate: hospitality sector overlay (not currently scheduled in TODO) | PCI DSS-heavy; some overlap with retail |
| Education | None | Deferred | Backlog candidate: education sector overlay (not currently scheduled in TODO) | FERPA (US), student-data regulations per jurisdiction |
| Defence and aerospace | None | Out of scope | n/a | Highly jurisdiction- and clearance-specific; not appropriate for a public library |
| Mining and extractive industries | None | Out of scope | n/a | Niche; would require subject-matter expertise the library does not have |
| Agriculture and food | None | Out of scope | n/a | Niche; HACCP and food-safety regulations are outside the library's information-security focus |
| Real estate and construction | None | Out of scope | n/a | Niche; minimal information-security overlap |
| Media and entertainment | None | Out of scope | n/a | Content licensing and IP-specific; outside library's scope |
| Gaming and online betting | None | Out of scope | n/a | Heavy jurisdictional regulation; specialized |
| Cannabis and regulated substances | None | Out of scope | n/a | Highly jurisdictional; specialized |

---

## 2. Jurisdictions

### 2.1 Privacy jurisdictions

The library's privacy domain has 30 jurisdiction-specific annexes in [`privacy/jurisdictions/`](../privacy/jurisdictions/). Coverage of major jurisdictions is generally substantive; the gaps below are known.

| Jurisdiction | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| Argentina (PDPA 2025 update) | Partial | Planned | TODO backlog: privacy jurisdiction gaps | Existing Latin America annex; Argentina-specific update pending |
| Chile | Substantive | In library | n/a | The dedicated annex [`privacy/jurisdictions/annex-privacy-chile.md`](../privacy/jurisdictions/annex-privacy-chile.md) covers the former text of Ley 19.628, in force until 14 October 2027, and Ley 19.628 as amended by Ley 21.719, which applies from 15 October 2027; not the rules for public bodies, the regulations, or the instructions of the Agencia |
| Saudi Arabia (PDPL 2023 update) | Substantive | In library | n/a | Dedicated annex [`privacy/jurisdictions/annex-privacy-saudi-arabia.md`](../privacy/jurisdictions/annex-privacy-saudi-arabia.md) reflects the 2023 implementing regulations (in force September 2023): automated-processing, breach, transfer, and penalty provisions |
| Mexico (LFPDPPP 2025) | Substantive | In library | n/a | Dedicated standalone annex [`privacy/jurisdictions/annex-privacy-mexico.md`](../privacy/jurisdictions/annex-privacy-mexico.md) (2025 LFPDPPP, Secretaría Anticorrupción y Buen Gobierno authority, ARCO rights, UMA fines); the Latin America annex Mexico section defers to it |
| Israel | None | Deferred | TODO backlog: privacy jurisdiction gaps | Privacy Protection Law and 2024 amendments |
| Egypt | None | Deferred | TODO backlog: privacy jurisdiction gaps | PDPL 2020 |
| Bahrain | None | Deferred | TODO backlog: privacy jurisdiction gaps | PDPL 2018 |
| Russia | None | Out of scope | n/a | Sanctions environment; not appropriate to actively curate |

### 2.2 Trade-security jurisdictions (trusted-trader programmes)

The library currently covers four trusted-trader programmes: BASC, US CTPAT, UK AEO, and Canada PIP. For scale: the AEO Compendium of the World Customs Organization (WCO), 2020 edition, counts 97 operational AEO programmes and 20 under development; BASC is not in it. Check the current edition before you quote these figures.

| Jurisdiction / programme | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| BASC (multi-country, predominantly Latin America) | Substantive | In library | n/a | [`compliance/logistics/`](../compliance/logistics/) |
| US CTPAT | Substantive | In library | n/a | IT controls + MSC controls |
| UK AEO | Substantive | In library | n/a | Annex + self-assessment procedure |
| Canada PIP | Substantive | In library | n/a | IT controls register |
| EU AEO (27 member states) | Referenced | Planned | TODO backlog: logistics country / programme expansion | High-priority addition; covers all EU. Mutual-recognition prose in the Canada PIP controls register and AEO (EU) columns and rows in the supply-chain programme-alignment matrix (the Union Customs Code row, the CTPAT and AEO-S mutual-recognition rows); arguably Partial on the matrix evidence, kept at the conservative grade until the dedicated annex ships |
| Mexico NEEC / OEA | Referenced | Planned | TODO backlog: logistics country / programme expansion | High-priority addition; NAFTA/USMCA partner. The supply-chain programme-alignment matrix carries a full NEEC programme-profile row, a NEEC domain column, shared-evidence rows, and application-priority and contacts rows (the columns-and-rows class that grades EU AEO), and the logistics README's candidates list and the glossary name the programme; unlike EU AEO it has no mutual-recognition pair rows, so the conservative grade holds until the dedicated annex ships |
| Brazil OEA (Operador Econômico Autorizado) | Referenced | Planned | TODO backlog: logistics country / programme expansion | The supply-chain programme-alignment matrix carries a full OEA programme-profile row, an OEA domain column, shared-evidence rows, two mutual-recognition rows (the AEO-S and EU AEO pairs), and application-priority and contacts rows (the columns-and-rows class that grades EU AEO, here including the pair rows EU AEO's own grade rests on); distinct from Mexico's programme of the same OEA name; kept at the conservative grade until the dedicated annex ships |
| Australia ATT (Australian Trusted Trader) | Referenced | Planned | TODO backlog: logistics country / programme expansion | High-priority addition. Named in the logistics README's future-addition candidates list and the glossary (the candidates-list class that grades My Health Records); no operational detail |
| Singapore STP / STP-Plus | Referenced | Planned | TODO backlog: logistics country / programme expansion | High-priority addition. Named in the logistics README's candidates list (STP) and the glossary (both STP and the STP-Plus enhanced tier); no operational detail |
| Japan AEO | Referenced | Planned | TODO backlog: logistics country / programme expansion | Named in the logistics README's candidates list and in the supply-chain matrix's CTPAT mutual-recognition cell; no operational detail |
| Korea AEO | Referenced | Planned | TODO backlog: logistics country / programme expansion | Named in the logistics README's candidates list and in the supply-chain matrix's CTPAT mutual-recognition cell; no operational detail |
| New Zealand SES (Secure Exports Scheme) | Referenced | Planned | TODO backlog: logistics country / programme expansion | Named in the logistics README's candidates list and the glossary; no operational detail |
| China AEO | None | Planned | TODO backlog: logistics country / programme expansion |  |
| Other WCO Member AEO programmes | None | Deferred | n/a | Cataloged in WCO AEO Compendium; added as adopters require |

### 2.3 Financial-services jurisdictions

| Jurisdiction / regulator | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| EU (DORA) | Substantive | In library | n/a | [`compliance/financial-services/annex-dora-implementation.md`](../compliance/financial-services/annex-dora-implementation.md) |
| US (SOX-ITGC) | Substantive | In library | n/a | [`compliance/financial-services/annex-sox-itgc.md`](../compliance/financial-services/annex-sox-itgc.md) |
| UK (PRA / FCA) | Partial | Planned | TODO backlog: financial-services country regulator overlays | The financial-services annex carries UK regime rows (FCA PS21/3, PRA SS1/21, the CTPs regime) plus a dedicated FCA/PRA operational-resilience mapping section; the dedicated regulator overlay remains the gap |
| US bank regulators (OCC, FRB, FDIC) | Referenced | Planned | TODO backlog: financial-services country regulator overlays | SOX covers reporting; bank-specific cyber expectations not yet detailed |
| US securities (SEC, FINRA) | Referenced | Planned | TODO backlog: financial-services country regulator overlays |  |
| Canada OSFI | Partial | Planned | TODO backlog: financial-services country regulator overlays | The financial-services annex carries Canada regime rows (B-13, B-10, B-7) plus a dedicated OSFI B-13 mapping section; the dedicated regulator overlay remains the gap |
| Australia APRA | Referenced | Planned | TODO backlog: financial-services country regulator overlays | Regime-table row in the financial-services annex (CPS 234, CPS 230), named structurally without operational detail per the annex's own Asia-Pacific note |
| Singapore MAS | Referenced | Planned | TODO backlog: financial-services country regulator overlays | Regime-table row in the financial-services annex (MAS TRM Guidelines, Cyber Hygiene Notice), named structurally without operational detail per the annex's own Asia-Pacific note |
| Japan FSA | Referenced | Planned | TODO backlog: financial-services country regulator overlays | Regime-table row in the financial-services annex (JFSA system-risk and cybersecurity guidelines), named structurally without operational detail per the annex's own Asia-Pacific note |
| Hong Kong HKMA | Referenced | Deferred | TODO backlog: financial-services country regulator overlays | Regime-table row in the financial-services annex (Supervisory Policy Manual technology and operational-risk modules), named structurally without operational detail per the annex's own Asia-Pacific note |
| Switzerland FINMA | Referenced | Deferred | TODO backlog: financial-services country regulator overlays | Regime-table row in the financial-services annex's Switzerland subsection (the FINMA operational-risks-and-resilience circular), named structurally without operational detail per the annex's own note |

### 2.4 Healthcare jurisdictions

| Jurisdiction / regulation | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| US HIPAA + HITECH | Substantive | In library | n/a | Dedicated US operational overlay [`compliance/healthcare/annex-healthcare-united-states.md`](../compliance/healthcare/annex-healthcare-united-states.md) (Security/Privacy/Breach/Enforcement rule-by-rule, pointing to the NIST SP 800-66r2 crosswalk without its tables), the [HIPAA operational procedure](../compliance/healthcare/procedure-hipaa-operational-compliance.md), and the sector annex overview. Both the operational overlay and the procedure cover the final Privacy Rule of 19 November 2026 (91 FR 74848; effective 19 January 2027, compliance by 19 July 2027), which, among other changes, cuts the time to act on an access request from 30 to 15 calendar days; see the US HIPAA row of the [canonical citations register](register-canonical-citations.md) |
| EU MDR / IVDR | Referenced | Planned | TODO backlog: healthcare country regulator overlays |  |
| UK NHS DSPT | Partial | Planned | TODO backlog: healthcare country regulator overlays | Healthcare-annex regime row plus a dedicated NHS DSPT mapping section (the 10 National Data Guardian standards mapped to library documents); the dedicated overlay remains the gap |
| Canada PHIPA and provincial frameworks | Referenced | Planned | TODO backlog: healthcare country regulator overlays | Healthcare-annex Canada regime rows name PHIPA and the provincial frameworks (Alberta PIPA and HIA, Manitoba and Nova Scotia PHIA); no operational mapping yet |
| Australia My Health Records Act | Referenced | Planned | TODO backlog: healthcare country regulator overlays | Named only in the healthcare README's future-coverage candidates list, the same evidence class the US-securities row's FINRA half already grades Referenced; the weakest evidence basis among this row and the Referenced rows for EU AEO, Australia APRA, Singapore MAS, Japan FSA, Hong Kong HKMA, Switzerland FINMA, Canada PHIPA and provincial frameworks, ISO 9001, ISO 14001, SWIFT CSP, and TOGAF, disclosed as such |

### 2.5 AI jurisdictions

The `ai/jurisdictions/` structure (parallel to `privacy/jurisdictions/`) was founded by the EU AI Act annex and now holds fifteen dedicated annexes. Fourteen of them cover thirteen jurisdictions: Australia, Canada, the European Union, Malaysia, Singapore (two annexes), South Korea, the United Kingdom, US California (CCPA ADMT), US Colorado, US federal (OMB memoranda), US Illinois, US New York City, and US Texas. The fifteenth covers the acts of several US states on chatbots, AI companions, and very large AI models on one page. The remaining candidates below are source-gated or awaiting an annex; see the TODO backlog's AI-jurisdiction-overlays item for the remaining candidates.

| Jurisdiction | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| EU (AI Act 2024/1689) | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-european-union.md`](../ai/jurisdictions/annex-ai-european-union.md) (per-regime consolidated view: operator roles, risk tiers, obligation chains, timeline, penalties), founding the `ai/jurisdictions/` structure |
| Australia | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-australia.md`](../ai/jurisdictions/annex-ai-australia.md) (Privacy Act automated-decision transparency amendments, in force since 10 December 2026, plus the Voluntary AI Safety Standard) |
| Canada | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-canada.md`](../ai/jurisdictions/annex-ai-canada.md) (Treasury Board Directive on Automated Decision-Making, plus provincial and sectoral instruments). AIDA is not in force and is no open gap: it was part of Bill C-27, which lapsed on 6 January 2025 (Canada AIDA row of the [canonical citations register](register-canonical-citations.md)) |
| Malaysia | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-malaysia.md`](../ai/jurisdictions/annex-ai-malaysia.md) (National Guidelines on AI Governance and Ethics, MOSTI, 2024, revised November 2024: seven voluntary principles, guidance by stakeholder group; no legal duty) |
| Singapore | Substantive | In library | n/a | Two dedicated jurisdiction annexes, [`ai/jurisdictions/annex-ai-singapore.md`](../ai/jurisdictions/annex-ai-singapore.md) (Model AI Governance Framework for Generative AI) and [`ai/jurisdictions/annex-ai-singapore-agentic-ai.md`](../ai/jurisdictions/annex-ai-singapore-agentic-ai.md) (Model AI Governance Framework for Agentic AI); both frameworks are advisory rather than legislation |
| US California (CCPA ADMT) | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-us-california.md`](../ai/jurisdictions/annex-ai-us-california.md) (11 CCR Article 11 sections 7200 to 7222: pre-use notice, opt-out, access, human-appeal alternative), the canonical home for the CCPA ADMT limb; the US privacy annex keeps the risk-assessment and cybersecurity-audit slices |
| US Colorado | Substantive | In library | n/a | Dedicated two-regime jurisdiction annex [`ai/jurisdictions/annex-ai-us-colorado.md`](../ai/jurisdictions/annex-ai-us-colorado.md) (SB 24-205 re-enacted by SB 26-189: developer and deployer duties, consumer rights, meaningful human review, AG-exclusive enforcement, transition timeline) |
| US New York City | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-us-new-york-city.md`](../ai/jurisdictions/annex-ai-us-new-york-city.md) (Local Law 144 of 2021, automated employment decision tools), with the implementing DCWP rule held in the reference base and currency confirmed 2026-07-11 |
| Illinois (US state) | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-us-illinois.md`](../ai/jurisdictions/annex-ai-us-illinois.md) (HB 3773 / Public Act 103-0804, AI in employment: an Illinois Human Rights Act amendment making discriminatory AI use, zip-code proxying, and failure to give employee notice each a civil rights violation), effective 1 January 2026, with the primary held in the reference base and a canonical-citations row verified 2026-07-24 |
| US federal (executive branch) | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-us-federal.md`](../ai/jurisdictions/annex-ai-us-federal.md) (OMB M-25-21 agency AI governance and high-impact minimum practices, M-25-22 AI acquisition contract terms, M-26-04 Unbiased AI Principles in LLM contracts; binding on agencies, reaching vendors through contracts), with America's AI Action Plan (July 2025) as strategy context and Executive Order 14365 on state AI laws |
| Texas (US state) | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-us-texas.md`](../ai/jurisdictions/annex-ai-us-texas.md) (Texas Responsible Artificial Intelligence Governance Act (TRAIGA), HB 149: prohibited AI uses, governmental-agency and health-care-provider disclosure, and AG enforcement), effective 1 January 2026 |
| UK AI regulatory framework | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-united-kingdom.md`](../ai/jurisdictions/annex-ai-united-kingdom.md) (AI regulation white paper CP 815, 2023, and government response CP 1019, 2024: five non-statutory cross-sectoral principles applied by existing regulators; no new legal duty) |
| China generative AI rules | Partial | Planned | TODO backlog: AI jurisdiction overlays | The China privacy annex carries a described-obligations bullet for the Interim Measures for the Management of Generative AI Services plus dedicated Generative-AI obligations and enforcement subsections (the UK-AI-framework adjacent-dedicated-subsection pattern), and the jurisdiction index carries Generative-AI cells in its file, regime, and developments tables; unlike the Colorado basis there is no canonical-citations row; the dedicated AI jurisdiction annex remains the gap |
| Korea AI framework | Substantive | In library | n/a | Dedicated jurisdiction annex [`ai/jurisdictions/annex-ai-south-korea.md`](../ai/jurisdictions/annex-ai-south-korea.md) (Framework Act on the Development of AI and Establishment of Trust, Law No. 20676 of 21 January 2025, last amended by Law No. 21311 of 20 January 2026, most of it in force since 22 January 2026 and all of it since 21 July 2026: check and measures for high-impact AI, three notice and label duties, safety duties for very large systems, domestic representative), working from the Korean texts of the act and its Enforcement Decree |
| Vietnam AI law | Referenced | Planned | TODO backlog: AI jurisdiction overlays | As of 2026-08-04, secondary sources report Vietnam enacted a standalone AI law (reported as Law 134/2025/QH15); text not held, so [`privacy/jurisdictions/annex-privacy-vietnam.md`](../privacy/jurisdictions/annex-privacy-vietnam.md) names it as adopted but defers it (asserts nothing about its number, dates, scope or provisions), scoped out in its Limitations. Queued for acquisition into the reference base (not freely retrievable: thuvienphapluat.vn 403, luatvietnam.vn subscriber-gated). <!-- ref-absence: 134/2025/QH15 --> |
| US state acts on generative AI, chatbots, and very large AI models (California, Utah, Washington, Oregon, Colorado HB 26-1263, New York) | Substantive | In library | n/a | Dedicated joint annex [`ai/jurisdictions/annex-ai-us-chatbots-and-large-models.md`](../ai/jurisdictions/annex-ai-us-chatbots-and-large-models.md) (California SB 243, SB 1119, SB 867, AB 1609, SB 53, AB 2013, the California AI Transparency Act with AB 853, SB 1000, and AB 2713, AB 1405, SB 1050, AB 489, AB 1979, SB 503, and AB 316, New York General Business Law articles 44-C, 47, 48, and 48*2, the New York RAISE Act, Washington HB 2225, Oregon SB 1546, and Utah Code chapter 13-72c: who is bound, duties, exceptions, time limits, enforcement, open points, and steps). Section 7.5 of [`ai/policy-ai-compliance.md`](../ai/policy-ai-compliance.md) names Utah Code chapters 13-72a, 13-72b, 13-72c, and 13-77, Washington HB 2225, Oregon SB 1546 (2026), Colorado HB 26-1263, New York General Business Law articles 44-C, 47, 48, and 48*2, the RAISE Act, and the same Californian acts. The annex [`ai/jurisdictions/annex-ai-us-colorado.md`](../ai/jurisdictions/annex-ai-us-colorado.md) covers Colorado HB 26-1263, and [`privacy/jurisdictions/annex-privacy-united-states.md`](../privacy/jurisdictions/annex-privacy-united-states.md) covers Utah Code chapters 13-72a, 13-72b, and 13-77. Two gaps remain: laws that these acts name and that were not read, among them New York General Business Law article 45 and chapter 19.86 RCW (see "Limitations" in the annex), and California SB 1159 on dealings with public bodies, which the annex names only in short |

## 3. Regulations and frameworks referenced but not detailed

Regulations and frameworks named in the library but without dedicated operational treatment. Whether they need dedicated treatment depends on adopter demand.

| Instrument | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| ISO 9001 (quality management) | Referenced | Out of scope | n/a | Quality management is outside the library's information-security/GRC scope. The CAPA procedure operationalizes ISO 9001 clauses 10.1 and 10.2 as its primary source, and the library-quality cadence procedure plus further governance documents cite it in framework tables; arguably Partial on the CAPA evidence (the ITIL 4 row's shape), kept at the conservative grade since only two clauses of the QMS are operationalized; dedicated treatment stays out of scope |
| ISO 22301:2019 (business continuity) | Substantive | In library | n/a | Throughout resilience domain |
| ISO 31000:2018 (risk management) | Substantive | In library | n/a | Throughout risk domain |
| ISO 14001 (environmental management) | Referenced | Out of scope | n/a | ESG content references it (e.g. the IT-financial-management standard's sustainability crosswalk); not in scope for dedicated treatment |
| PCI DSS 4.0.1 | Partial | Deferred | Backlog candidate: PCI DSS payments annex (not currently scheduled in TODO; the financial-services TODO item covers country regulators only) | Payments-specific. The PCI DSS section of the [financial-services annex](../compliance/financial-services/annex-financial-services-sector-requirements.md) explains the scope and maps the 12 requirements, by group, to library documents or control areas; the dedicated payments annex remains the gap |
| Basel III | Referenced | Deferred | Backlog candidate: Basel III banking annex (not currently scheduled in TODO; the financial-services TODO item covers country regulators only) | Banking-specific; would fit under financial-services |
| IEC 62443 (OT security) | Partial | Deferred | Backlog candidate: IEC 62443 depth annex (not currently scheduled in TODO; the OT suite itself is in the library, see section 5, Technical capability areas) | High-priority for industrial/energy/logistics sectors. The OT/ICS Security Standard in [`operations/ot/`](../operations/ot/) aligns to IEC 62443 as its primary framework, with zone and conduit risk assessment per part 3-2 and security-level targets and achievement per part 3-3 (current editions: IEC 62443-3-2:2020 and IEC 62443-3-3:2013); the dedicated depth annex remains the gap |
| NERC CIP | Referenced | Planned | TODO backlog: energy and utilities country regulator overlays | High-priority for energy sector |
| SWIFT CSP (Customer Security Programme) | Referenced | Deferred | Backlog candidate: SWIFT CSP annex (not currently scheduled in TODO; the financial-services TODO item covers country regulators only). The financial-services annex names SWIFT CSP in its regime table and attestation row ([`compliance/financial-services/annex-financial-services-sector-requirements.md`](../compliance/financial-services/annex-financial-services-sector-requirements.md)) | Financial-services payment networks |
| SOC 2 (Trust Services Criteria) | Referenced | Deferred | Backlog candidate: SOC 2 TSC-to-document mapping (not currently scheduled in TODO) | Named as a target attestation corpus-wide (the audit-evidence and regulator-interaction templates, the glossary, the maturity self-assessment) but no matrix maps the Trust Services Criteria (the CC-series common criteria plus the Availability, Confidentiality, Processing Integrity, and Privacy categories) to library documents |
| ITIL 4 | Partial | Out of scope | n/a | Service management framework; operational rather than governance. [`operations/framework-it-service-management.md`](../operations/framework-it-service-management.md) consolidates the ITIL-based ITSM processes (SMO oversight, process ownership); dedicated ITIL-instrument treatment stays out of scope |
| TOGAF | Referenced | Out of scope | n/a | Architecture framework; operational. Framework-table rows in six architecture documents in the library (the enterprise-architecture framework, the reference-architecture standard, the architecture-review procedure, and three further standards); dedicated TOGAF treatment stays out of scope |
| COBIT 2019 | Substantive | In library | n/a | Cited throughout governance and compliance |
| FATF Recommendations (AML/CFT + Recommendation 16 travel rule) | Partial | Deferred | Backlog candidate: crypto-asset AML/CFT and travel-rule coverage (FATF 2021 virtual-asset guidance and the October 2025 Recommendations now held) | Generic AML/CFT is materially addressed in [`compliance/financial-services/annex-financial-services-sector-requirements.md`](../compliance/financial-services/annex-financial-services-sector-requirements.md) (CDD, EDD, transaction monitoring, SAR, retention, training); the crypto-asset-specific AML/CFT and Recommendation 16 travel rule remain deferred, as [`crypto/README.md`](../crypto/README.md) discloses. |
| EU Cyber Resilience Act (Regulation (EU) 2024/2847) | Substantive | In library | n/a | Dedicated annex [`compliance/annex-eu-cyber-resilience-act.md`](../compliance/annex-eu-cyber-resilience-act.md) |
| EU Data Act (Regulation (EU) 2023/2854) | Substantive | In library | n/a | Dedicated annex [`compliance/annex-eu-data-act.md`](../compliance/annex-eu-data-act.md), with the [`compliance/procedure-eu-data-act-requests.md`](../compliance/procedure-eu-data-act-requests.md) procedure for requests |

---

## 4. Cloud and platform providers

The library is cloud-provider-agnostic. Provider-specific guidance is recorded as a known gap.

| Provider / platform | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| Provider-agnostic cloud guidance | Substantive | In library | n/a | Throughout operations and supply-chain |
| AWS-specific overlays | Partial | Deferred | Backlog candidate: per-cloud governance overlays (not currently scheduled in TODO; the multi-cloud TODO item covers only cross-cloud governance) | The AWS hardening baseline is [`dev-security/standard-cloud-hardening-baseline-aws.md`](../dev-security/standard-cloud-hardening-baseline-aws.md), a dedicated per-cloud technical standard; the governance overlay itself remains the gap |
| Azure-specific overlays | Partial | Deferred | Backlog candidate: per-cloud governance overlays (not currently scheduled in TODO; the multi-cloud TODO item covers only cross-cloud governance) | The Azure hardening baseline is [`dev-security/standard-cloud-hardening-baseline-azure.md`](../dev-security/standard-cloud-hardening-baseline-azure.md), a dedicated per-cloud technical standard; the governance overlay itself remains the gap |
| GCP-specific overlays | Partial | Deferred | Backlog candidate: per-cloud governance overlays (not currently scheduled in TODO; the multi-cloud TODO item covers only cross-cloud governance) | The GCP hardening baseline is [`dev-security/standard-cloud-hardening-baseline-gcp.md`](../dev-security/standard-cloud-hardening-baseline-gcp.md), a dedicated per-cloud technical standard; the governance overlay itself remains the gap |
| Multi-cloud governance patterns | None | Deferred | TODO backlog: multi-cloud governance overlay |  |
| Kubernetes-specific governance | Partial | Deferred | Backlog candidate: Kubernetes-specific governance (not currently scheduled in TODO) | Could live in operations or dev-security. [`dev-security/standard-container-and-image-security.md`](../dev-security/standard-container-and-image-security.md) carries Kubernetes-specific operational controls (the pod-security-standards baseline, host-namespace prohibitions, a full orchestrator-security section) and its framework table cites CIS benchmarks and the Kubernetes Pod Security Standards; dedicated Kubernetes governance remains the gap |
| Serverless / FaaS-specific governance | Partial | Deferred | Backlog candidate: serverless-specific governance (not currently scheduled in TODO) | [`dev-security/standard-container-and-image-security.md`](../dev-security/standard-container-and-image-security.md) carries a dedicated serverless-container-platforms section, and all three per-cloud hardening baselines carry serverless compute/platform control rows; dedicated FaaS governance remains the gap |
| SaaS-specific SPM (Security Posture Management) | Substantive | In library | n/a | Adjacent to supply-chain domain. Dedicated standard [`security/standard-saas-security-posture-management.md`](../security/standard-saas-security-posture-management.md) addresses SaaS inventory, configuration baselines, continuous posture monitoring, SaaS-to-SaaS integration risk, third-party application access, shadow-SaaS detection, and offboarding |

---

## 5. Technical capability areas

| Area | Coverage | Status | Planned target | Notes |
| --- | --- | --- | --- | --- |
| Operational Technology (OT) security | Substantive | In library | n/a | [`operations/ot/`](../operations/ot/): overview annex, OT/ICS Security Standard, OT Incident Response Procedure, OT Change Management Procedure, OT Asset Inventory and Lifecycle Register, BMS Overlay Annex. IEC 62443 family and NIST SP 800-82 Rev. 3 catalogued in canonical citations. |
| Identity governance (workforce IAM) | Substantive | In library | n/a | Throughout security domain |
| Customer Identity (CIAM) | Referenced | Deferred | TODO backlog: identity-specific content depth | Adopter UX and consumer-data dimensions |
| Federated identity (SAML, OIDC) | Partial | In library | n/a | Referenced in IAM standards; dedicated patterns deferred |
| Quantum cryptography readiness | Substantive | In library | n/a | PQC roadmap exists; deepening is queued in the TODO backlog (quantum cryptography readiness deepening) |
| Post-quantum crypto migration playbook | Partial | Deferred | TODO backlog: quantum cryptography readiness deepening | The PQC roadmap in the library carries a migration-scope table (per-function PQC targets and priorities) and a six-phase migration roadmap (per-phase deliverables for all six phases) (the Manufacturing adjacent-dedicated pattern; the sibling readiness row grades the same roadmap Substantive); the dedicated runbook-level migration playbook remains the gap |
| Crypto-agility patterns | Partial | Deferred | TODO backlog: quantum cryptography readiness deepening | The PQC roadmap's Crypto-agility section ([`security/roadmap-post-quantum-cryptography.md`](../security/roadmap-post-quantum-cryptography.md)) requires externalized algorithm configuration, algorithm negotiation and rotation without redeployment in the systems that support them, a recorded and followed replacement, isolation or decommissioning route, with evidence of the route chosen, for the systems that do not, a pinning-point inventory, classical-only fallback only as that section sets, and an exercised rotation test or a review of the recorded replacement, isolation or decommissioning route; the dedicated crypto-agility patterns document remains the gap |
| AI/ML governance | Substantive | In library | n/a | Throughout AI domain |
| AI model routing and selection governance | Partial | Out of scope | n/a | Model-selection and tiered-routing are addressed by standards in the library ([`standard-ai-inference-cost-governance.md`](../ai/standard-ai-inference-cost-governance.md) records model-selection rationale and cheaper-model/tiered-routing fallback; [`standard-ai-access-and-agent-permissions.md`](../ai/standard-ai-access-and-agent-permissions.md) records routing decisions with the chosen model and rationale; model selection is an ADR); dedicated routing/selection governance (consolidated selection criteria, fallback-quality governance, routing auditability) remains the gap. No dedicated document is planned; the maintainer may revisit this |
| AI batch inference governance | Partial | Out of scope | n/a | Provider batch-API usage is addressed operationally in [`standard-ai-inference-cost-governance.md`](../ai/standard-ai-inference-cost-governance.md) (batch APIs for non-interactive workloads); dedicated batch-inference governance (scheduling, cost/latency SLOs, failure handling) remains the gap. No dedicated document is planned; the maintainer may revisit this |
| Self-hosted model serving architecture | Partial | Out of scope | n/a | Self-hosted models are addressed in documents in the library ([`procedure-foundation-model-lifecycle.md`](../ai/procedure-foundation-model-lifecycle.md) secure-hosting plan; [`standard-ai-inference-cost-governance.md`](../ai/standard-ai-inference-cost-governance.md) self-hosted hosting cost; [`standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md) self-hosted security review); a dedicated serving architecture (serving, capacity, and isolation model) remains the gap. No dedicated document is planned; the maintainer may revisit this |
| AI use-case portfolio schema | Partial | Out of scope | n/a | Idea-stage governance exists ([`framework-ai-value-and-decision-governance.md`](../ai/framework-ai-value-and-decision-governance.md)) and the AI System Register ([`template-ai-system-register.md`](../ai/template-ai-system-register.md)) already admits proposed use cases (Business Purpose, Lifecycle Status of Proposed); a fuller opportunity-portfolio and value-hypothesis schema remains the gap. No dedicated document is planned; the maintainer may revisit this |
| AI red-team methodology depth | Substantive | In library | n/a | Adversarial test reference, red team report template, agentic security standard with 19 threat classes (TC-01 to TC-19), classical ML adversarial taxonomy, AI-driven offensive tool governance (§33 of agentic standard) |
| AI-driven offensive security tool governance | Substantive | In library | n/a | [`standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md) §33 (OFFAI-SEC-01 to 10); tooling landscape register references PentestGPT, PentAGI, Strix, HexStrike AI, BurpGPT |
| ML model file scanning (pickle, H5, Keras, SavedModel) | Substantive | In library | n/a | SUPPLY-SEC-07 control in agentic standard; references modelscan, picklescan, fickling patterns |
| Multimodal AI threats (image, audio, video, OCR, PDF, QR) | Substantive | In library | n/a | RUNTIME-SEC-07 / 08 in agentic standard; TC-13 multimodal injection threat class |
| Agent goal stability and inter-agent communication compromise | Substantive | In library | n/a | AGENT-SEC-15 / 16; TC-14 / TC-15 threat classes |
| Classical ML adversarial taxonomy (evasion, poisoning, extraction, inference) | Substantive | In library | n/a | [`standard-ai-model-risk.md`](../ai/standard-ai-model-risk.md) §3.5 restructured into 6 subsections covering ART/AIJack/HEART-equivalent threats |
| Citation verification methodology and freshness governance | Substantive | In library | n/a | [`specification-citation-verification.md`](specification-citation-verification.md); [`register-canonical-citations.md`](register-canonical-citations.md); [`lint-citation-verification-freshness.py`](../.claude/skills/corpus-management/tools/lint-citation-verification-freshness.py); [`lint-tooling-provenance-freshness.py`](../.claude/skills/corpus-management/tools/lint-tooling-provenance-freshness.py) |
| AI security tooling landscape (curated index) | Substantive | In library | n/a | [`register-ai-security-tooling-landscape.md`](register-ai-security-tooling-landscape.md) with 55 entries across 9 categories, per-entry Provenance blocks |
| Audit programme (automated linting and conformance) | Substantive | In library | n/a | The full gate suite runs on every PR in the `local-quality` run, and a subset of 12 of those gates runs in the GitHub pull-request job (see [`.claude/skills/corpus-management/specs/specification-audit-programme.md`](../.claude/skills/corpus-management/specs/specification-audit-programme.md) §6 for the canonical gate inventory and current gate count); coverage spans metadata integrity, language and style, reference integrity, content-drift defence, programme and index integrity, security and privacy, and freshness and lifecycle (see specification §5 for the functional categorization and §6 for the per-gate detail) |
| MCP server security | Substantive | In library | n/a | Throughout AI domain; MCP-SEC-01 to 10 in agentic standard; [`register-mcp-server.md`](../ai/register-mcp-server.md); Lasso MCP Gateway pattern referenced |
| Generative AI specifically | Substantive | In library | n/a | Heavy coverage in AI domain |
| Synthetic data governance | Referenced | Deferred | n/a | Touched in AI data governance; could be dedicated |
| Data mesh / data product governance | Partial | Deferred | Backlog candidate: data mesh governance guide (not currently scheduled in TODO) | [`architecture/standard-data-architecture.md`](../architecture/standard-data-architecture.md) sets domain ownership, data-product owners, contract-based internal sharing, per-product quality SLOs where appropriate, and a federated data council for cross-domain concerns, in outline; a data-mesh operating model (self-serve data platform, computational federated governance, global interoperability policies) is not covered |
| Semantic layer and business-definition governance | None | Planned | TODO backlog: semantic layer and business-definition governance standard | The lifecycle governance of shared business definitions, glossary terms, ontologies and metric definitions that centralized context and semantic layers (including AI retrieval context) depend on: ownership, change control, versioning and cross-domain reconciliation. Adjacent controls exist but do not cover this lifecycle: data stewards maintain data dictionaries ([`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md)), reference data are centrally curated, master entities have designated master systems, and hierarchies are versioned ([`architecture/standard-data-architecture.md`](../architecture/standard-data-architecture.md)), and metric registers require an owner and a measurement or interpretation rule per metric |
| Privacy engineering patterns | Partial | In library | n/a | Privacy domain has principles and standards; pattern catalogue absent |
| Threat modelling methodologies | Substantive | In library | n/a | Dedicated standard [`security/standard-threat-modelling.md`](../security/standard-threat-modelling.md) |
| Security chaos engineering | None | Out of scope | n/a | Emerging discipline; outside current scope |
| Bug bounty / responsible disclosure programmes | Partial | In library | n/a | Touched in security incident response; could be dedicated |

---

## 6. Document-type capability gaps

Within the library's doctype vocabulary, some types are under-represented relative to their natural use.

| Capability | Coverage | Status | Notes |
| --- | --- | --- | --- |
| Adopter quickstart templates per profile | Partial | Planned | Backlog candidate: per-profile quickstarts (not currently scheduled in TODO). The [general quickstart](template-quickstart.md) and the [startup roadmap](template-startup-roadmap.md) serve the capability generically. The roadmap replaces profiles with a core baseline plus modules (its Scope section), so it is open whether per-profile variants are still wanted; the Governance Library Maintainer decides |
| Interactive maturity assessment | Partial | Planned | Backlog candidate: interactive maturity assessment (not currently scheduled in TODO). The maturity self-assessment template ([`governance/template-maturity-self-assessment.md`](template-maturity-self-assessment.md)) and the static scorecard serve the assessment capability; interactivity itself remains the gap |
| Implementation roadmap templates | Partial | Planned | Backlog candidate: further roadmap templates (not currently scheduled in TODO). The implementation roadmap and the startup roadmap are in governance/; further profile- or sector-specific templates remain the gap |
| Decision-tree adopter navigator | Substantive | In library | [`governance/decision-tree.md`](decision-tree.md) |
| Worked examples / case studies | Partial | In library | Two worked examples: [`governance/worked-example.md`](worked-example.md) (a draft becomes a library document) and [`.claude/skills/corpus-management/docs/worked-example-adoption.md`](../.claude/skills/corpus-management/docs/worked-example-adoption.md) (adoption into a running programme). Case studies of real organizations stay out of scope: the library is organization-neutral, and they would conflict with that posture |
| Regulator interaction templates (notification, attestation, response) | Substantive | In library | [`compliance/template-regulator-interaction.md`](../compliance/template-regulator-interaction.md) |
| Audit evidence package templates | Substantive | In library | [`compliance/template-audit-evidence-package.md`](../compliance/template-audit-evidence-package.md) |

---

## How this register is used

For adopters:

1. Search for the sector, jurisdiction, or regulation relevant to your organization.
2. Read the **Coverage** and **Status** columns to set expectations.
3. Where coverage is *Substantive*, follow the link to the relevant library documents.
4. Where coverage is *None* or *Deferred*, check the **Planned target** column for the relevant TODO priority and consult [`.working/TODO.md`](../.working/TODO.md) for context.
5. Where coverage is *Out of scope*, expect the library to not address the topic; consider whether a parallel specialized resource is needed.

For contributors:

1. Identify *Planned* entries with TODO targets matching your contribution interest.
2. Update this register's **Coverage** and **Status** columns as part of the PR that closes a gap.
3. Add a new row when introducing coverage of a previously-unrecorded sector, jurisdiction, regulation, or capability.

---

## Maintenance

- Quarterly review by the Governance Library Maintainer to update statuses and add newly-identified gaps.
- Per-PR update when a phase closes a recorded gap.
- New rows may be added at any time when an adopter or contributor surfaces a gap not currently recorded.

---

**End of Document**
