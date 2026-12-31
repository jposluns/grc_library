# Changelog

This file records the GRC Library's changes as weekly summaries only, one section per ISO week that had changes, newest first (weeks are counted in UTC); a week's summary is written once that week has ended, and summaries older than three months may be grouped by month. The library as a whole is versioned by Calendar Versioning (CalVer).

## Week of 2026-12-21

- US and Canadian AI law: the Colorado page was rewritten and now sets out Senate Bill 24-205 until 31 December 2026, Senate Bill 26-189 for decisions from 1 January 2027, the adopted rules, and the separate acts on conversational AI and on AI in psychotherapy. The Canada page adds Ontario's duty to disclose the use of AI in job postings (employers with 25 or more employees, in force since 1 January 2026), more steps of the federal Directive on Automated Decision-Making, and duties in Quebec and Alberta.
- South Korea and Australia: the page on South Korea's AI Basic Act was rewritten from the Korean texts and covers labels on generative AI output, the Enforcement Decree, the domestic representative and fines. The Australia privacy page now covers all 13 Australian Privacy Principles, the 30 days for assessing a suspected data breach, the penalties, and the duty to be open about automated decisions, in force since 10 December 2026.
- EU AI Act: the EU AI page now says that the bans on AI that makes intimate images without consent or child sexual abuse material do not always need intent, and it lists the duties of each role more fully. The AI Compliance Policy adds the duties of model providers under Article 53, who must register a system, section 12.1 of Quebec's private-sector privacy act, and more US state acts.
- Encryption: rule 4.7.2 of the Information Security Policy now requires encryption of stored data of every classification except Public, and of all data in transit. The Developer Security Requirements set AES-256-GCM for stored data, with AES-256 in XTS mode only for whole disks and volumes and KW or KWP mode for wrapping keys.
- Sources and reading guide: many rows of the Canonical Citations Register were checked again, among them EU, UK and US laws, FedRAMP, CMMC, the new Union Customs Code (Regulation (EU) 2026/2108) and open-source AI security tools, and rows that could not be confirmed are marked for another check. The questions in the decision tree now follow the scope of the laws more closely, for example for GDPR, HIPAA, NIS 2, DORA and SOX.
- README: a new section, Get the library, explains how to download the library, where to start, and what to check before adoption.
- Tools and checks: the test runner refuses test files that cannot load or that drop a test. Checks now show which tests were skipped, and several tests became steadier.

## Week of 2026-12-14

- AI incidents: the AI Incident Response Plan names more types of incident, such as model extraction, unauthorized disclosure and policy bypass, and says who approves containment. It asks for an internal report within 24 hours, keeps prompt logs as a hash and a token count by default, and sets out the reporting duties under Articles 26 and 73 of the EU AI Act with their dates.
- Encryption: AES-128-GCM is allowed only as the TLS 1.3 cipher suite needed for interoperability, and the related policies and standards now follow the Encryption and Key Management Policy on this. The register of approved key agreement protocols cites RFC 10024.
- Post-quantum cryptography: the readiness roadmap and the Canonical Citations Register add the December 2026 statements of NIST and the UK National Cyber Security Centre, the migration notice of the Treasury Board of Canada Secretariat, and Executive Order 14306. The roadmap also adds the joint statement of US agencies of December 2026.
- Customs and trade: the CTPAT registers now cite the published criteria for US customs brokers (March 2020) and ask other kinds of business to confirm theirs with US Customs and Border Protection. The PIP register and the programme matrix record more mutual recognition arrangements, such as that between PIP and the UK (June 2024).
- Reference list: it now names version 8.1.2 of the CIS Controls and adds NIST SP 800-133 and SP 800-227, the CTPAT criteria for brokers, and pages of the Canada Border Services Agency.
- Website and tests: the website moved to version 1.18.0 of its shared template, with updated styles, colours and scripts. Four slow tests now run on small samples instead of the whole library.

## Week of 2026-12-07

