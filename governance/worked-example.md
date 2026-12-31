# Worked example: converting a draft into a CC BY-SA 4.0 artefact

**Document Title:** Worked Example: Converting a Draft into a CC BY-SA 4.0 Artefact\
**Document Type:** Guide\
**Version:** 1.1.0\
**Date:** 2026-12-31\
**Owner:** Governance Library Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`governance/specification-ingestion.md`](specification-ingestion.md), [`governance/specification-master-project.md`](specification-master-project.md), [`CONTRIBUTING.md`](../CONTRIBUTING.md), [`.claude/skills/corpus-management/docs/adopter-guide.md`](../.claude/skills/corpus-management/docs/adopter-guide.md), [`governance/decision-tree.md`](decision-tree.md), [`.claude/skills/corpus-management/docs/worked-example-adoption.md`](../.claude/skills/corpus-management/docs/worked-example-adoption.md)\
**Classification:** Public\
**Category:** Documentation\
**Review Frequency:** Annual and upon material change to the ingestion specification or the worked example's source procedure\
**Repository Path:** [`governance/worked-example.md`](worked-example.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

This walkthrough shows how a draft becomes a library-canonical artefact in this library. The example traces a hypothetical short procedure from rough notes through to a committed file. It is for adopters and contributors who want to see the ingestion specification applied end to end. This example covers ingestion (getting a new artefact into the library); for the reverse direction, following one adopter from clone through a staged programme, see the companion [`.claude/skills/corpus-management/docs/worked-example-adoption.md`](../.claude/skills/corpus-management/docs/worked-example-adoption.md).

## Starting material

Imagine you have rough notes from an internal meeting describing a quarterly access review:

```
Access review process:

- Each quarter, security ops runs an extract from Entra ID for all
  privileged accounts.
- Microsoft Sentinel correlates against last-90-day login data.
- System owners certify the active list. Anything not certified gets
  disabled after 14 days.
- Evidence stored in SharePoint.
- Quebec data is handled separately because of Quebec Law 25.
- Approved by the CISO.
```

These notes contain everything you need to build a Procedure artefact, but they cannot land in the library as-is because they reference vendor product names, internal storage locations, and a specific role-as-person convention.

## Step 1: pick the document type

The notes describe a recurring multi-actor workflow (Security Ops, System Owners, CISO). This is a Procedure, not an SOP (which would be a narrower single-actor sequence). See [`governance/specification-master-project.md`](specification-master-project.md) Section 4.4 for the type selection guidance.

## Step 2: pick the domain and filename

This procedure is about identity and access. It belongs in `security/`. Per the filename rules in [`governance/specification-ingestion.md`](specification-ingestion.md), the filename starts with the type prefix and uses lowercase words separated by single hyphens:

```
security/procedure-quarterly-privileged-access-review.md
```

## Step 3: apply the organization-neutrality rules

Apply the organization-neutrality rules in Appendix A of [`governance/specification-ingestion.md`](specification-ingestion.md): replace any organization-specific product, vendor, system, or programme name with a generic category description. For example, a specific identity-provider product becomes "an enterprise identity provider", a specific SIEM product becomes "a SIEM", and a specific collaboration platform becomes "a collaboration and file storage platform".

Quebec is a legitimate jurisdictional reference, not organization-specific detail. It stays.

## Step 4: replace person- and team-specific text with role-based language

`security ops` becomes the SOC (a generic role). `system owners` is already generic. `CISO` is already a role. No further substitution needed.

## Step 5: write the canonical metadata block

```
# Quarterly Privileged Access Review Procedure

**Document Title:** Quarterly Privileged Access Review Procedure\
**Document Type:** Procedure\
**Version:** 0.0.1\
**Date:** 2026-06-02\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Security Officer\
**Related Documents:** [`security/policy-identity-and-access-management.md`](policy-identity-and-access-management.md), [`security/standard-privileged-access-management.md`](standard-privileged-access-management.md), [`security/procedure-access-control.md`](procedure-access-control.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material identity-provider or audit-finding change\
**Repository Path:** [`security/procedure-quarterly-privileged-access-review.md`](procedure-quarterly-privileged-access-review.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0 
```

New documents start at `0.0.1`, not `1.0.0`. Promotion to `1.0.0` happens upon first formal approval and publication as a stable active document.

## Step 6: write the body

Apply the canonical body structure (Purpose, Scope, Procedure, Evidence requirements, Limitations, References and framework alignment, `End of Document`). Use sentence-case section headings. Pair `ensure` with `that`. Replace bullet markers with full sentences where it improves clarity.

Compare the notes with the rules that the library already has. Here, the [Privileged Access Management Standard](../security/standard-privileged-access-management.md) (section 5) revokes an account that cannot be justified immediately and has the IAM Team validate the review. The 14 days of the notes can therefore stay only for accounts for which no answer has come, and the procedure needs a certification deadline.

