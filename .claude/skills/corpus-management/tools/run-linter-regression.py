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
modules under one child, the supervisor, one process per module, so a
new test file is in the gate by existing, not by a hand-maintained list or a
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
* The child driver (the supervisor) repeats the enumeration itself
  against its OWN ``sys.argv`` and refuses (exit 2) when the two
  differ, so a filter applied to the child's argv, or inside the
  driver, cannot drop a module (in the earlier repository, the parent
  validated only its own module list, not what the child ran).
* A discovered file whose import raises ANYTHING, ``BaseException``
  included (an import-time ``SystemExit(0)`` must not become a green
  run), is a refusal: exit 2, naming the file.
* Every module loads before any test runs. In the LOAD PHASE the
  supervisor starts one process per module, one at a time in argv
  order; each imports and loads its module, makes every check that
  comes before a run, prints a ready line and waits. A refused module
  does not stop the others from loading, so every bad module is named,
  and then no test runs. In the RUN PHASE the supervisor sends each
  waiting process a go line in turn and waits for it to end before the
  next. So a test body cannot change what a sibling has imported.
* TEST FILE CHECK, load phase only: the supervisor records the name
  and sha256 of every ``tests/*.py`` file before the first module
  process starts, and checks them before each later one and after the
  last is loaded. A test file changed while modules load (or added,
  removed or unreadable) is a refusal, exit 2, naming the file and the
  module that loaded last. So editing one in the same tree in the
  first seconds of a run refuses the run; an edit after the load phase
  does not. Subdirectories of ``tests/`` are not included.
* The driver loads each module's suite and refuses (exit 2, naming
  the file) a module that contributes zero test cases, so an empty
  ``load_tests`` or a class moved off ``TestCase`` cannot hollow a
  module out to ZERO tests silently.
* COMPLETENESS RULE: ``load_tests`` may add, repeat or reorder tests,
  but never drop one the module would load without it. Straight after
  the import, a fresh ``unittest.TestLoader`` lists the tests of every
  ``TestCase`` class in the module's namespace, and one missing from
  the loaded suite is a refusal (exit 2, naming the file and the
  tests, with the error the loader recorded when ``load_tests``
  raised). So a partially hollowed module (a ``load_tests`` that
  returns some but not all of a module's tests) is refused, in a plain
  run and in a shard. No manifest is kept: a new or removed test is
  picked up from the module itself.
* START RULE, plain run: on a module unittest reports green, every
  loaded test object must start as many times as the loaded suite
  holds it, an occurrence counted as ``notStarted`` (below) being one
  start. A loaded test that never started is a refusal (exit 2, naming
  the file and the tests), so a suite that drops or substitutes a
  test, and a test object that runs inner cases but never starts
  itself, are refused. A shard builds its own suite and checks the
  starts of each unit.
* Completion is established from each module's own executed suite, not
  from summary text. A module process ends with one result line that
  carries a second nonce, created only at that module's turn, with
  ``wasSuccessful``, ``testsRun`` and ``notStarted`` (see below). The
  supervisor refuses (exit 2, naming the file) a missing or invalid
  ready line or module result, an exit status that disagrees with the
  module's own result (only exit 0 with ``wasSuccessful`` true and
  exit 1 with false are runs), and a green module whose ``testsRun``
  plus ``notStarted`` is not its loaded count. It then prints the
  whole run's ``Ran N tests`` and a final sentinel line carrying a
  per-run nonce from this parent plus the summed ``testsRun`` and
  ``notStarted``, the per-module test counts and ``wasSuccessful``. A
  green child exit is believed only when that
  sentinel is the LAST stderr line, the nonce matches, the per-module
  counts name exactly the handed modules with at least one test each,
  ``testsRun`` plus ``notStarted`` equals their sum (with ``testsRun``
  at least 1), and ``wasSuccessful`` is True; otherwise the run is
  refused with exit 2. A premature ``SystemExit`` from ``load_tests``,
  ``setUpClass`` or ``setUpModule`` ends the module's process before its
  result and is therefore refused, and a stray ``Ran N tests`` line
  written by a grandchild that inherits stderr cannot stand in for it.
* The combined exit is 2 when any module was refused, even beside one
  that failed; otherwise 1 when any module failed; otherwise 0. So a
  run in which one module fails and another never starts a test exits
  2: each module is judged by its own result.
* The run nonce travels over the child's STDIN (this parent writes it
  to a pipe; the supervisor reads it and rebinds its stdin to
  ``os.devnull``, closing the pipe, before any module process starts),
  never on argv and never in the environment, so it never appears in
  ``sys.argv``, ``os.environ`` or ``/proc/<pid>/cmdline``. The
  supervisor imports no test module and drops the suite root from its
  own import path, so test code never runs in the process that holds
  the nonce, and ``import __main__`` in a test module finds only that
  module's own process. What the nonces and the sentinel defend
  against: accidental early exits (a premature ``SystemExit``),
  grandchild or stray output standing in for the summary, a result or
  the sentinel, dropped modules, zero-test and partially hollowed
  modules, and a module that forges a sibling's result through
  ``__main__``. What they do NOT defend against is known and open, not
  accepted, and pinned in
  ``.claude/skills/corpus-management/tests/test_regression_gate.py``:

  - A module can forge its own result, but can no longer forge a
    sibling's through ``__main__``. This includes patching ``unittest``
    itself at import time, which can hide that module's own tests from
    the completeness rule, reporting a start for a test that did not
    run, and a ``load_tests`` that replaces a test's body: the
    completeness rule compares type and method name, not the code.
  - A module that is being imported can change what a later sibling
    loads. The test file check refuses a changed ``tests/*.py`` file.
    It does not see a file outside ``tests/``, a bytecode cache, a file
    in a ``tests/`` subdirectory, or a change made and undone between
    two checks. A module that imports a helper and then rewrites it,
    during its own import, leaves the rewritten copy for later modules,
    each of which loads it in its own process. Once all modules are
    loaded, a test body cannot change what a sibling has already
    imported; a file that a sibling's test imports or reads only while
    it runs can still be changed.
  - Deliberately hostile code running as the same user can also attack
    other processes directly: the supervisor, a sibling waiting for its
    turn, or, from a background process it leaves behind, a later
    sibling while it runs. Creating each result nonce only at its
    module's turn limits this but does not close it.
  - The completeness rule does not see a test class that is deleted,
    renamed over, or moved off ``TestCase`` in the module's source.
    Those show in the diff. A class that ``load_tests`` removes at run
    time is caught.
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
  identity, to the next pending occurrence of that object. Each module
  runs in its own process, so two modules never share a case object.
  The gate checks that each module's suite starts
  something, not who wrote the test's code (in the earlier repository,
  two successive designs credited the module defining the code, and
  every variant refused legitimate modules or credited crafted ones).
  Before crediting, the driver checks the pairing: ``unittest.main``
  must load exactly one suite for the module, with the case
  count the driver's own load found for it; otherwise it
  refuses (exit 2, naming the mismatch) rather than guess (a
  ``load_tests`` that returns a different case count on a second load
  fails this; one that returns different cases in the same number does
  not, see the residuals below). When unittest itself reports the module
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
  own-result residual above); a suite that reorders its cases, in its
  own ``run`` or its ``__iter__``, passes the start rule but is outside
  what crediting can account for, because crediting and the
  ``setUpClass`` skip reconciliation both assume a suite runs its
  cases in its flattened order (observed effect: a module whose
  reordering suite holds a ``setUpClass``-skipped class can be falsely
  refused; no current module uses such a suite); a module that only
  imports and loads another module's
  ``TestCase`` classes earns credit for their started tests
  (borrowing; no current module does this; the gate checks that each
  module's suite starts something, not who wrote it); and a test skipped
  individually (a skip decorator on the test method, or
  ``self.skipTest`` inside the test or its ``setUp``) is a credited
  start, so a module whose every test is skipped individually is not
  refused.
* A module unittest itself reports as failed (``wasSuccessful()`` False,
  including an error, not a skip, raised by ``setUpModule`` or
  ``setUpClass``) is never turned into that zero-started refusal: its
  process exits 1 with unittest's own failure report, and, when no other
  module was refused, this script
  forwards the 1 (in the earlier repository, such a run printed a
  refusal naming a ``SkipTest`` cause it did not have and exited 2).
* A green child exit additionally needs a ``Ran N tests`` line with N
  at least 1 somewhere in its stderr.

The child's stderr is streamed to this process's stderr line by line
as it arrives (and accumulated for the checks above); stdout is
flushed before the child starts, so the module list precedes the
child's output even when stdout is a pipe, and a refusal message
always starts on its own line. Passing output: stdout carries the
module list ("Running test modules:" and one indented module name per
line); stderr carries, for each module in turn, unittest's own output
unchanged (progress, any failure detail, "Ran N tests" and "OK"), then
the whole run's own "Ran N tests" and "OK" or "FAILED", with the counts
unittest prints in brackets (failures, errors, skipped and so on) summed
over the modules, then the skipped-test lines, followed by the sentinel as
its last line. The skipped-test lines are one count line ("NOTE: skipped
tests: N" and the suite or shard) and one line for each skip, with its test
id and reason; they are a report, and no exit status reads them. When
``run_all_audits.sh`` runs the gate it passes a token in
``GRC_RUNNER_ECHO_TOKEN``, and stdout then starts with that runner's echo
marker, so it shows these lines on a pass. The ready and result lines are
not shown.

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
between shards and never decide whether one runs. The shard child is a
supervisor too, with the same load phase, test file check and
completeness rule: each module's process lists its unit keys and sizes
in its ready line, and an invalid unit list (empty, a key that is not
the module's own, a key listed twice, or a size below 1) is a refusal
naming the module. Every shard child
recomputes the WHOLE selection and refuses (exit 2) unless it is an
exact partition of the units its own suite load found: a unit no shard
selects, a unit two shards select, a selected unit the suites do not
hold, and an empty shard are each a refusal, so a selection defect
fails every shard loudly rather than dropping a test silently. It then
sends each waiting process its own selected units with the go line; a
module with none is closed without running. The
shard child keeps the plain run's refusal posture: its argv module
list must match the on-disk .claude/skills/corpus-management/tests/test_*.py files, an import that
raises anything (BaseException included) is a refusal, a zero-case
module is a refusal, an unreadable or malformed weights file is a
refusal, the
nonce travels over the child's stdin, and a green exit is believed
only with a ``Ran N tests`` line, the shard's own total, and a
nonce-carrying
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
(_same_file_entry). The supervisor reads the token
and removes it from its own ``os.environ`` before it starts any module
process, so neither a test module nor a subprocess a test starts
inherits it.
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
resolving symlinks or collapsing ``..`` components. Residual, known and
open: the record token is no longer in the module process's own
environment or ``__main__``, but same-user test code can still read it
from an ancestor's ``/proc/<pid>/environ`` and use it to forge a record.
Closing this needs a different way for the caller to hand over the
token.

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

# run_all_audits.sh hides a passing gate's WARN and NOTE lines unless the
# gate prints this line followed by the run's token.
RUNNER_ECHO_MARKER = (
    "runner-echo: .claude/skills/corpus-management/tools/run_all_audits.sh shows this gate's advisory lines on a pass"
)
RUNNER_ECHO_TOKEN_ENV = "GRC_RUNNER_ECHO_TOKEN"

# Results-record constants (see the docstring's results-record section).
# This runner defines the environment variable that carries the per-shard
# record token to ``--shard I/K --results-record FILE``.
RESULTS_RECORD_TOKEN_ENV = "GRC_REGRESSION_RECORD_TOKEN"
RESULTS_RECORD_SCHEMA_VERSION = 1
RESULTS_RECORD_OUTCOMES = ("passed", "failed", "error", "skipped",
                           "expected_failure", "unexpected_success",
                           "not_started")

# The child of main() and of the shard parent is a SUPERVISOR: it reads the
# per-run nonce from stdin, never imports a test module, and gives each
# module a process of its own, so test code cannot reach the nonce through
# its own __main__. It works in two phases. In the LOAD phase it starts the
# module processes one at a time, in argv order; each imports and loads its
# module, makes every check that comes before a run, prints a ready line and
# waits. In the RUN phase it sends each waiting process a go line in turn
# and reads its result line. No test runs before every module is loaded, so
# a test body cannot change what a sibling imports.
#
# The first statements of both supervisors. python -c puts the working
# directory (the suite root) first on sys.path, and a file a test planted
# there would otherwise be imported by the process that holds the run nonce.
# os and sys are already loaded when -c code starts, so nothing is looked up
# on the path before the entry is dropped.
_SUPERVISOR_PATH = """\
import os
import sys

sys.path[:] = [entry for entry in sys.path if entry not in ("", os.getcwd())]
"""

# The part both supervisors share: imports and definitions only, so a test
# can execute it alone and call the test file check directly.
_SUPERVISOR = """\
import hashlib
import json
import os
import secrets
import subprocess
import sys
import time

at_line_start = True


def relay(data):
    # A module process's stderr, passed on unchanged.
    global at_line_start
    if data:
        sys.stderr.buffer.write(data)
        sys.stderr.buffer.flush()
        at_line_start = data.endswith(b"\\n")


def say(text):
    # The supervisor's own text always starts on its own line.
    relay((("" if at_line_start else "\\n") + text + "\\n").encode(
        "utf-8", "backslashreplace"))


def file_of(name):
    return ".claude/skills/corpus-management/tests/%s.py" % name.partition(".")[2]


def is_count(value, least=0):
    return type(value) is int and value >= least


# What unittest's summary line counts in brackets, in the order it prints
# them; a module's result carries one tally, a list of these counts.
TALLY_NAMES = ("failures", "errors", "skipped", "expected failures",
               "unexpected successes")


def is_tally(value):
    return (type(value) is list and len(value) == len(TALLY_NAMES)
            and all(is_count(count) for count in value))


def read_nonce():
    # The run nonce, then stdin rebound to os.devnull (closing the pipe).
    nonce = sys.stdin.readline().strip()
    devnull = os.open(os.devnull, os.O_RDONLY)
    os.dup2(devnull, 0)
    os.close(devnull)
    return nonce


def modules_on_disk():
    return sorted(
        "tests." + entry.name[:-3]
        for entry in os.scandir("tests")
        if entry.is_file(follow_symlinks=False)
        and entry.name.startswith("test_") and entry.name.endswith(".py"))


def test_file_digests():
    # Every tests/*.py file (dot files, which no import names, aside) with
    # its sha256, or None for one that cannot be read. Subdirectories are
    # not included.
    digests = {}
    for file_name in sorted(os.listdir("tests")):
        if file_name.endswith(".py") and not file_name.startswith("."):
            try:
                with open(os.path.join("tests", file_name), "rb") as stream:
                    digests[file_name] = hashlib.sha256(stream.read()).hexdigest()
            except OSError:
                digests[file_name] = None
    return digests


def test_file_changes(before):
    # What differs from the record taken before the first module process.
    now = test_file_digests()
    changes = []
    for file_name in sorted(set(before) | set(now)):
        if file_name not in now:
            changes.append((file_name, "removed"))
        elif now[file_name] is None:
            changes.append((file_name, "unreadable"))
        elif file_name not in before:
            changes.append((file_name, "added"))
        elif now[file_name] != before[file_name]:
            changes.append((file_name, "changed"))
    return changes


class ModuleProcess:
    # One module's process. Its stdin is a pipe that carries a load nonce
    # now and the go line, with a second fresh nonce, only at its turn.
    def __init__(self, name, source, extra):
        self.name = name
        self.refused = False  # it printed a refusal of its own
        self.nonce = secrets.token_hex(16)
        self.process = subprocess.Popen(
            [sys.executable, "-c", source, name, *extra],
            stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        self.send(self.nonce)

    def send(self, text):
        try:
            self.process.stdin.write((text + "\\n").encode("ascii"))
            self.process.stdin.flush()
        except BrokenPipeError:
            pass  # it has ended; the missing line is what gets refused

    def close(self):
        try:
            self.process.stdin.close()
        except BrokenPipeError:
            pass

    def listen(self, marker):
        # Relay its stderr until a line carries the marker and the current
        # nonce, even after unterminated text; the rest of that line, or
        # None at the end of the stream.
        wanted = ("%s %s " % (marker, self.nonce)).encode("ascii")
        for line in iter(self.process.stderr.readline, b""):
            head, found, tail = line.partition(wanted)
            if at_line_start and head.startswith(b"REFUSED: "):
                self.refused = True
            relay(head)
            if found:
                return tail
        return None

    def parse(self, payload):
        # The line's JSON object, or None unless it names this module.
        try:
            fields = json.loads(payload)
        except (ValueError, RecursionError):
            return None
        if type(fields) is not dict or fields.get("module") != self.name:
            return None
        return fields

    def refuse(self, message):
        say("REFUSED: %s: %s" % (file_of(self.name), message))

    def end(self):
        # Close its pipe, relay what it still writes, and wait for it. A
        # waiting process whose pipe closes exits without running a test.
        self.close()
        while self.listen("REGRESSION-MODULE-RESULT") is not None:
            pass
        return self.process.wait()

    def load(self):
        # True once the module is loaded and waiting; else it is refused.
        payload = self.listen("REGRESSION-MODULE-READY")
        fields = None if payload is None else self.parse(payload)
        if fields is not None and is_count(fields.get("loaded"), 1):
            self.ready = fields
            return True
        status = self.end()
        if not (status == 2 and self.refused):
            self.refuse("its process (exit status %d) gave %s ready line, the "
                        "sentinel that its load completed"
                        % (status, "no" if payload is None else "an invalid"))
        return False

    def run(self, **selection):
        # Send the go line, wait for the process to end, and return its
        # result, or None when it is refused. Exit 0 must come with
        # wasSuccessful true and exit 1 with false; nothing else is a run.
        self.nonce = secrets.token_hex(16)
        self.send(json.dumps(dict(selection, nonce=self.nonce)))
        self.close()
        payloads = []
        while (payload := self.listen("REGRESSION-MODULE-RESULT")) is not None:
            payloads.append(payload)
        status = self.process.wait()
        if status == 2 and self.refused:
            return None
        fields = self.parse(payloads[0]) if len(payloads) == 1 else None
        if fields is None or not (
                type(fields.get("wasSuccessful")) is bool
                and is_count(fields.get("testsRun"))
                and is_count(fields.get("notStarted"))
                and is_tally(fields.get("tally"))):
            self.refuse("its process (exit status %d) gave %s module result, "
                        "the sentinel that its run completed"
                        % (status, "no" if not payloads else "an invalid"))
            return None
        if (status, fields["wasSuccessful"]) not in ((0, True), (1, False)):
            self.refuse("its process ended with exit status %d, which "
                        "disagrees with its own result (wasSuccessful=%s)"
                        % (status, fields["wasSuccessful"]))
            return None
        return fields

    def count_refused(self, fields, expected):
        # A green module must account for every test it was to run.
        ran, not_started = fields["testsRun"], fields["notStarted"]
        if ran + not_started == expected:
            return False
        self.refuse("testsRun=%d plus notStarted=%d (loaded tests of classes "
                    "whose setUpClass raised SkipTest; tests a setUpModule "
                    "SkipTest kept from starting are not counted) does not "
                    "equal the per-module total %d (with at least one test run)"
                    % (ran, not_started, expected))
        return True


def load_modules(modules, source, extra=()):
    # The load phase. A refused module does not stop the others from
    # loading, so every bad module is named; a changed test file does.
    before = test_file_digests()
    unreadable = [name for name in before if before[name] is None]
    if unreadable:
        say("REFUSED: cannot read .claude/skills/corpus-management/tests/ file(s) %s"
            % ", ".join(unreadable))
        sys.exit(2)
    waiting = []
    refused = False
    for name in modules:
        member = ModuleProcess(name, source, extra)
        if member.load():
            waiting.append(member)
        else:
            refused = True
        changes = test_file_changes(before)
        if changes:
            say("REFUSED: test file changed while modules load: %s; the module "
                "that loaded last is %s"
                % (", ".join(".claude/skills/corpus-management/tests/%s (%s)" % change for change in changes),
                   file_of(name)))
            refused = True
            break
    if refused:
        dismiss(waiting)
        sys.exit(2)
    return waiting


def dismiss(members):
    for member in members:
        member.close()
    for member in members:
        member.end()


def say_total(ran, seconds, successful, tallies):
    # The whole run's own summary, after the modules' unittest reports, with
    # unittest's bracket: every count above zero, summed over the modules.
    totals = [sum(counts) for counts in zip(*tallies)]
    bracket = ", ".join("%s=%d" % (label, total)
                        for label, total in zip(TALLY_NAMES, totals) if total)
    say("\\nRan %d test%s in %.3fs\\n\\n%s%s"
        % (ran, "" if ran == 1 else "s", seconds,
           "OK" if successful else "FAILED",
           " (%s)" % bracket if bracket else ""))


def one_line(text):
    # Printable ASCII, the rest escaped: a line break in a name or reason
    # must not start a line, and every reader's locale can print the text.
    return "".join(char if " " <= char <= "~" else ascii(char)[1:-1]
                   for char in text)


def is_skip_list(value, count):
    return (type(value) is list and len(value) == count
            and all(type(entry) is list and len(entry) == 2
                    and all(type(part) is str for part in entry)
                    for entry in value))


def say_skips(run, results, not_started):
    # A report only: a list that does not fit its count is said to be so,
    # never refused.
    position = TALLY_NAMES.index("skipped")
    say("NOTE: skipped tests: %d (%s)%s"
        % (sum(fields["tally"][position] for fields in results), one_line(run),
           "; a skipped setUpClass kept %d from starting" % not_started
           if not_started else ""))
    for fields in results:
        count = fields["tally"][position]
        skips = fields.get("skips", [])
        if not is_skip_list(skips, count):
            say("NOTE: skipped tests not named: %d of %s"
                % (count, one_line(fields["module"])))
            continue
        for name, reason in skips:
            say("NOTE: skipped test %s: %s" % (one_line(name), one_line(reason)))
"""

# The part both module drivers share. FIRST read the load nonce from stdin,
# keep a private, non-inheritable copy of that pipe and rebind stdin to
# os.devnull. Then import the module, refusing loud (exit 2, naming the
# file) when it cannot be imported; the check catches BaseException, not
# Exception: a module raising SystemExit(0) at import time must be named.
# Then, before the first loadTestsFromName, record what the module would
# load without its load_tests (the completeness rule): a fresh TestLoader,
# never unittest.defaultTestLoader, which load_tests receives and can
# change, and types, not case.id(), which a __class__ property can alter.
# This process is also a python -c script, so the module's code CAN reach
# these globals and forge the module's OWN result: a known residual, open,
# stated in the module docstring above and pinned by .claude/skills/corpus-management/tests/test_regression_gate.py.
# It holds nothing that could stand in for another module's result.
#
# python -c puts the suite root first on sys.path here too, so a file an
# earlier module planted there as it was imported (json.py, say) could run in
# this process before the driver and forge a failing sibling's result. The
# root is therefore off the path for the driver's own imports, and back for
# the test module's. After that, StandardModules still keeps it out of the
# search for any standard library name, because more are looked up later:
# unittest.main imports locale and shutil, and the shard driver's tool file
# imports hashlib and others. A standard name this platform lacks (msvcrt)
# is an import error, never a file in the suite root.
_MODULE_COMMON = """\
import os
import sys

suite_path = sys.path[:]
standard_path = [entry for entry in suite_path if entry not in ("", os.getcwd())]
sys.path[:] = standard_path
import importlib
import json
import unittest
from importlib.machinery import PathFinder


class StandardModules:
    @staticmethod
    def find_spec(fullname, path=None, target=None):
        if path is not None or fullname not in sys.stdlib_module_names:
            return None
        spec = PathFinder.find_spec(fullname, standard_path, target)
        if spec is None:
            raise ModuleNotFoundError("No module named %r" % fullname,
                                      name=fullname)
        return spec


sys.meta_path.insert(sys.meta_path.index(PathFinder), StandardModules)
sys.path[:] = suite_path

name = sys.argv[1]
test_file = ".claude/skills/corpus-management/tests/%s.py" % name.partition(".")[2]
go_pipe = os.dup(0)
devnull = os.open(os.devnull, os.O_RDONLY)
os.dup2(devnull, 0)
os.close(devnull)


def read_line():
    # One line from the supervisor, or None once it has closed the pipe.
    data = b""
    while not data.endswith(b"\\n"):
        chunk = os.read(go_pipe, 65536)
        if not chunk:
            return None
        data += chunk
    return data.decode("ascii").strip()


def report(marker, nonce, **fields):
    print("%s %s %s" % (marker, nonce, json.dumps(dict(fields, module=name))),
          file=sys.stderr, flush=True)


def tally(result):
    # The counts in unittest's own summary line, in TALLY_NAMES order.
    return [len(result.failures), len(result.errors), len(result.skipped),
            len(result.expectedFailures), len(result.unexpectedSuccesses)]


def skips(result):
    # The id and reason of each skip the tally counts; it never ends the run.
    named = []
    for test, reason in result.skipped:
        try:
            named.append([str(test.id()), str(reason)])
        except Exception:
            named.append([object.__repr__(test), "its id or reason cannot be read"])
    return named


def wait_for_go(**ready):
    # Tell the supervisor the module is loaded, then wait for its turn. A
    # closed pipe means no turn: end without a test, and never with a
    # status a run can have.
    report("REGRESSION-MODULE-READY", load_nonce, **ready)
    line = read_line()
    if line is None:
        sys.exit(3)
    return json.loads(line)


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.suite.BaseTestSuite):
            yield from flatten(item)
        else:
            yield item


def listed(names):
    names = list(names)
    more = len(names) - 20
    return ", ".join(names[:20]) + (" and %d more" % more if more > 0 else "")


def refuse_missing_tests(cases):
    # Exit 2 when load_tests dropped a test the module would load without
    # it. When the loader recorded an error (a load_tests that raised), it
    # is printed: it is the cause, and unittest will not get to report it.
    loaded = {(type(case), getattr(case, "_testMethodName", None))
              for case in cases}
    missing = [pair for pair in expected_tests if pair not in loaded]
    if missing:
        print("REFUSED: %s: test(s) missing from the loaded suite, which "
              "load_tests may add to or reorder but never drop from: %s"
              % (test_file, listed("%s.%s" % (kind.__qualname__, method)
                                   for kind, method in missing)),
              file=sys.stderr)
        if loader.errors:
            print("The loader recorded this error:\\n%s" % loader.errors[-1],
                  file=sys.stderr)
        sys.exit(2)


load_nonce = read_line()
try:
    module = importlib.import_module(name)
except BaseException as exc:
    print("REFUSED: cannot import %s: %r" % (test_file, exc), file=sys.stderr)
    sys.exit(2)
expected_tests = []
for attribute in dir(module):
    kind = getattr(module, attribute, None)
    if (isinstance(kind, type) and issubclass(kind, unittest.TestCase)
            and kind not in (unittest.TestCase, unittest.FunctionTestCase)):
        expected_tests.extend(
            (type(case), case._testMethodName)
            for case in unittest.TestLoader().loadTestsFromTestCase(kind))
loader = unittest.defaultTestLoader
"""

# The plain run's module driver, after the common part: load the module's
# suite and refuse (exit 2, naming the file) one with zero test cases. Run
# with exit=False, refusing (exit 2) when unittest.main's suite does not
# pair with the module's loaded count or lacks a test the completeness rule
# expects, and only then report ready and wait for the go line. Record the
# module's credited starts (occurrences in its loaded suite that reach
# startTest outside a skip-decorated class) and the starts of every loaded
# object, and, when unittest reports the run green, refuse (exit 2, naming
# the file) a module with no credited start. Then report the result:
# testsRun, notStarted (loaded occurrences a SkipTest in setUpClass kept
# from reaching startTest, counted per occurrence via the skip records'
# setUpClass holders), wasSuccessful, the tally of unittest's summary counts
# and the loaded tests that never started.
_MODULE_DRIVER = _MODULE_COMMON + """\
loaded_count = loader.loadTestsFromName(name).countTestCases()
if loaded_count < 1:
    print("REFUSED: %s contributes zero test cases" % test_file, file=sys.stderr)
    sys.exit(2)
# Record the module's credited starts: how many occurrences in its loaded
# suite reach startTest. The gate checks that the module's suite starts
# something, not who wrote the test's code, so a module that loads another
# module's TestCase class earns credit for it (an accepted residual).
# Before crediting, the pairing is checked: one suite with the loaded
# count, or the run is refused rather than credited by guesswork. A test
# whose class is skip-marked (unittest.skip, or skipIf/skipUnless taking
# effect, on the class or a base) reaches startTest before unittest reads
# the class flag (from test.__class__, read the same way here), but is not
# credited. Credit is per suite occurrence, not per case object: every
# occurrence is listed in flattened suite order, and a start is matched to
# the next pending occurrence of that same object (identity, not equality).
# A suite that reorders its cases is a documented residual; one that drops
# or substitutes a case, or a non-suite test object that runs inner cases
# but never starts itself, is caught by the start rule (starts below).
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
starts = {}
credited = 0
go = None
def count_start(case):
    # Per object, not per matched position, so a suite that only reorders
    # its tests passes the start rule.
    starts[id(case)] = starts.get(id(case), 0) + 1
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
        for case in occurrences[self.next_occurrence:upto]:
            if case.__class__ is not previous:
                holder = unittest.util.strclass(case.__class__)
                covered = self.class_skips.get(holder, 0) > 0
                if covered:
                    self.class_skips[holder] -= 1
                previous = case.__class__
            if covered:
                self.not_started += 1
                count_start(case)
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
        global credited
        self.last_record = None
        count_start(test)
        for index in range(self.next_occurrence, len(occurrences)):
            if occurrences[index] is test:
                self.settle(index)
                self.next_occurrence = index + 1
                if not getattr(test.__class__, "__unittest_skip__", False):
                    credited += 1
                break
        super().startTest(test)
class StartRecordingRunner(unittest.TextTestRunner):
    resultclass = StartRecordingResult
    def run(self, test):
        # unittest.main loads one suite for the one module; refuse, naming
        # the mismatch, when this load does not pair up with the count
        # loaded above.
        global go
        suites = list(test)
        if len(suites) != 1:
            print("REFUSED: unittest.main loaded %d suites for %s; started "
                  "tests cannot be paired with modules"
                  % (len(suites), test_file), file=sys.stderr)
            sys.exit(2)
        if suites[0].countTestCases() != loaded_count:
            print("REFUSED: %s: unittest.main loaded %d test "
                  "cases, the driver's own load %d; started tests "
                  "cannot be paired with this module"
                  % (test_file, suites[0].countTestCases(), loaded_count),
                  file=sys.stderr)
            sys.exit(2)
        occurrences.extend(flatten(suites))
        refuse_missing_tests(occurrences)
        go = wait_for_go(loaded=loaded_count)
        return super().run(test)
program = unittest.main(module=None, argv=["unittest", name],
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
if result.wasSuccessful() and credited < 1:
    print("REFUSED: %s: %d loaded, 0 credited starts (a "
          "credited start is a test from this module's loaded "
          "suite that reached startTest outside a skip-decorated "
          "class)" % (test_file, loaded_count), file=sys.stderr)
    sys.exit(2)
# The start rule: every loaded object starts as many times as the suite
# holds it, an occurrence settle() counted as notStarted being one start.
appearances = {}
for case in occurrences:
    appearances.setdefault(id(case), [case, 0])[1] += 1
unstarted = []
for case, count in appearances.values():
    if starts.get(id(case), 0) < count:
        try:
            unstarted.append(str(case.id()))
        except Exception:
            unstarted.append(object.__repr__(case))
# A SkipTest from setUpClass is recorded as a skip on a holder named
# "setUpClass (<module>.<Class>)" and none of the class's tests reaches
# startTest; a class cleanup that then raises SkipTest adds a further
# record under the same holder, and one run contributes at most one
# counted record. StartRecordingResult counts those occurrences (once
# each, however often the class is loaded or set up) so the supervisor can
# reconcile testsRun against the loaded count. Any other holder counts
# 0, so a mismatch stays a refusal (fail closed). A "setUpModule
# (<module>)" holder is deliberately not counted. When that module is the
# handed one, it usually has no credited start and is refused above;
# when it is a helper outside the run list (whose class this module
# loaded) or a handed module whose suite also holds another module's
# started class, the supervisor's reconciliation of testsRun plus
# notStarted against the loaded count fails and refuses it.
report("REGRESSION-MODULE-RESULT", go["nonce"],
       wasSuccessful=result.wasSuccessful(), testsRun=result.testsRun,
       notStarted=result.not_started, tally=tally(result),
       skips=skips(result),
       unstarted=unstarted)
sys.exit(0 if result.wasSuccessful() else 1)
"""

# The plain run's supervisor. It refuses (exit 2) when the argv module list
# differs from its own enumeration of top-level .claude/skills/corpus-management/tests/test_*.py files, so
# a filtered child argv (or a filter inside this driver) cannot drop a
# module, then loads every module and runs each in turn. The combined exit
# is 2 when any module was refused (even beside one that failed), else 1
# when any failed, else 0. When nothing was refused it prints the total and
# then the sentinel line the parent requires as the last stderr line: the
# run nonce, testsRun, notStarted, wasSuccessful and the per-module counts.
# The module driver's source is embedded as a literal, so this driver needs
# only the module names on argv.
_DRIVER = (_SUPERVISOR_PATH + _SUPERVISOR
           + "MODULE_DRIVER = %r\n" % _MODULE_DRIVER + """\
nonce = read_nonce()
modules = sys.argv[1:]
on_disk = modules_on_disk()
if sorted(modules) != on_disk:
    say("REFUSED: driver argv modules %s do not match on-disk "
        ".claude/skills/corpus-management/tests/test_*.py files %s" % (sorted(modules), on_disk))
    sys.exit(2)
waiting = load_modules(modules, MODULE_DRIVER)
counts = {member.name: member.ready["loaded"] for member in waiting}
refused = failed = False
tests_run = not_started = 0
tallies = []
results = []
begun = time.monotonic()
for member in waiting:
    fields = member.run()
    if fields is None:
        refused = True
        continue
    tests_run += fields["testsRun"]
    not_started += fields["notStarted"]
    tallies.append(fields["tally"])
    results.append(fields)
    if not fields["wasSuccessful"]:
        # A setUpModule or setUpClass that raised starts no test, so the
        # counts of a failed module are not judged.
        failed = True
        continue
    if fields["testsRun"] < 1:
        member.refuse("its result reports success with no test run")
        refused = True
    elif member.count_refused(fields, counts[member.name]):
        refused = True
    elif fields.get("unstarted") != []:
        member.refuse("loaded test(s) never started, or started fewer times "
                      "than the suite holds them: %s"
                      % (fields.get("unstarted"),))
        refused = True
if refused:
    sys.exit(2)
say_total(tests_run, time.monotonic() - begun, not failed, tallies)
say_skips("suite %s" % os.path.basename(os.getcwd()), results, not_started)
say("REGRESSION-GATE-RESULT %s testsRun=%d notStarted=%d "
    "wasSuccessful=%s %s"
    % (nonce, tests_run, not_started, not failed,
       " ".join("%s=%d" % (name, counts[name]) for name in sorted(counts))))
sys.exit(1 if failed else 0)
""")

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
    # supervisor consumes it before it starts any module process and
    # imports no test module, so no test module's __main__ holds it (what
    # stays open is in the module docstring). 33 bytes fit the pipe
    # buffer, so this cannot deadlock against the stderr read.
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
    before any test runs; the supervisor checks the token again before it
    starts any module process. The token itself is never printed.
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


# The shard run's module driver, after the common part (_MODULE_COMMON). It
# loads THIS file by the path handed on argv for compute_units, repeats the
# zero-case and completeness refusals, and reports the module's unit keys
# and sizes in its ready line. Its go line carries the unit keys this shard
# selected from it (a module with none has its pipe closed instead, and ends
# without a test). It runs those units' occurrences with per-unit
# accounting: every selected occurrence must reach startTest or be accounted
# by a setUpClass SkipTest record (grouped into runs by the same rules as
# the plain driver). Its result carries the counts, the credited starts and,
# when a results record was asked for, one outcome per selected occurrence.
_SHARD_MODULE_DRIVER = _MODULE_COMMON + """\
import importlib.util

tool_spec = importlib.util.spec_from_file_location("regression_shard_tool",
                                                   sys.argv[2])
tool = importlib.util.module_from_spec(tool_spec)
tool_spec.loader.exec_module(tool)
cases = list(flatten([loader.loadTestsFromName(name)]))
if len(cases) < 1:
    print("REFUSED: %s contributes zero test cases" % test_file, file=sys.stderr)
    sys.exit(2)
refuse_missing_tests(cases)
units = {key: cases[first:last + 1]
         for key, first, last in tool.compute_units(name, cases)}
unit_list = [(key, last - first + 1)
             for key, first, last in tool.compute_units(name, cases)]
go = wait_for_go(loaded=len(cases), units=unit_list)
selected = go["units"]
shard_occurrences = [(case, key) for key in selected for case in units[key]]
started_any = dict.fromkeys(selected, 0)
not_started_by_unit = dict.fromkeys(selected, 0)
credited = 0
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
            case, key = shard_occurrences[position]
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
            case, key = shard_occurrences[position]
            if case is test:
                self.settle(position)
                self.next_occurrence = position + 1
                started_any[key] += 1
                self.current = position
                if not getattr(test.__class__, "__unittest_skip__", False):
                    credited += 1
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
suite = unittest.TestSuite(case for case, _key in shard_occurrences)
runner = unittest.TextTestRunner(resultclass=ShardResult)
result = runner.run(suite)
result.settle(len(shard_occurrences))
failed = False
if result.wasSuccessful():
    for key in selected:
        expected = len(units[key])
        if started_any[key] + not_started_by_unit[key] != expected:
            print("REFUSED: unit %s: %d occurrences loaded, %d reached "
                  "startTest and %d are accounted by setUpClass skips; a "
                  "selected test did not run" % (key, expected,
                  started_any[key], not_started_by_unit[key]),
                  file=sys.stderr)
            failed = True
if failed:
    sys.exit(2)
recorded = None
if go["record"]:
    recorded = {key: [] for key in selected}
    try:
        for position, (case, key) in enumerate(shard_occurrences):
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
            recorded[key].append({"index": len(recorded[key]),
                                  "id": str(case.id()),
                                  "outcome": outcome, "reason": reason})
    except Exception as exc:
        print("REFUSED: cannot build the results record: %r" % (exc,),
              file=sys.stderr)
        sys.exit(2)
report("REGRESSION-MODULE-RESULT", go["nonce"],
       wasSuccessful=result.wasSuccessful(), testsRun=result.testsRun,
       notStarted=result.not_started, tally=tally(result),
       skips=skips(result),
       credited=credited, cases=recorded)
sys.exit(0 if result.wasSuccessful() else 1)
"""

# Shard supervisor. It repeats the plain supervisor's posture (nonce over
# stdin, argv-vs-disk module check, one process per module, a load phase
# before any test), loads THIS file by the path handed on argv to compute
# the selection with the same functions the parent and the tests use, refuses
# unless that selection exactly partitions the units the module processes
# listed, and then either reports the selection (verify mode) or sends each
# waiting process its own selected units. The shard must earn at least one
# credited start (a start outside a skip-decorated class), judged over the
# whole shard: it may hold only a skipped class from one module. The sentinel
# additionally carries the shard's credited total and one credited-start
# count per handed module (zero allowed), credited to the module whose
# loaded suite holds the started occurrence, as in the plain driver, and
# the digests of the total and selected unit lists; the parent reconciles
# those counts and, when GITHUB_OUTPUT is set, publishes them as the
# ``credited`` output for the cross-shard per-module check, beside the
# digests. With ``--results-record F`` on its argv the supervisor also asks
# each module process for one outcome per selected occurrence and, once every
# account holds, writes the results record to F (write_results_record) before
# the sentinel; it takes the record token from RESULTS_RECORD_TOKEN_ENV out of
# its environment before it starts any module process.
_SHARD_DRIVER = (_SUPERVISOR_PATH + _SUPERVISOR
                 + "MODULE_DRIVER = %r\n" % _SHARD_MODULE_DRIVER + """\
import importlib.util

nonce = read_nonce()
argv = sys.argv[1:]
if argv.count("--shard-spec") != 1:
    say("REFUSED: the shard driver needs exactly one --shard-spec")
    sys.exit(2)
split = argv.index("--shard-spec")
modules = argv[:split]
tail = argv[split + 1:]
record_path = None
if len(tail) == 7 and tail[5] == "--results-record":
    record_path = tail[6]
    tail = tail[:5]
if len(tail) != 5 or tail[1] != "--tool" or tail[3] != "--weights":
    say("REFUSED: the shard driver's argv tail is not "
        "--shard-spec S --tool T --weights W")
    sys.exit(2)
spec_text, tool_path, weights_path = tail[0], tail[2], tail[4]
on_disk = modules_on_disk()
if sorted(modules) != on_disk:
    say("REFUSED: shard driver argv modules %s do not match on-disk "
        ".claude/skills/corpus-management/tests/test_*.py files %s" % (sorted(modules), on_disk))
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
    say("REFUSED: %s" % exc)
    sys.exit(2)
# A results record needs the per-shard token. It is read here and removed
# from os.environ before any module process starts, so it is in no module
# process's environment or __main__ (test code can still read it from an
# ancestor's /proc/<pid>/environ: a known residual, open).
record_token = None
if record_path is not None:
    record_token = os.environ.pop(tool.RESULTS_RECORD_TOKEN_ENV, "")
    if verify_only or not record_token or not os.path.isabs(record_path):
        say("REFUSED: a results record needs a shard run, an absolute "
            "record path and a nonempty %s" % tool.RESULTS_RECORD_TOKEN_ENV)
        sys.exit(2)


def unit_list_problem(member):
    # Why a module's unit list cannot be used, or None. shard_selection
    # raises on a duplicate key, so the list is checked before it.
    units = member.ready.get("units")
    if type(units) is not list or not units:
        return "it is empty or not a list"
    seen = set()
    for unit in units:
        if type(unit) is not list or len(unit) != 2 or type(unit[0]) is not str:
            return "%r is not a unit key and its size" % (unit,)
        key, size = unit
        if not key.startswith(member.name + ":"):
            return "unit %s is not this module's" % key
        if key in seen:
            return "unit %s is listed twice" % key
        if not is_count(size, 1):
            return "unit %s has size %r" % (key, size)
        seen.add(key)
    return None


def cases_problem(recorded, keys):
    # Why a module's outcomes cannot go into the results record, or None.
    if type(recorded) is not dict or sorted(recorded) != sorted(keys):
        return "they do not name exactly the selected units"
    for key in keys:
        cases = recorded[key]
        if type(cases) is not list or len(cases) != unit_sizes[key]:
            return "unit %s does not have one per occurrence" % key
        for index, case in enumerate(cases):
            if (type(case) is not dict
                    or sorted(case) != ["id", "index", "outcome", "reason"]
                    or case["index"] != index or type(case["id"]) is not str
                    or case["outcome"] not in tool.RESULTS_RECORD_OUTCOMES
                    or type(case["reason"]) is not str):
                return "unit %s has a malformed one" % key
    return None


waiting = load_modules(modules, MODULE_DRIVER, (tool_path,))
refused = False
for member in waiting:
    problem = unit_list_problem(member)
    if problem is not None:
        member.refuse("invalid unit list: %s" % problem)
        refused = True
if refused:
    dismiss(waiting)
    sys.exit(2)
unit_sizes = {key: size for member in waiting
              for key, size in member.ready["units"]}
unit_keys = list(unit_sizes)
selection = tool.shard_selection(unit_keys, weights, shard_count)
refusal = tool.partition_refusal(selection, unit_keys, shard_count)
if refusal is not None:
    dismiss(waiting)
    say("REFUSED: %s" % refusal)
    sys.exit(2)
if verify_only:
    dismiss(waiting)
    for number in range(1, shard_count + 1):
        keys = selection[number]
        say("shard %d/%d: %d units, %d occurrences, estimated %.1f s"
            % (number, shard_count, len(keys),
               sum(unit_sizes[key] for key in keys),
               sum(tool.effective_weight(weights, key) for key in keys)))
    say("REGRESSION-SHARD-SELECTION %s shards=%d units=%d occurrences=%d"
        % (nonce, shard_count, len(unit_keys), sum(unit_sizes.values())))
    sys.exit(0)
selected = selection[shard_index]
chosen = {member.name: [key for key, _size in member.ready["units"]
                        if key in set(selected)] for member in waiting}
dismiss([member for member in waiting if not chosen[member.name]])
# Per-module credited starts, over EVERY handed module (zero stays zero for
# a module none of this shard's units came from), so the sentinel reports a
# complete per-module row the reconcile step can sum across shards.
credited_by_module = dict.fromkeys(modules, 0)
cases_by_unit = {}
refused = failed = False
tests_run = not_started = 0
tallies = []
results = []
begun = time.monotonic()
for member in waiting:
    keys = chosen[member.name]
    if not keys:
        continue
    fields = member.run(units=keys, record=record_path is not None)
    if fields is None:
        refused = True
        continue
    credited = fields.get("credited")
    if not is_count(credited) or credited > fields["testsRun"]:
        member.refuse("an invalid module result: credited=%r with testsRun=%d"
                      % (credited, fields["testsRun"]))
        refused = True
        continue
    if record_path is not None:
        problem = cases_problem(fields.get("cases"), keys)
        if problem is not None:
            member.refuse("an invalid module result: its outcomes cannot be "
                          "recorded, because %s" % problem)
            refused = True
            continue
        cases_by_unit.update(fields["cases"])
    tests_run += fields["testsRun"]
    not_started += fields["notStarted"]
    tallies.append(fields["tally"])
    results.append(fields)
    credited_by_module[member.name] = credited
    if not fields["wasSuccessful"]:
        failed = True
    elif member.count_refused(fields, sum(unit_sizes[key] for key in keys)):
        refused = True
credited = sum(credited_by_module.values())
if not refused and not failed and (tests_run < 1 or credited < 1):
    say("REFUSED: shard %d/%d ran zero credited tests (no start outside "
        "a skip-decorated class)" % (shard_index, shard_count))
    refused = True
if refused:
    sys.exit(2)
if record_path is not None:
    message = tool.write_results_record(record_path, {
        "schema": tool.RESULTS_RECORD_SCHEMA_VERSION,
        "token": record_token,
        "shard": "%d/%d" % (shard_index, shard_count),
        "units_total": sorted(unit_keys),
        "units": [{"key": key, "size": unit_sizes[key],
                   "cases": cases_by_unit[key]} for key in selected]})
    if message is not None:
        say("REFUSED: %s" % message)
        sys.exit(2)
say_total(tests_run, time.monotonic() - begun, not failed, tallies)
say_skips("shard %d/%d" % (shard_index, shard_count), results, not_started)
say("REGRESSION-SHARD-RESULT %s shard=%d/%d testsRun=%d notStarted=%d "
    "wasSuccessful=%s selected=%d units=%d unitset=%s selection=%s "
    "credited=%d %s"
    % (nonce, shard_index, shard_count, tests_run, not_started, not failed,
       sum(unit_sizes[key] for key in selected), len(selected),
       tool.unit_set_digest(unit_keys), tool.unit_set_digest(selected),
       credited,
       " ".join("%s=%d" % (name, credited_by_module[name])
                for name in sorted(credited_by_module))))
sys.exit(1 if failed else 0)
""")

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
        # Taken out of the environment, so no test inherits this run's token.
        token = os.environ.pop(RUNNER_ECHO_TOKEN_ENV, "")
        if token:
            print(RUNNER_ECHO_MARKER + " " + token)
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
