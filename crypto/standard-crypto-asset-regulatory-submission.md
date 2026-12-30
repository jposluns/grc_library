# Crypto-Asset MiCA Regulatory Submission and Templated-Filing Standard

**Document Title:** Crypto-Asset MiCA Regulatory Submission and Templated-Filing Standard\
**Document Type:** Standard\
**Version:** 0.2.0\
**Date:** 2026-12-30\
**Owner:** Crypto-Asset Governance Approver\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`crypto/README.md`](README.md), [`crypto/framework-crypto-asset-governance.md`](framework-crypto-asset-governance.md), [`crypto/standard-crypto-asset-reserve-and-prudential-requirements.md`](standard-crypto-asset-reserve-and-prudential-requirements.md), [`crypto/standard-crypto-asset-white-paper-disclosure.md`](standard-crypto-asset-white-paper-disclosure.md), [`crypto/standard-crypto-asset-service-provider-vetting.md`](standard-crypto-asset-service-provider-vetting.md), [`compliance/financial-services/annex-mica-implementation.md`](../compliance/financial-services/annex-mica-implementation.md)\
**Classification:** Public\
**Category:** Crypto-Asset Governance\
**Review Frequency:** 6 to 12 months and upon material regulatory, submission-template, or filing-obligation change\
**Repository Path:** [`crypto/standard-crypto-asset-regulatory-submission.md`](standard-crypto-asset-regulatory-submission.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard states the organization-neutral controls that govern how a crypto-asset market participant prepares, attests, submits, and maintains the regulatory filings the Markets in Crypto-Assets Regulation (Regulation (EU) 2023/1114, MiCA) and its implementing and regulatory technical standards require: the asset-referenced-token issuer authorization application, the crypto-asset-service-provider authorization application, the notification by an already-authorized financial entity intending to provide crypto-asset services, and the ongoing obligations and event-driven notifications that follow authorization. It is the submitter-side control layer: what an applicant must assemble, how it attests to completeness and accuracy, which delegated-regulation form or template carries each submission, and how it keeps a submitted file current.

This standard is distinct from [`crypto/standard-crypto-asset-service-provider-vetting.md`](standard-crypto-asset-service-provider-vetting.md), which is written from the adopter-as-customer view (how an organization vets a third-party provider it engages); this standard is the applicant-as-submitter view (how an organization assembles its own regulatory submission). It cross-references [`crypto/standard-crypto-asset-reserve-and-prudential-requirements.md`](standard-crypto-asset-reserve-and-prudential-requirements.md) and [`crypto/standard-crypto-asset-white-paper-disclosure.md`](standard-crypto-asset-white-paper-disclosure.md) for the underlying reserve, prudential, and white-paper obligations whose evidence a submission carries, and the regulation-to-library navigation map is [`compliance/financial-services/annex-mica-implementation.md`](../compliance/financial-services/annex-mica-implementation.md).

This standard states the submission-governance controls and cites the article and delegated regulation at the point of use; it does not reproduce the implementing-technical-standard forms and templates verbatim.

## 2. Applicability

This standard applies to:

- An asset-referenced-token issuer applying for authorization under MiCA Article 18 (section 3.2).
- An issuer of an e-money token that notifies its intention and its white paper under MiCA Articles 48 and 51 (last paragraph of this section).
- A person applying for authorization as a crypto-asset service provider under MiCA Article 62 (section 3.3).
- A financial entity already authorized under Union law that intends to provide crypto-asset services and notifies its competent authority under MiCA Article 60 (section 3.5).
- Any authorized issuer or provider maintaining the ongoing obligations and event-driven notifications that follow authorization (section 3.6).

A credit institution issuing an asset-referenced token submits its white paper for approval under MiCA Article 17 rather than seeking Article 21 authorization, and notifies its competent authority at least 90 working days before it issues the token for the first time, with the information of Article 17(1)(b), points (i) to (viii). It makes no offer to the public and seeks no admission to trading before the authority has approved the white paper (Article 17(1)(a)) or while that notification is incomplete (Article 17(3)). While the deadline that the authority sets for missing information runs, the 90 working days are suspended (Article 17(3)). The Regulation (EU) 2025/1125 content set in section 3.2 governs the Article 18 authorization route, not this Article 17 route. An asset-referenced-token issuer whose offer is exempt from authorization under Article 16(2) does not file an Article 18 authorization application; it draws up its white paper (governed by [`crypto/standard-crypto-asset-white-paper-disclosure.md`](standard-crypto-asset-white-paper-disclosure.md)) and notifies it and, upon request, any marketing communications to its competent authority (Article 16(2)). What else binds such an exempt issuer is our reading. It follows from the wording of the articles; the issuer confirms it with its competent authority. Article 16(2) lifts only Article 16(1); it has no list of other articles that do not apply, as Article 17(4) has for credit institutions. So the rules that Title III sets for issuers of asset-referenced tokens in general stay: Articles 27, 29 to 40, 46, and 47, and Articles 22 and 23 where their conditions are met. Among them are marketing communications (Article 29), information to holders (Article 30), complaints handling (Article 31), the notice of changes to the management body (Article 33), governance (Article 34), own funds (Article 35), and the reserve of assets (Article 36); section 3.6 has the running duties. The approval of a modified white paper under Article 25 does not apply, because it presupposes an authorization under Article 21 or an approval under Article 17, except for a change in the context of Article 23, which Article 25(1) names separately. Article 28 covers only an approved white paper, but no marketing communication goes out before the white paper is published (Article 29(6)). Articles 36(9), 46(2), and 47(3) count their times from the authorization or the approval, which an exempt issuer does not have, and the law names no other date for it. Our reading and advice: it asks its competent authority for the dates.

An issuer of an e-money token offers it to the public or seeks its admission to trading only if it is authorized as a credit institution or as an electronic money institution (Article 48(1)(a); exceptions in Article 48(4) and (5)). It notifies its competent authority of its intention at least 40 working days before it offers the token or seeks that admission (Article 48(6)), unless the token is exempt under Article 48(5). It notifies its white paper at least 20 working days before publication (Article 51(11)), also where Article 48(4) or (5) exempts it (Article 48(7)), and publishes it before the offer or the admission to trading (Article 51(13)).

## 3. Requirements

### 3.1 Common submission spine and completeness attestation

Every MiCA authorization submission is assembled against the delegated regulation that specifies its required information, submitted on the standard form and template the paired implementing technical standard prescribes, and lodged through the channel the competent authority designates (an internet-portal upload where the implementing standard so provides). The submission carries the completeness attestation in the mandated terms, certifying that the information is true, accurate, complete, up to date, and not misleading, with any future-dated information identified as such (the asset-referenced-token attestation is in the ITS (EU) 2025/1126 Annex; the crypto-asset-service-provider attestation is in the ITS (EU) 2025/306 Annex).

Three filers need not send again identical information that they gave the same competent authority earlier, but only if they state expressly that it is still up to date: an issuer already authorized for another asset-referenced token (MiCA Article 18(3); wording in the ITS (EU) 2025/1126 Annex), a credit institution that issues another asset-referenced token (Article 17(2)), and a financial entity that notifies under Article 60 (Article 60(9)).

An incomplete application is notified to the applicant with a deadline for the missing information, and the substantive assessment runs from receipt of a complete application rather than from lodgement, while the completeness review begins on initial receipt (ITS (EU) 2025/1126 Article 2; MiCA Article 20). The applicant therefore treats completeness as the trigger and assembles the full evidence set before submitting.

### 3.2 Asset-referenced-token issuer authorization submission

An asset-referenced-token issuer's authorization application under MiCA Article 18 contains the information specified by Regulation (EU) 2025/1125 (based on Article 18(6)), submitted on the form and template of Regulation (EU) 2025/1126 (based on Article 18(7)):

- The identity and legal-status information of the applicant issuer (RTS (EU) 2025/1125 Article 1).
- A programme of operations setting out the business model, strategy, and risk assessment (Article 2).
- A legal opinion that the token is neither a crypto-asset excluded from MiCA under its Article 2(4) nor an e-money token (MiCA Article 18(2)(e)).
- A business plan explaining initial viability and ongoing sustainability over at least three years (Article 3).
- The internal-governance and structural-organization description: the organigram, the management-body terms of reference, the human and technical resources, and the code of conduct (Article 4).
- The internal-control framework: the compliance function, the risk-management framework, the information-and-communication-technology arrangements aligned with the Digital Operational Resilience Act (Regulation (EU) 2022/2554), and business-continuity arrangements (Article 5).
- The liquidity-management, reserve-of-assets, and redemption-right evidence: reserve constitution, composition, and segregation, the stabilization-mechanism policy, an outline of the recovery plan, and the redemption plan (Article 6), for which the operational controls are carried by [`crypto/standard-crypto-asset-reserve-and-prudential-requirements.md`](standard-crypto-asset-reserve-and-prudential-requirements.md).
- The fit-and-proper evidence for each management-body member: good repute, knowledge, skills, experience, and sufficient time commitment (Article 7).
- The identity and suitability of shareholders and members with qualifying holdings, with the qualifying-holding assessment following Regulation (EU) 2025/413 (Article 8).
- The complaints-handling procedures and the contractual arrangements with third-party entities (MiCA Article 18(2)(q) and (m)) and, where applicable, the controls of cooperating crypto-asset service providers against money laundering and terrorist financing, and the list of host Member States (MiCA Article 18(2)(g) and (r)).

The application also incorporates the asset-referenced-token white paper, whose content controls are in [`crypto/standard-crypto-asset-white-paper-disclosure.md`](standard-crypto-asset-white-paper-disclosure.md); on authorization that white paper is deemed approved (MiCA Article 21(1)).

After submission, and before the offer to the public or the admission to trading, the applicant should inform the competent authority of any change to the information in the application that could be relevant for its assessment (RTS (EU) 2025/1125, recital 2). A change to the management body is such a change: the applicant sends the Article 7 evidence for each new member. MiCA Article 33 requires issuers to notify such a change immediately, and an applicant issuer is defined as an issuer who applies (Article 3(1), point (11)); that Article 33 therefore binds the applicant too is an inference from the wording.

### 3.3 Crypto-asset-service-provider authorization submission

A person seeking authorization as a crypto-asset service provider under MiCA Article 62 assembles the information specified by Regulation (EU) 2025/305 (based on Article 62(5)) and submits it on the form of Regulation (EU) 2025/306 (based on Article 62(6)):

- General identity and legal-status information (RTS (EU) 2025/305 Article 1).
- A programme of operations over three years (Article 2).
- The prudential safeguards evidence for the Article 67 requirement (Article 3).
- The governance, internal-control, and conflicts-of-interest arrangements (Article 4).
- The business-continuity plan (Article 5) and the arrangements against money laundering and terrorist financing (Article 6).
- The evidence on the members of the management body (Article 7) and on shareholders or members with qualifying holdings (Article 8).
- The information-and-communication-technology systems and security arrangements (Article 9), and the complaints-handling procedures (Article 11).
- The segregation of clients' crypto-assets and funds, where the applicant intends to hold clients' crypto-assets, the means of access to them, or clients' funds other than e-money tokens (Article 10).
- The service-specific modules for the services the applicant intends to provide, keyed to the MiCA Article 62(2) points, including the custody-and-administration standard client agreement (Article 75(1)), the trading-platform operating rules and market-abuse-detection arrangements, and the further per-service modules (RTS (EU) 2025/305 Articles 12 to 17, section 3.4).

The competent authority acknowledges receipt of the application (ITS (EU) 2025/306 Article 3; MiCA Article 63). Until the decision, the applicant notifies it of any change to the information in the application, without undue delay and on the form in the Annex; the time limit for the decision (MiCA Article 63(9)) then starts from the receipt of the updated information (ITS (EU) 2025/306 Article 4(1) and (2)).

### 3.4 Service-specific submission modules

Where the applicant intends to provide a specific crypto-asset service, it files the corresponding evidence: for custody and administration, the standard client agreement (Regulation (EU) 2025/305 Article 12, MiCA Article 75(1)) and the register of positions (MiCA Article 75(2)); for operating a trading platform, the operating rules, admission criteria, and market-abuse-detection and reporting arrangements (Article 13); for execution of orders, the execution and best-execution arrangements (Article 15); for reception and transmission of orders, the procedures and arrangements evidencing MiCA Article 80 compliance (Article 2(2)); for placing, the conflicts-of-interest procedures and the MiCA Article 79 arrangements (Article 2(3)); for exchange of crypto-assets, the commercial policy and pricing methodology (Article 14); and the further per-service modules of Regulation (EU) 2025/305 for advice, portfolio management, and transfer services. A module is filed for each service sought and omitted for services not sought.

### 3.5 Financial-entity notification submission

A financial entity already authorized under Union law that intends to provide crypto-asset services notifies its competent authority under MiCA Article 60, at least 40 working days before it begins, assembling the information specified by Regulation (EU) 2025/303 (based on Article 60(13)) on the form of Regulation (EU) 2025/304 (based on Article 60(14)):

- A programme of operations over three years (RTS (EU) 2025/303 Article 1, MiCA Article 60(7)(a)).
- A business-continuity plan (Article 2, MiCA Article 60(7)(b)(iii)).
- The anti-money-laundering and countering-the-financing-of-terrorism arrangements (Article 3).
- The information-and-communication-technology systems and security arrangements (Article 4), the segregation of clients' crypto-assets and funds, where the entity intends to hold them or the means of access to clients' crypto-assets (Article 5; not for e-money tokens held as funds), and the evidence for each service notified (Articles 6 to 11).

Article 60 opens only these services to each type of entity: to a credit institution, the services it notifies (60(1)); to a central securities depository, custody and administration (60(2)); to an investment firm, services equivalent to those it is authorized for (60(3)); to an electronic money institution, custody, administration, and transfer for the e-money tokens it issues (60(4)); to a management company of UCITS or a manager of alternative investment funds, services equivalent to those it is authorized for (60(5)); and to a market operator, the operation of a trading platform (60(6)). For any other service, this route is not open. The authority checks within 20 working days whether the notification is complete; the entity does not begin while it is incomplete, and the 40 working days are suspended while the deadline that the authority sets for missing information runs (60(8)).

The notification is a leaner filing than a full authorization because the notifying entity already holds an authorization whose governance and prudential base the competent authority has assessed. The competent authority acknowledges the notification within five working days (ITS (EU) 2025/304 Article 3), and the notifying entity notifies the competent authority of any change to the notified information, without undue delay and on the form in the Annex (ITS (EU) 2025/304 Article 4). For information that the authority already holds, see section 3.1.

### 3.6 Ongoing obligations and event-driven notifications

After authorization, the issuer or provider maintains the records, policies, and procedures the delegated regulations require and makes the event-driven notifications MiCA sets:

- Record-keeping: a crypto-asset service provider keeps the records the record-keeping regulation lists, retained and kept at the competent authority's disposal (Regulation (EU) 2025/1140) for five years, or for up to seven where the authority so requests before the five have elapsed, and provided to clients on request (MiCA Article 68(9)).
- Order-book records: a trading-platform crypto-asset service provider records each order in the prescribed electronic, machine-readable format and keeps it at the authority's disposal (Regulation (EU) 2025/416) for at least five years (MiCA Article 76(15)).
- Reports on asset-referenced tokens: for each token with an issue value above EUR 100 000 000, or below it where the competent authority so requires, the issuer reports quarterly the data of MiCA Article 22(1); a crypto-asset service provider that provides services related to the token gives the issuer the information it needs for that report, including on transactions outside the distributed ledger (Article 22(3)). Where the token's use as a means of exchange exceeds the thresholds of Article 23(1), the issuer stops issuing it and submits a plan within 40 working days.
- Recovery plan and redemption plan: the time limits are in section 3.11 of [`crypto/standard-crypto-asset-reserve-and-prudential-requirements.md`](standard-crypto-asset-reserve-and-prudential-requirements.md).
- Remuneration governance: an issuer of a significant asset-referenced token or significant e-money token, and a non-significant issuer where the competent authority so requires, maintains the remuneration-policy governance arrangements (Regulation (EU) 2025/418).
- Complaints handling: an issuer and any third-party distributor establishes and maintains the complaints-handling procedures (Regulation (EU) 2025/293 for asset-referenced tokens, and the paired instrument for crypto-asset service providers).
- Conflicts-of-interest policy: the policy content the conflicts regulations specify (Regulation (EU) 2025/1141 for issuers under MiCA Article 32(5), and Regulation (EU) 2025/1142 for crypto-asset service providers under Article 72(5)).

The issuer of an asset-referenced token notifies the competent authority immediately of any change to its management body, with all the information needed to assess compliance with Article 34(2) (MiCA Article 33). A crypto-asset service provider does so without delay and before a new member starts to act, with all the information needed to assess compliance with Article 68 (MiCA Article 69); it also notifies any change to the information on which its authorization was granted (ITS (EU) 2025/306 Article 4(3)).

A white paper is modified under MiCA Article 25 for an asset-referenced token after an authorization under Article 21 or an approval under Article 17: the issuer notifies the intended change at least 30 working days before it takes effect and submits a draft modified white paper for approval. For an e-money token, Article 51(12) applies. Both are in section 3.8 of [`crypto/standard-crypto-asset-white-paper-disclosure.md`](standard-crypto-asset-white-paper-disclosure.md).

## 4. Evidence requirements

Evidence for this standard comprises the assembled submission file for each authorization or notification lodged, on the prescribed form and template; the completeness attestation in the mandated terms; the competent-authority acknowledgement of receipt and the recorded date of receipt of the complete application; the per-service evidence modules filed for the services sought; the record-keeping, order-book, remuneration, complaints, and conflicts records and policies maintained after authorization; and the change log showing each change notified to the competent authority without undue delay.

## 5. Limitations

This standard states organization-neutral submission-governance controls grounded in MiCA Level 1 (Regulation (EU) 2023/1114) and the enumerated implementing and regulatory technical standards; it is not legal advice, and an adopter confirms the current consolidated text and any amending or superseding delegated act against the authoritative source before relying on a specific instrument. It states the controls and cites the article and delegated regulation at the point of use; it does not reproduce the implementing-technical-standard forms and templates verbatim, and where a delegated instrument referenced by the submission regime is not held it is acquired or the reliance waits. This standard governs the submission and filing lifecycle; the underlying reserve, prudential, white-paper, and custody obligations whose evidence a submission carries are governed by the related crypto-asset standards.

**End of Document**