- Post-quantum drafts: four new documents and a board brief on quantum risk were added, all marked as drafts with a first release expected in January 2027. The four are the Crypto-Agility Standard, the Cryptographic Inventory Standard, the Quantum Risk Assessment Template and the Post-Quantum Cryptography Migration Procedure.
- Post-quantum roadmap: it was rewritten in plainer language, its last phase is now called PQC transition decision and cutover, and it has rules for ML-KEM certificates in private certificate systems. It also cites version 2.3.2 of the TLS Baseline Requirements.
- AI agents, oversight and suppliers: actions that cannot be undone need confirmation by a named approver each time, tool logs keep a hash of the arguments instead of their values, and a new version of an agent does not inherit access. People who oversee AI are trained on assignment and every year, and contracts for foundation models ask for 30 days' notice of major version changes.
- AI risk, lifecycle and audit: the AI risk register scores combined and remaining risk and sends Critical risks to the Enterprise Risk Committee within five business days, and deployment needs an approved risk assessment and a rollback plan. The audit procedure says more on the independence of auditors and on reports, and the EU AI page corrects its text on scope and on changes of role under Article 25.
- Privacy and compliance law: the data subject rights procedure corrects the grounds for limiting access and the California rows, the EU privacy page gives more examples of high-risk AI, and Canada's Algorithmic Impact Assessment is shown as completed and approved before a system goes into use. The legal compliance policy adds a duty under the 2024 climate amendment of ISO 37301 and names the breach reporting duties under NIS 2 and GDPR by article.
- Security and operations: the security baseline asks for phishing-resistant sign-in on all privileged tiers and covers EU and UK AEO legislation and voluntary trade programmes. The incident response procedure, the recovery runbook template and the programme management procedure were also revised, for example with a legal hold check before a device is overwritten.
- Website: the Licence page is down to the licence statement, a pointer to the NOTICE file and a short note, too broad licence wording was removed from other pages, and the picture shown in link previews is centred.

## Week of 2026-11-30

- Post-quantum cryptography: version 2.0 of the readiness roadmap has six phases without calendar dates, with ML-KEM-768 and ML-DSA-65 as the general baseline and ML-KEM-1024 and ML-DSA-87 as the higher tier; related documents now point to it instead of repeating it. Where CNSSP 15 or NSA CNSA 2.0 apply, those requirements govern, and the supplier questionnaire asks about post-quantum readiness.
- AI law: the AI Compliance Policy and the EU pages correct their references on general-purpose models with systemic risk (Articles 51 and 52 of the EU AI Act) and on profiling under Article 6(3). The Canadian pages now state Canada's Directive on Automated Decision-Making in the library's own words, with section references.
- Other rules: receipt of a whistleblower report is acknowledged within seven days, or earlier where another law says so, and the register of cross-border data flows is reviewed in full every quarter. Security monitoring has one target for false alarms, under 5 percent for each rule over 30 days.
- Sources: all 55 entries of the AI security tooling register were checked again against live data, with links corrected and unclear licences marked as open. The reference list adds NIST IR 8547 and 19 ISO and ISO/IEC standards on post-quantum cryptography, and now has the consolidated text of the EU whistleblower directive.
- Website: the home page has four entry cards and says that the documents are not legal advice. The Licence and Disclosure pages were shortened or made clearer, and notes on coverage gaps and standards use plainer words.
- Checks: eight new checks cover bundled copies of third-party material and their records, which makes 105 checks in all, and one runner now starts them in parallel from a single list. The regression tests run in parts, and an advisory check looks at which files the parts of the tooling load.
- Tools: a guard refuses to stage the whole working tree at once, and the bundled Clean Language skill changes only through a reviewed move to a formal release.

## Week of 2026-11-23

- Documents: no policy, standard or procedure in the governance domains changed this week. The pinned AIQT rules are now labelled as an unreleased upstream version, and their text is unchanged.
- Checks before a commit: the hooks now fail with an error when a part they need is missing, and each change of a document's version must come with a change of its date. The installer updates older hooks of the library and leaves hooks that someone edited or added alone.
- Website and tests: the website builder's success message counts the files it wrote and names the generated files kept outside the site folder. Tests now fail when a checking tool crashes, and no longer depend on where the temporary folder is.

## Week of 2026-11-16

