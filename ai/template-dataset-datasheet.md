# Dataset Datasheet Template

**Document Title:** Dataset Datasheet Template\
**Document Type:** Template\
**Version:** 1.1.0\
**Date:** 2026-12-31\
**Owner:** AI Data Steward\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`ai/framework-ai-model-documentation-and-transparency.md`](framework-ai-model-documentation-and-transparency.md), [`ai/template-ai-system-register.md`](template-ai-system-register.md), [`ai/template-model-card.md`](template-model-card.md), [`ai/template-system-card.md`](template-system-card.md), [`ai/procedure-training-data-governance.md`](procedure-training-data-governance.md), [`ai/standard-ai-data-quality-and-readiness-validation.md`](standard-ai-data-quality-and-readiness-validation.md), [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`privacy/standard-pseudonymization-and-anonymization.md`](../privacy/standard-pseudonymization-and-anonymization.md)\
**Classification:** Public\
**Category:** AI Governance\
**Review Frequency:** On material change to the dataset and at least annually\
**Repository Path:** [`ai/template-dataset-datasheet.md`](template-dataset-datasheet.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This template captures the documentation accompanying any dataset used by the organization for training, fine-tuning, evaluation, retrieval, or other AI processing. It is based on the datasheets-for-datasets pattern and is required for every dataset in the AI System Register. Each dataset has one datasheet; the datasheet evolves with the dataset and is versioned alongside it.

---

## Scope

This template applies to all datasets that influence model behaviour: training, fine-tuning, reinforcement-learning feedback, evaluation, retrieval-augmented generation knowledge bases, prompt example libraries, and synthetic-data generation seeds. It applies regardless of whether the dataset originated internally, was licensed from a supplier, was crawled or scraped under a documented basis, or was synthetically generated.

---

## Section 1: motivation

| Field | Required content |
| --- | --- |
| Dataset purpose | Why the dataset was created or acquired |
| Intended use cases | Specific models or systems this dataset supports |
| Out-of-scope uses | Uses for which the dataset must not be employed |
| Funding or commission | If the dataset was commissioned, by whom |
| Date created | Original creation date |
| Date acquired | Date the organization acquired or generated this dataset |

---

## Section 2: composition

| Field | Required content |
| --- | --- |
| Modality | Text, image, audio, video, tabular, multimodal, embedding |
| Size | Number of records, total bytes, token count, hours of audio, etc. |
| Unit of record | What a single record represents (a document, a sentence pair, an image with caption, a user session) |
| Sampling method | Random, stratified, exhaustive, curated, scraped under defined rules |
| Subgroups | Demographic, geographic, language, topical subgroups present in the dataset |
| Imbalance assessment | Documented imbalance across subgroups |
| Labels | Whether records are labelled; label taxonomy; label provenance |
| Confidence in labels | Inter-annotator agreement or other quality metric |
| Measured quality characteristics | The ISO/IEC 5259-2:2024 data-quality characteristics selected for this dataset, and why |
| Quality measures, targets, and results | Per selected characteristic: the measure, its target value, and the measured result (ISO/IEC 5259-2:2024 Clause 8); whether the dataset meets its data-quality requirements, with an improvement plan where it does not |
| Missing data | Categories of records with missing fields and the imputation approach if any |
| Personal data | Whether the dataset contains personal data; if yes, identifiability tier per the pseudonymization standard |
| Special-category data | Whether GDPR Article 9 categories or equivalents are present |
| Children's data | Whether subjects below the age of digital consent are represented |
| Confidential or restricted business data | Whether business-sensitive content is present |
| Real, synthetic, or semi-synthetic | Whether the data is real, synthetic, or semi-synthetic (ISO/IEC 42005:2025 Clause 6.4.2); if synthetic or semi-synthetic, the generation method and the seed dataset, and whether outputs are labelled as synthetic |

---

## Section 3: collection process

| Field | Required content |
| --- | --- |
| Data sources | Identification of each source contributing records |
| Collection mechanism | How records were collected (API ingestion, scraping, manual curation, sensor capture, simulation, generation) |
| Lawful basis for processing personal data | GDPR Article 6 basis and Article 9 condition where applicable; equivalent in other regimes |
| Consent evidence | If consent is the basis, the consent capture mechanism and the retention of evidence |
| Crawl ethics and licensing | If crawled or scraped, the robots-policy adherence and the source-licence assessment |
| Acquisition contract | If acquired from a supplier, the contractual identifier and the use rights |
| Personal data subject notification | When subjects were notified, or rationale for not notifying |
| Data subject rights mechanism | How subjects exercise rights against this dataset |
| Date range of collection | Period during which the data was generated by subjects |
| Subject withdrawal handling | How withdrawal cascades into model retraining or removal |
| Geographical scope of collection | Countries where collection occurred |
| Cross-border transfer | Where the data was transferred to (engages the cross-border data flow register) |

---

## Section 4: preprocessing, cleaning, labelling

| Field | Required content |
| --- | --- |
| Cleaning steps | Deduplication, normalization, language filtering, quality filtering, toxicity filtering |
| Labelling process | Crowdsourced, expert, model-assisted, automated; labeller training and demographics where relevant |
| Labelling inspection | The inspection approach (sample, peer, or full), the sample proportion, and the pass criteria against the dataset's acceptance criteria (ISO/IEC 5259-4:2024 Clause 8.4); stricter inspection for outsourced or crowdsourced labelling |
| Labeller compensation and conditions | Where applicable for crowdsourced labelling |
| Filtering biases introduced | Specific filtering decisions that may bias downstream model behaviour |
| Sensitive-content removal | Removal or marking of NSFW, CSAM, hate speech, PII; the technical method |
| De-identification or pseudonymization | If applied, the technique per the pseudonymization standard; residual re-identification risk |
| Versioning | Cleaning-pipeline version producing this dataset version |

---

## Section 5: uses

| Field | Required content |
| --- | --- |
| Tasks supported | Specific tasks the dataset has been used for |
| Models or systems trained or fine-tuned on this dataset | Cross-reference to the AI System Register and the model registry |
| Evaluation usage | Whether the dataset is used for evaluation; warning about train-test contamination if both; this entry feeds the contamination record of [`ai/standard-ai-testing-validation-and-documentation.md`](standard-ai-testing-validation-and-documentation.md) Section 5.6 |
| Restrictions on use | Contractual, ethical, or legal restrictions |
| Downstream impact known | Documented downstream model behaviour traced to this dataset |
| Restrictions on republication | Whether this dataset can be shared externally, with whom, under what terms |

---

## Section 6: distribution

| Field | Required content |
| --- | --- |
| Distribution scope | Internal only; restricted to named teams; specific external partners |
| Distribution mechanism | Cloud storage, internal data catalogue, secure transfer |
| Access control | The access model and the recertification cadence |
| Licence (if distributed externally) | The licence terms applied |
| Provenance signing | Whether the dataset is cryptographically signed by the producer |

---

## Section 7: maintenance

| Field | Required content |
| --- | --- |
| Maintainer | Role accountable for the dataset |
| Update cadence | How often the dataset is refreshed |
| Versioning scheme | How dataset versions are tracked |
| Deprecation policy | When and how older versions are retired |
| Erasure handling | How data subject erasure requests propagate into this dataset and into derived models |
| Drift monitoring | Whether statistical drift in incoming data is monitored against this dataset baseline |
| End-of-life plan | What happens to the dataset, derived models, and embeddings when the dataset is retired |

---

## Section 8: ethical considerations

| Field | Required content |
| --- | --- |
| Documented harms | Known or reasonably foreseeable harms from misuse |
| Fairness assessment | Subgroup performance analysis; documented disparities |
| Representation | Adequacy of subgroup coverage for intended use |
| Mitigations applied | Specific mitigations in the dataset preparation pipeline |
| Open issues | Known unresolved ethical or representational concerns |
| Review history | Dates and outcomes of ethical reviews |

---

## Section 9: provenance and lineage

| Field | Required content |
| --- | --- |
| Upstream datasets | All datasets combined or derived from |
| Transformation pipeline | The processing pipeline version that produced this dataset |
| Downstream artefacts | All models, fine-tunes, embeddings derived from this dataset |
| Hash | Cryptographic hash for the canonical version of the dataset |
| Storage location | Internal repository pointer |

---

## Section 10: signatures and approvals

| Approver role | Date |
| --- | --- |
| Dataset Maintainer | |
| AI Data Steward | |
| Whoever is responsible for the data use (if personal data); where the residual risk remains high or critical, or the Data Protection Officer advises against the data use, the Executive Committee instead, with a written reason | |
| Data Protection Officer (if personal data): advice recorded, not an approval | |
| Legal Counsel (if external licensing or sharing) | |
| AI Security Maintainer (if poisoning risk material) | |

---

## Operating expectations

1. A datasheet is produced before a dataset is used in any AI training, fine-tuning, evaluation, or retrieval workflow.
2. Material change to the dataset (new sources merged, cleaning pipeline change, new labels added) triggers a datasheet update before the changed dataset is used.
3. Datasheets are linked from the AI System Register row for every system that consumes the dataset.
4. Datasheets for datasets containing personal data are reviewed by the Data Protection Officer at minimum annually.
5. Where the dataset is acquired from a supplier, the supplier's own dataset documentation is appended as an annex.

---

## Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| Datasheets for Datasets | Gebru et al. 2018 / 2021 | Original pattern |
| Data Cards | Pushkarna, Zaldivar, Kjartansson 2022 | Complementary pattern |
| ISO/IEC 42001:2023 | §7.5 documented information | AI documentation |
| EU AI Act | Articles 10 to 12 (Article 10 as amended by Regulation (EU) 2026/1744, which deleted Article 10(5) and inserted Article 4a on processing special categories of personal data for bias detection and correction) | Data and data governance; record-keeping |
| NIST AI RMF 1.0 | MAP function | AI risk mapping |
| GDPR / UK GDPR | Articles 5, 6, 9, 25, 30 | Data protection principles, lawful basis, special-category data, by design, ROPA linkage |
| ISO/IEC 5259-2:2024 | Data quality measures | Measured-quality fields (Section 2) |
| ISO/IEC 5259-4:2024 | Data quality process framework, Clause 8.4 | Labelling inspection (Section 4) |
| ISO/IEC 42005:2025 | Clause 6.4.2: data information | Data-information fields |

---

## Limitations

This template is a CC BY-SA 4.0 baseline. Populated datasheets are dataset-specific and may contain commercially or legally sensitive information; populate, classify, and store internally. The template is not a substitute for the privacy impact assessment when one is required, nor a replacement for the model and system cards.

---

**End of Document**