```
---

## Purpose

This procedure defines the quarterly review of privileged accounts, the
evidence retained, and the decision points that lead to deactivation
when certification is not received.

---

## Scope

This procedure applies to all privileged accounts in the enterprise
identity provider, including human and non-human accounts. It applies
across all jurisdictions including Quebec, where Law 25 imposes
specific accountability and retention conditions.

---

## Procedure

### Step 1: Extract

The SOC extracts the active privileged-account list from the enterprise
identity provider on the first working day of each quarter.

### Step 2: Correlate

The SIEM correlates the extract against authentication telemetry from
the previous 90 days. Inactive accounts are flagged.

### Step 3: Certify

System Owners certify each active account within 14 calendar days of
the extract (the certification deadline). Certification confirms
business need, role correctness, and continued authorization. The IAM
Team validates the result.

### Step 4: Deactivate

An account that the System Owner or the IAM Team finds not justified is
revoked immediately. An account for which no answer has come by the
certification deadline is disabled 14 calendar days after that deadline
at the latest. Re-enablement requires SOC and System Owner joint
approval.

---

## Evidence requirements

The SOC retains the quarterly extract, the certification record, and
the deactivation log on the collaboration and file storage platform
under restricted access. Records are retained for the period defined in
the Records Retention and Destruction Standard.

Quebec records are retained and processed under the accountability
conditions of Quebec Law 25 (the person-in-charge and governance framework,
sections 3.1 to 3.8); access logging by the identity custodian is an
organizational safeguard this example adopts, not a Law 25 requirement.

---

## Limitations

This procedure is a CC BY-SA 4.0 baseline. Adopting organizations must
validate the cadence, the certification record format, the
deactivation grace period, and the jurisdictional retention conditions
against their own policy and legal requirements.

---

## References and framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 27001:2022 | A.5.15 to A.5.18 | Access control and identity lifecycle |
| NIST SP 800-53 Rev. 5 | AC-2; AC-6 | Account management; least privilege |
| CSA CCM v4.1 | IAM-05 | Least Privilege |
| Quebec Law 25 | Sections 3.1 to 3.8 | Accountability (person in charge and governance) |

---

**End of Document**
```

## Step 7: add to the index and domain README

The new artefact must appear in two places:

1. [`governance/register-document-index-and-classification.md`](../governance/register-document-index-and-classification.md): add a new row with Domain, Type, Title, Repository Path, Owner Role, Review Frequency, Primary Alignment Families, Adoption Disposition. Bump the register's version (patch).
2. [`security/README.md`](../security/README.md): add a new row in the Active Documents table.

Other pages may need a line too. This tool lists candidates; you decide which of them fit:

```
python3 .claude/skills/corpus-management/tools/suggest-listing-surfaces.py security/procedure-quarterly-privileged-access-review.md
```

## Step 8: rebuild the generated files

The taxonomy, the portal, and the maturity scorecard are generated from the documents, so a new document changes them. Do not edit them by hand. Rebuild them in this order and read the differences before you go on:

```
python3 .claude/skills/corpus-management/tools/build-taxonomy.py
python3 .claude/skills/corpus-management/tools/build-portal.py
git diff
```

## Step 9: run the local audits

```
.claude/skills/corpus-management/tools/run_all_audits.sh
```

The script runs the full audit programme defined in [`.claude/skills/corpus-management/specs/specification-audit-programme.md`](../.claude/skills/corpus-management/specs/specification-audit-programme.md) §6. All gates must exit clean before commit.

## Step 10: commit

Add the generated files to the same commit.

```
git add security/procedure-quarterly-privileged-access-review.md governance/register-document-index-and-classification.md security/README.md
git add .claude/skills/corpus-management/data/taxonomy.yml governance/portal.md governance/maturity-scorecard.md
git commit -m "Add quarterly privileged access review procedure"
```

## Step 11: open a pull request

Reference the issue if one exists. Note the version bump on the index register. List any new external framework references.

## Common pitfalls

- Forgetting to add the new document to both the index and the domain README. The structural linter catches this.
- Leaving a specific vendor-product name in place instead of its generic category. Manual review is required.
- Using a bare `ensure` (without `that`) or an em or en dash. The language linter catches both.
- Starting the version at `1.0.0` rather than `0.0.1`. New documents always begin at `0.0.1` per the ingestion specification.
- Using British `-ise` endings. The language linter catches a defined list of common endings.

## Summary

The end state is a self-contained, role-based, framework-aligned, CC BY-SA 4.0-licensed procedure that any organization can fork and adapt. The path to that state is short: type selection, domain placement, canonical filename, generalization, role substitution, metadata block, canonical body structure, index and README updates, audit pass, commit.
