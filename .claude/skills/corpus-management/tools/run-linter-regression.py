#!/usr/bin/env python3
"""Thin wrapper that runs the full .claude/skills/corpus-management/tests/ regression suite.

The audit programme's linter regression test suite gate invokes this
script (a gate in the inventory; its number is maintained in
``.claude/skills/corpus-management/specs/specification-audit-programme.md`` §6 and is not repeated
here, because gate numbers shift when a gate is inserted). It exists so
that the 3 audit-programme surfaces that hold this gate (spec inventory,
runner, pre-commit hook; the workflow holds only the section 4 CI subset,
which excludes it) can reference the same ``.claude/skills/corpus-management/tools/X.py`` shape
that the gate-name parity linter expects.

Discovers every top-level ``.claude/skills/corpus-management/tests/test_*.py`` file itself (sorted by
module name), prints the module list it runs, and runs all of the
modules in ONE ``unittest`` invocation, so a new test file is in the
gate by existing rather than by a hand-maintained module list or a
per-class re-export in ``.claude/skills/corpus-management/tests/test_linters.py`` (in the earlier
repository, the hand-maintained list ran two modules and covered the
other test files only through such re-exports, which a new file or
class silently misses). Only top-level ``.claude/skills/corpus-management/tests/test_*.py`` files are
in scope: a ``test_*.py`` file inside a ``.claude/skills/corpus-management/tests/`` SUBDIRECTORY is a
refusal (exit 2, naming the nested file), never a silent omission, and
so is a ``.claude/skills/corpus-management/tests/`` subdirectory that cannot be inspected at all (a
symlinked subdirectory, an unreadable one, or a ``test_*`` package
directory).

Refusals never soften to green:

* Before running anything, ``main`` re-enumerates ``.claude/skills/corpus-management/tests/`` with
  ``os.walk`` (not the discovery glob) and refuses (exit 2) when the
  run list does not exactly match the on-disk top-level test files.
  This completeness self-check lives HERE, not in a test module, so a
  run-list regression that drops a test module (including
  ``.claude/skills/corpus-management/tests/test_linters.py`` itself) cannot also remove the check. The
  walk uses an ``onerror`` handler and refuses a subdirectory it
  cannot inspect, a symlinked subdirectory, and a ``test_*`` package
  directory, so no test file can hide behind an unwalkable entry.
* The child driver repeats the enumeration itself against its OWN
  ``sys.argv`` and refuses (exit 2) when the two differ, so a filter
  applied to the child's argv, or inside the driver, cannot drop a
  module (in the earlier repository, the parent validated only its own
  module list, not what the child ran).
* A discovered file whose import raises ANYTHING, ``BaseException``
  included (an import-time ``SystemExit(0)`` must not become a green
  run), is a refusal: exit 2, naming the file.
* The driver loads each module's suite and refuses (exit 2, naming
  the file) a module that contributes zero test cases, so an empty
  ``load_tests`` or a class moved off ``TestCase`` cannot hollow a
  module out to ZERO tests silently. A PARTIALLY hollowed module (a
  ``load_tests`` that returns some but not all of a module's tests)
  is NOT detected: the loaded suite is the gate's only ground truth,
  so the sentinel's per-module counts match what was loaded, not what
  the file defines.
* Completion is established from the child's own executed suite, not
  from summary text: the driver runs with ``exit=False`` and emits a
  final sentinel line carrying a per-run nonce from this parent plus
  ``testsRun``, ``notStarted`` (see below), the per-module test counts
  and ``wasSuccessful``. A green child exit is believed only when that
  sentinel is the LAST stderr line, the nonce matches, the per-module
  counts name exactly the handed modules with at least one test each,
  ``testsRun`` plus ``notStarted`` equals their sum (with ``testsRun``
  at least 1), and ``wasSuccessful`` is True; otherwise the run is
  refused with exit 2. A premature ``SystemExit`` from ``load_tests``,
  ``setUpClass`` or ``setUpModule`` ends the child before the sentinel
  and is therefore refused, and a stray ``Ran N tests`` line written
  by a grandchild that inherits stderr cannot stand in for it.
* The nonce travels over the child's STDIN (this parent writes it to
  a pipe; the driver reads it and rebinds its stdin to ``os.devnull``,
  closing the pipe, before importing any test module), never on argv
  and never in the environment, so it never appears in ``sys.argv``,
  ``os.environ`` or ``/proc/<pid>/cmdline`` (in the earlier
  repository, with the nonce on argv, a ``load_tests`` could read it
  and forge the sentinel). What the nonce and sentinel defend against:
  accidental early exits (a premature ``SystemExit`` before the
  sentinel), grandchild or stray output standing in for the summary
  or the sentinel, dropped modules, and zero-test modules. What they
  do NOT defend against: test code in the child process that
  deliberately reads the driver's state and forges a complete
  sentinel. The driver is a ``python -c`` script, so the nonce it
  reads is a module-level global of ``__main__`` for the life of the
  child, and one line of test code (``import __main__`` and then
  ``__main__.nonce``) recovers it; this is a documented accepted
  residual, pinned by a test in ``.claude/skills/corpus-management/tests/test_regression_gate.py``
  (such code could equally monkeypatch ``unittest``, patch the
  driver's globals, or replace the result object; no in-process
  scheme is proof against deliberately adversarial in-process code).
  Nor do they defend against a partially hollowed module (see the
  zero-test bullet above).
* A ``SkipTest`` raised in ``setUpClass`` bypasses ``startTest`` for
  every test of that class, so ``testsRun`` legitimately undercounts
  the loaded suite. The driver counts those tests from the loaded
  suite (unittest runs ``setUpClass`` once per run of consecutive
  cases of the same class object, so among the occurrences the run
  passed over without a start since the previous matched start, each
  such run takes one ``setUpClass`` skip record of that class arrived
  in that stretch, matched by the ``module.qualname`` name unittest
  gives the record, and each occurrence in a run that took a record
  counts once; a run with no record left counts as dropped, so a
  skipped class loaded twice is counted per occurrence, two classes
  sharing a module and qualname are two runs, and one skip record
  never covers two runs; one run contributes at most one counted
  record: a class cleanup's ``SkipTest`` after a skipped
  ``setUpClass`` is recorded under the same ``setUpClass`` name, and
  such further records of one run, told apart from a later run's by
  arriving back to back (no start and no other skip record in between)
  with the same holder and the same ``_previousTestClass`` on the
  result, are discarded, not credited to a later run) and reports them
  as ``notStarted`` in the sentinel, so a run unittest itself reports
  green with such skips in a module that otherwise ran is not refused,
  while a dropped test (which no skip record accounts for) still is.
  Both hold only for a suite that runs its cases in its flattened
  order (see the reordering-suite residual below). The grouping of
  records into runs depends on unittest's private _previousTestClass
  attribute and its set-up order (set to a run's class only after that
  class's set-up; read in CPython 3.14 and 3.11 ``suite.py``), which
  unittest does not document, so a change there could misgroup records
  (an accepted residual). When the result object has no
  ``_previousTestClass`` attribute at all as a ``setUpClass`` skip
  record arrives, the run is refused (exit 2, naming
  ``_previousTestClass`` and the Python version), never grouped by a
  default; ``None``, its value before the first test, is an answer.
  ``notStarted`` counts only these ``setUpClass`` skips: a test of a
  skip-decorated class reaches ``startTest`` (``testsRun`` counts it),
  and a test a ``SkipTest`` in ``setUpModule`` kept from starting is
  not counted, so it can only make that reconciliation fail (a handed
  module with no credited start is refused by the next bullet; a
  helper module outside the run list, whose class a handed module
  loaded, is refused by the reconciliation).
* Every module must earn at least one CREDITED START (a file on the
  run list is not a file whose tests ran). This per-module rule is
  separate from the sentinel's ``notStarted`` count above. A credited
  start is a test from this module's loaded suite that reaches
  ``startTest`` outside a skip-decorated class: a started test is
  credited to the handed module whose suite, as ``unittest.main``
  loads it (one suite per module, in argv order), contains it,
  whatever the test's type (``TestCase``, ``unittest.FunctionTestCase``,
  a doctest case, or any other test object). Credit is per suite
  OCCURRENCE, not per case object: the driver lists every occurrence
  in flattened suite order (holding each case alive until the run
  ends, so no id or identity is reused) and matches each start, by
  identity, to the next pending occurrence of that object. Before the
  run, a case object that appears in more than one handed module's
  flattened suite is refused (exit 2, naming the modules): with one
  object in two modules' suites, forward matching plus a
  ``setUpClass``-skipped class between the occurrences credited the
  wrong module in the earlier repository, giving a false pass or a
  false refusal, so every occurrence a start can match lies in one
  module's suite. The gate checks that each module's suite starts
  something, not who wrote the test's code (in the earlier repository,
  two successive designs credited the module defining the code, and
  every variant refused legitimate modules or credited crafted ones).
  Before crediting, the driver checks the pairing: ``unittest.main``
  must load exactly one suite per handed module, each with the case
  count the driver's own load found for that module; otherwise it
  refuses (exit 2, naming the mismatch) rather than guess (a
  ``load_tests`` that returns a different case count on a second load
  fails this; one that returns different cases in the same number does
  not, see the residuals below). When unittest itself reports the run
  green, the driver refuses (exit 2, naming the file) a module with no
  credited start, as ".claude/skills/corpus-management/tests/X.py: N loaded, 0 credited starts" plus
  the definition above; the refusal names no cause. Skips: a test that
  a ``SkipTest`` raised in ``setUpModule`` or ``setUpClass`` kept from
  ``startTest`` is not a credited start, and neither is a test whose
  class is skip-marked by a class decorator (``unittest.skip``, or
  ``skipIf`` or ``skipUnless`` whose condition skips, on the class or
  a base class), even though unittest calls ``startTest`` for such a
  test before it reads the class flag; the flag is read from
  ``test.__class__``, as unittest reads it. So a module whose every
  loaded case is skipped at class level, by either means, is a
  refusal. A module whose loaded suite holds no cases is refused
  earlier, before the run, by the zero-test-cases check above.
  Accepted residuals: the pairing check compares case counts per
  suite, not case identity, so a second load that returns different
  cases in the same number passes it, and its cases are credited as
  ``unittest.main`` loaded them; a start is matched to the next
  pending occurrence in unittest's run order, so a test that itself
  starts another loaded case object (outside the suite's own
  iteration) can move the match (test code controlling the run is the
  in-process residual below); a suite that reorders, drops or
  substitutes cases, in its own ``run`` or its ``__iter__``, and a
  test object that is not a suite but runs inner cases, are outside
  what the gate can account for, because crediting and the
  ``setUpClass`` skip reconciliation both assume a suite runs its
  cases in its flattened order (observed effects: a module whose
  reordering suite holds a ``setUpClass``-skipped class can be falsely
  refused, and a dropping suite can produce a false pass without a
  shared case object; no current module uses such a suite or test
  object); a module that only imports and loads another module's
  ``TestCase`` classes earns credit for their started tests
  (borrowing; no current module does this; the gate checks that each
  module's suite starts something, not who wrote it); a test skipped
  individually (a skip decorator on the test method, or
  ``self.skipTest`` inside the test or its ``setUp``) is a credited
  start, so a module whose every test is skipped individually is not
  refused; and test code can forge the result in-process (the
  ``__main__.nonce`` residual above).
* A run unittest itself reports as failed (``wasSuccessful()`` False,
  including an error, not a skip, raised by ``setUpModule`` or
  ``setUpClass``) is never turned into that zero-started refusal: the
  driver exits 1 with unittest's own failure report, and this script
  forwards the 1 (in the earlier repository, such a run printed a
  refusal naming a ``SkipTest`` cause it did not have and exited 2).
* A green child exit additionally needs unittest's own ``Ran N
  tests`` line with N at least 1 somewhere in its stderr.

The child's stderr is streamed to this process's stderr line by line
as it arrives (and accumulated for the checks above); stdout is
flushed before the child starts, so the module list precedes the
child's output even when stdout is a pipe, and a refusal message
always starts on its own line. Passing output: stdout carries the
module list ("Running test modules:" and one indented module name per
line); stderr carries unittest's own output unchanged (progress, any
failure detail, "Ran N tests" and "OK"), followed by the sentinel as
its one extra, last line.

Exit code is otherwise forwarded from unittest: 0 if all tests pass,
non-zero on failure (1 when unittest reports a failure or an error).

Shard mode (the pre-push guard's local shards use it, and so does an
external caller that adds ``--results-record FILE``, described in the
results-record section below): ``--shard I/K`` runs one deterministic
slice of the same suite, and
``--verify-shards K`` checks the slicing without running a test. A UNIT
is a maximal run of consecutive occurrences of one class object within
one module's loaded suite, flattened in suite order, exactly the unit
``.claude/skills/corpus-management/tools/measure-regression-timings.py`` measures (``compute_units``
here is kept in agreement with that tool by a regression test). Units
are assigned to the K shards by a deterministic greedy balance over
the measured weights in ``.claude/skills/corpus-management/tests/regression-shard-weights.json``
(largest weight first, ties by unit key, each unit to the least-loaded
shard, ties to the lowest shard number); a unit the weights file does
not name gets a small default weight, so the weights only move units
between shards and never decide whether one runs. Every shard child
recomputes the WHOLE selection and refuses (exit 2) unless it is an
exact partition of the units its own suite load found: a unit no shard
selects, a unit two shards select, a selected unit the suites do not
hold, and an empty shard are each a refusal, so a selection defect
fails every shard loudly rather than dropping a test silently. The
shard child keeps the plain run's refusal posture: its argv module
list must match the on-disk .claude/skills/corpus-management/tests/test_*.py files, an import that
raises anything (BaseException included) is a refusal, a zero-case
module is a refusal, a case object in two modules' suites is a
refusal, an unreadable or malformed weights file is a refusal, the
nonce travels over the child's stdin, and a green exit is believed
only with unittest's own ``Ran N tests`` line and a nonce-carrying
sentinel as the last stderr line whose ``testsRun`` plus ``notStarted``
equals the selected occurrence count, reconciled per unit (every
selected occurrence reached ``startTest`` or is accounted by a
``setUpClass`` ``SkipTest`` record, with the same record-grouping
rules as the full run), with at least one credited start in the shard.
The shard sentinel also carries ``credited`` (the shard's credited
starts) and one per-module credited-start token for EVERY discovered
module (zero allowed): a credited start is credited to the module
whose loaded suite holds the started occurrence, exactly as in the
full run. The parent refuses a sentinel whose module names are not
exactly the handed modules, whose per-module counts do not sum to its
``credited`` total, or whose ``credited`` exceeds ``testsRun``; and,
when the ``GITHUB_OUTPUT`` environment file is set (the GitHub Actions
step-output file, which the pre-push guard points at a per-shard
file), it appends the counts as a ``credited`` multi-line step output
of block-style ``module: count`` lines (refusing, exit 2, when that
file cannot be written), so each shard publishes its counts as step
outputs. The sentinel and the outputs also carry two digests
(``unit_set_digest``): ``unitset``, the sha256 of the TOTAL unit list
the shard's own suite load found, and ``selection``, that of its
selected units, published as the ``units_sha256`` and
``selected_sha256`` outputs. The reconcile step
(.claude/skills/corpus-management/tools/reconcile-regression-shards.py) sums the counts across all
shards and fails when any discovered module's total is zero, applying
before merge the serial runner's refusal of a module with no credited
start, and fails unless every shard's ``units_sha256`` is the same, so
two runners that discovered different suites cannot pass as one
partition; a shard output that is missing, malformed, or naming a
module set other than the on-disk .claude/skills/corpus-management/tests/test_*.py files is a refusal
there, never a pass. No workflow runs shards: the quality
workflow's 1 small GitHub job runs only the section 4 CI subset of
gates and the delta gates, and the full suite, gate 36 whole included,
runs on the local server for the local-quality commit status and in
the nightly sweep. The pre-push guard (.claude/skills/corpus-management/tools/pre-push-guard.sh) runs
the K shards locally, each in its own temporary detached checkout
with ``GITHUB_OUTPUT`` pointed at a per-shard file, and reconciles
those files with ``reconcile-regression-shards.py --shard-outputs``.
Residuals specific to shard mode, beyond the full run's: within one
shard the zero-credited refusal is for the shard as a whole (at least
one credited start anywhere in it); the per-module rule is enforced
across shards by the reconcile step, so it holds only where that step
runs (the pre-push guard's local shards; the plain run, which
.claude/skills/corpus-management/tools/run_all_audits.sh, the nightly sweep's command, and the
pre-commit hook invoke, keeps the serial per-module rule). Two units of one class object
that land in one shard with nothing between them run under one
``setUpClass`` where the whole suite sets the class up twice (the
standard loader yields one unit per class, so no current module is
affected). Weights are advisory balance data; the selection mechanism,
never a weight, decides membership.

Extra suite root (optional; this repository ships no such suite and
reads no private file): when the environment variable
``GRC_EXTRA_SUITE_ROOT`` is set and the script runs with no argument
(the plain run's form, which .claude/skills/corpus-management/tools/run_all_audits.sh uses for
gate 36), the plain run above runs this skill's suite first, exactly
as without the variable, and then a second suite from that directory,
which lies outside this repository and holds its own ``tests/``
package (the maintainer's private suite is the intended user). The
second suite runs in its own child with its own nonce and sentinel and
every check above, with the extra directory as the child's cwd, and
that child's environment adds ``GRC_PUBLIC_CHECKOUT`` set to this
repository's root, so its tests can find the public tree under test.
Stdout names the resolved directory (``Extra suite root
(GRC_EXTRA_SUITE_ROOT): <path>``) before the second module list and
ends with ``Suite results: public exit A, extra exit B``. The second
suite runs even when the first run fails; the exit status is 2 when
either run refused, otherwise the first run's status when it is
nonzero, otherwise the second run's, so neither result can hide the
other. ``--extra-suite`` runs the second suite alone, with the same
checks, header and child and no ``Suite results`` line (refused, exit
2, when the variable is unset). ``--shard`` covers this skill's suite
only, so with the variable set it is refused (exit 2) rather than
leaving the second suite out silently; the pre-push guard's full path
therefore runs its six ``--shard`` runs without the variable and then
``--extra-suite`` as its own step, from its first shard's checkout of
the commit being pushed. ``--verify-shards`` runs no test and checks
this skill's slicing only, so it neither reads nor checks the variable.

Before anything runs, the variable is refused (exit 2, naming it) when
it is empty, not an absolute path, cannot be resolved, does not
resolve to a directory, or resolves inside this repository; when the
directory is not owned by this process's effective user, or is group-
or world-writable, since another account could then plant test code
that gate 36 runs as this one (checked before ``tests/`` is looked up,
so a directory this account cannot search is refused for its owner or
mode, or because its ``tests/`` cannot be inspected, never as one with
no ``tests/``); when it has no ``tests/`` directory (a symlinked
``tests/`` is refused, like a symlinked subdirectory), or its
``tests/`` fails the same owner and mode check; and when that suite
fails the completeness check above (no top-level ``tests/test_*.py``
file, a nested test file, a test package directory, a symlinked
subdirectory, or a ``tests/`` the walk cannot read). It is refused too
when anything under the directory is a symlink, is not owned by this
process's effective user, or is group- or world-writable: every file
and directory under it is checked, whatever its name, since a test can
load code from any of them (``importlib.import_module`` loads a
package whose name is not an identifier, such as ``build-output``, and
any file can be loaded by its path), so a virtual environment kept
there is refused for its symlinks and belongs elsewhere. A ``.git``
directory is no exception: git reads or runs many files there by
fixed name (the config and hooks, ``config.worktree``, ``commondir``,
``info/attributes``, the index, and each submodule's config and hooks
under ``modules/``), so a test that runs git in the directory runs
what another account could plant in any of them. Every entry under
``.git``, at any depth, is therefore checked with the same owner, mode
and symlink rules as everything else, and a group-writable file
anywhere under the directory, ``.git`` included, is refused. Once
that walk passes, the directory's repository is checked with git
itself as the authority, so the directory must be a git repository
with a real ``.git`` directory; ``_git_redirect_refusal`` states, once,
what that check refuses and what it does not catch. The
suite's repository must be created and used under umask 022: a
``git init`` or ``git clone`` under umask 002 leaves ``.git``, its
config and its hooks group-writable, a commit under umask 002 leaves a
group-writable index, ``COMMIT_EDITMSG`` and logs, and a checkout,
merge or pull under umask 002 leaves the files it writes
group-writable. ``core.sharedRepository`` (for example
``git init --shared=0644``) can stand in for umask 022 only where git
then writes no group- or world-writable file, which it does not
guarantee: it does not set the modes of checked-out files, and with
git 2.53.0 a commit under umask 002 still left ``.git/COMMIT_EDITMSG``
group-writable. Tests must not write under the directory either: a
file a test writes there under a umask such as 002 is group-writable,
so the next run is refused. When
``GRC_GUARD_CLONE_ROOT`` is set
(the pre-push guard's step 1c sets it to the clone being pushed, since
this file then runs from a temporary checkout of that clone, so "this
repository" is the checkout), the directory is also refused when it
resolves inside that clone, and a value of that variable that is
empty, not absolute, or does not resolve to a directory is refused.
A symlink in the path itself is
allowed, and the resolved path is the one used and printed. Every one
of these checks runs again just before the second child starts, and
the variable must still resolve to the same directory, so a
``tests/`` swapped for a symlink, or a path retargeted, while the
first suite runs is refused (exit 2) too. Unset, nothing changes: no
line is added, and the child, its argv, cwd and environment are as
before. Set, the second child's environment is this process's with
every ``GIT_*`` variable removed, ``GRC_PUBLIC_CHECKOUT`` added,
``GIT_CEILING_DIRECTORIES`` set to the
directory's parent and ``GIT_NO_LAZY_FETCH`` set to 1 (see
``_git_redirect_refusal`` for all three), ``PYTHONDONTWRITEBYTECODE``
set to 1, and
``PYTHONPYCACHEPREFIX``, ``GRC_EXTRA_SUITE_ROOT``,
``GRC_GUARD_CLONE_ROOT`` and ``PYTHONPATH`` removed: so git that
child runs in the directory selects the repository, objects and
config the git check validated, not one an inherited variable names,
that child
writes no bytecode cache into the directory (a ``__pycache__`` made
under a umask such as 002 is group-writable, so the next run would be
refused) and reads none from a cache directory outside it, a test that
runs this file does not start the extra suite again, and no inherited
``PYTHONPATH`` puts a directory the checks do not cover on the child's
import path. Residuals: the
ownership and mode checks do not cover the directory's ancestors; a
test that loads a file by its path from outside the directory loads
code the checks do not cover; what the git check does not catch
is stated in ``_git_redirect_refusal``; the checks
run twice, not continuously, so a change between the second check and
the child's own walk is not seen; and the completeness and crediting
refusal messages keep the literal
``.claude/skills/corpus-management/tests/`` text, so a refusal about the second suite
names its directory only through its ``GRC_EXTRA_SUITE_ROOT=`` prefix
(before any run) or the preceding ``Extra suite root`` line.

Results record: ``--shard I/K --results-record FILE`` (in exactly that
argument order) runs shard I of K as above and has the shard child
driver write a JSON record of the shard's selected occurrences to FILE.
``--results-record`` is valid only with ``--shard``: with a plain run,
with ``--verify-shards`` or in any other form it is a refusal (exit 2).
The record carries a per-shard token that the caller supplies in the
environment variable ``GRC_REGRESSION_RECORD_TOKEN``, which this runner
defines (``RESULTS_RECORD_TOKEN_ENV``); when ``--results-record`` is
given and that variable is unset or empty, or FILE is empty, the run is
refused (exit 2) before any test runs. When ``GITHUB_OUTPUT`` is set,
the run is refused (exit 2) before the shard starts when the same-file
check below refuses FILE and ``GITHUB_OUTPUT`` as one file, because the
parent appends its outputs to ``GITHUB_OUTPUT`` after the record is
written. The check creates, opens for writing or removes no file at
either name. It refuses when (1) both names exist and are the same file
(device and inode, following symbolic links as the writers would, so
the same path, a symlink, a ``..`` component and a hard link count),
when (2) their resolved parent directories are the same directory
(device and inode) and their final names are equal under
``str.casefold``, or when (3) a lookup it needs raises an error other
than the expected absence of a final name (a missing directory
included); a failed lookup is a refusal, never read as distinct names.
Each name is first walked as the writers would walk it, so only its
final name may be absent: a missing component that a later ``..`` would
cancel, in the name or in a symbolic link's target, is a refusal under
(3), never resolved away. The name as spelled is then looked up once
more with os.stat, so the kernel's own limit on the symbolic links one
lookup follows (40 on Linux, the links in its directories and in its
final name counted together) decides, and an ELOOP there is a refusal
under (3) too (_walk_as_open).
Residual: rule (2) also refuses names that a case-sensitive filesystem
would keep distinct: names that differ only in case, and names that
``str.casefold`` equates beyond case (full case folding, so
``strasse.json`` and ``straße.json``, for example), a deliberate
fail-safe over-refusal; other filesystem-level equivalences of absent names
(Unicode normalization, for example) are not detected; and the result
holds only at the moment of the check, so a pathname change between it
and the driver's create or the parent's append is not seen
(_same_file_entry). The driver reads the token
before importing any test module and removes it from its own
``os.environ``, so the subprocesses a test starts do not inherit it.
The record is one JSON object: ``schema`` 1, ``token``, ``shard`` (the
``I/K`` spec), ``units_total`` (every unit key of the whole load,
sorted) and ``units``, one entry per selected unit in suite order with
its ``key``, its ``size`` (the unit's occurrence count) and its
``cases``, one per occurrence in suite order with ``index`` (from 0),
``id`` (``case.id()``), ``outcome`` and ``reason``. The outcome is
``passed``, ``failed``, ``error``, ``skipped``, ``expected_failure``,
``unexpected_success`` or ``not_started``: ``not_started`` is an
occurrence that a ``SkipTest`` in ``setUpClass`` kept from starting
(the occurrences the sentinel counts as ``notStarted``), a failing
subtest makes its test ``failed`` (``error`` when the subtest raised
something other than the test's failure exception), a ``SkipTest``
raised inside a subtest is attached to its test's occurrence (unittest
reports that skip on the subtest object, recognized through unittest's
private ``_SubTest`` class, an accepted residual like
``_previousTestClass``, and reports no success for the test), ``error``
outranks ``failed`` and both outrank any other outcome recorded for the
same occurrence, among the other outcomes the first one recorded for
the occurrence holds (so a test whose subtests skip while none fails or
raises is ``skipped`` with the first skip's reason), and an occurrence
with no recorded outcome that is not
``not_started`` (it never started because a class or module set-up
raised, which makes the run fail, or it started and reported nothing)
is ``error``, never ``passed``. ``reason`` is the skip reason for
``skipped`` and ``not_started`` and empty otherwise. The driver writes
the record once, after its own per-unit accounting holds and before
its sentinel, by opening FILE with ``O_CREAT|O_EXCL|O_NOFOLLOW``: an
existing entry at FILE (a symlink included) is never followed or
overwritten, and a FILE that cannot be created or fully written is a
refusal (exit 2, with no sentinel). The driver writes no record when
it refuses earlier, and does write one for a run unittest reports as
failed (exit 1). The parent's sentinel and ``GITHUB_OUTPUT`` checks
still run after the record is written, so a record on disk does not by
itself mean the shard was accepted; the exit status decides. FILE is
made absolute against the caller's working directory, without
resolving symlinks or collapsing ``..`` components. Residual: the token is in the driver's own process
(in its environment at start and in a module-level global of
``__main__``), so test code in the child can read it and forge a
record, as it can forge the sentinel (the in-process residual above).

Stdlib-only Python 3.14.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
import re
import secrets
import stat
import subprocess
import sys
import unittest
from pathlib import Path

# Two anchors. SUITE_ROOT is the skill directory that holds tests/:
# discovery, the completeness check, the child's cwd (tests.X imports)
# and its scandir("tests") are suite uses, and every function parameter
# named repo_root takes this suite anchor (the gate 36 fixtures pass
# their own temporary suite root under that name). REPO_ROOT is the
# repository root, stated literally for this file's location
# (<root>/.claude/skills/corpus-management/tools/), and anchors
# repository-relative paths such as the shard-weights file.
SUITE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[4]

# Shard-mode constants (see the docstring's shard-mode section). The weights
# file is committed, measured data from .claude/skills/corpus-management/tools/measure-regression-timings.py;
# a unit it does not name gets DEFAULT_UNIT_WEIGHT, and no effective weight
# falls below MINIMUM_UNIT_WEIGHT, so a crowd of unmeasured units still
# spreads across shards instead of piling onto one.
WEIGHTS_RELATIVE_PATH = ".claude/skills/corpus-management/tests/regression-shard-weights.json"
WEIGHTS_PATH = REPO_ROOT / WEIGHTS_RELATIVE_PATH
# The same file named from the suite anchor, so a shard run over a given
# suite root reads that suite's weights.
WEIGHTS_SUITE_RELATIVE = WEIGHTS_PATH.relative_to(SUITE_ROOT)
WEIGHTS_SCHEMA_VERSION = 1
DEFAULT_UNIT_WEIGHT = 0.1
MINIMUM_UNIT_WEIGHT = 0.001

# Optional extra suite (see the docstring's extra-suite section). The
# variable names a directory outside this repository that holds its own
# tests/ package; the extra run's child also gets PUBLIC_CHECKOUT_ENV,
# set to REPO_ROOT, so that suite can find the public tree under test.
EXTRA_SUITE_ENV = "GRC_EXTRA_SUITE_ROOT"
PUBLIC_CHECKOUT_ENV = "GRC_PUBLIC_CHECKOUT"
# The pre-push guard's step 1c runs this file from a temporary checkout of
# the clone being pushed, so REPO_ROOT is that checkout; the guard names
# the clone itself in this variable, and the extra root is refused inside
# either.
GUARD_CLONE_ENV = "GRC_GUARD_CLONE_ROOT"

# Results-record constants (see the docstring's results-record section).
# This runner defines the environment variable that carries the per-shard
# record token to ``--shard I/K --results-record FILE``.
RESULTS_RECORD_TOKEN_ENV = "GRC_REGRESSION_RECORD_TOKEN"
RESULTS_RECORD_SCHEMA_VERSION = 1
RESULTS_RECORD_OUTCOMES = ("passed", "failed", "error", "skipped",
                           "expected_failure", "unexpected_success",
                           "not_started")

# Child driver: FIRST consume the per-run nonce from stdin and rebind
# stdin to os.devnull (closing the pipe), before any test module is
# imported; the nonce is never on argv or in the environment (a
# load_tests reading sys.argv or /proc/<pid>/cmdline finds only module
# names). The nonce binding below is a module-level global of __main__
# (this driver runs as a python -c script), so test code in this process
# CAN recover it via "import __main__" and forge the sentinel: a
# documented accepted residual, pinned by .claude/skills/corpus-management/tests/test_regression_gate.py
# and stated in the module docstring above. Then refuse
# (exit 2) when the argv module list differs from the driver's own
# enumeration of top-level .claude/skills/corpus-management/tests/test_*.py files, so a filtered child
# argv (or a filter inside this driver) cannot drop a module. Then
# import every module, refusing loud (exit 2, naming the file) when one
# cannot be imported; the import check catches BaseException, not Exception:
# a module raising SystemExit(0) at import time would otherwise end the
# child with exit 0 before any test runs. Then load each module's suite and
# refuse (exit 2, naming the file) a module contributing zero test cases.
# Run with exit=False,
# refusing (exit 2) when unittest.main's suites do not pair one-to-one
# with the handed modules and their loaded counts, or when one case
# object is in more than one module's suite (naming them), recording per module
# its credited starts (occurrences in its loaded suite that reach
# startTest outside a skip-decorated class), and, when
# unittest reports the run green, refuse (exit 2, naming the file) a
# module with none. Then emit the sentinel line the parent requires as
# the last stderr line: the nonce, testsRun, notStarted (loaded
# occurrences a SkipTest in setUpClass kept from reaching startTest,
# counted per occurrence via the skip records' setUpClass holders),
# wasSuccessful and the per-module test counts.
_DRIVER = """\
import importlib
import os
import sys
import unittest

