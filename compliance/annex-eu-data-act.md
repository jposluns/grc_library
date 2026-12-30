# EU Data Act Annex

**Document Title:** EU Data Act Annex\
**Document Type:** Annex\
**Version:** 0.1.1\
**Date:** 2026-12-30\
**Owner:** Chief Compliance Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`compliance/annex-eu-cyber-resilience-act.md`](annex-eu-cyber-resilience-act.md), [`supply-chain/standard-cloud-exit-and-data-portability.md`](../supply-chain/standard-cloud-exit-and-data-portability.md)\
**Classification:** Public\
**Category:** Compliance: Cross-Sector\
**Review Frequency:** Annual and upon amendment\
**Repository Path:** [`compliance/annex-eu-data-act.md`](annex-eu-data-act.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This annex explains Regulation (EU) 2023/2854. Bracketed numbers are its articles. "The Commission says" marks Recommendation (EU) 2026/2394 or, "for cars", guidance C/2025/5026; neither is law or binds courts. "Our reading" marks what none of them states.

## Does the act bind you?

**Your roles** (1(3)):

- **Manufacturer** of connected products placed on the EU market commercially, paid or free (2(21)-(22)): things, such as cars or machines, that collect data on their use or surroundings and can pass them on, even only by cable or on the device (2(5)). The act does not define "manufacturer"; our reading: it can also be a firm that has them made and supplies them under its own name.
- **Related service provider:** its digital service is needed for a product function, or later adds to or adapts one (2(6)).
- **Seller, rentor, or lessor** of these products (3(2)).
- **Data holder:** has the right or duty to use and share the data (2(13)); perhaps the manufacturer, no GDPR processor (recital 22).
- **User:** a person, firm, or public body in the EU that owns, rents, or leases the product, or receives the service (2(12)).
- **Third party:** gets data at the user's request (5(1)), such as a repair firm. If the user hands you the data directly, the act does not say whether Article 6 binds you: it names only data made available under Article 5 (6(1)). Our reading: follow it as a precaution; your contract with the user and data protection law count anyway. Firms that get data under other EU-based law are bound too (1(3)(d), 2(14)).
- **Gatekeeper:** a designated large platform. It cannot be a third party, nor ask for or accept such data from users (5(3)).
- **Any firm** with data terms in a contract with another firm (13).
- **Public body** or EU institution requesting data (14).
- **Any legal person** holding data that such a body needs, except public bodies (14).
- **Cloud provider** with EU customers: infrastructure, platforms, or software on demand ("data processing services", 2(8)).
- **Data space participant**.
- **Smart contracts:** the vendor of applications using them or, if there is none, whoever deploys them for others by trade (36(1)).

**Virtual assistants** count when interacting with these products or services (1(4)).

**Outside the EU?** Manufacturers, service and cloud providers, and data holders supplying recipients in the EU are bound (1(3)). Whoever supplies products or services there needs an EU legal representative (37(11)).

**Left out:** products mainly handling data for others than the user (2(5)); prototypes (recital 14); content, such as films (1(2)(a)); insights derived through further investment (recital 15). From Articles 4 and 5 only: data by design not stored or sent outside the product (recital 20).

**Small firms:** Articles 3 to 6 do not cover products made or designed, or services provided, by micro and small enterprises (7(1)): under 50 staff, and turnover or balance sheet up to EUR 10 million (Recommendation 2003/361/EC).

- Small shops and data holders stay bound where they are not themselves the maker or service provider (3(2), 7(1), recital 41).
- Subcontractors, and firms with a partner or linked enterprise that is not itself micro or small (a medium-sized one, for example), get no relief.
- Medium-sized firms (under 250 staff; turnover up to EUR 50 million or balance sheet up to EUR 43 million) are exempt in their first year at that size, and for each product's first year on the market, with the same exceptions (recital 41).
- Our reading: small cloud providers get no relief.

## Dates (Article 50)

- **12 September 2025:** the act in general; unfair-terms rules for later contracts.
- **12 September 2026:** design duty (3(1)), for products placed on the market later, and their services.
- **12 January 2027:** from this day, no switching charges (29(1)).
- **12 September 2027:** unfair-terms rules for older contracts, if indefinite or running until at least 11 January 2034.

Our reading: design duty apart, older products and cloud contracts are covered.

## Manufacturers, sellers, and service providers

- **Design:** by default, users reach data and explanatory metadata easily, securely, free, in a comprehensive, structured, commonly used, machine-readable format, and, where relevant and technically feasible, directly (3(1)).
- **Sellers, rentors, and lessors** state before the contract: data type, format, and volume; whether the product is capable of generating data continuously and in real time; storage place and duration; how to access, retrieve, or erase; terms and service quality (3(2)).
- **Service providers** state before the contract: data nature, volume, frequency, access, and storage; who uses them and why; the data holder and its contacts; how to start and stop sharing; complaint right; whether the data holder holds trade secrets in the data or, if not, who does; contract duration and ending (3(3)).

## Data holders

**On request, give the data** to users who cannot reach them directly (4(1)), or to a third party that any user chooses (5(1)): free for the user, with metadata, promptly, easily, securely, in your own quality and a comprehensive, structured, commonly used, machine-readable format, and, where relevant and technically feasible, continuously and in real time.

**Recipients outside the EU:** Article 5(1) makes no exception for them. The Commission says you owe them nothing, because the act covers recipients in the EU (1(3)(d)).

**Which data?** Raw data, and data prepared only to be understood, such as speed (recital 15), if lawfully obtainable without disproportionate effort (2(17)). Product data count only if designed to be retrievable (2(15)); for related service data, the act sets no such condition (2(16)).

The Commission says, for cars only:

- averages, fuel use, and fault codes count;
- driving scores and most predictions do not, but usually the data behind them do;
- data you could fetch but do not may count.

**Personal data of others**, such as drivers: give them only with a legal basis under GDPR Article 6 and, where relevant, further conditions (4(12), 5(7)). Data protection law prevails (1(5)).

**Exception:** third parties get no data from tests of products, substances, or processes not yet marketed, unless a contract allows it (5(2)).

**You must also:**

- ask for and log only what is necessary (4(5), 5(4));
- use non-personal data only under a contract with the user (4(13)) and, the Commission says, each later or additional user;
- where relevant, bind third parties by contract not to pass data on (4(14)).

**You must not:**

- hinder users' choices, for example by biased design (4(4));
- block users' or third parties' rights by technical protection (11(1));
- use the data to learn things that could weaken the user in its market (4(13));
- do the same to the third party, unless it agrees and has the technical means to withdraw its permission easily at any time (5(6));
- give non-personal product data to others, except to fulfil the user's contract (4(14)).

**Selling these data:** the act does not mention sale and allows only what fulfils the user's contract (4(14)). The Commission says that contract may allow even sale, if the user agrees, perhaps for pay. Courts may be stricter.

Terms reducing users' rights to their detriment do not bind them (7(2)). The Commission says business users may accept narrow, temporary limits that do not harm them.

**Refusing for safety:** you and the user may agree limits if sharing could undermine legal product security requirements and seriously harm people (4(2)).

**Refusing for trade secrets:** their mere existence is no reason (recital 31).

- First identify them and agree safeguards (4(6), 5(9)).
- If that fails, or safeguards are broken, you may withhold or suspend these data (4(7), 5(10)).
- If the secret is yours and you show that sharing, despite safeguards, would very likely cause you serious economic damage, you may refuse specific data (4(8), 5(11)).

**Each time:**

- Notify the competent authority (4(2), 4(7)-(8), 5(10)-(11)).
- For trade secrets, promptly give the user or third party written reasons.
- For safety, the act has no rule on telling the user, who may challenge the refusal (4(3)) but can do so only if they know of it.

**If you are refused data**, you may complain to that authority, sue, or agree on a certified dispute body (4(3), 4(9), 5(12)). If you win there, the data holder pays the fees and your reasonable expenses. If you lose, you owe it nothing, unless clearly in bad faith (10(3)).

## Users and third parties

Users may use the data for any lawful purpose, and may give them to a third party themselves (recital 30). For personal data of others, a firm as user needs a legal basis under the GDPR and should inform those persons (recital 34).

**Neither users nor third parties may** (4(10)-(11), 5(5), 6(2), 11(1)):

- use the data, or share them, for a competing product; a competing repair service is allowed;
- study the data holder's business or, as user, the manufacturer's;
- use coercion or exploit security gaps to get access to data;
- alter or remove technical protection without consent.

**Third parties must** (6; for data straight from the user, see "Your roles"):

- use data, and pass them on, only as agreed with the user and, for personal data, only as data protection law also allows (6(1));
- erase them once unneeded (non-personal data: unless agreed otherwise);
- keep agreed safeguards.

**Third parties must not** (6(2)):

- hinder users' choices;
- stop consumers sharing their data;
- profile people, unless the requested service needs it;
- pass data on without a contract with the user, or to someone who does not take the measures agreed with the data holder to protect trade secrets;
- pass data on to a gatekeeper;
- harm product security.

**After misuse**, third parties must on request (11(2)-(3)):

- erase the data;
- tell the user;
- pay compensation;
- stop making, selling, and using what they built on the data, and destroy infringing goods, if there is a serious risk of significant harm or this would not be disproportionate (11(2)(b)).

Users who remove protection or break safeguards face the same, and so does whoever gets the data from a user through a breach of the act (11(4)). Users have the same rights as the data holder if a third party hinders their choices or profiles people without need (11(5)).

## Terms and pay between firms

Articles 8 to 12 apply if you must share data with a business:

- because a user asked (12(1); the Commission says so too); or
- under an EU law, or national law based on one, that entered into force after 12 September 2025 (50).

**The data holder must:**

- offer fair, reasonable, non-discriminatory, transparent terms (8(1));
- on reasoned request, show equal treatment (8(3));
- supply no recipient, exclusive or not, unless the user asked (8(4)); the Commission says another law may still require sharing;
- explain how the pay was calculated (9(7)).

**Pay** must be reasonable and non-discriminatory and may include a margin (9(1)). Both sides consider (9(2)):

- the costs of providing the data, such as for formatting, sending, and storing;
- any investments in collecting and producing the data; the Commission says these count only within the margin.

Micro, small, and medium-sized enterprises and non-profit research organizations, unless a partner or linked enterprise is larger than medium-sized, pay at most the cost of providing, not collecting, data (9(4), recital 47).

Certified bodies settle disputes, also on cloud switching, within 90 days of the request, binding only if both sides agreed beforehand (10).

### Unfair terms (Article 13)

Between firms, an unfair term on data access, use, or related liability does not bind a firm that tried in vain to negotiate it. The other side must prove otherwise (13(6)). The rest stays valid if it can stand alone (13(7)). A term is not unfair if it reflects mandatory EU law, or EU rules that would apply without it (13(2)).

**Test:** a term on neither list is unfair if it grossly departs from good commercial practice, contrary to good faith (13(3), recital 62).

**Always unfair** (13(4)), if they favour the other side:

- no or only limited liability for intent or gross negligence;
- no remedies or liability for breach;
- sole right to judge data conformity or interpret the contract.

**Presumed unfair** (13(5)):

- inappropriate limits on remedies or liability;
- more liability for you;
- seriously harmful use of your data;
- barring you from using or copying your data;
- barring you from leaving in reasonable time;
- letting the other side end the contract at unreasonably short notice without serious grounds;
- major price or data changes without valid reason and right to leave.

**Not covered** (13(8)): main subject matter; adequacy of the price. Nobody can contract out (13(9)).

## Model contracts

The Commission recommends models that you may use, change, or ignore (41; OJ L, 2026/2394):

- **Annex II:** data holder and user.
- **III:** user and third party.
- **IV:** data holder and third party, if a user asks; adapted, if another law requires sharing.
- **V:** firms sharing voluntarily.
- **VI to XII:** cloud provider and customer.

For consumers, add what consumer law requires. The cloud clauses leave out the GDPR.

## Requests by public bodies

Public bodies and EU institutions can demand data under this act only for (15):

- **a public emergency**, such as a flood, once officially determined or declared (2(29)), if not obtainable otherwise in time;
- **another public task set by law**, such as official statistics or recovery after an emergency.

For another public task, they can demand:

- only non-personal data (15(1)(b));
- only after all other means, such as buying them. For official statistics, they need not show that they tried to buy where national law forbids it (15(3));
- nothing from micro and small enterprises (15(2)).

Offences, customs, and tax are excluded; other reporting duties remain (16).

### The public body

**Write a proportionate request** stating the data, need, purpose, and duration of use; when the data will be erased, if possible; why this data holder; other recipients; legal basis; deadlines to supply and to object; and penalties (17(1)-(2)).

**Also:**

- Ask for personal data only in emergencies, if others do not suffice, and pseudonymized; state how you will protect them and whether the data holder can anonymize them first (17(1)(g), 17(2)(e)).
- If you do, promptly notify your data protection authority (17(2)(i)).
- Send the request to your Member State's data coordinator, who publishes it unless that risks public security. EU institutions publish theirs (17(2)(g)-(h)).
- If the data holder is in another Member State, or you are an EU institution, first notify the authority there, which examines the request (22(3)-(4)).

**Afterwards:**

- Use data only for the purpose (19(1)(a)), never to compete (19(2)).
- Protect them and, for personal data, the rights of the persons concerned (19(1)(b)); data protection law binds you too (1(5)).
- Take safeguards before receiving trade secrets (19(3)).
- Erase them once unneeded, unless archiving law requires them, and tell the data holder and the researchers or statistical offices that received them (19(1)(c)).
- Share them only with other bodies, contractors under a published agreement, statistical offices, or researchers. The last two must be non-profit or have a public-interest mission recognized by law, and not be under significant commercial influence likely to give preferential access to the results (21(2)). Tell the data holder (17(3)-(4), 21). Contractors, statistical offices, and researchers have the duties of Article 19 too, also for personal data (17(4), 21(3)); the last two may keep data up to six months longer (21(4)).

### The data holder

- **Supply** promptly (18(1)).
- **Decline or seek changes** promptly, within 5 (emergencies) or 30 (otherwise) working days (18(2)), if you do not control the data, the request breaks the rules, or another body asked for the same purpose without reporting erasure.
- **Name** that body (18(3)).
- **Personal data:** anonymize them; pseudonymize only if the request requires personal data (18(4)).
- **Pay:** costs and a reasonable margin (20(2)); never for official statistics where national law forbids buying data (20(4)).
- **Pay in emergencies:** only if micro or small (20(3)); others may ask for public thanks (20(1)).
- **Disputes** go to your competent authority (18(5)).

## Switching cloud services

A written contract, available before signature (25(1)), must contain (25(2)-(5)):

- **Choice:** switch provider, move in-house, or only erase.
- **Notice:** at most two months.
- **Transition:** at most 30 calendar days, with continued service, security, and reasonable help. The customer may extend once, for a period of its choice.
- **If technically unfeasible:** the provider says why within 14 working days of the request and sets at most seven months.
- **Exit support** by the provider.
- **Movable data:** a full list, with at least all exportable data.
- **Excluded data:** a full list of internal data kept back as trade secrets; this must not impede or delay the switch (25(2)(f)).
- **Retrieval:** at least 30 calendar days after the transition.
- **Erasure:** then in full, if the switch succeeded.
- **End:** automatic on completed switch or, for erasure only, when notice ends; the provider must tell the customer that it has ended (25(2)(c)).
- **Charges:** any switching charges.

**Providers must also:**

- remove obstacles to leaving, moving data, or using several providers (23);
- explain switching procedures and known limits (26);
- point to an online register of data formats (26);
- name in the contract a website showing infrastructure jurisdiction and protection against foreign access (28);
- before the contract, and publicly, state fees, early termination penalties, and switching charges (29(4), 29(6));
- name hard-to-move services, also publicly (29(5)-(6)).

**For infrastructure**, reasonably help reach comparable functions at the new provider (30(1)).

**For platforms and software**:

- offer free open interfaces (30(2));
- support EU-listed standards from 12 months after listing (30(3)) or, if none is listed, export data on request in a common machine-readable format (30(5)).

Everyone involved, including the customer and the new provider, must cooperate in good faith (27).

**Charges:**

- Until 12 January 2027: at most direct switching costs (29(2)-(3)).
- From that day: none, not even for data transfer (29(1)) or, the Commission says, switching tools; our reading: not for a switch already under way either.
- Still allowed: standard fees, early termination penalties (2(36)), and, at cost, transfers for parallel use (34(2)).

**Exempt** (31); the provider must say so before the contract:

- Services built mostly for one customer and not offered broadly: no rules on comparable functions, charges, or listed standards.
- Limited-time test versions: none of Articles 23 to 31.

## Foreign authorities (Article 32)

This article binds providers of data processing services (cloud providers). Other data holders stay bound by Article 4(14), on giving product data to others, and by data protection law (1(5)); our reading: also when a foreign court orders them to give data. For non-personal data in the EU, these providers must take all adequate measures against access by non-EU governments that conflicts with EU or national law.

They may obey orders that could break that law only:

- under an international agreement in force with the EU or a member state; only then can a foreign order be recognized or enforced (Article 32(2)); or
- if the foreign law requires reasoned, proportionate, specific orders and a court there reviews objections and can weigh EU-protected interests.

They may ask the national body whether these conditions are met. They may refuse if it finds that they are not, or does not reply within one month (32(3)). They must:

- ask that body if national security or defence may be affected (32(3));
- give only the minimum;
- first tell the customer, unless law enforcement requires silence.

## Smart contracts and data spaces

**Smart contracts** for data sharing must be robust, access-controlled, stoppable, archivable, and true to the agreement; the vendor or, if there is none, whoever deploys them for others by trade must assess conformity, then declare it (36(1)-(2)).

**Data space participants** offering data describe them and how to access them (33).

## Penalties and complaints

Member States set penalties (40(1)). Within their competence, these may also fine:

- **Data protection authorities**, for Articles 3 to 12 and 14 to 22: up to EUR 20 million or, for undertakings, 4% of worldwide annual turnover, if higher (40(4); GDPR Article 83(5)).
- **The European Data Protection Supervisor**, which watches over EU institutions (37(3)), for Articles 14 to 22 (40(5)).

Anyone wronged may complain to the authority where they live, work, or are established (38(1)); the Commission keeps a public register (37(7)).

## Library pages that help

For requests from users, public bodies, and foreign authorities: the [EU Data Act Requests Procedure](procedure-eu-data-act-requests.md) says who decides, by when, and what is recorded.

For cloud customers only:

- [Cloud Exit and Data Portability](../supply-chain/standard-cloud-exit-and-data-portability.md): contract terms, formats, exit plan. It asks for at least 30 days of export after termination and, for Tier 1 and 2, of exit help, which the customer may extend once. Where the act applies, its limits on notice, transition, retrieval, and charges are the minimum in every tier (section 4, item 5).
- [Supplier Exit and Data Return](../supply-chain/procedure-supplier-exit-and-data-return.md): steps for leaving.

## Limitations

Sources: the act as published on 22 December 2023, its corrigendum (OJ L, 2024/90790; a point number only), and both Commission texts. On 28 December 2026 the official database showed no amending act. The proposal COM(2025) 837, not law, would change rules on trade secrets, public bodies, some older cloud contracts, and smart contracts. Duties to make data available under EU laws in force by 11 January 2024, for example for one sector, stay as they are (44(1)); this page does not list them. Not considered: Commission guidelines on pay (9(5)), cloud standards, national rules. Not legal advice.

---

**End of Document**
