# Telecommunications Sector Requirements Annex

**Document Title:** Telecommunications Sector Requirements Annex\
**Document Type:** Annex\
**Version:** 0.2.2\
**Date:** 2027-01-01\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/README.md`](../README.md), [`compliance/policy-legal-and-regulatory-compliance.md`](../policy-legal-and-regulatory-compliance.md), [`compliance/register-global-regulatory-applicability.md`](../register-global-regulatory-applicability.md), [`compliance/annex-nis-2-implementation.md`](../annex-nis-2-implementation.md), [`security/policy-information-security.md`](../../security/policy-information-security.md), [`security/standard-logging-and-monitoring.md`](../../security/standard-logging-and-monitoring.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](../../supply-chain/framework-supplier-and-cloud-governance.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../../risk/standard-third-party-and-supply-chain-risk.md), [`privacy/policy-privacy-and-data-governance.md`](../../privacy/policy-privacy-and-data-governance.md)\
**Classification:** Public\
**Category:** Compliance: Sector-Specific\
**Review Frequency:** Annual and upon material licence, lawful-access, or sector-supervision change\
**Repository Path:** [`compliance/telecommunications/annex-telecommunications-sector-requirements.md`](annex-telecommunications-sector-requirements.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex identifies the overlay obligations that apply when the organization operates a public electronic communications network or service, or provides services that depend on one. It covers network security, lawful interception, data retention, emergency calling and resilience, vendor and supply-chain restrictions, customer privacy under sector-specific rules, and number- and addressing-resource obligations.

This annex does not reproduce national licence conditions or regulator-published guidance. Adopting entities consume those from the national regulator (Ofcom in the UK, BNetzA in Germany, ACMA in Australia, FCC in the US, CRTC in Canada, ARCEP in France, AGCOM in Italy, equivalents elsewhere).

---

## Applicability triggers

This annex applies where the organization:

1. Holds a telecoms licence or registration as a public electronic communications network or service provider.
2. Provides interpersonal communications services (number-based or number-independent).
3. Operates internet exchange points, top-level domain name registries, DNS service infrastructure, content delivery networks at scale, or other critical digital infrastructure.
4. Provides over-the-top messaging or voice that triggers regulatory parity rules in the applicable jurisdiction.
5. Operates managed services for any of the above on behalf of a regulated entity.

---

## Overlay area 1: sector cybersecurity obligations

Most jurisdictions impose telecoms-specific cybersecurity obligations that overlay general regimes (NIS 2 in the EU, the Telecommunications (Security) Act 2021 in the UK, equivalent national regimes).

| Obligation | Library support |
| --- | --- |
| Sector-specific cybersecurity duty | [`security/policy-information-security.md`](../../security/policy-information-security.md), supporting standards |
| Network and information system security (controls catalogue) | [`operations/standard-network-security-and-segmentation.md`](../../operations/standard-network-security-and-segmentation.md), [`operations/standard-cloud-security-configuration-baseline.md`](../../operations/standard-cloud-security-configuration-baseline.md), [`security/standard-data-loss-prevention.md`](../../security/standard-data-loss-prevention.md) |
| Security testing | [`security/standard-penetration-testing-and-red-team.md`](../../security/standard-penetration-testing-and-red-team.md) |
| Vulnerability management with telecoms-specific severity criteria | [`security/procedure-vulnerability-management.md`](../../security/procedure-vulnerability-management.md) gives a general severity scale only; the telecoms criteria are a gap (gap 8). UK: see the patching times below |
| Incident notification to the authorities and to subscribers | See the incident notices below. [`security/sop-incident-escalation-matrix.md`](../../security/sop-incident-escalation-matrix.md) (Special escalation triggers): CISO and Legal Counsel are told at once, whatever the severity, and, for a limit in hours, also the CISO's deputy named in advance if the CISO does not answer; Legal Counsel owns the notification unless the domain procedure assigns it elsewhere. [`privacy/procedure-data-protection-and-privacy-breach-response.md`](../../privacy/procedure-data-protection-and-privacy-breach-response.md) (section 2.3) says who decides on and sends the notice of a personal data breach, and when it goes out without a decision; for the breaches in the notices below, the time limits there apply, not the time limit and the risk test of its section 6.2. The regulator's templates are a gap (gap 7) |
| Board accountability for security duty | EU: the management body approves the cybersecurity measures, oversees them, and follows training (NIS 2 Article 20; see the [NIS 2 implementation annex](../annex-nis-2-implementation.md)). UK: a person or committee at board level, or equivalent, supervises the implementation of the security policy and ensures that those responsible for the security measures are managed effectively (regulation 10(2)(f) of the 2022 regulations). [`governance/register-role-authority.md`](../../governance/register-role-authority.md) gives general board roles only; the provider names the person or committee |
| Annual sector security report | Outside library scope; regulator-template |
| Penalties for non-compliance | Jurisdiction-specific |

EU specifics: under NIS 2, a provider of public electronic communications networks or of publicly available electronic communications services is an essential entity where it qualifies as a medium-sized enterprise (Article 3(1)(c)) or exceeds the medium-sized ceilings (Article 3(1)(a)), and otherwise an important entity (Article 3(2)) unless another point of Article 3(1), such as a Member State identification, makes it essential; see the NIS 2 implementation annex.

UK specifics: the Telecommunications (Security) Act 2021, the Electronic Communications (Security Measures) Regulations 2022, and the government's Telecommunications Security Code of Practice (December 2022); Ofcom is the regulator. The code sets three tiers by relevant turnover: Tier 1, £1 billion or more; Tier 2, £50 million or more but less than £1 billion; Tier 3, less than £50 million and not a micro-entity. A provider keeps its tier until its turnover has been outside the range for at least two years (code, paragraph 0.15). Tier 3 providers are not expected to follow the code, but the act and the regulations still bind them. The regulations do not apply to micro-entities; the security duties of the act do.

UK patching times: a patch is deployed within a period appropriate to the severity of the risk (regulation 12(a)). The longest periods that the code gives for network equipment are in its Table 2 (paragraph 11.3), for example 14 days for a vulnerability that is exploited in the wild. They run from the supplier's release of the patch, not, as the library's own times do, from the confirmation and assignment of the finding, or for a Critical finding that is not confirmed in time, from the end of the 48 hours that section 2 of the [Vulnerability Management Procedure](../../security/procedure-vulnerability-management.md) sets. A decision that more than 14 days are appropriate is taken at an appropriate governance level and recorded in writing (regulation 12(c)).

US specifics: CSRIC best practices; any FCC rules on cybersecurity reporting (check the current rules of the FCC); cyber incident reporting to CISA under CIRCIA, whose reporting duties take effect on the dates that the final rule of CISA sets (6 U.S.C. 681b(a)(7)). On 1 January 2027, the Federal Register listed no final rule (6 CFR part 226). A law firm (Steptoe) reports that the rule went to the Office of Management and Budget on 1 October 2026; check its current state.

Incident notices:

| Incident | To whom | By when |
| --- | --- | --- |
| EU: significant incident (NIS 2 Article 23(3)) | CSIRT or, where applicable, the competent authority; where appropriate, the recipients of the service | Early warning within 24 hours and notification within 72 hours of becoming aware; final report within one month of the notification; recipients without undue delay (NIS 2 Article 23; see the [NIS 2 implementation annex](../annex-nis-2-implementation.md)) |
| EU: personal data breach at a provider of publicly available electronic communications services | Competent national authority; the subscriber or individual whose personal data or privacy it is likely to adversely affect | Authority: every breach, whatever the risk, within 24 hours of detection, where feasible, with missing information at the latest within three days of that first notice, and a reasoned justification for what is still missing then (Regulation (EU) No 611/2013, Article 2). Subscriber or individual: without undue delay after detection (Article 3), unless the authority is satisfied that the data were unintelligible to unauthorized persons (Article 4). A provider that delivers part of the service under contract, without a contract of its own with the subscribers, informs the contracting provider immediately (Article 5). The provider keeps an inventory of all breaches (ePrivacy Directive Article 4(4), as transposed) |
| UK: personal data breach at a provider of a public electronic communications service | Information Commission; the subscriber or user whose personal data or privacy it is likely to adversely affect | Commission: every breach, whatever the risk, without undue delay and, where feasible, within 72 hours of becoming aware, with the reasons if later. Subscriber or user: without undue delay, unless the Commission is satisfied that the data were unintelligible to unauthorized persons. The provider keeps an inventory of all breaches (PECR, regulation 5A) |
| EU: particular risk of a breach of network security. UK: significant risk to the security of the service that remains despite the measures taken | The subscribers | The texts set no time limit. The notice names the risk, the remedies or measures open to the subscriber, and their likely costs (ePrivacy Directive Article 4(2), as transposed; PECR, regulation 5(3)) |
| UK: security compromise of the network or service | Ofcom, and users where the act requires it | The text of the act is not held in the reference base: check the current text and Ofcom's guidance <!-- ref-absence: Communications Act 2003 --> |
| Elsewhere | The national regulator | Check the current rules |

---

## Overlay area 2: lawful interception and lawful-access cooperation

Telecoms providers are typically required to maintain technical interception capability and to cooperate with lawful access requests from law enforcement and national security authorities.

| Obligation | Library support |
| --- | --- |
| Interception capability per the national lawful-interception standard (e.g. ETSI 102 232 series; CALEA in the US) | Outside library scope; built into the network platform |
| Designated point of contact and 24/7 response | Library incident-coordination procedure with sector-specific contact roster |
| Lawful-access requests handled under documented procedure | Outside library scope; per-jurisdiction workflow with strong separation from commercial functions |
| Transparency reporting where permitted | Per the provider's transparency policy |
| Training and clearances for personnel handling lawful access | Library personnel security supports the baseline |

This obligation is national-security sensitive. Documentation, personnel, and infrastructure handling lawful access are typically separated from the commercial operation and subject to additional clearance and audit.

---

## Overlay area 3: data retention

Many jurisdictions impose specific telecoms-data-retention rules that overlay general privacy regimes. These rules are subject to ongoing legal challenge and vary materially by jurisdiction.

| Obligation | Library support |
| --- | --- |
| Retain defined categories of communications metadata for the statutory period | [`governance/standard-records-retention-and-destruction.md`](../../governance/standard-records-retention-and-destruction.md) provides the structure; the telecoms schedule is a gap (gap 3) |
| Restrict access to retained data to authorized purposes | [`security/policy-identity-and-access-management.md`](../../security/policy-identity-and-access-management.md), [`security/standard-privileged-access-management.md`](../../security/standard-privileged-access-management.md) |
| Destroy after the statutory period. EU: traffic data are erased or made anonymous when no longer needed for the transmission; for billing and interconnection payments they may be processed only until the end of the period in which the bill may lawfully be challenged or payment pursued (ePrivacy Directive Article 6(1) and (2), as transposed; UK: PECR, regulation 7), unless a law requires retention | Enter each telecoms period in [`governance/register-data-retention-schedule.md`](../../governance/register-data-retention-schedule.md) as a record-specific period: it then governs even where it is shorter than the default ([`governance/standard-records-retention-and-destruction.md`](../../governance/standard-records-retention-and-destruction.md), section 4), while a period that stands only in a sector annex can only lengthen (section 10). Destroy only after the hold check (section 8). Making data anonymous counts as deletion only where Legal Counsel confirms this for the country concerned (section 8) |
| Provide statistics to the regulator | Per the regulator template |

EU: Court of Justice case law (Tele2 Sverige, La Quadrature du Net) restricts general retention; targeted retention may be lawful. National laws diverge.

UK: Investigatory Powers Act 2016 framework.

Canada: PIPEDA prescribes no telecom metadata-retention period. Canadian lawful-access and retention overlay: SOURCE GAP - the applicable Canadian authority is not currently held in the reference base; acquire and verify it before operationalizing a specific requirement. <!-- ref-absence: Canada telecommunications lawful access | Canada telecommunications retention -->

---

## Overlay area 4: customer privacy under sector rules

In addition to general privacy regimes (GDPR, UK GDPR, PIPEDA, equivalents), telecoms providers face sector-specific privacy rules.

| Obligation | Library support |
| --- | --- |
| Cookies and similar technologies | [`privacy/framework-consent-management.md`](../../privacy/framework-consent-management.md), [`privacy/register-cookie-and-tracker.md`](../../privacy/register-cookie-and-tracker.md) |
| Traffic data. EU: erasure (see overlay area 3); use for marketing electronic communications services or for value added services only with prior consent that can be withdrawn at any time; information on the types of data and the duration; access only for the persons and tasks that Article 6(5) lists (ePrivacy Directive Article 6(3) to (5), as transposed; UK: PECR, regulations 7 and 8). Itemized bills: the subscriber has the right to a bill without items (Article 7(1)) | [`privacy/framework-consent-management.md`](../../privacy/framework-consent-management.md) for asking, recording, and withdrawing consent; the rest is a gap (gap 9) |
| Caller-line identification and presentation | Outside library scope |
| Directory enquiry and subscriber-information rules | Per regulator |
| Unsolicited marketing rules (ePrivacy Directive Article 13 in the EU; PECR in UK; CAN-SPAM and TCPA in US; CASL in Canada) | [`privacy/framework-consent-management.md`](../../privacy/framework-consent-management.md) for consent, [`privacy/procedure-data-subject-rights-management.md`](../../privacy/procedure-data-subject-rights-management.md) for objections to direct marketing, [`privacy/template-privacy-notice.md`](../../privacy/template-privacy-notice.md) for transparency. None of them carries the rules of these laws: see the marketing rules below (gap 10) |
| Location data other than traffic data. EU: only when anonymous, or with consent for a value added service, after information on the type of data, the purposes, the duration, and any third party; consent can be withdrawn at any time, and the user can refuse for a time, simply and free of charge, for each connection or transmission; only persons under the authority of the provider, or of the third party that provides the value added service, process the data, and only as far as that service needs (ePrivacy Directive Article 9, as transposed; UK: PECR, regulation 14). Emergency calls are an exception: for recognized emergency organizations, national procedures let the provider override a temporary refusal or missing consent, line by line, only to respond to such calls (Article 10(b); UK: regulation 16(2)(c)) | [`privacy/framework-consent-management.md`](../../privacy/framework-consent-management.md) for asking, recording, and withdrawing consent; the temporary refusal is a gap (gap 9) |
| Subscriber identifier protection | [`security/standard-data-classification-and-handling.md`](../../security/standard-data-classification-and-handling.md): an identifier that is personal data is at least Confidential (section 4). The library has no handling rule specific to subscriber identifiers (gap 11) |

Marketing rules, in the texts that the reference base holds:

- **EU:** automated calls, fax, and electronic mail for direct marketing need prior consent; a seller may write to its own customers about similar products or services if they can object, free of charge, when the details are collected and in each message (ePrivacy Directive Article 13(1) and (2), as transposed). Other unsolicited marketing, such as live calls, is barred either without consent or towards those who do not wish it, as national law chooses (Article 13(3)). Marketing by electronic mail does not hide the sender and gives a valid address for objections (Article 13(4)).
- **UK:** the same principle for electronic mail to individual subscribers (PECR, regulation 22, with its exceptions). Automated calls, and fax to individual subscribers, need prior consent (regulations 19 and 20). No unsolicited marketing fax to a corporate subscriber who has told the sender not to send it, or to a number on the register kept under regulation 25 (regulation 20(1)(b) and (c)). A marketing call does not withhold its number, or shows one on which the caller can be contacted (regulation 21(A1)). No unsolicited marketing call to a subscriber who has told the caller not to call, or to a number on the register kept under regulation 26 (regulation 21); stricter rules hold for claims management and pensions (regulations 21A and 21B).
- **Canada:** a commercial electronic message needs express or implied consent, information that identifies the sender, and an unsubscribe mechanism (CASL, section 6), to which effect is given without delay and within 10 business days (section 11(3)).
- **US:** CAN-SPAM and TCPA are not held in the reference base; check the current texts. <!-- ref-absence: CAN-SPAM | TCPA -->

---

## Overlay area 5: emergency calling and resilience

Public communications providers must support emergency calling and operate to enhanced resilience standards.

| Obligation | Library support |
| --- | --- |
| Emergency calls always free, prioritized, and accessible | Outside library scope; network design |
| Caller location to emergency services per the national standard | Outside library scope |
| Battery backup on customer premises equipment per regulator | Outside library scope |
| Continuity targets | [`resilience/framework-business-continuity-and-resilience.md`](../../resilience/framework-business-continuity-and-resilience.md), [`resilience/standard-business-continuity-and-disaster-recovery.md`](../../resilience/standard-business-continuity-and-disaster-recovery.md), [`resilience/plan-it-disaster-recovery.md`](../../resilience/plan-it-disaster-recovery.md) |
| Outage notification to regulator | The regulator's thresholds and time limits are a gap (gap 4). Legal Counsel owns the notification, as for other incident notices ([`security/sop-incident-escalation-matrix.md`](../../security/sop-incident-escalation-matrix.md), Special escalation triggers); an outage that is a significant incident also falls under the incident notices of overlay area 1 |
| Resilience reporting (e.g. ATIS Network Reliability Steering Committee) | Per regulator |

---

## Overlay area 6: vendor and supply-chain restrictions

National security concerns have led to vendor- and country-specific restrictions in telecoms supply chains.

| Obligation | Library support |
| --- | --- |
| Approved-vendor list per national security guidance | The list is a gap (gap 5). For supplier governance in general: [`supply-chain/framework-supplier-and-cloud-governance.md`](../../supply-chain/framework-supplier-and-cloud-governance.md), [`risk/standard-third-party-and-supply-chain-risk.md`](../../risk/standard-third-party-and-supply-chain-risk.md) |
| Specific vendor or country exclusions | National regime; e.g. UK Designated Vendor Direction; US Section 889 NDAA, Rip-and-Replace; EU 5G Toolbox |
| Lifecycle attestation for critical components | [`dev-security/standard-software-composition-analysis.md`](../../dev-security/standard-software-composition-analysis.md) for SBOM elements |
| Supply chain integrity reporting to the regulator | Per regulator |

---

## Overlay area 7: numbering and addressing resources

Numbering plans and number portability are regulated.

| Obligation | Library support |
| --- | --- |
| Allocation, return, and porting of numbering resources per the national numbering plan | Outside library scope |
| IP address allocation per RIR policy where the provider operates routing | Outside library scope |
| Anti-fraud and anti-spoofing measures (STIR / SHAKEN in North America; equivalents elsewhere) | Outside library scope; specialist platform |

---

## Library gaps requiring additional documentation

1. **Telecoms-specific cybersecurity duty register** mapping the local statute or licence condition to library artefacts.
2. **Lawful interception procedure and roster**, with separation from commercial operations.
3. **Telecoms data retention schedule** approved against the local statute and entered in the retention register as record-specific periods.
4. **Emergency calling resilience procedure** with outage notification windows.
5. **Approved-vendor list and exclusion list** per national security guidance.
6. **Numbering plan administration procedure.**
7. **Sector-specific incident notification templates** per regulator.
8. **Telecoms severity criteria and patching times** for the vulnerability management procedure.
9. **Traffic and location data procedure**: erasure, access, information to users, and temporary refusal.
10. **Marketing rules** of each jurisdiction in which the provider markets.
11. **Handling rule for subscriber identifiers.**

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| EU EECC | Directive (EU) 2018/1972 | European Electronic Communications Code |
| EU ePrivacy Directive | 2002/58/EC and national transpositions | Sector privacy |
| EU telecoms breach notification | Regulation (EU) No 611/2013 | Notice of personal data breaches |
| EU NIS 2 | (EU) 2022/2555 | Cybersecurity for public electronic communications |
| UK Telecommunications (Security) Act 2021 | UK statute | Security duty |
| UK PECR | SI 2003/2426 | ePrivacy transposition |
| Canada CASL | S.C. 2010, c. 23 | Commercial electronic messages |
| US Communications Act, FCC rules | 47 CFR | Sector framework |
| US CALEA | 47 USC 1001-1010 | Lawful interception |
| Canada Telecommunications Act | S.C. 1993, c. 38 | Sector framework |
| ETSI TS 102 232 series | ETSI | Lawful interception standards |
| ITU-T Recommendations | ITU | International telecoms standards |

---

## Limitations

This annex is a CC BY-SA 4.0 navigation aid. Telecoms compliance requires alignment to the national licence conditions, the regulator's published code of practice, the national security service's specific requirements for lawful access, and sector-specific incident reporting. Adopting providers consult the national regulator, their licence documentation, and specialist counsel. This annex is not legal advice and does not address national-security-sensitive obligations in detail because such obligations are typically not public.

---

**End of Document**
