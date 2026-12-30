# Linter regression tests

**Document Title:** Linter regression tests\
**Document Type:** Guide\
**Version:** 0.1.1\
**Date:** 2026-12-30\
**Owner:** Governance Library Maintainer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`CONTRIBUTING.md`](../../../../CONTRIBUTING.md)\
**Classification:** Public\
**Category:** Documentation\
**Review Frequency:** Upon material change to the test workflow\
**Repository Path:** [`.claude/skills/corpus-management/tests/README.md`](README.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

This directory contains regression tests for the audit-programme linters
in [`.claude/skills/corpus-management/tools/`](../tools/). Each test:

1. Constructs a minimal synthetic fixture appropriate to each linter's target surface (Markdown for the corpus linters, Python source for the gate-94/95 code linters) that should trigger
   exactly one linter rule.
2. Invokes the target linter against the fixture.
3. Asserts that the linter exits with its findings code (1 unless
   the test names another code) and emits a finding matching the
   expected pattern.

The tests exist to catch a class of defect that no other gate in the
audit programme can catch: a regression in a linter's own detection
logic. If a future refactor accidentally weakens a regex or breaks an
exemption list, the corpus may still happen to be clean (no false
positives), but the linter no longer detects the violation class it
exists to detect. The regression tests catch this.

## Scope

The default test shape is a **positive test**: a fixture containing
exactly one violation, asserting the linter exits with its findings
code (1 unless the test names another code) and emits the expected
finding. The suite also includes **negative tests**
(fixtures whose content is permissible in context and must not be
flagged, such as a template placeholder inside a template file, or a
placeholder string inside a fenced code block), and **environmental
tests** (a linter that depends on an external register must exit 2,
not 1, when the register is missing). The audit programme itself
provides additional implicit negative coverage by running every
linter against the clean corpus on every commit and expecting exit 0.

## Installer and portability self-tests

`test_hook_installation.py` covers fresh and upgraded commit shims, missing and
removed tracked dispatchers, argument and failure forwarding, local commit-msg
hooks, idempotence, and refusal of altered hooks, symlinks, directories and foreign
framework hooks. It invokes hooks directly without making commits.

`test_portability.py` exercises the real portability shell script with stub Git,
audit and advisory commands. It requires all three public probes, propagates each
public probe failure or absence and audit failures, and rejects clone failures
and sibling-contaminated fixtures. These fixture tests do not run the full audit
suite or establish that a real cloned HEAD passes it.

Run these focused self-tests from the repository root:

```
python3 -I .claude/skills/corpus-management/tests/test_hook_installation.py
python3 -I .claude/skills/corpus-management/tests/test_portability.py
```

## Gate 36 and the pre-push fast path

The pre-push guard's site-only fast path (see
[`.claude/skills/corpus-management/tools/README.md`](../tools/README.md)) runs `.claude/skills/corpus-management/tests/test_web_draft.py` but no
other part of gate 36; the local server runs gate 36 whole in the full suite behind
the `local-quality` commit status that merge requires, and the nightly sweep runs it
on `main`; the GitHub pull-request job does not run it. That server belongs to
the original project, and its configuration is not in this repository. In a
fork, gate 36 blocks a merge only when the fork runs the full suite as a
required check of its own: see the "CI must pass" step in
[`CONTRIBUTING.md`](../../../../CONTRIBUTING.md).
A change to a `.py` file under `.web/` (`.web/build.py` among them) or
`.web/site-card/` is not site-only, so the full guard runs gate 36 for it. `PrePushGuardFastPathTests` in
`test_linters.py` pins both.

## Running

The complete regression command (audit-programme gate 36) is:

```
python3 .claude/skills/corpus-management/tools/run-linter-regression.py
```

It discovers every top-level `.claude/skills/corpus-management/tests/test_*.py` module and runs each
in a process of its own, under one child of the runner, the
supervisor. Every module loads first (the load phase); then the
modules run one after another (the run phase), so a test body cannot
change what a sibling module has imported. The runner refuses (exit 2,
naming the offender) each
of the following, never softening one to green:

