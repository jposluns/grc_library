# Contributing to the GRC Documentation Library

**Document Title:** Contributing to the GRC Documentation Library\
**Document Type:** Guideline\
**Version:** 1.5.1\
**Date:** 2026-12-31\
**Owner:** Governance Library Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`README.md`](README.md), [`governance/specification-master-project.md`](governance/specification-master-project.md), [`governance/specification-ingestion.md`](governance/specification-ingestion.md), [`SECURITY.md`](SECURITY.md), [`NOTICE.md`](NOTICE.md), [`AUTHORS.md`](AUTHORS.md), [`.working/CHANGELOG.md`](.working/CHANGELOG.md)\
**Classification:** Public\
**Category:** Core Governance\
**Review Frequency:** Annual and upon material change to the contribution workflow, audit programme, or licence posture\
**Repository Path:** [`CONTRIBUTING.md`](CONTRIBUTING.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

Thank you for considering a contribution. The library's documents are released under Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) and its own tools under the Apache License, Version 2.0 (Apache-2.0). By submitting a contribution, you license your own work in it to the library and downstream adopters under the licence of the file you change; a short, attributed quotation that [`NOTICE.md`](NOTICE.md) allows keeps its source licence and is not relicensed (see Licence section below for full details). Before submitting a change, please read the two governing specifications:

- [`governance/specification-master-project.md`](governance/specification-master-project.md): document model, type vocabulary, metadata block, formatting rules.
- [`governance/specification-ingestion.md`](governance/specification-ingestion.md): how new content is ingested, licence-compatibility checks, organization-neutrality rules, filename rules.

## AI-assisted authorship

A substantial portion of this library was authored with AI assistance and then reviewed and edited by humans. AI assistance is acceptable for contributions provided that:

- The contributor remains accountable for the content as if they wrote it directly.
- Framework citations (ISO, NIST, OWASP, COBIT, CSA, regulatory references, etc.) are verified against primary sources before submission. The [`.claude/skills/corpus-management/tools/lint-citations.py`](.claude/skills/corpus-management/tools/lint-citations.py) denylist prevents reintroduction of known hallucinations but is not a substitute for verification of new citations.
- The contribution remains organization-neutral and free of organization-specific residue.
- The contribution passes the local audit suite (see Workflow below).

This statement is informational; contributors are not required to declare whether AI assisted their authorship.

## What contributions are welcome

- New original artefacts that fit one of the governance domains and one of the allowed document types (see [`governance/specification-master-project.md`](governance/specification-master-project.md) §4 for the canonical lists).
- Corrections to existing artefacts (clarity, accuracy, framework alignment, broken links).
- Translations are not currently accepted; the library is English-only.
- New tooling, audit scripts, and CI improvements that align with the existing tooling pattern (stdlib-only Python 3.14 or newer, no third-party dependencies).
- The Claude Code rules-and-skills pack formerly maintained in this repository is replaced by the AIQT project: propose new rules or skills, grounded in a real failure mode observed while maintaining a governed codebase, to AIQT at https://aiqt.ai. Corpus-management tooling contributions here follow the tooling pattern above.

The most common net-new artefact is an overlay for a sector or jurisdiction the library does not yet cover. Author it by mirroring an existing same-type annex rather than inventing a structure: for a new jurisdiction, follow a privacy jurisdiction annex in [`privacy/jurisdictions/`](privacy/jurisdictions/) (for example [`privacy/jurisdictions/annex-privacy-european-union.md`](privacy/jurisdictions/annex-privacy-european-union.md)); for a new sector, follow an existing sector annex such as [`compliance/telecommunications/annex-telecommunications-sector-requirements.md`](compliance/telecommunications/annex-telecommunications-sector-requirements.md) or [`compliance/public-sector/annex-fedramp-requirements.md`](compliance/public-sector/annex-fedramp-requirements.md). Keep the metadata block, section model, and filename rules below; the audit programme enforces them.

## What contributions are not welcome

- Verbatim third-party text (control text, questionnaire text, audit guidance text, metrics catalogue text, or any other text) beyond the short, attributed quotation that [`NOTICE.md`](NOTICE.md) allows or its transition clause keeps.
- Organization-specific identifiers (company names, personal names, tenant identifiers, internal system names, incident details, IP addresses, contract numbers, email addresses, phone numbers).
- Translations of existing English artefacts.
- Marketing language, certification claims, or statements implying that adopting the library makes an organization compliant with any regulation.

## Workflow

1. **Open an issue first** if the change is non-trivial (a new document, a new section, a structural change to the index). Use the issue to agree the scope before authoring.
2. **Fork or branch.** Develop your change on a feature branch named after the work, for example `add-fedramp-annex` or `fix-sop-references`.
3. **Run the local audits before committing.** All must pass.

   ```
   .claude/skills/corpus-management/tools/run_all_audits.sh
   ```

   The script runs the full audit programme (every gate listed in [`.claude/skills/corpus-management/specs/specification-audit-programme.md`](.claude/skills/corpus-management/specs/specification-audit-programme.md) §6) in section 6 order. `FAIL_FAST=1 .claude/skills/corpus-management/tools/run_all_audits.sh` stops on first failure. The gates and tooling require Python 3.14 or newer, the version CI runs; the corpus documents themselves need no Python.

   Optionally install pre-commit to run the audit programme automatically on every commit:

   ```
   pip install pre-commit
   pre-commit install
   ```

   Also run `.claude/skills/corpus-management/tools/install-git-hooks.sh` once to install the git-native pre-push backstop: it refuses a `git push` with a dirty tracked tree when you are pushing your current HEAD (override `PRE_PUSH_GUARD_ALLOW_DIRTY=1`).
   The installed pre-commit and commit-msg shims refuse commits if their tracked dispatchers are missing. Rerun the installer to upgrade unmodified older shims; if the pre-commit framework is installed, run `pre-commit uninstall`, then the installer, then `pre-commit install`. Restore missing tracked dispatchers before committing.

   The native pre-commit hook also requires an explicit staged-path declaration before every commit. From the repository root, run `python3 -I .claude/skills/corpus-management/tools/check-staged-paths.py --declare -- path/to/file other/file` with the complete intended file set. Paths are literal repository-relative names, even when the script is invoked from a subdirectory. Declare again after HEAD changes or the intended scope changes; a missing, stale or mismatched declaration refuses the commit. See [declaration setup and limits](.claude/skills/corpus-management/docs/guide-command-text-hooks.md).

4. **Update the index and domain README.** Every new active document must appear in [`governance/register-document-index-and-classification.md`](governance/register-document-index-and-classification.md) and in its domain's [`README.md`](README.md) Active Documents table. If the change adds, moves, or retitles a document or edits its Related Documents, also run `python3 .web/build.py` and commit the refreshed [`.web/corpus-link-manifest.md`](.web/corpus-link-manifest.md), the generated list of every corpus target the public website links; do not edit it by hand.
5. **Bump versions appropriately.** Patch (`x.y.z` increments the patch segment) for corrections; minor (`x.y.0`) for additive changes, including substantive content additions and policy revisions that add a requirement or permission; major (`x.0.0`) for breaking changes that remove, reverse, or invalidate content or a requirement others rely on (major = breaking, minor = additive, patch = correction), under the per-document rule in the Version numbering section of [`governance/specification-ingestion.md`](governance/specification-ingestion.md).
6. **Open a pull request.** Reference the issue. Describe what changed and why. Note any version flags raised. List any new external framework references.
7. **CI must pass.** GitHub Actions runs a subset of the audit programme and the per-PR delta gates on each pull request. A further check runs the full audit programme and posts the `local-quality` commit status. Merge into this project requires both. The configuration of that check is not part of this library, so a fork does not have it: a fork runs the full audit programme as a required check of its own, with the three commands that the adopter guide gives ([`.claude/skills/corpus-management/docs/adopter-guide.md`](.claude/skills/corpus-management/docs/adopter-guide.md), under "Running the full audit programme as your fork's own check").

## Reporting content issues without contributing a fix

Readers who notice issues but do not want to submit a code change can report content concerns by opening an issue on the repository. Useful issue categories include:

| Category | Examples |
| --- | --- |
| Factual error | A framework citation is incorrect; a control identifier doesn't exist; a regulatory reference is stale or wrong. |
| Cross-document inconsistency | Two documents disagree about the same control, responsibility, or threshold. |
| Ambiguous responsibility | The library assigns a responsibility without naming a clear role, or two roles overlap in a way that creates confusion. |
| Unsafe guidance | Guidance that, if followed literally, could create a security or operational hazard. |
| Operational unrealism | A control or procedure that is not realistically executable. |

For anything sensitive (a vulnerability, leaked organization or personal data such as a real company name or IP address, a security flaw in a code sample, a licence concern with legal risk), do not open an issue: report it privately, as [`SECURITY.md`](SECURITY.md) says.

## Metadata block

Every document begins with the canonical 13-field metadata block. The example below shows the canonical order, format, and link syntax for `Repository Path` and `Related Documents`:

```
# Document Title

**Document Title:** Document Title\
**Document Type:** Policy\
**Version:** X.Y.Z\
**Date:** YYYY-MM-DD\
**Owner:** Role Name\
**Approving Authority:** Role Name\
**Related Documents:** [`domain/related.md`](relative-path/related.md), [`other-domain/other.md`](../other-domain/other.md)\
**Classification:** Public\
**Category:** Domain Name\
**Review Frequency:** Annual and upon material change\
**Repository Path:** [`domain/file-name.md`](file-name.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0 
```

Each value line ends with a trailing space and the line break is two spaces or a `\n` that Markdown renders as a soft break. Owner and Approving Authority must be role-based (no individual names).

## Style requirements

- **Language convention: Canadian English first, Commonwealth (UK / Australian) second, other dialects last.** Canadian English shares its `-ize` / `-ization` orthography with American English (the Oxford convention adopted in Canadian usage), so the linter-enforced `-ize` rule is the Canadian-orthography manifestation of the convention, not a generic American mandate. Where Canadian English has no opinion (vocabulary or grammar features that vary across other English dialects), Commonwealth forms are preferred; where neither has an opinion, other dialects' usage is acceptable.
- Use `-ize` forms (e.g. organize, prioritize, recognize) per the Canadian-orthography rule above.
- Write `ensure that` or `ensures that` for every use of the verb, in either form, never the verb without the conjunction (e.g. "ensure that all logs are retained", "the control ensures that all logs are retained"). The counter-example, which the language check reports in prose, is:
  ```text
  ensure all logs are retained
  ```
- No em dashes or en dashes; use commas, colons, or parentheses.
- Use sentence case for H2 to H6 headings; first word capitalized, subsequent words lowercase except proper nouns and acronyms. Section identifiers like `A1.`, `Step 1:`, and `Category 1:` count as numbering, so the word that follows must be capitalized.
- Document titles in H1 may use Title Case where they name a controlled artefact.

## Filename rules

- Lowercase letters and single hyphens between words only.
- Filename must start with the document type prefix (`charter-`, `framework-`, `policy-`, `principle-`, `standard-`, `procedure-`, `sop-`, `plan-`, `roadmap-`, `guideline-`, `guide-`, `register-`, `matrix-`, `specification-`, `template-`, `annex-`, `checklist-`, `worklist-`).
- No vendor or product names in filenames.

## Review

A maintainer reviews each pull request for licence compliance (original authorship; no externally-sourced verbatim text beyond the short, attributed quotation that [`NOTICE.md`](NOTICE.md) allows or its transition clause keeps), organization neutrality, accuracy of external framework references, and conformance to the specifications. Changes that touch core artefacts (charter, document architecture framework, document index register) or that introduce a new domain folder require explicit user approval beyond the standard review.

## Licence

By submitting a contribution to this repository, you license your contribution to the library and to all downstream recipients under the licence of each file you change or add ("inbound = outbound"):

- **Documents:** [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/).
- **Tools:** the Apache License, Version 2.0 (Apache-2.0), whose text is in [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt).

The licence map, [`LICENSES/licence-map.toml`](LICENSES/licence-map.toml), gives the licence of each file. A change that adds a file must leave that file with a licence in the map; the license consistency gate fails otherwise. You retain copyright in your contribution; the licence grants the library and downstream adopters the right to use, modify, and redistribute it under the same terms.

Inbound = outbound covers your own work. A short, attributed quotation that [`NOTICE.md`](NOTICE.md) allows is not yours to license: it keeps its source licence, is not relicensed under CC BY-SA 4.0, and is accepted when it meets that exception. A quotation of one sentence names its source; a longer passage also carries its Licence basis statement.

Apart from such a quotation, contributions must be your own original work, or work for which you have the right to grant the licence of the file: CC BY-SA 4.0 for a document, Apache-2.0 for a tool. Do not contribute material whose original licence is incompatible with that licence (for example: CC BY-NC, CC BY-ND, CC BY-NC-ND, or proprietary content; and, for a tool, also CC BY-SA). If you cannot grant that licence to the material you are submitting, and it is not such a quotation, do not submit it.
