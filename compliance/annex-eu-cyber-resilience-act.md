# EU Cyber Resilience Act Annex

**Document Title:** EU Cyber Resilience Act Annex\
**Document Type:** Annex\
**Version:** 0.3.0\
**Date:** 2026-12-31\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/README.md`](README.md), [`compliance/annex-nis-2-implementation.md`](annex-nis-2-implementation.md), [`dev-security/standard-software-composition-analysis.md`](../dev-security/standard-software-composition-analysis.md)\
**Classification:** Public\
**Category:** Compliance: Cross-Sector\
**Review Frequency:** Annual and upon amendment\
**Repository Path:** [`compliance/annex-eu-cyber-resilience-act.md`](annex-eu-cyber-resilience-act.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex explains the Cyber Resilience Act, Regulation (EU) 2024/2847. Bracketed articles are the act's, points those of the Commission guidance C/2026/6013 of 17 November 2026, which binds neither you nor courts. "Our reading" marks what neither states.

---

## Does the act bind you?

The EU market counts, not the maker's location. An EU representative is optional (Article 18(1)).

**Products:** software and hardware, including components sold separately, supplied commercially, paid or free, whose intended or foreseeable use includes a direct or indirect data connection to a device or network (Articles 2(1), 3(1), and 3(22)).

**Commercial supply** can also mean paid support or donations above cost, a platform that earns from other services, or demanding personal data for more than security, compatibility, or interoperability (recital 15).

**Open-source software** that its maker does not monetize does not count (recital 18). By the guidance, paid access or maintenance changes this (point 56), optional paid support alone does not (point 55), nor usually do donations (point 61). Nor does open-source software count, even if it earns money, when a not-for-profit organization develops it and is set up so that all earnings after costs serve not-for-profit aims (recital 18; point 66); that organization can be a steward (point 77). Commercial products built with open-source software count.

**Your role:**

- **Manufacturer:** develops or makes a product, or has this done, and markets it under its own name or trademark (Article 3(13)).
- **Importer:** established in the EU; places on its market a product under the name of someone outside it (Article 3(16)).
- **Distributor:** anyone else who commercially supplies the product further, paid or free, unchanged (Articles 3(17) and 3(22)).
- **Open-source software steward:** a legal person, not the manufacturer, giving lasting support to open-source software for commercial use, ensuring its viability (Article 3(14)). Its publisher can be one (recital 19), also for the free version of a paid product (point 76).

**You also count as a manufacturer** if you:

- import or distribute, and supply under your own name, paid or free, or substantially modify the product (Article 21);
- otherwise substantially modify a product and supply it: for the changed part, or for the whole if its overall security is affected (Article 22; the guidance: only if harmed, point 121).

A change is substantial if it affects compliance with Annex I, Part I, or alters the intended purpose (Article 3(30)). New risks outside the risk assessment count (point 104); repairs need not (point 94), security updates usually do not (point 108).

**Excluded** (Article 2(2) to (7)):

- medical devices, in vitro diagnostics, marine equipment, and certified aviation products;
- motor vehicles and trailers under Regulation (EU) 2019/2144, and motorcycles, quadricycles, and other vehicles under Regulation (EU) No 168/2013 (Delegated Regulation (EU) 2025/1535). Still bound: its category L1e vehicles designed to pedal, and electric bicycles or scooters outside it;
- parts made only for such vehicles (point 244), not parts that also fit elsewhere (point 245);
- identical spare parts for repair, to the same specifications (Article 2(6); point 97); the guidance accepts differences irrelevant to security (point 99), the act does not;
- products only for national security or defence, or specifically for classified information.

**Cloud services:** remote processing designed by or for the manufacturer belongs to the product if any function (point 189) would fail without it (Article 3(2)), also on a rented cloud (point 198). Other cloud services are outside (recital 12); treat one you build in as a bought component if it affects security (point 201).

---

## Manufacturers now: report under Article 14

Since 11 September 2026 (Article 71(2)), manufacturers must report:

- an **actively exploited vulnerability**: reliable evidence shows that a malicious actor exploited it in a system without the owner's permission (Articles 3(42) and 14(1)). Good-faith tests do not count (recital 68). The guidance excepts exploitation known before that date (point 217), and flaws in bought components not exploited in your product (point 218). Article 3(42) says only "in a system"; recital 68 speaks of a flaw in the manufacturer's own product. Our reading: the recital supports the guidance, but report if in doubt;
- a **severe incident**: it can harm the protection of sensitive or important data or functions, or bring malicious code into the product or users' systems (Article 14(3) and (5)). An attack on your own build or update systems can be one (recital 68).

| Step | Time limit | Content (Article 14(2) and (4)) |
| --- | --- | --- |
| Early warning | 24 hours | Member States of supply, if known. Incident also: whether unlawful or malicious acts are suspected |
| Notification | 72 hours | Vulnerability, as far as available: product, nature of the exploit and of the flaw. Incident: its nature, as far as available, and an initial assessment. Both: measures taken and open to users, sensitivity of the information |
| Final report | Vulnerability: 14 days after a fix or mitigation exists. Incident: one month after notification | Description, severity, impact. Vulnerability: attacker, if known, and fix. Incident: likely threat or cause, measures taken and under way |

The hours run from awareness: reasonable certainty after an immediate first check (point 213). They are outer limits: report without undue delay. The notification or the final report falls away if you have already given its content (Article 14(2) and (4)). The CSIRT may request an interim report (Article 14(6)).

**Where:** on ENISA's single reporting platform, to ENISA and one CSIRT, a national incident response team (Articles 14(1) and 16(1)). Take the first country that fits (Article 14(7)):

1. where decisions on your products' cybersecurity are mostly taken, if in the EU;
2. where you have most employees in the EU;
3. without an EU establishment: that of your representative, importer, or distributor, in that order (the one with most products);
4. where most users are.

**Who:** in this library, the Chief Information Security Officer or a deputy named in advance. The Security Operations Centre tells both at once, at night and on weekends too, of an actively exploited vulnerability in your product. Without Legal Counsel's approval 12 hours before a time limit ends, the Chief Information Security Officer or the deputy sends the report without it, at night and on weekends too (sections 6.1 and 6.2 of the [Security Incident Response Procedure](../security/procedure-security-incident-response.md)).

**Sensitive reports:** if you ask, the CSIRT may exceptionally delay passing your report to other countries, for example when a fix is due within 72 hours (Article 16(2); Delegated Regulation (EU) 2026/881, Article 3(a)).

**Users:** inform those affected, and where appropriate all, of the problem and possible measures (Article 14(8)).

**Older products count**, even if sold before September 2026 (Article 69(3)); by the guidance, also after support has ended (point 210).

**Other reports:** our reading: an Article 14 report replaces none under GDPR or NIS 2 (recital 72).

**If you rebrand or substantially modify:** our reading: report now, though Articles 21 and 22 and the guidance (point 117) give no earlier date.

---

## Manufacturers from 11 December 2027

### Before sale

1. Assess the cybersecurity risks in writing, with reasons for each requirement that does not apply (Article 13(2) to (4)).
2. Build to Annex I, Part I. Where applicable, among others:
   - no known exploitable vulnerabilities, secure defaults, automatic security updates that users can switch off;
   - access control, data protection, data minimization;
   - integrity, availability, a small attack surface;
   - less impact from incidents, logging, data erasure.
3. Check third-party components with care, open-source ones too (Article 13(5)).
4. Set the support period: the expected time of use, and at least five years unless that time is shorter (Article 13(8)).
5. Draw up the technical documentation in Annex VII, with a machine-readable software bill of materials (SBOM) of at least the top-level dependencies (Article 13(12); Annex I, Part II). On reasoned request, authorities get the SBOM if needed for checks (Annex VII, point 8).
6. Carry out the conformity assessment below. Then draw up the EU declaration of conformity and affix the CE marking (Article 13(12)); for software, on the declaration or website (Article 30(1)).
7. Supply a type, batch, or serial number and your name and contact details (Article 13(15) and (16)).
8. Name one contact point, easy to find; let users choose the means, not only automated tools (Article 13(17)).
9. Supply the instructions in Annex II in a language users understand, and the declaration or a short form with its internet address (Article 13(18) and (20)).
10. State the end of support, at least month and year, at purchase (Article 13(19)).
11. Have procedures that keep products made in series in conformity, also after changes (Article 13(14)).

### After sale

- **Vulnerabilities:** during the support period, fix them without delay, test regularly, and publish details of fixed ones once the update is out. In justified cases, if publishing is riskier, you may wait until users could install it (Annex I, Part II).
- **Reports from outside:** enforce a coordinated disclosure policy and offer a contact address (Article 13(8); Annex I, Part II, points 5 and 6). Sections 3.2 and 3.3 of the [Vulnerability Management Procedure](../security/procedure-vulnerability-management.md) give a short process.
- **End of support:** show users a notice, where technically feasible (Article 13(19)).
- **Security updates** go out without delay, separately from functionality updates where technically feasible, with messages that tell users what they need to know and do. They are free, unless agreed otherwise with a business user for a tailor-made product (Annex I, Part II, points 2 and 8). Each stays available for 10 years or the rest of the support period, if longer (Article 13(9)). You may fix only the latest software version if users can move to it at no cost (Article 13(10)); other vulnerability duties go on for older ones (recital 40).
- **Components:** report a vulnerability to the component's maker or maintainer, fix it, and share your fix (Article 13(6)). The guidance needs none if they already know (point 223); the act does.
- **Faults:** if you know or have reason to believe that the product, or your own processes for it, does not comply with Annex I, correct, withdraw, or recall it at once, from supply until the support period ends (Article 13(21)).
- **Records:** keep the documentation, SBOM included, the declaration, and the instructions for at least 10 years after the product was placed on the market or for the support period, whichever is longer; online instructions stay online as long (Article 13(13) and (18)). Update the risk assessment and documentation as appropriate, at least during the support period (Articles 13(3) and 31(2)).
- **Authorities:** on reasoned request, prove conformity in a language they understand, and cooperate (Article 13(22)).
- **Closing down:** if you then cannot comply, first tell authorities and, as far as possible, users (Article 13(23)).

### Conformity assessment by class

The core function decides, not a built-in component (Article 7(1)). Implementing Regulation (EU) 2025/2392 describes each category. Products not listed may use self-assessment (Article 32(1)).

| Class | Examples | Route |
| --- | --- | --- |
| Important (Annex III), class I | Smart locks, home cameras, baby monitors, some connected toys, health wearables, children's wearables, password managers, VPNs, browsers, operating systems, routers | Self-assessment only with full use of harmonized standards, common specifications, or EU certification at least at level "substantial"; otherwise, or if none exist, a notified body (Article 32(2)) |
| Class II | Firewalls, hypervisors | A notified body, or, where available and applicable, EU certification at least at level "substantial" (Article 32(3)) |
| Critical (Annex IV) | Payment terminals, smart meter gateways, smartcards | EU certification where a delegated act requires it; otherwise as class II (Articles 8(1) and 32(4)) |

- **Toys** under Directive 2009/48/EC are class I if they use the internet, even through another device, and either allow two-way communication or track location.
- **Open-source products** in Annex III may use any route if their documentation is public (Article 32(5)).
- **Electronic health record systems** use the assessment in Regulation (EU) 2025/327. Annex I still binds them (Article 32(5a)). Those systems need to meet that regulation (its Article 26(1)) only from 26 March 2029 if made for patient summaries, prescriptions, or dispensations, and from 26 March 2031 if made for images, test results, or discharge reports (its Article 105). Our sources do not say which route holds before then; our reading: ask the authority.
- **High-risk AI systems** meet the AI Act's cybersecurity requirements if they meet Annex I and the declaration shows the protection level of that act's Article 15; accuracy and robustness stay separate (Article 12(1)). That act's assessment normally applies (Article 12(2); exceptions in 12(3)).

---

## Importers and distributors from 11 December 2027

**Both** first check (Articles 19 and 20):

- the CE marking, declaration, and instructions;
- the product number, maker's contact details, and end of support.

**Importers** also:

- first make sure of the assessment and technical documentation, and be able to prove it all;
- add your own name and contact details, in a language users understand, on the product, its packaging, or a document with it (Article 19(4));
- keep the declaration for 10 years or the support period, if longer, and access to the documentation;
- tell authorities if non-technical factors, such as foreign influence on suppliers, may cause a significant cybersecurity risk.

**Distributors** also check the importer's contact details.

**Both** also:

- if there is reason to believe that the product or its maker does not comply with the act, do not supply (Articles 19(3) and 20(3); a distributor checks this against Annex I, by the information it has). If already supplied, the same reason to believe is enough to act, and any part of the act counts: an importer corrects, withdraws, or recalls the product at once (Article 19(5)); a distributor, by the information it has, makes sure that this is done (Article 20(4));
- tell the manufacturer of vulnerabilities without undue delay;
- if there is a significant cybersecurity risk, tell manufacturer and authorities before supply (distributors without undue delay), authorities immediately if already supplied;
- answer authorities and cooperate;
- tell authorities and, as far as possible, users if the manufacturer closed down and cannot comply (Articles 19(8) and 20(6); distributors without undue delay).

**All, manufacturers included:** be able to name suppliers and, where known, business customers for 10 years (Article 23).

---

## Open-source software stewards

- Document a cybersecurity policy for secure development and handling vulnerabilities (Article 24(1)).
- Cooperate with authorities; show them the policy on request (Article 24(2)).
- Report exploited vulnerabilities if you take part in development, and severe incidents that hit systems you provide for it; tell users of these incidents (Article 24(3)); the guidance adds exploited vulnerabilities (point 82).

**From when?** Policy and cooperation: 11 December 2027. Reports: uncertain. Article 71(2) advances Article 14, not 24; recital 126 advances reporting. The guidance names no start (point 216). Our reading: report now if in doubt.

---

## Dates and relief

- **11 December 2027:** the rest applies; Chapter IV (notified bodies) since 11 June 2026 (Article 71(2)). Apart from Article 14, products placed on the market earlier are caught only if substantially modified from then on (Article 69(2)); for their maker, the guidance counts only the changed part unless overall security suffers (point 124).
- **Old models:** by the guidance, new units must comply, without redesign if a risk assessment shows enough security (points 33 to 36). Standalone software counts from a version's first offer or substantial modification, not each download; variants with other components or functions are separate products (points 14 and 15).
- **Tests and trade fairs:** unfinished software supplied only while tests last, and products shown at fairs, need not comply if a visible sign says so and adds: only for testing (Article 4(3)), or not for supply until it complies (Article 4(2)). Certain safety components get no test relief (Article 4(4)).
- **Micro and small enterprises** (under 50 staff, and turnover or balance sheet up to EUR 10 million, with linked firms counted in full and partner firms in part; Recommendation 2003/361/EC) may use a simplified documentation form once the Commission sets it (Article 33(5)).

---

## Penalties

Member States set the rules (Article 64(1)). The maximum is an amount or, for undertakings, a share of worldwide annual turnover, if higher:

- EUR 15 million or 2.5%: Annex I, Articles 13 and 14 (Article 64(2));
- EUR 10 million or 2%: other listed duties, such as importers' and distributors' (Article 64(3));
- EUR 5 million or 1%: wrong, incomplete, or misleading answers to authorities or notified bodies (Article 64(4)).

Stewards are not fined. Micro and small manufacturers (limits: see "Dates and relief") are not fined for missing the 24-hour limit, but can be for the later reports (Article 64(10), as corrected). Our reading: fines start on 11 December 2027, because Article 71(2) brings only Article 14 and Chapter IV forward; the reporting duty binds now.

---

## If you only buy such products

Our reading: a mere user has no duty. You may set stricter requirements (recital 13). Member States must have Annex I considered in public procurement (Article 5(2)). Items 1 to 3 (except notices) rest on duties for products placed on the market from 11 December 2027. Suggested questions:

1. the end date of support (Article 13(19));
2. the CE marking and declaration (Articles 13(20) and 30);
3. the contact point, and notice of exploited vulnerabilities and severe incidents (Articles 13(17) and 14(8));
4. the class, assessment route, and SBOM, by contract: the instructions need not give them (Annex II, point 9).

---

## Library pages that help

| Page | Helps with |
| --- | --- |
| [Software Composition Analysis](../dev-security/standard-software-composition-analysis.md) | SBOM content, format, and retention, with the longer time for manufacturers (Article 13(13)) |
| [SBOM Register](../supply-chain/register-sbom.md) | Own and bought software, not SaaS |
| [Secure Development](../dev-security/policy-secure-development-and-engineering.md) | Risk assessment, secure design |
| [Vulnerability Management](../security/procedure-vulnerability-management.md) | Grading, fixing, reports from outside (sections 3.2 and 3.3), telling the Chief Information Security Officer of an exploited vulnerability in your product (section 2). Warning: apart from these, own systems only |
| [Regulator Interaction](template-regulator-interaction.md) | Draft notice. Warning: shape only, lacks Article 14 content |
| [Asset Inventory](../operations/register-asset-inventory.md) | Buyers: support status |

---

## Limitations

Sources: the act as published on 20 November 2024, its corrections of 5 December 2024 (OJ L, 2024/90780, on the title), 2 July 2025 (OJ L, 2025/90555), and 17 October 2025 (OJ L, 2025/90828, on Article 67), its amendment by Regulation (EU) 2025/327, Implementing Regulation (EU) 2025/2392, Delegated Regulations (EU) 2025/1535 and 2026/881, and the guidance. Not held: Regulation 168/2013, other Commission acts and guidance, harmonized standards, and national rules. This is not legal advice and does not establish compliance.

---

**End of Document**