nonce = sys.stdin.readline().strip()
devnull = os.open(os.devnull, os.O_RDONLY)
os.dup2(devnull, 0)
os.close(devnull)
modules = sys.argv[1:]
on_disk = sorted(
    "tests." + entry.name[:-3]
    for entry in os.scandir("tests")
    if entry.is_file(follow_symlinks=False)
    and entry.name.startswith("test_") and entry.name.endswith(".py"))
if sorted(modules) != on_disk:
    print("REFUSED: driver argv modules %s do not match on-disk "
          ".claude/skills/corpus-management/tests/test_*.py files %s" % (sorted(modules), on_disk),
          file=sys.stderr)
    sys.exit(2)
failed = False
for name in modules:
    try:
        importlib.import_module(name)
    except BaseException as exc:
        print("REFUSED: cannot import .claude/skills/corpus-management/tests/%s.py: %r"
              % (name.partition(".")[2], exc), file=sys.stderr)
        failed = True
if failed:
    sys.exit(2)
def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.suite.BaseTestSuite):
            yield from flatten(item)
        else:
            yield item

loader = unittest.defaultTestLoader
counts = {}
for name in modules:
    suite = loader.loadTestsFromName(name)
    counts[name] = suite.countTestCases()
    if counts[name] < 1:
        print("REFUSED: .claude/skills/corpus-management/tests/%s.py contributes zero test cases"
              % name.partition(".")[2], file=sys.stderr)
        failed = True