- Tool fixes landed in PR #33. Tool messages, labels, tests, help text and comments drop internal work identifiers, each replaced by a phrase naming what it guards. The todo-number permanence gate reads further backlog exemptions from an optional folder beside the clone, and its exemption rows are checked against their documented form. Gate 62 refuses a local-section exception path whose parenthesized link is never closed, skipping parentheses in code spans or escaped, with a stated residual for a code span that also encloses the link. The compiler refuses a symlinked core at its own pre-check.
- Gate 62 was narrowed further in PR #34. It treats a table cell as a local-section exception path only when the 0.23.7 pattern accepts it and the parenthesis before the link is outside code spans and not escaped, and every bare opener left open is closed after the link. A doubled opener closed once is now refused as malformed, and a cell whose opener is escaped or in a code span is checked as a citation of the target. No cell checked as a citation before becomes local.
- Changelog and website: this file now holds weekly summaries only, where it had listed every pull request before. The website moved to a newer version of its shared template, with updated styles.
- Checks: a new check fails when a change adds a reference to internal work to the code or data of the tools. A hook refuses commands in which Python, a shell or another interpreter reads its program from standard input, and the check for mandatory wording beside a marker of uncertainty reads code spans more exactly.

## Week of 2026-11-09

- The rebuilt library is published as a single commit.
- The audit tools, project specifications and registers, adopter guides, generated data and tests now live together under .claude/skills/corpus-management/ as the corpus-management skill, at pack version 0.23.0. The 12 governance domains are unchanged.
- The AIQT rule set (https://aiqt.ai) is pinned as the governance baseline, replacing the earlier guardrails pack, and version 1.0.15 of the Clean Language writing skill is bundled.
- The audit programme runs 95 gates. Its 16 retired gate numbers (32, 42, 43, 44, 46, 50, 51, 60, 63, 74, 76, 80, 83, 95, 103 and 105) stay listed as tombstones and are never reused. Their tombstones give the reasons: 14 gates checked files that are not part of this library, and gates 95 and 105 were retired as numbered. The hook checks of gates 95 and 105 continue, re-scoped, in gate 111.
- Tooling: the reference manifest schema is at version 1.0.1, the document date check now reaches the specifications and adopter guides in their new place, and the review-cadence and standards-currency checks reach the specifications there; the adopter guides stay outside those 2 checks, as before. Gate 107 no longer reads external standard section numbers copied into the generated taxonomy and narrative data as stale backlog references, and still reports every TODO-, P-TODO- and backlog-qualified form.
- Five changes landed together in PR #31. Supply-chain: AEO and C-TPAT documents give HMRC handbook sections 8.9 to 8.12 their should-framing, C-TPAT IT and PIP registers mark controls Not assessed, and healthcare, FedRAMP and third-party risk documents correct mappings and wording. Governance: the coverage gap and BASC KPI registers are corrected, the document index rewords its expansion backlog note, the glossary adds ETSI, and the citation file updates its document count. AI: 11 AI Act citations note the Digital Omnibus amendments (Regulation (EU) 2026/1744). Tools: the pull request attribution check is ported. Governance: 17 retired gates record earlier names and basis.
- Review fixes for PR #31 landed in PR #32. Supply-chain: the programme matrix's PIP Risk Assessment mark, which PR #31 raised from partial to required, now cites the Partners in Protection (PIP) security requirements (a written risk assessment reviewed at least once per year). Governance: the 17 retired-gate tombstone rows drop their basis clauses, keeping date, reason and earlier name. Tools and tests: the attribution check's comment names its seven text views, the IT-6 test docstring and guard describe the row as it was, and internal work references leave comments and a fixture.

## Week of 2026-11-02

- The rebuilt grclibrary.ai became the live site. The week built it from a draft up: landing, browse, search, document, decision and crosswalk pages, a dark mode, a Standards and frameworks page, site-wide fixes, and a build guard that refuses unrecorded links to the library's source repository.
- Customs and trade-security accuracy: WCO SAFE claims were swept against the held 2025 text, the Supply Chain Security Programme Alignment Matrix's WCO SAFE column now follows Annex IV of the Framework with a stated rule for required and partial marks, and BASC, PIP, NEEC and UK AEO Security and Safety claims follow the held texts.
- UK AEO-S and HMRC statements in twelve documents were corrected against the newly ingested HMRC Customs Technical Handbook (AEO), and the US CTPAT Minimum Security Criteria register now says plainly that the library holds no complete CBP criteria text, with every control Not assessed until an adopter records evidence.
- Quebec Law 25 is now cited as the Act respecting the protection of personal information in the private sector (CQLR c. P-39.1), as amended by S.Q. 2021, c. 25, and the citation-verification specification calls it a statute, not a regulation.
- Tooling and audit gates: the reference-acquisition manifest was regenerated after the HMRC handbook ingest, the internal checks now report what they cannot evaluate instead of passing silently, the pre-push check reports leftovers and failures in plain messages, and new tests guard the WCO SAFE matrix key and the UK programme name spellings.

## Week of 2026-10-26

- Accuracy corrections against held sources: China's Cybersecurity Law stated under its amended numbering, HIPAA breach-notification deadlines stated as the regulation sets them including the law-enforcement delay, GDPR territorial scope stated with all three routes, SOC 2 report types stated as the AICPA guide defines them, and Brazil's LGPD corrected across five privacy and AI documents including its parental consent rule.
- The EU AI Act's serious-incident reporting routes are stated in full, including the narrower scope for AI in medical devices and the deployer's fallback when the provider cannot be reached, and three documents now cite only the parts of the EU Digital Operational Resilience Act their text records, with ICT contract terms separated by criticality tier.
- New coverage: an Ecuador privacy annex on the country's 2021 data protection law and its implementing regulation, and a Canadian federal security and cyber baseline, with many security documents mapped to held Government of Canada sources across governance, logging, incident response, patching, cloud, networking and secure development.
- Citation currency: citations of eight frameworks now name the versions the library uses, six ISO 19011 citations name its 2026 edition, the audit evidence package template supports a SOC 2 Type I report as well as Type II, and eight requirement sentences now say must instead of should or may not.
- One rule now governs short, attributed quotation of government, regulatory and openly licensed texts, and the library's relationship model gained GDPR, NIS 2, NIST Secure Software Development Framework and LGPD links to the documents that implement them.
- Audit tooling: a new gate checks that every Markdown table row has as many cells as its header, the library's tools run under Python's isolated mode so a stray file cannot replace a standard module, and several checks now refuse unreadable inputs instead of skipping them.

## Week of 2026-10-19

- Statutory deadlines now read as the held laws set them: UK GDPR request clocks and extensions under Article 12A, the UK's Articles 22A to 22D on automated decisions, and the EU two-month extension for five more data subject rights; the breach response procedure adds eleven held-source requirements with citations.
- AI documents state the EU AI Act tiers, general-purpose AI systemic-risk classification and fine rules as the held regulation and its 2026 amendment do, the corpus names its two AI risk scales distinctly, and a new AI assurance case procedure and template were added, with evaluation uncertainty reported in the testing standard.
- Security floors rose: Diffie-Hellman groups of at least 3072 bits, 4096-bit RSA email signing keys, key-recovery approvals brought within role authority, and incidents involving personal data now reach the Data Protection Officer at any severity.
- Citation and reference updates: the register gained dozens of NIST publication rows and the international AI governance instruments (the UNESCO recommendation, the G7 Hiroshima code of conduct, the Council of Europe framework convention and the OECD principles), the cloud-exit standard now maps GDPR Article 28(3)(g) and the EU Data Act switching provisions, and the FDA premarket cybersecurity guidance is cited accurately.
- Tooling and audit gates: red-team and PyRIT runs are scoped by their stated trigger, four workforce-monitoring sources were registered and cited with pinpoints, and range-reading and reference checks now refuse unreadable or ambiguous inputs.

## Week of 2026-10-12

- Incident clocks and incident command were reconciled across the security, operations, risk, compliance and AI documents: one severity scale, approval required for every downgrade, the Data Protection Officer's command role in privacy breaches stated, and outage triggers tied to the ISO/IEC 27035-1 meaning of a security incident.
- Cryptographic key destruction was rewritten: destruction covers every copy of a secret or private key, honours legal holds and investigations, records a per-copy destruction record, and ephemeral key-agreement keys run under approved protocols only; media sanitization follows IEEE 2883-2022.
- Citation precision: the ISO/IEC 27035 series is cited by part, framework-alignment tables in about twenty documents gained pinpointed ISO, NIST, EDPB and BASC references, and reference titles across eight documents now match their published texts.
- Licence footers in nineteen documents lost wording that contradicted CC BY-SA 4.0.
- Website and tooling: the site's For-AI resource lists are now verified against the citation register, the site states the AIQT priority rule as written and shows current standard editions, and many checks gained fail-closed input handling.

## Week of 2026-10-05

- A short internal-tooling week of tooling hardening: the automated hooks load reviewed sources only and launch with an isolated interpreter.
- The shell-stub test runner gained a self-test with supervised liveness ceilings and named failures, and diagnostic delivery now survives restricted environments.

## Week of 2026-09-28

- Breach and privacy rules now follow the held law texts, including Indonesia's 3 x 24-hour breach deadline, the GDPR clock stated in full, and corrections for the EU, UK, Brazil, India, Canada, Singapore, Australia, South Korea, Turkey, US healthcare and New York annexes.
- NIS 2 guidance now classifies entities by Article 3, not the sector annex, and UK references name the Information Commission as the regulator from 30 September 2026.
- Evidence, records and cryptographic keys under a legal hold are protected before destruction, with hold releases in writing, and servers connecting AI tools must authenticate every network connection.
- The always-loaded instruction files shrank sharply as the pinned AIQT rules (https://aiqt.ai) replaced the legacy governance rules.
- New checks catch unnamed missing-source claims, non-Canadian spellings, stale citations and unreadable files, and thirty AI tooling and evaluation sources were re-checked upstream in the register.

## Week of 2026-09-21

- The AI jurisdiction library gained annexes on Singapore's agentic-AI framework, United States federal executive-branch AI policy, Malaysia's national AI guidelines and the UK's principles-based framework, and the decision tree now routes readers to every AI-jurisdiction annex.
- Security baselines moved to SHA-512 or BLAKE2b-512 integrity hashing and message authentication with keys of at least 256 bits, service-account passwords now rotate at least annually, every production Model Context Protocol server must be registered and security-reviewed, and a Jakarta EE application security standard was added.
- Citation currency and precision: ISO/IEC 27001, 27002, 42001 and other ISO families were pinned to their current editions, SLSA and NIST SP 800-53 references name their versions, and sentences that overstated what ISO/IEC 42001, ISO 31000 and ISO/IEC 23894 require were corrected.
- Privacy and regulatory pages sharpened: MiCA, DORA, NIS 2 and eIDAS qualifications, Kenya and Peru annex precision, the Japan annex follows the official APPI translation, and the Canada public-sector annex gained federal and British Columbia access and privacy baselines.
- The relationship model grew with batches of verified control-framework mappings, and change-classification and BYOD rules were made consistent across their carrying documents.
- Tooling: a new gate keeps account names and private identifiers out of public files, merge checks were tightened, and many linters now refuse explicit inputs they cannot examine.

## Week of 2026-09-14

- A large citation-precision pass narrowed framework references in dozens of risk, resilience, operations, architecture, governance, compliance, development-security and supply-chain documents to the specific clauses, subcategories and controls each document engages.
- Privacy jurisdiction annexes were corrected against held statutes, unheld regulator-AI claims were hedged across more than a dozen jurisdictions, and the fabricated APEC CBPR 2.0 designation was corrected in nine documents.
- The FedRAMP annex moved to the 2026 Consolidated Rules structure and its documentation model, and the supplier-offboarding template was completed against its exit procedure with tiered deadlines and evidence rows.
- Reference breadth grew with held NIST, ISO/IEC 27035-4, DORA technical-standard, Singapore IMDA agentic-AI and OWASP testing citations in about twenty documents, and the EU general-purpose AI code is stated as voluntary, not binding.
- The compliance finding-tier scheme became consistently five-tier, and the relationship model gained its first substantial slices of verified relationships.
- Behind the scenes, dozens of corpus quality-check engines moved into the standalone reusable pack with behaviour unchanged.

## Week of 2026-09-07

- A corpus-wide control-citation accuracy campaign: cybersecurity-framework governance mappings were narrowed to genuine cybersecurity-governance content, cloud provider-to-customer controls were removed from internal documents including range citations that had swept them in, and dozens of alignment-table cells were corrected to the sub-clauses and safeguards each row matches.
- Privacy jurisdiction annexes were deepened to their statutes: Singapore, South Korea, South Africa, Thailand, New Zealand and Kenya gained their core obligations and data-subject rights, and GDPR-shaped language was reconciled to the held texts across a dozen more jurisdictions, including Brazil, Switzerland, Saudi Arabia, the UAE and Mexico.
- Crypto-asset governance was built out with standards for service-provider vetting, smart-contract and oracle risk, and a domain inventory register, plus deepened MiCA white-paper and market-abuse annex coverage mapped to the held technical standards.
- The executive layer grew with board-facing sets for enterprise risk, IT operations and secure development, continuity and supplier-concentration narratives, and a crypto-asset oversight wave.
- The FedRAMP annex gained its 2026 route-selection and documentation model, MITRE ATLAS agentic-threat updates were engaged, and a new gate audits provider-directional control ranges.

## Week of 2026-08-31

- Five new governance foundations: standards for how a successor AI model establishes its standing on evidence, for temporary and self-expiring emergency authority, for monitoring integrity, and for semantic continuity across model retirement, together with a charter for what a chartered AI actor may and may not decide.
- A workforce network-monitoring compliance suite was added: presence-inference limits, telemetry and inspection controls, a legitimate-interest assessment annex, a works-council consultation procedure and an employee notice, with retention classes and jurisdiction sections to match.
- A crypto-asset and blockchain governance domain opened with a digital-asset custody standard and its own matrix section, and new jurisdiction annexes covered Chile, Peru and Colombia privacy law, South Korea, Illinois and Texas AI law, and a MiCA mapping.
- A source-verified accuracy campaign re-mapped the BASC trade-security citations to the two held instruments across more than twenty documents and the master matrix, and corrected fabricated or mis-fitted control codes in many framework-alignment tables.
- AI total-cost-of-ownership and assurance-evidence frameworks were added, along with CCPA penalty, risk-assessment and automated-decision currency fixes and the UK GDPR's Articles 22A to 22D.
- The standalone Corpus-Management pack consolidation began, vendoring the shared audit-tool core behind digest and drift gates.

## Week of 2026-08-24

- Source-verified corrections ran day after day: EU AI Act classifications, deployer duties, risk tiers and territorial scope were made precise against the current Act, attribution overclaims were corrected so documents distinguish what regulations prescribe from what the organization chooses, and retention, recovery, offboarding and supplier figures were reconciled across domains.
- The exception-authority programme aligned waiver and deviation clauses across the corpus to a single canonical risk-tier approval model, and made two prohibitions absolute: an AI assistant modifying production without human review, and Restricted data on a personal device.
- Access rules tightened: standing privileged access is prohibited wherever just-in-time activation is available, involuntary-termination deprovisioning follows an explicit tiered model, and remote working was reconciled with the bring-your-own-device policy.
- Five new governance foundations closed the week: a principle that capability is never authority, a consolidated AI human-oversight standard, a fail-closed automation principle, a delegation-of-authority standard, and an agentic response model that reserves containment for human authorization.
- Citation currency: OWASP LLM Top 10 remapped to the 2026 edition, CVSS standardized on v4.0, SBOM and EU Cyber Resilience Act obligations stated precisely, and GDPR Article 22 scope corrected.
- The changelog itself was restructured into plain-language weekly summaries, with that style codified as a standing rule, and the adopter on-ramp was improved so a fresh fork clone configures cleanly.

## Week of 2026-08-17

- The website's ground-up redesign reached staging, with on-site pages for all 313 documents, client-side search, need-based path pages and an executive reading room, and the executive shell went live in staging.
- Regulatory-scope accuracy sharpened across the NIS 2, HIPAA and EU AI Act references, including authority attribution and Article 6 bounding in the sector annexes.
- New executive narratives covered identity-provider compromise, release-signing-key compromise, jurisdictional data-service redesign, privileged-access assurance and record retention through destruction.
- A Governance Relationship and Flow Modelling Framework was created and graduated to a generated model with its own gate, and a Canada public-sector GRC annex was begun.
- Consistency fixes reconciled the GDPR breach-notification trigger, document-index owner roles, entitlement-review cadences and the exception-renewal model, and the register corrected Basel III milestones and LINDDUN categories.

## Week of 2026-08-10

- Canada and India content was corrected against held sources: fabricated Partners in Protection material was quarantined, PIPEDA's scope was corrected to commercial activities and federal works, Quebec Law 25 triggers and section citations were fixed, the lapsed Bill C-27 (CPPA and AIDA) is stated accurately in the past tense, and India DPDPA penalties, roles, transfer model and consent framing now follow the Act.
- Canada legal currency recorded the successor private-sector privacy bill (C-36, PPCDA), and the Canada privacy annex was deepened from the held bill text.
- Seven new executive pages were published (oversight question sets, scenarios, a decision narrative and a lifecycle journey), with a de-reproduction pass so executive pages point at sources rather than restating them.
- Citation accuracy continued corpus-wide: ISO 27001:2022 clause corrections, ISO/IEC 42001 clause attributions, Singapore PDPA penalty figures, UK transfer citations moved to UK GDPR Chapter V, withdrawn NIST controls remapped and unevidenced SLSA version tokens dropped.
- NIS 2 Article 23(4) notification sequencing was corrected across the compliance and operations documents, including the trust-service derogation.
- On process, the Five Rules of AIQT were adopted for the project, the public backlog moved to an index form with permanent identifiers, and a licence misstatement in the tooling was corrected to CC BY-SA 4.0.

## Week of 2026-08-03

- A new executive narrative layer began: board-level briefs on AI in production, incident readiness, data governance, resilience and supply-chain oversight, with an authoring specification and six new gates guarding narrative metadata, boundaries, vocabulary and disclaimers.
- The EU AI Act was reconciled across the AI and privacy documents for the in-force Digital Omnibus amendments, including the live Article 27 fundamental-rights impact assessment deadlines.
- A broad source-verified accuracy pass covered Vietnam's new data protection law, Chile's Law 21.719, ISO 19011's 2026 edition, the FAIR taxonomy, CIS Controls v8.1, the current DMARC RFC and dozens of control-code fits.
- The portable governance rules were given a machine-validated publication manifest and readied for standalone publication; they are now published by the AIQT project (https://aiqt.ai).
- The remainder was tooling and safeguard hardening, including daily and weekly roll-up discipline for this changelog.

## Week of 2026-07-27

- The library was slimmed to the corpus, the audit gates, the rules now published by the AIQT project (https://aiqt.ai), and the commands an adopter actually clones and runs.
- Accuracy fixes modernized the OWASP Web Top 10 rules to the 2025 edition, resolved a self-contradictory AI-logging guidance (security events always logged, content redacted unless an authorized exception applies), made NIST SSDF identifiers valid, and repaired fabricated product call-outs and unsafe cryptography examples in the developer-security rules.
- Citation corrections covered the GDPR breach clock, NIST CSF, ISO/IEC 27002 and NIS 2, and a closing wave fixed CSA CCM and AICM control citations, source-verified.
- The AIQT priority rule gained Progress: accuracy, integrity, quality and trust rank above progress, then speed, then cost.
- New audit gates arrived for NIST SSDF control-identifier validity and for em and en dashes on ungated surfaces, the public backlog split into a guarded two-list model, and the governance rules, since published by the AIQT project (https://aiqt.ai), were generalized to be project-agnostic.

## Week of 2026-07-20

- Newly acquired references were cited across the privacy and security documents: Brazilian adequacy currency, Latin American transfer mechanisms, New York financial-services regulations, OWASP AI security sources and the OWASP Top 10 for Agentic Applications, with the OWASP MCP Top 10 anchoring the MCP security section.
- New annexes covered California's CCPA automated decision-making technology regulations and Singapore's generative-AI governance framework, and the AI policy recorded the Texas and Illinois AI statutes.
- Generic OWASP ASVS citations were remapped to 5.0.0, MITRE ATLAS currency was mapped to the 2026 release, post-quantum cryptography guidance was deepened, and the developer cryptography floors rose to P-384 and RSA-4096.
- Legal-accuracy corrections stated the EU AI Act's Article 18 retention as a floor, removed a fabricated NIST title from two documents, and added the CCPA revenue threshold's inflation-adjustment caveat.
- The remainder was rule work now carried by the AIQT project (https://aiqt.ai) and new audit gates, including a permanence rule that backlog numbers are never recycled.

## Week of 2026-07-13

- The public grclibrary.ai website shipped: a static-site generator producing per-domain and per-document pages, client-side search, a For-AI page with machine-readable dataset metadata, and a build health check in CI.
- The reference-breadth stream concluded: EDPB guidelines and opinions, the NIS 2 implementing regulation, Brazilian ANPD resolutions, Canada's breach-of-safeguards regulations and the AICPA Trust Services Criteria were cited and registered.
- Assessment findings were remediated, including the OWASP ASVS 4.0.3 to 5.0.0 chapter remap and TLS, certificate-key-size and password values reconciled to their governing authorities.
- Jurisdiction accuracy sharpened across Canada and Quebec, including Law 25 penalty and privacy-impact-assessment citations, and the final California CCPA regulations were applied across the US annex, registers, notice template and rights procedure.
- Underneath ran an internal-architecture sprint on adopter portability: a portability check, internal safeguards, a reference-acquisition manifest generator and a run-once fork-onboarding command.

## Week of 2026-07-06

- The corpus's heaviest AI-governance week: new documents on AI value-and-decision governance, synthetic-content provenance, an AI maturity model, data-quality and readiness, and board oversight, with the existing AI documents deepened against held ISO, NIST, OECD, UNESCO and OWASP sources.
- The EU General-Purpose AI Code of Practice was incorporated chapter by chapter, and EU AI Act accuracy was sharpened, including the Article 73 reporting deadline corrected corpus-wide.
- Jurisdiction and sector annexes were added or deepened: Canada, Australia, Colorado, Mexico, New York City Local Law 144, US HIPAA healthcare, eIDAS 2, DORA and NIS 2.
- A new Principle document type was introduced, ranking accuracy, integrity, quality and trust above speed, and speed above cost: the AIQT principle.
- This changelog was reworked into a compact plain-language form across its full history, and new gates checked document-type parity and nested links.

## Week of 2026-06-29

- Dozens of documents were renumbered to the library's uniform section scheme, spelling was harmonized to Canadian orthography (about 2,000 changes across roughly 330 documents), and requirement wording standardized on must.
- A citation-accuracy stream relisted jointly issued standards to their ISO/IEC form, corrected COBIT and ISO 31000 citations, and migrated PCI DSS references to v4.0.1.
- Cross-document conflicts were reconciled to the stricter or canonical value across retention periods, breach and data-subject-request clocks, and risk scoring, and the operational-technology corpus was validated against NIST SP 800-82r3 and ISO 27019.
- New adopter instruments arrived: a privacy-by-design framework, legitimate-interest and transfer-impact assessment templates, a sanctions and export-control screening standard, an M&A due-diligence procedure, a breach-notification regulator register and an AI ethics review panel charter.

## Week of 2026-06-22

- The compliance alignment matrix was expanded domain by domain toward the full document set, with mis-fitting control codes corrected against their source catalogues.
- A corpus-wide citation-accuracy stream fixed CSA Cloud Controls Matrix references, migrated the NIST Cybersecurity Framework to 2.0, and raised transport security to TLS 1.3 corpus-wide.
- Fabricated legal content was corrected, notably Canada's never-enacted CPPA relisted as the in-force PIPEDA across twenty-nine documents, and an invented PIPEDA 72-hour breach target was removed.
- New privacy instruments shipped: a GDPR joint-controller arrangement template, an EU representative appointment process, PIPL cross-border transfer mechanics, a DPO independence and conflict-of-interest framework, and a child-consent age table per Member State.
- Cross-document conflicts were reconciled to canonical values across risk scoring, log retention, data-subject-request records and disaster-recovery backup cadences.

## Week of 2026-06-15

- Mostly internal process and tooling: the mechanical corpus-review capability was built up, this changelog was split and this file kept the public summary, and many audit checks and authoring rules were added.
- Adopter templates arrived: a ten-minute quickstart, a maturity self-assessment, an implementation roadmap, an audit evidence package and a GDPR Article 35 data-protection-impact-assessment template.
- Corpus reconciliation propagated the five-level data-classification scheme, standardized requirement language, and raised retention and transport-security values to their canonical floors, including seven-year retention for corrective-action and internal-audit records.

## Week of 2026-06-01

- Mostly internal rules and tooling work: the developer rules, now published by the AIQT project (https://aiqt.ai), broadened from security-only coverage to development governance, and metadata-rendering and change-tracking gates were added.
- The main corpus-facing addition was a set of per-framework mobile secure-coding rules (Swift, Kotlin, React Native, Flutter, .NET MAUI, and Capacitor or Ionic) plus a currency update to the mobile application security standard.

## Week of 2026-05-25

- The Governance, Risk and Compliance Documentation Library had its first public release, under the Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) licence.
- A corpus-wide sweep hyperlinked unlinked file references, and stale pre-release artefacts were cleaned from the backlog.
