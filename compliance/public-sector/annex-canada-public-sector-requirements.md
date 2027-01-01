# Canada Public Sector GRC Requirements Annex

**Document Title:** Canada Public Sector GRC Requirements Annex\
**Document Type:** Annex\
**Version:** 0.0.32\
**Date:** 2027-01-01\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/public-sector/README.md`](README.md), [`compliance/public-sector/annex-public-sector-requirements.md`](annex-public-sector-requirements.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../policy-legal-and-regulatory-compliance.md), [`compliance/register-global-regulatory-applicability.md`](../register-global-regulatory-applicability.md), [`governance/register-canonical-citations.md`](../../governance/register-canonical-citations.md), [`security/README.md`](../../security/README.md), [`operations/README.md`](../../operations/README.md), [`privacy/jurisdictions/annex-privacy-canada.md`](../../privacy/jurisdictions/annex-privacy-canada.md), [`ai/jurisdictions/annex-ai-canada.md`](../../ai/jurisdictions/annex-ai-canada.md)\
**Classification:** Public\
**Category:** Compliance: Sector-Specific\
**Review Frequency:** Annual and upon material Canadian public-sector law, policy, directive, or guidance change\
**Repository Path:** [`compliance/public-sector/annex-canada-public-sector-requirements.md`](annex-canada-public-sector-requirements.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex is the Canada-specific public-sector carrier for the GRC library. It supplements the jurisdiction-neutral [`compliance/public-sector/annex-public-sector-requirements.md`](annex-public-sector-requirements.md) by organizing Canadian federal, provincial, territorial, municipal or local, contractor, health-information, financial-sector, and private-sector applicability boundaries.

The annex is scoped to the federal public-sector authority layer and the public-sector access, privacy, and health-information layers of all ten provinces and all three territories. Clause-level content is added cluster by cluster: the federal public-sector privacy and access-to-information baselines in domain cluster 4 and the British Columbia Freedom of Information and Protection of Privacy Act baseline in domain cluster 5 carry quoted clause text, domain cluster 5 also carries a paraphrased section on the duties of Ontario's municipal institutions since 1 January 2027, domain cluster 3 carries a paraphrased federal security and cyber source baseline, and domain cluster 1 carries a paraphrased baseline of the Treasury Board Directive on Automated Decision-Making; the other clusters remain largely foundations, and until the forthcoming Canadian authority coverage register exists, no jurisdiction is recorded as covered. It distinguishes laws from binding policies and directives, regulatory guidance, strategies, voluntary frameworks, consultation drafts, and historical or superseded sources.

This foundation establishes the applicability model and durable section structure. Source-specific duties, dates, thresholds, control mappings, and jurisdictional conclusions are added only from current, held, publisher-canonical sources. Until the forthcoming Canadian authority coverage register (the companion evidence register to this annex) exists, each such source is recorded in the Canonical Citations Register, as the federal privacy baseline's sources are.

---

## Applicability triggers

This annex is relevant where the entity is:

1. A federal government institution.
2. A provincial or territorial ministry, agency, board, commission, Crown entity, or other public body.
3. A municipal or local public body within the scope of a jurisdiction-specific statute.
4. A health-information custodian, trustee, public health body, health authority, or service provider within the scope of an applicable health-information law.
5. A contractor handling government records, personal information, health information, or public-facing service delivery.
6. A federally regulated financial institution subject to an applicable Office of the Superintendent of Financial Institutions guideline.
7. A private-sector organization whose Canadian activities fall under federal or provincial private-sector privacy law.
8. An entity occupying more than one of these roles for different activities, records, systems, or legal relationships.

---

## Applicability decision tree

1. **Is the entity a federal government institution?**
   - If yes, use the federal public-sector lane in this annex.
   - Assess the applicable federal statutes separately from Treasury Board policies, directives, standards, notices, tools, and guidance.
   - Do not substitute PIPEDA for the federal public-sector Privacy Act.

2. **Is the entity a provincial or territorial public body?**
   - If yes, use the row and source set for that province or territory.
   - Do not infer that a federal Treasury Board instrument governs the entity.
   - Confirm the statute's definitions, exclusions, responsible authority, and current consolidation before recording a requirement.

3. **Is the entity a municipality, local authority, school board, police service, library, or other local public body?**
   - If yes, determine whether the jurisdiction uses the general public-sector statute, a separate municipal or local-authority statute, or another statutory arrangement.
   - Do not generalize a provincial-body rule to a municipal or local body without source support.

4. **Is the entity acting as a public-sector contractor or service provider?**
   - If yes, identify the governing contract, data-processing terms, records-control terms, security requirements, and any statute-specific contractor or service-provider provisions.
   - Contractor status does not make every public-sector authority directly applicable to the contractor's entire business.
   - Record each applicable contractual and statutory basis separately.

5. **Is the entity a federally regulated financial institution?**
   - If yes, assess applicable OSFI instruments in the FRFI lane.
   - OSFI guidance is sector-specific and is not a general Canadian public-sector authority.
   - Being federally regulated does not make the institution a federal government institution.

6. **Is the entity a private-sector organization engaged in commercial activities or another private-sector processing context?**
   - If yes, use [`privacy/jurisdictions/annex-privacy-canada.md`](../../privacy/jurisdictions/annex-privacy-canada.md) for the private-sector privacy layer.
   - Do not use PIPEDA or OPC PIPEDA guidance as a substitute for federal, provincial, territorial, municipal, or health-sector public-body law.

7. **Do two or more lanes apply?**
   - If yes, document applicability by entity, activity, record class, system, jurisdiction, sector, and contractual role.
   - Apply the source-specific analysis for every applicable lane; this annex does not resolve conflicts of law.

---

## Authority and force model

| Source status | Treatment in this annex |
| --- | --- |
| Law or regulation | State the statutory or regulatory scope and requirement only from the current official text |
| Binding policy, directive, standard, or notice | State the issuer, covered organizations, application conditions, and force without presenting the instrument as legislation |
| Regulatory or government guidance | Use for interpretation and control design; do not restate it as a statutory duty |
| Strategy, roadmap, plan, or programme | Use as policy direction or context; do not present it as a binding obligation |
| Voluntary framework or standard | Record voluntary status and any actual adoption separately |
| Consultation draft | Label non-final and exclude from active authority treatment unless the corpus intentionally references the draft |
| Historical or superseded source | Preserve for provenance where useful; identify the current successor and do not use the historical source as the active baseline |

A source's presence in the Canadian authority coverage register does not make it applicable, current, binding, or suitable for the Canonical Citations Register. Only current, fit sources receive active citation rows and relationship nodes.

---

## Domain cluster 1: federal AI governance and automated decision-making

This section carries the federal public-sector AI layer. It distinguishes binding directives and mandatory tools from advisory guidance, strategies, roadmaps, registers, learning resources, product-specific notices, and other informational sources.

| Coverage area | Required treatment |
| --- | --- |
| Automated administrative decisions | State the covered federal-institution and decision context from the Treasury Board Directive on Automated Decision-Making (see the federal automated decision-making baseline below) |
| Algorithmic impact assessment | Register the Directive on Automated Decision-Making, overview page, and questionnaire definition as separate sources |
| Transparency, explanations, oversight, recourse, testing, and monitoring | Attribute each requirement to the exact source and applicable impact level |
| Generative and agentic AI | Separate advisory guides, binding notices, and departmental accountabilities |
| Strategy and transparency registers | Label policy direction, implementation reporting, and public inventories accurately |
| Transition and review status | Use current tense and preserve completed transition dates as historical facts |

### Federal automated decision-making baseline

This baseline records the Treasury Board Directive on Automated Decision-Making from the library's reference copy of its text, taken from the Directive's web page, whose page metadata (not the Directive's own text) gives the date modified as 2025-06-24, and labels its force under the authority and force model above. It paraphrases the Directive and gives the section each statement rests on, rather than quoting: under the quotation rule in [`NOTICE.md`](../../NOTICE.md), which the licence notes of domain clusters 4 and 5 apply, a new quotation of more than one sentence needs the publisher's licence or terms of use to have been acquired, and the library's copy of the Directive carries only a Crown copyright notice (His Majesty the King in right of Canada, represented by the President of the Treasury Board, 2021) and no licence terms. In the table below, an edition or date is named only where the Directive's own text states it. The Directive has a row in the [Canonical Citations Register](../../governance/register-canonical-citations.md); this subsection records the edition of the library's copy, and an adopter confirms the current version with the Treasury Board of Canada Secretariat before relying on it. The adopter reads each provision in its full context before relying on it.

| Source and force | Edition or date as the Directive's text states it | What it establishes (paraphrased, with pinpoints) |
| --- | --- | --- |
| Directive on Automated Decision-Making; Treasury Board directive | Takes effect 1 April 2019, with compliance due by 1 April 2020 (1.1); an automated decision system developed or procured before 24 June 2025 had a transition period ending 24 June 2026 to meet the new or updated requirements (1.2.1), and agents of Parliament had the same end date, 24 June 2026, for meeting the requirements (1.2.2); reviewed every two years, and also as the Chief Information Officer of Canada determines (1.3) | Issued under the authority that section 2 of the Policy on Service and Digital indicates (Directive section 2.1). Applies to every institution that is subject to the Policy on Service and Digital (8.1); other departments or separate agencies outside that Policy are encouraged to meet its requirements as good practice (8.2). Covers every automated decision system developed or procured after 1 April 2020 (1.2), and any automated decision system in production that is used for an administrative decision about a client or for a related assessment of that client (5.1); it does not cover a system used only for research and experimentation, or one running in a test environment (5.2). Before any automated decision system goes into production, the assistant deputy minister responsible for the program that uses it, or another senior official the deputy head names (section 6), is responsible for an algorithmic impact assessment's final results being completed, approved and published on the Open Government Portal in an accessible format (6.1.1); agents of Parliament need not publish the assessment on the Portal (8.3.4). The Treasury Board of Canada Secretariat develops and maintains the Algorithmic Impact Assessment tool, together with any documentation that supports it (7.2) |

The complete Canadian AI regulatory framing remains in [`ai/jurisdictions/annex-ai-canada.md`](../../ai/jurisdictions/annex-ai-canada.md). This annex carries the public-sector applicability and control-mapping layer and does not duplicate that annex's full per-regime treatment.

---

## Domain cluster 2: federally regulated financial institutions

This section carries Canadian financial-sector technology, cyber-risk, and model-risk sources only where the adopter is a federally regulated financial institution or is contractually supporting one.

| Coverage area | Required treatment |
| --- | --- |
| Technology and cyber risk | Attribute applicable expectations to the exact OSFI guideline |
| Model risk, including AI and machine-learning models | Preserve publication and future-effective status |
| Third parties and service providers | Distinguish direct FRFI applicability from contractual flow-down |
| Public-sector boundary | State expressly that OSFI does not govern Canadian public bodies generally |

Sector-specific AI treatment is cross-referenced to [`ai/jurisdictions/annex-ai-canada.md`](../../ai/jurisdictions/annex-ai-canada.md). Broader financial-services treatment remains in the financial-services annex and related operational documents.

---

## Domain cluster 3: security, cloud, identity, records, incidents, and digital service

This section carries federal public-sector security and digital-service sources selected as current and fit.

| Coverage area | Required treatment |
| --- | --- |
| Government security governance | Distinguish policies, directives, standards, plans, playbooks, and guidance |
| Security categorization | Cite only the held source and exact categorization provisions |
| IT security risk management | Limit ITSG-33 claims to Annex 1 (November 2012), the only ITSG-33 annex held; the control catalogue and control profiles are not carried |
| Network security zones | Use the exact CCCS identifier and current edition |
| Cloud security | Use the current cloud categorization guidance and current control profile |
| Historical cloud controls | Treat the legacy GC cloud profile's Appendix A control list as replaced by the CCCS Medium Cloud Control Profile (ITSP.50.103 Annex B); a cloud service provider holding an authorization under Appendix A (version 1.1, 28 March 2018) contacts CCCS for its compliance transition requirements |
| Identity management | Distinguish binding direction from draft or voluntary trust frameworks |
| Incident and event management | Separate enterprise plans from advisory incident-response guidance |
| Records, open government, and digital service | Attribute obligations and recommendations to their exact federal sources |

A source reference or framework-alignment row does not establish implementation, effectiveness, sufficiency, conformity, or compliance.

### Federal security and cyber baseline

This baseline lists the held federal security and cyber sources for this cluster and labels the force of each under the authority and force model above. It paraphrases each source and gives the section, subsection or control number read, rather than quoting: under the quotation rule in [`NOTICE.md`](../../NOTICE.md), which the licence notes of domain clusters 4 and 5 apply, a new quotation of more than one sentence needs the publisher's terms to be held. An edition or date is named only where the held text states it. The adopter reads each provision in its full context before relying on it.

None of these sources has a row in the [Canonical Citations Register](../../governance/register-canonical-citations.md) yet. Until a source passes an upstream currency check and receives that row, this subsection records it as held, not as confirmed current. Control and procedure content stays in the operating domains, indexed in [`security/README.md`](../../security/README.md) and [`operations/README.md`](../../operations/README.md); this subsection gives applicability and force, not procedure.

**Applicability.** The Policy on Government Security and its supporting instruments apply to departments as defined in section 2 of the Financial Administration Act (the Policy's own section 2 sets out authorities, not definitions) and to entities in Schedules IV and V of that Act, unless specific acts, regulations or orders in council exclude them (Policy 6.1). The SPIN on commercial cloud services states its own application to departments in Schedules I, I.1, II, IV and V of that Act (SPIN section 4). The GC Cyber Security Event Management Plan is intended for all departments and agencies subject to the Policy (CSEMP 1.6). A contractor or cloud service provider is not made subject to these instruments by supplying a department; its obligations arise from the contract and the department's security requirements, as the decision tree above provides.

**Treasury Board policy, directive, standard, notice and plan.**

| Source and force | Edition or date as the held text states it | What it establishes (paraphrased, with pinpoints) |
| --- | --- | --- |
| Policy on Government Security; Treasury Board policy | In effect 1 July 2019; amended effective 6 January 2025 (note to reader) | Issued under section 7 of the Financial Administration Act (2.1). Deputy heads designate a chief security officer (4.1.1), set the department's security governance (4.1.2), approve a three-year departmental security plan that is reviewed every year (4.1.5), review residual security risk above established decision authorities (4.1.6), and see that security incidents and other security events are assessed, investigated, documented, acted on and reported to the appropriate authority and to affected stakeholders (4.1.7) |
| Directive on Security Management; Treasury Board directive | In effect 1 July 2019; the note to reader records that the Directive on Security Screening, in effect 6 January 2025, replaces its Appendix A | Issued under the authorities in section 2 of the Policy (2.1). Senior officials designated by the deputy head (4.2) see that security practices and controls under Appendices A to H are defined, documented, implemented, monitored and maintained for the programs, services and activities within their area of responsibility (4.2.6), and set up processes to monitor, respond to and report threats, vulnerabilities, security incidents and other security events within that area (4.2.8). Appendix B carries the mandatory procedures for IT security control and Appendix G those for security event management control. In the held directive, Appendix I is only a pointer to the separate Standard on Security Event Reporting |
| Directive on Security Management, Appendix J: Standard on Security Categorization; Treasury Board standard | Takes effect 1 July 2019 (J.1.1) | Injury from a loss of confidentiality, integrity or availability is examined separately (J.2.2.1), and either one overall category or separate categories are assigned (J.2.2.2); general security categories (J.2.3) and information confidentiality categories (J.2.4) |
| Direction on the Secure Use of Commercial Cloud Services, SPIN 2017-01; Treasury Board security policy implementation notice | Dated and effective 1 November 2017 (section 3); the notice's heading records a modified date of 23 June 2022; page modified 2025-10-22 | Covers GC information categorized Protected B, medium integrity and medium availability, and Protected A where a risk assessment justifies it (section 2). Direction on security categorization (6.1.1), baseline security controls (6.1.2), third-party assurance (6.1.3), security assessment and authorization (6.1.4), continuous monitoring (6.1.5) and security incident management (6.3.2) |
| GC Cyber Security Event Management Plan (GC CSEMP); plan prepared by the Treasury Board of Canada Secretariat under the Policy | Takes effect 19 May 2026 and replaces the version dated 27 October 2023 (1.7); page modified 2026-05-20 | GC organizations report every cyber security incident to the Canadian Centre for Cyber Security (the Cyber Centre), on the timeframes in Table 2-1 (section 2.3.1.2); four GC response levels set the degree of coordination for an event (section 2.3.2.1). The Cyber Centre's situational awareness products are the advisory, the alert and the cyber flash (section 2.3.1.2) |

**Government guidance.** These sources inform control design and interpretation; they are not themselves duties.

| Source and force | Edition or date as the held text states it | What it covers (paraphrased, with pinpoints) |
| --- | --- | --- |
| Event Logging Guidance; Treasury Board of Canada Secretariat guidance | Page modified 2025-12-08 | Purpose and scope (1.1), log retention and preservation (1.5.2), protection of log information (1.5.3), and recommended events to log (Appendix A) |
| Patch Management Guidance; Treasury Board of Canada Secretariat guidance | Page modified 2025-12-08 | The patch management lifecycle (section 3), including the Cyber Centre's suggested deployment schedule (Table 3-1), which the guidance attributes to ITSB-96; emergency patch management (section 4); key performance indicators (section 6) |
| Government of Canada Guideline on Vulnerability Management; Treasury Board of Canada Secretariat guidance | Page modified 2026-04-27 | The vulnerability management overview (section 2), a vulnerability management checklist (Appendix B) and a vulnerability risk assessment tool (Appendix C) |
| Security Playbook for Information System Solutions; Treasury Board of Canada Secretariat guidance | Page modified 2025-10-22 | Baseline security controls for solutions with a maximum security category of Protected B, medium integrity and medium availability (2.1, 2.7), the system development lifecycle (2.3), threat modelling (2.5), and recommended security activities (section 3), such as security categorization by reference to SPIN 6.1.1 (3.1) and data protection (3.5) |
| ITSG-33 Annex 1, Departmental IT Security Risk Management Activities; agency guidance issued by the Communications Security Establishment Canada (CSEC) | November 2012; takes effect 1 November 2012 | Departmental IT security risk management activities (section 4), including categorizing departmental business activities (4.2.3) and developing departmental security control profiles (4.2.7), and the security categorization process (section 6) |
| ITSP.80.022, Baseline Security Requirements for Network Security Zones; Cyber Centre guidance | Version 2.0; takes effect 12 January 2021 | Network security zone types (2.1), zone interface points (2.2), zone authorities (2.3), and baseline requirements per zone and for a zone interface point (Annexes A to F) |
| ITSP.50.103, Guidance on the Security Categorization of Cloud-Based Services; Cyber Centre guidance | May 2020; takes effect 20 May 2020 | Selecting a security control profile (section 7) and a cloud deployment model and service (section 8) |
| ITSP.50.103 Annex B, CCCS Medium Cloud Control Profile; Cyber Centre guidance | The held control table is headed 31 May 2019; ITSP.50.103 above gives the publication's effective date; the profile's upstream edition is not yet checked | The Medium cloud control profile that, as the legacy GC cloud profile's note to readers records, replaced that profile's Appendix A control list (see the historical cloud controls row above) |
| GC Security Control Profile for Cloud-based GC Services; historical | Page modified 2016-07-26; its Appendix A control list is version 1.1, dated 28 March 2018 | Preserved for provenance only; not an active baseline (see the historical cloud controls row above) |
| Developing Your Incident Response Plan, ITSAP.40.003; Cyber Centre advisory guidance | January 2026; page modified 2026-01-16; its upstream edition is not yet checked | Nine preparation steps for an incident response plan, ending with exercising the plan (Preparation, steps 1 to 9); advisory guidance, kept separate from the enterprise plan above |
| Baseline Cyber Security Controls for Small and Medium Organizations; Cyber Centre voluntary guidance | V1.2 | Thirteen baseline controls, BC.1 (incident response plan) to BC.13 (secure portable media) (section 3); written for small and medium organizations, not as a federal departmental baseline |

**Strategy and legislation.**

| Source and force | Edition or date as the held text states it | Treatment |
| --- | --- | --- |
| Government of Canada Enterprise Cyber Security Strategy; strategy | Page modified 2024-07-12 | Policy direction and context for the whole-of-government approach (section 2) and its implementation (section 3); not a binding obligation |
| Canada's National Cyber Security Strategy (Public Safety Canada, 2025); strategy | Publication date 2025-01 | National policy direction and context, described as the Government of Canada's long-term plan to secure Canada's digital future (inside cover; Minister of Public Safety Message, p. 3); not a binding obligation |
| An Act respecting cyber security, S.C. 2026, c. 9 (Bill C-8); law | As enacted; assented to 15 June 2026 | Part 1 amends the Telecommunications Act and Part 2 enacts the Critical Cyber Systems Protection Act. Part 2 comes into force on a day or days fixed by order of the Governor in Council (section 16), and the held text records no such order, so no Part 2 duty is stated here. The Telecommunications Act layer belongs to [`compliance/telecommunications/annex-telecommunications-sector-requirements.md`](../telecommunications/annex-telecommunications-sector-requirements.md) |

**Sources referred to but not carried.** The held texts refer to the following sources, which this baseline does not carry:

- The Standard on Security Event Reporting (Directive on Security Management, Appendix I) is not held in the reference base, so no contact or timeframe for reporting a security event is attributed to it here. CSEMP section 2.3.1.2 and Table 2-1 cover only the reporting of cyber security incidents to the Cyber Centre. <!-- ref-absence: Standard on Security Event Reporting -->
- The cryptography guidance ITSP.40.111 and ITSP.40.062, to which Security Playbook activity 3.5 refers, is not held in the reference base, so no cryptographic algorithm or protocol configuration is mapped to a federal source. <!-- ref-absence: ITSP.40.111 | ITSP.40.062 -->
- The ITSG-33 security control catalogue (Annex 3A) and its control profiles (Annex 4A, which ITSP.50.103 cites) are not held in the reference base, so no control is mapped to an ITSG-33 identifier. <!-- ref-absence: ITSG-33 Annex 3A | ITSG-33 Annex 4A -->
- ITSP.30.031, the user authentication guidance that SPIN 6.2.3 cites, is not held in the reference base. <!-- ref-absence: ITSP.30.031 -->
- ITSB-96, the source the Patch Management Guidance gives for its Table 3-1 schedule, is not held in the reference base; that schedule is carried only as the guidance presents it, as a suggestion. <!-- ref-absence: ITSB-96 -->
- ITSM.50.062, Cloud Security Risk Management, which ITSP.50.103 cites, and the GC Cloud Security Risk Management Approach and Procedures, which SPIN 2017-01 and the Security Playbook cite, are not held in the reference base. <!-- ref-absence: ITSM.50.062 | Cloud Security Risk Management Approach -->
- The Directive on Service and Digital, to which SPIN 6.2.2 refers departments, is not held in the reference base; whether the SPIN's direction has since moved into another instrument is unconfirmed. The held Guideline on Service and Digital, which is guidance, sets out under the heading "Requirement for departments under the Directive" a data-residency requirement numbered section 4.4.1.10 (Guideline 4.4.1); the Directive's own text is not held, so that requirement is not stated here as the Directive's. <!-- ref-absence: Directive on Service and Digital -->
- The Standard on Identity and Credential Assurance, to which the Directive on Security Management's identification and authentication management requirement refers, is not held in the reference base; the held Directive on Identity Management gives it as its Appendix A only by a pointer to the standard's own page, so no assurance level is attributed to it. <!-- ref-absence: Standard on Identity and Credential Assurance -->

---

## Domain cluster 4: federal access to information and privacy

This section carries the federal public-sector access and privacy layer.

| Coverage area | Required treatment |
| --- | --- |
| Access to government records | Use the current federal statute and applicable Treasury Board policy as separate sources |
| Federal public-sector privacy | Use the Privacy Act and applicable Treasury Board policy |
| Private-sector privacy boundary | Use PIPEDA and its regulations only for their applicable private-sector contexts; OPC guidance that also addresses federal institutions (for example, on personal-information retention and disposal) may inform federal practice as guidance, alongside the Privacy Act |
| Breach safeguards and retention | Keep statutory, regulatory, and guidance sources separate |
| Request and response workflows | Record source-specific clocks, extensions, exemptions, and review routes only after claim-level verification |
| Contractor handling | Identify whether duties arise from law, government control of records, contract, or more than one source |

The complete private-sector and provincial-private-sector treatment remains in [`privacy/jurisdictions/annex-privacy-canada.md`](../../privacy/jurisdictions/annex-privacy-canada.md).

### Federal public-sector privacy baseline

This baseline quotes the current official English texts of the **Privacy Act** (R.S.C. 1985, c. P-21), a statute, and the **Treasury Board Policy on Privacy Protection** (in effect since 9 October 2024), a Treasury Board policy issued under paragraph 71(1)(d) of the Act (Policy section 2.1), which is not itself legislation. Each requirement is quoted verbatim, with its punctuation, and its provision number is given in the Provision column rather than inside the quotation, so that no condition, exception or qualifier is lost in paraphrase; the adopter reads each provision in its full context before relying on it.

**Licence basis.** Neither held text states a licence. The held Privacy Act consolidation names its publisher, the Minister of Justice, and carries no licence or copyright statement; the held Policy carries only a Crown copyright notice (His Majesty the King in right of Canada, represented by the President of the Treasury Board, 2018) and no licence terms. No licence is therefore named for these quotations. They were merged to `main` before the transition cutoff, so they stay as they are under the transition clause in [`NOTICE.md`](../../NOTICE.md) until each publisher's terms are held, as the licence compatibility rules of [`governance/specification-ingestion.md`](../../governance/specification-ingestion.md) provide; editing one of them makes it a new quotation.

**Applicability.** The Act's duties rest on a *government institution* or its head, which section 3 of the Act defines as "(a) any department or ministry of state of the Government of Canada, or any body or office, listed in the schedule, and (b) any parent Crown corporation, and any wholly-owned subsidiary of such a corporation, within the meaning of section 83 of the Financial Administration Act". The Policy "and its supporting instruments apply to government institutions as defined in section 3 of the Act" (Policy section 6.1), and "does not apply to the Bank of Canada" (Policy section 6.2). The Act's duties for personal information under an institution's control remain the institution's. Policy 4.2.16 makes the head of the institution, or a delegate, responsible for "Taking steps to ensure, when personal information is involved, that third parties under contract, agreement or arrangement with the government institution provide appropriate privacy protections"; that third party's obligations for the information then arise from the instruments the institution uses (for example, contract terms) and from other applicable law. Part 1 of PIPEDA does not apply to a government institution to which the Privacy Act applies (PIPEDA paragraph 4(2)(a)); where the third party is a private-sector organization, its own handling of personal information in the course of commercial activity falls under PIPEDA or substantially similar provincial private-sector law, treated in the Canadian privacy annex.

| Privacy Act text (quoted) | Provision |
| --- | --- |
| "No personal information shall be collected by a government institution unless it relates directly to an operating program or activity of the institution." | Section 4 |
| "A government institution shall, wherever possible, collect personal information that is intended to be used for an administrative purpose directly from the individual to whom it relates except where the individual authorizes otherwise or where personal information may be disclosed to the institution under subsection 8(2)." | Subsection 5(1) |
| "A government institution shall inform any individual from whom the institution collects personal information about the individual of the purpose for which the information is being collected." | Subsection 5(2) |
| "Subsections (1) and (2) do not apply where compliance therewith might (a) result in the collection of inaccurate information; or (b) defeat the purpose or prejudice the use for which information is collected." | Subsection 5(3) |
| "Personal information that has been used by a government institution for an administrative purpose shall be retained by the institution for such period of time after it is so used as may be prescribed by regulation in order to ensure that the individual to whom it relates has a reasonable opportunity to obtain access to the information." | Subsection 6(1) (the period is set by regulation and is not stated in this annex) |
| "A government institution shall take all reasonable steps to ensure that personal information that is used for an administrative purpose by the institution is as accurate, up-to-date and complete as possible." | Subsection 6(2) |
| "A government institution shall dispose of personal information under the control of the institution in accordance with the regulations and in accordance with any directives or guidelines issued by the designated minister in relation to the disposal of that information." | Subsection 6(3) |
| "Personal information under the control of a government institution shall not, without the consent of the individual to whom it relates, be used by the institution except (a) for the purpose for which the information was obtained or compiled by the institution or for a use consistent with that purpose; or (b) for a purpose for which the information may be disclosed to the institution under subsection 8(2)." | Section 7 |
| "Personal information under the control of a government institution shall not, without the consent of the individual to whom it relates, be disclosed by the institution except in accordance with this section." | Subsection 8(1) |
| "Sections 7 and 8 do not apply to personal information that is publicly available." | Subsection 69(2) |
| "This Act does not apply to (a) library or museum material preserved solely for public reference or exhibition purposes; or (b) material placed in the Library and Archives of Canada, the National Gallery of Canada, the Canadian Museum of History, the Canadian Museum of Nature, the National Museum of Science and Technology, the Canadian Museum for Human Rights or the Canadian Museum of Immigration at Pier 21 by or on behalf of persons or organizations other than government institutions." | Subsection 69(1) (excludes the whole Act) |
| "This Act does not apply to personal information that the Canadian Broadcasting Corporation collects, uses or discloses for journalistic, artistic or literary purposes and does not collect, use or disclose for any other purpose." | Section 69.1 (excludes the whole Act) |
| "This Act does not apply to confidences of the Queen’s Privy Council for Canada, including, without restricting the generality of the foregoing, any information contained in" | Subsection 70(1), opening words; its paragraphs list the kinds of confidence covered (excludes the whole Act, subject to subsection 70(3)) |
| "Subsection (1) does not apply to (a) confidences of the Queen’s Privy Council for Canada that have been in existence for more than twenty years; or (b) discussion papers described in paragraph (1)(b) (i) if the decisions to which the discussion papers relate have been made public, or (ii) where the decisions have not been made public, if four years have passed since the decisions were made." | Subsection 70(3) |
| "The head of a government institution shall cause to be included in personal information banks all personal information under the control of the government institution that (a) has been used, is being used or is available for use for an administrative purpose; or (b) is organized or intended to be retrieved by the name of an individual or by an identifying number, symbol or other particular assigned to an individual." | Subsection 10(1) |
| "Subsection (1) does not apply in respect of personal information under the custody or control of the Library and Archives of Canada that has been transferred there by a government institution for historical or archival purposes." | Subsection 10(2) |
| "Subject to this Act, every individual who is a Canadian citizen or a permanent resident within the meaning of subsection 2(1) of the Immigration and Refugee Protection Act has a right to and shall, on request, be given access to (a) any personal information about the individual contained in a personal information bank; and (b) any other personal information about the individual under the control of a government institution with respect to which the individual is able to provide sufficiently specific information on the location of the information as to render it reasonably retrievable by the government institution." | Subsection 12(1) |
| "The Governor in Council may, by order, extend the right to be given access to personal information under subsection (1) to include individuals not referred to in that subsection and may set such conditions as the Governor in Council deems appropriate." | Subsection 12(3) |
| "Where access to personal information is requested under subsection 12(1), the head of the government institution to which the request is made shall, subject to section 15, within thirty days after the request is received, (a) give written notice to the individual who made the request as to whether or not access to the information or a part thereof will be given; and (b) if access is to be given, give the individual who made the request access to the information or the part thereof." | Section 14 |
| "The head of a government institution may extend the time limit set out in section 14 in respect of a request for (a) a maximum of thirty days if (i) meeting the original time limit would unreasonably interfere with the operations of the government institution, or (ii) consultations are necessary to comply with the request that cannot reasonably be completed within the original time limit, or (b) such period of time as is reasonable, if additional time is necessary for translation purposes or for the purposes of converting the personal information into an alternative format, by giving notice of the extension and the length of the extension to the individual who made the request within thirty days after the request is received, which notice shall contain a statement that the individual has a right to make a complaint to the Privacy Commissioner about the extension." | Section 15 (the closing words from "by giving notice of the extension" apply to both paragraphs (a) and (b)) |

| Policy on Privacy Protection text (quoted; responsibilities of heads of government institutions or their delegates, Policy 4.2) | Provision |
| --- | --- |
| "Ensuring that employees of the government institution are aware of policies, procedures and legal responsibilities under the Act;" | Policy 4.2.1 |
| "Notifying the Treasury Board of Canada Secretariat (TBS) and the Office of the Privacy Commissioner of Canada (OPC) of any planned initiatives (legislation, regulations, policies or programs) that could relate to the Act or to any of its provisions, or that may have an impact on the privacy of individuals. This notification is to take place at a sufficiently early stage to permit TBS and the OPC to review and discuss the issues involved while respecting Cabinet confidences;" | Policy 4.2.2 |
| "Ensuring that personal information banks (PIBs) are prepared and updated, as required by section 10 of the Act;" | Policy 4.2.4 |
| "Obtaining the approval of the President of the Treasury Board to establish, modify or terminate a PIB, unless otherwise specified in the terms and conditions of a delegation under subsection 71(6) of the Act;" | Policy 4.2.5 |
| "Ensuring that, when applicable, privacy impact assessments and multi-institutional privacy impact assessments are developed, maintained and summaries published;" | Policy 4.2.8 |
| "Establishing plans to address privacy breaches that affect personal information under the control of the institution, including those that occur within third-party entities under contract, agreement or arrangement with the institution;" | Policy 4.2.10 |
| "Conducting periodic reviews of established plans that address privacy breaches to ensure that they reflect best practices and guidance;" | Policy 4.2.11 |
| "Reporting material privacy breaches to TBS and the OPC after making efforts to contain, assess and mitigate the breach and no later than seven days after the institution determines that the breach is material;" | Policy 4.2.12 |
| "Taking steps to ensure, when personal information is involved, that third parties under contract, agreement or arrangement with the government institution provide appropriate privacy protections;" | Policy 4.2.16 |

Policy Appendix A defines a *material privacy breach* (the threshold for the Policy 4.2.12 report) as follows:

> A privacy breach that could reasonably be expected to create a real risk of significant harm to an individual. Significant harm includes bodily harm, humiliation, damage to reputation or relationships, loss of employment, business or professional opportunities, financial loss, identity theft, negative effects on the credit record and damage to or loss of property.

### Federal access-to-information baseline

This baseline quotes the current official English texts of the **Access to Information Act** (R.S.C. 1985, c. A-1) and the **Access to Information Regulations** (SOR/83-507), both legislation, and two Treasury Board instruments issued under paragraph 70(1)(c) of the Act, which are not themselves legislation: the **Policy on Access to Information** (in effect since 28 June 2023) and the **Directive on Access to Information Requests** (in effect since 13 July 2022). The quotation convention is the one used in the privacy baseline above: each requirement is quoted verbatim and its provision number is given in the Provision column, and the adopter reads each provision in its full context before relying on it. Where a quotation is only the opening words or an extract of a longer provision, the Provision column says so. This is a baseline of the request workflow and the institution's duties, not a complete transcription of the Act.

**Licence basis.** None of the four held texts states a licence. The held Act consolidation names its publisher, the Minister of Justice, and carries no licence or copyright statement; the held Regulations page shows only a footer link labelled Terms and conditions, whose terms are not part of the held text; the held Policy and Directive each carry only a Crown copyright notice (His Majesty the King in right of Canada, represented by the President of the Treasury Board, 2017) and no licence terms. No licence is therefore named for these quotations. They were merged to `main` before the transition cutoff, so they stay as they are under the transition clause in [`NOTICE.md`](../../NOTICE.md) until each publisher's terms are held, as the licence compatibility rules of [`governance/specification-ingestion.md`](../../governance/specification-ingestion.md) provide; editing one of them makes it a new quotation.

**Purpose, scope and right of access.**

| Access to Information Act text (quoted) | Provision |
| --- | --- |
| "The purpose of this Act is to enhance the accountability and transparency of federal institutions in order to promote an open and democratic society and to enable public debate on the conduct of those institutions." | Subsection 2(1) |
| "government institution means (a) any department or ministry of state of the Government of Canada, or any body or office, listed in Schedule I, and (b) any parent Crown corporation, and any wholly-owned subsidiary of such a corporation, within the meaning of section 83 of the Financial Administration Act; (institution fédérale)" | Section 3, definition of *government institution* |
| "Subject to this Part, but notwithstanding any other Act of Parliament, every person who is (a) a Canadian citizen, or (b) a permanent resident within the meaning of subsection 2(1) of the Immigration and Refugee Protection Act, has a right to and shall, on request, be given access to any record under the control of a government institution." | Subsection 4(1) |
| "The Governor in Council may, by order, extend the right to be given access to records under subsection (1) to include persons not referred to in that subsection and may set such conditions as the Governor in Council deems appropriate." | Subsection 4(2) |
| "The head of a government institution shall, without regard to the identity of a person making a request for access to a record under the control of the institution, make every reasonable effort to assist the person in connection with the request, respond to the request accurately and completely and, subject to the regulations, provide timely access to the record in the format requested." | Subsection 4(2.1) |

| Policy on Access to Information text (quoted) | Provision |
| --- | --- |
| "This policy and its supporting instruments apply to government institutions as defined in section 3 of the Access to Information Act, including departments, ministries of state, any parent Crown corporations and any wholly owned subsidiary of these corporations." | Policy 6.1 |
| "This policy does not apply to the Bank of Canada." | Policy 6.2 |

The order made under subsection 4(2) that extends the right of access to further persons is not carried here; an adopter that needs the full eligibility rule reads that order alongside subsection 4(1).

**Requests, fees, response periods and transfers.**

| Access to Information Act text (quoted) | Provision |
| --- | --- |
| "A request for access to a record under this Part shall be made in writing to the government institution that has control of the record and shall provide sufficient detail to enable an experienced employee of the institution to identify the record with a reasonable effort." | Section 6 |
| "Subject to this section, a person who makes a request for access to a record under this Part shall pay, at the time the request is made, any application fee of not more than $25, that may be prescribed by regulation." | Subsection 11(1) |
| "Where access to a record is requested under this Part, the head of the government institution to which the request is made shall, subject to sections 8 and 9, within 30 days after the request is received, (a) give written notice to the person who made the request as to whether or not access to the record or a part thereof will be given; and (b) if access is to be given, give the person who made the request access to the record or part thereof." | Section 7 |
| "Where a government institution receives a request for access to a record under this Part and the head of the institution considers that another government institution has a greater interest in the record, the head of the institution may, subject to such conditions as may be prescribed by regulation, within fifteen days after the request is received, transfer the request and, if necessary, the record to the other government institution, in which case the head of the institution transferring the request shall give written notice of the transfer to the person who made the request." | Subsection 8(1) |
| "The head of a government institution may extend the time limit set out in section 7 or subsection 8(1) in respect of a request under this Part for a reasonable period of time, having regard to the circumstances, if (a) the request is for a large number of records or necessitates a search through a large number of records and meeting the original time limit would unreasonably interfere with the operations of the government institution, (b) consultations are necessary to comply with the request that cannot reasonably be completed within the original time limit, or (c) notice of the request is given pursuant to subsection 27(1) by giving notice of the extension and, in the circumstances set out in paragraph (a) or (b), the length of the extension, to the person who made the request within thirty days after the request is received, which notice shall contain a statement that the person has a right to make a complaint to the Information Commissioner about the extension." | Subsection 9(1), complete |
| "Where the head of a government institution extends a time limit under subsection (1) for more than thirty days, the head of the institution shall give notice of the extension to the Information Commissioner at the same time as notice is given under subsection (1)." | Subsection 9(2) |
| "Where the head of a government institution refuses to give access to a record requested under this Part or a part thereof, the head of the institution shall state in the notice given under paragraph 7(a) (a) that the record does not exist, or (b) the specific provision of this Part on which the refusal was based or, where the head of the institution does not indicate whether a record exists, the provision on which a refusal could reasonably be expected to be based if the record existed, and shall state in the notice that the person who made the request has a right to make a complaint to the Information Commissioner about the refusal." | Subsection 10(1) |
| "Where the head of a government institution fails to give access to a record requested under this Part or a part thereof within the time limits set out in this Part, the head of the institution shall, for the purposes of this Part, be deemed to have refused to give access." | Subsection 10(3) |

| Access to Information Regulations text (quoted) | Provision |
| --- | --- |
| "A request for access to a record under Part 1 of the Act must be made by forwarding to the appropriate officer of the government institution that has control of the record, together with the required application fee, (a) a completed Access to Information Request Form; or (b) a written request that provides sufficient detail to enable the officer to identify the record." | Subsection 4(1) |
| "A person who makes a request for access to a record under Part 1 of the Act must pay an application fee of $5 at the time the request is made." | Section 7 |

**Declining to act on a request.**

| Access to Information Act text (quoted) | Provision |
| --- | --- |
| "With the Information Commissioner’s written approval, the head of a government institution may, before giving a person access to a record or refusing to do so, decline to act on the person’s request if, in the opinion of the head of the institution, the request is vexatious, is made in bad faith or is otherwise an abuse of the right to make a request for access to records." | Subsection 6.1(1) |
| "The head of a government institution is not authorized under subsection (1) to decline to act on a person’s request for a record for the sole reason that the information contained in it has been published under Part 2." | Subsection 6.1(1.1) |
| "The head of the institution shall give written notice to the person who made the request for access to a record under this Part of the suspension of the period, and of the reasons for the suspension, at the same time as they communicate with the Information Commissioner to obtain his or her approval to decline to act." | Subsection 6.1(1.3) |
| "If the head of a government institution declines to act on the person’s request, they shall give the person written notice of their decision to decline to act on the request and their reasons for doing so." | Subsection 6.1(2) |

**Exemptions.** The following navigation descriptions are editorial summaries of the exemption provisions. They identify subject matter only and are not grounds for withholding; the provision's full conditions, exceptions and discretion govern.

| Exemption subject matter (editorial summary) | Provision |
| --- | --- |
| Information obtained in confidence from specified governments and organizations; federal-provincial affairs; international affairs and defence; law enforcement, investigations and security | Sections 13 to 16 |
| Specified investigation, examination and audit records; lobbying and elections investigations; public-sector integrity and disclosure-protection records; the Secretariat of the National Security and Intelligence Committee of Parliamentarians | Sections 16.1 to 16.6 |
| Safety of individuals; Canadian economic interests and economic interests of specified institutions | Sections 17 to 18.1 |
| Personal information; third-party information; specified confidential investment information and National Arts Centre information | Sections 19 to 20.4 |
| Government advice, deliberations and plans; testing and auditing; internal audits; legal and patent/trademark privileges | Sections 21 to 23.1 |
| Schedule II disclosure prohibitions; severability; material intended for publication | Sections 24 to 26 |

| Access to Information Act text (quoted) | Provision |
| --- | --- |
| "Subject to subsection (2), the head of a government institution shall refuse to disclose any record requested under this Part that contains information that was obtained in confidence from (a) the government of a foreign state or an institution thereof; (b) an international organization of states or an institution thereof; (c) the government of a province or an institution thereof; (d) a municipal or regional government established by or pursuant to an Act of the legislature of a province or an institution of such a government; or (e) an aboriginal government." | Subsection 13(1) |
| "Subject to subsection (2), the head of a government institution shall refuse to disclose any record requested under this Part that contains personal information." | Subsection 19(1) |
| "The head of a government institution shall refuse to disclose any record requested under this Part that contains information the disclosure of which is restricted by or pursuant to any provision set out in Schedule II." | Subsection 24(1) |
| "Notwithstanding any other provision of this Part, where a request is made to a government institution for access to a record that the head of the institution is authorized to refuse to disclose under this Part by reason of information or other material contained in the record, the head of the institution shall disclose any part of the record that does not contain, and can reasonably be severed from any part that contains, any such information or material." | Section 25 |

**Exclusions from Part 1.**

| Access to Information Act text (quoted) | Provision |
| --- | --- |
| "This Part does not apply to (a) published material, other than material published under Part 2, or material available for purchase by the public; (b) library or museum material preserved solely for public reference or exhibition purposes; or (c) material placed in the Library and Archives of Canada, the National Gallery of Canada, the Canadian Museum of History, the Canadian Museum of Nature, the National Museum of Science and Technology, the Canadian Museum for Human Rights or the Canadian Museum of Immigration at Pier 21 by or on behalf of persons or organizations other than government institutions." | Section 68 |
| "This Part does not apply to confidences of the Queen’s Privy Council for Canada, including, without restricting the generality of the foregoing," | Subsection 69(1), opening words only |
| "If a certificate under section 38.13 or 38.41 of the Canada Evidence Act prohibiting the disclosure of information contained in a record is issued before a complaint is filed under this Part in respect of a request for access to that information, this Part does not apply to that information." | Subsection 69.1(1) |

**Complaints, orders and Federal Court review.**

| Access to Information Act text (quoted) | Provision |
| --- | --- |
| "Subject to this Part, the Information Commissioner shall receive and investigate complaints (a) from persons who have been refused access to a record requested under this Part or a part thereof; (b) from persons who have been required to pay an amount under section 11 that they consider unreasonable; (c) from persons who have requested access to records in respect of which time limits have been extended pursuant to section 9 where they consider the extension unreasonable; (d) from persons who have not been given access to a record or a part thereof in the official language requested by the person under subsection 12(2), or have not been given access in that language within a period of time that they consider appropriate; (d.1) from persons who have not been given access to a record or a part thereof in an alternative format pursuant to a request made under subsection 12(3), or have not been given such access within a period of time that they consider appropriate; (e) in respect of any publication or bulletin referred to in section 5; or (f) in respect of any other matter relating to requesting or obtaining access to records under this Part." | Subsection 30(1) |
| "A complaint under this Part shall be made to the Information Commissioner in writing unless the Commissioner authorizes otherwise. If the complaint relates to a request by a person for access to a record, it shall be made within sixty days after the day on which the person receives a notice of a refusal under section 7, is given access to all or part of the record or, in any other case, becomes aware that grounds for the complaint exist." | Section 31 |
| "If, after investigating a complaint described in any of paragraphs 30(1)(a) to (e), the Commissioner finds that the complaint is well-founded, he or she may make any order in respect of a record to which this Part applies that he or she considers appropriate, including requiring the head of the government institution that has control of the record in respect of which the complaint is made (a) to disclose the record or a part of the record; and (b) to reconsider their decision to refuse access to the record or a part of the record." | Subsection 36.1(1) |
| "The Information Commissioner shall, after investigating a complaint under this Part, provide a report that sets out the results of the investigation and any order or recommendations that he or she makes to (a) the complainant; (b) the head of the government institution; (c) any third party that was entitled under paragraph 35(2)(c) to make and that made representations to the Commissioner in respect of the complaint; and (d) the Privacy Commissioner, if he or she was entitled under paragraph 35(2)(d) to make representations and he or she made representations to the Commissioner in respect of the complaint. However, no report is to be made under this subsection and no order is to be made until the expiry of the time within which the notice referred to in paragraph (1)(c) is to be given to the Information Commissioner." | Subsection 37(2) |
| "A person who makes a complaint described in any of paragraphs 30(1)(a) to (e) and who receives a report under subsection 37(2) in respect of the complaint may, within 30 business days after the day on which the head of the government institution receives the report, apply to the Court for a review of the matter that is the subject of the complaint." | Subsection 41(1) |
| "The head of a government institution who receives a report under subsection 37(2) may, within 30 business days after the day on which they receive it, apply to the Court for a review of any matter that is the subject of an order set out in the report." | Subsection 41(2) |

This is the principal review route, not the complete procedure: investigations (sections 32 to 36), when an order takes effect (subsections 36.1(4) and (5)), third-party and Privacy Commissioner review (subsections 41(3) and (4)) and stays (section 41.1) are further provisions an adopter reads before relying on this summary.

**Proactive publication under Part 2.** Part 2 has separate branches for parliamentary entities (sections 71.01 to 71.14), ministers (sections 72 to 80), government institutions (sections 81 to 90) and the named judicial administration offices (sections 90.01 to 90.24). This baseline quotes only section 88 (briefing materials, which applies to a government entity as defined in section 81, a narrower group than all government institutions) and the publication limits in section 90. The other publication duties in sections 82 to 87 (travel and hospitality expenses, tabled reports, position reclassifications, contracts, and grants and contributions), with their clocks, and the other branches are read in the Act.

| Access to Information Act text (quoted) | Provision |
| --- | --- |
| "The head of a government entity shall cause to be published in electronic form (a) within 120 days after the appointment of a deputy head or a person to a position of an equivalent rank, the package of briefing materials that is prepared for the deputy head or the person for the purpose of enabling him or her to assume the powers, duties and functions of his or her office; (b) within 30 days after the end of the month in which any memorandum prepared for the deputy head or the person is received by his or her office, the title and reference number of each memorandum that is received; and (c) within 120 days after an appearance before a committee of Parliament, the package of briefing materials that is prepared for the deputy head or the person for the purpose of that appearance." | Section 88 |
| "A head of a government institution is not required to cause to be published any of the information, any part of the information, any of the materials or any part of the materials referred to in any of sections 82 to 88 if that information, that part of the information, those materials or that part of those materials were set out in a record and, in dealing with a request for access to that record, he or she could under Part 1 refuse to disclose that record, in whole or in part, for a reason that is set out in that Part." | Subsection 90(1) |
| "A head of a government institution shall not cause to be published any of the information, any part of the information, any of the materials or any part of the materials referred to in any of sections 82 to 88 if that information, that part of the information, those materials or that part of those materials were set out in a record and, in dealing with a request for access to that record, he or she would be required under Part 1 to refuse to disclose that record, in whole or in part, for a reason that is set out in that Part or because that Part does not apply to the information or materials in question." | Subsection 90(2) |

**Institutional accountability, records and reporting.**

| Access to Information Act text (quoted) | Provision |
| --- | --- |
| "No person shall, with intent to deny a right of access under this Part, (a) destroy, mutilate or alter a record; (b) falsify a record or make a false record; (c) conceal a record; or (d) direct, propose, counsel or cause any person in any manner to do anything mentioned in any of paragraphs (a) to (c)." | Subsection 67.1(1) |
| "Every year the head of every government institution shall prepare a report on the administration of this Act within the institution during the period beginning on April 1 of the preceding year and ending on March 31 of the current year." | Subsection 94(1) |
| "The head of a government institution may, by order, delegate any of their powers, duties or functions under this Act to one or more officers or employees of that institution." | Subsection 95(1) |

| Policy on Access to Information text (quoted) | Provision |
| --- | --- |
| "Determining, in a manner consistent with jurisprudence and considering any TBS guidance, whether records are under the control of the government institution." | Policy 4.3.1 |
| "Deliberations and decisions concerning requests received under the Act are documented;" | Policy 4.3.9, sub-item 3 |
| "The principle of severability is applied;" | Policy 4.3.9, sub-item 5 |

| Directive on Access to Information Requests text (quoted) | Provision |
| --- | --- |
| "Establishing and maintaining an internal management system to track: The processing of access requests; Consultation requests; Complaints; Reports, recommendations, and orders by the Information Commissioner; and Reviews by the courts." | Directive 4.1.18 and its sub-items 1 to 5 |
| "Documenting the processing of requests by placing on file all documents that support decisions under Part 1 of the Act, including communications where factors considered when exercising discretion are discussed, recommendations are given, rationales are provided and decisions are made." | Directive 4.1.19 |
| "Ensuring that any extension taken is as short as possible and can be reasonably justified." | Directive 4.1.28 |
| "Citing exemptions and exclusions invoked on records, provided under Part 1 of the Act, on each page, unless doing so would reveal the exempted information or cause the injury upon which the exemption is based to materialize." | Directive 4.1.34 |
| "Establishing internal procedures to address alleged or suspected obstructions related to the right of access under Part 1 of the Act and the Information Commissioner’s duties and functions, which are outlined in sections 67 (1) and 67.1(1) of the Act. Procedures should outline measures for:" | Directive 4.1.45, opening requirement |
| "Documenting and reporting any suspected falsification, concealment, mutilation or improper destruction of records as described in section 67.1(1) or any obstruction of the Information Commissioner’s duties and functions as defined in 67(1) immediately to the head of the government institution;" | Directive 4.1.45, sub-item 1 |
| "Publishing summaries of completed access to information requests to the Government of Canada Open Government portal within 30 calendar days after the end of each month, in accordance with Appendix D: Mandatory Procedures for Publishing Summaries of Completed Access to Information Requests." | Directive 4.1.46 |
| "Ensuring searches for records are comprehensive and consider both the letter and the spirit of the request." | Directive 4.2.3 |
| "Establishing measures to support the right of public access to information when entering into contracts, arrangements and agreements." | Directive 4.2.8 |

The suspension of the response period while the head of the institution seeks the Information Commissioner's approval to decline (subsection 6.1(1.2)), third-party notification (sections 27 and 28), the Appendix D fields for published request summaries, and records retention and disposal are not carried in this baseline.

---

## Domain cluster 5: provincial and territorial access and privacy

This section is scoped to all ten provinces and all three territories. Each official statute is to be registered individually in the companion coverage register, including separate provincial and municipal or local-authority instruments.

| Delivery group | Jurisdictions | Foundation rule |
| --- | --- | --- |
| Western and Central | British Columbia, Alberta, Saskatchewan, Manitoba | Reflect Alberta's split access and privacy statutes, and Saskatchewan's provincial and local-authority instruments, only from held current sources; British Columbia's Freedom of Information and Protection of Privacy Act baseline is carried below |
| Ontario and Quebec | Ontario, Quebec | Keep Ontario provincial and municipal instruments separate and Quebec public-body law distinct from private-sector privacy law; the privacy duties of Ontario's municipal institutions since 1 January 2027 are carried below |
| Atlantic | New Brunswick, Nova Scotia, Prince Edward Island, Newfoundland and Labrador | Use each jurisdiction's current official consolidation |
| Territories | Yukon, Northwest Territories, Nunavut | Include all three; do not infer one territory's scope, definitions, or procedures from another |

No source-specific statutory duty is added while its official consolidation is source-gated, incomplete, stale, or unverified.
British Columbia is the first jurisdiction in this cluster with quoted clause text. Ontario has a paraphrased section on the privacy duties of its municipal institutions; its provincial institutions appear there only for comparison. The other provinces and the territories remain foundations until their held current consolidations are verified.

### British Columbia: Freedom of Information and Protection of Privacy Act baseline

This baseline quotes the English text of the **Freedom of Information and Protection of Privacy Act** (RSBC 1996, c. 165), a British Columbia statute, from the consolidation published by the King's Printer on BC Laws, current to 15 September 2026. The Act governs both access to records and the protection of personal information held by British Columbia public bodies, so one baseline carries both layers. The consolidation carries 2026 repeal notes (for example, at paragraph 10(1)(d) and subsection 69(5.5)); BC Laws lists any change not yet in force in the Act's Tables of Legislative Changes, which an adopter consults before relying on this baseline. The quotation convention is the one used in domain cluster 4: each requirement is quoted verbatim and its provision number is given in the Provision column, which says when a quotation is only the opening words or an extract of a longer provision. The adopter reads each provision in its full context, and with the regulations and ministerial directions it refers to, before relying on it. This is a baseline of the access workflow and the privacy duties, not a complete transcription of the Act.

**Licence basis.** The held consolidation does not state its licence terms: it carries a King's Printer (Victoria, British Columbia) copyright notice and a link labelled Licence whose terms are not part of the held text. No licence is therefore named for these quotations. They were merged to `main` before the transition cutoff, so they stay as they are under the transition clause in [`NOTICE.md`](../../NOTICE.md) until the publisher's terms are held, as the licence compatibility rules of [`governance/specification-ingestion.md`](../../governance/specification-ingestion.md) provide; editing one of them makes it a new quotation.

**Applicability.** The Act applies to records in the custody or under the control of a *public body* (subsection 3(1)). Schedule 1 defines that term to cover provincial ministries, the agencies, boards and other bodies listed in Schedule 2, and local public bodies, which include local government, health care, social services and educational bodies and the governing bodies of professions or occupations listed in Schedule 3. The privacy part reaches contractors directly: Part 3 applies to the employees and associates of a *service provider* (subsection 3(2)), and the Part 5.1 privacy offences apply to service providers and their employees and associates. Subsection 3(3) excludes specified records from the whole Act, among them court records, judicial records, records of officers of the Legislature, examination questions, post-secondary teaching and research materials, and records relating to an uncompleted prosecution. Subsections 3(4) to (4.1) re-apply listed privacy and offence provisions to some of those records, and subsection 3(5) excludes further records from Part 2 only. British Columbia's private-sector law, the Personal Information Protection Act, excludes a public body from its definition of *organization* and is treated in the Canadian privacy annex.

**Purpose, application and definitions.**

| Freedom of Information and Protection of Privacy Act text (quoted) | Provision |
| --- | --- |
| "The purposes of this Act are to make public bodies more accountable to the public and to protect personal privacy by (a) giving the public a right of access to records, (b) giving individuals a right of access to, and a right to request correction of, personal information about themselves, (c) specifying limited exceptions to the right of access, (d) preventing the unauthorized collection, use or disclosure of personal information by public bodies, and (e) providing for an independent review of decisions made under this Act." | Subsection 2(1) |
| "Subject to subsections (3) to (5), this Act applies to all records in the custody or under the control of a public body, including court administration records." | Subsection 3(1) |
| "Part 3 applies (a) to all employees, officers and directors of a public body, and (b) in the case of an employee that is a service provider, to all employees and associates of the service provider." | Subsection 3(2) |
| "If a provision of this Act is inconsistent or in conflict with a provision of another Act, this Act prevails unless the other Act expressly provides that it, or a provision of it, applies despite this Act." | Subsection 3(7) |
| "means (a) a ministry of the government of British Columbia, including, for certainty, the Office of the Premier, (b) an agency, board, commission, corporation, office or other body designated in, or added by regulation to, Schedule 2, or (c) a local public body but does not include (d) the office of a person who is a member or officer of the Legislative Assembly, or (e) the Court of Appeal, Supreme Court or Provincial Court" | Schedule 1, definition of *public body* |
| "means (a) a local government body, (b) a health care body, (b.1) a social services body, (c) an educational body, or (d) a governing body of a profession or occupation, if the governing body is designated in, or added by regulation to, Schedule 3" | Schedule 1, definition of *local public body* |
| "in relation to a public body, means (a) if the public body is a ministry or office of the government of British Columbia, the member of the Executive Council who presides over it, (b) if the public body is designated in, or added by regulation to, Schedule 2, the person designated as the head of that public body in that Schedule or by regulation, and (c) in any other case, the person or group of persons designated under section 77 as the head of the public body" | Schedule 1, definition of *head* |
| "means a person retained under a contract to perform services for a public body" | Schedule 1, definition of *service provider* |
| "in relation to a public body, includes (a) a volunteer, and (b) a service provider" | Schedule 1, definition of *employee* |
| "means recorded information about an identifiable individual other than contact information" | Schedule 1, definition of *personal information* |
| "does not include a holiday or a Saturday" | Schedule 1, definition of *day* |

The Act's periods (the 30-day response period, the 20-day transfer period and the others below) count days as Schedule 1 defines them, so they are not calendar-day periods; the adopter confirms what counts as a holiday before computing a deadline.

**Access requests, response periods, extensions, transfers and fees.**

| Freedom of Information and Protection of Privacy Act text (quoted) | Provision |
| --- | --- |
| "Subject to subsections (2) and (3), an applicant who makes a request under section 5 has a right of access to a record in the custody or under the control of a public body, including a record containing personal information about the applicant." | Subsection 4(1) |
| "The right of access to a record does not extend to information that is excepted from disclosure under Division 2 of this Part, but if that information can reasonably be severed from a record, an applicant has a right of access to the remainder of the record." | Subsection 4(2) |
| "The right of access to a record is subject to the payment of fees, if any, required under section 75." | Subsection 4(3) |
| "To obtain access to a record, the applicant must make a written request that (a) provides enough detail to enable an experienced employee of the public body, with a reasonable effort, to identify the record sought, (b) provides written proof of the authority of the applicant to make the request, if the applicant is acting on behalf of another person in accordance with the regulations, and (c) is submitted to the public body that the applicant believes has custody or control of the record." | Subsection 5(1) |
| "The head of a public body must make every reasonable effort to assist applicants and to respond without delay to each applicant openly, accurately and completely." | Subsection 6(1) |
| "Moreover, the head of a public body must create for an applicant a record to which section 4 gives a right of access if (a) the record can be created from a machine readable record in the custody or under the control of the public body using its normal computer hardware and software and technical expertise, and (b) creating the record would not unreasonably interfere with the operations of the public body." | Subsection 6(2) |
| "Subject to this section and sections 23 and 24 (1), the head of a public body must respond not later than 30 days after receiving a request described in section 5 (1)." | Subsection 7(1) |
| "In a response under section 7, the head of the public body must tell the applicant (a) whether or not the applicant is entitled to access to the record or to part of the record, (b) if the applicant is entitled to access, where, when and how access will be given, and (c) if access to the record or to part of the record is refused, (i) the reasons for the refusal and the provision of this Act on which the refusal is based, (ii) the contact information of an officer or employee of the public body who can answer the applicant's questions about the refusal, and (iii) that the applicant may ask for a review under section 53 or 63." | Subsection 8(1) |
| "The head of a public body may extend the time for responding to a request for up to 30 days if one or more of the following apply: (a) the applicant does not give enough detail to enable the public body to identify a requested record; (b) a large number of records are requested or must be searched and meeting the time limit would unreasonably interfere with the operations of the public body; (c) more time is needed to consult with a third party or other public body before the head can decide whether or not to give the applicant access to a requested record." | Subsection 10(1) (paragraph (d) is repealed) |
| "If an applicant consents in the prescribed manner to an extension, the head of a public body may extend the time for responding to the applicant's request by the period to which the applicant has consented." | Subsection 10(1.1) |
| "In addition to the authority under subsections (1) and (1.1), with the permission of the commissioner, the head of a public body may extend the time for responding to a request as follows: (a) if one or more of the circumstances described in subsection (1) (a) to (c) apply, for a period of longer than the 30 days permitted under that subsection; (b) if the commissioner otherwise considers that it is fair and reasonable to do so, as the commissioner considers appropriate." | Subsection 10(2) |
| "If the time for responding to a request is extended under this section, the head of the public body must tell the applicant (a) the reason for the extension, (b) when a response can be expected, and (c) in the case of an extension under subsection (1) (a) to (c), that the applicant may complain about the extension under section 42 (2) (b) or 60 (1) (a)." | Subsection 10(3) |
| "Within 20 days after a request for access to a record is received by a public body, the head of the public body may transfer the request and, if necessary, the record to another public body if (a) the head of the public body is satisfied that the request meets the requirements of section 5 (1), and (b) one or more of the following applies: (i) the record was produced by or for the other public body; (ii) the other public body was the first to obtain the record; (iii) the record is in the custody or under the control of the other public body." | Subsection 11(1) |
| "If a request is transferred under subsection (1), the head of the public body who transferred the request must notify the applicant of the transfer." | Subsection 11(2) |
| "If the head of the public body to which a request is transferred under subsection (1) is satisfied that the request meets the requirements of section 5 (1) (a) and (b), the head of the public body must respond to the applicant (a) in accordance with section 8, and (b) not later than 30 days after the request is received by that public body, unless this time limit is extended under section 10." | Subsection 11(3) |
| "The head of a public body may require an applicant who makes a request under section 5 to pay to the public body the following: (a) a prescribed application fee; (b) prescribed fees for the following services: (i) locating and retrieving the record; (ii) producing the record; (iii) preparing the record for disclosure, except for time spent severing information from the record; (iv) shipping and handling the record; (v) providing a copy of the record." | Subsection 75(1) (the fee amounts are prescribed by regulation and are not stated in this annex) |
| "Subsection (1) (b) (i) does not apply to the first 3 hours spent on a request." | Subsection 75(2) |
| "Subsection (1) does not apply to a request for the applicant's own personal information." | Subsection 75(3) |
| "If an applicant is required to pay fees for services under subsection (1) (b), the head of the public body (a) must give the applicant a written estimate of the total fees before providing the services, and (b) may require the applicant to pay a deposit in an amount set by the head of the public body." | Subsection 75(4) |
| "If the head of a public body receives an applicant's written request to excuse payment of all or part of the fees required under subsection (1) (b), the head of the public body may excuse payment, if, in the head of the public body's opinion, (a) the applicant cannot afford the payment or for any other reason it is fair to excuse payment, or (b) the record relates to a matter of public interest, including the environment or public health or safety." | Subsection 75(5) |
| "The head of a public body must respond to a request under subsection (5) in writing and within 20 days after receiving the request." | Subsection 75(6) |

**Exceptions.** The following navigation descriptions are editorial summaries of the exception provisions in Part 2, Division 2. They identify subject matter only and are not grounds for withholding; the provision's full conditions, exceptions and discretion govern.

| Exception subject matter (editorial summary) | Provision |
| --- | --- |
| Cabinet and local public body confidences; policy advice or recommendations; legal advice | Sections 12 to 14 |
| Law enforcement; intergovernmental relations or negotiations; judicial comments on legislation or policy | Sections 15 to 16.1 |
| Financial or economic interests of a public body; conservation of heritage sites; interests of an Indigenous people | Sections 17 to 18.1 |
| Individual or public safety; information to be published or released within 60 days | Sections 19 and 20 |
| Business interests of a third party; personal privacy; information relating to abortion services | Sections 21 to 22.1 |

As an editorial reading of the verbs: subsection 12(1) and sections 18.1, 21, 22 and 22.1 are framed as refusals the head "must" make. The other exceptions are framed as refusals the head "may" make, several of them with carve-outs the head "must not" refuse (for example subsections 13(2), 15(3) and (4), and 17(3)). Subsection 16(2) adds a consent requirement before information described in subsection 16(1) is disclosed.

| Freedom of Information and Protection of Privacy Act text (quoted) | Provision |
| --- | --- |
| "The head of a public body must refuse to disclose to an applicant information that would reveal the substance of deliberations of the Executive Council or any of its committees, including any advice, recommendations, policy considerations or draft legislation or regulations submitted or prepared for submission to the Executive Council or any of its committees." | Subsection 12(1) (subject to the exceptions in subsection 12(2)) |
| "The head of a public body must refuse to disclose information if the disclosure could reasonably be expected to harm the rights of an Indigenous people to maintain, control, protect or develop any of the following with respect to the Indigenous people: (a) cultural heritage; (b) traditional knowledge; (c) traditional cultural expressions; (d) manifestations of sciences, technologies or cultures." | Subsection 18.1(1) (subject to consent under subsection 18.1(2)) |
| "The head of a public body must refuse to disclose to an applicant information (a) that would reveal (i) trade secrets of a third party, or (ii) commercial, financial, labour relations, scientific or technical information of or about a third party, (b) that is supplied, implicitly or explicitly, in confidence, and (c) the disclosure of which could reasonably be expected to (i) harm significantly the competitive position or interfere significantly with the negotiating position of the third party, (ii) result in similar information no longer being supplied to the public body when it is in the public interest that similar information continue to be supplied, (iii) result in undue financial loss or gain to any person or organization, or (iv) reveal information supplied to, or the report of, an arbitrator, mediator, labour relations officer or other person or body appointed to resolve or inquire into a labour relations dispute." | Subsection 21(1) (subject to subsection 21(3)) |
| "The head of a public body must refuse to disclose to an applicant information that was obtained on a tax return or gathered for the purpose of determining tax liability or collecting a tax." | Subsection 21(2) (subject to subsection 21(3)) |
| "The head of a public body must refuse to disclose personal information to an applicant if the disclosure would be an unreasonable invasion of a third party's personal privacy." | Subsection 22(1) (the relevant circumstances, presumptions and non-invasions are in subsections 22(2) to (4)) |
| "The head of a public body must refuse to disclose to an applicant information that relates to the provision of abortion services." | Subsection 22.1(2) (subject to subsection 22.1(3)) |

**Public interest paramount.**

| Freedom of Information and Protection of Privacy Act text (quoted) | Provision |
| --- | --- |
| "Whether or not a request for access is made, the head of a public body must, without delay, disclose to the public, to an affected group of people or to an applicant, information (a) about a risk of significant harm to the environment or to the health or safety of the public or a group of people, or (b) the disclosure of which is, for any other reason, clearly in the public interest." | Subsection 25(1) (before disclosing, notice to third parties and the commissioner under subsections 25(3) and (4)) |
| "Subsection (1) applies despite any other provision of this Act." | Subsection 25(2) |

**Protection of privacy: collection, accuracy, correction, protection, retention, use and disclosure.**

| Freedom of Information and Protection of Privacy Act text (quoted) | Provision |
| --- | --- |
| "An employee, officer or director of a public body or an employee or associate of a service provider must not collect, use or disclose personal information except as authorized by this Act." | Section 25.1 |
| "A public body may collect personal information only if (a) the collection of the information is expressly authorized under an Act, (b) the information is collected for the purposes of law enforcement, (c) the information relates directly to and is necessary for a program or activity of the public body," | Section 26, opening words and paragraphs (a) to (c); paragraphs (d) to (i) add further authorities |
| "A public body must collect personal information directly from the individual the information is about unless" | Subsection 27(1), opening words only; paragraphs (a) to (h) list the exceptions |
| "A public body must ensure that an individual from whom it collects personal information is told (a) the purpose for collecting it, (b) the legal authority for collecting it, and (c) the contact information of an officer or employee of the public body who can answer the individual's questions about the collection." | Subsection 27(2) (exceptions in subsection 27(3)) |
| "If (a) an individual's personal information is in the custody or under the control of a public body, and (b) the personal information will be used by or on behalf of the public body to make a decision that directly affects the individual, the public body must make every reasonable effort to ensure that the personal information is accurate and complete." | Section 28 |
| "An individual who believes there is an error or omission in personal information about the individual that is in the custody or under the control of a public body may request the head of the public body to correct the information." | Subsection 29(1) |
| "If no correction is made in response to a request under subsection (1), the head of the public body must annotate the information with the correction that was requested but not made." | Subsection 29(2) |
| "On correcting or annotating personal information under this section, the head of the public body must notify any other public body or any third party to whom that information has been disclosed during the one year period before the correction was requested." | Subsection 29(3) |
| "A public body must protect personal information in its custody or under its control by making reasonable security arrangements against such risks as unauthorized collection, use, disclosure or disposal." | Section 30 |
| "If an individual's personal information (a) is in the custody or under the control of a public body, and (b) is used by or on behalf of the public body to make a decision that directly affects the individual, the public body must ensure that the personal information is retained for at least one year after being used so that the affected individual has a reasonable opportunity to obtain access to that personal information." | Section 31 |
| "A public body may use personal information in its custody or under its control only (a) for the purpose for which the information was obtained or compiled, or for a use consistent with that purpose, (b) if the individual the information is about has identified the information and has consented, in the prescribed manner, to the use, or (c) for a purpose for which the information may be disclosed to the public body under section 33." | Section 32 |
| "A public body may disclose personal information in its custody or under its control only as permitted by subsections (2) to (9) or by section 33.3." | Subsection 33(1) |
| "A public body may disclose personal information outside of Canada only if the disclosure is in accordance with the regulations, if any, made by the minister responsible for this Act." | Section 33.1 |
| "For the purposes of section 32 (a) or 33 (2) (d) or (w), a use of personal information is consistent with the purpose for which the information was obtained or compiled if the use (a) has a reasonable and direct connection to that purpose, and (b) is necessary for performing the statutory duties of, or for operating a program or activity of, the public body that uses or discloses the information." | Section 34 |
| "The head of a public body must develop a privacy management program for the public body and must do so in accordance with the directions of the minister responsible for this Act." | Section 36.2 |
| "The head of a ministry must conduct a privacy impact assessment and must do so in accordance with the directions of the minister responsible for this Act." | Subsection 69(5) |
| "The head of a public body that is not a ministry must conduct a privacy impact assessment and must do so in accordance with the directions of the minister responsible for this Act." | Subsection 69(5.3) |

The disclosure authorities themselves are summarized here for navigation only (editorial summary):

| Disclosure subject matter (editorial summary) | Provision |
| --- | --- |
| Twenty-four listed circumstances, including disclosure under Part 2, with consent, for the original or a consistent purpose, under an enactment, treaty or agreement, to officers, employees or ministers for listed purposes, for legal advice and proceedings, payments and debts, audits, electronic-system maintenance, processing and metadata, social media engagement, and to an Indigenous governing entity | Subsection 33(2), paragraphs (a) to (x) |
| Compelling health or safety circumstances, domestic violence risk, contacting next of kin, law enforcement investigations, members of the Legislative Assembly, bargaining agents, archives, and research | Subsection 33(3), paragraphs (a) to (h) |
| Archival and historical disclosures, school board disclosures to museums and archives, law enforcement agencies, the Insurance Corporation of British Columbia, and identity and connected services providers | Subsections 33(4) to (11) |

**Privacy breach notification.**

| Freedom of Information and Protection of Privacy Act text (quoted) | Provision |
| --- | --- |
| "An employee, officer or director of a public body, or an employee or associate of a service provider, who knows that there has been an unauthorized disclosure of personal information that is in the custody or under the control of the public body must immediately notify the head of the public body." | Subsection 30.5(2) |
| "means the theft or loss, or the collection, use or disclosure that is not authorized by this Part, of personal information in the custody or under the control of a public body." | Subsection 36.3(1), definition of *privacy breach* |
| "Subject to subsection (5), if a privacy breach involving personal information in the custody or under the control of a public body occurs, the head of the public body must, without unreasonable delay, (a) notify an affected individual if the privacy breach could reasonably be expected to result in significant harm to the individual, including identity theft or significant (i) bodily harm, (ii) humiliation, (iii) damage to reputation or relationships, (iv) loss of employment, business or professional opportunities, (v) financial loss, (vi) negative impact on a credit record, or (vii) damage to, or loss of, property, and (b) notify the commissioner if the privacy breach could reasonably be expected to result in significant harm referred to in paragraph (a)." | Subsection 36.3(2) |
| "The head of a public body is not required to notify an affected individual under subsection (2) if notification could reasonably be expected to (a) result in immediate and grave harm to the individual's safety or physical or mental health, or (b) threaten another individual's safety or physical or mental health." | Subsection 36.3(3) |
| "If notified under subsection (2) (b), the commissioner may notify an affected individual." | Subsection 36.3(4) |
| "A notification under subsection (2) (a) or (b) must be made in the prescribed manner." | Subsection 36.3(5) (the prescribed manner is set by regulation and is not stated in this annex) |

**Information and Privacy Commissioner: oversight, complaints, reviews and orders.**

| Freedom of Information and Protection of Privacy Act text (quoted) | Provision |
| --- | --- |
| "In addition to the commissioner's powers and duties under Part 5 with respect to reviews, the commissioner is generally responsible for monitoring how this Act is administered to ensure that its purposes are achieved, and may" | Subsection 42(1), opening words; paragraphs (a) to (l) list the commissioner's powers, beginning with investigations and audits of compliance with the Act and the regulations |
| "Without limiting subsection (1), the commissioner may investigate and attempt to resolve complaints that (a) a duty imposed under this Act has not been performed, (b) an extension of time for responding to a request is not in accordance with section 10 (1) or (1.1), (c) a fee required under this Act is inappropriate, (d) a correction of personal information requested under section 29 (1) has been refused without justification, and (e) personal information has been collected, used or disclosed in contravention of Part 3 by (i) a public body or an employee, officer or director of a public body, or (ii) an employee or associate of a service provider." | Subsection 42(2) |
| "If the head of a public body asks, the commissioner may authorize the public body to disregard a request under section 5 or 29, including because (a) the request is frivolous or vexatious, (a.1) the behaviour of the applicant is abusive or malicious, (b) the request is for a record that has been disclosed to the applicant or that is accessible by the applicant from another source, (c) responding to the request would unreasonably interfere with the operations of (i) the public body, or (ii) the ministry of the minister responsible for this Act, or (d) the request is (i) an abuse of the right to make a request under section 5 or 29 because the request is repetitious or systematic, or (ii) excessively broad." | Section 43 |
| "A person who makes a request to the head of a public body, other than the commissioner or the registrar under the Lobbyists Transparency Act, for access to a record or for correction of personal information may ask the commissioner to review any decision, act or failure to act, other than to require an application fee, of the head that relates to that request, including any matter that could be the subject of a complaint under section 42 (2)." | Subsection 52(1) |
| "To ask for a review under this Division, a written request must be delivered to the commissioner." | Subsection 53(1) |
| "A request for a review of a decision of the head of a public body must be delivered within (a) 30 days after the person asking for the review is notified of the decision, or (b) a longer period allowed by the commissioner." | Subsection 53(2) |
| "The failure of the head of a public body to respond in time to a request for access to a record is to be treated as a decision to refuse access to the record, but the time limit in subsection (2) (a) for delivering a request for review does not apply." | Subsection 53(3) |
| "Subject to subsection (8), an inquiry into a matter under review must be completed within 90 days after receiving the request for the review, unless the commissioner (a) specifies a later date, and (b) notifies the following persons of the date specified under paragraph (a): (i) the person who made the request; (ii) the head of the public body concerned; (iii) any person given a copy of the request." | Subsection 56(6) (subject to subsections 56(7) and (8)) |
| "At an inquiry into a decision to refuse an applicant access to all or part of a record, it is up to the head of the public body to prove that the applicant has no right of access to the record or part." | Subsection 57(1) (the burden shifts for third-party personal information under subsection 57(2)) |
| "If the inquiry is into a decision of the head of a public body to give or to refuse to give access to all or part of a record, the commissioner must, by order, do one of the following: (a) require the head to give the applicant access to all or part of the record, if the commissioner determines that the head is not authorized or required to refuse access; (b) either confirm the decision of the head or require the head to reconsider it, if the commissioner determines that the head is authorized to refuse access; (c) require the head to refuse access to all or part of the record, if the commissioner determines that the head is required to refuse access." | Subsection 58(2) |
| "If the inquiry is into any other matter, the commissioner may, by order, do one or more of the following: (a) confirm that a duty imposed under this Act has been performed or require that a duty imposed under this Act be performed; (b) confirm or reduce the extension of a time limit under section 10 (1) or (1.1); (c) confirm, excuse or reduce a fee, or order a refund, in the appropriate circumstances, including if a time limit is not met; (d) confirm a decision not to correct personal information or specify how personal information is to be corrected; (e) require a public body or service provider to stop collecting, using or disclosing personal information in contravention of this Act, or confirm a decision of a public body or service provider to collect, use or disclose personal information; (f) require the head of a public body to destroy personal information collected in contravention of this Act." | Subsection 58(3) |
| "Subject to subsection (1.1), not later than 30 days after being given a copy of an order of the commissioner, the head of the public body concerned or the service provider to whom the order is directed, as applicable, must comply with the order unless an application for judicial review of the order is brought before that period ends." | Subsection 59(1) (a judicial review application stays the order under subsections 59(2) and (3)) |

This is the principal review route, not the complete procedure. Mediation (section 55), severing orders (section 54.1), the commissioner's investigation powers (sections 44 to 44.2), filing an order with the Supreme Court (section 59.01), and the adjudicator route for a request made to the commissioner as head of a public body (sections 60 to 65) are further provisions an adopter reads before relying on this summary.

**Offences under Part 5.1.**

| Freedom of Information and Protection of Privacy Act text (quoted) | Provision |
| --- | --- |
| "A person who wilfully does any of the following commits an offence: (a) makes a false statement to, or misleads or attempts to mislead, (i) the commissioner or anyone acting for or under the direction of the commissioner in the performance of duties or exercise of powers and functions under this Act, or (ii) an adjudicator or anyone acting for or under the direction of an adjudicator in the performance of duties or exercise of powers and functions under this Act; (b) obstructs (i) the commissioner or anyone acting for or under the direction of the commissioner in the performance of duties or exercise of powers and functions under this Act, or (ii) an adjudicator or anyone acting for or under the direction of the adjudicator in the performance of duties or exercise of powers and functions under this Act; (c) fails to comply with an order made by (i) the commissioner under section 54.1 or 58, or (ii) an adjudicator under section 65 (2)." | Section 65.2 |
| "A person who wilfully conceals, destroys or alters any record to avoid complying with a request for access to the record commits an offence." | Section 65.3 |
| "An individual, other than an individual who is a service provider or an employee or associate of a service provider, who wilfully does any of the following commits an offence: (a) collects personal information except as authorized by Part 3; (b) uses personal information except as authorized by Part 3; (c) discloses personal information except as authorized by Part 3; (d) fails to notify the head of a public body of unauthorized disclosure as required by Part 3." | Subsection 65.4(1) |
| "A service provider or an employee or associate of a service provider who does any of the following commits an offence: (a) collects personal information except as authorized by Part 3; (b) uses personal information except as authorized by Part 3; (c) discloses personal information except as authorized by Part 3; (d) fails to notify the head of a public body of unauthorized disclosure as required by Part 3; (e) dismisses, suspends, demotes, disciplines, harasses or otherwise disadvantages an employee, or denies the employee a benefit, because the employee has done, or the employer believes that the employee will do, anything described in section 30.3 (b) to (d)." | Subsection 65.4(2) |
| "A service provider commits an offence if an employee or associate of the service provider commits any of the offences under subsection (2)." | Subsection 65.4(3) |
| "It is a defence to a charge under subsections (2) and (3) if the person charged demonstrates that the person exercised due diligence to avoid committing the offence." | Subsection 65.4(4) |
| "If a corporation commits an offence under section 65.3 or 65.4, an officer, director or agent of the corporation who authorizes, permits or acquiesces in the commission of the offence also commits an offence, whether or not the corporation is prosecuted for the offence." | Section 65.5 |
| "A person who commits an offence under section 65.2 is liable on conviction to a fine of up to $50 000." | Subsection 65.6(1) |
| "A person who commits an offence under section 65.3 or 65.4 is liable on conviction, (a) in the case of an individual, other than an individual who is a service provider, to a fine of up to $50 000, (b) subject to paragraph (c), in the case of a service provider, including a partnership that or an individual who is a service provider, to a fine of up to $50 000, and (c) in the case of a corporation, to a fine of up to $500 000." | Subsection 65.6(2) |
| "The time limit for laying an information to commence a prosecution for an offence under sections 65.3 and 65.4 is (a) one year after the date on which the act or omission that is alleged to constitute the offence occurred, or (b) if the minister responsible for this Act issues a certificate described in subsection (2), one year after the date on which the minister learned of the act or omission referred to in paragraph (a) of this subsection." | Subsection 65.7(1) |

Provisions not carried in this baseline include:
- the suspensions of the response period for commissioner applications, fees and reviews (subsections 7(3) to (7));
- how access is given (section 9) and the refusal to confirm or deny the existence of a record (subsection 8(2));
- the third-party notice procedure and its clocks (sections 23 and 24);
- the record-age limits on several exceptions (for example subsections 12(2), 13(3), 16(3) and 21(3));
- the further collection authorities in section 26 and the direct-collection exceptions in subsection 27(1);
- whistle-blower protection (section 30.3) and data-linking programs (section 36.1);
- personal information directories and information-sharing agreements (section 69);
- records available without request (sections 70 to 71.1);
- the regulations that prescribe fees, consent, notification and disclosure outside Canada;
- the minister's directions on privacy management programs and privacy impact assessments.

### Ontario: municipal institutions

This section gives the duties of Ontario's municipal institutions that started on 1 January 2027 under the **Municipal Freedom of Information and Protection of Privacy Act** (MFIPPA; R.S.O. 1990, c. M.56). Schedule 11 to the Plan to Protect Ontario Act (Budget Measures), 2026 (S.O. 2026, c. 2) added them. The section does not set out the whole Act.

**Source and reading date.** The library's reference copy of the Act was read on 1 January 2027. It holds the e-Laws consolidation for the period from 1 July 2026, and its text was extracted on 27 September 2026. It therefore still prints the new provisions as notes that begin "On January 1, 2027", and it gives the same date in the list of amendments under each section. The copy was not compared with e-Laws on the reading day. An adopter checks there that nothing has changed since, and reads each provision in full. The text below is a paraphrase. MFIPPA has no row in the [Canonical Citations Register](../../governance/register-canonical-citations.md) yet.

**Who is bound.** MFIPPA binds each *institution* (subsection 2(1)):

- a municipality;
- a school board, municipal service board, city board, transit commission, public library board, board of health, police service board, conservation authority, district social services administration board, local services board, planning board, local roads board, police village, or joint committee of management or joint board of management established under the Municipal Act, 2001, the City of Toronto Act, 2006, or a predecessor of those Acts;
- any other body that the regulations designate as an institution.

Any other body counts as part of the municipality if all of its members or officers are appointed or chosen by or under the authority of the council (subsection 2(3)).

Most of the duties rest on the *head* of the institution. The council of a municipality may name one of its members or a committee of the council as head, by by-law. Without this, the council itself is the head. In any other institution, the elected or appointed members may name one of them or a committee in writing. Without this, they are the head together (section 3). The head may pass on a duty, in writing, to an officer of the institution or of another institution (subsection 49(1)).

**What is outside.** Part II, which holds all the duties below except the annual report and the ban in section 48, does not apply to personal information kept to create a record that is open to the general public (section 27). Section 52 takes some records out of the whole Act, for example many records on labour relations.

**Duties since 1 January 2027.** "Sched. 11" in the third column means S.O. 2026, c. 2, Sched. 11. The fourth column is not part of the law: it shows where this library already has a control.

| What the law asks | MFIPPA | In force since, and by which amendment | Control in this library |
| --- | --- | --- | --- |
| Before the institution collects personal information, the head ensures that a written privacy impact assessment is prepared, unless the regulations provide otherwise. Its content is listed below the table | Subsection 28(3) | 1 January 2027; Sched. 11, s. 9(2) | [DPIA Template](../../privacy/template-dpia.md), rows O1 and O2 of Section 1, and Section 3; [Privacy Impact and Cross-Border Transfer Procedure](../../privacy/procedure-privacy-impact-and-cross-border-transfer.md), Steps 1 to 3 |
| The head ensures that the steps named in the assessment against theft, loss, and unauthorized use or disclosure are put in place before the collection or, where that is not possible, within a reasonable time after it | Subsection 28(4) | 1 January 2027; Sched. 11, s. 9(2) | The same procedure, Step 4; the same template, Section 3.4 |
| Before a significant change to the purpose for which the information is used or disclosed, the head updates the assessment and puts any additional steps in place, unless the regulations provide otherwise | Subsection 28(5) | 1 January 2027; Sched. 11, s. 9(2) | The same procedure, Steps 1 and 7 |
| On request, the head gives the Commissioner access to an assessment or its update, or a copy | Subsection 28(6) | 1 January 2027; Sched. 11, s. 9(2) | In part: Step 6 of the same procedure keeps the assessment. No page sets how it is handed over |
| The head takes steps that are reasonable in the circumstances to protect personal information in the custody or under the control of the institution against theft, loss, and unauthorized use or disclosure, and the records that hold it against unauthorized copying, modification, or disposal. This also covers personal information that is not recorded | Subsections 30(5) and 28(1) | 1 January 2027; Sched. 11, ss. 10 and 9(1) | [Information Security Policy](../../security/policy-information-security.md), section 4.7; [Data Classification and Handling Standard](../../security/standard-data-classification-and-handling.md) |
| The head reports to the Commissioner any theft, loss, or unauthorized use or disclosure of personal information in the custody or under the control of the institution if it is reasonable in the circumstances to believe that there is a real risk of significant harm to an individual, or if other prescribed circumstances exist. The report is due as soon as feasible after the head determines that the event has occurred, with the prescribed information and in the prescribed form and manner | Subsections 30.1(1) and (2) | 1 January 2027; Sched. 11, s. 11 | [Data Protection and Privacy Breach Response Procedure](../../privacy/procedure-data-protection-and-privacy-breach-response.md), sections 2.3, 6.2, and 7.1 |
| On the same test and within the same time, the head notifies the individual, unless another law prohibits it. The notice says that the individual may complain to the Commissioner. It also holds any other prescribed information, in the prescribed form and manner | Subsections 30.1(3) and (4) | 1 January 2027; Sched. 11, s. 11 | The same procedure, sections 6.2 and 7.2 (item 7) |
| The head keeps a record of every event reported to the Commissioner, in line with any prescribed requirements | Subsection 30.1(8) | 1 January 2027; Sched. 11, s. 11 | The same procedure, section 9.1, which asks for more: every suspected or confirmed breach, reported or not |
| On request, the head gives the Commissioner access to this record, or a copy | Subsection 30.1(9) | 1 January 2027; Sched. 11, s. 11 | The same procedure, section 9.1: the register is available for regulatory inspection |
| The head provides the Commissioner with an annual report on the previous calendar year | Subsection 26(1) | 1 January 2027 for this wording; Sched. 11, s. 8(1). The duty to make an annual report is older; the copy does not show when it began | None |
| The annual report also gives the number of thefts, losses, or unauthorized uses or disclosures recorded under subsection 30.1(8) | Clause 26(2)(c.1) | 1 January 2027; Sched. 11, s. 8(2) | In part: the breach register in section 9.1 of the breach procedure holds the data. No page asks for the count |
| The annual report is provided by the date that the Commissioner specifies, if any, and in the form and manner that the Commissioner may specify | Subsection 26(5) | 1 January 2027; Sched. 11, s. 8(4) | None |
| When the Commissioner reviews the information practices of the institution, the head and all officers, employees, consultants, and agents cooperate and help, also by using any data system to produce a record that the Commissioner requires, in readable form | Subsection 38.1(5) | 1 January 2027; Sched. 11, s. 15 | In part: the [Privacy Management Programme Charter](../../privacy/charter-privacy-management-programme.md) makes the Data Protection Officer the contact point for authorities. No page puts the duty on all staff, consultants, and agents |
| In such a review, the institution produces the relevant information and records that the Commissioner requires. The head carries out an order of the Commissioner, for example to stop or change a practice | Subsections 38.1(6) and (7) | 1 January 2027; Sched. 11, s. 15 | None |
| Nobody wilfully collects or uses personal information in contravention of the Act. The ban on wilful disclosure is older. Breaking the ban is an offence, with a fine of up to $5,000 (subsection 48(2)) | Clause 48(1)(a) | 1 January 2027 for collection and use; Sched. 11, s. 20(1) | [Privacy and Data Governance Policy](../../privacy/policy-privacy-and-data-governance.md), section 4.1 |

**Content of the assessment (subsection 28(3)).** The written assessment states, for the personal information that the institution intends to collect:

1. the purpose of the collection, use, and disclosure, as applicable, and why the information is necessary for it;
2. the legal authority for the collection, use, and disclosure;
3. the types of personal information and, for each type, how it is to be used or disclosed;
4. the sources of the information;
5. the position titles of the officers, employees, consultants, or agents who will have access;
6. any limitations or restrictions on the collection, use, or disclosure;
7. how long the institution would keep the information, in line with subsection 30(1);
8. the administrative, technical, and physical safeguards and practices under subsection 30(5), and a summary of the risks to individuals in the event of a theft, loss, or unauthorized use or disclosure;
9. the steps to prevent such an event or make it less likely, and to mitigate the risks to individuals if it happens;
10. any other information that the regulations prescribe.

**Real risk of significant harm, and time limit for complaints (subsections 30.1(5) to (7) and (10)).** Significant harm includes bodily harm, humiliation, damage to reputation or relationships, loss of employment or of business or professional opportunities, financial loss, identity theft, negative effects on the credit record, and damage to or loss of property. The factors for a real risk include how sensitive the information is, how probable its misuse is, whether the individual could take steps to reduce the risk or mitigate the harm, and what the Commissioner has said on the subject. The regulations may add factors. An individual who complains does so in writing, within one year after the matter came, or should reasonably have come, to their attention, whichever is shorter. The Commissioner may accept a later complaint in the two cases of subsection 30.1(6).

**Other changes of the same day.** These are not duties of the institution, but they bear on them:

- The Act defines *information practices*: how an institution handles personal information and which safeguards it maintains (subsection 2(1); Sched. 11, s. 1(1)).
- The Commissioner may review these practices after a complaint about a breach, or with other reason to believe that Part II is not being complied with. The Commissioner may first try to resolve the matter informally, or decide not to review (subsections 38.1(1) to (4); Sched. 11, s. 15).
- Anyone with reasonable grounds to believe that an institution has contravened the Act or the regulations, or is about to, may tell the Commissioner and ask for confidentiality. The Commissioner keeps the person's identity confidential where the Commissioner has assured this (section 45.1; Sched. 11, s. 18). In this library, the [Whistleblower and Incident Reporting Procedure](../../governance/procedure-whistleblower-and-incident-reporting.md) leaves the way to an external regulator open at any time (section 1).
- Regulations may govern the assessments, add to their content, and say when no assessment or update is required (clause 47(1)(b.1); Sched. 11, s. 19).

Other parts of Schedule 11 started earlier, on 1 July 2026. Most of them concern requests for access, for example time limits in business days (section 19) and estimates of fees (section 45). They are not set out here.

**Provincial institutions, for comparison.** Ontario's provincial institutions have matching duties under another Act, the Freedom of Information and Protection of Privacy Act (FIPPA; R.S.O. 1990, c. F.31), and had them earlier. Schedule 2 to the Strengthening Cyber Security and Building Trust in the Public Sector Act, 2024 (Bill 194; S.O. 2024, c. 24) added them to FIPPA. It did not change MFIPPA. The dates are those in the notes of the library's copy of FIPPA:

| Subject | FIPPA | In force since | MFIPPA |
| --- | --- | --- | --- |
| Privacy impact assessment, steps, update, copy to the Commissioner | Subsections 38(3) to (6) | 1 July 2025 | Subsections 28(3) to (6) |
| Reasonable protection | Subsection 40(5) | 1 July 2025 | Subsection 30(5) |
| Breach report, notice, and record | Section 40.1 | 1 July 2025 | Section 30.1 |
| Number of breaches in the annual report | Clause 34(2)(c.1) | 1 July 2025 | Clause 26(2)(c.1) |
| Annual report: previous calendar year, date, and form | Subsections 34(1) and (5) | 29 January 2025 | Subsections 26(1) and (5) |
| Review by the Commissioner | Section 49.0.1 | 1 July 2025 | Section 38.1 |
| Confidential notice of a contravention | Section 57.1 | 29 January 2025 | Section 45.1 |
| Ban on wilful collection and use | Clause 61(1)(a) | 1 July 2025 | Clause 48(1)(a) |

Schedule 1 to the same Act of 2024, the Enhancing Digital Security and Trust Act, 2024, does reach municipal institutions: its definition of *public sector entity* includes an institution under MFIPPA (its subsection 1(1)). For its rules on artificial intelligence, see the [Canada AI annex](../../ai/jurisdictions/annex-ai-canada.md).

**What the text leaves open.**

- **Regulations.** The Act leaves much to regulations: the content, form, and manner of the report and the notice, other circumstances that require them, further factors for the risk, requirements for the record, further content of the assessment, and cases without one. No regulation under MFIPPA is held in the library's reference copies, so this section cannot say whether one on these points exists. <!-- ref-absence: regulation under the Municipal Freedom of Information and Protection of Privacy Act -->
- **Collections that began earlier.** The Act has no transitional rule for a collection that began before 1 January 2027, or for a breach from before that day. It does have such rules for access requests (subsections 18(6), 19(3), and 21(12)).
- **First count of breaches.** The annual report covers the previous calendar year, but the record that it counts exists by law only since 1 January 2027. The Act does not say what a report on 2026 gives on this point.
- **Terms without a measure.** The Act does not define "significant change", "within a reasonable time", or "as soon as feasible", and sets no number of hours or days for them. It also does not say how long the assessment and the record are kept. The library's own periods are in the [Data Retention Schedule](../../governance/register-data-retention-schedule.md).
- **A cross-reference.** Subsection 38.1(8) limits what the Commissioner may order "under subsection (5)", but the orders are in subsection (7). FIPPA has the same wording in subsection 49.0.1(8).

**What the library advises.** The law does not ask for these points:

- Look for regulations under MFIPPA on e-Laws, and ask the Commissioner for the current forms, before the first breach has to be reported.
- Assess collections that already run, beginning with the most sensitive information, and not only new ones.
- Note the day and hour at which the head determines that a breach has occurred. The report and the notice are due as soon as feasible after that.
- Mark in the breach register which breaches were reported to the Commissioner. Their number goes into the annual report.
- Write the duty to help in a review into contracts with consultants and agents.
- Put in writing who acts for the head on assessments, breach reports, and the annual report.

---

## Domain cluster 6: health-information privacy

This section is scoped to the health-information privacy layer across all provinces and territories. The inventory is to record the applicable primary in each jurisdiction without assuming that every jurisdiction uses the same statutory model or has a standalone health-information statute.

| Coverage area | Required treatment |
| --- | --- |
| Health-information custodians, trustees, and public health bodies | Resolve the exact statutory terms and scope per jurisdiction |
| Health-information service providers and contractors | Separate direct statutory duties from contractual flow-down |
| Collection, use, disclosure, safeguarding, access, correction, retention, and disposal | Add only source-supported requirements and clocks |
| Health-information systems and repositories | Distinguish generally applicable health-information law from narrower electronic-health legislation |
| Interaction with general public-sector privacy law | State the source-specific precedence, exclusion, or concurrent-application rule |
| Jurisdictions without a verified standalone primary | Record the general-law carrier or remaining source gap explicitly |

Health-information rows remain source-gated until the exact official title, identifier, current consolidation, effective status, and publisher provenance are held and verified.

---

## Relationship to the Canadian AI and privacy annexes

- [`ai/jurisdictions/annex-ai-canada.md`](../../ai/jurisdictions/annex-ai-canada.md) remains the consolidating per-regime view of Canadian AI governance. This annex supplies the federal, provincial, territorial, municipal, contractor, and FRFI public-sector applicability paths.
- [`privacy/jurisdictions/annex-privacy-canada.md`](../../privacy/jurisdictions/annex-privacy-canada.md) remains the consolidating Canadian privacy annex, including the federal private-sector layer. This annex supplies the dedicated federal and sub-national public-sector and health-information carrier.
- Where the same source is relevant to more than one annex, each annex cross-references the same canonical citation and relationship node. It does not create a second source identity.
- Where operational procedures are maintained elsewhere in the library, this annex provides applicability and mapping rather than duplicating the procedure.

---

## Library gaps requiring additional documentation

1. **Provincial, territorial and municipal public-records request workflows** with jurisdiction-specific clocks, extensions, exemptions, review routes, and disclosure logs (the federal access-to-information baseline is carried in domain cluster 4 and the British Columbia Freedom of Information and Protection of Privacy Act baseline in domain cluster 5; the other provinces and the territories, including their separate municipal or local-authority instruments, are not yet carried).
2. **Complete municipal and local-authority source inventory** for jurisdictions whose local bodies are governed separately.
3. **National health-information privacy inventory** with an explicit carrier for every province and territory.
4. **Public-sector contractor clause set** covering government records, privacy, security, access support, retention, return, and destruction.
5. **Current-source acquisition and reconfirmation workflow** for publisher sites that block automated retrieval.
6. **Source-specific control mappings** for each fit authority, with no inference of implementation or compliance.
7. **Canadian authority coverage register** retaining no-fit, duplicate, draft, historical, superseded, and source-gated evidence.
8. **British Columbia FOIPPA subordinate instruments** (the regulations prescribing fees, the manner of consent and of privacy breach notification, and conditions for disclosure outside Canada, and the minister's directions on privacy management programs and privacy impact assessments), which the British Columbia baseline refers to but which are not held. <!-- ref-absence: Freedom of Information and Protection of Privacy Regulation | B.C. Reg. 155/2012 | FOIPPA subordinate instrument | Privacy Management Program Direction | Privacy Impact Assessment Direction -->
9. **Federal security and cyber sources referred to but not carried**, listed at the end of the federal security and cyber baseline in domain cluster 3: the Standard on Security Event Reporting, the ITSG-33 control catalogue and profiles, ITSP.40.111, ITSP.40.062, ITSP.30.031, ITSB-96, ITSM.50.062, the GC Cloud Security Risk Management Approach and Procedures, and the Directive on Service and Digital; and the Standard on Identity and Credential Assurance, Appendix A of the held Directive on Identity Management, in accordance with which that Directive applies identity and credential assurance levels (4.1.6) and to which Directive on Security Management B.2.3.1 refers. Each of these is not held in the reference base. <!-- ref-absence: Standard on Security Event Reporting | ITSG-33 Annex 3A | ITSG-33 Annex 4A | ITSP.40.111 | ITSP.40.062 | ITSP.30.031 | ITSB-96 | ITSM.50.062 | Cloud Security Risk Management Approach | Directive on Service and Digital | Standard on Identity and Credential Assurance -->
10. **Currency confirmation for the federal security and cyber baseline**, so that each source can receive a Canonical Citations Register row: the upstream status and date of each source, including ITSG-33 Annex 1 (held text dated November 2012), Appendix J (held text in effect 1 July 2019), ITSP.50.103 Annex B (held control table headed 31 May 2019) and ITSAP.40.003 (held text dated January 2026), and the commencement of Part 2 of S.C. 2026, c. 9.
11. **Ontario: regulations under MFIPPA and Canonical Citations Register rows**: the regulations to which the section on Ontario's municipal institutions in domain cluster 5 refers, and, after a check on e-Laws, a register row for MFIPPA and one for FIPPA.

---

## Framework alignment

Source-specific framework mappings are populated only after the relevant domain cluster passes reference, claim-fit, and matrix-fit review. Domain cluster 3 now carries a source baseline for federal security and cyber sources; it records force and pinpoints, and is not yet a control mapping.

When those mappings are added, each authority cluster follows the mapping discipline set out in its own section above: federal AI-governance sources are mapped to the AI-governance documents without collapsing their force; OSFI sources are mapped only in the federally-regulated-financial-institution context; federal security, cloud, identity, and digital-service sources are mapped with their supersession relationships preserved; federal access and privacy sources keep public-sector and private-sector applicability contexts separate; provincial, territorial, municipal, and health-information law is mapped only from held current official consolidations; and historical, draft, duplicate, and no-fit sources retain disposition evidence without an active compliance mapping.

---

## Limitations

This annex is a CC BY-SA 4.0 navigation and control-mapping aid. It is not legal advice, a legal opinion, compliance certification, or evidence that an adopting entity has implemented, satisfied, or complied with a Canadian authority.

Canadian public-sector applicability depends on the entity, activity, record, system, jurisdiction, sector, statutory definitions, contractual role, and current source text. Contractor status, public funding, or work for a public body does not by itself establish that every public-sector requirement applies directly.

This foundation does not replace a jurisdiction-specific freedom-of-information workflow, privacy request workflow, health-information workflow, records schedule, security authorization, procurement process, or contractual analysis. Adopting entities obtain jurisdiction-specific legal advice and verify current official sources before reliance.

Draft, future-effective, historical, superseded, incomplete, or source-gated materials remain labelled as such. A citation, relationship, or mapping does not establish implementation, effectiveness, sufficiency, conformity, or compliance.

---

**End of Document**