if failed:
    sys.exit(2)
# Record, per handed module, its credited starts: how many occurrences
# in its own loaded suite reach startTest. A started test is credited to
# the handed module whose suite (as unittest.main loads it, one per
# module in argv order) contains it; the gate checks that each module's
# suite starts something, not who wrote the test's code, so a module
# that loads another module's TestCase class earns credit for it (an
# accepted residual). Before crediting, the pairing is checked: one
# suite per handed module, each with that module's loaded count, or the
# run is refused rather than credited by guesswork. A test whose class
# is skip-marked (unittest.skip, or skipIf/skipUnless taking effect, on
# the class or a base) reaches startTest before unittest reads the
# class flag (from test.__class__, read the same way here), but is not
# credited. Credit is per suite occurrence, not per case object: every
# occurrence is listed as (case, module) in flattened suite order, and a
# start is matched to the next pending occurrence of that same object
# (identity, not equality). A case object in more than one module's
# suite is refused before the run, so a match never crosses modules;
# a suite that reorders, drops or substitutes cases (in its run or its
# __iter__), or a non-suite test object running inner cases, is a
# documented residual.
# The list holds every case alive until the run ends
# (unittest's suites drop each case or sub-suite once run, which frees
# it), so matching by identity never meets a reused id. Occurrences a
# start passes over never started; a run of consecutive occurrences of
# one class object among them is notStarted when a setUpClass skip
# record of that class, arrived since the previous matched start and not
# yet taken by an earlier such run, accounts for it (one counted record
# per run; a run's further records under the same holder, from a class
# cleanup that skips after setUpClass skipped, are discarded on arrival).
occurrences = []
started = dict.fromkeys(modules, 0)
class StartRecordingResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.next_occurrence = 0
        self.class_skips = {}
        self.last_record = None
        self.not_started = 0
    def settle(self, upto):
        # unittest sets a class up once per run of consecutive cases of
        # the same class object (not the same name: two classes a factory
        # built with one module and qualname are two runs). Each such run
        # among the passed-over occurrences takes one skip record of its
        # class, looked up by strclass, the name unittest gives the
        # record's holder; a run with no record left is dropped, not
        # notStarted.
        previous = None
        covered = False
        for case, _name in occurrences[self.next_occurrence:upto]:
            if case.__class__ is not previous:
                holder = unittest.util.strclass(case.__class__)
                covered = self.class_skips.get(holder, 0) > 0
                if covered:
                    self.class_skips[holder] -= 1
                previous = case.__class__
            if covered:
                self.not_started += 1
        self.next_occurrence = upto
        self.class_skips.clear()
    def addSkip(self, test, reason):
        # One run of a class can give several records under its setUpClass
        # holder (unittest records a class cleanup's SkipTest, run after a
        # failed setUpClass, under the same name). They arrive back to back
        # while unittest's _previousTestClass still holds the class before
        # the run (it is set to the run's class only after set-up), so a
        # record continuing the previous one back to back (no start and
        # no other skip record in between), with the same holder and that
        # same previous class, is the same run's and is discarded: one
        # run contributes at most one counted record, never a spare for a
        # later run. _previousTestClass is private to unittest (an
        # accepted residual; see the docstring). An absent attribute (a
        # Python that renames it or stops setting it) cannot answer, so
        # it is refused rather than read as None, the value TestResult
        # gives it before the first test.
        holder = test.id()
        if holder.startswith("setUpClass (") and holder.endswith(")"):
            holder = holder[len("setUpClass ("):-1]
            try:
                previous = self._previousTestClass
            except AttributeError:
                print("\\nREFUSED: the unittest result has no "
                      "_previousTestClass attribute (Python %d.%d.%d); "
                      "setUpClass skip records cannot be grouped into runs"
                      % sys.version_info[:3], file=sys.stderr)
                sys.exit(2)
            run = (holder, previous)
            last = self.last_record
            if last is None or last[0] != run[0] or last[1] is not run[1]:
                self.class_skips[holder] = self.class_skips.get(holder, 0) + 1
            self.last_record = run
        else:
            # Any other skip record ends "back to back". In a standard
            # suite this changes no outcome: two runs of one class with
            # the same previous class have an occurrence of that previous
            # class between them, and on a run unittest reports green one
            # with no start and no setUpClass skip record of its own was
            # dropped by a skipping setUpModule; no record accounts for
            # it, so the reconciliation refuses with or without this
            # reset. Kept so the rule is the one documented.
            self.last_record = None
        super().addSkip(test, reason)
    def startTest(self, test):
        # A start ends "back to back": a later run of the same class
        # after the same previous class is a new run (pinned by
        # test_main_green_with_cleanup_skips_around_starts).
        self.last_record = None
        for index in range(self.next_occurrence, len(occurrences)):
            case, name = occurrences[index]
            if case is test:
                self.settle(index)
                self.next_occurrence = index + 1
                if not getattr(test.__class__, "__unittest_skip__", False):
                    started[name] += 1
                break
        super().startTest(test)
class StartRecordingRunner(unittest.TextTestRunner):
    resultclass = StartRecordingResult
    def run(self, test):
        # unittest.main loads one suite per handed module, in argv order;
        # refuse, naming the mismatch, when this load does not pair up
        # with the counts loaded above.
        suites = list(test)
        if len(suites) != len(modules):
            print("REFUSED: unittest.main loaded %d suites for %d handed "
                  "modules; started tests cannot be paired with modules"
                  % (len(suites), len(modules)), file=sys.stderr)
            sys.exit(2)
        for loaded_by, suite in zip(modules, suites):
            if suite.countTestCases() != counts[loaded_by]:
                print("REFUSED: .claude/skills/corpus-management/tests/%s.py: unittest.main loaded %d test "
                      "cases, the driver's own load %d; started tests "
                      "cannot be paired with this module"
                      % (loaded_by.partition(".")[2], suite.countTestCases(),
                         counts[loaded_by]), file=sys.stderr)
                sys.exit(2)
            for case in flatten([suite]):
                occurrences.append((case, loaded_by))
        # Refuse, naming the modules, a case object in more than one
        # handed module's suite: its starts cannot be credited to one
        # module (every occurrence is held alive, so ids are not reused).
        # Keyed by identity, with the module names in a set of their own:
        # a case is never compared with a string (its __eq__ could say
        # equal).
        loaded_in = {}
        for case, loaded_by in occurrences:
            loaded_in.setdefault(id(case), (case, set()))[1].add(loaded_by)
        shared = False
        for case, loaded_by in loaded_in.values():
            names = sorted(loaded_by)
            if len(names) > 1:
                print("REFUSED: test case object %r is in the loaded suites "
                      "of more than one module (%s); its starts cannot be "
                      "credited to one module"
                      % (case, ", ".join(".claude/skills/corpus-management/tests/%s.py" % name.partition(".")[2]
                                         for name in names)), file=sys.stderr)
                shared = True
        if shared:
            sys.exit(2)
        return super().run(test)
program = unittest.main(module=None, argv=["unittest"] + modules,
                        testRunner=StartRecordingRunner, exit=False)
result = program.result
result.settle(len(occurrences))
# On a run unittest itself reports green, a module with no credited start
# is a refusal naming the file: a file on the run list is not a file
# whose tests ran. The message states only what was observed (loaded and
# credited counts), not a cause: a SkipTest in setUpModule or setUpClass
# and a skip-decorated class both end here. A test
# skipped individually (a skip decorator on the method, or self.skipTest)
# is a credited start. A run that already failed keeps unittest's exit 1
# and its own error report (a setUpModule or setUpClass that raised, not
# skipped, also starts no test).
if result.wasSuccessful():
    for name in modules:
        if started[name] < 1:
            print("REFUSED: .claude/skills/corpus-management/tests/%s.py: %d loaded, 0 credited starts (a "
                  "credited start is a test from this module's loaded "
                  "suite that reached startTest outside a skip-decorated "
                  "class)"
                  % (name.partition(".")[2], counts[name]),
                  file=sys.stderr)
            failed = True
if failed:
    sys.exit(2)
# A SkipTest from setUpClass is recorded as a skip on a holder named
# "setUpClass (<module>.<Class>)" and none of the class's tests reaches
# startTest; a class cleanup that then raises SkipTest adds a further
# record under the same holder, and one run contributes at most one
# counted record. StartRecordingResult counts those occurrences (once
# each, however often the class is loaded or set up) so the parent can
# reconcile testsRun against the loaded total. Any other holder counts
# 0, so a mismatch stays a refusal (fail closed). A "setUpModule
# (<module>)" holder is deliberately not counted. When that module is a
# handed one, it usually has no credited start and is refused above;
# when it is a helper outside the run list (whose class a handed module
# loaded) or a handed module whose suite also holds another module's
# started class, the run reaches the parent, whose reconciliation of testsRun plus
# notStarted against the loaded total fails and refuses it.
print("REGRESSION-GATE-RESULT %s testsRun=%d notStarted=%d "
      "wasSuccessful=%s %s"
      % (nonce, result.testsRun, result.not_started, result.wasSuccessful(),
         " ".join("%s=%d" % (name, counts[name])
                  for name in sorted(counts))),
      file=sys.stderr)
