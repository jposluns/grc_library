# Provenance: the Clean Language skill (vendored)

This directory holds the Clean Language skill, vendored into grc_library from its upstream release.

- **Source (the vendored release):** github.com/jposluns/cleanlanguage (formerly `jposluns/ai-language`), release
  tag `v1.0.15`, commit `320b68567b3b5e307a59615d923d1bfe31282d17`, released 2026-11-08 (site:
  cleanlanguage.ai). Vendored on 2026-11-08, replacing version 1.0.8. Upstream ships the skill
  inside a plugin: `SKILL.md` and `references/` come from `cleanlanguage/skills/cleanlanguage/`,
  `agents/openai.yaml` and the two icons under `assets/` are the plugin-level files, and `LICENSE`
  and `NOTICE.md` are the upstream repository-root files. Every file here except this one is
  byte-identical to its v1.0.15 upstream file.
- **Directory name and skill name:** the v1.0.15 `SKILL.md` frontmatter declares
  `name: cleanlanguage`, and this directory has the same name. It was renamed from
  `clean-language` on 2026-11-09 to match the upstream skill name. No upstream file names the
  directory it is installed in, so the rename changed no vendored file.
- **Copyright and licence:** Copyright (c) 2026 Jeff Posluns; see `LICENSE` and `NOTICE.md` beside
  this file. The skill is licensed CC BY-SA 4.0, the licence grc_library uses, under Jeff Posluns's
  own copyright and attribution. Vendoring keeps that copyright and attribution separate from the
  grc_library corpus copyright. The v1.0.15 attribution asks for "Changes were made." only when the
  material is modified; this copy is unmodified.
- **`NOTICE.md` is upstream bytes:** it is kept byte-identical so the drift check below can verify
  it. Its site-template and adopted-governance notes describe paths in the upstream repository
  (`assets/baseline/`, `.aiqt/`, `.claude/rules/aiqt/`, `.claude/rules/security/`,
  `plugin/aiqt-guardrails-hooks/` and `.aiqt/pin.toml`), not this one. They are left unedited,
  because an edit would make `NOTICE.md` differ from upstream and defeat the drift check. This file
  is the provenance record for the vendored copy.
- **Purpose:** apply the Clean Language standard to public-facing prose (README, CHANGELOG
  summaries, the grclibrary.ai website copy, the adopter guide), then check that no facts were lost.
  It is not for corpus document creation: the governance documents keep their fixed section model
  and `lint-language.py` house style.
- **Staying current (the update path):** re-vendoring from upstream is suspended. Fleet rule
  FR-PIN-1 governs this copy. It was vendored before that rule took effect, so it is a pre-rule
  install held as it is (FR-PIN-1 r24 §8c). That status is inferred from the vendoring date;
  posluns's §8c record for this copy has not yet been received. The source line above names the
  release that was vendored. It is not a pin under FR-PIN-1, where a tag is never the pin (§3),
  and this file is not a pin record. The copy changes only by an owner-reviewed, verified advance
  to a formal release: the release is checked against posluns `hashes.txt` (§4); the new release
  is read in full for its change-management review, and that review is recorded before the
  advance merges (§4e); and the advance is subject to the hold of §8d and the licence
  check of §6. Nothing else changes the files here, upstream drift included.
  [`.claude/skills/corpus-management/tools/check-clean-language-upstream.py`](../corpus-management/tools/check-clean-language-upstream.py)
  stays available as a report-only drift check. It compares the git blob SHA of every vendored file
  here with the upstream file (through `gh api`): the skill content, the agent file, the two icon
  assets, and the `LICENSE` and `NOTICE.md` legal files, so an upstream attribution or licence
  change is reported. Its `FILES` map holds each file's upstream path. A reported difference is not
  a reason to re-fetch or re-vendor: record it, and wait for the verified advance.