- a run list that does not match an independent `os.walk` enumeration
  of `.claude/skills/corpus-management/tests/` (checked once in the parent and again by the child
  driver against its own argv, so a filter on either side cannot drop
  a module);
- a test file nested in a `.claude/skills/corpus-management/tests/` subdirectory, a `test_*/`
  package directory, a symlinked subdirectory, or a subdirectory the
  walk cannot inspect (all of which could hide test files);
- finding no `.claude/skills/corpus-management/tests/test_*.py` files at all;
- a module that cannot be imported (any `BaseException`, so an
  import-time `SystemExit(0)` cannot pass as green);
- a module that contributes zero test cases;
- a test that `load_tests` dropped: `load_tests` may add, repeat or
  reorder tests, but never drop one the module would load without it.
  A test missing from the loaded suite is refused, naming the file and
  the tests, with the error the loader recorded when `load_tests`
  raised. So a partially hollowed module (a `load_tests` that returns
  some but not all of a module's tests) is refused, in a plain run and
  in a shard. The expected tests come from the module itself, straight
  after its import, so there is no manifest to update;
- a loaded test that never started, on a module unittest reports green
  in a plain run: every loaded test object must start as many times as
  the loaded suite holds it, an occurrence counted as `notStarted`
  (below) being one start. So a suite that drops or substitutes a test,
  and a test object that runs inner cases but never starts itself, are
  refused. A shard checks the starts of each unit instead;
- a test file changed while modules load (or added, removed or
  unreadable), naming the file and the module that loaded last: the
  supervisor records every `tests/*.py` file's sha256 before the first
  module loads and checks them until the last has loaded. This check
  covers the load phase only, so editing such a file in the same tree
  in the first seconds of a run refuses the run, an edit after that
  does not, and files in subdirectories are not included;
- a missing or invalid ready line or module result: each module's
  process prints a ready line once it has loaded and one result line
  when it has run, each carrying a nonce of its own, and the supervisor
  does not pass either on;
- an exit status that disagrees with the module's own result (only exit
  0 with success and exit 1 with failure are runs);