sys.exit(0 if result.wasSuccessful() else 1)
"""

# unittest's summary: "Ran 1 test in 0.001s", "Ran 3310 tests in 786.1s"
# (the count grows as tests are added; only N at least 1 is checked here).
_SUMMARY_LINE = re.compile(r"^Ran (\d+) tests? in ", re.MULTILINE)

# The driver's completion sentinel (see _DRIVER). The nonce is 32 hex
# digits from secrets.token_hex(16), delivered to the child over stdin;
# the per-module counts are space-separated "tests.<name>=<count>"
# tokens.
_SENTINEL = re.compile(
    r"^REGRESSION-GATE-RESULT (?P<nonce>[0-9a-f]{32}) "
    r"testsRun=(?P<ran>\d+) notStarted=(?P<notstarted>\d+) "
    r"wasSuccessful=(?P<ok>True|False)"
    r"(?P<counts>( [A-Za-z0-9_.]+=\d+)*)$")


def discover_test_modules(repo_root: Path = SUITE_ROOT) -> list[str]:
    """Every top-level .claude/skills/corpus-management/tests/test_*.py as a dotted module name, sorted."""
    return sorted(
        "tests." + path.stem
        for path in (repo_root / "tests").glob("test_*.py")
    )


def completeness_refusal(modules: list[str],
                         repo_root: Path = SUITE_ROOT) -> str | None:
    """Refusal message when ``modules`` is not the complete on-disk set.

    Re-enumerates .claude/skills/corpus-management/tests/ with os.walk, independently of the discovery
    glob, so a narrowed glob or a filter applied to the run list no
    longer matches the walk. A test_*.py file in a .claude/skills/corpus-management/tests/ subdirectory
    is a refusal: only top-level .claude/skills/corpus-management/tests/test_*.py files are in scope.
    So is anything the walk cannot see through: a subdirectory that
    raises on listing (onerror), a symlinked subdirectory (os.walk
    does not follow links, so one could hide test files), and a
    test_* package directory (its tests would be neither discovered
    nor refused by the per-file check). Returns None when the run
    list is complete.
    """
    tests_dir = repo_root / "tests"
    walk_errors: list[OSError] = []
    on_disk = []
    for dirpath, dirnames, filenames in os.walk(tests_dir,
                                                onerror=walk_errors.append):
        for dirname in dirnames:
            subdir = Path(dirpath) / dirname
            if subdir.is_symlink():
                return ("symlinked subdirectory %s: .claude/skills/corpus-management/tests/ must not "
                        "contain directory symlinks, which could hide "
                        "test files from this walk" % subdir)
            if dirname.startswith("test_"):
                return ("test package directory %s: only top-level "
                        ".claude/skills/corpus-management/tests/test_*.py files are in scope" % subdir)
        for filename in filenames:
            if filename.startswith("test_") and filename.endswith(".py"):
                if Path(dirpath) != tests_dir:
                    return ("nested test file %s: only top-level "
                            ".claude/skills/corpus-management/tests/test_*.py files are in scope"
                            % (Path(dirpath) / filename))
                on_disk.append("tests." + filename[:-3])
    if walk_errors:
        return ("cannot inspect %s: %s" % (
            getattr(walk_errors[0], "filename", tests_dir), walk_errors[0]))
    if not on_disk:
        return "no .claude/skills/corpus-management/tests/test_*.py files found under %s" % tests_dir
    if sorted(modules) != sorted(on_disk):
        return ("run list %s does not match on-disk .claude/skills/corpus-management/tests/test_*.py "
                "files %s" % (sorted(modules), sorted(on_disk)))
    return None


def _sentinel_refusal(last_line: str, nonce: str,
                      modules: list[str]) -> str | None:
    """Refusal message when ``last_line`` is not a believable sentinel."""
    match = _SENTINEL.match(last_line)
    if match is None:
        return ("the child's last stderr line is not the driver's "
                "completion sentinel; completion is established only "
                "from the executed suite's own result")
    if match.group("nonce") != nonce:
        return "the completion sentinel does not carry this run's nonce"
    counts: dict[str, int] = {}
    for token in match.group("counts").split():
        name, _, value = token.partition("=")
        counts[name] = int(value)
    if sorted(counts) != sorted(modules):
        return ("the completion sentinel's module counts %s do not name "
                "exactly the handed modules %s"
                % (sorted(counts), sorted(modules)))
    if any(count < 1 for count in counts.values()):
        return ("the completion sentinel reports a module with zero "
                "test cases")
    ran = int(match.group("ran"))
    not_started = int(match.group("notstarted"))
    if ran < 1 or ran + not_started != sum(counts.values()):
        return ("the completion sentinel's testsRun=%d plus "
                "notStarted=%d (loaded tests of classes whose setUpClass "
                "raised SkipTest; tests a setUpModule SkipTest kept from "
                "starting are not counted) does not equal the "
                "per-module total %d (with at least one test run)"
                % (ran, not_started, sum(counts.values())))
    if match.group("ok") != "True":
        return ("the child exited 0 but its own result reports "
                "wasSuccessful=False")
    return None


def main(repo_root: Path = SUITE_ROOT, popen=subprocess.Popen,
         child_env: dict[str, str] | None = None) -> int:
    modules = discover_test_modules(repo_root)
    refusal = completeness_refusal(modules, repo_root)
    if refusal is not None:
        print("REFUSED: " + refusal, file=sys.stderr)
        return 2
    print("Running test modules:")
    for name in modules:
        print("  " + name)
    # Flush before the child starts, so the module list precedes the
    # child's output even when stdout is a block-buffered pipe.
    sys.stdout.flush()
    nonce = secrets.token_hex(16)
    # Only the extra suite's run passes child_env; the public run's
    # launch is unchanged (it inherits this process's environment).
    env_kwargs = {} if child_env is None else {"env": child_env}
    proc = popen(
        [sys.executable, "-c", _DRIVER, *modules],
        cwd=str(repo_root),
        stdin=subprocess.PIPE,
        stderr=subprocess.PIPE,
        **env_kwargs,
    )
    # The nonce travels over the child's stdin, never on argv or in the
    # environment, so it never appears in /proc/<pid>/cmdline; the
    # driver consumes it before importing any test module. Test code
    # inside the child can still recover it from __main__.nonce and
    # forge the sentinel (the documented accepted residual; see the
    # module docstring). 33 bytes fit the pipe buffer, so this cannot
    # deadlock against the stderr read.
    proc.stdin.write((nonce + "\n").encode("ascii"))
    proc.stdin.close()
    # Stream the child's stderr through as it arrives (a hang or an
    # interrupt must not swallow the progress seen so far), while
    # accumulating it for the checks below.
    lines: list[str] = []
    for raw in proc.stderr:
        line = raw.decode("utf-8", "replace")
        sys.stderr.write(line)
        sys.stderr.flush()
        lines.append(line)
    returncode = proc.wait()

    def refuse(message: str) -> int:
        # The child's progress dots may leave an unterminated line;
        # a refusal always starts on its own line.
        if lines and not lines[-1].endswith("\n"):
            sys.stderr.write("\n")
        print("REFUSED: " + message, file=sys.stderr)
        return 2

    if returncode == 0:
        stderr_text = "".join(lines)
        counts = _SUMMARY_LINE.findall(stderr_text)
        if not counts or int(counts[-1]) < 1:
            return refuse(
                "unittest exited 0 without a 'Ran N tests' line "
                "with N at least 1; not a believable green run")
        last_line = lines[-1].rstrip("\n") if lines else ""
        sentinel_refusal = _sentinel_refusal(last_line, nonce, modules)
        if sentinel_refusal is not None:
            return refuse(sentinel_refusal)
    return returncode


# ----------------------------------------------------------------------
# Shard mode (the docstring's shard-mode section). The pure selection
# functions below are the single source of truth: the parent, the shard
# child driver (which loads this file by path) and the tests all call
# them, so the slicing the pre-push guard's local shards run is the
# slicing the tests exercise.
# ----------------------------------------------------------------------


def compute_units(module: str, cases: list) -> list[tuple[str, int, int]]:
    """Group a module's flattened cases into units.

    Returns ``[(key, first_index, last_index), ...]`` in suite order. A
    unit is a maximal run of consecutive occurrences of one class
    object; a case that is not a ``unittest.TestCase`` instance is its
    own unit. Ordinals count units per qualname within the module, from
    0, so every returned key is unique within the module. This mirrors
    ``compute_units`` in .claude/skills/corpus-management/tools/measure-regression-timings.py (whose
    keys the weights file holds); a regression test keeps the two in
    agreement.
    """
    units: list[list] = []
    ordinals: dict[str, int] = {}
    previous = None
    for index, case in enumerate(cases):
        grouped = isinstance(case, unittest.TestCase)
        if grouped and units and type(case) is previous:
            units[-1][2] = index
        else:
            qualname = type(case).__qualname__
            ordinal = ordinals.get(qualname, 0)
            ordinals[qualname] = ordinal + 1
            units.append(["%s:%s#%d" % (module, qualname, ordinal), index, index])
        previous = type(case) if grouped else None
    return [tuple(unit) for unit in units]


def load_shard_weights(path) -> dict[str, float]:
    """The measured unit weights, or a ValueError naming what is wrong.

    Shard mode fails closed on balance data it cannot read: a missing,
    unreadable or malformed weights file is a refusal (exit 2 in the
    caller), never a silent fallback, so every shard of one commit
    computes its selection from one agreed input.
    """
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(
            "cannot read the shard weights file %s: %s" % (path, exc)) from None
    try:
        payload = json.loads(text)
    except ValueError as exc:
        raise ValueError(
            "the shard weights file %s is not valid JSON: %s" % (path, exc)) from None
    if (not isinstance(payload, dict)
            or payload.get("schema") != WEIGHTS_SCHEMA_VERSION
            or not isinstance(payload.get("units"), dict)):
        raise ValueError(
            "the shard weights file %s does not hold schema %d with a units "
            "object" % (path, WEIGHTS_SCHEMA_VERSION))
    weights: dict[str, float] = {}
    for key, value in payload["units"].items():
        if (not isinstance(key, str) or isinstance(value, bool)
                or not isinstance(value, (int, float)) or value < 0):
            raise ValueError(
                "the shard weights file %s holds a unit entry that is not a "
                "string key with a nonnegative number: %r" % (path, key))
        weights[key] = float(value)
    return weights


def effective_weight(weights: dict[str, float], key: str) -> float:
    """A unit's balance weight: measured, else the default, floored."""
    return max(float(weights.get(key, DEFAULT_UNIT_WEIGHT)), MINIMUM_UNIT_WEIGHT)


def shard_selection(unit_keys: list[str], weights: dict[str, float],
                    count: int) -> dict[int, list[str]]:
    """Deterministically partition ``unit_keys`` into ``count`` shards.

    Greedy balance: units in descending effective weight (ties by key),
    each to the least-loaded shard so far (ties to the lowest shard
    number). The result maps each shard number (1-based) to its units
    in ``unit_keys`` order. Deterministic for one input; weights only
    move a unit between shards, never in or out of the run.
    """
    if count < 1:
        raise ValueError("shard count must be at least 1, not %d" % count)
    if len(set(unit_keys)) != len(unit_keys):
        raise ValueError("the unit list holds a duplicate key")
    loads = [0.0] * count
    assigned: dict[str, int] = {}
    for key in sorted(unit_keys, key=lambda k: (-effective_weight(weights, k), k)):
        shard = min(range(count), key=lambda i: (loads[i], i))
        assigned[key] = shard + 1
        loads[shard] += effective_weight(weights, key)
    selection: dict[int, list[str]] = {n: [] for n in range(1, count + 1)}
    for key in unit_keys:
        selection[assigned[key]].append(key)
    return selection


def partition_refusal(selection: dict[int, list[str]], unit_keys: list[str],
                      count: int) -> str | None:
    """Refusal message unless ``selection`` is an exact partition.

    Fail closed: shard numbers must be exactly 1..count, every shard
    must select at least one unit, every unit of ``unit_keys`` must be
    selected exactly once, and nothing outside ``unit_keys`` may be
    selected. Returns None when the partition is exact.
    """
    if sorted(selection) != list(range(1, count + 1)):
        return ("the selection names shards %s, not exactly 1..%d"
                % (sorted(selection), count))
    if len(set(unit_keys)) != len(unit_keys):
        return "the unit list holds a duplicate key"
    expected = set(unit_keys)
    seen: dict[str, int] = {}
    for number in range(1, count + 1):
        keys = selection[number]
        if not keys:
            return "shard %d/%d selects zero units" % (number, count)
        for key in keys:
            if key in seen:
                return ("unit %s is selected by shard %d and shard %d; every "
                        "unit must run exactly once" % (key, seen[key], number))
            seen[key] = number
            if key not in expected:
                return ("shard %d selects unit %s, which the loaded suites do "
                        "not hold" % (number, key))
    missing = sorted(expected - set(seen))
    if missing:
        return ("no shard selects unit(s) %s; every unit must run exactly once"
                % ", ".join(missing))
    return None


def unit_set_digest(unit_keys) -> str:
    """The sha256 of a unit list as a SET: the sorted keys, one per line.

    Each shard publishes the digest of the TOTAL unit list its own suite
    load found and of its SELECTED units; the reconcile step requires
    every shard's total digest to agree, so a discovery difference between
    runners fails rather than splitting two different suites.
    """
    text = "".join(key + "\n" for key in sorted(unit_keys))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def results_record_refusal(path: str) -> str | None:
    """Refusal message unless a results record can be requested.

    FILE must be nonempty and the per-shard record token must be set,
    nonempty, in ``RESULTS_RECORD_TOKEN_ENV``. The parent checks this
    before any test runs; the driver checks the token again before it
    imports any test module. The token itself is never printed.
    """
    if not path:
        return "--results-record needs a nonempty FILE"
    if not os.environ.get(RESULTS_RECORD_TOKEN_ENV):
        return ("--results-record needs the per-shard record token in the "
                "%s environment variable, which is unset or empty"
                % RESULTS_RECORD_TOKEN_ENV)
    return None


_SYMLINK_FOLLOW_LIMIT = 40


def _walk_as_open(name: str) -> None:
    """Walk ``name`` as the driver's create and the parent's append
    would, up to its final name; an OSError when that walk fails before
    the final name or the kernel refuses ``name`` as spelled.

    os.path.realpath with os.path.ALLOW_MISSING lets a later ``..``
    cancel a missing component (``missing/../x`` resolves to ``x``),
    while open fails at the missing component. So the parent directory
    of ``name`` as spelled is looked up with os.stat, which the kernel
    resolves as open would (symbolic links followed, each ``..``
    applied to the directory reached before it), and the final name is
    looked up with os.lstat. When the final name is a symbolic link, its
    target (relative to the parent directory as spelled) is walked the
    same way. The target reached through the _SYMLINK_FOLLOW_LIMIT-th
    final link is still inspected, and a further link there is ELOOP.

    Each of those lookups is a separate system call with its own
    symbolic-link budget, while the writers' one open counts every link
    it follows, in its directories and in its final name, against the
    kernel's one limit (40 on Linux). So ``name`` as spelled is then
    looked up once more with os.stat, and the kernel's own limit
    decides: an ELOOP there propagates. Only a FileNotFoundError from a
    final name's os.lstat, after its parent directory was found, ends
    the walk as the expected absence, and only after that is a
    FileNotFoundError from the os.stat of ``name`` as spelled the same
    absence; any other OSError, from the walk or from that os.stat,
    propagates. Nothing is created, opened for writing or removed.
    """
    spelled = name
    absent = False
    for followed in range(_SYMLINK_FOLLOW_LIMIT + 1):
        parent = os.path.dirname(name) or os.curdir
        os.stat(parent)
        try:
            info = os.lstat(name)
        except FileNotFoundError:
            absent = True
            break
        if not stat.S_ISLNK(info.st_mode):
            break
        if followed == _SYMLINK_FOLLOW_LIMIT:
            raise OSError(errno.ELOOP, "too many levels of symbolic links",
                          name)
        name = os.path.join(parent, os.readlink(name))
    try:
        os.stat(spelled)
    except FileNotFoundError:
        if not absent:
            raise


def _entry_lookup(name: str) -> tuple:
    """The lookups the same-file check needs for ``name``: its resolved
    parent directory's device and inode, its resolved final name, and
    the device and inode of the file it names (None when that final
    name is absent).

    ``name`` is first walked as the writers would walk it
    (_walk_as_open), so a missing component before its final name, in
    the name or in a symbolic link's target, raises there, even when a
    later ``..`` would cancel it, and so does a name whose one lookup
    would follow more symbolic links than the kernel allows (ELOOP).
    ``name`` is then resolved by
    os.path.realpath with os.path.ALLOW_MISSING (symlinks, a dangling
    final one included, and ``..`` components), and the file is looked
    up with os.stat, which follows symbolic links as the driver's create
    and the parent's append would. Only a FileNotFoundError from that
    last os.stat, after the parent directory was found, is read as the
    expected absence of the final name; any other OSError, from the
    walk, from the resolution, from the parent directory's lookup (a
    missing directory included) or from the final lookup, propagates.
    Nothing is created, opened for writing or removed.
    """
    _walk_as_open(name)
    real = os.path.realpath(name, strict=os.path.ALLOW_MISSING)
    parent, leaf = os.path.split(real)
    parent_info = os.stat(parent)
    try:
        info = os.stat(real)
    except FileNotFoundError:
        identity = None
    else:
        identity = (info.st_dev, info.st_ino)
    return (parent_info.st_dev, parent_info.st_ino), leaf, identity


