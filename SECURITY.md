# Security and content defect reporting

**Document Title:** Security and Content Defect Reporting\
**Document Type:** Procedure\
**Version:** 1.1.1\
**Date:** 2026-12-31\
**Owner:** Governance Library Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`README.md`](README.md), [`CONTRIBUTING.md`](CONTRIBUTING.md), [`NOTICE.md`](NOTICE.md), [`governance/policy-exception-and-risk-acceptance-management.md`](governance/policy-exception-and-risk-acceptance-management.md), [`governance/specification-citation-verification.md`](governance/specification-citation-verification.md)\
**Classification:** Public\
**Category:** Core Governance\
**Review Frequency:** Annual and upon material change to the defect-reporting channel or licence-concern escalation path\
**Repository Path:** [`SECURITY.md`](SECURITY.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

Please report a vulnerability, or anything sensitive, privately, never in a public issue: on the repository's Security tab choose "Report a vulnerability", or write to jeff@posluns.ca.

Scope, encryption key and what to expect: https://posluns.ca/security/

This file describes how to report problems with the contents of this repository.

## Scope

This repository contains mainly documentation, and also scripts. Report a security vulnerability in it privately, as above. The reporting paths below cover the other issues that matter for a public governance library:

- **Content accuracy defects.** A document overstates compliance, misattributes a regulatory citation, repeats an incorrect framework identifier, or includes guidance that is materially wrong.
- **Licence concerns.** A document appears to reproduce restricted third-party text without permission, or a contribution otherwise raises a licence-compatibility concern with the library's licences (CC BY-SA 4.0 for documents, Apache-2.0 for tools).
- **Organization or personal data leakage.** A document includes a real company name, personal name, email address, phone number, internal system name, incident detail, IP address, or other identifier that should have been substituted per [`governance/specification-ingestion.md`](governance/specification-ingestion.md) Appendix A.
- **Broken or harmful external link.** An external reference in a document points to a defaced, replaced, or malicious resource.
- **Specification or tooling defect.** A scripted audit produces false positives or false negatives that allow conformance violations to land.

## How to report

Report leaked organization or personal data, and a licence concern with legal risk, privately, as above. For any other issue listed above, open a GitHub issue at https://github.com/jposluns/grc_library/issues. Use the issue title to summarize the concern in one sentence. Use the body to:

1. Identify the file path or repository area concerned.
2. Describe the defect, including the line number, the affected text, and the reason it is problematic.
3. Suggest a remediation if you have one. A pull request is welcome.

## What to expect

For private reports, see the security page above. The rest of this section is about public issues.

This repository is maintained on a best-effort basis by volunteers. There is no commercial support, no service-level agreement, and no guaranteed response time. Maintainers triage issues during their regular review cadence, which is monthly at a minimum.

For each accepted issue:

- The maintainer acknowledges receipt in the issue thread.
- A pull request resolves the defect.
- The affected document's version is incremented per the rules in [`governance/specification-ingestion.md`](governance/specification-ingestion.md) Version numbering.

## Out of scope

- Requests for new documents or new domains. Open an issue using the contribution workflow described in [`CONTRIBUTING.md`](CONTRIBUTING.md).
- Generic feature requests that are not defect reports.
- Reports of issues with downstream forks of this repository. Report those to the maintainer of the fork.

## Disclosure

Issues filed in this repository are public by default. Do not include sensitive personal data, organization-internal data, or third-party confidential material in an issue; report it privately, as above. If a reporter does so by accident, a maintainer will redact the affected content and request that the reporter re-file privately.
