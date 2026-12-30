# New York City Automated Employment Decision Tool Regulatory Requirements

**Document Title:** New York City Automated Employment Decision Tool Regulatory Requirements\
**Document Type:** Annex\
**Version:** 0.1.0\
**Date:** 2026-12-30\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md), [`ai/jurisdictions/annex-ai-us-colorado.md`](annex-ai-us-colorado.md), [`privacy/jurisdictions/annex-privacy-united-states.md`](../../privacy/jurisdictions/annex-privacy-united-states.md), [`governance/register-canonical-citations.md`](../../governance/register-canonical-citations.md), [`compliance/register-global-regulatory-applicability.md`](../../compliance/register-global-regulatory-applicability.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** Annual and upon material change to Local Law 144 or the DCWP rule\
**Repository Path:** [`ai/jurisdictions/annex-ai-us-new-york-city.md`](annex-ai-us-new-york-city.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex gives the adopter a single per-regime view of New York City Local Law 144 of 2021, a narrow, in-force, municipal law governing the use of an automated employment decision tool (AEDT) in hiring and promotion within New York City. It is distinct from a broad AI-risk or consequential-decision statute: it regulates one class of tool (an AEDT) used for one class of decision (an employment decision) and turns on two obligations, an annual independent bias audit and a candidate notice. This annex presents those obligations, cites the enacted rule, and cross-references the version-sensitive in-force date rather than restating it.

Alongside [`ai/jurisdictions/annex-ai-us-colorado.md`](annex-ai-us-colorado.md) and [`ai/jurisdictions/annex-ai-european-union.md`](annex-ai-european-union.md), this annex is a member of the `ai/jurisdictions/` subdirectory. It is kept separate from the Colorado annex because the two regimes are structurally different: Local Law 144 is a municipal, employment-only, bias-audit-and-notice regime enforced by a city agency, whereas Colorado's is a state, cross-domain consequential-decision regime enforced by the Attorney General.

## Applicable law and regulatory authority

- **Local Law 144 of 2021**, the operative statutory mandate, codified in the New York City Administrative Code at sections 20-870 to 20-874 (the definitions, the prohibition on using an AEDT without a bias audit and published results, the notice requirements, the penalties, and the enforcement).
- **The Department of Consumer and Worker Protection (DCWP) final rule**, 6 RCNY 5-300 to 5-304 (Subchapter T of Chapter 5, Title 6 of the Rules of the City of New York), which implements the law: it defines the AEDT and the independent auditor, specifies the bias-audit calculations, and sets the data, published-results, and notice requirements.
- **The DCWP is the enforcing agency.** Local Law 144 provides for civil penalties (Administrative Code section 20-872); see "Enforcement" below.

The controlling texts are the Administrative Code sections and the DCWP rule. The in-force date and enforcement-commencement facts are version-sensitive and are maintained in [`governance/register-canonical-citations.md`](../../governance/register-canonical-citations.md); this annex cross-references them rather than re-deriving them.

## Scope: covered actors and covered tools

Local Law 144 applies to an **employer or employment agency** that uses an **automated employment decision tool** to screen a candidate or employee for an **employment decision** (hiring or promotion) for a position in New York City.

An **AEDT** is defined (6 RCNY 5-300, by reference to Administrative Code section 20-870) as a computational process derived from machine learning, statistical modelling, data analytics, or artificial intelligence that issues a simplified output (a score, classification, or recommendation) and that is used to substantially assist or replace discretionary decision-making. The rule fixes "substantially assist or replace discretionary decision making" to three cases: relying solely on a simplified output; using a simplified output as one of a set of criteria where it is weighted more than any other criterion; or using a simplified output to overrule conclusions derived from other factors, including human decision-making.

## Core obligations

- **Annual independent bias audit (6 RCNY 5-301).** An employer or employment agency may not use an AEDT if more than one year has passed since the tool's most recent bias audit. The audit is conducted by an **independent auditor** (a person or group capable of exercising objective and impartial judgment, not involved in using, developing, or distributing the AEDT, not in an employment relationship with the employer or the vendor, and without a financial interest in them). For a selection tool, the audit calculates the selection rate and the impact ratio for each sex category, each race/ethnicity category, and their intersectional categories, using the categories required by the U.S. Equal Employment Opportunity Commission EEO Component 1 report; for a scoring tool, it calculates the median score, the scoring rate, and the impact ratio for the same categories. An independent auditor may exclude a category that represents less than 2 percent of the data used for the audit from the calculations of the impact ratio; the published summary must then say more, see below (5-301(d)).
- **Data requirements (6 RCNY 5-302).** The bias audit must use the AEDT's historical data; test data may be used only where insufficient historical data is available to conduct a statistically significant audit, with an explanation in the published summary.
- **Published summary of results (6 RCNY 5-303).** Before using an AEDT, the employer or employment agency must make publicly available, on the employment section of its website in a clear and conspicuous manner, the date of the most recent bias audit and a summary of its results (including the data source and explanation, the number of individuals in an unknown category, the number of applicants or candidates, and the selection or scoring rates and impact ratios for all categories) and the AEDT's distribution date, and must keep both the summary and the distribution date posted for at least six months after its own latest use of the tool for an employment decision (5-303(c)). Where the auditor excluded a category, the summary must also give the auditor's justification for the exclusion, and the number of applicants and the scoring or selection rate for that category (5-301(d)).
- **Candidate and employee notice (Administrative Code section 20-871(b), implemented by 6 RCNY 5-304).** The employer or employment agency must notify each candidate or employee who resides in New York City, at least ten business days before the use, that an AEDT will be used in their assessment and which job qualifications and characteristics it will use. If less time is left, do not use the AEDT for these persons until ten business days after the notice (library's reading; the law states only the period). The notice must include instructions for requesting an alternative selection process or a reasonable accommodation under other laws, if available; the law does not require that an alternative selection process be provided (5-304(a)).
  - **Ways to give the notice, each at least ten business days before the use (5-304(b) and (c)).** For candidates: clearly and conspicuously on the employment section of the website, in a job posting, or by U.S. mail or email. For employees considered for promotion: in a written policy or procedure that is provided to them, in a job posting, or by U.S. mail or email.
  - **Information about the data (section 20-871(b)(3) and 5-304(d)).** The employment section of the website must state, clearly and conspicuously, the retention policy for the AEDT data, the type of data collected for the AEDT, the source of the data, and how to ask for this information in writing. The employer or employment agency must provide it within 30 days of a written request. Where disclosure would violate local, state, or federal law or interfere with a law enforcement investigation, it does not disclose the information and explains why.

## Relationship to federal anti-discrimination law

The bias audit is built on the U.S. Equal Employment Opportunity Commission's EEO-1 Component 1 race/ethnicity and sex categories and is consistent with the Uniform Guidelines on Employee Selection Procedures (29 C.F.R. section 1607.4). Local Law 144 overlays, and does not displace, the employer's obligations under Title VII and the EEOC guidelines; a bias audit satisfying Local Law 144 is not a determination of compliance with federal anti-discrimination law.

## Enforcement

The DCWP enforces Local Law 144. Whoever violates the law or the DCWP rule is liable for a civil penalty of up to USD 500 for a first violation and for each further one on the same day, and of USD 500 to 1,500 for each later violation (Administrative Code section 20-872(a)). Each day on which an AEDT is used "in violation of this section" counts as a separate violation of section 20-871(a) (section 20-872(b)). Section 20-872 itself sets only penalties, so the library reads "this section" as section 20-871(a): use without a bias audit in time or without the published summary and distribution date. Each failure to give a candidate or employee a notice required by section 20-871(b), the information on the data included, is a separate violation too (section 20-872(c)). The city's corporation counsel, or a person whom it designates, can also go to court to have a violation corrected (section 20-873). The law does not limit the right of a candidate or employee to bring a civil action, or the powers of the city's commission on human rights (section 20-874).

## Limitations

- This annex is a consolidating per-regime view, not a substitute for the enacted law or for legal advice; the controlling texts are Administrative Code sections 20-870 to 20-874 and the DCWP rule (6 RCNY 5-300 to 5-304).
- **Which text this annex rests on.** The library holds Local Law 144 of 2021 as passed, which adds sections 20-870 to 20-874 to the Administrative Code, and the DCWP final rule as adopted. An adopter confirms in the current Administrative Code and Rules of the City of New York that these sections, the rule, and the amounts are unchanged.
- **Version-sensitive status.** Local Law 144 has been enforced since its enforcement-commencement date; that date and any subsequent amendment are maintained in [`governance/register-canonical-citations.md`](../../governance/register-canonical-citations.md), and the adopter confirms the current position upstream before committing to a compliance milestone.
- Detail that the rule leaves to practice (the form of the published summary, the statistical-significance judgment for using test data) is not fixed in the enacted text; the adopter confirms the current position against the rule as adopted.
- The corpus operational substance this annex references (the AI classification and impact-assessment workflow, the bias-testing controls) is maintained in [`ai/policy-ai-compliance.md`](../policy-ai-compliance.md) and the AI assessment procedures; on any divergence, those documents govern the operational procedure and this annex governs the per-regime framing.

## Framework alignment

| Requirement | NYC Local Law 144 / DCWP rule | NIST AI RMF 1.0 | ISO/IEC 42001:2023 |
| --- | --- | --- | --- |
| Independent bias audit within one year | 6 RCNY 5-301 | Measure, Manage | Clause 8.3 |
| Bias-audit data requirements | 6 RCNY 5-302 | Measure | Clause 8.3 |
| Published summary of audit results | 6 RCNY 5-303 | Govern | Annex A.8 |
| Candidate and employee notice | 6 RCNY 5-304 | Govern | Annex A.8 |
| Enforcement and penalties | Administrative Code sections 20-872 and 20-873 | Govern | Clause 9 |

---

**End of Document**