def _same_file_entry(first: str, second: str) -> bool:
    """True when the same-file check refuses the two paths as one file.

    Both paths are looked up first (_entry_lookup). The check refuses
    when (1) both names exist and are the same file (device and inode,
    following symbolic links as the writers would, a hard link
    included), or (2) the resolved parent directories are the same
    directory (device and inode) and the final names are equal under
    str.casefold, or (3) a lookup it needs raises an error other than
    the expected absence of a final name: that OSError propagates to
    the caller's refusal and is never read as distinct names. The check
    creates, opens for writing or removes no file at either path.

    Residual: rule (2) refuses names that a case-sensitive filesystem
    would keep distinct: names that differ only in case, and names that
    str.casefold equates beyond case (full case folding, so strasse.json
    and straße.json, for example); that over-refusal is deliberate and
    fail-safe. Other filesystem-level equivalences of
    absent names (Unicode normalization, for example) are not detected,
    and the result holds only at the moment of the check, so a pathname
    change between it and the driver's create or the parent's append is
    not seen.
    """
    first_parent, first_leaf, first_file = _entry_lookup(first)
    second_parent, second_leaf, second_file = _entry_lookup(second)
    if first_file is not None and first_file == second_file:
        return True
    return (first_parent == second_parent
            and first_leaf.casefold() == second_leaf.casefold())


def results_record_output_refusal(path: str) -> str | None:
    """Refusal message when FILE is the ``GITHUB_OUTPUT`` file.

    ``path`` is FILE made absolute. The parent appends the shard's
    outputs to ``GITHUB_OUTPUT`` after the driver writes the record,
    so one file serving as both would no longer hold the single JSON
    object. _same_file_entry decides, and states its rules and residual;
    a lookup error it raises is a refusal too, never read as distinct
    names. No-op (None) when ``GITHUB_OUTPUT`` is unset or empty.
    """
    target = os.environ.get("GITHUB_OUTPUT")
    if not target:
        return None
    try:
        same = _same_file_entry(path, target)
    except OSError as exc:
        return ("cannot establish whether --results-record FILE %s and "
                "GITHUB_OUTPUT (%s) name the same file: %s"
                % (path, target, exc))
    if same:
        return ("--results-record FILE %s and GITHUB_OUTPUT (%s) name "
                "the same file; the shard's outputs would be appended "
                "to its record" % (path, target))
    return None


def write_results_record(path, record: dict) -> str | None:
    """Write ``record`` as JSON to ``path`` once; a refusal message when
    it cannot.

    ``path`` is opened with O_CREAT|O_EXCL|O_NOFOLLOW, so an existing
    entry there (a symlink included, dangling or not) is never followed,
    truncated or overwritten. A record that cannot be created or fully
    written is a refusal (exit 2 in the driver); a partial file left by a
    failed write is not a valid record, and the refusal says so.
    """
    data = (json.dumps(record, ensure_ascii=True) + "\n").encode("ascii")
    flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
             | getattr(os, "O_CLOEXEC", 0))
    try:
        fd = os.open(path, flags, 0o644)
    except OSError as exc:
        return "cannot create the results record %s: %s" % (path, exc)
    message = None
    try:
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            if written < 1:
                raise OSError("the write made no progress")
            view = view[written:]
    except OSError as exc:
        message = ("cannot write the results record %s (the partial file "
                   "is not a valid record): %s" % (path, exc))
    try:
        os.close(fd)
    except OSError as exc:
        if message is None:
            message = "cannot close the results record %s: %s" % (path, exc)
    return message


def parse_shard_count(text: str) -> int:
    """The shard count K from its decimal spelling, or a ValueError."""
    if not (text.isascii() and text.isdigit()) or int(text) < 1:
        raise ValueError("shard count must be a positive integer, not %r" % text)
    return int(text)


def parse_shard_spec(text: str) -> tuple[int, int]:
    """(index, count) from an ``I/K`` shard spec, or a ValueError."""
    index_text, sep, count_text = text.partition("/")
    if not sep or not (index_text.isascii() and index_text.isdigit()):
        raise ValueError("a shard is named I/K with integers I and K, not %r" % text)
    count = parse_shard_count(count_text)
    index = int(index_text)
    if not 1 <= index <= count:
        raise ValueError("shard index %d is outside 1..%d" % (index, count))
    return index, count


# Shard child driver. It repeats the plain driver's refusal posture (see
# _DRIVER: nonce over stdin, argv-vs-disk module check, import and
# zero-case refusals, the shared-case refusal), loads THIS file by the
# path handed on argv to compute the selection with the same functions
# the parent and the tests use, refuses unless that selection exactly
# partitions the units its own suite load found, and then either reports
# the selection (verify mode) or runs its own shard's occurrences with
# per-unit accounting: every selected occurrence must reach startTest or
# be accounted by a setUpClass SkipTest record (grouped into runs by the
# same rules as the plain driver), and the shard must earn at least one
# credited start (a start outside a skip-decorated class). The sentinel
# additionally carries the shard's credited total and one credited-start
# count per handed module (zero allowed), credited to the module whose
# loaded suite holds the started occurrence, as in the plain driver, and
# the digests of the total and selected unit lists; the parent reconciles
# those counts and, when GITHUB_OUTPUT is set, publishes them as the
# ``credited`` output for the cross-shard per-module check, beside the
# digests. With ``--results-record F`` on its argv the driver also records
# one outcome per selected occurrence and, once its own accounting holds,
# writes the results record to F (write_results_record) before the
# sentinel; it reads the record token from RESULTS_RECORD_TOKEN_ENV before
# importing any test module.
_SHARD_DRIVER = """\
import importlib
import importlib.util
import os
import sys
import unittest

nonce = sys.stdin.readline().strip()
devnull = os.open(os.devnull, os.O_RDONLY)
os.dup2(devnull, 0)
os.close(devnull)
argv = sys.argv[1:]
if argv.count("--shard-spec") != 1:
    print("REFUSED: the shard driver needs exactly one --shard-spec",
          file=sys.stderr)
    sys.exit(2)
split = argv.index("--shard-spec")
modules = argv[:split]
tail = argv[split + 1:]
record_path = None
if len(tail) == 7 and tail[5] == "--results-record":
    record_path = tail[6]
    tail = tail[:5]
if len(tail) != 5 or tail[1] != "--tool" or tail[3] != "--weights":
    print("REFUSED: the shard driver's argv tail is not "
          "--shard-spec S --tool T --weights W", file=sys.stderr)
    sys.exit(2)
spec_text, tool_path, weights_path = tail[0], tail[2], tail[4]
on_disk = sorted(
    "tests." + entry.name[:-3]
    for entry in os.scandir("tests")
    if entry.is_file(follow_symlinks=False)
    and entry.name.startswith("test_") and entry.name.endswith(".py"))
if sorted(modules) != on_disk:
    print("REFUSED: shard driver argv modules %s do not match on-disk "
          ".claude/skills/corpus-management/tests/test_*.py files %s" % (sorted(modules), on_disk),
          file=sys.stderr)
    sys.exit(2)
tool_spec = importlib.util.spec_from_file_location("regression_shard_tool",
                                                   tool_path)
tool = importlib.util.module_from_spec(tool_spec)
tool_spec.loader.exec_module(tool)
verify_only = spec_text.startswith("verify/")
try:
    if verify_only:
        shard_index = 0
        shard_count = tool.parse_shard_count(spec_text[len("verify/"):])
    else:
        shard_index, shard_count = tool.parse_shard_spec(spec_text)
    weights = tool.load_shard_weights(weights_path)
except ValueError as exc:
    print("REFUSED: %s" % exc, file=sys.stderr)
    sys.exit(2)
# A results record needs the per-shard token. It is read here, before any
# test module is imported, and removed from os.environ so the subprocesses
# a test starts do not inherit it (test code in this process can still
# read record_token: the documented in-process residual).
record_token = None
if record_path is not None:
    record_token = os.environ.pop(tool.RESULTS_RECORD_TOKEN_ENV, "")
    if verify_only or not record_token or not os.path.isabs(record_path):
        print("REFUSED: a results record needs a shard run, an absolute "
              "record path and a nonempty %s" % tool.RESULTS_RECORD_TOKEN_ENV,
              file=sys.stderr)
        sys.exit(2)
failed = False
for name in modules:
    try:
        importlib.import_module(name)
    except BaseException as exc:
        print("REFUSED: cannot import .claude/skills/corpus-management/tests/%s.py: %r"
              % (name.partition(".")[2], exc), file=sys.stderr)
        failed = True
if failed:
    sys.exit(2)
def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.suite.BaseTestSuite):
            yield from flatten(item)
        else:
            yield item

loader = unittest.defaultTestLoader
occurrences = []
unit_of_occurrence = []
unit_keys = []
unit_sizes = {}
for name in modules:
    suite = loader.loadTestsFromName(name)
    cases = list(flatten([suite]))
    if len(cases) < 1:
        print("REFUSED: .claude/skills/corpus-management/tests/%s.py contributes zero test cases"
              % name.partition(".")[2], file=sys.stderr)
        failed = True
        continue
    for key, first, last in tool.compute_units(name, cases):
        if key in unit_sizes:
            print("REFUSED: unit key %s computed twice" % key, file=sys.stderr)
            failed = True
        unit_keys.append(key)
        unit_sizes[key] = last - first + 1
        for position in range(first, last + 1):
            occurrences.append((cases[position], name))
            unit_of_occurrence.append(key)
if failed:
    sys.exit(2)
loaded_in = {}
for case, loaded_by in occurrences:
    loaded_in.setdefault(id(case), (case, set()))[1].add(loaded_by)
for case, loaded_by in loaded_in.values():
    names = sorted(loaded_by)
    if len(names) > 1:
        print("REFUSED: test case object %r is in the loaded suites of more "
              "than one module (%s); its starts cannot be credited to one "
              "module" % (case, ", ".join(".claude/skills/corpus-management/tests/%s.py" % n.partition(".")[2]
                                          for n in names)), file=sys.stderr)
        failed = True
if failed:
    sys.exit(2)
selection = tool.shard_selection(unit_keys, weights, shard_count)
refusal = tool.partition_refusal(selection, unit_keys, shard_count)
if refusal is not None:
    print("REFUSED: %s" % refusal, file=sys.stderr)
    sys.exit(2)
if verify_only:
    for number in range(1, shard_count + 1):
        keys = selection[number]
        print("shard %d/%d: %d units, %d occurrences, estimated %.1f s"
              % (number, shard_count, len(keys),
                 sum(unit_sizes[key] for key in keys),
                 sum(tool.effective_weight(weights, key) for key in keys)),
              file=sys.stderr)
    print("REGRESSION-SHARD-SELECTION %s shards=%d units=%d occurrences=%d"
          % (nonce, shard_count, len(unit_keys), len(occurrences)),
          file=sys.stderr)
    sys.exit(0)
selected = set(selection[shard_index])
shard_occurrences = []
for position, (case, name) in enumerate(occurrences):
    key = unit_of_occurrence[position]
    if key in selected:
        shard_occurrences.append((case, key, name))
started_any = dict.fromkeys(selected, 0)
not_started_by_unit = dict.fromkeys(selected, 0)
credited = 0
# Per-module credited starts, over EVERY handed module (zero stays zero for
# a module none of this shard's units came from), so the sentinel reports a
# complete per-module row the reconcile step can sum across shards.
credited_by_module = dict.fromkeys(modules, 0)
# Outcomes for the results record, by position in shard_occurrences:
# (outcome, reason) for an occurrence that started, and the setUpClass
# skip reason for one that settle() counts as not started. An outcome is
# noted only for the occurrence that last matched a start, by identity,
# so a class-level or module-level error holder is never one. A skip
# raised inside self.subTest(...) arrives on the subtest object
# (unittest's private _SubTest) and is noted for its parent case, so it
# is attached to the parent occurrence. error outranks failed, and both
# outrank the other outcomes; among those, the first one noted holds (a
# test whose subtests skip, with no failure or error, is skipped with
# the first skip's reason).
outcomes = {}
not_started_reasons = {}
OUTCOME_SEVERITY = {"failed": 1, "error": 2}
def note_outcome(result, test, outcome, reason=""):
    position = result.current
    if position is None or shard_occurrences[position][0] is not test:
        return
    held = outcomes.get(position)
    if (held is None or OUTCOME_SEVERITY.get(outcome, 0)
            > OUTCOME_SEVERITY.get(held[0], 0)):
        outcomes[position] = (outcome, str(reason))
class ShardResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.next_occurrence = 0
        self.class_skips = {}
        self.class_skip_reasons = {}
        self.last_record = None
        self.not_started = 0
        self.current = None
    def settle(self, upto):
        previous = None
        covered = False
        for position in range(self.next_occurrence, upto):
            case, key, _name = shard_occurrences[position]
            if case.__class__ is not previous:
                holder = unittest.util.strclass(case.__class__)
                covered = self.class_skips.get(holder, 0) > 0
                if covered:
                    self.class_skips[holder] -= 1
                    reason = self.class_skip_reasons[holder].pop(0)
                previous = case.__class__
            if covered:
                self.not_started += 1
                not_started_by_unit[key] += 1
                not_started_reasons[position] = reason
        self.next_occurrence = upto
        self.class_skips.clear()
        self.class_skip_reasons.clear()
    def addSkip(self, test, reason):
        holder = test.id()
        if holder.startswith("setUpClass (") and holder.endswith(")"):
            holder = holder[len("setUpClass ("):-1]
            try:
                previous = self._previousTestClass
            except AttributeError:
                print("\\nREFUSED: the unittest result has no "
                      "_previousTestClass attribute (Python %d.%d.%d); "
                      "setUpClass skip records cannot be grouped into runs"
                      % sys.version_info[:3], file=sys.stderr)
                sys.exit(2)
            run = (holder, previous)
            last = self.last_record
            if last is None or last[0] != run[0] or last[1] is not run[1]:
                self.class_skips[holder] = self.class_skips.get(holder, 0) + 1
                self.class_skip_reasons.setdefault(holder, []).append(reason)
            self.last_record = run
        else:
            self.last_record = None
            if isinstance(test, unittest.case._SubTest):
                note_outcome(self, test.test_case, "skipped", reason)
            else:
                note_outcome(self, test, "skipped", reason)
        super().addSkip(test, reason)
    def startTest(self, test):
        global credited
        self.last_record = None
        self.current = None
        for position in range(self.next_occurrence, len(shard_occurrences)):
            case, key, name = shard_occurrences[position]
            if case is test:
                self.settle(position)
                self.next_occurrence = position + 1
                started_any[key] += 1
                self.current = position
                if not getattr(test.__class__, "__unittest_skip__", False):
                    credited += 1
                    credited_by_module[name] += 1
                break
        super().startTest(test)
    def addSuccess(self, test):
        note_outcome(self, test, "passed")
        super().addSuccess(test)
    def addFailure(self, test, err):
        note_outcome(self, test, "failed")
        super().addFailure(test, err)
    def addError(self, test, err):
        note_outcome(self, test, "error")
        super().addError(test, err)
    def addExpectedFailure(self, test, err):
        note_outcome(self, test, "expected_failure")
        super().addExpectedFailure(test, err)
    def addUnexpectedSuccess(self, test):
        note_outcome(self, test, "unexpected_success")
        super().addUnexpectedSuccess(test)
    def addSubTest(self, test, subtest, err):
        if err is not None:
            if issubclass(err[0], getattr(test, "failureException",
                                          AssertionError)):
                note_outcome(self, test, "failed")
            else:
                note_outcome(self, test, "error")
        super().addSubTest(test, subtest, err)
suite = unittest.TestSuite(case for case, _key, _name in shard_occurrences)
runner = unittest.TextTestRunner(resultclass=ShardResult)
result = runner.run(suite)
result.settle(len(shard_occurrences))
if result.wasSuccessful():
    for key in selection[shard_index]:
        expected = unit_sizes[key]
        if started_any[key] + not_started_by_unit[key] != expected:
            print("REFUSED: unit %s: %d occurrences loaded, %d reached "
                  "startTest and %d are accounted by setUpClass skips; a "
                  "selected test did not run" % (key, expected,
                  started_any[key], not_started_by_unit[key]),
                  file=sys.stderr)
            failed = True
    if not failed and credited < 1:
        print("REFUSED: shard %d/%d ran zero credited tests (no start outside "
              "a skip-decorated class)" % (shard_index, shard_count),
              file=sys.stderr)
        failed = True
if failed:
    sys.exit(2)
if record_path is not None:
    cases_by_unit = {key: [] for key in selection[shard_index]}
    try:
        for position, (case, key, _name) in enumerate(shard_occurrences):
            if position in outcomes:
                outcome, reason = outcomes[position]
            elif position in not_started_reasons:
                outcome = "not_started"
                reason = str(not_started_reasons[position])
            else:
                # No outcome and no setUpClass skip: it never started
                # because a class or module set-up raised (the run is then
                # not green; on a green run the per-unit accounting above
                # refuses this), or it started and reported nothing. It is
                # recorded as error, never as passed.
                outcome, reason = "error", ""
            cases_by_unit[key].append({"index": len(cases_by_unit[key]),
                                       "id": str(case.id()),
                                       "outcome": outcome, "reason": reason})
    except Exception as exc:
        print("REFUSED: cannot build the results record: %r" % (exc,),
              file=sys.stderr)
        sys.exit(2)
    message = tool.write_results_record(record_path, {
        "schema": tool.RESULTS_RECORD_SCHEMA_VERSION,
        "token": record_token,
        "shard": "%d/%d" % (shard_index, shard_count),
        "units_total": sorted(unit_keys),
        "units": [{"key": key, "size": unit_sizes[key],
                   "cases": cases_by_unit[key]}
                  for key in selection[shard_index]]})
    if message is not None:
        print("REFUSED: %s" % message, file=sys.stderr)
        sys.exit(2)
print("REGRESSION-SHARD-RESULT %s shard=%d/%d testsRun=%d notStarted=%d "
      "wasSuccessful=%s selected=%d units=%d unitset=%s selection=%s "
      "credited=%d %s"
      % (nonce, shard_index, shard_count, result.testsRun, result.not_started,
         result.wasSuccessful(), len(shard_occurrences), len(selected),
         tool.unit_set_digest(unit_keys),
         tool.unit_set_digest(selection[shard_index]), credited,
         " ".join("%s=%d" % (name, credited_by_module[name])
                  for name in sorted(credited_by_module))),
      file=sys.stderr)
sys.exit(0 if result.wasSuccessful() else 1)
"""