- an invalid unit list from a module in shard mode (empty, a key that
  is not the module's own, a key listed twice, or a size below 1);
- a module with no credited start, when unittest reports that module green,
  refused as `.claude/skills/corpus-management/tests/X.py: N loaded, 0 credited starts`. This
  per-module rule is separate from the sentinel's `notStarted` count
  below. A credited start is a test from this module's loaded suite
  that reached `startTest` outside a skip-decorated class: a started
  test is credited to the handed module whose suite, as
  `unittest.main` loads it (one suite per module, in argv order),
  contains it, whatever the test's type. The gate checks that each
  module's suite starts something, not who wrote the test's code.
  A test that a `SkipTest`
  raised in `setUpModule` or `setUpClass` kept from `startTest` is not
  a credited start, and neither is a test whose class is skipped by a
  class decorator (`unittest.skip`, or `skipIf`/`skipUnless` whose
  condition skips), although unittest calls `startTest` for that test
  before it reads the class flag. So a module whose every loaded test
  is skipped at class level, by either means, is refused. The refusal
  states the loaded count and that no start was credited, not a
  cause. A module unittest reports as failed (including an error, not a
  skip, raised by `setUpModule` or `setUpClass`) is not turned into
  this refusal: it keeps unittest's failure report and counts as
  failed. Each module is judged by its own result, and the run exits 2
  when any module was refused, even beside one that failed, otherwise 1
  when any failed, otherwise 0.
  Accepted residuals: a module that only imports and loads another
  module's `TestCase` classes earns credit for their started tests
  (borrowing; no current module does this; the gate checks that each
  module's suite starts something, not who wrote it); a test skipped
  individually (a skip decorator on the test method, or
  `self.skipTest` inside the test or its `setUp`) is a credited
  start, so a module whose every test is skipped individually is not
  refused; the pairing check compares
  case counts per suite, not case identity, so a second load that
  returns different cases in the same number passes it, and its cases
  are credited as `unittest.main` loaded them; a start is matched to
  the next pending occurrence in unittest's run order, so a test that
  itself starts another loaded case object (outside the suite's own
  iteration) can move the match (test code controlling the run is the
  own-result residual below); and a suite that reorders its cases, in
  its own `run` or its `__iter__`, passes the start rule but is outside
  what crediting can account for, because crediting and the `setUpClass`
  skip reconciliation both assume a suite runs its cases in its
  flattened order (observed effect: a module whose reordering suite
  holds a `setUpClass`-skipped class can be falsely refused; no current
  module uses such a suite);
- a load whose started tests cannot be paired with the handed
  modules: `unittest.main` must load exactly one suite for each handed
  module, with the case count the driver's own load found for
  that module (a `load_tests` that returns a different case count on
  a second load fails this; one that returns different cases in the
  same number does not, see the residuals above), so started tests
  are never credited by guesswork; the refusal names the mismatch;
- a green child exit whose output lacks a `Ran N tests`
  line with N at least 1; and
- a green child exit whose LAST stderr line is not the child driver's
  completion sentinel: a per-run nonce from the parent plus
  `testsRun`, `notStarted` (loaded tests a `SkipTest` raised in
  `setUpClass` kept from starting, counted from the loaded suite:
  unittest runs `setUpClass` once per run of consecutive cases of the
  same class object, so each such run of never-started occurrences
  since the previous matched start takes one skip record of its class
  arrived in that stretch and counts each of its occurrences once, two
  classes sharing a module and qualname are two runs, and one skip
  record never covers two runs; one run contributes at most one
  counted record: a class cleanup's `SkipTest` after a skipped
  `setUpClass` is recorded under the same `setUpClass` name, and such
  further records of one run, told apart from a later run's by
  arriving back to back (no start and no other skip record in between)
  with the same holder and the same `_previousTestClass` on the
  result, are discarded, not credited to a later run; the grouping of
  records into runs depends on unittest's private `_previousTestClass`
  attribute and its set-up order (set to a run's class only after that
  class's set-up; read in CPython 3.14 and 3.11 `suite.py`), which
  unittest does not document, so a change there could misgroup records
  (an accepted residual); when the result object has no
  `_previousTestClass` attribute at all as a `setUpClass` skip record
  arrives, the run is refused (exit 2, naming `_previousTestClass` and
  the Python version), never grouped by a default (`None`, its value
  before the first test, is an answer); so a green run
  with such a skip in a module that otherwise started a test is not
  refused; it does not count tests of a skip-decorated
  class, which reach `startTest`, nor tests a `SkipTest` in
  `setUpModule` kept from starting, which therefore fail this
  reconciliation), the per-module test counts (naming exactly the
  handed modules, each at least 1, with `testsRun` plus `notStarted`
  summing to their total and `testsRun` at least 1) and
  `wasSuccessful=True`. Completion is established from each module's
  own executed suite, so a premature `SystemExit` from `load_tests`,
  `setUpClass` or `setUpModule`, or a stray summary line written by a
  grandchild that inherits stderr, is refused.

Each module's unittest report appears unchanged, in turn. After the last
one the supervisor prints the whole run's own `Ran N tests` and `OK` or
`FAILED`, then the skipped-test lines, then the sentinel as the last
line. The skipped-test lines are one count line, `NOTE: skipped tests: N`
with the suite or shard, and one `NOTE: skipped test` line for each skip,
with its test id and reason. The count is unittest's own: it counts skip
records, so a skipped `setUpClass` is one record that names the class, and
a test with two skipped subtests counts twice. No exit status reads these
lines.

The run nonce travels over the child's stdin (the parent writes it to a
pipe; the supervisor consumes it and rebinds its stdin to `/dev/null`,
closing the pipe, before it starts any module process), never on argv and
never in the environment, so it never appears in `sys.argv`,
`os.environ` or `/proc/<pid>/cmdline`. The supervisor imports no test
module, so `import __main__` in a test module finds only that module's own
process. What the nonces and the sentinel
defend against: accidental early exits (a premature `SystemExit`),
grandchild or stray output standing in for the
summary, a result or the sentinel, dropped modules, zero-test modules and
partially hollowed ones, and a module that forges a sibling's result
through `__main__`.

What they do NOT defend against is known and open, not accepted. Tests in
`.claude/skills/corpus-management/tests/test_regression_gate.py` pin it (their names hold
`known_residual`), so a change that closes one of these must update its
test and this list together:

- A module can forge its own result, but can no longer forge a sibling's
  through `__main__`. This includes patching `unittest` itself at import
  time, which can hide that module's own tests from the completeness
  rule, reporting a start for a test that did not run, and a `load_tests`
  that replaces a test's body: the completeness rule compares type and
  method name, not the code.
- A module that is being imported can change what a later sibling loads.
  The test file check refuses a changed `tests/*.py` file. It does not see
  a file outside `tests/`, a bytecode cache, a file in a `tests/`
  subdirectory, or a change made and undone between two checks. Each
  module loads in its own process, so a helper that a module imports and
  then rewrites during its own import is loaded rewritten by the modules
  after it. Once all modules are loaded, a test body cannot change what a
  sibling has already imported; a file that a sibling's test imports or
  reads only while it runs can still be changed.
- Deliberately hostile code running as the same user can also attack other
  processes directly: the supervisor, a sibling waiting for its turn, or,
  from a background process it leaves behind, a later sibling while it
  runs. Each result nonce is created only at that module's turn, which
  limits this but does not close it.
- The completeness rule does not see a test class that is deleted, renamed
  over, or moved off `TestCase` in the module's source. Those show in the
  diff. A class that `load_tests` removes at run time is caught.

An optional second suite, supplied from outside this repository, runs
in the same gate when the environment variable `GRC_EXTRA_SUITE_ROOT`
names its directory. The value must be an absolute path to a directory
outside this repository that holds its own `tests/` package. The
no-argument command above, and so gate 36 in `run_all_audits.sh`, then
runs this suite first, exactly as without the variable, and the second
suite after it, in its own child with its own nonce, sentinel and
refusals. That child's working directory is the second suite's
directory, and its environment drops every inherited `GIT_*`
variable, adds `GRC_PUBLIC_CHECKOUT`, set to this
repository's root, sets `GIT_CEILING_DIRECTORIES` to that directory's
parent (see below), `GIT_NO_LAZY_FETCH` to 1 (see
`_git_redirect_refusal`) and `PYTHONDONTWRITEBYTECODE` to 1, and drops
`PYTHONPYCACHEPREFIX`, `GRC_EXTRA_SUITE_ROOT`, `GRC_GUARD_CLONE_ROOT`
and `PYTHONPATH`. So git that child runs in the directory selects the
repository, objects and config the git check below validated, not one
an inherited `GIT_DIR`, `GIT_OBJECT_DIRECTORY`, `GIT_CONFIG_*` or the
like names, that child writes no bytecode cache into the
directory (a `__pycache__` made under a umask such as 002 would be
group-writable, and the next run refused), a test that runs the runner
does not start the second suite again, and no inherited `PYTHONPATH`
puts an unchecked directory on the child's import path:

```
GRC_EXTRA_SUITE_ROOT=/absolute/path/to/suite python3 .claude/skills/corpus-management/tools/run-linter-regression.py
```

The second suite runs even when the first run fails. The exit status is
2 when either run refused, otherwise the first nonzero status. Before
anything runs, the runner refuses (exit 2) a value that is empty, not
absolute, cannot be resolved, is not a directory, lies inside this
repository, or has no real `tests/` directory (a symlinked `tests/` is
refused). It also refuses a directory, or a `tests/`, that this account
does not own or that is group- or world-writable (`chmod go-w` it); the
directory is checked before its `tests/` is looked up, so one this
account cannot search is refused for that cause, or because its
`tests/` cannot be inspected, never as having no `tests/`;
a suite the completeness checks above refuse (no top-level
`tests/test_*.py` file, a nested test file or test package, a symlinked
subdirectory, or a `tests/` it cannot read), and a suite where any file
or directory under that directory is a symlink, is not owned by this
account, or is group- or world-writable: every entry is checked,
whatever its name (`README.md`, a dot-directory and a directory whose
name is not an identifier among them), since a test can load code from
any of them (`importlib.import_module` loads a package named
`build-output`, and any file can be loaded by its path); keep a virtual
environment, whose symlinks are refused, elsewhere. A `.git` directory
is no exception: git reads or runs many files there by fixed name (the
config and hooks, `config.worktree`, `commondir`, `info/attributes`,
the index, and each submodule's config and hooks under `modules/`), so
a test that runs git in that directory runs what another account could
plant in any of them. Every entry under `.git`, at any depth, is
therefore checked with the same owner, mode and symlink rules, and a
group-writable file anywhere under that directory, `.git` included, is
refused. Once that walk passes, the directory's repository is checked
with git itself as the authority, so the directory must be a git
repository with a real `.git` directory; the docstring of
`_git_redirect_refusal` in
`.claude/skills/corpus-management/tools/run-linter-regression.py`
states, once, what that check refuses and what it does not catch, and
what the child's
`GIT_CEILING_DIRECTORIES` does. The suite's repository must be created and
used under umask
022: a `git init` or `git clone` under umask 002 leaves `.git`, its
config and its hooks group-writable, a commit under umask 002 leaves a
group-writable index, `COMMIT_EDITMSG` and logs, and a checkout, merge
or pull under umask 002 leaves the files it writes group-writable.
`core.sharedRepository` (for example `git init --shared=0644`) can
stand in for umask 022 only where git then writes no group- or
world-writable file, which it does not guarantee: it does not set the
modes of checked-out files, and with git 2.53.0 a commit under umask
002 still left `.git/COMMIT_EDITMSG` group-writable. Tests must not
write under that directory either: a file a test writes there under
umask 002 is group-writable, so the next run is refused. When
`GRC_GUARD_CLONE_ROOT` is set (the full pre-push guard sets it to the
clone being pushed for its extra-suite step, which runs the runner from
a temporary checkout), a directory inside that clone is refused as
well, and so is an empty, relative or unresolvable value of that
variable. It makes every one of
these checks again just before the second child starts, so a `tests/`
swapped for a symlink, or a path retargeted, during the first run is
refused too. A symlink in the path itself is allowed; the runner prints
the resolved path as `Extra suite root (GRC_EXTRA_SUITE_ROOT): <path>`
and ends with `Suite results: public exit A, extra exit B`.

`--extra-suite` runs the second suite alone, with the same checks
(refused, exit 2, when the variable is unset). `--shard` covers this
suite only, so it is refused while the variable is set; the full
pre-push guard therefore runs its six shards without the variable and
then `--extra-suite` as its own step, against its checkout of the
commit being pushed. `--verify-shards` runs no test and ignores the
variable. Unset, nothing changes. This repository ships no such suite
and reads no private file; the maintainer's private suite is the
intended user. A refusal from the second run still names
`.claude/skills/corpus-management/tests/` in its message; the preceding
`Extra suite root` line names the directory. The ownership and mode
checks do not cover the directory's ancestors, and a test that loads a
file by its path from outside the directory loads code the checks do
not cover. What the git check does not catch is stated in that
docstring.

A single module can still be run directly from the skill directory
(`.claude/skills/corpus-management/`, which holds the `tests` package),
for example:

```
python3 -m unittest tests.test_linters -v
```

but this direct command has a narrower scope: it runs only that one
module and misses the other `.claude/skills/corpus-management/tests/test_*.py` modules the gate runs
(web draft, standards currency, release delta and the
regression-gate guards).

The whole audit programme runs with:

```
.claude/skills/corpus-management/tools/run_all_audits.sh
```

The regression suite runs as gate 36 of the audit programme. See
[`.claude/skills/corpus-management/specs/specification-audit-programme.md`](../specs/specification-audit-programme.md) §6.

## Fixture isolation

Most tests create a fixture in a per-test temporary directory under
`tests/tmp/` at the repository root (created on demand) and pass explicit file paths to
the linter under test, so the linter does not scan the rest of the
repository during the test. Default-scope coverage fixtures instead build
a synthetic repository-shaped tree in a temporary directory, point the
linter's module root at it, and call the linter's collector or `main` in
process, to prove a path is reached in DEFAULT mode (not merely when an
explicit path bypasses default target selection). Either way the temporary
tree is removed after the test.

Isolation is provided by two complementary mechanisms:

1. **Per-test cleanup**: every fixture is owned and cleaned by the test
   that created it. `make_fixture` writes into a unique per-instance
   `mkdtemp` directory under `tests/tmp/` and registers its removal with
   `addCleanup`, and the other fixture helpers use `mkdtemp` the same
   way. The module-level `setUpModule` in `.claude/skills/corpus-management/tests/test_linters.py` only
   creates `tests/tmp/`; neither it nor any module-level teardown
   deletes anything, because a sweep could only ever delete fixtures a
   concurrently running instance owns (one run already overlaps itself:
   `DirectRunTests` launches the module as a child process).
   `ModuleFixtureOwnershipTests` pins this ownership contract.
2. **`.gitignore`**: `tests/tmp/` is gitignored (the `/tests/tmp/` entry in
   the root `.gitignore`), so a leftover
   fixture from a crashed test never enters version control.

Where fixtures actually live: `make_fixture` and most other helpers
allocate a unique per-instance `mkdtemp` directory under `tests/tmp/`,
and `_fixture_base` (for trees that hold permission-stripped entries)
allocates one outside the repository, in the system temporary
directory, which no gate walks. So `tests/tmp/` holds only uniquely
named per-run directories, plus one remaining fixed-name
positive-control file (`NarrativeScanScopeTests`, removed by its own
test's `finally`). `tests/tmp/` must stay outside `.claude`: a fixture under `.claude`
is exempt even as an explicit argument, so the linter under test would
scan nothing.

`.claude/skills/corpus-management/tools/lint_common.py`'s shared
`iter_targets` walk (and its `iter_markdown_targets` wrapper) has 21
callers in `.claude/skills/corpus-management/tools/`. A caller is a file
in that directory, other than `lint_common.py`, that calls one of the 2
functions it imports from `lint_common`, so the 10 tools that call their
own local `iter_targets` function are not counted. Its
`skip_test_scratch` switch is off by default, and only 4 gates turn it
on: gate 48
(`.claude/skills/corpus-management/tools/lint-ccm-aicm-citations.py`),
gate 61
(`.claude/skills/corpus-management/tools/lint-cobit-iso31000-citations.py`),
gate 73
(`.claude/skills/corpus-management/tools/lint-cobit-title-text.py`) and
gate 79
(`.claude/skills/corpus-management/tools/lint-ssdf-control-ids.py`).
Each walks the repository root by default and prunes the root
`tests/tmp/` tree from that walk, so the walk never lists or enters it.
The prune does not apply when the walk starts inside `tests/tmp/`, and
an explicit path under it is still scanned. A file symlink outside
`tests/tmp/` whose target is inside it is still listed; the walk does
not follow directory symlinks. A file one of those 4 gates lists and
then finds gone when it reads it is refused by name with exit 2, never a
traceback and never skipped. That includes gate 48's
`register-glossary.md` when it is gone before the gate's second read of
it.

The other 17 callers do not turn the switch on, and what they scan by
default depends on their default roots:

- 14 walk the repository root, so they scan `tests/tmp/`:
  `.claude/skills/corpus-management/tools/lint-acronym-consistency.py`,
  `.claude/skills/corpus-management/tools/lint-alignment-citation-existence.py`,
  `.claude/skills/corpus-management/tools/lint-ccm-provider-member-in-range.py`,
  `.claude/skills/corpus-management/tools/lint-cross-doc-numbers.py`,
  `.claude/skills/corpus-management/tools/lint-cross-file-section-names.py`,
  `.claude/skills/corpus-management/tools/lint-cross-file-section-refs.py`, `.claude/skills/corpus-management/tools/lint-date-format.py`,
  `.claude/skills/corpus-management/tools/lint-external-link-domains.py`,
  `.claude/skills/corpus-management/tools/lint-internal-references.py`, `.claude/skills/corpus-management/tools/lint-intra-doc-refs.py`,
  `.claude/skills/corpus-management/tools/lint-license-consistency.py`, `.claude/skills/corpus-management/tools/lint-pii-in-content.py`,
  `.claude/skills/corpus-management/tools/lint-secrets-in-content.py` and
  `.claude/skills/corpus-management/tools/lint-section-anchors.py`. The secrets and PII gates keep this
  source-tree coverage on purpose. Because they still list `tests/tmp/`,
  each refuses by name, with exit 2, a file it lists and then finds gone
  when it reads it, after reporting the findings in the files it did
  read; never a traceback and never skipped.
- 3 have narrower default roots that do not include `tests/tmp/`:
  `.claude/skills/corpus-management/tools/lint-document-control-codes.py` and
  `.claude/skills/corpus-management/tools/lint-document-iso-annex-a.py` walk the audited domain
  directories; and
  `.claude/skills/corpus-management/tools/lint-document-date-staleness.py` walks its fixed list of
  root-level documents, 2 specifications in `governance/` and the
  `CORPUS_SCAN_DIRS` roots from `lint_common`.

`tests/tmp/` lies outside `.claude`, and no `DEFAULT_EXEMPT_DIRS` entry
covers it. So a
fixture left by a crashed test can trip one of the 14 root
walkers in the main `.claude/skills/corpus-management/tools/run_all_audits.sh` sweep, and a fixture the
suite deletes mid-walk can still stop one of the other 12 with a
`FileNotFoundError`. Gates with their own walk are outside this
switch. Two of them prune the root `tests/tmp/` tree from their own
directory walk with the same helper, so crash residue there is never a
finding: the stub-document gate
(`.claude/skills/corpus-management/tools/lint-stub-documents.py`), which
still scans an explicit path under that tree or a walk that starts
inside it, and the orphan-document gate
(`.claude/skills/corpus-management/tools/lint-orphan-documents.py`), for
which a link from residue is not an inbound reference either. A file
either gate lists and then finds gone when it reads it is refused by
name with exit 2 (`lint_common.run_listed`), never a traceback and
never skipped.

So 8 gates refuse by name, with exit 2, a listed file gone when read.
6 do so through `lint_common`'s `scan_listed` and `refuse_vanished`:
`.claude/skills/corpus-management/tools/lint-ccm-aicm-citations.py`,
`.claude/skills/corpus-management/tools/lint-cobit-iso31000-citations.py`,
`.claude/skills/corpus-management/tools/lint-cobit-title-text.py`,
`.claude/skills/corpus-management/tools/lint-pii-in-content.py`,
`.claude/skills/corpus-management/tools/lint-secrets-in-content.py` and
`.claude/skills/corpus-management/tools/lint-ssdf-control-ids.py`.
The orphan-document and stub-document gates do so through
`lint_common`'s `run_listed` and `refuse_vanished`:
`.claude/skills/corpus-management/tools/lint-orphan-documents.py` and
`.claude/skills/corpus-management/tools/lint-stub-documents.py`.

Crash residue is deliberately NOT removed by the next run: a sweep
cannot tell a crashed run's files from a live run's, so an automatic
sweep could only ever delete fixtures a concurrently running instance
owns. Remove residue only by an explicit cleanup, run from the
repository root while no test run is active:

```
rm -rf tests/tmp
```

Never run that cleanup while a suite may be running: the live
fixtures under `tests/tmp/` are the running tests' own uniquely named
directories, so the command would delete fixtures those tests own.

## Global-state isolation

The regression suite is driven by `run-linter-regression.py`, which runs
the `unittest` module as a subprocess, and many linter invocations run in
their own subprocesses via the `run_linter` helper; some tests, however,
import linter modules and drive them in-process, so such a test
that patches a shared or module-level global (an environment variable, a
module attribute, `sys.argv`, a class attribute, or a monkeypatched function)
must restore it deterministically, or the mutation leaks into a sibling test
that runs later in the same process. Use one of the two sanctioned
mechanisms: `unittest.mock.patch` (in its context-manager or decorator form,
which restores the original on exit and on exception), or an explicit
`try/finally` that saves the prior value before the patch and restores it in
the `finally`. Restore even when the patched module was loaded fresh for the
test: relying on a discarded per-test module instance for isolation is
fragile, since a later change to a shared or cached import would silently
reintroduce the leak.

## Real-shell checks

A test or a verification that has to confirm how a real shell treats a command string (whether bash joins
a continuation, whether `sh -c` runs an argument) runs it through
[`.claude/skills/corpus-management/tools/run-shell-stubbed.py`](../tools/run-shell-stubbed.py), never through a shell-function stub, which a
nested `sh -c` does not inherit (in the earlier repository, that gap let a real `gh pr merge` run during hook verification).
The tool runs the command in restricted bash with PATH holding only gh and git stand-ins,
restricted `bash` and `sh` wrappers and a few harmless utilities, and with an environment built from scratch;
restricted mode then refuses a slash in a command name, a PATH change, `command -p`, `exec` and similar, so
a real gh or git cannot be reached. Output redirection is refused too, and `sh` is emulated by
`bash --posix`; the tool's docstring states these limits.

## Coverage

Each linter has its own `LinterTestCase` subclass (e.g. `LanguageLinterTests`,
`SecretsLinterTests`); the linter under test is identified by the
enclosing class, and individual test methods are named
`test_<rule>_<expected_outcome>` (e.g. `test_em_dash_flagged`,
`test_template_placeholder_domain_allowed_in_template_file`). Every
linter in the audit programme has at least one positive test for its
primary rule. Additional rule-specific, negative, and environmental
tests can be added as maintenance reveals the need.

Generator-output drift checks use the same positive-control principle. Gate 34
(`.claude/skills/corpus-management/tools/build-portal.py --check`) is covered by `PortalGeneratorCheckTests`: one
test requires the checked-out portal and scorecard to be in sync, and one
redirects the generator to a temporary tree and requires drift in either
generated output to return non-zero.

When a fixture targets a specific filter path or branch of a linter
CHANGE (a widened window, a new skip class, a new verdict), verify
before commit that the fixture FAILS against the pre-change linter
(or a deliberately weakened copy): a fixture that passes both states
guards nothing. The motivating catch, in the earlier repository, was a hollow fixture whose link
filename satisfied an unrelated filter path, so the new trailing-window
code was never exercised; the next build applied the weakened-copy
mutation test to all four of its fixtures as the standing form of this
rail.

## Refreshing CLI inventory pins

`ExplicitPathCliInventoryTests` in `test_linters.py` documents the `INVENTORY`
policies and `DEPENDENCIES` pins. Review the changed files' argument handling and
any new delegation before updating a pin. From the repository root, name only
the reviewed paths:

```sh
python3 -I .claude/skills/corpus-management/tests/refresh_cli_inventory.py .claude/skills/corpus-management/tools/detect-collection-candidates.py
```

The helper updates existing rows with the inventory's pin algorithm, preserving
policy labels. It refuses duplicate, noncanonical, missing, symlinked or unknown
paths and mismatched rows before writing `test_linters.py`. It does not select
files, add rows or perform the review. Inspect the resulting diff and run
`ExplicitPathCliInventoryTests` after refreshing. New files and changed policies
still require explicit inventory edits and review.
