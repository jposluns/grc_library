# Adopter Decision Tree

**Document Title:** Adopter Decision Tree\
**Document Type:** Guide\
**Version:** 1.1.4\
**Date:** 2027-01-01\
**Owner:** Governance Library Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`.claude/skills/corpus-management/docs/adopter-guide.md`](../.claude/skills/corpus-management/docs/adopter-guide.md), [`governance/register-document-index-and-classification.md`](../governance/register-document-index-and-classification.md), [`README.md`](../README.md), [`governance/worked-example.md`](worked-example.md)\
**Classification:** Public\
**Category:** Documentation\
**Review Frequency:** Annual and upon material change to the library structure or the adoption model\
**Repository Path:** [`governance/decision-tree.md`](decision-tree.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Overview

A structured navigator for adopting organizations: "I have these characteristics; which library documents should I read first, in what order?" It is a controlled reference artefact that complements [`.claude/skills/corpus-management/docs/adopter-guide.md`](../.claude/skills/corpus-management/docs/adopter-guide.md): the adopter guide gives general adoption principles; this document gives a sequenced reading order.

### Where this fits among the adopter entry points

The canonical front door for adopters is [`governance/portal.md`](portal.md) (audience-keyed grouping by role). This decision tree is one of five deeper-dive paths that branch off the portal; it answers "in what order should I read the documents that apply to me?". The other four are [`.claude/skills/corpus-management/docs/adopter-guide.md`](../.claude/skills/corpus-management/docs/adopter-guide.md) (fork-and-adapt principles), [`governance/template-quickstart.md`](template-quickstart.md) (what to copy on Day 1), [`governance/template-startup-roadmap.md`](template-startup-roadmap.md) (the long-form module-composition workbook), and [`governance/template-implementation-roadmap.md`](template-implementation-roadmap.md) (calendar phasing). The portal's "Other entry points and when to use them" table picks the right path by question; see the portal Overview.

---

## How to use this guide

1. Identify your organization's characteristics across the dimensions in **Section 1** (size, sector, jurisdiction, regulated activities, technology footprint).
2. Read the **Section 2** baseline that applies to every adopter, in the order listed.
3. Layer the **Section 3** sector-conditional content based on your sector (only the sub-directories that apply, plus any entry for a law or programme in Section 1.4 that applies to you).
4. Layer the **Section 4** jurisdiction-conditional content based on where you operate, where your data subjects are, and where your products and services are used (outside the EU too, read Section 4.2 if you make, sell, rent, lease, or otherwise supply products for the EU market, paid or free, provide digital or cloud services there, or supply data to recipients there).
5. Layer the **Section 5** technical-capability content based on your stack and operations.
6. Use the **Section 6** roadmap suggestions to phase adoption over 30 / 90 / 180 days (this tree's own starter / mid-market / enterprise sets in Sections 6.1 to 6.3, the starter set applying to any adopter; a deliberately distinct phasing from the implementation roadmap's 90 / 180 / 365-day reference calendar, which paces module composition rather than adopter size).

For terms and acronyms used below, see [`governance/register-glossary.md`](../governance/register-glossary.md). For known coverage gaps, see [`governance/register-coverage-gaps.md`](../governance/register-coverage-gaps.md).

---

## 1. Adopter dimensions

Answer each of the following to determine your reading path.

### 1.1 Organization size

- **Small** (under 50 employees)
- **Mid-market** (50 to 500)
- **Large enterprise** (500 to 5000)
- **Multi-national enterprise** (5000+)

These bands select reading paths in this document. They are a different axis from the [`.claude/skills/corpus-management/docs/adopter-guide.md`](../.claude/skills/corpus-management/docs/adopter-guide.md) Tier 1 sizing cue ("under approximately 200 staff"), which decides how many documents to START with; a 150-person organization is Mid-market here and, where the guide's other cues also hold (low regulatory exposure, no high-risk AI in production), still a Tier 1 starter there.

### 1.2 Industry sector (select all that apply)

- Logistics (transportation, warehousing, freight forwarding, customs brokerage)
- Financial services (banks, investment, insurance, payments, financial market infrastructure (FMI))
- Healthcare (providers, payers, medtech, healthcare platforms)
- Energy and utilities
- Telecommunications
- Public sector (or service provider to public sector)
- Other / general technology

### 1.3 Jurisdictional footprint (select all that apply)

- European Union
- United Kingdom
- United States (federal)
- United States (state: California, New York, others)
- Canada
- Australia / New Zealand
- Singapore / South-East Asia
- Japan / Korea
- China
- Latin America
- Other

### 1.4 Regulated activities (select all that apply)

- Process personal data through an establishment in the EU, or of people in the EU to whom you offer goods or services or whose behaviour there you monitor (GDPR; see also Section 2.5)
- Process personal data through an establishment in the UK, or of people in the UK to whom you offer goods or services or whose behaviour there you monitor (UK GDPR; see also Section 2.5)
- Process personal data in the US or of US residents (federal sector laws, and state privacy laws such as the CCPA/CPRA in California; see Section 4.1)
- Process personal data in the course of commercial activity in Canada, or employee and applicant data in connection with the operation of a federal work, undertaking, or business (PIPEDA s. 4(1)), or process personal data in the course of carrying on an enterprise (Quebec Law 25)
- Operate as a financial-services entity in the EU, including as a crypto-asset service provider or an issuer of asset-referenced tokens, or provide ICT services to one, meaning ongoing digital and data services through ICT systems, hardware as a service and certain other hardware services included; DORA Article 3(21) has the full definition (DORA in scope: Section 3.2, item 3). DORA leaves out the entities that its Article 2(3) names, among them insurance, reinsurance, and ancillary insurance intermediaries that are micro, small, or medium-sized enterprises
- Publicly-traded in the US, or required to file reports with the US securities regulator, or within another trigger of the SOX annex, such as a reporting issuer in Canada, a listed company in Japan, a subsidiary within the financial-reporting controls of a listed parent, or a provider of services that support the financial-reporting controls of a listed entity, where that entity has requested a SOC 1 Type II report (SOX or an equivalent regime in scope: Section 3.2, item 4)
- Provide cloud services to US federal agencies (FedRAMP in scope: Section 3.6, item 3)
- Operate in the US as a health plan, a healthcare clearinghouse, or a healthcare provider that transmits health information electronically in connection with a covered transaction, such as a claim (45 CFR 160.102(a)(3)), or handle protected health information for one of these as a business associate or its subcontractor (HIPAA in scope: Section 3.3, item 3)
- Essential or important entity in the EU, by type and size (for some types, such as trust or DNS service providers, whatever your size) or because a Member State identifies you, or provider of domain name registration services there (NIS 2 in scope: Section 4.2)
- Make, import, rebrand, substantially modify, or commercially supply (by sale or otherwise, paid or free) software or hardware for the EU market, wherever you are established, if its intended or reasonably foreseeable use includes a direct or indirect, logical or physical data connection to a device or network, or steward open-source software (EU Cyber Resilience Act in scope, with some exceptions; see Section 4.2)
- Have one of these roles (EU Data Act in scope, with some exceptions; makers, digital and cloud service providers, and data holders that supply recipients in the EU are bound wherever they are established; see Section 4.2):
  - make connected products (things that collect data on their use or surroundings and can pass them on, even only by cable or on the device) for the EU market, or sell, rent, lease, or use them there
  - provide digital services for such products, or virtual assistants that interact with them, or use these services in the EU
  - hold data from such products or services, or receive them at a user's request or under other EU-based law
  - have terms on data in a contract with another firm
  - demand data from firms, as a public body in the EU, for an emergency or another public task, or hold such data as a company or other legal person
  - provide cloud services to customers in the EU, or buy them there
  - offer data or data services in a data space, or supply smart contracts for sharing data, or deploy them for others by trade
- Provide, rely on, or have to accept the EU Digital Identity Wallet, or provide trust services in the EU (eIDAS in scope: Section 3.6, item 4, which says who has to accept it)
- Participate in a trusted-trader programme (BASC, CTPAT, AEO, PIP)
- Develop, deploy, or procure AI systems (ISO/IEC 42001:2023 in scope; EU AI Act and other AI laws where they apply: Section 5.1 gives the conditions)
- Hold, use, issue, or service crypto-assets, or operate blockchain platforms (crypto-asset governance: Section 5.6; EU MiCA where it applies, that is, if you issue crypto-assets, offer them to the public, or seek their admission to trading in the EU, or provide crypto-asset services there)

### 1.5 Technology footprint

- Cloud-only / cloud-native
- Hybrid (cloud + on-premises)
- On-premises-dominant
- Operational technology / industrial control systems present
- AI/ML in production
- Multi-cloud
- Containerized / Kubernetes

---

## 2. Universal baseline (every adopter reads these)

These documents apply regardless of size, sector, or jurisdiction. Read in this order. The Day-1 floor in [`governance/template-quickstart.md`](template-quickstart.md) and the Tier 1 starter set in [`.claude/skills/corpus-management/docs/adopter-guide.md`](../.claude/skills/corpus-management/docs/adopter-guide.md) also hold documents that this list leaves out, such as the Acceptable Use Policy.

### 2.1 Orientation (read first)

1. [`README.md`](../README.md): repository overview, structure, adoption posture. Acronyms in this file are expanded at first occurrence, so glossary lookup is rarely needed while reading.
2. [`.claude/skills/corpus-management/docs/adopter-guide.md`](../.claude/skills/corpus-management/docs/adopter-guide.md): general adoption principles. Same first-occurrence expansion convention.
3. [`governance/register-glossary.md`](../governance/register-glossary.md): acronym reference. Open this if you encounter an unexplained acronym in any document; the orientation files above expand acronyms inline, so glossary lookup is reserved for the deeper-domain documents in §2.2 and beyond.
4. [`governance/register-coverage-gaps.md`](../governance/register-coverage-gaps.md): what the library does not yet cover.

### 2.2 Governance core

5. [`governance/charter-governance-library.md`](../governance/charter-governance-library.md): library authority model.
6. [`governance/register-role-authority.md`](../governance/register-role-authority.md): the roles the library uses; you will map these to people in your organization.
7. [`governance/framework-document-architecture-and-interrelationship.md`](../governance/framework-document-architecture-and-interrelationship.md): how documents relate.
8. [`governance/register-document-index-and-classification.md`](../governance/register-document-index-and-classification.md): comprehensive machine-readable register of every governed corpus document with its domain, type, title, repository path, owner role, review frequency, primary alignment families, and adoption disposition. For audience-keyed navigation, use [`governance/portal.md`](portal.md) (the canonical entry point); the document index is the deeper-dive register for readers who already know what they are looking for.

### 2.3 Risk and compliance foundation

9. [`risk/policy-enterprise-governance-and-risk-management.md`](../risk/policy-enterprise-governance-and-risk-management.md): enterprise risk policy.
10. [`risk/standard-enterprise-risk-management.md`](../risk/standard-enterprise-risk-management.md): risk methodology.
11. [`compliance/policy-compliance-and-audit-management.md`](../compliance/policy-compliance-and-audit-management.md): compliance management.
12. [`compliance/policy-legal-and-regulatory-compliance.md`](../compliance/policy-legal-and-regulatory-compliance.md): legal and regulatory tracking.

### 2.4 Security foundation

13. [`security/policy-information-security.md`](../security/policy-information-security.md): security policy.
14. [`security/standard-data-classification-and-handling.md`](../security/standard-data-classification-and-handling.md): data classification.
15. [`security/policy-identity-and-access-management.md`](../security/policy-identity-and-access-management.md): IAM foundation.
16. [`security/procedure-security-incident-response.md`](../security/procedure-security-incident-response.md): incident response. For a personal data breach, also read [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../privacy/procedure-data-protection-and-privacy-breach-response.md). If you process the data for another organization, you must tell that organization without undue delay (GDPR Article 33(2); section 6.3 of that procedure).

### 2.5 Privacy foundation (where personal data is processed)

17. [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md): privacy policy.
18. [`privacy/procedure-privacy-impact-and-cross-border-transfer.md`](../privacy/procedure-privacy-impact-and-cross-border-transfer.md): PIA procedure.
19. [`privacy/annex-privacy-jurisdiction-index.md`](../privacy/annex-privacy-jurisdiction-index.md): navigation into per-jurisdiction privacy annexes.

If the GDPR or the UK GDPR applies to you, also read:

- [`privacy/template-record-of-processing-activities.md`](../privacy/template-record-of-processing-activities.md): the record of processing activities, for controllers and for processors (Article 30).
- [`privacy/template-privacy-notice.md`](../privacy/template-privacy-notice.md): what a controller tells people about the use of their data (Articles 13 and 14).
- [`privacy/charter-privacy-management-programme.md`](../privacy/charter-privacy-management-programme.md): the representative in the EU or the UK that an organization established elsewhere may need (Article 27), and the data protection officer (Article 37 sets when you must designate one).

### 2.6 Resilience foundation

20. [`resilience/standard-business-continuity-and-disaster-recovery.md`](../resilience/standard-business-continuity-and-disaster-recovery.md): BC/DR standard.
21. [`resilience/plan-business-continuity-and-crisis-management.md`](../resilience/plan-business-continuity-and-crisis-management.md): BC/CM plan template.

### 2.7 Supplier and third-party foundation

22. [`supply-chain/framework-supplier-and-cloud-governance.md`](../supply-chain/framework-supplier-and-cloud-governance.md): supplier governance.
23. [`supply-chain/procedure-supplier-due-diligence.md`](../supply-chain/procedure-supplier-due-diligence.md): due diligence procedure.

---

## 3. Sector-conditional content

Read the sub-section matching your sector. Skip the others, except the entry for a law or programme in Section 1.4 that applies to you: trusted-trader programmes (3.1), DORA and SOX (3.2), HIPAA (3.3), FedRAMP and eIDAS (3.6).

### 3.1 If logistics

Read the sector-overview annex first, then the programme overlays for programmes your organization participates in.

1. [`compliance/logistics/README.md`](../compliance/logistics/README.md): sector + programme index.
2. [`compliance/logistics/annex-logistics-sector-requirements.md`](../compliance/logistics/annex-logistics-sector-requirements.md): sector overview.
3. Then the trusted-trader programmes you participate in:
   - **CTPAT (US)**: [`compliance/logistics/register-ctpat-united-states-it-controls.md`](../compliance/logistics/register-ctpat-united-states-it-controls.md) and [`compliance/logistics/register-ctpat-united-states-msc-controls.md`](../compliance/logistics/register-ctpat-united-states-msc-controls.md)
   - **AEO-UK**: [`compliance/logistics/annex-aeo-united-kingdom-cybersecurity.md`](../compliance/logistics/annex-aeo-united-kingdom-cybersecurity.md) and [`compliance/logistics/procedure-aeo-united-kingdom-self-assessment.md`](../compliance/logistics/procedure-aeo-united-kingdom-self-assessment.md)
   - **PIP (Canada)**: [`compliance/logistics/register-pip-canada-controls.md`](../compliance/logistics/register-pip-canada-controls.md)
   - **BASC (multi-country)**: [`compliance/logistics/annex-basc-programme-overview.md`](../compliance/logistics/annex-basc-programme-overview.md), [`compliance/logistics/policy-basc-information-security.md`](../compliance/logistics/policy-basc-information-security.md), [`compliance/logistics/register-basc-it-responsibilities.md`](../compliance/logistics/register-basc-it-responsibilities.md), [`compliance/logistics/register-basc-it-compliance-kpis.md`](../compliance/logistics/register-basc-it-compliance-kpis.md)
4. [`compliance/logistics/template-trade-compliance-gap-assessment.md`](../compliance/logistics/template-trade-compliance-gap-assessment.md): gap-assessment template across programmes.

### 3.2 If financial services

1. [`compliance/financial-services/README.md`](../compliance/financial-services/README.md): sector index.
2. [`compliance/financial-services/annex-financial-services-sector-requirements.md`](../compliance/financial-services/annex-financial-services-sector-requirements.md): sector overview.
3. If a financial entity in the EU, or a provider of ICT services (Section 1.4) to one: [`compliance/financial-services/annex-dora-implementation.md`](../compliance/financial-services/annex-dora-implementation.md): DORA implementation.
4. If you selected SOX in Section 1.4: [`compliance/financial-services/annex-sox-itgc.md`](../compliance/financial-services/annex-sox-itgc.md): IT general controls for SOX and equivalent regimes.

### 3.3 If healthcare

1. [`compliance/healthcare/README.md`](../compliance/healthcare/README.md): sector index.
2. [`compliance/healthcare/annex-healthcare-sector-requirements.md`](../compliance/healthcare/annex-healthcare-sector-requirements.md): sector overview.
3. If subject to US HIPAA: [`compliance/healthcare/annex-healthcare-united-states.md`](../compliance/healthcare/annex-healthcare-united-states.md): US HIPAA operational overlay.

### 3.4 If energy and utilities

1. [`compliance/energy-and-utilities/README.md`](../compliance/energy-and-utilities/README.md): sector index.
2. [`compliance/energy-and-utilities/annex-energy-and-utilities-sector-requirements.md`](../compliance/energy-and-utilities/annex-energy-and-utilities-sector-requirements.md): sector overview.

### 3.5 If telecommunications

1. [`compliance/telecommunications/README.md`](../compliance/telecommunications/README.md): sector index.
2. [`compliance/telecommunications/annex-telecommunications-sector-requirements.md`](../compliance/telecommunications/annex-telecommunications-sector-requirements.md): sector overview.

### 3.6 If public sector or providing services to public sector

1. [`compliance/public-sector/README.md`](../compliance/public-sector/README.md): sector index.
2. [`compliance/public-sector/annex-public-sector-requirements.md`](../compliance/public-sector/annex-public-sector-requirements.md): sector overview.
3. If providing cloud services to US federal agencies: [`compliance/public-sector/annex-fedramp-requirements.md`](../compliance/public-sector/annex-fedramp-requirements.md): FedRAMP.
4. If providing, relying on, or having to accept the EU Digital Identity Wallet, or providing trust services in the EU: [`compliance/public-sector/annex-eidas-requirements.md`](../compliance/public-sector/annex-eidas-requirements.md): eIDAS. Under Article 5f of Regulation (EU) No 910/2014, three groups have to accept the wallet:
   - Public sector bodies whose online services require electronic identification.
   - Very large online platforms that require user authentication, only if the user asks for it, and only for the minimum data that the service needs.
   - Private services, other than micro and small enterprises, that a law or a contract obliges to use strong user authentication, only if the user asks for it. Their time limit is 36 months from the entry into force of the implementing acts that Article 5f(2) names. The first of these acts were published on 4 December 2024 and entered into force on the twentieth day after that, so plan for 24 December 2027 and have Legal Counsel confirm the date.
5. If you are a public body in Canada, or a contractor that handles records, personal information, or services for one: [`compliance/public-sector/annex-canada-public-sector-requirements.md`](../compliance/public-sector/annex-canada-public-sector-requirements.md): Canadian public-sector requirements.

### 3.7 If "Other / general technology": no sector overlay

Skip Section 3, except an entry for a law or programme in Section 1.4 that applies to you. Read the universal baseline (Section 2), the jurisdiction-conditional content (Section 4), and the capability-conditional content (Section 5). Section 4.2 names laws that can apply whatever your sector. Two of them are EU acts that can bind technology firms, also those established outside the EU: the Cyber Resilience Act ([`compliance/annex-eu-cyber-resilience-act.md`](../compliance/annex-eu-cyber-resilience-act.md)) and the Data Act ([`compliance/annex-eu-data-act.md`](../compliance/annex-eu-data-act.md)). Section 1.4 lists the roles under both.

---

## 4. Jurisdiction-conditional content

Layer the privacy jurisdiction annexes for every jurisdiction in which you operate, in which you process personal data, or in which your data subjects are. Some laws in Section 5.1 also reach decisions made without AI: check the conditions of its items 12, 16 to 18, 20, and 21 even if you use no AI.

### 4.1 Privacy jurisdictions (per Section 1.3)

Each is found in [`privacy/jurisdictions/`](../privacy/jurisdictions/). The directory carries jurisdiction annexes for every region the library covers (currently 30 jurisdictions, including the Anglosphere examples listed below and additional non-Anglosphere jurisdictions across Asia-Pacific, Latin America, Middle East, Africa, and Europe). For the complete list, see the [jurisdiction index](../privacy/annex-privacy-jurisdiction-index.md).

Common selections, the EU and Anglosphere examples (representative, not exhaustive):

- EU (an establishment there, or data of people there; with the further documents in Section 2.5): [`privacy/jurisdictions/annex-privacy-european-union.md`](../privacy/jurisdictions/annex-privacy-european-union.md)
- UK (an establishment there, or data of people there; with the further documents in Section 2.5): [`privacy/jurisdictions/annex-privacy-united-kingdom.md`](../privacy/jurisdictions/annex-privacy-united-kingdom.md)
- United States (federal and state laws, among them the CCPA): [`privacy/jurisdictions/annex-privacy-united-states.md`](../privacy/jurisdictions/annex-privacy-united-states.md)
- Canada: [`privacy/jurisdictions/annex-privacy-canada.md`](../privacy/jurisdictions/annex-privacy-canada.md)

For other jurisdictions (Australia, Singapore, India, Brazil, Japan, South Korea, China, and others), consult the [jurisdiction index](../privacy/annex-privacy-jurisdiction-index.md) above for the full list of available annexes.

### 4.2 Cross-sector horizontal regulations

Check each entry, whatever your sector, and read what is in scope:

- EU NIS 2 (essential or important entities, and providers of domain name registration services; see Section 1.4): [`compliance/annex-nis-2-implementation.md`](../compliance/annex-nis-2-implementation.md), also for the dates and the time limits for reports
- EU Cyber Resilience Act (Regulation (EU) 2024/2847): [`compliance/annex-eu-cyber-resilience-act.md`](../compliance/annex-eu-cyber-resilience-act.md)
  - **Who is bound:** whatever your sector and wherever you are established, you are bound if you make, import, rebrand, substantially modify, or commercially supply (by sale or otherwise, paid or free) a product with digital elements for the EU market, or are a steward of open-source software. With some exceptions, such a product is software or hardware whose intended or reasonably foreseeable use includes a direct or indirect, logical or physical data connection to a device or network.
  - **First time limit:** manufacturers send an early warning without undue delay and within 24 hours of becoming aware of an actively exploited vulnerability in the product, or of a severe incident that affects its security (Article 14). The page gives the later reports, to whom they go, and what users must be told.
  - **Dates:** the duty of manufacturers to report applies since 11 September 2026, also for products already on the market (Articles 69(3) and 71(2)). Chapter IV, on the bodies that assess conformity, applies since 11 June 2026, and the rest from 11 December 2027 (Article 71). The page says from when stewards and those who rebrand or substantially modify should report.
- EU Data Act (Regulation (EU) 2023/2854): [`compliance/annex-eu-data-act.md`](../compliance/annex-eu-data-act.md), and for requests for data [`compliance/procedure-eu-data-act-requests.md`](../compliance/procedure-eu-data-act-requests.md)
  - **Who is bound:** whatever your sector, you are bound if you have one of the roles in Section 1.4. Among them are makers of connected products, providers of related services, data holders, cloud providers with customers in the EU, firms with terms on data in contracts with other firms, public bodies that ask for data and those they ask, and data space participants.
  - **First time limit:** a cloud contract lets the customer start to leave with at most two months' notice. As a rule, the switch then takes at most 30 calendar days (Article 25). The page gives the exceptions and the other time limits.
  - **Dates:** the act applies since 12 September 2025. The duty to design products so that the user can access the data covers connected products, and services related to them, placed on the market after 12 September 2026 (Articles 3(1) and 50). The rules on unfair terms reach some older contracts from 12 September 2027 (Article 50). From 12 January 2027, cloud providers charge nothing for the switch (Article 29).
- EU Whistleblower Directive (Directive (EU) 2019/1937): private employers in the EU with 50 or more workers, public sector entities, and some entities of any size, for example in financial services, need an internal reporting channel (Articles 8 and 9). National law sets the details and any exemptions. The Member States had to have these laws in place by 17 December 2021, and for the channels of private employers with 50 to 249 workers by 17 December 2023 (Article 26). For the time limits for answers to the reporter, see section 4 of [`governance/procedure-whistleblower-and-incident-reporting.md`](procedure-whistleblower-and-incident-reporting.md).
- Technology that makes or influences decisions about people, whether or not you call it AI: check the conditions of the items of Section 5.1 that the start of Section 4 names.

The library has no page of its own on the next two acts. If one is in scope, read the act itself:

- EU Digital Services Act (Regulation (EU) 2022/2065): providers of hosting, online platforms, and other intermediary services to people or organizations in the EU, wherever the provider is established. The act applies since 17 February 2024, and to some very large platforms and search engines since an earlier date (Articles 92 and 93). Start with points of contact (Articles 11 and 12), the legal representative of a provider without an EU establishment (Article 13), terms and conditions (Article 14), and, for hosting, notices of illegal content and reports of suspected crimes (Articles 16 and 18). A report on content moderation is due at least once a year, except from micro and small enterprises that are no very large online platform (Article 15).
- EU Critical Entities Resilience Directive (Directive (EU) 2022/2557): entities that a Member State has identified and notified as critical. The Member States had to apply their national laws from 18 October 2024 (Article 26), and had to identify the critical entities by 17 July 2026 (Article 6(1)). The Member State notifies the entity within one month and tells it which duties it has and from when they apply (Article 6(3)). Counted from that notification, the risk assessment is due within nine months, then again whenever necessary and at least every four years (Article 12), and the other duties of Chapter III, among them resilience measures (Article 13) and the notification of incidents (Article 15), apply from ten months. From then on, the entity notifies an incident without undue delay, as a rule within 24 hours of becoming aware, and sends a detailed report, where relevant, within one month after that (Article 15). Critical entities in banking, financial market infrastructure, and digital infrastructure (points 3, 4, and 8 of the Annex) have no duties under Chapters III and IV, which include these three, unless national measures provide otherwise (Articles 6(3) and 8).

### 4.3 Trusted-trader jurisdictions

See Section 3.1 above (these live under `compliance/logistics/`).

---

## 5. Capability-conditional content

### 5.1 If you develop, deploy, or procure AI

Read in this order:

1. [`ai/charter-ai-governance-council.md`](../ai/charter-ai-governance-council.md): AI governance authority.
2. [`ai/framework-ai-governance-and-risk.md`](../ai/framework-ai-governance-and-risk.md): AI governance framework.
3. [`ai/policy-ai-compliance.md`](../ai/policy-ai-compliance.md): AI compliance policy.
4. [`ai/standard-ai-security-and-risk.md`](../ai/standard-ai-security-and-risk.md): AI security and risk standard.
5. [`ai/procedure-ai-system-impact-assessment.md`](../ai/procedure-ai-system-impact-assessment.md): impact assessment procedure.
6. [`ai/register-ai-risk.md`](../ai/register-ai-risk.md): AI risk register template.
7. [`ai/template-ai-system-register.md`](../ai/template-ai-system-register.md): AI system register template, a view of the AI System Inventory.

If your systems use LLMs, other AI inference, or AI coding tools (item 8), if people or systems access AI (item 9), or if you use MCP servers (item 10):

8. [`ai/standard-ai-and-agentic-development-security.md`](../ai/standard-ai-and-agentic-development-security.md)
9. [`ai/standard-ai-access-and-agent-permissions.md`](../ai/standard-ai-access-and-agent-permissions.md)
10. [`ai/register-mcp-server.md`](../ai/register-mcp-server.md)

If you place AI systems or general-purpose AI models on the EU market, put AI systems into service, import, or distribute them there, place an AI system on the market or put it into service there together with your product and under your own name or trademark, represent a provider from outside the EU, are established or located in the EU and use AI systems, or your AI system's output is used in the EU:

11. [`ai/jurisdictions/annex-ai-european-union.md`](../ai/jurisdictions/annex-ai-european-union.md): EU AI Act (Regulation (EU) 2024/1689, as amended by Regulation (EU) 2026/1744) per-regime consolidated view (operator roles, risk tiers, obligation chains, timeline, penalties).

If you develop, supply, or deploy AI or other automated decision-making technology that makes, or materially influences, consequential decisions affecting Colorado residents or other people's opportunities in Colorado, are a HIPAA covered entity that does business there or its business associate (on the conditions of section 6-1-1708(3), most of SB 26-189 does not apply to the covered entity, nor to its business associates for services rendered to it, but decisions on employment and, for the covered entity, some notices to patients stay covered), offer a conversational AI service to consumers there, or develop one and make it available to the public there, even if you only sell or license it to others (HB 26-1263), or run an AI system whose advertising, interface, or output could suggest that it offers psychotherapy (HB 26-1195):

12. [`ai/jurisdictions/annex-ai-us-colorado.md`](../ai/jurisdictions/annex-ai-us-colorado.md): Colorado AI statute (SB 24-205, re-enacted by SB 26-189) two-regime per-regime view (developer and deployer duties, consumer rights, meaningful human review, enforcement, transition timeline). For chatbots and AI companions in other states, among them New York, see item 25 and [`ai/policy-ai-compliance.md`](../ai/policy-ai-compliance.md), Section 7.5.

If you are a US federal agency, or you sell AI systems or services (including large language models) to one, or develop or use AI on its behalf, or as its contractor use AI that handles federal information containing personally identifiable information:

13. [`ai/jurisdictions/annex-ai-us-federal.md`](../ai/jurisdictions/annex-ai-us-federal.md): US federal executive-branch AI policy (OMB M-25-21 agency use of AI, M-25-22 acquisition contract terms, M-26-04 Unbiased AI Principles for procured LLMs) and Executive Order 14365 on state AI laws.

If you develop, deploy, or use AI in the United Kingdom:

14. [`ai/jurisdictions/annex-ai-united-kingdom.md`](../ai/jurisdictions/annex-ai-united-kingdom.md): UK pro-innovation AI regulation framework (CP 815 white paper and CP 1019 government response): five non-statutory cross-sectoral principles that existing sector regulators apply within their remits.

If you promote, advertise, or conduct business in Texas, produce a product or service used by Texas residents, or develop or deploy an AI system in Texas:

15. [`ai/jurisdictions/annex-ai-us-texas.md`](../ai/jurisdictions/annex-ai-us-texas.md): Texas Responsible Artificial Intelligence Governance Act (TRAIGA, HB 149, effective 1 January 2026), Texas's comprehensive state AI statute.

If you use AI, or zip codes as a proxy for protected classes, in employment decisions about jobs or employees in Illinois (such as recruitment, hiring, promotion, discharge, or discipline); whether job applicants are covered is unresolved (see the annex):

16. [`ai/jurisdictions/annex-ai-us-illinois.md`](../ai/jurisdictions/annex-ai-us-illinois.md): Illinois HB 3773 (Public Act 103-0804, effective 1 January 2026), which amends the Illinois Human Rights Act to make discriminatory employer use of AI, the use of zip codes as a proxy for protected classes, and failure to notify employees of AI use civil-rights violations.

If you are an employer or employment agency using an automated employment decision tool to screen candidates or employees for hiring or promotion to a position in New York City:

17. [`ai/jurisdictions/annex-ai-us-new-york-city.md`](../ai/jurisdictions/annex-ai-us-new-york-city.md): New York City Local Law 144 of 2021 on automated employment decision tools (bias audit, published audit summary, candidate notice).

If your business uses automated decisionmaking technology to make significant decisions about California consumers, or processes their personal information in another way that needs a risk assessment (section 7150(b) of the CCPA regulations), if you supply such technology or process such information for such a business, or if you are an employer with five or more people, a public body, an employment agency, a labour organization, or an apprenticeship program that uses automated decisions about jobs in California:

18. [`ai/jurisdictions/annex-ai-us-california.md`](../ai/jurisdictions/annex-ai-us-california.md): California CCPA Automated Decisionmaking Technology (ADMT) regulations: binding regulations effective 1 January 2026, with ADMT compliance required no later than 1 January 2027. The risk assessment is already due before new processing starts, and the State's separate rules on automated decisions in employment apply since 1 October 2025.

If you develop, provide, or use AI in South Korea, or what you do abroad with AI affects the Korean market or users in Korea:

19. [`ai/jurisdictions/annex-ai-south-korea.md`](../ai/jurisdictions/annex-ai-south-korea.md): South Korea's AI Basic Act (Law No. 20676, last amended by Law No. 21311, most of it in force since 22 January 2026 and all of it since 21 July 2026), a comprehensive national AI statute.

If you develop, deploy, or use AI in Canada, or as an employer use it anywhere to screen, assess, or select applicants for a job to be performed in Ontario, or if, with or without AI, you are a federal institution that uses an automated decision system or a federally regulated financial institution that uses models:

20. [`ai/jurisdictions/annex-ai-canada.md`](../ai/jurisdictions/annex-ai-canada.md): Canada's AI governance patchwork: no in-force comprehensive AI statute (the proposed Artificial Intelligence and Data Act lapsed), but the Treasury Board Directive on Automated Decision-Making binds federal institutions subject to the Policy on Service and Digital and agents of Parliament (Directive sections 8.1 and 8.3), Ontario's EDSTA AI provisions apply to the Ontario public sector as the regulations prescribe (in force since 29 January 2025), and OSFI Guideline E-23 applies to federally regulated financial institutions (effective 1 May 2027). Also, with some exceptions, such as employment within the legislative jurisdiction of the Parliament of Canada, an employer with 25 or more employees must disclose in a public posting for a job to be performed in Ontario that it uses AI to screen, assess, or select applicants (Employment Standards Act, 2000, sections 3 and 8.4; O. Reg. 476/24; in force since 1 January 2026). See also [`ai/policy-ai-compliance.md`](../ai/policy-ai-compliance.md), Section 7.2, on this duty.

If you are established, operate, or do business in Australia, and you develop or deploy AI or use computer programs to make, or help to make, decisions about people:

21. [`ai/jurisdictions/annex-ai-australia.md`](../ai/jurisdictions/annex-ai-australia.md): Australia's voluntary and principles-based approach built on existing law (no comprehensive AI statute), plus the one binding AI-adjacent obligation that the annex carries: the Privacy Act automated-decision transparency obligation, in force since 10 December 2026, which covers computer programs whether or not they use AI.

If you adopt generative or agentic AI and want Singapore's voluntary governance frameworks (in Singapore or as a benchmark elsewhere):

22. [`ai/jurisdictions/annex-ai-singapore.md`](../ai/jurisdictions/annex-ai-singapore.md): Singapore Model AI Governance Framework for Generative AI (voluntary).
23. [`ai/jurisdictions/annex-ai-singapore-agentic-ai.md`](../ai/jurisdictions/annex-ai-singapore-agentic-ai.md): Singapore IMDA Model AI Governance Framework for Agentic AI (voluntary).

If you develop, deploy, or use AI in Malaysia:

24. [`ai/jurisdictions/annex-ai-malaysia.md`](../ai/jurisdictions/annex-ai-malaysia.md): Malaysia National Guidelines on AI Governance and Ethics (MOSTI, 2024), a voluntary framework of seven AI principles.

If at least one of these points is true for you:

- You offer people in California, New York, Washington, or Oregon a chatbot or an AI companion.
- You serve customers in California, and your business has more than $500 million gross revenue a year in the nation.
- You make or sell toys with an AI companion in California or New York.
- You offer the public in California or New York generative AI that you built or substantially changed.
- You train a very large AI model (more than 10^26 operations).
- You made a public AI system that generates content: for people in California with any number of users, and for people in Utah with more than 1,000,000 a month.
- You hold a licence of such a system for use in California.
- You run a very large online platform for people in California or Utah.
- You run a website from which people in California can download AI models.
- You produce cameras, phones, or other capture devices for sale in California or Utah.
- You advertise to people in California with a performer made by AI, or you publish such advertisements.
- You offer or use AI in health care in California, with advice, a health chatbot, or support for clinical decisions.
- You offer audits of AI systems under Californian law.
- You develop, change, or use AI that could cause harm for which somebody can sue you in California.

25. [`ai/jurisdictions/annex-ai-us-chatbots-and-large-models.md`](../ai/jurisdictions/annex-ai-us-chatbots-and-large-models.md): joint annex on the US state acts on chatbots, AI companions, and very large AI models (California SB 243, SB 1119, SB 867, AB 1609, SB 53, AB 2013, the California AI Transparency Act with AB 853, SB 1000, and AB 2713, AB 1405, SB 1050, AB 489, AB 1979, SB 503, and AB 316; New York General Business Law articles 44-C, 47, 48, and `48*2` and the RAISE Act; Washington HB 2225; Oregon SB 1546; Utah Code chapter 13-72c). It starts with a table of what you offer, which act applies, and from when.

### 5.2 If you operate cloud workloads, use cloud services, or run a network

Items 1 and 3 also apply if you only use cloud services such as SaaS. Item 2 applies to every network, on-premises networks included.

1. [`operations/standard-cloud-security-configuration-baseline.md`](../operations/standard-cloud-security-configuration-baseline.md): cloud baseline.
2. [`operations/standard-network-security-and-segmentation.md`](../operations/standard-network-security-and-segmentation.md): network segmentation.
3. [`supply-chain/standard-cloud-exit-and-data-portability.md`](../supply-chain/standard-cloud-exit-and-data-portability.md): cloud exit.

### 5.3 If you develop software in-house or have it developed

Item 1 also applies to outsourced development, and to scripts and infrastructure-as-code that you maintain or integrate.

1. [`dev-security/policy-secure-development-and-engineering.md`](../dev-security/policy-secure-development-and-engineering.md): secure development policy.
2. [`dev-security/standard-developer-security-requirements.md`](../dev-security/standard-developer-security-requirements.md): developer requirements.
3. [`dev-security/standard-devops-security-requirements.md`](../dev-security/standard-devops-security-requirements.md): DevOps requirements.
4. [`dev-security/standard-software-composition-analysis.md`](../dev-security/standard-software-composition-analysis.md): SCA / SBOM.
5. If using AI coding assistants: [`dev-security/guideline-ai-coding-assistant-security.md`](../dev-security/guideline-ai-coding-assistant-security.md).

### 5.4 If you operate identity infrastructure or have user accounts

These documents also apply if you do not run the infrastructure yourself: they cover all user accounts (item 1), all accounts with elevated privileges (item 2), and everyone who is given access (item 3).

1. [`security/standard-authentication-and-password-management.md`](../security/standard-authentication-and-password-management.md)
2. [`security/standard-privileged-access-management.md`](../security/standard-privileged-access-management.md)
3. [`security/procedure-onboarding-and-offboarding.md`](../security/procedure-onboarding-and-offboarding.md)

### 5.5 If you operate operational technology / ICS

Start with the [`operations/ot/`](../operations/ot/) suite (OT security overview, OT/ICS security standard, OT change management, OT incident response, the OT asset-inventory register, and the BMS overlay), plus the universal baseline and the energy-and-utilities annex (Section 3.4). Deeper IEC 62443 alignment is a backlog candidate (not currently scheduled in TODO); see [`governance/register-coverage-gaps.md`](../governance/register-coverage-gaps.md) section 3.


### 5.6 If you hold, use, issue, or service crypto-assets, or operate blockchain platforms

Start with the [`crypto/`](../crypto/) suite: [`crypto/framework-crypto-asset-governance.md`](../crypto/framework-crypto-asset-governance.md) (the domain anchor: crypto-asset classification, the platform and technology model, and governance requirements), then [`crypto/standard-digital-asset-custody.md`](../crypto/standard-digital-asset-custody.md) if you hold crypto-assets, or the means of access to them, on behalf of clients or other third parties. If the EU MiCA applies to you (Section 1.4 gives the conditions), layer [`compliance/financial-services/annex-mica-implementation.md`](../compliance/financial-services/annex-mica-implementation.md) and, if you are a crypto-asset service provider authorized under MiCA or an issuer of asset-referenced tokens, [`compliance/financial-services/annex-dora-implementation.md`](../compliance/financial-services/annex-dora-implementation.md).

---

## 6. Phased adoption suggestions

These are illustrative rather than prescriptive. Adapt to your context.

### 6.1 30-day starter set (any adopter)

1. Universal baseline orientation (2.1) and governance core (2.2): read.
2. Universal baseline risk and compliance foundation (2.3): read.
3. Identify your sector and read the sector index README (3.x).
4. Identify every jurisdiction whose law applies to you. Read the privacy annex of each (Sections 1.4 and 4.1), and Section 4.2 if one of its laws applies to you.
5. Map the library's roles ([`register-role-authority.md`](../governance/register-role-authority.md)) to people in your organization.
6. Decide which library documents you will adopt as-is, adapt, or omit.

Deliverable: a one-page adoption plan listing the library documents you will operate.

### 6.2 90-day implementation (mid-market)

1. Adopt the universal baseline policies and standards (2.3, 2.4, 2.5).
2. Implement sector-conditional content (Section 3).
3. Implement the privacy jurisdiction content for every jurisdiction whose law applies to you (Sections 1.4 and 4.1), and Section 4.2 if one of its laws applies to you.
4. Stand up the incident-response procedure (Section 2.4 item 16) and run a tabletop.
5. Stand up the supplier due-diligence procedure (Section 2.7 item 23).
6. Run an initial maturity self-assessment using the [self-assessment template](template-maturity-self-assessment.md).

Deliverable: an operating GRC programme covering the baseline.

### 6.3 180-day expansion (large enterprise / multi-national)

1. Add capability-conditional content (Section 5) for AI, cloud, software development, identity, OT, crypto-assets as applicable.
2. Add jurisdiction-conditional content for every jurisdiction whose law applies to you (Sections 1.4 and 4), for example because you operate there, your data subjects are there, or you make or supply products or services for its market.
3. Implement the resilience programme (Section 2.6) end-to-end including testing.
4. Establish the metrics, KPIs, and assurance cycles documented in [`governance/framework-metrics-monitoring-and-performance-reporting.md`](../governance/framework-metrics-monitoring-and-performance-reporting.md) and [`governance/framework-continuous-assurance-and-improvement.md`](../governance/framework-continuous-assurance-and-improvement.md).

Deliverable: a substantive enterprise GRC implementation covering size, sector, jurisdictional, and capability dimensions.

---

## 7. Frequently asked navigation questions

**"I'm a 50-person fintech in the EU. What do I read first?"**

Universal baseline (Section 2, with the GDPR documents in 2.5), then `compliance/financial-services/` (3.2), then [`compliance/financial-services/annex-dora-implementation.md`](../compliance/financial-services/annex-dora-implementation.md), then [`privacy/jurisdictions/annex-privacy-european-union.md`](../privacy/jurisdictions/annex-privacy-european-union.md), then Section 4.2 for each law in scope, such as NIS 2 ([`compliance/annex-nis-2-implementation.md`](../compliance/annex-nis-2-implementation.md); a financial entity in scope of DORA follows DORA instead of the equivalent NIS 2 rules). About 31 documents, and one more for each law in scope that has a page in Section 4.2 (such as NIS 2 or the Data Act), for this sector-conditional EU-fintech path; this is larger than the universal Day-1 floor (six artefacts in [`governance/template-quickstart.md`](template-quickstart.md)) and the 17-document Tier 1 starter set in [`.claude/skills/corpus-management/docs/adopter-guide.md`](../.claude/skills/corpus-management/docs/adopter-guide.md), which it builds on rather than replaces.

**"I'm a 200-person third-party logistics provider (3PL) operating in the US, Canada, and Mexico. What do I read first?"**

Universal baseline (Section 2), then `compliance/logistics/` (3.1), then the CTPAT and PIP overlays (3.1 sub-bullets), then [`privacy/jurisdictions/annex-privacy-united-states.md`](../privacy/jurisdictions/annex-privacy-united-states.md), [`annex-privacy-canada.md`](../privacy/jurisdictions/annex-privacy-canada.md), and [`annex-privacy-mexico.md`](../privacy/jurisdictions/annex-privacy-mexico.md), then Section 4.2 for each law in scope. Mexico's NEEC/OEA programme has no overlay yet (TODO backlog: logistics country / programme expansion); use the BASC programme overview as a structural reference until added.

**"I'm a 5-person early-stage SaaS in the UK with no specific sector. What do I read first?"**

Universal baseline orientation (2.1), governance core (2.2, but treat as aspirational; many roles will collapse to the founder), risk policy (2.3 item 9), security policy (2.4 item 13), incident response (2.4 item 16), UK privacy annex (4.1) with the documents that Section 2.5 names for the UK GDPR, then Section 4.2 for each law in scope. If you have customers in the EU, also read the EU privacy annex ([`privacy/jurisdictions/annex-privacy-european-union.md`](../privacy/jurisdictions/annex-privacy-european-union.md)) and the documents that Section 2.5 names for the EU GDPR, and look at the EU laws in Section 4.2 first. If you also have customers in another country, add its privacy annex. Aim for a minimum-viable governance posture rather than full adoption; see [`governance/guideline-minimum-viable-governance-structure.md`](../governance/guideline-minimum-viable-governance-structure.md) for how to consolidate roles.

**"I'm a multinational healthcare system. Where do I start?"**

Universal baseline (Section 2). Then `compliance/healthcare/` (3.3). Then the privacy annex of every jurisdiction whose privacy law applies to you (4.1). Then Section 4.2 for each law in scope, such as NIS 2, and for technology that makes or influences decisions about people. Then capability-conditional sections for AI (5.1) if you use it for any purpose, such as clinical care or recruitment, cloud (5.2), identity (5.4). US HIPAA has a dedicated operational overlay in the healthcare sector (`compliance/healthcare/annex-healthcare-united-states.md`, see 3.3).

**"I'm building AI products. Where do I start?"**

Universal baseline (Section 2), then capability-conditional AI section (5.1). Sector and jurisdiction overlays as applicable. Thirteen jurisdictions have a dedicated annex in `ai/jurisdictions/` (see 5.1): Australia, Canada, the European Union, Malaysia, Singapore, South Korea, the United Kingdom, US California (CCPA ADMT), US Colorado, US federal (OMB memoranda, for federal agencies, their AI vendors, and some contractors that use AI), US Illinois, US New York City, and US Texas. A joint annex covers the acts of several US states on chatbots, AI companions, and very large AI models (item 25).

---

## 8. When this guide does not have your answer

- Check [`governance/register-coverage-gaps.md`](../governance/register-coverage-gaps.md) for whether your situation is recorded as Planned, Deferred, or Out of scope.
- Check [`.working/TODO.md`](../.working/TODO.md) for what's queued for future work.
- Check [`governance/register-document-index-and-classification.md`](../governance/register-document-index-and-classification.md) for the full document inventory.
- Open an issue or PR proposing the addition.

---

**End of guide.**