# The shard run's completion sentinel and verify mode's selection sentinel.
# The credited tail mirrors the plain sentinel's per-module counts: credited
# starts for EVERY handed module (zero allowed), summed by the reconcile
# step across shards.
_SHARD_SENTINEL = re.compile(
    r"^REGRESSION-SHARD-RESULT (?P<nonce>[0-9a-f]{32}) "
    r"shard=(?P<index>\d+)/(?P<count>\d+) testsRun=(?P<ran>\d+) "
    r"notStarted=(?P<notstarted>\d+) wasSuccessful=(?P<ok>True|False) "
    r"selected=(?P<selected>\d+) units=(?P<units>\d+) "
    r"unitset=(?P<unitset>[0-9a-f]{64}) selection=(?P<selection>[0-9a-f]{64}) "
    r"credited=(?P<credited>\d+)(?P<counts>( [A-Za-z0-9_.]+=\d+)*)$")

# The GITHUB_OUTPUT heredoc delimiter for the per-module credited counts. The
# counts' lines are "tests.<name>: <int>" (module names match the sentinel's
# [A-Za-z0-9_.]+ tokens), so no counts line can equal the delimiter. The two
# digest outputs are single-line: the sha256 of the shard's total unit set
# and of its selected units (unit_set_digest).
_CREDITED_OUTPUT_NAME = "credited"
_CREDITED_OUTPUT_DELIMITER = "GRC-CREDITED-COUNTS"
_UNIT_SET_OUTPUT_NAME = "units_sha256"
_SELECTED_OUTPUT_NAME = "selected_sha256"
_SELECTION_SENTINEL = re.compile(
    r"^REGRESSION-SHARD-SELECTION (?P<nonce>[0-9a-f]{32}) "
    r"shards=(?P<count>\d+) units=(?P<units>\d+) occurrences=(?P<occ>\d+)$")


def _refuse(lines: list[str], message: str) -> int:
    """Print a refusal on its own line, as main()'s refuse does."""
    if lines and not lines[-1].endswith("\n"):
        sys.stderr.write("\n")
    print("REFUSED: " + message, file=sys.stderr)
    return 2


def _run_shard_driver(spec_text: str, repo_root: Path, popen,
                      extra_args: tuple[str, ...] = ()):
    """Spawn the shard driver; (returncode, stderr lines, nonce).

    Mirrors main(): discovery and the completeness self-check run here
    in the parent, the nonce travels over the child's stdin, and the
    child's stderr streams through while being accumulated. On a parent
    refusal the lines are None and the returncode is 2. ``extra_args``
    (``--results-record F`` or nothing) is appended to the driver's argv.
    """
    modules = discover_test_modules(repo_root)
    refusal = completeness_refusal(modules, repo_root)
    if refusal is not None:
        print("REFUSED: " + refusal, file=sys.stderr)
        return 2, None, "", []
    print("Running test modules:")
    for name in modules:
        print("  " + name)
    sys.stdout.flush()
    nonce = secrets.token_hex(16)
    proc = popen(
        [sys.executable, "-c", _SHARD_DRIVER, *modules,
         "--shard-spec", spec_text,
         "--tool", str(Path(__file__).resolve()),
         "--weights", str(Path(repo_root) / WEIGHTS_SUITE_RELATIVE),
         *extra_args],
        cwd=str(repo_root),
        stdin=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    proc.stdin.write((nonce + "\n").encode("ascii"))
    proc.stdin.close()
    lines: list[str] = []
    for raw in proc.stderr:
        line = raw.decode("utf-8", "replace")
        sys.stderr.write(line)
        sys.stderr.flush()
        lines.append(line)
    returncode = proc.wait()
    proc.stderr.close()
    return returncode, lines, nonce, modules


def _shard_sentinel_counts(last_line: str) -> dict[str, int]:
    """The per-module credited counts of a MATCHING shard sentinel."""
    match = _SHARD_SENTINEL.match(last_line)
    counts: dict[str, int] = {}
    for token in match.group("counts").split():
        name, _, value = token.partition("=")
        counts[name] = int(value)
    return counts


def _shard_sentinel_refusal(last_line: str, nonce: str, index: int,
                            count: int, modules: list[str]) -> str | None:
    """Refusal message when ``last_line`` is not a believable shard sentinel."""
    match = _SHARD_SENTINEL.match(last_line)
    if match is None:
        return ("the child's last stderr line is not the shard driver's "
                "completion sentinel; completion is established only from "
                "the executed suite's own result")
    if match.group("nonce") != nonce:
        return "the shard sentinel does not carry this run's nonce"
    if (int(match.group("index")), int(match.group("count"))) != (index, count):
        return ("the shard sentinel reports shard %s/%s, not the requested "
                "%d/%d" % (match.group("index"), match.group("count"),
                           index, count))
    ran = int(match.group("ran"))
    not_started = int(match.group("notstarted"))
    selected = int(match.group("selected"))
    units = int(match.group("units"))
    if units < 1 or selected < units:
        return ("the shard sentinel reports %d selected occurrences over %d "
                "units; a shard runs at least one unit with at least one "
                "occurrence each" % (selected, units))
    if ran < 1 or ran + not_started != selected:
        return ("the shard sentinel's testsRun=%d plus notStarted=%d does "
                "not equal the %d selected occurrences (with at least one "
                "test run)" % (ran, not_started, selected))
    credited = int(match.group("credited"))
    counts = _shard_sentinel_counts(last_line)
    if sorted(counts) != sorted(modules):
        return ("the shard sentinel's per-module credited counts %s do not "
                "name exactly the handed modules %s"
                % (sorted(counts), sorted(modules)))
    if credited < 1 or sum(counts.values()) != credited or credited > ran:
        return ("the shard sentinel's per-module credited counts sum to %d, "
                "which does not reconcile with credited=%d and testsRun=%d "
                "(at least one credited start, summing exactly, never more "
                "than the started tests)"
                % (sum(counts.values()), credited, ran))
    if match.group("ok") != "True":
        return ("the child exited 0 but its own result reports "
                "wasSuccessful=False")
    return None


def _shard_sentinel_digests(last_line: str) -> tuple[str, str]:
    """(total unit-set digest, selected-unit digest) of a MATCHING shard
    sentinel."""
    match = _SHARD_SENTINEL.match(last_line)
    return match.group("unitset"), match.group("selection")


def _write_credited_output(counts: dict[str, int],
                           digests: tuple[str, str]) -> str | None:
    """Append the shard's outputs to the GITHUB_OUTPUT file: the
    per-module credited counts and the two unit-list digests.

    No-op (None) when GITHUB_OUTPUT is unset or empty. Returns a refusal
    message when the file cannot be written: in the pre-push guard's
    local shards the outputs ARE the shard's contribution to the
    per-module reconciliation and unit-set agreement, so losing them
    silently would hollow those checks out. ``credited`` is block-style
    ``module: count`` lines, every handed module present (zero allowed),
    sorted by module name; ``units_sha256`` and ``selected_sha256`` are
    the 64-hex digests.
    """
    target = os.environ.get("GITHUB_OUTPUT")
    if not target:
        return None
    lines = "".join("%s: %d\n" % (name, counts[name])
                    for name in sorted(counts))
    payload = ("%s=%s\n%s=%s\n%s<<%s\n%s%s\n"
               % (_UNIT_SET_OUTPUT_NAME, digests[0],
                  _SELECTED_OUTPUT_NAME, digests[1],
                  _CREDITED_OUTPUT_NAME, _CREDITED_OUTPUT_DELIMITER,
                  lines, _CREDITED_OUTPUT_DELIMITER))
    try:
        with open(target, "a", encoding="utf-8") as fh:
            fh.write(payload)
    except OSError as exc:
        return ("cannot append the per-module credited counts to "
                "GITHUB_OUTPUT (%s): %s" % (target, exc))
    return None


def shard_main(index: int, count: int, repo_root: Path = SUITE_ROOT,
               popen=subprocess.Popen,
               results_record: str | None = None) -> int:
    """Run shard ``index`` of ``count``; forwarded unittest exit code.

    With ``results_record`` (the FILE of ``--results-record``), the request
    is checked first (results_record_refusal: exit 2 before any test runs),
    then FILE is refused when it is the ``GITHUB_OUTPUT`` file
    (results_record_output_refusal: exit 2 before the shard starts),
    and the driver writes the record to FILE made absolute here by joining
    it to the working directory, so neither a symlink nor a ``..``
    component is resolved.
    """
    extra_args: tuple[str, ...] = ()
    if results_record is not None:
        refusal = results_record_refusal(results_record)
        record_path = os.path.join(os.getcwd(), results_record)
        if refusal is None:
            refusal = results_record_output_refusal(record_path)
        if refusal is not None:
            print("REFUSED: " + refusal, file=sys.stderr)
            return 2
        extra_args = ("--results-record", record_path)
    returncode, lines, nonce, modules = _run_shard_driver(
        "%d/%d" % (index, count), repo_root, popen, extra_args)
    if lines is None:
        return returncode
    if returncode == 0:
        stderr_text = "".join(lines)
        counts = _SUMMARY_LINE.findall(stderr_text)
        if not counts or int(counts[-1]) < 1:
            return _refuse(lines, "unittest exited 0 without a 'Ran N tests' "
                                  "line with N at least 1; not a believable "
                                  "green shard run")
        last_line = lines[-1].rstrip("\n") if lines else ""
        message = _shard_sentinel_refusal(last_line, nonce, index, count,
                                          modules)
        if message is not None:
            return _refuse(lines, message)
        message = _write_credited_output(_shard_sentinel_counts(last_line),
                                         _shard_sentinel_digests(last_line))
        if message is not None:
            return _refuse(lines, message)
    return returncode


def verify_shards_main(count: int, repo_root: Path = SUITE_ROOT,
                       popen=subprocess.Popen) -> int:
    """Check the ``count``-way selection without running a test."""
    returncode, lines, nonce, _modules = _run_shard_driver("verify/%d" % count,
                                                           repo_root, popen)
    if lines is None:
        return returncode
    if returncode == 0:
        last_line = lines[-1].rstrip("\n") if lines else ""
        match = _SELECTION_SENTINEL.match(last_line)
        if match is None:
            return _refuse(lines, "the child's last stderr line is not the "
                                  "shard driver's selection sentinel")
        if match.group("nonce") != nonce:
            return _refuse(lines, "the selection sentinel does not carry "
                                  "this run's nonce")
        if int(match.group("count")) != count:
            return _refuse(lines, "the selection sentinel reports %s shards, "
                                  "not the requested %d"
                                  % (match.group("count"), count))
        if int(match.group("units")) < 1 or (int(match.group("occ"))
                                             < int(match.group("units"))):
            return _refuse(lines, "the selection sentinel reports no units")
    return returncode


def _unsafe_owner_or_mode(path: Path) -> str | None:
    """Why another account could put or change code in ``path`` (the
    extra root, its tests/, or a file or directory its child can load),
    or None: it is not owned by this process's effective user, or it is
    group- or world-writable."""
    try:
        st = path.lstat()
    except OSError as exc:
        return "%s cannot be inspected (%s)" % (path, exc)
    uid = os.geteuid()
    if st.st_uid != uid:
        return ("%s is owned by uid %d, not by this account (uid %d), so "
                "another account could plant test code that gate 36 would "
                "run as this one" % (path, st.st_uid, uid))
    if st.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
        return ("%s is group- or world-writable (mode %04o), so another "
                "account could plant test code that gate 36 would run as "
                "this one; remove those write bits (chmod go-w)"
                % (path, stat.S_IMODE(st.st_mode)))
    return None


def _symlink_refusal(path: Path) -> str:
    return ("%s is a symlink; what the extra suite's child can load must be "
            "real files and directories, since a link's target is not "
            "checked" % path)


def _unsafe_tree(top: Path) -> str | None:
    """Why another account could change code under the directory ``top``,
    or None: ``top`` or any entry under it (read with lstat, never
    followed) is a symlink, or _unsafe_owner_or_mode refuses it, or the
    walk cannot read a directory. No entry is skipped, whatever its name
    (``.git`` and everything under it included)."""
    unsafe = _unsafe_owner_or_mode(top)
    if unsafe is not None:
        return unsafe
    walk_errors: list[OSError] = []
    for dirpath, dirnames, filenames in os.walk(top,
                                                onerror=walk_errors.append):
        for name in sorted(dirnames + filenames):
            path = Path(dirpath) / name
            try:
                mode = path.lstat().st_mode
            except OSError as exc:
                return "%s cannot be inspected (%s)" % (path, exc)
            if stat.S_ISLNK(mode):
                return _symlink_refusal(path)
            unsafe = _unsafe_owner_or_mode(path)
            if unsafe is not None:
                return unsafe
    if walk_errors:
        return "cannot inspect %s: %s" % (
            getattr(walk_errors[0], "filename", top), walk_errors[0])
    return None


_GIT_CHECK_TIMEOUT = 60
# The config keys _git_redirect_refusal refuses, as a pattern for
# git config --get-regexp, which matches each key in its canonical form
# (section and variable name lowercased, a subsection as written).
_PROMISOR_KEYS = (r"^(extensions\.partialclone"
                  r"|remote\..*\.(promisor|partialclonefilter))$")


def _git_redirect_refusal(root: Path) -> str | None:
    """Why git run in ``root`` could use a repository, objects or
    metadata from outside it, which _unsafe_tree does not walk, or None.
    This is the one full statement of what this check refuses and what
    it does not catch; the module docstring and both READMEs refer here.

    Git itself is the authority. Once the cheap checks below pass, git
    is run as ``git --git-dir=<root>/.git --work-tree=<root>
    --no-replace-objects rev-parse --path-format=absolute --git-dir
    --git-common-dir --git-path objects`` and then, with the same
    options before the command, as ``git ... config --name-only -z
    --get-regexp`` with the pattern ``_PROMISOR_KEYS``; each run has
    ``root`` as its working directory, a 60-second limit, and this
    process's environment without any ``GIT_*`` variable (so no
    inherited ``GIT_DIR``,
    ``GIT_COMMON_DIR``, ``GIT_OBJECT_DIRECTORY``,
    ``GIT_ALTERNATE_OBJECT_DIRECTORIES``, ``GIT_CONFIG_*`` or the like
    steers it, and the extra child is given the same; see "Not
    caught"), with ``GIT_CEILING_DIRECTORIES`` set to the root's
    parent, and with ``GIT_NO_LAZY_FETCH=1``, git's own switch that
    makes a lookup of an object missing from the repository fail
    instead of fetching the object from a promisor remote, whichever
    setting makes that remote one (what the switch covers and what it
    does not is stated under "Not caught"). Exactly these are refused,
    in this order, each with a one-line reason:

    - a top-level ``HEAD`` entry of any type in ``root`` itself: git
      takes a directory for a bare repository only when it holds a
      HEAD (with objects and refs beside it, or in the directory a
      ``commondir`` beside it names), and git started there with no
      usable ``.git`` uses it as one whatever the ceiling says;
    - a ``.git`` that does not exist, is a regular file (a gitfile, as
      ``git worktree add``, ``git init --separate-git-dir`` and a
      submodule checkout write, whose ``gitdir:`` line can name a git
      directory anywhere) or is otherwise not a real directory;
    - any entry at ``.git/objects/info/alternates`` (git reads objects
      from the directories it names; ``git clone --shared`` and
      ``--reference`` write one) or ``.git/objects/info/http-alternates``
      (git's dumb HTTP transport reads objects from the places it
      names), empty or not and without reading it: a check by name kept
      beside git's report, which does not show either file (git reports
      the same directories with or without one);
    - git failing to run or to finish, or exiting nonzero: git then does
      not take the ``.git`` for a repository (no ``HEAD`` file,
      ``objects`` or ``refs``, a ``HEAD`` git rejects, a ``commondir``
      naming a directory that is not one, or a git too old for
      ``--path-format``, which came in git 2.31);
    - output other than three lines; a git directory or common
      directory git reports that does not resolve to ``root/.git`` (a
      ``.git/commondir`` naming another repository is refused here); or
      an objects directory git reports that does not resolve to a
      directory inside it;
    - a config git reads for that repository (the system and global
      config files, ``.git/config``, a ``.git/config.worktree`` git is
      set to read, and every file one of them includes) that sets
      ``extensions.partialClone``, any ``remote.<name>.promisor`` or
      any ``remote.<name>.partialCloneFilter``, whatever the value: git
      then fetches each object missing from the root's ``.git`` from
      that promisor remote whenever it looks the object up (a
      ``partialCloneFilter`` alone makes its remote one), and the
      remote's URL can name another repository, a local path to one
      included; and this read failing to run or to finish, or git
      exiting other than 0 (a match) or 1 (none). This refusal by name
      is the control on lazy fetch that the tests exercise, alongside
      ``GIT_NO_LAZY_FETCH`` where git honours it, which only this
      check's own git runs and the extra child's environment carry
      (see "Not caught"), since a process without the switch still
      fetches;
    - any entry above that lstat cannot inspect for a reason other than
      its absence, and a reported path that cannot be resolved.

    Not caught:

    - every git pointer below the root's top level other than the
      top-level ``.git`` itself, its ``commondir`` and its
      ``objects/info/`` files, which this code accepts unread wherever
      the walk accepts their owner, mode and type: a ``.git`` file or
      directory, ``commondir``, ``objects/info/alternates`` or
      ``objects/info/http-alternates`` in a nested repository (a
      submodule checkout's gitfile at ``<root>/<path>/.git``, a
      ``<root>/vendor/.git`` directory) or in a submodule's or linked
      worktree's git directory under ``.git/modules/`` or
      ``.git/worktrees/``, and a subdirectory laid out as a bare
      repository (a ``tests/`` holding a HEAD, objects and refs): git
      started in, or pointed at, such a directory uses what it names,
      since git is asked about ``<root>/.git`` alone and no pointer
      file is read (a ``commondir`` or ``objects/`` at the root's own
      top level is accepted too when there is no top-level ``HEAD``,
      without which git does not take the root for a repository);
    - what any other config setting git reads for the root points git
      at outside it, since this check reads no other setting and git's
      report covers its git, common and objects directories only. From
      git 2.53.0's variable list (``git help --config``), with the
      ``filter.<driver>.process`` setting that gitattributes documents,
      these settings name something outside the root: other config
      files (``include.path``, ``includeIf.<condition>.path``); a
      directory git uses (``core.worktree``, the work tree;
      ``core.hooksPath``, the hooks; ``init.templateDir``,
      ``fsmonitor.socketDir``, ``format.outputDirectory``,
      ``http.sslCAPath``); a file git reads (``core.excludesFile``,
      ``core.attributesFile``, ``commit.template``,
      ``blame.ignoreRevsFile``, ``mailmap.file``, ``diff.orderFile``,
      ``fsck.skipList``, ``fetch.fsck.skipList``,
      ``receive.fsck.skipList``, ``format.signatureFile``,
      ``gpg.ssh.allowedSignersFile``, ``gpg.ssh.revocationFile``,
      ``user.signingKey`` when it is a key file's path,
      ``http.cookieFile``, ``http.sslCAInfo``, ``http.sslCert``,
      ``http.sslKey``, ``http.proxySSLCAInfo``, ``http.proxySSLCert``,
      ``http.proxySSLKey``, ``sendemail.aliasesFile``,
      ``sendemail.mailmap.file``, ``sendemail.smtpSSLCertPath``) or
      writes (``trace2.normalTarget``, ``trace2.perfTarget``,
      ``trace2.eventTarget``, ``gc.repackFilterTo``, ``gitcvs.logFile``);
      a program git runs (``core.fsmonitor``, ``core.editor``,
      ``core.pager``, ``pager.<cmd>``, ``core.askPass``,
      ``core.sshCommand``, ``core.gitProxy``,
      ``core.alternateRefsCommand``, ``credential.helper``,
      ``credential.<url>.helper``, ``diff.external``,
      ``diff.<driver>.command``, ``diff.<driver>.textconv``,
      ``filter.<driver>.clean``, ``filter.<driver>.smudge``,
      ``filter.<driver>.process``, ``merge.<driver>.driver``,
      ``difftool.<tool>.cmd``, ``difftool.<tool>.path``,
      ``mergetool.<tool>.cmd``, ``mergetool.<tool>.path``,
      ``gpg.program``, ``gpg.<format>.program``,
      ``gpg.ssh.defaultKeyCommand``, ``sequence.editor``,
      ``interactive.diffFilter``, an ``alias.<name>`` that starts with
      ``!``, ``gc.recentObjectsHook``, ``uploadpack.packObjectsHook``,
      ``remote.<name>.uploadpack``, ``remote.<name>.receivepack``,
      ``remote.<name>.vcs``, ``trailer.<keyAlias>.cmd``,
      ``trailer.<keyAlias>.command``, ``browser.<tool>.cmd``,
      ``browser.<tool>.path``, ``man.<tool>.cmd``, ``man.<tool>.path``,
      ``guitool.<name>.cmd``, ``help.browser``, ``web.browser``,
      ``instaweb.httpd``, ``imap.tunnel``, ``sendemail.ccCmd``,
      ``sendemail.toCmd``, ``sendemail.headerCmd``); and a repository,
      URL or proxy git fetches from or pushes to when a command asks it
      to (``remote.<name>.url``, ``remote.<name>.pushurl``,
      ``url.<base>.insteadOf``, ``url.<base>.pushInsteadOf``,
      ``submodule.<name>.url``, ``bundle.<id>.uri``,
      ``fetch.bundleURI``, ``http.proxy``, ``remote.<name>.proxy``). A
      setting git adds after 2.53.0, or one this list misses, is not
      caught either;
    - lazy fetching by any process that does not carry
      ``GIT_NO_LAZY_FETCH=1``. Exactly these processes are given it,
      each in place of an inherited value: this check's own two git
      runs, and the extra child. Neither of the check's runs looks up
      an object (``rev-parse`` here reports paths and ``config`` reads
      settings), so there the switch keeps them from fetching but does
      not make the check refuse a root whose ``.git`` lacks objects.
      The extra child passes its environment to every process it
      starts that is not given another, so git that a test runs in
      the root, directly or through a process it starts, fails on an
      object missing from the root's ``.git`` instead of fetching it,
      whichever setting makes a remote a promisor one. Outside the
      switch: a process started with an environment that lacks it or
      sets it to ``0`` (a test that clears its own environment, or
      passes ``subprocess`` an ``env`` without it, among them), the
      public child, whose environment is unchanged, git run in the
      root by anything this runner did not start, and a git too old
      to know the switch, which ignores it. The switch stops only a
      lazy fetch: a command that fetches on purpose (``git fetch``,
      ``git pull``) still fetches, as the item above says. The child's
      switch also holds for git a test runs outside the root, so a
      test that needs a lazy fetch in a repository of its own sets the
      variable to ``0`` for that command;
    - git as a test runs it, beyond the environment the child is
      given. The extra child gets this check's own git environment:
      every inherited ``GIT_*`` variable is removed, and only
      ``GIT_NO_LAZY_FETCH`` (above) and ``GIT_CEILING_DIRECTORIES``
      (below) are set, so git a test runs in the root with that
      environment selects the repository, objects and config this
      check validated. Each git-specific environment variable through
      which git selects a repository (``GIT_DIR``, ``GIT_WORK_TREE``,
      ``GIT_COMMON_DIR``, ``GIT_INDEX_FILE``, ``GIT_NAMESPACE``,
      ``GIT_CEILING_DIRECTORIES``,
      ``GIT_DISCOVERY_ACROSS_FILESYSTEM``), an object store
      (``GIT_OBJECT_DIRECTORY``, ``GIT_ALTERNATE_OBJECT_DIRECTORIES``,
      ``GIT_NO_REPLACE_OBJECTS``, ``GIT_REPLACE_REF_BASE``,
      ``GIT_SHALLOW_FILE``, ``GIT_QUARANTINE_PATH``), its configuration
      (``GIT_CONFIG``, ``GIT_CONFIG_GLOBAL``, ``GIT_CONFIG_SYSTEM``,
      ``GIT_CONFIG_NOSYSTEM``, ``GIT_CONFIG_COUNT`` with
      ``GIT_CONFIG_KEY_<n>`` and ``GIT_CONFIG_VALUE_<n>``,
      ``GIT_CONFIG_PARAMETERS``, ``GIT_ATTR_SOURCE``) or the programs
      and templates it uses (``GIT_EXEC_PATH``, ``GIT_TEMPLATE_DIR``)
      is named ``GIT_*``, so the whole prefix is removed, not a list
      of names, and a variable a later git adds is removed too. So
      are git's other ``GIT_*`` variables (author and committer
      identity, ``GIT_SSH_COMMAND``, ``GIT_TRACE`` and the like); a
      test that needs one sets it itself. ``HOME`` and
      ``XDG_CONFIG_HOME``, which locate git's global config file, are
      kept, as they are for this check, which therefore reads the same
      file. Not caught: a test can set any of these variables, or
      build an environment without the two the child is given, for
      git it runs; replacement objects are disabled for this check
      only; and git run outside the root is not covered. The child is
      given no
      ``GIT_DIR``, which would send every git command a test runs, one
      in a temporary repository of its own included, to the root's
      ``.git``. Its ``GIT_CEILING_DIRECTORIES`` (the root's parent,
      replacing any inherited value) only keeps git started in the root
      or below it from using an enclosing repository should the root's
      ``.git`` stop being one after this check; it does not hold for an
      environment a test builds without it, and a parent path holding a
      colon, which that variable reads as a separator, gives no working
      ceiling;
    - a change after the check: like every check here, it runs before
      anything runs and again just before the extra child starts, not
      continuously."""
    head = root / "HEAD"
    try:
        head.lstat()
    except FileNotFoundError:
        pass
    except OSError as exc:
        return "%s cannot be inspected (%s)" % (head, exc)
    else:
        return ("%s exists, so git can take the extra root itself for a "
                "bare repository, whose objects, refs and config these "
                "checks do not cover; keep no HEAD at the top level of the "
                "extra root" % head)
    git = root / ".git"
    try:
        mode = git.lstat().st_mode
    except FileNotFoundError:
        return ("%s does not exist, so git run in the extra root would use "
                "a repository it finds in the directories above it, which "
                "these checks do not cover; make the extra root a git "
                "repository (git init under umask 022)" % git)
    except OSError as exc:
        return "%s cannot be inspected (%s)" % (git, exc)
    if stat.S_ISREG(mode):
        return ("%s is a regular file (a gitfile), whose gitdir: line "
                "can point git at a directory outside the extra root "
                "that these checks do not cover; use a real .git "
                "directory, not a linked worktree or a "
                "--separate-git-dir checkout" % git)
    if not stat.S_ISDIR(mode):
        return ("%s is not a directory, so git could be pointed at a "
                "directory outside the extra root that these checks "
                "do not cover; use a real .git directory" % git)
    for name, reason in (
            ("alternates",
             "so git reads objects from the directories it names, which "
             "these checks do not cover (an empty one is refused too); use "
             "a repository that holds all its own objects, not one made by "
             "git clone --shared or --reference"),
            ("http-alternates",
             "so git's dumb HTTP transport reads objects from the places it "
             "names, which these checks do not cover (an empty one is "
             "refused too); use a repository whose .git holds no "
             "http-alternates")):
        path = git / "objects" / "info" / name
        try:
            path.lstat()
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError as exc:
            return "%s cannot be inspected (%s)" % (path, exc)
        return "%s exists, %s" % (path, reason)
    pinned = ["git", "--git-dir=%s" % git, "--work-tree=%s" % root,
              "--no-replace-objects"]
    command = pinned + ["rev-parse", "--path-format=absolute", "--git-dir",
                        "--git-common-dir", "--git-path", "objects"]
    env = {name: value for name, value in os.environ.items()
           if not name.startswith("GIT_")}
    env["GIT_CEILING_DIRECTORIES"] = str(root.parent)
    # Neither run below looks up an object; with this set, one that did
    # would fail on an object missing from the root's .git instead of
    # fetching it from another repository.
    env["GIT_NO_LAZY_FETCH"] = "1"
    try:
        result = subprocess.run(command, cwd=root, env=env,
                                stdin=subprocess.DEVNULL,
                                capture_output=True, encoding="utf-8",
                                errors="surrogateescape",
                                timeout=_GIT_CHECK_TIMEOUT)
    except (OSError, subprocess.SubprocessError) as exc:
        return ("git could not be run to check %s (%s), so where git takes "
                "its repository, objects and metadata from cannot be "
                "established" % (git, " ".join(str(exc).split())))
    if result.returncode != 0:
        return ("%s is not a repository git accepts (git rev-parse exited "
                "%d: %s), so git run in the extra root would use one it "
                "finds in the directories above it, which these checks do "
                "not cover; use a .git that git init or git clone made"
                % (git, result.returncode,
                   " ".join(result.stderr.split()) or "no message"))
    lines = result.stdout.removesuffix("\n").split("\n")
    if len(lines) != 3:
        return ("git rev-parse printed %d lines, not 3, for %s, so where "
                "git takes its repository and objects from cannot be "
                "established" % (len(lines), git))
    try:
        expected = git.resolve()
        git_dir, common_dir, objects = (Path(line).resolve()
                                        for line in lines)
    except (OSError, RuntimeError) as exc:
        return ("the directories git reports for %s cannot be resolved "
                "(%s)" % (git, exc))
    if git_dir != expected:
        return ("%s is not the git directory git reports (%s), so git reads "
                "a repository these checks do not cover; use a real .git "
                "directory" % (git, git_dir))
    if common_dir != expected:
        return ("%s is not the common directory git reports (%s), so git "
                "reads its config, hooks, objects and refs from that "
                "directory, which these checks do not cover; use a "
                "repository whose .git holds no commondir"
                % (git, common_dir))
    if objects == expected or not objects.is_relative_to(expected):
        return ("%s does not hold the objects directory git reports (%s), "
                "so git reads objects these checks do not cover"
                % (git, objects))
    try:
        config = subprocess.run(pinned + ["config", "--name-only", "-z",
                                          "--get-regexp", _PROMISOR_KEYS],
                                cwd=root, env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, encoding="utf-8",
                                errors="surrogateescape",
                                timeout=_GIT_CHECK_TIMEOUT)
    except (OSError, subprocess.SubprocessError) as exc:
        return ("git could not be run to read the config of %s (%s), so "
                "whether git fetches objects from another repository cannot "
                "be established" % (git, " ".join(str(exc).split())))
    if config.returncode == 0:
        names = [" ".join(name.split()) for name in config.stdout.split("\0")
                 if name]
        return ("%s has a config that sets %s, so git fetches each object "
                "missing from it from a promisor remote, which can name "
                "another repository these checks do not cover (refused "
                "whatever the value); use a repository that is not a "
                "partial clone and names no promisor remote"
                % (git, ", ".join(names) or "a promisor setting"))
    if config.returncode != 1 or config.stdout:
        return ("git config exited %d reading the config of %s (%s), so "
                "whether git fetches objects from another repository cannot "
                "be established"
                % (config.returncode, git,
                   " ".join(config.stderr.split()) or "no message"))
    return None


def _unsafe_suite_file(root: Path) -> str | None:
    """Why another account could change code the extra suite's child
    loads, or what git reads or runs there, or None. The child runs with
    ``root`` as its cwd and without -I, and a test can load code from any
    entry under ``root``, not only from what an import statement names:
    importlib.import_module loads a package whose name is not an
    identifier (``build-output``), and any file can be loaded by its
    path. Git, which a test may run in ``root``, reads or runs many files
    under ``.git`` by fixed name (the config and hooks,
    ``config.worktree``, ``commondir``, ``info/attributes``, the index,
    and each submodule's config and hooks under ``modules/``). So every
    entry under ``root``, whatever its name (README.md, dot-directories
    and ``.git`` with everything under it among them), is checked by
    _unsafe_tree: read with lstat, a symlink is refused, and so is an
    entry _unsafe_owner_or_mode refuses or a directory the walk cannot
    read. What git writes under ``.git`` under umask 002 (a commit's
    group-writable index, for one) refuses the next run, so the suite's
    repository must be created and used under umask 022. Once the walk
    passes, _git_redirect_refusal checks the root's repository with git
    itself as the authority; its docstring states what that check
    refuses and what it does not catch."""
    unsafe = _unsafe_tree(root)
    if unsafe is not None:
        return unsafe
    return _git_redirect_refusal(root)


def extra_suite_root(environ=None) -> tuple[Path | None, str | None]:
    """``(root, None)`` for a usable GRC_EXTRA_SUITE_ROOT, ``(None, None)``
    when it is unset, and ``(None, refusal)`` otherwise (see the
    docstring's extra-suite section). It runs before anything runs and
    again just before the extra child starts."""
    environ = os.environ if environ is None else environ
    if EXTRA_SUITE_ENV not in environ:
        return None, None
    raw = environ[EXTRA_SUITE_ENV]

    def refusal(reason: str) -> tuple[None, str]:
        return None, "%s=%r: %s" % (EXTRA_SUITE_ENV, raw, reason)

    if not raw:
        return refusal("empty; unset it to run this suite alone")
    path = Path(raw)
    if not path.is_absolute():
        return refusal("not an absolute path")
    try:
        root = path.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        return refusal("cannot be resolved (%s)" % exc)
    if not root.is_dir():
        return refusal("%s is not a directory" % root)
    if root.is_relative_to(REPO_ROOT):
        return refusal("%s lies inside this repository (%s); the extra "
                       "suite must be supplied from outside it"
                       % (root, REPO_ROOT))
    if GUARD_CLONE_ENV in environ:
        clone_raw = environ[GUARD_CLONE_ENV]
        clone_path = Path(clone_raw)
        if not clone_raw or not clone_path.is_absolute():
            return refusal("%s=%r is empty or not an absolute path, so "
                           "whether the extra suite lies inside the clone "
                           "being pushed cannot be checked"
                           % (GUARD_CLONE_ENV, clone_raw))
        try:
            clone = clone_path.resolve(strict=True)
        except (OSError, RuntimeError) as exc:
            return refusal("%s=%r cannot be resolved (%s), so whether the "
                           "extra suite lies inside the clone being pushed "
                           "cannot be checked"
                           % (GUARD_CLONE_ENV, clone_raw, exc))
        if not clone.is_dir():
            return refusal("%s=%r is not a directory, so whether the extra "
                           "suite lies inside the clone being pushed cannot "
                           "be checked" % (GUARD_CLONE_ENV, clone_raw))
        if root.is_relative_to(clone):
            return refusal("%s lies inside the clone being pushed (%s=%s); "
                           "the extra suite must be supplied from outside "
                           "it" % (root, GUARD_CLONE_ENV, clone))
    # The root's owner and mode first, so a directory this account cannot
    # search (mode 000, or another account's 0700 directory) is refused
    # for its real cause, not as one with no tests/.
    unsafe = _unsafe_owner_or_mode(root)
    if unsafe is not None:
        return refusal(unsafe)
    tests_dir = root / "tests"
    try:
        tests_mode = tests_dir.lstat().st_mode
    except FileNotFoundError:
        return refusal("%s has no tests/ directory" % root)
    except OSError as exc:
        return refusal("%s cannot be inspected (%s)" % (tests_dir, exc))
    if stat.S_ISLNK(tests_mode):
        return refusal("%s is a symlinked tests/ directory, which could "
                       "hide test files from the walk" % tests_dir)
    if not stat.S_ISDIR(tests_mode):
        return refusal("%s has no tests/ directory" % root)
    unsafe = _unsafe_owner_or_mode(tests_dir)
    if unsafe is not None:
        return refusal(unsafe)
    # The suite's own completeness check, here as well as in its run, so
    # an empty, unreadable or incomplete tests/ is refused before the
    # public suite runs, not after it.
    incomplete = completeness_refusal(discover_test_modules(root), root)
    if incomplete is not None:
        return refusal(incomplete)
    # Every file and directory under the root, not only the root and
    # tests/ above: a world-writable test file in a 0755 tests/ can be
    # rewritten by another account, and a test can load any file there.
    unsafe = _unsafe_suite_file(root)
    if unsafe is not None:
        return refusal(unsafe)
    return root, None


def _run_extra_suite(extra_root: Path, popen) -> int:
    """The extra suite alone, in its own child. The variable is checked
    again just before the child starts and must still resolve to
    ``extra_root``, so a tests/ swapped for a symlink, or a path
    retargeted, while the public suite ran is refused (exit 2)."""
    print("Extra suite root (%s): %s" % (EXTRA_SUITE_ENV, extra_root))
    sys.stdout.flush()
    again, refusal = extra_suite_root()
    if refusal is None and again != extra_root:
        refusal = ("%s no longer names %s, which was checked before the "
                   "run (now: %s)" % (EXTRA_SUITE_ENV, extra_root,
                                      "unset" if again is None else again))
    if refusal is not None:
        print("REFUSED: " + refusal, file=sys.stderr)
        return 2
    # Git's environment as _git_redirect_refusal ran it: every inherited
    # GIT_* variable removed, so git the child runs in the root selects
    # the repository, objects and config that check validated, not one
    # an inherited GIT_DIR, GIT_OBJECT_DIRECTORY, GIT_CONFIG_* or the
    # like names (that docstring lists them). The two set below are the
    # child's only GIT_* variables.
    child_env = {name: value for name, value in os.environ.items()
                 if not name.startswith("GIT_")}
    child_env[PUBLIC_CHECKOUT_ENV] = str(REPO_ROOT)
    # Git started in the extra root, or below it, with this environment
    # looks for no repository above the root: a root whose .git stops
    # being a repository after the check above (which refuses one that
    # is not) would otherwise use an
    # enclosing repository these checks do not cover. The ceiling is the
    # root's parent, since git still searches upward from a starting
    # directory that is itself the ceiling. An inherited value is
    # replaced.
    child_env["GIT_CEILING_DIRECTORIES"] = str(extra_root.parent)
    # Git run by the child, or by any process it starts that keeps this
    # environment, fails on an object missing from the root's .git
    # instead of fetching it from a promisor remote, whichever setting
    # makes the remote one; _git_redirect_refusal states what stays
    # outside it. An inherited value is replaced.
    child_env["GIT_NO_LAZY_FETCH"] = "1"
    # No bytecode cache written into the extra root: a __pycache__ made
    # under a umask such as 002 is group-writable, so the check above
    # would refuse every later run. An inherited value is overridden (an
    # empty one does not stop the writes), and an inherited cache prefix
    # is dropped, so the child reads no bytecode from a directory outside
    # the checked root.
    child_env["PYTHONDONTWRITEBYTECODE"] = "1"
    child_env.pop("PYTHONPYCACHEPREFIX", None)
    # Dropped too: the extra-suite variables, so a test that runs this
    # file does not start the extra suite again, and PYTHONPATH, so no
    # inherited entry puts a directory the checks above do not cover on
    # the child's import path.
    for name in (EXTRA_SUITE_ENV, GUARD_CLONE_ENV, "PYTHONPATH"):
        child_env.pop(name, None)
    return main(extra_root, popen=popen, child_env=child_env)


def _run_with_extra_suite(extra_root: Path, popen) -> int:
    """This skill's suite, then the extra suite; neither result hides the
    other (exit 2 when either refused, else the first nonzero)."""
    public_code = main(popen=popen)
    extra_code = _run_extra_suite(extra_root, popen)
    print("Suite results: public exit %d, extra exit %d"
          % (public_code, extra_code))
    sys.stdout.flush()
    if 2 in (public_code, extra_code):
        return 2
    return public_code or extra_code


def cli(argv: list[str] | None = None, popen=subprocess.Popen) -> int:
    """Dispatch: no argument runs the whole gate, the form
    run_all_audits.sh uses (plus the optional extra suite when
    GRC_EXTRA_SUITE_ROOT is set); ``--shard I/K`` and ``--verify-shards
    K`` are the shard modes the pre-push guard's local shards and the
    local server use (``--shard`` is refused while GRC_EXTRA_SUITE_ROOT
    is set; ``--verify-shards`` runs no test and ignores it);
    ``--shard I/K --results-record FILE`` also writes the results
    record (see the module docstring); ``--results-record`` in any
    other form, a plain run, ``--verify-shards`` or ``--extra-suite``
    included, is refused; ``--extra-suite`` runs the extra suite
    alone, as the pre-push guard's step 1c does. Anything else is a refusal (exit 2), never a silent full run."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--verify-shards"]:
        # No test runs, so no suite can be left out: the variable is
        # neither read nor checked.
        extra_root, extra_refusal = None, None
    else:
        extra_root, extra_refusal = extra_suite_root()
    if extra_refusal is not None:
        print("REFUSED: " + extra_refusal, file=sys.stderr)
        return 2
    if not argv:
        if extra_root is None:
            return main(popen=popen)
        return _run_with_extra_suite(extra_root, popen)
    if argv == ["--extra-suite"]:
        if extra_root is None:
            print("REFUSED: --extra-suite runs the suite %s names, but it "
                  "is unset" % EXTRA_SUITE_ENV, file=sys.stderr)
            return 2
        return _run_extra_suite(extra_root, popen)
    if extra_root is not None and argv[0] == "--shard":
        print("REFUSED: %s is set, but --shard covers this skill's suite "
              "only; unset it for shard mode (the pre-push guard runs its "
              "shards without it, then --extra-suite)" % EXTRA_SUITE_ENV,
              file=sys.stderr)
        return 2
    try:
        if argv[0] == "--shard" and len(argv) == 2:
            index, count = parse_shard_spec(argv[1])
            return shard_main(index, count, popen=popen)
        if (argv[0] == "--shard" and len(argv) == 4
                and argv[2] == "--results-record"):
            index, count = parse_shard_spec(argv[1])
            return shard_main(index, count, popen=popen,
                              results_record=argv[3])
        if argv[0] == "--verify-shards" and len(argv) == 2:
            return verify_shards_main(parse_shard_count(argv[1]),
                                      popen=popen)
    except ValueError as exc:
        print("REFUSED: " + str(exc), file=sys.stderr)
        return 2
    if "--results-record" in argv:
        print("REFUSED: --results-record is accepted only as --shard I/K "
              "--results-record FILE, never with a plain run or "
              "--verify-shards", file=sys.stderr)
        return 2
    print("REFUSED: usage: run-linter-regression.py [--shard I/K "
          "[--results-record FILE] | --verify-shards K | --extra-suite] "
          "(no other argument)",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(cli())
