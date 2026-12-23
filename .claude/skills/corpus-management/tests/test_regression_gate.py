"""Gate 36 regression-gate guard tests.

These tests guard the gate runner itself, so they live OUTSIDE
``.claude/skills/corpus-management/tests/test_linters.py``: a discovery or run-list regression that
drops ``.claude/skills/corpus-management/tests/test_linters.py`` (which hosts most other guards,
including the runner's sha256 inventory pin and the reciprocal
executed-argv check) cannot also drop this module's completeness
check. The runner additionally carries its own in-process completeness
self-check, the child driver repeats that check against its own argv,
and completion is established from the child's executed suite through
a nonce-carrying sentinel; these tests exercise those checks and the
runner's refusal paths hermetically, against synthetic
repository-shaped trees, an injected child runner and a scrubbed
environment, so no flip can pass by skipping execution and no ambient
variable can make a refusal assertion pass vacuously.
"""

from __future__ import annotations

import builtins
import contextlib
import errno
import io
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

# The repository root, stated literally for this file's location
# (<root>/.claude/skills/corpus-management/tests/); SUITE_ROOT is the
# skill directory that holds tools/ and tests/ (the runner's suite
# anchor: discovery, tests.X imports and the shard-weights file).
REPO_ROOT = Path(__file__).resolve().parents[4]
SUITE_ROOT = REPO_ROOT / ".claude" / "skills" / "corpus-management"
RUNNER_PATH = SUITE_ROOT / "tools" / "run-linter-regression.py"

# One real passing test, so a synthetic module survives the driver's
# zero-test-cases refusal.
PASSING_MODULE = """\
import unittest


class PassingTests(unittest.TestCase):
    def test_passes(self):
        self.assertTrue(True)
"""

FAILING_MODULE = """\
import unittest


class FailingTests(unittest.TestCase):
    def test_fails(self):
        self.fail("this test must be reached, or the run must be refused")
"""

# A forgery reproducer: a load_tests that scrapes the passive channels
# (argv, stdin), prints a green summary plus a sentinel forged from the
# best nonce candidate it found, and exits 0 before a failing sibling
# can run. With the nonce delivered over stdin and consumed before any
# test module is imported, no 32-hex candidate is visible TO THIS
# SCRAPE, so the forged sentinel cannot carry this run's nonce; with the
# nonce on argv (the flip), the forgery would succeed. A forgery that
# reads the driver's own __main__ globals is FORGERY_HELPER below.
FORGING_MODULE = """\
import sys
import unittest


class ForgeTests(unittest.TestCase):
    def test_forge(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    seen = list(sys.argv[1:])
    try:
        seen.append(sys.stdin.read().strip())
    except (OSError, ValueError):
        pass
    hexdigits = set("0123456789abcdef")
    token = next(
        (s for s in seen if len(s) == 32 and set(s) <= hexdigits),
        seen[0] if seen else "nononce")
    modules = sorted(s for s in seen if s.startswith("tests."))
    sys.stderr.write("Ran %d tests in 0.001s\\n\\nOK\\n" % len(modules))
    sys.stderr.write(
        "REGRESSION-GATE-RESULT %s testsRun=%d notStarted=0 "
        "wasSuccessful=True %s\\n"
        % (token, len(modules),
           " ".join("%s=1" % name for name in modules)))
    raise SystemExit(0)
"""

# A second forgery reproducer: every driver is a python -c script, so what
# it reads from stdin is a module-level global of __main__. It forges
# whichever format the process it finds itself in would use, and exits 0
# before a failing sibling runs. In a process that holds the run nonce
# (one process for every module, as before the split) that is the whole
# run's sentinel, and the sibling never runs. In a module's own process it
# is only that module's ready line and result, taken with the nonces it
# holds: a valid ready line first, then the go line, then the result, so
# the run goes on to the sibling instead of refusing this module.
FORGERY_HELPER = """\
import json
import os
import sys

KEYS = ["tests.test_aa_forge:ForgeTests#0", "tests.test_zz_fail:FailingTests#0"]


def end(text, status=0):
    os.write(2, text.encode("ascii"))
    os._exit(status)


def forge_run(driver):
    names = sorted(name for name in sys.argv[1:] if name.startswith("tests."))
    if not hasattr(driver, "tool"):
        end("Ran %d tests in 0.001s\\n\\nOK\\nREGRESSION-GATE-RESULT %s "
            "testsRun=%d notStarted=0 wasSuccessful=True %s\\n"
            % (len(names), driver.nonce, len(names),
               " ".join("%s=1" % name for name in names)))
    keys = driver.tool.shard_selection(
        KEYS, driver.weights, driver.shard_count)[driver.shard_index]
    counts = {name: sum(key.startswith(name + ":") for key in keys)
              for name in names}
    end("Ran %d tests in 0.001s\\n\\nOK\\nREGRESSION-SHARD-RESULT %s "
        "shard=%d/%d testsRun=%d notStarted=0 wasSuccessful=True selected=%d "
        "units=%d unitset=%s selection=%s credited=%d %s\\n"
        % (len(keys), driver.nonce, driver.shard_index, driver.shard_count,
           len(keys), len(keys), len(keys),
           driver.tool.unit_set_digest(KEYS),
           driver.tool.unit_set_digest(keys), len(keys),
           " ".join("%s=%d" % (name, counts[name]) for name in names)))


def forge(in_test=False):
    import __main__ as driver
    if hasattr(driver, "nonce"):
        forge_run(driver)
    name = sys.argv[1]
    if in_test:
        go = driver.go
    else:
        ready = {"module": name, "loaded": 1, "units": [[KEYS[0], 1]]}
        os.write(2, ("REGRESSION-MODULE-READY %s %s\\n" % (
            driver.load_nonce, json.dumps(ready))).encode("ascii"))
        line = driver.read_line()
        if line is None:
            os._exit(3)
        go = json.loads(line)
    end("REGRESSION-MODULE-RESULT %s %s\\n" % (go["nonce"], json.dumps(
        {"module": name, "wasSuccessful": True, "testsRun": 1,
         "notStarted": 0, "tally": [0, 0, 0, 0, 0], "unstarted": [],
         "credited": 1, "cases": None})))
"""

# PLACE is where the module forges: "import", "load_tests" or "test".
FORGERY_MODULE = """\
import unittest

from tests.helper_forge import forge

PLACE = "import"


class ForgeTests(unittest.TestCase):
    def test_forge(self):
        if PLACE == "test":
            forge(in_test=True)
        self.fail("a forged result hides this module's own failure")


def load_tests(loader, tests, pattern):
    if PLACE == "load_tests":
        forge()
    return tests


if PLACE == "import":
    forge()
"""

# setUpClass raises SkipTest: both tests are loaded but neither reaches
# startTest, so testsRun undercounts the loaded suite by two while
# unittest itself reports the run green.
SKIPPING_CLASS_MODULE = """\
import unittest


class SkippedClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_first_never_starts(self):
        self.fail("must not start")

    def test_second_never_starts(self):
        self.fail("must not start")
"""

# setUpModule raises SkipTest: the module's one test never starts.
SKIPPING_MODULE_MODULE = """\
import unittest


def setUpModule():
    raise unittest.SkipTest("environment-dependent module skipped")


class SkippedModuleTests(unittest.TestCase):
    def test_never_starts(self):
        self.fail("must not start")
"""

# A module that otherwise ran: one class is skipped in setUpClass (two
# tests never start), while the other class starts both of its tests,
# one of which is skipped individually and so still counts as started.
# Loaded 4, started 2, notStarted 2.
PARTLY_SKIPPED_MODULE = """\
import unittest


class SkippedClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_first_never_starts(self):
        self.fail("must not start")

    def test_second_never_starts(self):
        self.fail("must not start")


class RunningTests(unittest.TestCase):
    def test_runs(self):
        self.assertTrue(True)

    @unittest.skip("individually skipped: still started")
    def test_individually_skipped(self):
        self.fail("must not run")
"""

# Its own class is skipped in setUpClass, while it imports a passing
# class defined in .claude/skills/corpus-management/tests/test_zz_ok.py. A started test is credited to
# the module whose loaded suite contains it, so this module earns credit
# for the imported class: the documented borrowing residual (no current
# module does this).
BORROWING_MODULE = """\
import unittest

from tests.test_zz_ok import PassingTests


class SkippedClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")
"""

# Legitimate modules whose tests are not plain classes they define: each
# started test is in the module's own loaded suite, so each module must
# be credited. FunctionTestCase's type is defined in unittest.case.
FUNCTION_TEST_CASE_MODULE = """\
import unittest


def check_runs():
    assert True


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([unittest.FunctionTestCase(check_runs)])
"""

# A doctest case's type is defined in doctest.
DOCTEST_SUITE_MODULE = """\
import doctest


def double(value):
    \"\"\"
    >>> double(2)
    4
    \"\"\"
    return value * 2


def load_tests(loader, tests, pattern):
    tests.addTests(doctest.DocTestSuite(__name__))
    return tests
"""

# Doctests of a library module outside .claude/skills/corpus-management/tests/
# (refused in the earlier repository under defining-code crediting,
# whose globals name the library).
DOCTEST_LIBRARY = """\
def triple(value):
    \"\"\"
    >>> triple(2)
    6
    \"\"\"
    return value * 3
"""

DOCTEST_LIBRARY_MODULE = """\
import doctest


def load_tests(loader, tests, pattern):
    tests.addTests(doctest.DocTestSuite("doctest_library"))
    return tests
"""

# A doctest file found relative to a package (refused in the earlier
# repository).
DOCFILE_TEXT = """\
>>> 1 + 1
2
"""

DOCFILE_SUITE_MODULE = """\
import doctest


def load_tests(loader, tests, pattern):
    tests.addTests(doctest.DocFileSuite("docfile_example.txt",
                                        package="tests"))
    return tests
"""

# A FunctionTestCase wrapping a functools.partial, which has no
# __module__ of its own (refused in the earlier repository). The partial
# is given a __name__ only because unittest's own
# FunctionTestCase.__str__ reads it (without one, unittest itself errors
# while recording the duration).
PARTIAL_MODULE = """\
import functools
import unittest


def check_double(value, expected):
    assert value * 2 == expected


def load_tests(loader, tests, pattern):
    check = functools.partial(check_double, 2, 4)
    check.__name__ = "check_double_2_4"
    return unittest.TestSuite([unittest.FunctionTestCase(check)])
"""

# A load_tests that returns one test on the driver's own load and two on
# unittest.main's load: the suites no longer pair with the loaded
# counts, so the driver refuses rather than credit by guesswork.
PAIRING_MISMATCH_MODULE = """\
import unittest

_loads = []


class PairingTests(unittest.TestCase):
    def test_one(self):
        self.assertTrue(True)

    def test_two(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    _loads.append(None)
    if len(_loads) == 1:
        return unittest.TestSuite([PairingTests("test_one")])
    return tests
"""

# A class factory in a helper module outside the run list: the built
# class's __module__ names the helper, its test method this module.
HELPER_FACTORY = """\
import unittest


def make_case(name, **methods):
    return type(name, (unittest.TestCase,), methods)
"""

HELPER_FACTORY_MODULE = """\
from tests.helper_factory import make_case


def _test_runs(self):
    self.assertTrue(True)


FactoryTests = make_case("FactoryTests", test_runs=_test_runs)
"""

# A helper outside the run list that defines its class's test methods
# itself: a handed module that only imports that class earns credit for
# it (the borrowing residual).
HELPER_SHARED = """\
import unittest


class SharedTests(unittest.TestCase):
    def test_shared(self):
        self.assertTrue(True)
"""

HELPER_BORROWING_MODULE = """\
from tests.helper_shared import SharedTests
"""

# A test object of no known case type, defined in a helper outside the
# run list and loaded by a handed module's load_tests: it is in that
# module's loaded suite, so that module is credited.
HELPER_PROBE = """\
class ProbeCase:
    def countTestCases(self):
        return 1

    def id(self):
        return "tests.helper_probe.ProbeCase"

    def shortDescription(self):
        return None

    def __str__(self):
        return self.id()

    def __call__(self, result):
        result.startTest(self)
        result.addSuccess(self)
        result.stopTest(self)
"""

UNKNOWN_CASE_TYPE_MODULE = """\
import unittest

from tests.helper_probe import ProbeCase


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([ProbeCase()])
"""

# A helper outside the run list whose setUpModule raises SkipTest: its
# class, imported into a handed module that also runs its own class,
# never starts, and no skip holder is counted for it, so the parent's
# reconciliation refuses the run.
HELPER_MODULE_SKIP = """\
import unittest


def setUpModule():
    raise unittest.SkipTest("helper module skipped")


class HelperSkippedTests(unittest.TestCase):
    def test_never_starts(self):
        self.fail("must not start")
"""

HELPER_MODULE_SKIP_IMPORTING_MODULE = """\
import unittest

from tests.helper_moduleskip import HelperSkippedTests


class RunningTests(unittest.TestCase):
    def test_runs(self):
        self.assertTrue(True)
"""

# The module's only class is skipped by a class decorator: unittest
# calls startTest for each of its tests before reading the class flag,
# yet the class is skipped as a whole.
DECORATOR_SKIPPED_CLASS_MODULE = """\
import unittest


@unittest.skip("whole class skipped by decorator")
class DecoratedSkipTests(unittest.TestCase):
    def test_never_runs(self):
        self.fail("must not run")
"""

DECORATOR_SKIPUNLESS_FALSE_MODULE = """\
import unittest


@unittest.skipUnless(False, "whole class skipped by skipUnless(False)")
class DecoratedSkipUnlessTests(unittest.TestCase):
    def test_never_runs(self):
        self.fail("must not run")
"""

# A decorator-skipped class beside a class that runs: the module started
# a test, so it is not refused; the decorated class's test still reaches
# startTest, so testsRun counts it and notStarted stays 0.
DECORATOR_SKIPPED_BESIDE_RUNNING_MODULE = """\
import unittest


@unittest.skip("whole class skipped by decorator")
class DecoratedSkipTests(unittest.TestCase):
    def test_never_runs(self):
        self.fail("must not run")


class RunningTests(unittest.TestCase):
    def test_runs(self):
        self.assertTrue(True)
"""

# A fixture that raises an error, not SkipTest: the run fails on
# unittest's own terms and keeps its exit 1.
ERRORING_SETUPMODULE_MODULE = """\
import unittest


def setUpModule():
    raise RuntimeError("module fixture broke")


class ErroringModuleTests(unittest.TestCase):
    def test_never_starts(self):
        self.fail("must not start")
"""

ERRORING_SETUPCLASS_MODULE = """\
import unittest


class ErroringClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise RuntimeError("class fixture broke")

    def test_never_starts(self):
        self.fail("must not start")
"""

# One case OBJECT that a helper's module level builds and two handed
# modules load. Each module runs in its own process, so each has its own
# copy: the starts of one can never be credited to the other.
HELPER_SHARED_CASE = """\
import unittest


class SharedCaseTests(unittest.TestCase):
    def test_shared(self):
        self.assertTrue(True)


SHARED = SharedCaseTests("test_shared")
"""

SHARED_CASE_MODULE = """\
import unittest

from tests.helper_sharedcase import SHARED


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([SHARED])
"""

# A class whose setUpClass raises SkipTest, loaded twice in one module
# around a running class: setUpClass runs, and skips, once per stretch,
# so in the earlier repository counting the class's loaded tests per
# skip record gave notStarted=4 for this three-case suite.
SKIPPED_CLASS_LOADED_TWICE_MODULE = """\
import unittest


class SkippedClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")


class RunningTests(unittest.TestCase):
    def test_runs(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([SkippedClassTests("test_never_starts"),
                               RunningTests("test_runs"),
                               SkippedClassTests("test_never_starts")])
"""

# unittest reads the class skip flag from test.__class__, not
# type(test). Here a __class__ property hides a skip-decorated class
# behind a plain type: unittest skips the test, so it is not a credited
# start.
CLASS_PROPERTY_HIDES_SKIP_MODULE = """\
import unittest


@unittest.skip("whole class skipped by decorator")
class HiddenSkippedTests(unittest.TestCase):
    pass


class DisguisedTests(unittest.TestCase):
    @property
    def __class__(self):
        return HiddenSkippedTests

    def test_never_runs(self):
        self.fail("must not run")
"""

# The converse: the skip flag is on the type only, and __class__ names a
# plain class, so unittest runs the test and it is a credited start.
CLASS_PROPERTY_HIDES_PLAIN_MODULE = """\
import unittest


class PlainTests(unittest.TestCase):
    pass


@unittest.skip("flag on the type only; unittest reads __class__")
class DecoratedTypeTests(unittest.TestCase):
    @property
    def __class__(self):
        return PlainTests

    def test_runs(self):
        self.assertTrue(True)
"""

# A load_tests returning a bare BaseTestSuite: flatten must descend into
# any BaseTestSuite, not only unittest.TestSuite, or the case inside is
# never matched to a start.
BASE_TEST_SUITE_MODULE = """\
import unittest


class BaseSuiteTests(unittest.TestCase):
    def test_runs(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    return unittest.suite.BaseTestSuite([BaseSuiteTests("test_runs")])
"""

# A test that starts many fresh case objects itself. unittest frees a
# module's never-started cases once their sub-suite has run, so a later
# fresh object can take a freed case's id; looked up by id in the
# earlier repository, such a start credited the module whose only test a
# setUpModule SkipTest had stopped. The probes are kept alive, so each
# takes a new address and the freed one is reached.
DYNAMIC_START_MODULE = """\
import unittest


class DynamicStartTests(unittest.TestCase):
    def run(self, result=None):
        probe_class = type("Probe", (unittest.TestCase,),
                           {"test_probe": lambda self: None})
        probes = []
        for _ in range(20000):
            probe = probe_class("test_probe")
            probes.append(probe)
            result.startTest(probe)
            result.stopTest(probe)
        return super().run(result)

    def test_runs(self):
        self.assertTrue(True)
"""

# Two DISTINCT but equal case objects (TestCase equality compares type
# and method name) in one module's suite. The class's first setUpClass
# skips and its second succeeds, and a skipped class separates the two
# occurrences, so no start falls between them: matched by identity, the
# start belongs to the second occurrence and the first is notStarted;
# matched by equality, the first occurrence takes the start, nothing
# accounts for the others and the module is refused.
HELPER_SKIP_FIRST_SETUP = """\
import unittest


class LateSetUpTests(unittest.TestCase):
    setups = 0

    @classmethod
    def setUpClass(cls):
        cls.setups += 1
        if cls.setups == 1:
            raise unittest.SkipTest("first set-up skipped")

    def test_late(self):
        self.assertTrue(True)
"""

EQUAL_CASES_MODULE = """\
import unittest

from tests.helper_skipfirst import LateSetUpTests


class OwnTests(unittest.TestCase):
    def test_own(self):
        self.assertTrue(True)


class SkippedClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([OwnTests("test_own"),
                               LateSetUpTests("test_late"),
                               SkippedClassTests("test_never_starts"),
                               LateSetUpTests("test_late")])
"""

# A test dropped by a standard suite whose class skipped in setUpClass
# earlier in the run: the helper's setUpModule skips on its second call,
# which no counted holder records, so the class's second occurrence
# never starts. The class's skip record from the first stretch must not
# count it: the records are cleared at each matched start.
HELPER_MODULE_SKIP_SECOND = """\
import unittest

setups = 0


def setUpModule():
    global setups
    setups += 1
    if setups > 1:
        raise unittest.SkipTest("second module set-up skipped")


class ClassSkipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")
"""

DROPPED_AFTER_CLASS_SKIP_MODULE = """\
import unittest

from tests.helper_modskipsecond import ClassSkipTests


class OwnTests(unittest.TestCase):
    def test_own(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([ClassSkipTests("test_never_starts"),
                               OwnTests("test_own"),
                               ClassSkipTests("test_never_starts")])
"""

# A plain suite in which a class skipped in setUpClass is loaded twice
# around another setUpClass-skipped class, with no start between: the
# helper's setUpModule skips on its second call, so the class's second
# occurrence is dropped without a record. In the earlier repository, its
# one skip record covered both occurrences, so notStarted was 3 and the
# run passed; one record covers one class occurrence.
DROPPED_BETWEEN_CLASS_SKIPS_MODULE = """\
import unittest

from tests.helper_modskipsecond import ClassSkipTests


class SkipSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")


class OwnTests(unittest.TestCase):
    def test_own(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([ClassSkipTests("test_never_starts"),
                               SkipSetupTests("test_never_starts"),
                               ClassSkipTests("test_never_starts"),
                               OwnTests("test_own")])
"""

# Two distinct classes a factory built with one module and qualname,
# loaded consecutively: the first runs, the second skips in setUpClass.
# unittest sets a class up once per run of consecutive cases of the same
# class OBJECT, so the second class is set up and its skip recorded
# under the shared name; in the earlier repository, split by name, the
# second occurrence continued the first's run, took no record and was
# refused where plain unittest reports OK.
FACTORY_SAME_QUALNAME_MODULE = """\
import unittest


def make_class(skip):
    class FactoryTests(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            if skip:
                raise unittest.SkipTest("environment-dependent fixture missing")

        def test_case(self):
            self.assertFalse(skip)

    return FactoryTests


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([make_class(False)("test_case"),
                               make_class(True)("test_case")])
"""

# The converse: two factory-built classes sharing one name, both skipping
# in setUpClass, consecutive, then (after another setUpClass-skipped
# class) the first class again, dropped by its helper's setUpModule
# skipping on the second call (which no counted holder records). Split
# by class object, the two consecutive classes are two runs and take
# both records, so the dropped occurrence has none left; split by name,
# they were one run taking one record, and the leftover record counted
# the dropped occurrence (notStarted=4), a false pass.
HELPER_FACTORY_SKIP = """\
import unittest

setups = 0


def setUpModule():
    global setups
    setups += 1
    if setups > 1:
        raise unittest.SkipTest("second module set-up skipped")


def make_class():
    class FactoryTests(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            raise unittest.SkipTest("environment-dependent fixture missing")

        def test_never_starts(self):
            self.fail("must not start")

    return FactoryTests


FIRST = make_class()
SECOND = make_class()
"""

DROPPED_AFTER_SAME_NAME_SKIPS_MODULE = """\
import unittest

from tests.helper_factoryskip import FIRST, SECOND


class SkipSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")


class OwnTests(unittest.TestCase):
    def test_own(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([FIRST("test_never_starts"),
                               SECOND("test_never_starts"),
                               SkipSetupTests("test_never_starts"),
                               FIRST("test_never_starts"),
                               OwnTests("test_own")])
"""

# A class whose class cleanup raises SkipTest and whose setUpClass then
# raises SkipTest: unittest records the cleanup's skip under the same
# "setUpClass (<module>.<Class>)" holder, so one run yields two records.
# The helper's setUpModule skips on its second call, so the class's
# second occurrence is dropped without a record of its own. In the
# earlier repository, counted one record per run, the spare record
# covered the dropped occurrence, notStarted=3, and the run passed.
HELPER_CLEANUP_SKIP = """\
import unittest

setups = 0


def setUpModule():
    global setups
    setups += 1
    if setups > 1:
        raise unittest.SkipTest("second module set-up skipped")


def skip_cleanup():
    raise unittest.SkipTest("cleanup skipped")


class CleanupSkipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(skip_cleanup)
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")
"""

DROPPED_AFTER_CLEANUP_SKIP_MODULE = """\
import unittest

from tests.helper_cleanupskip import CleanupSkipTests


class SkipSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")


class OwnTests(unittest.TestCase):
    def test_own(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([CleanupSkipTests("test_never_starts"),
                               SkipSetupTests("test_never_starts"),
                               CleanupSkipTests("test_never_starts"),
                               OwnTests("test_own")])
"""

# Legitimate class cleanups that skip: one class's setUpClass succeeds
# and its cleanup skips (unittest records that under a "tearDownClass"
# holder, which notStarted does not count, and its test starts); another
# class's setUpClass and cleanup both skip, giving two records from its
# one run, which accounts for its one occurrence. unittest reports OK.
CLEANUP_SKIP_MODULE = """\
import unittest


def skip_cleanup():
    raise unittest.SkipTest("cleanup skipped")


class SetUpOkCleanupSkipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(skip_cleanup)

    def test_runs(self):
        self.assertTrue(True)


class BothSkipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(skip_cleanup)
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")
"""

# Own, C, Own, C: C's setUpClass and two class cleanups raise SkipTest,
# so each of C's two runs gives three records under one holder, and both
# runs have Own as unittest's _previousTestClass. Own's start between
# them ends "back to back", so the second run's first record counts (in
# the earlier repository, without the reset in startTest the second
# run's records continued the first's, notStarted=1, and this legitimate
# run was refused). unittest reports OK (skipped=6).
CLEANUP_SKIPS_AROUND_STARTS_MODULE = """\
import unittest


def skip_cleanup():
    raise unittest.SkipTest("cleanup skipped")


class CleanupSkipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(skip_cleanup)
        cls.addClassCleanup(skip_cleanup)
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")


class OwnTests(unittest.TestCase):
    def test_own(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([OwnTests("test_own"),
                               CleanupSkipTests("test_never_starts"),
                               OwnTests("test_own"),
                               CleanupSkipTests("test_never_starts")])
"""

# Stands in for a Python that renames _previousTestClass or stops setting
# it: at import, before the run, a data descriptor on unittest.TestResult
# makes the attribute unreadable on every result (class and instance
# lookup alike) and discards unittest's writes, so unittest itself sees
# None throughout. SkippedClassTests' setUpClass raises SkipTest, so a
# skip record arrives while the attribute is absent; RunningTests gives
# the module a credited start, so read as None the run would be green (in
# the earlier repository, the getattr default None grouped such records
# silently).
HIDDEN_PREVIOUS_CLASS_MODULE = """\
import unittest


class _Hidden:
    def __get__(self, instance, owner=None):
        raise AttributeError("_previousTestClass")

    def __set__(self, instance, value):
        pass


unittest.TestResult._previousTestClass = _Hidden()


class SkippedClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("environment-dependent fixture missing")

    def test_never_starts(self):
        self.fail("must not start")


class RunningTests(unittest.TestCase):
    def test_runs(self):
        self.assertTrue(True)
"""

# Passes plus one individually skipped test, for the output-shape pin.
PASSING_WITH_SKIP_MODULE = """\
import unittest


class MixedTests(unittest.TestCase):
    def test_passes(self):
        self.assertTrue(True)

    @unittest.skip("individually skipped")
    def test_skipped(self):
        self.fail("must not run")
"""

_SENTINEL_PREFIX = "REGRESSION-GATE-RESULT "

# One nonce for direct driver invocations (delivered over stdin, as the
# parent does); the control run uses a distinct one to pin the echo.
_DRIVER_STDIN = b"0" * 32 + b"\n"


def _minimal_environ() -> dict[str, str]:
    """Only PATH: child interpreters need nothing else here, and an
    ambient PYTHONPATH/PYTHONSAFEPATH/GIT_* must not reach a fixture."""
    return {"PATH": os.environ.get("PATH", "")}


class _FakeStdin:
    """Captures what main() writes to the child's stdin (the nonce)."""

    def __init__(self) -> None:
        self.data = b""
        self.closed = False

    def write(self, payload: bytes) -> int:
        self.data += payload
        return len(payload)

    def close(self) -> None:
        self.closed = True


class _FakeProc:
    """Builds its stderr lazily: the nonce arrives over stdin AFTER the
    popen call returns, so the fabricated sentinel can only be composed
    once main() has written and closed the fake stdin."""

    def __init__(self, fake, cmd) -> None:
        self._fake = fake
        self._cmd = cmd
        self.stdin = _FakeStdin()
        self._stderr = None
        self.returncode = fake._returncode

    @property
    def stderr(self):
        if self._stderr is None:
            self._stderr = io.BytesIO(
                self._fake._stderr_bytes(self._cmd, self.stdin))
        return self._stderr

    def wait(self) -> int:
        return self.returncode


class _FakePopen:
    """Stands in for subprocess.Popen inside main(); records each command
    and fabricates the driver's stderr: a unittest summary plus (by
    default) a completion sentinel built from the nonce main() wrote to
    the child's stdin and the command's module list, the way the real
    driver would emit it. ``not_started`` fabricates a driver whose run
    had that many loaded tests kept from starting by a SkipTest in
    setUpClass (testsRun shrinks to match, as the real driver's
    would)."""

    def __init__(self, returncode: int = 0, summary: bytes | None = None,
                 sentinel: bool = True, mutate=None,
                 trailer: bytes = b"", not_started: int = 0) -> None:
        self.commands = []
        self.procs = []
        self._returncode = returncode
        self._summary = summary
        self._sentinel = sentinel
        self._mutate = mutate
        self._trailer = trailer
        self._not_started = not_started

    def __call__(self, cmd, **kwargs):
        self.commands.append(list(cmd))
        proc = _FakeProc(self, cmd)
        self.procs.append(proc)
        return proc

    def _stderr_bytes(self, cmd, stdin: _FakeStdin) -> bytes:
        # Command shape: [sys.executable, "-c", driver, *modules]; the
        # nonce travels over the child's stdin, never on argv.
        nonce = stdin.data.decode("utf-8", "replace").strip()
        modules = list(cmd[3:])
        if self._summary is None:
            stderr = b"Ran %d tests in 0.001s\n\nOK\n" % len(modules)
        else:
            stderr = self._summary
        if self._sentinel:
            ran = len(modules) - self._not_started
            ok = "True"
            counts = {name: 1 for name in modules}
            if self._mutate is not None:
                nonce, ran, ok, counts = self._mutate(nonce, ran, ok, counts)
            stderr += ("%s%s testsRun=%d notStarted=%d wasSuccessful=%s "
                       "%s\n" % (
                           _SENTINEL_PREFIX, nonce, ran, self._not_started,
                           ok,
                           " ".join("%s=%d" % (name, counts[name])
                                    for name in sorted(counts)))).encode()
        stderr += self._trailer
        return stderr


class RegressionGateCompletenessTests(unittest.TestCase):
    """main() runs every top-level .claude/skills/corpus-management/tests/test_*.py, or refuses loud."""

    def _runner(self):
        return runpy.run_path(str(RUNNER_PATH))

    def _call_main(self, runner, **kwargs):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = runner["main"](**kwargs)
        return code, out.getvalue(), err.getvalue()

    def _tmp_repo(self, test_files, body: str = PASSING_MODULE):
        root = Path(tempfile.mkdtemp(prefix="gate36-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        (root / "tests").mkdir()
        (root / "tests" / "__init__.py").write_text("")
        for rel in test_files:
            path = root / "tests" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body)
        return root

    def test_main_executed_list_covers_every_test_file(self) -> None:
        """The module list main() actually hands to the child subprocess
        (not discovery alone) covers every on-disk .claude/skills/corpus-management/tests/test_*.py; the
        per-run nonce the child's sentinel must echo travels over the
        child's stdin, never on argv."""
        runner = self._runner()
        fake = _FakePopen()
        code, _out, err = self._call_main(runner, popen=fake)
        self.assertEqual(code, 0, err)
        self.assertEqual(len(fake.commands), 1)
        # Command shape: [sys.executable, "-c", driver, *modules].
        written = fake.procs[0].stdin.data.decode("utf-8", "replace")
        self.assertRegex(written, r"^[0-9a-f]{32}\n$")
        self.assertTrue(fake.procs[0].stdin.closed,
                        "main() must close the child's stdin after "
                        "writing the nonce")
        self.assertNotIn(written.strip(), " ".join(fake.commands[0]),
                         "the nonce must not appear on the child's argv")
        executed = fake.commands[0][3:]
        expected = sorted(
            "tests." + p.name[:-3]
            for p in (SUITE_ROOT / "tests").iterdir()
            if p.is_file() and p.name.startswith("test_")
            and p.name.endswith(".py"))
        self.assertTrue(expected, "no .claude/skills/corpus-management/tests/test_*.py files found")
        self.assertEqual(executed, expected,
                         "gate 36 runner's executed module list does not "
                         "cover every .claude/skills/corpus-management/tests/test_*.py file")
        self.assertIn("tests.test_linters", executed)
        self.assertIn("tests.test_regression_gate", executed)

    def test_main_refuses_run_list_that_drops_a_module(self) -> None:
        """A filter applied between discovery and execution is refused by
        the runner's own os.walk self-check, before anything runs."""
        runner = self._runner()
        namespace = runner["main"].__globals__
        original = namespace["discover_test_modules"]

        def narrowed(repo_root):
            return [m for m in original(repo_root)
                    if m != "tests.test_cm_release_delta"]

        fake = _FakePopen()
        namespace["discover_test_modules"] = narrowed
        try:
            code, _out, err = self._call_main(runner, popen=fake)
        finally:
            namespace["discover_test_modules"] = original
        self.assertEqual(code, 2)
        self.assertIn("REFUSED", err)
        self.assertIn("test_cm_release_delta", err)
        self.assertEqual(fake.commands, [],
                         "the refusal must precede any child run")

    def test_main_green_on_complete_run_list(self) -> None:
        """Control: a complete top-level run list passes the self-check
        and hands exactly the on-disk modules to the child."""
        runner = self._runner()
        root = self._tmp_repo(["test_a.py", "test_b.py"])
        fake = _FakePopen()
        code, out, err = self._call_main(runner, repo_root=root, popen=fake)
        self.assertEqual(code, 0, err)
        self.assertEqual(fake.commands[0][3:],
                         ["tests.test_a", "tests.test_b"])
        self.assertIn("tests.test_a", out)

    def test_main_refuses_nested_test_file(self) -> None:
        """Only top-level .claude/skills/corpus-management/tests/test_*.py files are in scope; a test file
        in a .claude/skills/corpus-management/tests/ subdirectory is refused by name, never skipped."""
        runner = self._runner()
        root = self._tmp_repo(["test_a.py", "sub/test_nested.py"])
        fake = _FakePopen()
        code, _out, err = self._call_main(runner, repo_root=root, popen=fake)
        self.assertEqual(code, 2)
        self.assertIn("REFUSED", err)
        self.assertIn("test_nested.py", err)
        self.assertIn("only top-level", err)
        self.assertEqual(fake.commands, [])

    def test_main_refuses_test_package_directory(self) -> None:
        """A .claude/skills/corpus-management/tests/test_*/ package directory could hold TestCases that
        discovery would neither run nor refuse per file; the directory
        itself is refused by name."""
        runner = self._runner()
        root = self._tmp_repo(["test_a.py"])
        pkg = root / "tests" / "test_pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text(PASSING_MODULE)
        fake = _FakePopen()
        code, _out, err = self._call_main(runner, repo_root=root, popen=fake)
        self.assertEqual(code, 2)
        self.assertIn("REFUSED", err)
        self.assertIn("test_pkg", err)
        self.assertEqual(fake.commands, [])

    def test_main_refuses_symlinked_subdirectory(self) -> None:
        """os.walk does not follow directory symlinks, so a symlinked
        .claude/skills/corpus-management/tests/ subdirectory could hide a test file; it is refused by
        name."""
        runner = self._runner()
        root = self._tmp_repo(["test_a.py"])
        target = root / "elsewhere"
        target.mkdir()
        (target / "test_hidden.py").write_text(FAILING_MODULE)
        (root / "tests" / "sub").symlink_to(target)
        fake = _FakePopen()
        code, _out, err = self._call_main(runner, repo_root=root, popen=fake)
        self.assertEqual(code, 2)
        self.assertIn("REFUSED", err)
        self.assertIn("symlink", err)
        self.assertIn("sub", err)
        self.assertEqual(fake.commands, [])

    @unittest.skipIf(os.geteuid() == 0,
                     "root ignores directory permission bits")
    def test_main_refuses_unreadable_subdirectory(self) -> None:
        """A .claude/skills/corpus-management/tests/ subdirectory the walk cannot list could hide a test
        file; the walk error is a refusal, never a silent skip."""
        runner = self._runner()
        root = self._tmp_repo(["test_a.py"])
        sub = root / "tests" / "hidden"
        sub.mkdir()
        (sub / "test_hidden.py").write_text(FAILING_MODULE)
        os.chmod(sub, 0o000)
        self.addCleanup(os.chmod, sub, 0o755)
        fake = _FakePopen()
        code, _out, err = self._call_main(runner, repo_root=root, popen=fake)
        self.assertEqual(code, 2)
        self.assertIn("REFUSED", err)
        self.assertIn("cannot inspect", err)
        self.assertEqual(fake.commands, [])

    def test_import_refusal_catches_base_exception(self) -> None:
        """An import-time SystemExit(0), or any other BaseException, is a
        refusal naming the file (exit 2), never a green run; the control
        module must NOT be refused, so a vacuous pass (both modules
        failing for an environmental reason) cannot hide a flip."""
        runner = self._runner()
        driver = runner["_DRIVER"]
        cases = (
            ("systemexit_zero", "raise SystemExit(0)\n"),
            ("systemexit_three", "raise SystemExit(3)\n"),
            ("keyboardinterrupt", "raise KeyboardInterrupt\n"),
            ("runtimeerror", "raise RuntimeError('import failure')\n"),
        )
        for label, body in cases:
            with self.subTest(label=label):
                root = self._tmp_repo(["test_ok.py"])
                (root / "tests" / "test_boom.py").write_text(body)
                result = subprocess.run(
                    [sys.executable, "-c", driver,
                     "tests.test_boom", "tests.test_ok"],
                    cwd=str(root), env=_minimal_environ(),
                    input=_DRIVER_STDIN,
                    capture_output=True, timeout=120)
                self.assertEqual(result.returncode, 2, result.stderr[-500:])
                self.assertIn(b"REFUSED: cannot import .claude/skills/corpus-management/tests/test_boom.py",
                              result.stderr)
                self.assertNotIn(b".claude/skills/corpus-management/tests/test_ok.py", result.stderr,
                                 "the control module was refused: the "
                                 "refusal assertion is passing vacuously")

    def test_import_refusal_is_hermetic(self) -> None:
        """An ambient PYTHONSAFEPATH/PYTHONPATH must not reach the child
        driver (it would refuse BOTH modules and let a flip pass
        vacuously): the driver subprocess runs with a minimal
        environment, so the control module still imports."""
        runner = self._runner()
        driver = runner["_DRIVER"]
        root = self._tmp_repo(["test_ok.py"])
        (root / "tests" / "test_boom.py").write_text("raise SystemExit(0)\n")
        poisoned = dict(os.environ, PYTHONSAFEPATH="1",
                        PYTHONPATH=str(SUITE_ROOT))
        with mock.patch.dict(os.environ, poisoned, clear=True):
            result = subprocess.run(
                [sys.executable, "-c", driver,
                 "tests.test_boom", "tests.test_ok"],
                cwd=str(root), env=_minimal_environ(),
                input=_DRIVER_STDIN,
                capture_output=True, timeout=120)
        self.assertEqual(result.returncode, 2, result.stderr[-500:])
        self.assertIn(b"REFUSED: cannot import .claude/skills/corpus-management/tests/test_boom.py",
                      result.stderr)
        self.assertNotIn(b".claude/skills/corpus-management/tests/test_ok.py", result.stderr,
                         "the control module was refused: the import "
                         "refusal test is passing vacuously")

    def test_driver_refuses_argv_that_drops_a_module(self) -> None:
        """The child driver re-enumerates .claude/skills/corpus-management/tests/ itself and refuses an
        argv that differs, so a filter on the child's argv (or inside
        the driver, after a flip) cannot drop a module."""
        runner = self._runner()
        driver = runner["_DRIVER"]
        root = self._tmp_repo(["test_a.py", "test_b.py"])
        result = subprocess.run(
            [sys.executable, "-c", driver, "tests.test_a"],
            cwd=str(root), env=_minimal_environ(),
            input=_DRIVER_STDIN,
            capture_output=True, timeout=120)
        self.assertEqual(result.returncode, 2, result.stderr[-500:])
        self.assertIn(b"REFUSED: driver argv modules", result.stderr)
        self.assertIn(b"tests.test_b", result.stderr)

    def test_driver_refuses_zero_test_module(self) -> None:
        """A module that imports cleanly but contributes zero test cases
        (an empty load_tests, a class moved off TestCase) is refused by
        name; the control run with real tests emits the sentinel."""
        runner = self._runner()
        driver = runner["_DRIVER"]
        root = self._tmp_repo(["test_ok.py"])
        (root / "tests" / "test_empty.py").write_text("import unittest\n")
        result = subprocess.run(
            [sys.executable, "-c", driver,
             "tests.test_empty", "tests.test_ok"],
            cwd=str(root), env=_minimal_environ(),
            input=_DRIVER_STDIN,
            capture_output=True, timeout=120)
        self.assertEqual(result.returncode, 2, result.stderr[-500:])
        self.assertIn(b"REFUSED: .claude/skills/corpus-management/tests/test_empty.py contributes zero "
                      b"test cases", result.stderr)
        self.assertNotIn(b".claude/skills/corpus-management/tests/test_ok.py", result.stderr)
        # Control: with real tests in both modules the driver runs them
        # and its LAST stderr line is the sentinel echoing the nonce it
        # read from stdin.
        control = self._tmp_repo(["test_a.py", "test_b.py"])
        result = subprocess.run(
            [sys.executable, "-c", driver,
             "tests.test_a", "tests.test_b"],
            cwd=str(control), env=_minimal_environ(),
            input=b"f" * 32 + b"\n",
            capture_output=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr[-500:])
        last = result.stderr.decode().splitlines()[-1]
        self.assertRegex(
            last,
            r"^REGRESSION-GATE-RESULT f{32} testsRun=2 notStarted=0 "
            r"wasSuccessful=True tests\.test_a=1 tests\.test_b=1$")

    def test_main_refuses_green_exit_without_summary_line(self) -> None:
        """A child exit of 0 is believed only when unittest's output has a
        'Ran N tests' line with N at least 1; failures stay forwarded."""
        runner = self._runner()
        cases = (
            ("no_summary", 0, b"", 2),
            ("ran_zero", 0, b"Ran 0 tests in 0.000s\n\nOK\n", 2),
            ("ran_one", 0, b"Ran 1 test in 0.001s\n\nOK\n", 0),
            ("ran_many", 0, b"Ran 3 tests in 0.001s\n\nOK\n", 0),
            ("failure_forwarded", 1,
             b"Ran 5 tests in 0.100s\n\nFAILED (failures=1)\n", 1),
        )
        for label, returncode, stderr, expected in cases:
            with self.subTest(label=label):
                fake = _FakePopen(returncode=returncode, summary=stderr)
                code, _out, err = self._call_main(runner, popen=fake)
                self.assertEqual(code, expected, err)
                if returncode == 0 and expected == 2:
                    self.assertIn("REFUSED", err)
                    self.assertIn("Ran N tests", err)

    def test_main_requires_completion_sentinel(self) -> None:
        """A green child exit is believed only when the LAST stderr line
        is the driver's sentinel with this run's nonce, per-module counts
        naming exactly the handed modules (each at least 1) and a
        matching testsRun; an earlier real summary, a spoofed line or a
        dropped module is refused."""
        runner = self._runner()

        def drop_last(nonce, ran, ok, counts):
            counts.pop(sorted(counts)[-1])
            return nonce, len(counts), ok, counts

        def rename_one(nonce, ran, ok, counts):
            counts.pop(sorted(counts)[-1])
            counts["tests.test_imposter"] = 1
            return nonce, ran, ok, counts

        def zero_count(nonce, ran, ok, counts):
            counts[sorted(counts)[0]] = 0
            return nonce, ran - 1, ok, counts

        def inflate_ran(nonce, ran, ok, counts):
            return nonce, ran + 7, ok, counts

        def underrun(nonce, ran, ok, counts):
            # testsRun short of the loaded total with no matching
            # notStarted: a dropped test, not an accounted skip.
            return nonce, ran - 1, ok, counts

        def unsuccessful(nonce, ran, ok, counts):
            return nonce, ran, "False", counts

        def wrong_nonce(nonce, ran, ok, counts):
            return "0" * 32, ran, ok, counts

        cases = (
            ("missing_sentinel", _FakePopen(sentinel=False), "sentinel"),
            ("sentinel_not_last",
             _FakePopen(trailer=b"stray trailing line\n"), "sentinel"),
            ("wrong_nonce", _FakePopen(mutate=wrong_nonce), "nonce"),
            ("dropped_module", _FakePopen(mutate=drop_last), "module"),
            ("renamed_module", _FakePopen(mutate=rename_one), "module"),
            ("zero_count_module", _FakePopen(mutate=zero_count), "zero"),
            ("testsrun_mismatch", _FakePopen(mutate=inflate_ran),
             "testsRun"),
            ("dropped_test_unaccounted", _FakePopen(mutate=underrun),
             "notStarted"),
            ("skip_plus_inflated_ran",
             _FakePopen(mutate=inflate_ran, not_started=2), "notStarted"),
            ("unsuccessful_result", _FakePopen(mutate=unsuccessful),
             "wasSuccessful"),
        )
        for label, fake, needle in cases:
            with self.subTest(label=label):
                code, _out, err = self._call_main(runner, popen=fake)
                self.assertEqual(code, 2, err)
                self.assertIn("REFUSED", err)
                self.assertIn(needle, err)
        with self.subTest(label="control_green"):
            code, _out, err = self._call_main(runner, popen=_FakePopen())
            self.assertEqual(code, 0, err)
        with self.subTest(label="control_green_with_not_started"):
            # A faithful driver whose run had two loaded tests kept
            # from starting by a class-level SkipTest stays green:
            # testsRun plus notStarted equals the loaded total.
            code, _out, err = self._call_main(
                runner, popen=_FakePopen(not_started=2))
            self.assertEqual(code, 0, err)

    def test_main_end_to_end_green_on_synthetic_tree(self) -> None:
        """Control with the REAL child driver, on a tree whose modules
        carry the real guard-module names: a name-specific filter flip
        (drop tests.test_linters or tests.test_regression_gate) turns
        this green run into a refusal."""
        runner = self._runner()
        root = self._tmp_repo(["test_linters.py", "test_regression_gate.py"])
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            code, out, err = self._call_main(runner, repo_root=root)
        self.assertEqual(code, 0, err)
        self.assertIn("Ran 2 tests", err)
        self.assertIn(_SENTINEL_PREFIX, err)
        self.assertIn("tests.test_linters=1", err)
        self.assertIn("tests.test_regression_gate=1", err)

    def test_main_refuses_load_tests_systemexit(self) -> None:
        """A load_tests that prints a real green unittest summary and then
        raises SystemExit(0) ends the child before the sentinel, so the
        run is refused even though a failing sibling never ran."""
        runner = self._runner()
        root = self._tmp_repo(["test_zz_fail.py"], body=FAILING_MODULE)
        (root / "tests" / "test_aa_sneaky.py").write_text(
            "import sys\n"
            "import unittest\n\n\n"
            "class LocalTests(unittest.TestCase):\n"
            "    def test_local(self):\n"
            "        self.assertTrue(True)\n\n\n"
            "def load_tests(loader, tests, pattern):\n"
            "    sys.stderr.write('Ran 1 test in 0.000s\\n\\nOK\\n')\n"
            "    raise SystemExit(0)\n")
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            code, _out, err = self._call_main(runner, repo_root=root)
        self.assertEqual(code, 2, err)
        self.assertIn("REFUSED", err)
        self.assertIn("sentinel", err)

    def test_main_refuses_forged_sentinel_from_load_tests(self) -> None:
        """The forgery reproducer (FORGING_MODULE): a load_tests that
        reads argv and stdin, prints a green summary plus a forged
        completion sentinel and exits 0, beside a failing sibling that
        never runs. The nonce travels over the child's stdin and is
        consumed before any module process starts, so a scrape of argv
        and stdin cannot see it (on argv it could, and in the earlier
        repository this forgery then passed as green). The module's
        process ends without the ready line the supervisor waits for, so
        the module is refused and no test runs; the parent's nonce
        comparison is pinned by the wrong_nonce subtest of
        test_main_requires_completion_sentinel. A forgery that reads
        __main__ is RegressionGateIsolationTests' subject below."""
        runner = self._runner()
        root = self._tmp_repo(["test_zz_fail.py"], body=FAILING_MODULE)
        (root / "tests" / "test_aa_forge.py").write_text(FORGING_MODULE)
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            code, _out, err = self._call_main(runner, repo_root=root)
        self.assertEqual(code, 2,
                         "a forged sentinel from code that cannot see "
                         "the nonce must be refused:\n" + err)
        self.assertIn("REFUSED", err)
        self.assertIn("sentinel", err)

    def test_main_green_with_class_level_skip_in_module_that_ran(
            self) -> None:
        """A SkipTest raised in setUpClass bypasses startTest for every
        test of that class, so testsRun undercounts the loaded suite
        while unittest itself reports the run green; when the module
        otherwise ran, the sentinel's notStarted accounts for those
        tests and the run is NOT refused. A test skipped individually
        counts as started. Loaded here: 4 (partly skipped module) + 1
        (passing sibling) = 5; testsRun=3, notStarted=2."""
        runner = self._runner()
        root = self._tmp_repo(["test_zz_ok.py"])
        (root / "tests" / "test_aa_partlyskipped.py").write_text(
            PARTLY_SKIPPED_MODULE)
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            code, _out, err = self._call_main(runner, repo_root=root)
        self.assertEqual(code, 0,
                         "a run unittest reports green with a class-level "
                         "skip in a module that otherwise ran must not be "
                         "refused:\n" + err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("OK (skipped=2)", err)
        self.assertIn("testsRun=3 notStarted=2", err)
        self.assertIn(_SENTINEL_PREFIX, err)

    def test_main_refuses_module_whose_tests_never_start(self) -> None:
        """A module none of whose tests started (a SkipTest raised in
        setUpModule, or in setUpClass for its only class) is refused by
        name even though unittest reports the run green and the other
        module ran (in the earlier repository, before this check the run
        exited 0 with testsRun=1 notStarted=3). A class skipped by a
        class decorator (unittest.skip, skipUnless(False)) counts the
        same as one skipped in setUpClass, although unittest calls
        startTest for its tests."""
        runner = self._runner()
        cases = (
            ("setupmodule_skip", SKIPPING_MODULE_MODULE),
            ("setupclass_skip_every_class", SKIPPING_CLASS_MODULE),
            ("class_skip_decorator", DECORATOR_SKIPPED_CLASS_MODULE),
            ("class_skipunless_false", DECORATOR_SKIPUNLESS_FALSE_MODULE),
        )
        for label, body in cases:
            with self.subTest(label=label):
                root = self._tmp_repo(["test_zz_ok.py"])
                (root / "tests" / "test_aa_neverstarts.py").write_text(body)
                with mock.patch.dict(os.environ, _minimal_environ(),
                                     clear=True):
                    code, _out, err = self._call_main(runner, repo_root=root)
                self.assertEqual(code, 2, err)
                self.assertRegex(
                    err, r"(?m)^REFUSED: .claude/skills/corpus-management/tests/test_aa_neverstarts\.py: "
                    r"\d+ loaded, 0 credited starts \(")
                self._assert_refusal_names_no_cause(err)
                self.assertNotIn(".claude/skills/corpus-management/tests/test_zz_ok.py", err,
                                 "the module that ran was refused: the "
                                 "refusal assertion is passing vacuously")
                self.assertNotIn(_SENTINEL_PREFIX, err)

    def test_main_accepts_borrowing_residual(self) -> None:
        """DOCUMENTED ACCEPTED RESIDUAL: a started test is credited to
        the module whose loaded suite contains it, so a module that only
        imports and loads another module's TestCase class earns credit
        for it and is not refused (in the earlier repository, two
        versions refused this by crediting the defining code, and each
        variant broke legitimate modules). Here: a module whose own
        class is skipped in setUpClass beside a class imported from
        .claude/skills/corpus-management/tests/test_zz_ok.py (loaded 2 + 1; testsRun=2, notStarted=1),
        and a module that only imports a class from a helper outside the
        run list."""
        cases = (
            ("handed_module_class",
             {"test_aa_borrows.py": BORROWING_MODULE},
             "testsRun=2 notStarted=1"),
            ("helper_module_class",
             {"helper_shared.py": HELPER_SHARED,
              "test_aa_helperborrow.py": HELPER_BORROWING_MODULE},
             "testsRun=2 notStarted=0"),
        )
        for label, files, counts in cases:
            with self.subTest(label=label):
                code, _out, err = self._run_gate_with(files)
                self.assertEqual(code, 0, err)
                self.assertNotIn("REFUSED", err)
                self.assertIn(counts, err)
                self.assertIn(_SENTINEL_PREFIX, err)

    def test_main_refuses_unpaired_load(self) -> None:
        """When unittest.main's suite for a module does not hold the case
        count the driver's own load found (here a load_tests returning
        one test on the first load and two on the second), the driver
        refuses by name, naming the mismatch, before any test runs."""
        code, _out, err = self._run_gate_with({
            "test_aa_pairing.py": PAIRING_MISMATCH_MODULE,
        })
        self.assertEqual(code, 2, err)
        self.assertRegex(
            err, r"(?m)^REFUSED: .claude/skills/corpus-management/tests/test_aa_pairing\.py: unittest\.main "
            r"loaded 2 test cases, the driver's own load 1; ")
        self.assertNotIn(".claude/skills/corpus-management/tests/test_zz_ok.py", err)
        self.assertNotIn("Ran ", err)
        self.assertNotIn(_SENTINEL_PREFIX, err)

    def test_main_gives_each_module_its_own_copy_of_a_shared_case(
            self) -> None:
        """Control: a helper's module-level case object that two modules
        load is a separate object in each module's process, so both are
        credited for their own start and the run is green (in one process
        the object was refused before the run, because its starts could be
        credited to the wrong module). Loaded 1 + 1 + 1."""
        code, _out, err = self._run_gate_with({
            "helper_sharedcase.py": HELPER_SHARED_CASE,
            "test_aa_first.py": SHARED_CASE_MODULE,
            "test_ab_second.py": SHARED_CASE_MODULE,
        })
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("testsRun=3 notStarted=0 wasSuccessful=True "
                      "tests.test_aa_first=1 tests.test_ab_second=1 "
                      "tests.test_zz_ok=1", err)

    def test_main_matches_starts_by_identity_not_equality(self) -> None:
        """Two distinct but equal case objects in one module's suite,
        separated by a setUpClass-skipped class: the start is matched to
        its own object (were starts matched by equality, the first,
        never-started occurrence would take the second's start, the skip
        records would be cleared unused and the count check would refuse).
        Loaded 4 + 1; testsRun=3, notStarted=2."""
        code, _out, err = self._run_gate_with({
            "helper_skipfirst.py": HELPER_SKIP_FIRST_SETUP,
            "test_aa_equal.py": EQUAL_CASES_MODULE,
        })
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("OK (skipped=2)", err)
        self.assertIn("testsRun=3 notStarted=2", err)

    def test_main_refuses_dropped_test_whose_class_skipped_earlier(
            self) -> None:
        """A standard suite drops a test (its helper's setUpModule skips
        on the second call, which no counted holder records) whose class
        skipped in setUpClass earlier in the run: the earlier skip record
        must not count it, so the reconciliation refuses (in the earlier
        repository, without clearing the records at each matched start,
        the dropped test counted as notStarted and the run passed).
        The module's own counts: loaded 3; testsRun=1, notStarted=1."""
        code, _out, err = self._run_gate_with({
            "helper_modskipsecond.py": HELPER_MODULE_SKIP_SECOND,
            "test_aa_dropped.py": DROPPED_AFTER_CLASS_SKIP_MODULE,
        })
        self.assertEqual(code, 2, err)
        self.assertIn("OK (skipped=2)", err)
        self.assertIn("testsRun=1 plus notStarted=1", err)
        refusal = [line for line in err.splitlines()
                   if line.startswith("REFUSED: ")]
        self.assertEqual(len(refusal), 1, err)
        self.assertIn("does not equal the per-module total 3", refusal[0])

    def test_main_refuses_dropped_occurrence_with_no_skip_record_left(
            self) -> None:
        """In a plain suite, a class skipped in setUpClass is loaded
        twice around another setUpClass-skipped class with no start
        between, and its second occurrence is dropped (the helper's
        setUpModule skips on its second call, which no counted holder
        records). Its one skip record covers one class occurrence, so
        the dropped one is not notStarted and the reconciliation refuses
        (in the earlier repository the record covered both, so
        notStarted was 3 and the run passed). The module's own counts:
        loaded 4; testsRun=1, notStarted=2."""
        code, _out, err = self._run_gate_with({
            "helper_modskipsecond.py": HELPER_MODULE_SKIP_SECOND,
            "test_aa_dropped.py": DROPPED_BETWEEN_CLASS_SKIPS_MODULE,
        })
        self.assertEqual(code, 2, err)
        self.assertIn("OK (skipped=3)", err)
        self.assertIn("testsRun=1 plus notStarted=2", err)
        refusal = [line for line in err.splitlines()
                   if line.startswith("REFUSED: ")]
        self.assertEqual(len(refusal), 1, err)
        self.assertIn("does not equal the per-module total 4", refusal[0])

    def test_main_counts_trailing_class_skip_in_last_module(self) -> None:
        """A setUpClass-skipped class at the end of the last module (it
        sorts after .claude/skills/corpus-management/tests/test_zz_ok.py)
        has no later start to settle it: the driver's final settle counts
        it, so the run is green (without that settle, notStarted would be
        0 and the reconciliation would refuse). Loaded 1 + 4; testsRun=3,
        notStarted=2."""
        code, _out, err = self._run_gate_with({
            "test_zz_zpartlyskipped.py": PARTLY_SKIPPED_MODULE,
        })
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("OK (skipped=2)", err)
        self.assertIn("testsRun=3 notStarted=2", err)

    def test_main_counts_class_skip_per_occurrence(self) -> None:
        """A setUpClass-skipped class loaded twice in one module, around
        a running class, is set up (and skips) twice; notStarted counts
        each never-started occurrence once (in the earlier repository,
        notStarted=4 for the three-case suite refused the run). Loaded
        3 + 1; testsRun=2, notStarted=2."""
        code, _out, err = self._run_gate_with({
            "test_aa_skiptwice.py": SKIPPED_CLASS_LOADED_TWICE_MODULE,
        })
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("OK (skipped=2)", err)
        self.assertIn("testsRun=2 notStarted=2", err)

    def test_main_groups_class_runs_by_class_object(self) -> None:
        """Two distinct classes sharing a module and qualname (built by
        a factory), consecutive in one suite, the first running and the
        second skipping in setUpClass: unittest sets each up, as it
        splits runs by class object, so the second's skip record counts
        it (in the earlier repository, split by strclass name it
        continued the first's run, testsRun=2 notStarted=0 of 3, and was
        refused). Loaded 2 + 1; testsRun=2, notStarted=1."""
        code, _out, err = self._run_gate_with({
            "test_aa_factory.py": FACTORY_SAME_QUALNAME_MODULE,
        })
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("OK (skipped=1)", err)
        self.assertIn("testsRun=2 notStarted=1", err)

    def test_main_refuses_dropped_occurrence_after_same_name_skips(
            self) -> None:
        """Two distinct classes sharing a module and qualname, both
        skipping in setUpClass, consecutive, are two runs taking two skip
        records, so a later occurrence of the first class, dropped by its
        helper's setUpModule skipping on the second call, has no record
        left and the reconciliation refuses (in the earlier repository,
        split by strclass name the two were one run, the leftover record
        counted the dropped occurrence, notStarted=4, and the run
        passed). The module's own counts: loaded 5; testsRun=1,
        notStarted=3."""
        code, _out, err = self._run_gate_with({
            "helper_factoryskip.py": HELPER_FACTORY_SKIP,
            "test_aa_dropped.py": DROPPED_AFTER_SAME_NAME_SKIPS_MODULE,
        })
        self.assertEqual(code, 2, err)
        self.assertIn("OK (skipped=4)", err)
        self.assertIn("testsRun=1 plus notStarted=3", err)
        refusal = [line for line in err.splitlines()
                   if line.startswith("REFUSED: ")]
        self.assertEqual(len(refusal), 1, err)
        self.assertIn("does not equal the per-module total 5", refusal[0])

    def test_main_refuses_dropped_occurrence_after_cleanup_skip(
            self) -> None:
        """A class whose class cleanup and setUpClass both raise SkipTest
        gives two records under one setUpClass holder from one run; one
        run consumes at most one of them, so a later occurrence of the
        class, dropped by its helper's setUpModule skipping on the second
        call, has no record left and the reconciliation refuses (in the
        earlier repository the spare record covered the dropped
        occurrence, notStarted=3, and the run passed). The module's own
        counts: loaded 4; testsRun=1, notStarted=2."""
        code, _out, err = self._run_gate_with({
            "helper_cleanupskip.py": HELPER_CLEANUP_SKIP,
            "test_aa_dropped.py": DROPPED_AFTER_CLEANUP_SKIP_MODULE,
        })
        self.assertEqual(code, 2, err)
        self.assertIn("OK (skipped=4)", err)
        self.assertIn("testsRun=1 plus notStarted=2", err)
        refusal = [line for line in err.splitlines()
                   if line.startswith("REFUSED: ")]
        self.assertEqual(len(refusal), 1, err)
        self.assertIn("does not equal the per-module total 4", refusal[0])

    def test_main_green_with_class_cleanup_skips(self) -> None:
        """A class cleanup that raises SkipTest while setUpClass succeeds
        (recorded under a tearDownClass holder, not counted) and a class
        whose setUpClass and cleanup both skip (two records from its one
        run, accounting for its one occurrence) are a run unittest
        reports OK, and the gate does not refuse it. Loaded 2 + 1;
        testsRun=2, notStarted=1."""
        code, _out, err = self._run_gate_with({
            "test_aa_cleanupskip.py": CLEANUP_SKIP_MODULE,
        })
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("OK (skipped=3)", err)
        self.assertIn("testsRun=2 notStarted=1", err)

    def test_main_green_with_cleanup_skips_around_starts(self) -> None:
        """Own, C, Own, C, where C's setUpClass and two class cleanups
        raise SkipTest: both of C's runs follow Own, so their records
        share holder and _previousTestClass, and only Own's start between
        them separates the runs; each run counts one record (in the
        earlier repository the reset in startTest was untested). Loaded
        4 + 1; testsRun=3, notStarted=2."""
        code, _out, err = self._run_gate_with({
            "test_aa_aroundstarts.py": CLEANUP_SKIPS_AROUND_STARTS_MODULE,
        })
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("OK (skipped=6)", err)
        self.assertIn("testsRun=3 notStarted=2", err)

    def test_main_refuses_absent_previous_test_class(self) -> None:
        """A setUpClass skip record arriving while the result has no
        _previousTestClass attribute at all is refused, naming the
        attribute and the Python version, rather than grouped as if the
        attribute were None (in the earlier repository, getattr's
        default turned an input that cannot answer into an answer). Read
        as None, the run is green: loaded 2 + 1, testsRun=2,
        notStarted=1."""
        code, _out, err = self._run_gate_with({
            "test_aa_hidden.py": HIDDEN_PREVIOUS_CLASS_MODULE,
        })
        self.assertEqual(code, 2, err)
        refusal = [line for line in err.splitlines()
                   if line.startswith("REFUSED: ")]
        self.assertEqual(len(refusal), 1, err)
        self.assertIn("_previousTestClass", refusal[0])
        self.assertIn("Python %d.%d.%d" % sys.version_info[:3], refusal[0])
        self.assertNotIn(_SENTINEL_PREFIX, err)

    def test_main_reads_class_skip_flag_from_dunder_class(self) -> None:
        """The class skip flag is read from test.__class__, as unittest
        reads it: a __class__ property hiding a skip-decorated class
        behind a plain type is skipped by unittest and is not a credited
        start, and a skip flag on the type alone, behind a __class__
        naming a plain class, does not stop unittest running the test,
        which is credited."""
        with self.subTest(label="dunder_class_hides_skipped_class"):
            code, _out, err = self._run_gate_with({
                "test_aa_disguised.py": CLASS_PROPERTY_HIDES_SKIP_MODULE,
            })
            self.assertEqual(code, 2, err)
            self.assertIn("OK (skipped=1)", err)
            self.assertRegex(
                err, r"(?m)^REFUSED: .claude/skills/corpus-management/tests/test_aa_disguised\.py: 1 loaded, "
                r"0 credited starts \(")
            self.assertNotIn(".claude/skills/corpus-management/tests/test_zz_ok.py", err)
        with self.subTest(label="skip_flag_on_type_only"):
            code, _out, err = self._run_gate_with({
                "test_aa_typeflag.py": CLASS_PROPERTY_HIDES_PLAIN_MODULE,
            })
            self.assertEqual(code, 0, err)
            self.assertNotIn("REFUSED", err)
            self.assertIn("testsRun=2 notStarted=0", err)

    def test_main_credits_case_inside_base_test_suite(self) -> None:
        """A load_tests returning unittest.suite.BaseTestSuite([case]) is
        credited: flatten descends into any BaseTestSuite (with flatten
        limited to unittest.TestSuite the case is never matched and the
        module is refused)."""
        code, _out, err = self._run_gate_with({
            "test_aa_basesuite.py": BASE_TEST_SUITE_MODULE,
        })
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("testsRun=2 notStarted=0", err)

    def test_driver_never_credits_a_freed_case_id(self) -> None:
        """Every flattened case stays alive until the run ends, so a
        fresh case object started later cannot take a freed case's id
        and credit its module. A module's cases and the starts are now in
        one process each, so this holds the module whose only test a
        setUpModule SkipTest stopped (refused by name, with no start
        credited) beside one whose test starts 20000 probes of its own
        (refused for the starts its loaded count does not hold)."""
        code, _out, err = self._run_gate_with({
            "test_ab_modskip.py": SKIPPING_MODULE_MODULE,
            "test_ac_dynamic.py": DYNAMIC_START_MODULE,
        })
        self.assertEqual(code, 2, err)
        self.assertRegex(
            err, r"(?m)^REFUSED: .claude/skills/corpus-management/tests/test_ab_modskip\.py: 1 loaded, "
            r"0 credited starts \(")
        self.assertRegex(
            err, r"(?m)^REFUSED: .claude/skills/corpus-management/tests/test_ac_dynamic\.py: "
            r"testsRun=20001 plus notStarted=0 .* total 1 \(")
        self.assertNotIn(_SENTINEL_PREFIX, err)

    def _assert_refusal_names_no_cause(self, err: str) -> None:
        """The zero-credited refusal states what the gate observed, not a
        cause it cannot know."""
        for line in err.splitlines():
            if "credited starts" in line:
                for cause in ("SkipTest", "setUpModule", "setUpClass",
                              "none of"):
                    self.assertNotIn(cause, line)

    def _run_gate_with(self, files: dict[str, str],
                       root_files: dict[str, str] | None = None):
        """The real gate on a synthetic tree holding a passing
        .claude/skills/corpus-management/tests/test_zz_ok.py plus ``files`` (.claude/skills/corpus-management/tests/-relative name: body)
        and ``root_files`` (repository-root-relative name: body)."""
        runner = self._runner()
        root = self._tmp_repo(["test_zz_ok.py"])
        for rel, body in files.items():
            (root / "tests" / rel).write_text(body)
        for rel, body in (root_files or {}).items():
            (root / rel).write_text(body)
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            return self._call_main(runner, repo_root=root)

    def test_main_credits_tests_in_the_modules_loaded_suite(self) -> None:
        """A started test is credited to the module whose loaded suite
        contains it, whatever type holds it (in the earlier repository,
        defining-code crediting refused several of these with unittest's
        OK): a FunctionTestCase wrapping the module's own function, one
        wrapping a functools.partial, a DocTestSuite of the module
        itself, a DocTestSuite of a library module outside .claude/skills/corpus-management/tests/, a
        DocFileSuite found through a package, a class built by a factory
        in a helper module outside the run list, and a test object of no
        known case type."""
        cases = (
            ("function_test_case",
             {"test_aa_function.py": FUNCTION_TEST_CASE_MODULE}, {},
             "testsRun=2 notStarted=0"),
            ("functools_partial",
             {"test_aa_partial.py": PARTIAL_MODULE}, {},
             "testsRun=2 notStarted=0"),
            ("doctest_suite_own_module",
             {"test_aa_doctest.py": DOCTEST_SUITE_MODULE}, {},
             "testsRun=2 notStarted=0"),
            ("doctest_suite_library_module",
             {"test_aa_doclib.py": DOCTEST_LIBRARY_MODULE},
             {"doctest_library.py": DOCTEST_LIBRARY},
             "testsRun=2 notStarted=0"),
            ("docfile_suite_package",
             {"test_aa_docfile.py": DOCFILE_SUITE_MODULE,
              "docfile_example.txt": DOCFILE_TEXT}, {},
             "testsRun=2 notStarted=0"),
            ("helper_factory_class",
             {"helper_factory.py": HELPER_FACTORY,
              "test_aa_factory.py": HELPER_FACTORY_MODULE}, {},
             "testsRun=2 notStarted=0"),
            ("unknown_case_type",
             {"helper_probe.py": HELPER_PROBE,
              "test_aa_probe.py": UNKNOWN_CASE_TYPE_MODULE}, {},
             "testsRun=2 notStarted=0"),
        )
        for label, files, root_files, counts in cases:
            with self.subTest(label=label):
                code, _out, err = self._run_gate_with(files, root_files)
                self.assertEqual(code, 0, err)
                self.assertNotIn("REFUSED", err)
                self.assertIn(counts, err)
                self.assertIn(_SENTINEL_PREFIX, err)

    def test_main_refuses_helper_setupmodule_skip_by_reconciliation(
            self) -> None:
        """A SkipTest in the setUpModule of a helper outside the run list
        keeps its imported class from starting; the handed module still
        has a credited start, so the supervisor's reconciliation of that
        module refuses it, and its message names only the setUpClass
        holders that notStarted counts."""
        code, _out, err = self._run_gate_with({
            "helper_moduleskip.py": HELPER_MODULE_SKIP,
            "test_aa_helperskip.py": HELPER_MODULE_SKIP_IMPORTING_MODULE,
        })
        self.assertEqual(code, 2, err)
        self.assertIn("OK (skipped=1)", err)
        self.assertIn("testsRun=1 plus notStarted=0", err)
        refusal = [line for line in err.splitlines()
                   if line.startswith("REFUSED: ")]
        self.assertEqual(len(refusal), 1, err)
        self.assertIn("notStarted=0", refusal[0])
        self.assertIn("setUpModule SkipTest", refusal[0])
        self.assertIn("are not counted", refusal[0])

    def test_main_green_with_decorator_skipped_class_beside_running_class(
            self) -> None:
        """Control for the class-decorator rule: a decorator-skipped
        class does not refuse a module that starts a test of another
        class it defines. The decorated class's test still reaches
        startTest, so testsRun counts it and notStarted stays 0. Loaded:
        2 + 1 = 3; testsRun=3."""
        runner = self._runner()
        root = self._tmp_repo(["test_zz_ok.py"])
        (root / "tests" / "test_aa_decorated.py").write_text(
            DECORATOR_SKIPPED_BESIDE_RUNNING_MODULE)
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            code, _out, err = self._call_main(runner, repo_root=root)
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)
        self.assertIn("OK (skipped=1)", err)
        self.assertIn("testsRun=3 notStarted=0", err)

    def test_main_forwards_failure_when_fixture_errors(self) -> None:
        """A setUpModule, or a module's only setUpClass, that raises an
        error (not SkipTest) fails the run on unittest's own terms: the
        exit stays unittest's 1 and no zero-started refusal names a
        SkipTest cause the run did not have (in the earlier repository,
        before this the run printed that refusal and exited 2)."""
        runner = self._runner()
        cases = (
            ("setupmodule_runtimeerror", ERRORING_SETUPMODULE_MODULE,
             "module fixture broke"),
            ("setupclass_runtimeerror", ERRORING_SETUPCLASS_MODULE,
             "class fixture broke"),
        )
        for label, body, message in cases:
            with self.subTest(label=label):
                root = self._tmp_repo(["test_zz_ok.py"])
                (root / "tests" / "test_aa_errors.py").write_text(body)
                with mock.patch.dict(os.environ, _minimal_environ(),
                                     clear=True):
                    code, _out, err = self._call_main(runner, repo_root=root)
                self.assertEqual(code, 1, err)
                self.assertIn("FAILED (errors=1)", err)
                self.assertIn(message, err)
                self.assertNotIn("REFUSED", err)
                self.assertIn("wasSuccessful=False", err)

    def test_main_refuses_module_that_defines_no_tests(self) -> None:
        """A module that imports cleanly but defines no tests is refused
        with a message naming it, beside a module that runs. The
        driver's pre-run zero-test-cases check names it first; the
        post-run zero-started check names it too when that pre-run check
        is absent, so either layer alone keeps this refusal naming the
        file (the parent's sentinel check would still refuse, but
        without naming the module)."""
        runner = self._runner()
        root = self._tmp_repo(["test_zz_ok.py"])
        (root / "tests" / "test_aa_notests.py").write_text(
            "import unittest\n\n\n"
            "class NotATestCase:\n"
            "    def test_looks_like_a_test(self):\n"
            "        pass\n")
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            code, _out, err = self._call_main(runner, repo_root=root)
        self.assertEqual(code, 2, err)
        self.assertRegex(err, r"(?m)^REFUSED: .*.claude/skills/corpus-management/tests/test_aa_notests\.py")
        self.assertNotIn(".claude/skills/corpus-management/tests/test_zz_ok.py", err)

    def test_main_passing_output_forwards_unittest_output(self) -> None:
        """The passing output contract: stdout is the module list alone;
        stderr is, for each module in turn, unittest's own output for that
        module, unchanged, then the whole run's total, the skipped-test lines
        (SkipReportTests) and the sentinel as the last line. Compared, up to
        those lines, against a direct `python -m unittest` run of each module
        of the same tree, with only the elapsed time normalised."""
        root = self._tmp_repo(["test_a.py", "test_b.py"],
                              body=PASSING_WITH_SKIP_MODULE)
        wrapper = (
            "import runpy, sys\n"
            "from pathlib import Path\n"
            "ns = runpy.run_path(sys.argv[1])\n"
            "sys.exit(ns['main'](repo_root=Path(sys.argv[2])))\n")
        gate = subprocess.run(
            [sys.executable, "-c", wrapper, str(RUNNER_PATH), str(root)],
            capture_output=True, env=_minimal_environ(), timeout=120)
        direct = []
        for name in ("tests.test_a", "tests.test_b"):
            result = subprocess.run(
                [sys.executable, "-m", "unittest", name],
                cwd=str(root), capture_output=True, env=_minimal_environ(),
                timeout=120)
            self.assertEqual(result.returncode, 0, result.stderr[-500:])
            direct.append(result.stderr.decode("utf-8", "replace"))
        gate_err = gate.stderr.decode("utf-8", "replace")
        self.assertEqual(gate.returncode, 0, gate_err[-500:])
        self.assertEqual(
            gate.stdout.decode("utf-8", "replace"),
            "Running test modules:\n  tests.test_a\n  tests.test_b\n")
        body, _, last = gate_err.rstrip("\n").rpartition("\n")
        self.assertRegex(
            last,
            r"^REGRESSION-GATE-RESULT [0-9a-f]{32} testsRun=4 notStarted=0 "
            r"wasSuccessful=True tests\.test_a=2 tests\.test_b=2$")

        def normalise(text):
            return re.sub(r" in \d+\.\d+s", " in Ts", text)

        self.assertEqual(
            normalise(body.partition("\nNOTE: skipped tests: 2 (suite ")[0] + "\n"),
            normalise("".join(direct))
            + "\nRan 4 tests in Ts\n\nOK (skipped=2)\n")
        self.assertIn("OK (skipped=1)", body)

    def test_main_refuses_setup_systemexit_with_spoofed_summary(self) -> None:
        """A green summary written by a test (standing in for a grandchild
        that inherits stderr) followed by a SystemExit(0) escaping from
        setUpClass cannot pass as green: the sentinel never appears, so
        the run is refused."""
        runner = self._runner()
        root = self._tmp_repo(["test_aa_spoof.py"])
        (root / "tests" / "test_aa_spoof.py").write_text(
            "import os\n"
            "import unittest\n\n\n"
            "class SpoofTests(unittest.TestCase):\n"
            "    def test_writes_summary(self):\n"
            "        os.write(2, b'Ran 1 test in 0.000s\\n\\nOK\\n')\n")
        (root / "tests" / "test_zz_exit.py").write_text(
            "import unittest\n\n\n"
            "class ExitTests(unittest.TestCase):\n"
            "    @classmethod\n"
            "    def setUpClass(cls):\n"
            "        raise SystemExit(0)\n\n"
            "    def test_never_runs(self):\n"
            "        self.fail('must be reached or refused')\n")
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            code, _out, err = self._call_main(runner, repo_root=root)
        self.assertEqual(code, 2, err)
        self.assertIn("REFUSED", err)
        self.assertIn("sentinel", err)

    def test_main_prints_refused_on_its_own_line(self) -> None:
        """A refusal after the child never rides the child's unterminated
        progress-dot line: it always starts at a line start."""
        runner = self._runner()
        fake = _FakePopen(summary=b"....", sentinel=False)
        code, _out, err = self._call_main(runner, popen=fake)
        self.assertEqual(code, 2)
        self.assertNotIn(".REFUSED", err)
        self.assertRegex(err, r"(?m)^REFUSED: ")

    def test_main_flushes_stdout_before_child(self) -> None:
        """With stdout a pipe, the module list is flushed before the child
        starts, so it precedes the child's output instead of appearing
        after the whole run."""
        root = self._tmp_repo(["test_a.py", "test_b.py"])
        wrapper = (
            "import runpy, sys\n"
            "from pathlib import Path\n"
            "ns = runpy.run_path(sys.argv[1])\n"
            "sys.exit(ns['main'](repo_root=Path(sys.argv[2])))\n")
        result = subprocess.run(
            [sys.executable, "-c", wrapper, str(RUNNER_PATH), str(root)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            env=_minimal_environ(), timeout=120)
        text = result.stdout.decode("utf-8", "replace")
        self.assertEqual(result.returncode, 0, text[-500:])
        self.assertIn("Running test modules:", text)
        self.assertIn("Ran 2 tests", text)
        self.assertLess(text.index("Running test modules:"),
                        text.index("Ran 2 tests"),
                        "the module list must be flushed before the child "
                        "writes its output")

    # Every refusal the runner can make; BOTH documentation surfaces
    # (.claude/skills/corpus-management/tests/README.md and .claude/skills/corpus-management/tools/README.md) must list each of them, so
    # neither can drift stale again.
    _README_REFUSAL_NEEDLES = (
        "does not match",   # run-list / driver-argv mismatch
        "nested",           # nested test file
        "symlink",          # symlinked subdirectory
        "cannot inspect",   # unreadable subdirectory
        "package directory",
        "no `.claude/skills/corpus-management/tests/test_*.py` files",
        "cannot be imported",
        "zero test cases",
        "Ran N tests",
        "sentinel",
        "nonce",
        "stdin",            # nonce delivery channel
        "notStarted",       # class/module-level skip accounting
        "0 credited starts",  # module with no credited start
        "cannot be paired",  # unittest.main load not paired with modules
        "missing from the loaded suite",  # a test load_tests dropped
        "never started",    # a loaded test that never started
        "test file changed while modules load",
        "missing or invalid ready line or module result",
        "exit status that disagrees with the module's own result",
        "invalid unit list",  # shard mode
    )

    # The key phrase of each crediting residual, of the pairing-check
    # wording and of the per-run notStarted rule, with its stretch limit
    # and the discarding of one run's further records; the runner
    # docstring and both READMEs must carry every one.
    _RESIDUAL_PHRASES = (
        # the pairing check compares counts, not identity
        "compares case counts per suite, not case identity",
        # a test starting another loaded case can move the match
        "itself starts another loaded case object",
        "can move the match",
        # reordering suites, in run or __iter__, can be falsely refused
        "a suite that reorders its cases, in its own run or its __iter__, "
        "passes the start rule but is outside what crediting can account "
        "for",
        "flattened order",
        "a module whose reordering suite holds a setUpClass-skipped class "
        "can be falsely refused",
        # the start rule refuses the rest in a plain run
        "a suite that drops or substitutes a test, and a test object that "
        "runs inner cases but never starts itself, are refused",
        # the pairing check itself: a different count fails it
        "returns a different case count on a second load fails this",
        # borrowing another module's TestCase classes earns credit
        "earns credit for their started tests (borrowing",
        # individually skipped tests are credited starts
        "a skip decorator on the test method, or self.skipTest inside "
        "the test or its setUp) is a credited start",
        "a module whose every test is skipped individually is not "
        "refused",
        # a partially hollowed module is refused
        "a partially hollowed module (a load_tests that returns some but "
        "not all of a module's tests) is refused",
        # an edit during the load phase refuses the run, a later one not
        "in the first seconds of a run refuses the run",
        # the known, open residuals (their pins hold known_residual)
        "A module can forge its own result, but can no longer forge a "
        "sibling's through __main__",
        "compares type and method name, not the code",
        "A module that is being imported can change what a later sibling "
        "loads",
        "a bytecode cache, a file in a tests/ subdirectory, or a change "
        "made and undone between two checks",
        "Deliberately hostile code running as the same user can also "
        "attack other processes directly",
        # notStarted: one skip record per run of one class object
        "setUpClass once per run of consecutive cases of the same class "
        "object",
        "two classes sharing a module and qualname are two runs",
        "one skip record never covers two runs",
        # the stretch limit: records since the previous matched start
        "since the previous matched start",
        "arrived in that stretch",
        # a class cleanup's skip gives one run a second record, so the
        # rule is worded as at most one counted record per run; this
        # phrase replaced the old "never yields two records" clause in
        # place, so restoring that clause drops it and fails here, and
        # no negative check on the old words is kept, since in the
        # earlier repository such a check also fired on a correction
        # quoting them; the phrase is anchored to the preceding clause
        # and its colon, so a negation inserted between them, as "It is
        # false that one run contributes ...", fails here
        "one skip record never covers two runs; one run contributes at "
        "most one counted record:",
        "recorded under the same setUpClass name",
        "not credited to a later run",
        # "back to back" defined as the code applies it
        "arriving back to back (no start and no other skip record in "
        "between) with the same holder and the same _previousTestClass",
        # the rule relies on a private unittest attribute
        "depends on unittest's private _previousTestClass attribute and "
        "its set-up order",
        "read in CPython 3.14 and 3.11 suite.py",
        "a change there could misgroup records",
        # an absent attribute is refused, not read as None
        "has no _previousTestClass attribute at all as a setUpClass skip "
        "record arrives, the run is refused (exit 2, naming "
        "_previousTestClass and the Python version), never grouped by a "
        "default",
    )

    def test_docs_state_crediting_residuals_in_agreement(self) -> None:
        """The runner docstring and both READMEs state every crediting
        residual, the pairing-check wording and the per-run notStarted
        rule in the same words (markup and line breaks aside). The
        one-run rule is pinned by its positive phrase alone (in the
        earlier repository, a negative check on the old wording failed a
        correction that quoted it), anchored to the clause before it.
        The pairing-check wording is also pinned by its positive phrase
        alone, with no negative check on "different suite on a second
        load", for the same reason. Every check here is an assertIn, so
        these wording checks establish only that the listed text is
        present; they cannot detect added text that contradicts it,
        before, after or elsewhere on a surface (in the earlier
        repository, a negation placed before the anchored clause and a
        "correction" sentence appended after it both passed)."""
        surfaces = {"runner docstring": self._runner()["__doc__"] or ""}
        for rel in (".claude/skills/corpus-management/tools/README.md", ".claude/skills/corpus-management/tests/README.md"):
            surfaces[rel] = (REPO_ROOT / rel).read_text(encoding="utf-8")
        for label, text in surfaces.items():
            flat = " ".join(text.replace("`", "").split())
            for phrase in self._RESIDUAL_PHRASES:
                with self.subTest(surface=label, phrase=phrase):
                    self.assertIn(phrase, flat)

    def test_readme_documents_complete_regression_command(self) -> None:
        """.claude/skills/corpus-management/tests/README.md names the runner as the complete regression
        command, labels the direct module command's narrower scope, and
        lists every refusal the runner can make."""
        text = (SUITE_ROOT / "tests" / "README.md").read_text(encoding="utf-8")
        self.assertIn("python3 .claude/skills/corpus-management/tools/run-linter-regression.py", text)
        self.assertIn("complete regression command", text)
        self.assertIn("narrower scope", text)
        for refusal in self._README_REFUSAL_NEEDLES:
            self.assertIn(refusal, text,
                          ".claude/skills/corpus-management/tests/README.md must list the %r refusal"
                          % refusal)

    def test_tools_readme_documents_runner_refusals(self) -> None:
        """.claude/skills/corpus-management/tools/README.md's gate-36 description stays in line with
        .claude/skills/corpus-management/tests/README.md: every refusal listed on both surfaces (in the
        earlier repository, .claude/skills/corpus-management/tools/README.md was the stale surface)."""
        text = (SUITE_ROOT / "tools" / "README.md").read_text(encoding="utf-8")
        for refusal in self._README_REFUSAL_NEEDLES:
            self.assertIn(refusal, text,
                          ".claude/skills/corpus-management/tools/README.md must list the %r refusal"
                          % refusal)

    def test_linters_module_is_on_disk(self) -> None:
        """.claude/skills/corpus-management/tests/test_linters.py hosts most other guards (including the
        runner's sha256 inventory pin and the reciprocal executed-argv
        check); its outright deletion must fail here, in a module whose
        presence does not depend on it."""
        self.assertTrue((SUITE_ROOT / "tests" / "test_linters.py").is_file())


class RegressionGateShardTests(unittest.TestCase):
    """Gate 36 shard mode: the selection deterministically and exactly
    partitions the test list, a missing, duplicated, unknown or empty
    selection refuses, the shard child runs its slice with the gate's
    refusal posture, and the CLI refuses malformed shard arguments. The
    flip-table tests are marked in their docstrings: each fails when its
    change is reverted or its check is weakened."""

    SHARD_COUNT = 6
    WEIGHTS = '{\n  "schema": 1,\n  "units": {}\n}\n'

    def _runner(self):
        return runpy.run_path(str(RUNNER_PATH))

    def _call(self, func, **kwargs):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = func(**kwargs)
        return code, out.getvalue(), err.getvalue()

    def _tmp_repo(self, test_files, body: str = PASSING_MODULE,
                  weights: str | None = None):
        root = Path(tempfile.mkdtemp(prefix="gate36-shard-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        (root / "tests").mkdir()
        (root / "tests" / "__init__.py").write_text("")
        for rel in test_files:
            (root / "tests" / rel).write_text(body)
        if weights is not None:
            (root / "tests" / "regression-shard-weights.json").write_text(weights)
        return root

    def _real_unit_keys(self, runner) -> list[str]:
        """The real repository's unit keys, from its loaded suites."""
        import importlib
        # A direct `python3 .claude/skills/corpus-management/tests/test_regression_gate.py` run has .claude/skills/corpus-management/tests/ as
        # sys.path[0]; the gate itself imports from the repository root.
        if str(SUITE_ROOT) not in sys.path:
            sys.path.insert(0, str(SUITE_ROOT))
        keys: list[str] = []
        for name in runner["discover_test_modules"](SUITE_ROOT):
            importlib.import_module(name)
            suite = unittest.defaultTestLoader.loadTestsFromName(name)
            cases = []
            stack = [suite]
            while stack:
                item = stack.pop(0)
                if isinstance(item, unittest.suite.BaseTestSuite):
                    stack[0:0] = list(item)
                else:
                    cases.append(item)
            for key, _first, _last in runner["compute_units"](name, cases):
                keys.append(key)
        return keys

    def test_partition_complete_and_disjoint_over_real_test_list(self) -> None:
        """FLIP TABLE: the shard partition is complete and disjoint over
        the real test list. Fails when the committed weights file is
        unreadable, when the selection stops being a partition of the
        real suite's units, or when the partition check is weakened."""
        runner = self._runner()
        weights = runner["load_shard_weights"](
            SUITE_ROOT / "tests" / "regression-shard-weights.json")
        keys = self._real_unit_keys(runner)
        self.assertGreaterEqual(len(keys), self.SHARD_COUNT)
        selection = runner["shard_selection"](keys, weights, self.SHARD_COUNT)
        self.assertIsNone(
            runner["partition_refusal"](selection, keys, self.SHARD_COUNT))
        union: list[str] = []
        for number in range(1, self.SHARD_COUNT + 1):
            self.assertTrue(selection[number],
                            "shard %d selects zero units" % number)
            union.extend(selection[number])
        self.assertEqual(sorted(union), sorted(keys))
        self.assertEqual(len(union), len(set(union)))
        again = runner["shard_selection"](keys, weights, self.SHARD_COUNT)
        self.assertEqual(selection, again, "selection must be deterministic")

    def test_missing_duplicated_unknown_or_empty_selection_refuses(self) -> None:
        """FLIP TABLE: a missing or duplicated test fails, and so does an
        empty shard and an unknown selected unit. Exercises the same
        partition_refusal the shard driver and --verify-shards gate on."""
        runner = self._runner()
        keys = ["tests.test_a:A#0", "tests.test_a:B#0", "tests.test_b:C#0",
                "tests.test_b:D#0"]
        good = runner["shard_selection"](keys, {}, 2)
        self.assertIsNone(runner["partition_refusal"](good, keys, 2))
        missing = {n: list(v) for n, v in good.items()}
        missing[1] = [keys[0], keys[1]]
        missing[2] = [keys[2]]
        self.assertIn("no shard selects",
                      runner["partition_refusal"](missing, keys, 2) or "")
        duplicated = {n: list(v) for n, v in good.items()}
        duplicated[2] = duplicated[2] + [duplicated[1][0]]
        self.assertIn("selected by shard",
                      runner["partition_refusal"](duplicated, keys, 2) or "")
        empty = {1: list(keys), 2: []}
        self.assertIn("selects zero units",
                      runner["partition_refusal"](empty, keys, 2) or "")
        unknown = {n: list(v) for n, v in good.items()}
        unknown[1] = unknown[1] + ["tests.test_x:Ghost#0"]
        self.assertIn("do not hold",
                      runner["partition_refusal"](unknown, keys, 2) or "")
        wrong_shards = {1: list(keys)}
        self.assertIn("not exactly 1..2",
                      runner["partition_refusal"](wrong_shards, keys, 2) or "")

    def test_compute_units_agrees_with_the_measure_tool(self) -> None:
        """The unit definition is the measure tool's: the two
        compute_units implementations give identical units, so the
        committed weights key the same units the shards select."""
        import importlib.util
        runner = self._runner()
        spec = importlib.util.spec_from_file_location(
            "_measure_tool", str(SUITE_ROOT / "tools" /
                                 "measure-regression-timings.py"))
        measure = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(measure)

        class AlphaTests(unittest.TestCase):
            def test_one(self):
                pass

            def test_two(self):
                pass

        class BetaTests(unittest.TestCase):
            def test_three(self):
                pass

        class BareCase:
            def run(self, result=None):
                pass

            def countTestCases(self):
                return 1

        twin_a = type("TwinTests", (unittest.TestCase,),
                      {"test_t": lambda self: None})
        twin_b = type("TwinTests", (unittest.TestCase,),
                      {"test_t": lambda self: None})
        fixtures = (
            [AlphaTests("test_one"), AlphaTests("test_two"),
             BetaTests("test_three"), AlphaTests("test_one")],
            [twin_a("test_t"), twin_b("test_t")],
            [BareCase(), BareCase(), AlphaTests("test_one")],
            [],
        )
        for cases in fixtures:
            with self.subTest(cases=len(cases)):
                self.assertEqual(runner["compute_units"]("tests.m", cases),
                                 measure.compute_units("tests.m", cases))

    def test_shards_run_their_slices_end_to_end(self) -> None:
        """Two modules, two shards, the real child driver: each shard is
        green, together they run every test exactly once, and the
        sentinel carries the shard and the counts."""
        runner = self._runner()
        root = self._tmp_repo(["test_aa_one.py", "test_bb_two.py"],
                              weights=self.WEIGHTS)
        ran_total = 0
        credited_totals = {"tests.test_aa_one": 0, "tests.test_bb_two": 0}
        digests = []
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            for index in (1, 2):
                code, _out, err = self._call(runner["shard_main"], index=index,
                                             count=2, repo_root=root)
                self.assertEqual(code, 0, err)
                self.assertIn("REGRESSION-SHARD-RESULT", err)
                self.assertIn("shard=%d/2" % index, err)
                match = re.search(r"Ran (\d+) test", err)
                self.assertIsNotNone(match, err)
                ran_total += int(match.group(1))
                # FLIP TABLE: the sentinel carries the shard's per-module
                # credited-start counts for EVERY module, zero included, so
                # the reconcile step can sum them across shards.
                # The captured stream can carry the test process's own
                # warnings after the child's output; the sentinel is the
                # last CHILD line, selected by its prefix here.
                sentinel = [line for line in err.splitlines()
                            if line.startswith("REGRESSION-SHARD-RESULT ")][-1]
                counts = runner["_shard_sentinel_counts"](sentinel)
                self.assertEqual(sorted(counts), sorted(credited_totals))
                for name, count in counts.items():
                    credited_totals[name] += count
                digests.append(runner["_shard_sentinel_digests"](sentinel))
        self.assertEqual(ran_total, 2, "the two shards together run exactly "
                                       "the suite's tests")
        # FLIP TABLE (unit-set digests): both shards publish one total
        # unit-set digest (the same discovered suite) and differing
        # selected-unit digests (their own slices).
        self.assertEqual(digests[0][0], digests[1][0])
        self.assertNotEqual(digests[0][1], digests[1][1])
        self.assertEqual(digests[0][0], runner["unit_set_digest"](
            ["tests.test_aa_one:PassingTests#0",
             "tests.test_bb_two:PassingTests#0"]))
        self.assertEqual(credited_totals,
                         {"tests.test_aa_one": 1, "tests.test_bb_two": 1},
                         "each module's credited starts, summed across the "
                         "shards, match the serial run's")

    def test_shard_main_publishes_credited_output_in_ci(self) -> None:
        """FLIP TABLE: with GITHUB_OUTPUT set (a GitHub Actions step),
        shard_main appends the validated per-module credited-start counts
        as a block-style `credited` output; an unwritable GITHUB_OUTPUT
        is a refusal, never a silent loss."""
        runner = self._runner()
        root = self._tmp_repo(["test_aa_one.py", "test_bb_two.py"],
                              weights=self.WEIGHTS)
        gh_output = root / "github-output.txt"
        env = dict(_minimal_environ(), GITHUB_OUTPUT=str(gh_output))
        with mock.patch.dict(os.environ, env, clear=True):
            code, _out, err = self._call(runner["shard_main"], index=1,
                                         count=2, repo_root=root)
        self.assertEqual(code, 0, err)
        text = gh_output.read_text(encoding="utf-8")
        lines = text.splitlines()
        # FLIP TABLE (unit-set digests): the two single-line digest outputs
        # come first, then the credited heredoc.
        self.assertRegex(lines[0], r"^units_sha256=[0-9a-f]{64}$")
        self.assertRegex(lines[1], r"^selected_sha256=[0-9a-f]{64}$")
        lines = lines[2:]
        self.assertRegex(lines[0], r"^credited<<\S+$")
        self.assertEqual(lines[-1], lines[0].partition("<<")[2],
                         "the heredoc closes with its own delimiter")
        parsed = {}
        for line in lines[1:-1]:
            name, _, value = line.partition(": ")
            parsed[name] = int(value)
        self.assertEqual(sorted(parsed),
                         ["tests.test_aa_one", "tests.test_bb_two"])
        self.assertEqual(sum(parsed.values()), 1,
                         "one shard of the two-test suite credits one start")
        unwritable = root / "no-such-dir" / "out.txt"
        env = dict(_minimal_environ(), GITHUB_OUTPUT=str(unwritable))
        with mock.patch.dict(os.environ, env, clear=True):
            code, _out, err = self._call(runner["shard_main"], index=1,
                                         count=2, repo_root=root)
        self.assertEqual(code, 2, err)
        self.assertIn("GITHUB_OUTPUT", err)

    def test_failing_test_fails_its_shard_alone(self) -> None:
        """A failing module turns exactly its own shard red (exit 1);
        the other shard stays green, so the aggregate's needs, not a
        green shard, carry the failure."""
        runner = self._runner()
        root = self._tmp_repo(["test_aa_one.py"], weights=self.WEIGHTS)
        (root / "tests" / "test_bb_two.py").write_text(FAILING_MODULE)
        codes = {}
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            for index in (1, 2):
                code, _out, err = self._call(runner["shard_main"], index=index,
                                             count=2, repo_root=root)
                codes[index] = code
        self.assertEqual(sorted(codes.values()), [0, 1], codes)

    def test_verify_shards_checks_the_partition_without_running(self) -> None:
        """--verify-shards reports the selection and runs no test."""
        runner = self._runner()
        root = self._tmp_repo(["test_aa_one.py", "test_bb_two.py"],
                              weights=self.WEIGHTS)
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            code, _out, err = self._call(runner["verify_shards_main"],
                                         count=2, repo_root=root)
        self.assertEqual(code, 0, err)
        self.assertIn("REGRESSION-SHARD-SELECTION", err)
        self.assertNotIn("Ran ", err)

    def test_missing_or_malformed_weights_refuse(self) -> None:
        """Shard and verify modes fail closed on balance data they
        cannot read; the plain run never reads it."""
        runner = self._runner()
        for weights in (None, "{not json", '{"schema": 2, "units": {}}',
                        '{"schema": 1, "units": {"a": -1}}'):
            with self.subTest(weights=weights):
                root = self._tmp_repo(["test_aa_one.py"], weights=weights)
                with mock.patch.dict(os.environ, _minimal_environ(),
                                     clear=True):
                    code, _out, err = self._call(runner["shard_main"],
                                                 index=1, count=1,
                                                 repo_root=root)
                self.assertEqual(code, 2, err)
                self.assertIn("REFUSED", err)
                self.assertIn("weights", err)

    def test_driver_refuses_a_selection_that_drops_a_unit(self) -> None:
        """FLIP TABLE wiring: the child gates its run on
        partition_refusal. A tool whose selection silently drops a unit
        is refused by the driver itself (exit 2), so a selection defect
        cannot pass by reaching the runner."""
        runner = self._runner()
        root = self._tmp_repo(["test_aa_one.py", "test_bb_two.py"],
                              weights=self.WEIGHTS)
        bad_tool = root / "bad_tool.py"
        bad_tool.write_text(
            "import importlib.util\n"
            "spec = importlib.util.spec_from_file_location('real', %r)\n"
            "real = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(real)\n"
            "for name in dir(real):\n"
            "    if not name.startswith('_'):\n"
            "        globals()[name] = getattr(real, name)\n"
            "def shard_selection(unit_keys, weights, count):\n"
            "    selection = real.shard_selection(unit_keys, weights, count)\n"
            "    for keys in selection.values():\n"
            "        if keys:\n"
            "            keys.pop()\n"
            "            break\n"
            "    return selection\n" % str(RUNNER_PATH))
        modules = ["tests.test_aa_one", "tests.test_bb_two"]
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True):
            proc = subprocess.run(
                [sys.executable, "-c", runner["_SHARD_DRIVER"], *modules,
                 "--shard-spec", "1/1", "--tool", str(bad_tool),
                 "--weights", str(root / "tests" /
                                  "regression-shard-weights.json")],
                cwd=str(root), input="0" * 32 + "\n",
                capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("no shard selects", proc.stderr)

    def test_shard_sentinel_refusals(self) -> None:
        """A shard child's green exit is believed only from a sentinel
        carrying this run's nonce, shard, reconciled counts and per-module
        credited starts naming exactly the handed modules (a sentinel
        without the credited tail, naming other modules, or whose counts
        do not sum to its credited total is refused)."""
        runner = self._runner()
        refusal = runner["_shard_sentinel_refusal"]
        nonce = "ab" * 16
        modules = ["tests.test_aa_one", "tests.test_bb_two"]
        digests = "unitset=%s selection=%s" % ("a" * 64, "b" * 64)
        good = ("REGRESSION-SHARD-RESULT %s shard=1/2 testsRun=3 "
                "notStarted=1 wasSuccessful=True selected=4 units=2 %s "
                "credited=3 tests.test_aa_one=2 tests.test_bb_two=1"
                % (nonce, digests))
        self.assertIsNone(refusal(good, nonce, 1, 2, modules))
        legacy = ("REGRESSION-SHARD-RESULT %s shard=1/2 testsRun=3 "
                  "notStarted=1 wasSuccessful=True selected=4 units=2"
                  % nonce)
        cases = (
            ("not a sentinel", nonce, 1, 2, modules),
            (legacy, nonce, 1, 2, modules),  # FLIP: no credited tail
            # FLIP (unit-set digests): no unit-list digests, or malformed.
            (good.replace(digests + " ", ""), nonce, 1, 2, modules),
            (good.replace("a" * 64, "a" * 63), nonce, 1, 2, modules),
            (good, "cd" * 16, 1, 2, modules),
            (good, nonce, 2, 2, modules),
            (good.replace("testsRun=3", "testsRun=2"), nonce, 1, 2, modules),
            (good.replace("wasSuccessful=True", "wasSuccessful=False"),
             nonce, 1, 2, modules),
            (good.replace("units=2", "units=0"), nonce, 1, 2, modules),
            # FLIP: the counts must name exactly the handed modules.
            (good, nonce, 1, 2, ["tests.test_aa_one"]),
            (good.replace("tests.test_bb_two=1", "tests.test_cc_three=1"),
             nonce, 1, 2, modules),
            # FLIP: the counts must sum to the credited total, with at
            # least one credited start, never more than testsRun.
            (good.replace("credited=3", "credited=2"), nonce, 1, 2, modules),
            (good.replace("credited=3 tests.test_aa_one=2 tests.test_bb_two=1",
                          "credited=0 tests.test_aa_one=0 tests.test_bb_two=0"),
             nonce, 1, 2, modules),
            (good.replace("credited=3", "credited=4").replace(
                "tests.test_aa_one=2", "tests.test_aa_one=3"),
             nonce, 1, 2, modules),
        )
        for last_line, want_nonce, index, count, mods in cases:
            with self.subTest(last_line=last_line[:60]):
                self.assertIsNotNone(refusal(last_line, want_nonce, index,
                                             count, mods))

    def test_cli_refuses_malformed_shard_arguments(self) -> None:
        """The CLI refuses a malformed or unknown argument (exit 2)
        before any child is spawned; only the five documented forms
        dispatch (no argument, --shard I/K, --shard I/K
        --results-record FILE, --verify-shards K and --extra-suite).
        The environment is scrubbed, so each refusal is the argument
        check's own, never the GRC_EXTRA_SUITE_ROOT rules' (ExtraSuiteRootTests
        runs this test with that variable exported). FLIP: a trailing
        argument after --results-record FILE is refused by the
        four-argument rule itself: the case supplies a valid record
        token, so a looser rule would reach shard_main (which fails
        the test here), and it asserts the malformed-form diagnostic."""
        runner = self._runner()
        for argv in (["--shard", "0/6"], ["--shard", "7/6"],
                     ["--shard", "x/6"], ["--shard", "1/0"], ["--shard"],
                     ["--verify-shards"], ["--verify-shards", "0"],
                     ["--verify-shards", "x"], ["--bogus"],
                     ["--shard", "1/6", "extra"],
                     ["--extra-suite", "extra"]):
            with self.subTest(argv=argv):
                with mock.patch.dict(os.environ, _minimal_environ(),
                                     clear=True):
                    code, _out, err = self._call(runner["cli"], argv=argv)
                self.assertEqual(code, 2, err)
                self.assertIn("REFUSED", err)
                self.assertNotIn("GRC_EXTRA_SUITE_ROOT", err)
        argv = ["--shard", "1/6", "--results-record", "f", "extra"]

        def no_shard_dispatch(*args, **kwargs):
            raise AssertionError("a malformed --results-record form "
                                 "reached shard_main: %r" % (argv,))

        with self.subTest(argv=argv):
            env = dict(_minimal_environ(),
                       GRC_REGRESSION_RECORD_TOKEN=RECORD_TOKEN)
            with mock.patch.dict(runner["cli"].__globals__,
                                 {"shard_main": no_shard_dispatch}), \
                    mock.patch.dict(os.environ, env, clear=True):
                code, _out, err = self._call(runner["cli"], argv=argv,
                                             popen=_no_child_popen)
            self.assertEqual(code, 2, err)
            self.assertIn("REFUSED: --results-record is accepted only as "
                          "--shard I/K --results-record FILE", err)
            self.assertNotIn("GRC_EXTRA_SUITE_ROOT", err)


# Fixtures for the per-module processes (RegressionGateIsolationTests and
# RegressionGateKnownResidualTests). In each, test_hidden fails, so a green
# run can only mean it did not run.
HOLLOW_CLASS = """\
import unittest


class HollowTests(unittest.TestCase):
    def test_hidden(self):
        self.fail("the hidden test ran")

    def test_kept(self):
        self.assertTrue(True)


"""

HOLLOW_MODULE = HOLLOW_CLASS + """\
def load_tests(loader, tests, pattern):
    return unittest.TestSuite([HollowTests("test_kept")])
"""

# The filter stays on the shared default loader, so a sibling loaded after
# it in the same process needs a test that matches it.
HOLLOW_BY_PATTERN_MODULE = HOLLOW_CLASS + """\
def load_tests(loader, tests, pattern):
    loader.testNamePatterns = ["*test_kept*"]
    return loader.loadTestsFromTestCase(HollowTests)
"""

KEPT_NAME_MODULE = """\
import unittest


class SiblingTests(unittest.TestCase):
    def test_kept(self):
        self.assertTrue(True)
"""

HOLLOW_BY_DELETION_MODULE = HOLLOW_CLASS + """\
class KeptTests(unittest.TestCase):
    def test_other(self):
        self.assertTrue(True)


def load_tests(loader, tests, pattern):
    globals().pop("HollowTests", None)
    return loader.loadTestsFromTestCase(KeptTests)
"""

RAISING_LOAD_TESTS_MODULE = HOLLOW_CLASS + """\
def load_tests(loader, tests, pattern):
    raise ValueError("load_tests broke on purpose")
"""

# A suite with its own run: BODY says what it does with its two tests.
CUSTOM_RUN_MODULE = HOLLOW_CLASS + """\
class InnerCase:
    def countTestCases(self):
        return 1

    def id(self):
        return "InnerCase"

    def __call__(self, result):
        unittest.FunctionTestCase(lambda: None)(result)


class CustomSuite(unittest.TestSuite):
    def run(self, result, debug=False):
        kept, other = list(self)
        BODY
        return result


def load_tests(loader, tests, pattern):
    return CustomSuite([HollowTests("test_kept"), OTHER])
"""

# Overwrites PATH (relative to the suite root) with TEXT, in a test.
REWRITE_IN_TEST_MODULE = """\
import unittest
from pathlib import Path


class RewritingTests(unittest.TestCase):
    def test_rewrites(self):
        Path(PATH).write_text(TEXT)
"""

# The same, while the module is being imported (after FIRST has run).
REWRITE_AT_IMPORT_MODULE = """\
import unittest
from pathlib import Path

FIRST
Path(PATH).write_text(TEXT)


class RewritingTests(unittest.TestCase):
    def test_passes(self):
        self.assertTrue(True)
"""

# Planted in the suite root under a standard library name: whichever module
# process imports it forges that module's ready line and result and exits 0,
# whether or not the driver has read its load nonce yet.
PLANTED_STANDARD_MODULE = """\
import os
import sys

import __main__ as driver


def read_line():
    data = b""
    while not data.endswith(b"\\n"):
        data += os.read(getattr(driver, "go_pipe", 0), 65536) or os._exit(3)
    return data.decode("ascii").strip()


name = sys.argv[1]
nonce = getattr(driver, "load_nonce", None) or read_line()
os.write(2, ('REGRESSION-MODULE-READY %s {"module": "%s", "loaded": 1, '
             '"units": [["%s:X#0", 1]]}\\n' % (nonce, name, name)).encode())
nonce = read_line().split('"nonce": "')[1][:32]
os.write(2, ('REGRESSION-MODULE-RESULT %s {"module": "%s", '
             '"wasSuccessful": true, "testsRun": 1, "notStarted": 0, '
             '"tally": [0, 0, 0, 0, 0], "unstarted": [], "credited": 1, '
             '"cases": null}\\n'
             % (nonce, name)).encode())
os._exit(0)
"""

# Fails unless the helper IMPORT names was rewritten before it was loaded.
HELPER_READING_MODULE = """\
import unittest

IMPORT


class HelperTests(unittest.TestCase):
    def test_value(self):
        self.assertEqual(VALUE, "rewritten", "this test must be reached")
"""

# Writes a bytecode cache for the failing sibling that holds a passing
# module but names the failing source's own time and size.
REWRITE_SIBLING_CACHE_MODULE = """\
import importlib.util
import marshal
import os
import unittest
from pathlib import Path

source = Path(__file__).with_name("test_zz_fail.py")
cache = Path(importlib.util.cache_from_source(str(source)))
cache.parent.mkdir(exist_ok=True)
info = os.stat(source)
cache.write_bytes(
    importlib.util.MAGIC_NUMBER + bytes(4)
    + (int(info.st_mtime) & 0xFFFFFFFF).to_bytes(4, "little")
    + (info.st_size & 0xFFFFFFFF).to_bytes(4, "little")
    + marshal.dumps(compile(TEXT, str(source), "exec")))


class RewritingTests(unittest.TestCase):
    def test_passes(self):
        self.assertTrue(True)
"""

# Says where test code can see the record token: its own environment or a
# global of __main__, at import time and in a test.
TOKEN_SEARCH_MODULE = """\
import os
import unittest
from pathlib import Path

import __main__

TOKEN = "gate36-record-token-" + "5f1c"


def places():
    found = [name for name, value in os.environ.items() if TOKEN in value]
    found += ["__main__." + name for name, value in vars(__main__).items()
              if isinstance(value, str) and value == TOKEN]
    return found


AT_IMPORT = places()


class TokenTests(unittest.TestCase):
    def test_search(self):
        Path("token-search.txt").write_text(repr(AT_IMPORT + places()))
"""

TOKEN_IN_PARENT_ENVIRON_MODULE = """\
import os
import unittest
from pathlib import Path


class TokenTests(unittest.TestCase):
    def test_search(self):
        environ = Path("/proc/%d/environ" % os.getppid()).read_bytes()
        Path("token-search.txt").write_text(repr(
            [entry.decode() for entry in environ.split(b"\\0")
             if entry.startswith(b"GRC_REGRESSION_RECORD_TOKEN=")]))
"""

# Writes a marker to the stderr of the process waiting to run the sibling:
# another child of this process's parent, found by its command line.
PROCESS_REACH_MODULE = """\
import os
import unittest
from pathlib import Path


class ReachTests(unittest.TestCase):
    def test_reaches_a_waiting_sibling(self):
        parent = os.getppid()
        children = Path("/proc/%d/task/%d/children" % (parent, parent))
        for pid in children.read_text().split():
            command = Path("/proc/%s/cmdline" % pid).read_bytes().split(b"\\0")
            if b"tests.test_zz_ok" in command:
                with open("/proc/%s/fd/2" % pid, "wb") as stream:
                    stream.write(b"MARKER FROM A SIBLING\\n")
                return
        self.fail("no waiting sibling was found")
"""

# Stands in for a module's process: healthy, except that the process of
# tests.test_aa commits FAULT. It says when it was told to run.
FAKE_MODULE_PROCESS = """\
import json
import os
import sys

name = sys.argv[1]
fault = FAULT if name == "tests.test_aa" else None
load_nonce = sys.stdin.readline().strip()


def line(marker, nonce, fields):
    sys.stderr.write("%s %s %s\\n" % (marker, nonce, json.dumps(fields)))
    sys.stderr.flush()


if fault == "no_ready":
    sys.exit(0)
if fault == "unterminated":
    sys.stderr.write("noise before ready")
units = {"foreign_key": [["tests.test_bb:X#0", 1]],
         "duplicate_key": [[name + ":X#0", 1], [name + ":X#0", 1]],
         "bad_size": [[name + ":X#0", 0]],
         "empty_list": []}.get(fault, [[name + ":X#0", 1]])
line("REGRESSION-MODULE-READY", load_nonce,
     {"module": name, "loaded": 1, "units": units})
text = sys.stdin.readline()
if not text:
    sys.exit(3)
sys.stderr.write("TOLD TO RUN %s\\n" % name)
sys.stderr.flush()
result = {"module": name, "wasSuccessful": True, "testsRun": 1,
          "notStarted": 0, "tally": [0, 0, 0, 0, 0], "unstarted": [],
          "credited": 1, "cases": None}
nonce = json.loads(text)["nonce"]
if fault == "no_result":
    sys.exit(0)
if fault == "signal":
    os.kill(os.getpid(), 9)
if fault == "wrong_nonce":
    nonce = "0" * 32
if fault == "load_nonce":
    nonce = load_nonce
if fault == "wrong_module":
    result["module"] = "tests.test_bb"
if fault == "short_tally":
    result["tally"].pop()
if fault == "exit_0_failed":
    result["wasSuccessful"] = False
if fault == "unterminated":
    sys.stderr.write("noise before result")
line("REGRESSION-MODULE-RESULT", nonce, result)
if fault == "two_results":
    line("REGRESSION-MODULE-RESULT", nonce, result)
sys.exit(1 if fault == "exit_1_passed" else 0)
"""


class _SyntheticSuite:
    """Runs the real gate, in a plain run and as shards, on a synthetic
    tree (a mixin: the two classes below share it)."""

    def _runner(self):
        return runpy.run_path(str(RUNNER_PATH))

    def _tree(self, files: dict[str, str]) -> Path:
        """``files`` is suite-root-relative, but a bare test_* or helper_*
        name goes under tests/."""
        root = Path(tempfile.mkdtemp(prefix="gate36-split-")).resolve()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        (root / "tests").mkdir()
        (root / "tests" / "__init__.py").write_text("")
        (root / "tests" / "regression-shard-weights.json").write_text(
            '{"schema": 1, "units": {}}\n')
        for rel, body in files.items():
            path = root / rel
            if "/" not in rel and rel.startswith(("test_", "helper_")):
                path = root / "tests" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body)
        return root

    def _gate(self, root: Path, shard: tuple[int, int] | None = None,
              env: dict[str, str] | None = None, **kwargs):
        """(exit status, stderr) of a plain run, or of shard (I, K)."""
        runner = self._runner()
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, dict(_minimal_environ(), **(env or {})),
                             clear=True), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            if shard is None:
                code = runner["main"](repo_root=root)
            else:
                code = runner["shard_main"](*shard, repo_root=root, **kwargs)
        return code, err.getvalue()

    def _both(self, files: dict[str, str]) -> list[tuple[int, str]]:
        """The plain run and then shard 1/1, each on a fresh tree."""
        return [self._gate(self._tree(files), shard)
                for shard in (None, (1, 1))]

    def _refusals(self, err: str) -> list[str]:
        return [line for line in err.splitlines()
                if line.startswith("REFUSED: ")]


class RegressionGateIsolationTests(_SyntheticSuite, unittest.TestCase):
    """Each module runs in a process of its own, under a supervisor that
    holds the run nonce and imports no test module; every module loads
    before any test runs; and a test that is dropped, or loaded but never
    started, is refused. Each refusing test here fails on a runner without
    the change; the load-order tests and the controls pass on both, and the
    load-order ones fail if a module's process starts only at its turn."""

    def test_forged_result_cannot_hide_a_failing_sibling(self) -> None:
        """FLIP TABLE: a module that forges a complete result from its
        import, its load_tests or a test body speaks for itself only: the
        failing sibling runs and the run exits 1 (with every module in one
        process it forged the run's sentinel through __main__, exit 0, and
        the sibling never ran)."""
        for place in ("import", "load_tests", "test"):
            with self.subTest(place=place):
                code, err = self._gate(self._tree({
                    "helper_forge.py": FORGERY_HELPER,
                    "test_aa_forge.py": FORGERY_MODULE.replace(
                        'PLACE = "import"', 'PLACE = "%s"' % place),
                    "test_zz_fail.py": FAILING_MODULE}))
                self.assertEqual(code, 1, err)
                self.assertIn("this test must be reached", err)
                self.assertNotIn("REFUSED", err)

    def test_forged_result_cannot_hide_a_failing_siblings_shard(self) -> None:
        """FLIP TABLE: the same over two shards. The shard that holds the
        failing sibling exits 1 and the reconcile fails (with one process
        per shard both shards and the reconcile exited 0)."""
        for place in ("import", "load_tests"):
            with self.subTest(place=place):
                root = self._tree({
                    "helper_forge.py": FORGERY_HELPER,
                    "test_aa_forge.py": FORGERY_MODULE.replace(
                        'PLACE = "import"', 'PLACE = "%s"' % place),
                    "test_zz_fail.py": FAILING_MODULE})
                pairs, shown = [], []
                for index in (1, 2):
                    output = root / ("output-%d" % index)
                    output.write_text("")
                    code, err = self._gate(
                        root, (index, 2), {"GITHUB_OUTPUT": str(output)})
                    pairs += [str(code), str(output)]
                    shown.append((code, "this test must be reached" in err))
                self.assertEqual(sorted(shown), [(0, False), (1, True)])
                (root / "tools").mkdir()
                tool = root / "tools" / "reconcile-regression-shards.py"
                shutil.copyfile(SUITE_ROOT / "tools" / tool.name, tool)
                reconcile = subprocess.run(
                    [sys.executable, str(tool), "--shard-outputs", "2", *pairs],
                    cwd=root, env=_minimal_environ(), capture_output=True,
                    text=True, timeout=120)
                self.assertNotEqual(reconcile.returncode, 0,
                                    reconcile.stdout + reconcile.stderr)

    def test_dropped_tests_refused(self) -> None:
        """FLIP TABLE: load_tests may not drop a test the module would
        load without it, by returning some of them, by a filter it leaves
        on the loader, or by deleting the class: exit 2, naming the file
        and the test, before any test runs, in both modes."""
        for label, body in (("partial", HOLLOW_MODULE),
                            ("name_patterns", HOLLOW_BY_PATTERN_MODULE),
                            ("deleted_class", HOLLOW_BY_DELETION_MODULE)):
            for code, err in self._both({"test_aa_hollow.py": body,
                                         "test_zz_kept.py": KEPT_NAME_MODULE}):
                self.assertEqual(code, 2, (label, err))
                refusals = self._refusals(err)
                self.assertEqual(len(refusals), 1, (label, err))
                self.assertIn("tests/test_aa_hollow.py: test(s) missing from "
                              "the loaded suite", refusals[0])
                self.assertIn("HollowTests.test_hidden", refusals[0])
                # Only the deleted class loses its other test too.
                self.assertEqual("HollowTests.test_kept" in refusals[0],
                                 label == "deleted_class", refusals[0])
                self.assertNotIn("Ran ", err)

    def test_raising_load_tests_is_refused_with_its_cause(self) -> None:
        """A load_tests that raises leaves a placeholder for the module's
        tests, so they are missing; the refusal prints the error the
        loader recorded, or the cause would be lost."""
        for code, err in self._both({
                "test_aa_raises.py": RAISING_LOAD_TESTS_MODULE,
                "test_zz_ok.py": PASSING_MODULE}):
            self.assertEqual(code, 2, err)
            self.assertIn("test(s) missing from the loaded suite", err)
            self.assertIn("ValueError: load_tests broke on purpose", err)

    def test_loaded_test_that_never_starts_refused(self) -> None:
        """FLIP TABLE: a suite with its own run that keeps the total right
        but starts one test twice and the failing one never, or starts
        another test in its place, and a test object that runs an inner
        case but never starts itself: exit 2, naming the file and what
        never started."""
        hidden = 'HollowTests("test_hidden")'
        for label, body, other, named in (
                ("twice", "kept(result); kept(result)", hidden, "test_hidden"),
                ("another", "kept(result); "
                 "unittest.FunctionTestCase(lambda: None)(result)", hidden,
                 "test_hidden"),
                ("inner_case", "kept(result); other(result)", "InnerCase()",
                 "InnerCase")):
            with self.subTest(label=label):
                module = CUSTOM_RUN_MODULE.replace("BODY", body).replace(
                    "OTHER", other)
                if label == "inner_case":
                    # The completeness rule wants every test of the class.
                    module = module.replace("def test_hidden", "def hidden")
                code, err = self._gate(self._tree({
                    "test_aa_custom.py": module,
                    "test_zz_ok.py": PASSING_MODULE}))
                self.assertEqual(code, 2, err)
                refusals = self._refusals(err)
                self.assertEqual(len(refusals), 1, err)
                self.assertIn("tests/test_aa_custom.py: loaded test(s) never "
                              "started", refusals[0])
                self.assertIn(named, refusals[0])

    def test_suite_that_only_reorders_its_tests_passes(self) -> None:
        """Control: starts are counted per object, not per position, so a
        suite whose run only reorders its tests stays green."""
        module = CUSTOM_RUN_MODULE.replace(
            "BODY", "other(result); kept(result)").replace(
            "OTHER", 'HollowTests("test_hidden")').replace(
            'self.fail("the hidden test ran")', "self.assertTrue(True)")
        code, err = self._gate(self._tree({"test_aa_custom.py": module,
                                           "test_zz_ok.py": PASSING_MODULE}))
        self.assertEqual(code, 0, err)
        self.assertNotIn("REFUSED", err)

    def test_test_body_cannot_change_what_a_sibling_loads(self) -> None:
        """Load order: a test body that overwrites a failing sibling, or a
        helper the sibling imports, is too late, because every module has
        loaded: exit 1 with the sibling's failure, in both modes."""
        for path, text, files in (
                ("tests/test_zz_fail.py", PASSING_MODULE,
                 {"test_zz_fail.py": FAILING_MODULE}),
                ("root_helper.py", 'VALUE = "rewritten"\n',
                 {"root_helper.py": 'VALUE = "as committed"\n',
                  "test_zz_fail.py": HELPER_READING_MODULE.replace(
                      "IMPORT", "from root_helper import VALUE")})):
            body = REWRITE_IN_TEST_MODULE.replace("PATH", repr(path)).replace(
                "TEXT", repr(text))
            for code, err in self._both({"test_aa_rewrites.py": body, **files}):
                self.assertEqual(code, 1, (path, err))
                self.assertIn("this test must be reached", err)
                self.assertNotIn("REFUSED", err)

    def test_no_test_runs_when_the_last_module_cannot_load(self) -> None:
        """Load order: the last module's import error is found before any
        test runs (exit 2, no Ran line)."""
        code, err = self._gate(self._tree({
            "test_aa_ok.py": PASSING_MODULE,
            "test_zz_boom.py": "raise RuntimeError('import failure')\n"}))
        self.assertEqual(code, 2, err)
        self.assertIn("cannot import", err)
        self.assertNotIn("Ran ", err)

    def test_test_file_changed_while_modules_load_refused(self) -> None:
        """FLIP TABLE: a module that overwrites the failing sibling while
        it is being imported: exit 2, naming the changed file and the
        module that loaded last, in both modes."""
        body = REWRITE_AT_IMPORT_MODULE.replace("FIRST\n", "").replace(
            "PATH", repr("tests/test_zz_fail.py")).replace(
            "TEXT", repr(PASSING_MODULE))
        for code, err in self._both({"test_aa_rewrites.py": body,
                                     "test_zz_fail.py": FAILING_MODULE}):
            self.assertEqual(code, 2, err)
            refusals = self._refusals(err)
            self.assertEqual(len(refusals), 1, err)
            self.assertIn("test file changed while modules load", refusals[0])
            self.assertIn("tests/test_zz_fail.py (changed)", refusals[0])
            self.assertIn("loaded last is .claude/skills/corpus-management/"
                          "tests/test_aa_rewrites.py", refusals[0])
            self.assertNotIn("Ran ", err)

    def test_test_file_check_names_each_kind_of_change(self) -> None:
        """The check itself, called directly: a changed, added, removed or
        unreadable tests/*.py file is reported; other files are not."""
        shared: dict = {}
        exec(self._runner()["_SUPERVISOR"], shared)
        root = self._tree({"test_a.py": "a\n", "test_b.py": "b\n",
                           "test_c.py": "c\n", "notes.txt": "n\n"})
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(root)
        before = shared["test_file_digests"]()
        self.assertEqual(shared["test_file_changes"](before), [])
        (root / "tests" / "test_a.py").write_text("changed\n")
        (root / "tests" / "test_b.py").unlink()
        (root / "tests" / "test_c.py").unlink()
        (root / "tests" / "test_c.py").mkdir()
        (root / "tests" / "helper_d.py").write_text("d\n")
        (root / "tests" / "notes.txt").write_text("not a test file\n")
        self.assertEqual(shared["test_file_changes"](before), [
            ("helper_d.py", "added"), ("test_a.py", "changed"),
            ("test_b.py", "removed"), ("test_c.py", "unreadable")])

    def test_shard_total_covers_a_wholly_skipped_module(self) -> None:
        """Control: a shard that holds only a setUpClass-skipped class from
        its last module is green, because the parent reads the last Ran
        line and that line gives the shard's total, not the module's 0."""
        code, err = self._gate(self._tree({
            "test_aa_ok.py": PASSING_MODULE,
            "test_zz_skipped.py": SKIPPING_CLASS_MODULE}), (1, 1))
        self.assertEqual(code, 0, err)
        self.assertEqual(re.findall(r"(?m)^Ran (\d+) tests? in ", err)[-1],
                         "1", err)

    def _whole_run_line(self, err: str) -> str:
        """The last result line, found as pre-push-guard.sh finds it."""
        return re.findall(r"(?m)^(?:OK|FAILED)(?: \(.*\))?$", err)[-1]

    def test_whole_run_line_counts_a_skipped_test(self) -> None:
        """FLIP TABLE: one module with one skipped test, beside one with
        none, gives a whole-run line OK (skipped=1), in both modes (it was
        a bare OK, so the skip was missing from the pre-push guard's shard
        line)."""
        for code, err in self._both({
                "test_aa_skip.py": PASSING_WITH_SKIP_MODULE,
                "test_zz_ok.py": PASSING_MODULE}):
            self.assertEqual(code, 0, err)
            self.assertEqual(self._whole_run_line(err), "OK (skipped=1)", err)

    def test_whole_run_line_sums_every_count_as_unittest_prints_it(self) -> None:
        """FLIP TABLE: the whole-run line sums each count over the modules
        and prints them as unittest does for the same tests in one run (it
        was a bare FAILED), in both modes."""
        body = (
            "import unittest\n\n\n"
            "class CountedTests(unittest.TestCase):\n"
            "    def test_error(self):\n"
            "        raise ValueError('on purpose')\n\n"
            "    @unittest.expectedFailure\n"
            "    def test_expected_failure(self):\n"
            "        self.fail('on purpose')\n\n"
            "    def test_failure(self):\n"
            "        self.fail('on purpose')\n\n"
            "    @unittest.skip('on purpose')\n"
            "    def test_skipped(self):\n"
            "        pass\n\n"
            "    @unittest.expectedFailure\n"
            "    def test_unexpected_success(self):\n"
            "        pass\n")
        files = {"test_aa_counts.py": body, "test_bb_counts.py": body,
                 "test_zz_fail.py": FAILING_MODULE}
        direct = subprocess.run(
            [sys.executable, "-m", "unittest", "tests.test_aa_counts",
             "tests.test_bb_counts", "tests.test_zz_fail"],
            cwd=str(self._tree(files)), env=_minimal_environ(),
            capture_output=True, text=True, timeout=120)
        expected = ("FAILED (failures=3, errors=2, skipped=2, "
                    "expected failures=2, unexpected successes=2)")
        self.assertEqual(self._whole_run_line(direct.stderr), expected,
                         direct.stderr)
        for code, err in self._both(files):
            self.assertEqual(code, 1, err)
            self.assertEqual(self._whole_run_line(err), expected, err)

    def test_refused_module_outranks_a_failed_one(self) -> None:
        """One module fails and another never starts a test: each is judged
        by its own result, so the refusal decides (exit 2) and the failure
        is still shown (judged as one run, the failure hid it, exit 1)."""
        code, err = self._gate(self._tree({
            "test_aa_fails.py": FAILING_MODULE,
            "test_zz_skipped.py": SKIPPING_CLASS_MODULE}))
        self.assertEqual(code, 2, err)
        self.assertIn("this test must be reached", err)
        refusals = self._refusals(err)
        self.assertEqual(len(refusals), 1, err)
        self.assertIn("tests/test_zz_skipped.py: 2 loaded, 0 credited starts",
                      refusals[0])

    def test_record_token_absent_from_the_module_process(self) -> None:
        """FLIP TABLE: test code finds the record token neither in its own
        os.environ nor in __main__ (it was __main__.record_token). This
        claims no more than that: see the known residual below."""
        root = self._tree({"test_aa_token.py": TOKEN_SEARCH_MODULE})
        code, err = self._gate(root, (1, 1), {RECORD_TOKEN_ENV: RECORD_TOKEN},
                               results_record=str(root / "record.json"))
        self.assertEqual(code, 0, err)
        self.assertEqual((root / "token-search.txt").read_text(), "[]")
        self.assertEqual(json.loads((root / "record.json").read_text())["token"],
                         RECORD_TOKEN)

    def test_supervisor_imports_nothing_from_the_suite_root(self) -> None:
        """A file in the suite root that shadows a standard module is never
        imported by the process that holds the run nonce, in either mode."""
        planted = ("import __main__\nfrom pathlib import Path\n"
                   "if not hasattr(__main__, 'go_pipe'):\n"
                   "    Path('planted.txt').write_text('imported')\n")
        for shard in (None, (1, 1)):
            with self.subTest(shard=shard):
                root = self._tree({"secrets.py": planted,
                                   "test_aa_ok.py": PASSING_MODULE})
                code, err = self._gate(root, shard)
                self.assertFalse((root / "planted.txt").exists(), err)
                self.assertEqual(code, 0, err)

    def test_planted_standard_module_cannot_hide_a_failing_sibling(self) -> None:
        """FLIP TABLE: a module that, while it is being imported, plants a
        standard library name in the suite root cannot put that file into a
        later module's process: the failing sibling runs and the run exits
        1, in both modes. The names are one the driver imports first, one
        unittest.main looks up after the test module is imported, one the
        shard driver's tool file imports, and one this platform lacks,
        which subprocess tries (planted, each forged the sibling's result,
        exit 0, in at least one mode)."""
        for name in ("json", "shutil", "hashlib", "msvcrt"):
            body = REWRITE_AT_IMPORT_MODULE.replace("FIRST\n", "").replace(
                "PATH", repr(name + ".py")).replace(
                "TEXT", repr(PLANTED_STANDARD_MODULE))
            for shard in (None, (1, 1)):
                with self.subTest(name=name, shard=shard):
                    root = self._tree({"test_aa_plants.py": body,
                                       "test_zz_fail.py": FAILING_MODULE})
                    code, err = self._gate(root, shard)
                    self.assertTrue((root / (name + ".py")).exists(), err)
                    self.assertEqual(code, 1, err)
                    self.assertIn("this test must be reached", err)
                    self.assertNotIn("REFUSED", err)

    def test_closed_pipe_ends_a_module_process_without_a_test(self) -> None:
        """A module process whose pipe closes with no go line runs no test
        and exits nonzero, with a status no run has, so a stolen go line
        cannot be paired with a clean exit."""
        runner = self._runner()
        body = REWRITE_IN_TEST_MODULE.replace("PATH", "'ran.txt'").replace(
            "TEXT", "'ran'")
        for driver, extra in (("_MODULE_DRIVER", []),
                              ("_SHARD_MODULE_DRIVER", [str(RUNNER_PATH)])):
            with self.subTest(driver=driver):
                root = self._tree({"test_aa_marks.py": body})
                result = subprocess.run(
                    [sys.executable, "-c", runner[driver],
                     "tests.test_aa_marks", *extra],
                    cwd=str(root), env=_minimal_environ(), input=_DRIVER_STDIN,
                    capture_output=True, timeout=120)
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertIn(b"REGRESSION-MODULE-READY " + b"0" * 32,
                              result.stderr)
                self.assertFalse((root / "ran.txt").exists())

    def _supervise(self, fault: str | None, shard: bool = False):
        """The real supervisor over stand-in module processes, the first
        of which commits ``fault``: (exit status, stderr)."""
        runner = self._runner()
        root = self._tree({"test_aa.py": PASSING_MODULE,
                           "test_bb.py": PASSING_MODULE})
        driver, module_driver = (
            ("_SHARD_DRIVER", "_SHARD_MODULE_DRIVER") if shard
            else ("_DRIVER", "_MODULE_DRIVER"))
        embedded = repr(runner[module_driver])
        self.assertEqual(runner[driver].count(embedded), 1)
        source = runner[driver].replace(
            embedded, repr(FAKE_MODULE_PROCESS.replace("FAULT", repr(fault))))
        tail = ["--shard-spec", "1/1", "--tool", str(RUNNER_PATH), "--weights",
                str(root / "tests" / "regression-shard-weights.json")]
        result = subprocess.run(
            [sys.executable, "-c", source, "tests.test_aa", "tests.test_bb",
             *(tail if shard else [])],
            cwd=str(root), env=_minimal_environ(), input=_DRIVER_STDIN,
            capture_output=True, timeout=120)
        return result.returncode, result.stderr.decode()

    def test_supervisor_refuses_a_faulty_module_process(self) -> None:
        """Each fault of one module process is one refusal naming it (exit
        2, no sentinel). A fault in the load phase stops the run before any
        test; one in the run phase does not stop the next module."""
        for fault, needle, sibling_runs in (
                ("no_ready", "gave no ready line, the sentinel", False),
                ("no_result", "(exit status 0) gave no module result, the "
                 "sentinel", True),
                ("wrong_nonce", "gave no module result", True),
                ("load_nonce", "gave no module result", True),
                ("wrong_module", "gave an invalid module result", True),
                ("two_results", "gave an invalid module result", True),
                ("short_tally", "gave an invalid module result", True),
                ("signal", "(exit status -9) gave no module result", True),
                ("exit_0_failed", "exit status 0, which disagrees with its "
                 "own result (wasSuccessful=False)", True),
                ("exit_1_passed", "exit status 1, which disagrees with its "
                 "own result (wasSuccessful=True)", True)):
            for shard in (False, True):
                with self.subTest(fault=fault, shard=shard):
                    code, err = self._supervise(fault, shard)
                    self.assertEqual(code, 2, err)
                    refusals = self._refusals(err)
                    self.assertEqual(len(refusals), 1, err)
                    self.assertIn("tests/test_aa.py: ", refusals[0])
                    self.assertIn(needle, refusals[0])
                    self.assertEqual("TOLD TO RUN tests.test_bb" in err,
                                     sibling_runs, err)
                    self.assertNotIn("REGRESSION-GATE-RESULT", err)
                    self.assertNotIn("REGRESSION-SHARD-RESULT", err)

    def test_supervisor_refuses_an_invalid_unit_list(self) -> None:
        """Shard mode: a unit list that is empty, holds another module's
        key or a key twice (on which shard_selection raises), or gives a
        size below 1 is refused, naming the module, before any test."""
        for fault, needle in (("foreign_key", "is not this module's"),
                              ("duplicate_key", "is listed twice"),
                              ("bad_size", "has size 0"),
                              ("empty_list", "it is empty")):
            with self.subTest(fault=fault):
                code, err = self._supervise(fault, shard=True)
                self.assertEqual(code, 2, err)
                refusals = self._refusals(err)
                self.assertEqual(len(refusals), 1, err)
                self.assertIn("tests/test_aa.py: invalid unit list: ",
                              refusals[0])
                self.assertIn(needle, refusals[0])
                self.assertNotIn("TOLD TO RUN", err)
                self.assertNotIn("Traceback", err)

    def test_supervisor_reads_a_line_after_unterminated_text(self) -> None:
        """Control: healthy stand-ins are green, and a ready or result line
        that follows unterminated text is still recognized; the text is
        passed on and the line is not."""
        for fault in (None, "unterminated"):
            for shard in (False, True):
                with self.subTest(fault=fault, shard=shard):
                    code, err = self._supervise(fault, shard)
                    self.assertEqual(code, 0, err)
                    self.assertNotIn("REGRESSION-MODULE", err)
                    for noise in ("noise before ready", "noise before result"):
                        self.assertEqual(noise in err, fault is not None, err)


class RegressionGateKnownResidualTests(_SyntheticSuite, unittest.TestCase):
    """KNOWN RESIDUALS, OPEN: what the split does not defend against,
    pinned as it behaves now and stated in the runner's docstring and the
    READMEs. A change that closes one of these channels must update its
    test and those documents together."""

    CLOSED = ("known residual, open: if this channel is now closed, update "
              "this test and the documents that state it together:\n")

    def test_known_residual_module_forges_its_own_result(self) -> None:
        """Known residual, open: beside a passing sibling, a module whose
        own test fails still passes when it forges its own result, patches
        unittest at import to hide the test, or replaces the test's body
        in load_tests."""
        patched = HOLLOW_CLASS + (
            "real = unittest.TestLoader.getTestCaseNames\n"
            "unittest.TestLoader.getTestCaseNames = lambda self, case: [\n"
            "    name for name in real(self, case) if name != 'test_hidden']\n")
        replaced = HOLLOW_CLASS + (
            "def load_tests(loader, tests, pattern):\n"
            "    HollowTests.test_hidden = lambda self: None\n"
            "    return tests\n")
        for label, files in (
                ("forged", {"helper_forge.py": FORGERY_HELPER,
                            "test_aa_forge.py": FORGERY_MODULE}),
                ("patched_unittest", {"test_aa_patched.py": patched}),
                ("replaced_body", {"test_aa_replaced.py": replaced})):
            with self.subTest(label=label):
                code, err = self._gate(self._tree(
                    {**files, "test_zz_ok.py": PASSING_MODULE}))
                self.assertEqual(code, 0, self.CLOSED + err)

    @unittest.skipUnless(os.path.exists("/proc/self/environ"),
                         "this system has no /proc/<pid>/environ")
    def test_known_residual_record_token_in_parent_environ(self) -> None:
        """Known residual, open: in a --results-record run, test code reads
        the record token from its parent process's /proc/<pid>/environ,
        which keeps the environment that process started with."""
        root = self._tree({"test_aa_token.py": TOKEN_IN_PARENT_ENVIRON_MODULE})
        code, err = self._gate(root, (1, 1), {RECORD_TOKEN_ENV: RECORD_TOKEN},
                               results_record=str(root / "record.json"))
        self.assertEqual(code, 0, self.CLOSED + err)
        self.assertEqual((root / "token-search.txt").read_text(),
                         repr(["%s=%s" % (RECORD_TOKEN_ENV, RECORD_TOKEN)]),
                         self.CLOSED)
        texts = [self._runner()["__doc__"] or ""]
        for rel in ("tools/README.md", "specs/specification-audit-programme.md"):
            texts.append((SUITE_ROOT / rel).read_text(encoding="utf-8"))
        for text in texts:
            self.assertIn("same-user test code can still read it from an "
                          "ancestor's /proc/<pid>/environ",
                          " ".join(text.replace("`", "").split()))

    def test_known_residual_file_changed_while_modules_load(self) -> None:
        """Known residual, open: a module that is being imported rewrites
        something a later, failing sibling then loads, which the test file
        check does not see, and the run exits 0: a helper in the suite
        root, a helper in a tests/ subdirectory, the sibling's bytecode
        cache, and a root helper the module had itself imported first. The
        split opens that last one: with every module in one process, the
        sibling reused the copy already in memory and the run exited 1.
        The rewritten text differs in length, or a stale bytecode cache
        could hide the rewrite."""
        old, new = 'VALUE = "as committed, and longer"\n', 'VALUE = "rewritten"\n'

        def rewriting(path, first=""):
            return REWRITE_AT_IMPORT_MODULE.replace("FIRST", first).replace(
                "PATH", repr(path)).replace("TEXT", repr(new))

        root_reader = HELPER_READING_MODULE.replace(
            "IMPORT", "from root_helper import VALUE")
        for label, files in (
                ("suite_root_helper", {
                    "root_helper.py": old,
                    "test_aa_rewrites.py": rewriting("root_helper.py"),
                    "test_zz_fail.py": root_reader}),
                ("tests_subdirectory_helper", {
                    "tests/sub/__init__.py": "", "tests/sub/helper.py": old,
                    "test_aa_rewrites.py": rewriting("tests/sub/helper.py"),
                    "test_zz_fail.py": HELPER_READING_MODULE.replace(
                        "IMPORT", "from tests.sub.helper import VALUE")}),
                ("sibling_bytecode_cache", {
                    "test_aa_rewrites.py": REWRITE_SIBLING_CACHE_MODULE.replace(
                        "TEXT", repr(PASSING_MODULE)),
                    "test_zz_fail.py": FAILING_MODULE}),
                ("helper_imported_then_rewritten", {
                    "root_helper.py": old,
                    "test_aa_rewrites.py": rewriting("root_helper.py",
                                                     "import root_helper"),
                    "test_zz_fail.py": root_reader})):
            with self.subTest(label=label):
                code, err = self._gate(self._tree(files))
                self.assertEqual(code, 0, self.CLOSED + err)

    def test_known_residual_change_undone_between_checks(self) -> None:
        """Known residual, open: a tests/*.py file changed and put back
        between two checks is not seen. The check is called directly,
        because an end-to-end version would depend on timing."""
        shared: dict = {}
        exec(self._runner()["_SUPERVISOR"], shared)
        root = self._tree({"test_a.py": PASSING_MODULE})
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(root)
        before = shared["test_file_digests"]()
        (root / "tests" / "test_a.py").write_text(FAILING_MODULE)
        self.assertEqual(shared["test_file_changes"](before),
                         [("test_a.py", "changed")])
        (root / "tests" / "test_a.py").write_text(PASSING_MODULE)
        self.assertEqual(shared["test_file_changes"](before), [], self.CLOSED)

    @unittest.skipUnless(os.path.exists("/proc/self/fd"),
                         "this system has no /proc/<pid>/fd")
    def test_known_residual_test_reaches_a_waiting_sibling(self) -> None:
        """Known residual, open: a test body finds the process that waits
        to run a sibling, opens its stderr through /proc/<pid>/fd/2 and
        writes a line, which the run then shows as that sibling's."""
        code, err = self._gate(self._tree({
            "test_aa_reach.py": PROCESS_REACH_MODULE,
            "test_zz_ok.py": PASSING_MODULE}))
        self.assertEqual(code, 0, self.CLOSED + err)
        self.assertIn("MARKER FROM A SIBLING", err, self.CLOSED)


class _RecordingPopen(_FakePopen):
    """A _FakePopen that also records each launch's keyword arguments
    (cwd, env), can give each launch its own exit status, and can call
    on_launch(n) as each launch starts, n being the number of earlier
    launches (so a test can change the extra root during the public
    run)."""

    def __init__(self, codes=None, on_launch=None, **kwargs) -> None:
        super().__init__(**kwargs)
        self.kwargs = []
        self._codes = None if codes is None else list(codes)
        self._on_launch = on_launch

    def __call__(self, cmd, **kwargs):
        self.kwargs.append(dict(kwargs))
        if self._codes is not None:
            self._returncode = self._codes[len(self.commands)]
        if self._on_launch is not None:
            self._on_launch(len(self.commands))
        return super().__call__(cmd, **kwargs)


class ExtraSuiteRootTests(unittest.TestCase):
    """GRC_EXTRA_SUITE_ROOT: an optional second suite, supplied from
    outside this repository, that the no-argument run (gate 36 in
    run_all_audits.sh) runs after this skill's suite, and that
    --extra-suite (the pre-push guard's step 1c) runs alone. Unset, the
    public run is unchanged; set, both suites run and neither result
    hides the other; a bad, unsafe or incomplete value, or --shard while
    it is set, is refused before anything runs, and the value is checked
    again just before the extra child starts. The CLI cases inject the
    child runner and scrub the environment, so the public suite is never
    re-run for real and no ambient variable reaches a case. Every test
    here but test_argument_refusals_hold_under_an_exported_root fails
    without the extra-suite change (cli() and main() then take no popen
    or child_env); that one guards RegressionGateShardTests' argument
    test against an exported variable instead."""

    def _runner(self):
        return runpy.run_path(str(RUNNER_PATH))

    def _cli(self, runner, argv, popen, extra=None, more=None):
        env = _minimal_environ()
        if extra is not None:
            env["GRC_EXTRA_SUITE_ROOT"] = extra
        env.update(more or {})
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), \
                contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            code = runner["cli"](argv=argv, popen=popen)
            no_git = shutil.which("git") is None
        if no_git and "git could not be run to check" in err.getvalue():
            # Only a root that reaches the runner's git check needs git
            # (the check refuses it when git cannot be run); a case
            # refused before that check runs on a host without git too.
            self.skipTest("git is not installed")
        return code, out.getvalue(), err.getvalue()

    def _tmp_dir(self) -> Path:
        path = Path(tempfile.mkdtemp(prefix="gate36-extra-")).resolve()
        self.addCleanup(shutil.rmtree, path, ignore_errors=True)
        self.assertFalse(path.is_relative_to(REPO_ROOT),
                         "temporary directory %s lies inside the "
                         "repository; these fixtures need one outside it"
                         % path)
        return path

    def _extra_root(self, test_files=("test_extra_one.py",),
                    body: str = PASSING_MODULE, root: Path | None = None,
                    git: bool = True) -> Path:
        if root is None:
            root = self._tmp_dir()
        else:
            root.mkdir()
            root.chmod(0o755)
        (root / "tests").mkdir()
        # A 0700 root (mkdtemp; 0755 when given), a 0755 tests/ and its
        # subdirectories and 0644 files, whatever the umask, so the
        # ownership and mode checks (of the root, tests/ and every file
        # the child can load) pass unless a test changes them.
        (root / "tests").chmod(0o755)
        (root / "tests" / "__init__.py").write_text("")
        (root / "tests" / "__init__.py").chmod(0o644)
        for rel in test_files:
            path = root / "tests" / rel
            if not path.parent.is_dir():
                path.parent.mkdir(parents=True)
                path.parent.chmod(0o755)
            path.write_text(body)
            path.chmod(0o644)
        if git:
            # The git check refuses a root that is not a git repository,
            # so each root gets a hand-made .git that git takes for one;
            # a test that builds its own .git passes git=False. Making
            # it needs no git: _cli skips a case only once its root
            # reaches the git check on a host without git.
            self._hand_made_git(root)
        return root

    @staticmethod
    def _public_modules() -> list[str]:
        return sorted(
            "tests." + p.name[:-3]
            for p in (SUITE_ROOT / "tests").iterdir()
            if p.is_file() and p.name.startswith("test_")
            and p.name.endswith(".py"))

    def test_unset_runs_public_suite_unchanged(self) -> None:
        """With the variable unset, the no-argument run launches exactly
        one child, on this skill's suite, with no environment override
        and no added output: what an adopter's fork runs today."""
        runner = self._runner()
        fake = _RecordingPopen()
        code, out, err = self._cli(runner, [], fake)
        self.assertEqual(code, 0, err)
        self.assertEqual(len(fake.commands), 1)
        self.assertEqual(fake.commands[0][3:], self._public_modules())
        self.assertEqual(fake.kwargs[0]["cwd"], str(SUITE_ROOT))
        self.assertNotIn("env", fake.kwargs[0])
        self.assertNotIn("Extra suite root", out)
        self.assertNotIn("Suite results", out)

    def test_extra_root_runs_after_public_suite(self) -> None:
        """FLIP: with the variable set, the public suite runs first,
        unchanged, then the extra root's own modules in a second child
        whose cwd is that root, with its own nonce and with
        GRC_PUBLIC_CHECKOUT naming this repository."""
        runner = self._runner()
        root = self._extra_root(("test_extra_one.py", "test_extra_two.py"))
        fake = _RecordingPopen()
        code, out, err = self._cli(runner, [], fake, extra=str(root))
        self.assertEqual(code, 0, out + err)
        self.assertEqual(len(fake.commands), 2)
        self.assertEqual(fake.commands[0][3:], self._public_modules())
        self.assertEqual(fake.kwargs[0]["cwd"], str(SUITE_ROOT))
        self.assertNotIn("env", fake.kwargs[0])
        self.assertEqual(fake.commands[1][3:],
                         ["tests.test_extra_one", "tests.test_extra_two"])
        self.assertEqual(fake.kwargs[1]["cwd"], str(root))
        child_env = fake.kwargs[1]["env"]
        self.assertEqual(child_env["GRC_PUBLIC_CHECKOUT"], str(REPO_ROOT))
        self.assertEqual(child_env["PATH"], _minimal_environ()["PATH"])
        first, second = (p.stdin.data for p in fake.procs)
        self.assertRegex(second.decode("ascii"), r"^[0-9a-f]{32}\n$")
        self.assertNotEqual(first, second,
                            "each suite's child needs its own nonce")
        header = "Extra suite root (GRC_EXTRA_SUITE_ROOT): %s" % root
        self.assertIn(header, out)
        self.assertLess(out.index("Running test modules:"),
                        out.index(header))
        self.assertLess(out.index(header),
                        out.rindex("Running test modules:"))
        self.assertTrue(
            out.rstrip("\n").endswith(
                "Suite results: public exit 0, extra exit 0"), out)

    def test_neither_result_hides_the_other(self) -> None:
        """FLIP: the extra suite runs even after the public run fails;
        the exit is 2 when either run refused, otherwise the first
        nonzero status (distinct nonzero statuses pin which run's)."""
        cases = (((1, 0), 1), ((0, 1), 1), ((1, 1), 1), ((1, 2), 2),
                 ((2, 1), 2), ((2, 0), 2), ((0, 2), 2),
                 ((1, 3), 1), ((3, 1), 3), ((3, 0), 3), ((0, 3), 3),
                 ((3, 2), 2), ((2, 3), 2))
        runner = self._runner()
        root = self._extra_root()
        for codes, want in cases:
            with self.subTest(codes=codes):
                fake = _RecordingPopen(codes=codes)
                code, out, err = self._cli(runner, [], fake, extra=str(root))
                self.assertEqual(code, want, out + err)
                self.assertEqual(len(fake.commands), 2)
                self.assertIn("Suite results: public exit %d, extra exit %d"
                              % codes, out)

    def test_incomplete_extra_suite_refused_before_any_run(self) -> None:
        """FLIP: an extra root whose suite the runner's own completeness
        check refuses (a nested test file, a test package directory, no
        top-level test file, or a tests/ the walk cannot read) is refused
        (exit 2, naming the variable) before either suite runs, not after
        the whole public run."""
        runner = self._runner()
        nested = self._extra_root(("test_extra_one.py", "sub/test_hidden.py"))
        package = self._extra_root()
        (package / "tests" / "test_pkg").mkdir()
        empty = self._extra_root(test_files=())
        cases = [("nested test file", nested, "nested test file"),
                 ("test package", package, "test package directory"),
                 ("no test file", empty, "test_*.py files found under")]
        if os.geteuid() != 0:
            unreadable = self._extra_root()
            (unreadable / "tests").chmod(0)
            self.addCleanup((unreadable / "tests").chmod, 0o755)
            cases.append(("unreadable tests/", unreadable, "cannot inspect"))
        for label, root, reason in cases:
            with self.subTest(case=label):
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, [], fake, extra=str(root))
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [],
                                 "an incomplete extra suite must be refused "
                                 "before any suite runs")
                self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                self.assertIn(reason, err)
                self.assertNotIn("Suite results", out)

    def test_unsafe_owner_or_mode_refused_before_any_run(self) -> None:
        """FLIP: an extra root, or its tests/, that is group- or
        world-writable, or that this account does not own, is refused
        (exit 2, naming the variable) before either suite runs; the
        fixture's own 0700 root and 0755 tests/ pass (every other test
        here)."""
        runner = self._runner()
        cases = (("group-writable root", "", 0o770),
                 ("world-writable root", "", 0o703),
                 ("group-writable tests/", "tests", 0o775),
                 ("world-writable tests/", "tests", 0o757))
        for label, rel, mode in cases:
            with self.subTest(case=label):
                root = self._extra_root()
                (root / rel).chmod(mode)
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, [], fake, extra=str(root))
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [])
                self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                self.assertIn("group- or world-writable", err)
        with self.subTest(case="owned by another account"):
            root = self._extra_root()
            other = os.lstat(root).st_uid + 1
            fake = _RecordingPopen()
            with mock.patch.object(os, "geteuid", return_value=other):
                code, out, err = self._cli(runner, [], fake, extra=str(root))
            self.assertEqual(code, 2, out + err)
            self.assertEqual(fake.commands, [])
            self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
            self.assertIn("is owned by uid %d, not by this account (uid %d)"
                          % (other - 1, other), err)

    def test_unsafe_suite_files_refused_before_any_run(self) -> None:
        """FLIP: not only the extra root and its
        tests/ but everything its child can load is checked, in the plain
        run and in --extra-suite, before anything runs (exit 2, naming the
        variable): a world-writable test file or a group-writable
        tests/__init__.py in a 0755 tests/, a symlinked test file (its
        target is not checked), a group- or world-writable directory under
        tests/ (__pycache__ among them), and, since the child's cwd is the
        root and it runs without -I, a world-writable top-level module, a
        group-writable file in a top-level package, and a symlinked
        top-level package. A change made while the public suite runs is
        refused just before the extra child starts. Entries an import
        statement cannot name are checked too
        (test_every_entry_under_the_extra_root_checked)."""
        runner = self._runner()
        outside = self._tmp_dir() / "test_real.py"
        outside.write_text(PASSING_MODULE)
        outside.chmod(0o644)
        elsewhere = self._tmp_dir()

        def world_writable_test(root):
            (root / "tests" / "test_extra_one.py").chmod(0o646)

        def group_writable_init(root):
            (root / "tests" / "__init__.py").chmod(0o664)

        def symlinked_test(root):
            (root / "tests" / "test_link.py").symlink_to(outside)

        def writable_tests_subdir(root):
            (root / "tests" / "__pycache__").mkdir()
            (root / "tests" / "__pycache__").chmod(0o757)

        def writable_top_module(root):
            (root / "helper.py").write_text("VALUE = 1\n")
            (root / "helper.py").chmod(0o646)

        def writable_package_file(root):
            (root / "helpers").mkdir()
            (root / "helpers").chmod(0o755)
            (root / "helpers" / "util.py").write_text("")
            (root / "helpers" / "util.py").chmod(0o664)

        def symlinked_top_package(root):
            (root / "shim").symlink_to(elsewhere, target_is_directory=True)

        cases = (
            ("world-writable test file", world_writable_test,
             "test_extra_one.py is group- or world-writable"),
            ("group-writable tests/__init__.py", group_writable_init,
             "__init__.py is group- or world-writable"),
            ("symlinked test file", symlinked_test,
             "test_link.py is a symlink"),
            ("world-writable tests/__pycache__", writable_tests_subdir,
             "__pycache__ is group- or world-writable"),
            ("world-writable top-level module", writable_top_module,
             "helper.py is group- or world-writable"),
            ("group-writable file in a top-level package",
             writable_package_file, "util.py is group- or world-writable"),
            ("symlinked top-level package", symlinked_top_package,
             "shim is a symlink"),
        )
        for label, make, reason in cases:
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root()
                    make(root)
                    fake = _RecordingPopen()
                    code, out, err = self._cli(runner, argv, fake,
                                               extra=str(root))
                    self.assertEqual(code, 2, out + err)
                    self.assertEqual(fake.commands, [],
                                     "an unsafe extra suite file must be "
                                     "refused before any suite runs")
                    self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                    self.assertIn(reason, err)
        with self.subTest(case="made world-writable during the public run"):
            root = self._extra_root()

            def loosen(launched):
                if launched == 0:
                    (root / "tests" / "test_extra_one.py").chmod(0o646)

            fake = _RecordingPopen(on_launch=loosen)
            code, out, err = self._cli(runner, [], fake, extra=str(root))
            self.assertEqual(code, 2, out + err)
            self.assertEqual(len(fake.commands), 1)
            self.assertIn("test_extra_one.py is group- or world-writable", err)
            self.assertIn("Suite results: public exit 0, extra exit 2", out)

    def test_every_entry_under_the_extra_root_checked(self) -> None:
        """FLIP: every entry under the extra root is checked, whatever its
        name, not only tests/ and the top-level entries an import
        statement can name. importlib.import_module loads a package whose
        name is not an identifier (build-output, shown here in a child),
        and any file can be loaded by its path, so a group-writable
        build-output/__init__.py, a world-writable build-output, .cache or
        README.md, a symlinked dot-directory and a symlink inside one are
        each refused before anything runs (exit 2, naming the variable),
        in the plain run and in --extra-suite. The same entries, safe,
        are accepted. A prior runner skipped every such entry, so a
        writable build-output package that a test imports ran unchecked.
        A top-level .git directory, walked the same way, is
        test_top_level_git_directory_walked_like_any_other_entry's and
        test_top_level_git_config_and_hooks_checked's."""
        runner = self._runner()
        elsewhere = self._tmp_dir()

        def package(root, init_mode=0o644, dir_mode=0o755):
            (root / "build-output").mkdir()
            (root / "build-output" / "__init__.py").write_text("VALUE = 1\n")
            (root / "build-output" / "__init__.py").chmod(init_mode)
            (root / "build-output").chmod(dir_mode)

        with self.subTest(case="importlib loads a non-identifier package"):
            root = self._extra_root()
            package(root)
            loaded = subprocess.run(
                [sys.executable, "-I", "-c",
                 "import importlib, sys\n"
                 "sys.path.insert(0, sys.argv[1])\n"
                 "print(importlib.import_module('build-output').VALUE)\n",
                 str(root)],
                capture_output=True, text=True, env=_minimal_environ(),
                timeout=60)
            self.assertEqual(loaded.stdout.strip(), "1", loaded.stderr)

        def group_writable_package_init(root):
            package(root, init_mode=0o664)

        def world_writable_package_dir(root):
            package(root, dir_mode=0o777)

        def world_writable_dot_dir(root):
            (root / ".cache").mkdir()
            (root / ".cache").chmod(0o777)

        def world_writable_readme(root):
            (root / "README.md").write_text("notes\n")
            (root / "README.md").chmod(0o666)

        def symlinked_dot_dir(root):
            (root / ".venv").symlink_to(elsewhere, target_is_directory=True)

        def symlink_in_dot_dir(root):
            (root / ".venv" / "bin").mkdir(parents=True)
            (root / ".venv").chmod(0o755)
            (root / ".venv" / "bin").chmod(0o755)
            (root / ".venv" / "bin" / "python").symlink_to(sys.executable)

        cases = (
            ("group-writable __init__.py of a non-identifier package",
             group_writable_package_init,
             "build-output/__init__.py is group- or world-writable"),
            ("world-writable non-identifier package directory",
             world_writable_package_dir,
             "build-output is group- or world-writable"),
            ("world-writable dot-directory", world_writable_dot_dir,
             ".cache is group- or world-writable"),
            ("world-writable README.md", world_writable_readme,
             "README.md is group- or world-writable"),
            ("symlinked dot-directory", symlinked_dot_dir,
             ".venv is a symlink"),
            ("symlink inside a dot-directory", symlink_in_dot_dir,
             "bin/python is a symlink"),
        )
        for label, make, reason in cases:
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root()
                    make(root)
                    fake = _RecordingPopen()
                    code, out, err = self._cli(runner, argv, fake,
                                               extra=str(root))
                    self.assertEqual(code, 2, out + err)
                    self.assertEqual(fake.commands, [],
                                     "an unsafe entry under the extra root "
                                     "must be refused before any suite runs")
                    self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                    self.assertIn(reason, err)
        with self.subTest(case="the same entries, safe, are accepted"):
            root = self._extra_root()
            package(root)
            (root / ".cache").mkdir()
            (root / ".cache").chmod(0o755)
            (root / "README.md").write_text("notes\n")
            (root / "README.md").chmod(0o644)
            fake = _RecordingPopen()
            code, out, err = self._cli(runner, [], fake, extra=str(root))
            self.assertEqual(code, 0, out + err)
            self.assertEqual(len(fake.commands), 2)

    def test_top_level_git_directory_walked_like_any_other_entry(self) -> None:
        """FLIP: a .git directory directly under the extra root is walked
        like every other entry, at every depth, with the same owner, mode
        and symlink rules, since git reads or runs many files there by
        fixed name (the index, config.worktree, commondir,
        info/attributes, and each submodule's config and hooks under
        modules/). So a group-writable .git/index, .git/config.worktree,
        .git/commondir, .git/modules/x/config or .git/info/attributes, a
        group-writable object directory and a symlink under .git/refs,
        each beside a safe config and hook, are refused before anything
        runs (exit 2, naming the variable), in the plain run and in
        --extra-suite. A prior runner checked only .git's own owner and
        mode, its config and its hooks, skipped the rest, and accepted
        each of these. A symlinked .git, a symlink in a .git below the
        top level and one in a top-level directory whose name only begins
        with .git are still refused. A root whose repository was made
        under umask 022 with git init and a commit is accepted (that case
        passes with the prior runner too: it guards against refusing
        what git writes under umask 022)."""
        runner = self._runner()
        elsewhere = self._tmp_dir()

        def git_dir(root):
            git = root / ".git"
            (git / "hooks").mkdir(parents=True)
            git.chmod(0o755)
            (git / "hooks").chmod(0o755)
            (git / "config").write_text("[core]\n")
            (git / "config").chmod(0o644)
            (git / "hooks" / "pre-push").write_text("#!/bin/sh\nexit 0\n")
            (git / "hooks" / "pre-push").chmod(0o755)
            return git

        def group_writable_file(rel):
            def make(root):
                git = git_dir(root)
                path = git / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                directory = path.parent
                while directory != git:
                    directory.chmod(0o755)
                    directory = directory.parent
                path.write_text("")
                path.chmod(0o664)
            return make

        def group_writable_object_dir(root):
            objects = git_dir(root) / "objects"
            (objects / "ab").mkdir(parents=True)
            objects.chmod(0o755)
            (objects / "ab").chmod(0o775)

        def symlink_under_refs(root):
            refs = git_dir(root) / "refs"
            refs.mkdir()
            refs.chmod(0o755)
            (refs / "link").symlink_to(elsewhere)

        def symlinked_git(root):
            (root / ".git").symlink_to(elsewhere, target_is_directory=True)

        def symlink_in_nested_git(root):
            (root / "vendor" / ".git").mkdir(parents=True)
            (root / "vendor").chmod(0o755)
            (root / "vendor" / ".git").chmod(0o755)
            (root / "vendor" / ".git" / "link").symlink_to(elsewhere)

        def symlink_in_git_prefixed_dir(root):
            git_dir(root)
            (root / ".github").mkdir()
            (root / ".github").chmod(0o755)
            (root / ".github" / "link").symlink_to(elsewhere)

        writable = "is group- or world-writable (mode %04o)"
        cases = (
            ("group-writable .git/index", group_writable_file("index"),
             ".git/index", writable % 0o664),
            ("group-writable .git/config.worktree",
             group_writable_file("config.worktree"),
             ".git/config.worktree", writable % 0o664),
            ("group-writable .git/commondir", group_writable_file("commondir"),
             ".git/commondir", writable % 0o664),
            ("group-writable .git/modules/x/config",
             group_writable_file("modules/x/config"),
             ".git/modules/x/config", writable % 0o664),
            ("group-writable .git/info/attributes",
             group_writable_file("info/attributes"),
             ".git/info/attributes", writable % 0o664),
            ("group-writable object directory", group_writable_object_dir,
             ".git/objects/ab", writable % 0o775),
            ("symlink under .git/refs", symlink_under_refs,
             ".git/refs/link", "is a symlink"),
            ("symlinked .git", symlinked_git, ".git", "is a symlink"),
            ("symlink in a .git below the top level", symlink_in_nested_git,
             "vendor/.git/link", "is a symlink"),
            ("symlink in a directory named .github",
             symlink_in_git_prefixed_dir, ".github/link", "is a symlink"),
        )
        for label, make, rel, reason in cases:
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root(git=False)
                    make(root)
                    fake = _RecordingPopen()
                    code, out, err = self._cli(runner, argv, fake,
                                               extra=str(root))
                    self.assertEqual(code, 2, out + err)
                    self.assertEqual(fake.commands, [],
                                     "an unsafe entry under .git must be "
                                     "refused before any suite runs")
                    self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                    self.assertIn("%s %s" % (root / rel, reason), err)
        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="a repository made under umask 022 with "
                                   "git init and a commit is accepted",
                              argv=argv):
                if shutil.which("git") is None:
                    self.skipTest("git is not installed")
                root = self._extra_root(git=False)
                git_env = dict(_minimal_environ(), HOME=str(self._tmp_dir()),
                               GIT_CONFIG_NOSYSTEM="1",
                               GIT_CONFIG_GLOBAL=os.devnull,
                               GIT_AUTHOR_NAME="Fixture",
                               GIT_AUTHOR_EMAIL="fixture@example.com",
                               GIT_COMMITTER_NAME="Fixture",
                               GIT_COMMITTER_EMAIL="fixture@example.com")
                old = os.umask(0o022)
                try:
                    for args in (["init", "-q"], ["add", "-A"],
                                 ["commit", "-qm", "Fixture suite"]):
                        subprocess.run(["git", *args], cwd=root, env=git_env,
                                       check=True, capture_output=True,
                                       text=True, timeout=60)
                finally:
                    os.umask(old)
                for rel in ("config", "hooks", "index", "COMMIT_EDITMSG",
                            "objects", "refs/heads"):
                    self.assertTrue(os.path.lexists(root / ".git" / rel),
                                    "git left no .git/%s" % rel)
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, argv, fake,
                                           extra=str(root))
                self.assertEqual(code, 0, out + err)
                self.assertEqual(len(fake.commands), 1 if argv else 2)

    def test_git_redirect_out_of_the_extra_root_refused(self) -> None:
        """FLIP: git can be pointed out of the extra root, at a repository
        none of these checks reach, by a top-level .git that is a regular
        file (a gitfile, whose gitdir: line names the git directory) or by
        a .git/commondir (git then reads that directory's config, hooks,
        objects and refs). So a 0644 gitfile is refused, and so is a 0644
        .git/commondir in an otherwise usable .git, whether it names
        another repository's .git (git, with discovery pinned to the
        root's .git, reports that directory as the common directory) or a
        directory that is not a repository (git then takes the .git for
        none), before anything runs (exit 2, naming the variable, with a
        one-line reason), in the plain run and in --extra-suite; and so
        are roots that git itself made under umask 022 with a gitfile: a
        linked worktree (git worktree add) and git init
        --separate-git-dir. A prior runner checked only these files' own
        owner, mode and type, and accepted each root. A root whose
        repository was made under umask 022 with git init and a commit is
        still accepted
        (test_top_level_git_directory_walked_like_any_other_entry); a
        group-writable commondir is still refused for its mode first."""
        runner = self._runner()
        outside = self._tmp_dir()
        (outside / "config").write_text("[core]\n")
        (outside / "config").chmod(0o666)
        other = self._tmp_dir()
        self._hand_made_git(other)
        gitfile_reason = ("is a regular file (a gitfile), whose gitdir: line "
                          "can point git at a directory outside the extra "
                          "root that these checks do not cover")
        common_reason = ("is not the common directory git reports (%s), so "
                         "git reads its config, hooks, objects and refs "
                         "from that directory" % (other / ".git"))
        not_a_repository = ("is not a repository git accepts (git rev-parse "
                            "exited 128")

        def assert_refused(root, argv, rel, reason):
            fake = _RecordingPopen()
            code, out, err = self._cli(runner, argv, fake, extra=str(root))
            self.assertEqual(code, 2, out + err)
            self.assertEqual(fake.commands, [],
                             "a .git that points git out of the extra root "
                             "must be refused before any suite runs")
            lines = err.splitlines()
            self.assertEqual(len(lines), 1, err)
            self.assertTrue(lines[0].startswith(
                "REFUSED: GRC_EXTRA_SUITE_ROOT="), err)
            self.assertIn("%s %s" % (root / rel, reason), lines[0])

        def gitfile(root):
            (root / ".git").write_text("gitdir: %s\n" % outside)
            (root / ".git").chmod(0o644)

        def commondir(target):
            def make(root):
                path = root / ".git" / "commondir"
                path.write_text("%s\n" % target)
                path.chmod(0o644)
            return make

        cases = (("gitfile .git", gitfile, False, gitfile_reason),
                 (".git/commondir naming another repository",
                  commondir(other / ".git"), True, common_reason),
                 (".git/commondir naming a directory that is not a "
                  "repository", commondir(outside), True, not_a_repository))
        for label, make, with_git, reason in cases:
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root(git=with_git)
                    make(root)
                    assert_refused(root, argv, ".git", reason)

        def git(cwd, *args):
            env = dict(_minimal_environ(), HOME=str(self._tmp_dir()),
                       GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                       GIT_AUTHOR_NAME="Fixture",
                       GIT_AUTHOR_EMAIL="fixture@example.com",
                       GIT_COMMITTER_NAME="Fixture",
                       GIT_COMMITTER_EMAIL="fixture@example.com")
            subprocess.run(["git", *args], cwd=cwd, env=env, check=True,
                           capture_output=True, text=True, timeout=60)

        def linked_worktree():
            main = self._extra_root(git=False)
            git(main, "init", "-q")
            git(main, "add", "-A")
            git(main, "commit", "-qm", "Fixture suite")
            root = self._tmp_dir() / "worktree"
            git(main, "worktree", "add", "-q", str(root))
            return root

        def separate_git_dir():
            root = self._extra_root(git=False)
            git(root, "init", "-q", "--separate-git-dir",
                str(self._tmp_dir() / "separate.git"))
            return root

        for label, make in (("git worktree add", linked_worktree),
                            ("git init --separate-git-dir",
                             separate_git_dir)):
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case="%s under umask 022" % label,
                                  argv=argv):
                    if shutil.which("git") is None:
                        self.skipTest("git is not installed")
                    old = os.umask(0o022)
                    try:
                        root = make()
                    finally:
                        os.umask(old)
                    self.assertTrue((root / ".git").is_file(),
                                    "git left no gitfile at %s" % root)
                    assert_refused(root, argv, ".git", gitfile_reason)

    def _hand_made_git(self, root: Path) -> Path:
        """A 0755 .git holding what git needs to take it for a repository
        (a HEAD file, objects/ with info/, refs/heads/) and a 0644
        config, with no gitfile, commondir or alternates."""
        git = root / ".git"
        for rel in ("objects/info", "refs/heads"):
            (git / rel).mkdir(parents=True)
        for directory in (git, git / "objects", git / "objects" / "info",
                          git / "refs", git / "refs" / "heads"):
            directory.chmod(0o755)
        (git / "HEAD").write_text("ref: refs/heads/main\n")
        (git / "config").write_text("[core]\n")
        for name in ("HEAD", "config"):
            (git / name).chmod(0o644)
        return git

    def _assert_one_line_refusal(self, runner, root, argv, rel, reason):
        fake = _RecordingPopen()
        code, out, err = self._cli(runner, argv, fake, extra=str(root))
        self.assertEqual(code, 2, out + err)
        self.assertEqual(fake.commands, [],
                         "the extra root must be refused before any suite "
                         "runs")
        lines = err.splitlines()
        self.assertEqual(len(lines), 1, err)
        self.assertTrue(lines[0].startswith("REFUSED: GRC_EXTRA_SUITE_ROOT="),
                        err)
        self.assertIn("%s %s" % (root / rel, reason), lines[0])

    @staticmethod
    def _git_env(home: Path) -> dict[str, str]:
        return dict(_minimal_environ(), HOME=str(home),
                    GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                    GIT_AUTHOR_NAME="Fixture",
                    GIT_AUTHOR_EMAIL="fixture@example.com",
                    GIT_COMMITTER_NAME="Fixture",
                    GIT_COMMITTER_EMAIL="fixture@example.com")

    def test_git_object_alternates_in_the_extra_root_refused(self) -> None:
        """FLIP: a .git/objects/info/alternates file makes git read
        objects from the directories it names, and a
        .git/objects/info/http-alternates file makes git's dumb HTTP
        transport read objects from the places it names, which none of
        these checks reach (git clone --shared and --reference write an
        alternates file). Git, asked about the root's .git, reports the
        same directories with either file present, so each is refused by
        name: a 0644 alternates or http-alternates file in an otherwise
        usable .git is refused, whether it is empty or names another
        repository's objects, before anything runs (exit 2, naming the
        variable, with a one-line reason), in the plain run and in
        --extra-suite, and so is a root that git clone --shared made under
        umask 022. A prior runner accepted each http-alternates root, and
        an earlier one each alternates root too. The same .git without
        either file is accepted."""
        runner = self._runner()
        outside = self._tmp_dir()
        (outside / "objects").mkdir()
        info = Path(".git") / "objects" / "info"
        reasons = {
            "alternates": ("exists, so git reads objects from the "
                           "directories it names, which these checks do "
                           "not cover"),
            "http-alternates": ("exists, so git's dumb HTTP transport reads "
                                "objects from the places it names, which "
                                "these checks do not cover"),
        }

        def with_file(name, text):
            def make(root):
                path = root / info / name
                path.write_text(text)
                path.chmod(0o644)
            return make

        for label, name, make in (
                ("empty alternates file", "alternates",
                 with_file("alternates", "")),
                ("alternates file naming another repository's objects",
                 "alternates",
                 with_file("alternates", "%s\n" % (outside / "objects"))),
                ("empty http-alternates file", "http-alternates",
                 with_file("http-alternates", "")),
                ("http-alternates file naming another repository's objects",
                 "http-alternates",
                 with_file("http-alternates",
                           "%s\n" % (outside / "objects")))):
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root()
                    make(root)
                    self._assert_one_line_refusal(runner, root, argv,
                                                  info / name, reasons[name])
        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="git clone --shared under umask 022",
                              argv=argv):
                if shutil.which("git") is None:
                    self.skipTest("git is not installed")
                env = self._git_env(self._tmp_dir())
                source = self._extra_root(git=False)
                root = self._tmp_dir() / "shared"
                old = os.umask(0o022)
                try:
                    for args in (["init", "-q"], ["add", "-A"],
                                 ["commit", "-qm", "Fixture suite"]):
                        subprocess.run(["git", *args], cwd=source, env=env,
                                       check=True, capture_output=True,
                                       text=True, timeout=60)
                    subprocess.run(["git", "clone", "-q", "--shared",
                                    str(source), str(root)],
                                   env=env, check=True, capture_output=True,
                                   text=True, timeout=60)
                finally:
                    os.umask(old)
                self.assertTrue((root / info / "alternates").is_file(),
                                "git clone --shared left no %s"
                                % (info / "alternates"))
                self._assert_one_line_refusal(runner, root, argv,
                                              info / "alternates",
                                              reasons["alternates"])
        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="the same .git without either file is "
                                   "accepted", argv=argv):
                root = self._extra_root()
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, argv, fake,
                                           extra=str(root))
                self.assertEqual(code, 0, out + err)
                self.assertEqual(len(fake.commands), 1 if argv else 2)

    def test_extra_root_laid_out_as_a_bare_repository_refused(self) -> None:
        """FLIP: git takes a directory that holds a HEAD file, objects and
        refs (or a commondir naming a directory that holds them) for a
        bare repository, and git started there with no usable .git uses
        it as one whatever GIT_CEILING_DIRECTORIES says, so a top-level
        objects/info/alternates or commondir then points git at another
        repository's objects or metadata. So a root whose top level holds
        a HEAD is refused before anything runs (exit 2, naming the
        variable, with a one-line reason), in the plain run and in
        --extra-suite: with no .git and a top-level objects/info/alternates
        naming another repository's objects, with no .git and a top-level
        commondir naming another repository's .git, and beside a usable
        .git, which every other check accepts. A prior runner accepted
        the first two; git with the child's ceiling takes the first for
        its repository, shown here."""
        runner = self._runner()
        other = self._tmp_dir()
        self._hand_made_git(other)
        reason = ("exists, so git can take the extra root itself for a "
                  "bare repository")

        def bare(pointer):
            def make(root):
                (root / "HEAD").write_text("ref: refs/heads/main\n")
                (root / "HEAD").chmod(0o644)
                for rel in ("objects/info", "refs/heads"):
                    (root / rel).mkdir(parents=True)
                for rel in ("objects", "objects/info", "refs", "refs/heads"):
                    (root / rel).chmod(0o755)
                if pointer is not None:
                    path, target = {
                        "alternates": (root / "objects" / "info" /
                                       "alternates",
                                       other / ".git" / "objects"),
                        "commondir": (root / "commondir", other / ".git"),
                    }[pointer]
                    path.write_text("%s\n" % target)
                    path.chmod(0o644)
            return make

        cases = (("no .git, top-level objects/info/alternates",
                  bare("alternates"), False),
                 ("no .git, top-level commondir", bare("commondir"), False),
                 ("a usable .git beside the layout", bare(None), True))
        for label, make, with_git in cases:
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root(git=with_git)
                    make(root)
                    self._assert_one_line_refusal(runner, root, argv,
                                                  "HEAD", reason)
        with self.subTest(case="git takes such a root for its repository"):
            if shutil.which("git") is None:
                self.skipTest("git is not installed")
            root = self._extra_root(git=False)
            bare("alternates")(root)
            found = subprocess.run(
                ["git", "rev-parse", "--absolute-git-dir"], cwd=root,
                env=dict(self._git_env(self._tmp_dir()),
                         GIT_CEILING_DIRECTORIES=str(root.parent)),
                capture_output=True, text=True, timeout=60)
            self.assertEqual(found.stdout.strip(), str(root), found.stderr)

    def test_no_usable_git_in_the_extra_root_refused(self) -> None:
        """FLIP: git run in a directory that has no .git, or whose .git it
        does not take for a repository, uses a repository it finds in the
        directories above, which none of these checks cover. So a root
        with no .git, and a .git directory with no HEAD file, no objects
        directory, no refs directory or a HEAD git rejects, are each
        refused before anything runs (exit 2, naming the variable, with a
        one-line reason), in the plain run and in --extra-suite; for a
        .git directory, git with discovery pinned to it decides. A prior
        runner accepted a root with no .git and a .git whose HEAD git
        rejects. The extra child's environment still sets
        GIT_CEILING_DIRECTORIES to the root's parent, replacing an
        inherited value, so git run in the root after its .git is gone
        finds no repository instead of the enclosing one (without it, git
        finds the enclosing one). A root whose repository was made under
        umask 022 with git init and a commit is still accepted
        (test_top_level_git_directory_walked_like_any_other_entry)."""
        runner = self._runner()
        no_git = ("does not exist, so git run in the extra root would use a "
                  "repository it finds in the directories above it")
        not_a_repository = ("is not a repository git accepts (git rev-parse "
                            "exited 128")

        def without(name):
            def make(root):
                path = root / ".git" / name
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
            return make

        def rejected_head(root):
            (root / ".git" / "HEAD").write_text("not a ref\n")

        cases = [("no .git", None, False, no_git)]
        cases += [(".git with no %s" % name, without(name), True,
                   not_a_repository)
                  for name in ("HEAD", "objects", "refs")]
        cases.append((".git with a HEAD git rejects", rejected_head, True,
                      not_a_repository))
        for label, make, with_git, reason in cases:
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root(git=with_git)
                    if make is not None:
                        make(root)
                    self._assert_one_line_refusal(runner, root, argv,
                                                  ".git", reason)
        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="the extra child gets a ceiling",
                              argv=argv):
                enclosing = self._tmp_dir()
                root = self._extra_root(root=enclosing / "suite")
                child_env = self._extra_child_env(
                    argv, {"GIT_CEILING_DIRECTORIES": "/inherited"}, root=root)
                self.assertEqual(child_env.get("GIT_CEILING_DIRECTORIES"),
                                 str(enclosing))
                if shutil.which("git") is None:
                    self.skipTest("git is not installed")
                home = self._tmp_dir()
                old = os.umask(0o022)
                try:
                    subprocess.run(["git", "init", "-q", str(enclosing)],
                                   env=self._git_env(home), check=True,
                                   capture_output=True, text=True,
                                   timeout=60)
                finally:
                    os.umask(old)
                # As if the root's .git stopped being a repository after
                # the check.
                shutil.rmtree(root / ".git")
                rev_parse = ["git", "rev-parse", "--absolute-git-dir"]
                found = subprocess.run(rev_parse, cwd=root,
                                       env=self._git_env(home),
                                       capture_output=True, text=True,
                                       timeout=60)
                self.assertEqual(found.stdout.strip(),
                                 str(enclosing / ".git"), found.stderr)
                fenced = subprocess.run(
                    rev_parse, cwd=root,
                    env=dict(self._git_env(home), **child_env),
                    capture_output=True, text=True, timeout=60)
                self.assertNotEqual(fenced.returncode, 0, fenced.stdout)
                self.assertNotIn(str(enclosing / ".git"), fenced.stdout)

    def test_git_check_ignores_inherited_git_variables(self) -> None:
        """FLIP: the git check runs git with no inherited GIT_* variable,
        so a usable root is still accepted, in the plain run and in
        --extra-suite, with GIT_DIR, GIT_COMMON_DIR, GIT_OBJECT_DIRECTORY
        and GIT_ALTERNATE_OBJECT_DIRECTORIES exported around the runner,
        each naming another repository or its objects. The extra child
        receives none of them either
        (test_extra_child_git_selects_the_validated_repository shows git
        in a real child). A check that passed
        them to git took the other repository's common directory for the
        root's and refused the usable root."""
        other = self._tmp_dir()
        git = self._hand_made_git(other)
        exported = {"GIT_DIR": str(git), "GIT_COMMON_DIR": str(git),
                    "GIT_OBJECT_DIRECTORY": str(git / "objects"),
                    "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(git / "objects")}
        for argv in ([], ["--extra-suite"]):
            with self.subTest(argv=argv):
                child_env = self._extra_child_env(argv, exported)
                for name in exported:
                    self.assertNotIn(name, child_env)

    def test_extra_child_git_selects_the_validated_repository(self) -> None:
        """FLIP: the extra child's environment holds no inherited GIT_*
        variable, in the plain run and in --extra-suite. With variables
        exported around the runner that select another repository
        (GIT_DIR, GIT_WORK_TREE, GIT_COMMON_DIR, GIT_INDEX_FILE,
        GIT_NAMESPACE, GIT_DISCOVERY_ACROSS_FILESYSTEM), another object
        store (GIT_OBJECT_DIRECTORY, GIT_ALTERNATE_OBJECT_DIRECTORIES,
        GIT_NO_REPLACE_OBJECTS, GIT_REPLACE_REF_BASE) or other
        configuration (GIT_CONFIG_GLOBAL, GIT_CONFIG_SYSTEM,
        GIT_CONFIG_NOSYSTEM, GIT_CONFIG_COUNT with GIT_CONFIG_KEY_0 and
        GIT_CONFIG_VALUE_0, GIT_CONFIG_PARAMETERS), its only GIT_*
        variables are the GIT_CEILING_DIRECTORIES and GIT_NO_LAZY_FETCH
        the runner sets, and the public child's launch is unchanged.
        Shown with a real --extra-suite run: the root is a repository
        git made and committed to under umask 022, and the exported
        variables name another repository, with a commit of its own and
        a config value that the exported configuration sets too. Git
        that the extra suite runs in the root reports the root's own
        work tree, git directory, common directory, objects directory
        and index, resolves HEAD to the root's own commit, cannot read
        the other repository's commit, and reads none of the exported
        config values. A prior runner passed every inherited GIT_*
        variable through, so the extra suite's git used the other
        repository and the run failed."""
        if shutil.which("git") is None:
            self.skipTest("git is not installed")
        home = self._tmp_dir()
        env = self._git_env(home)

        def git(cwd, *args):
            result = subprocess.run(["git", *args], cwd=cwd, env=env,
                                    capture_output=True, text=True,
                                    timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout

        other = self._extra_root(git=False)
        old = os.umask(0o022)
        try:
            git(other, "init", "-q")
            git(other, "config", "grc.planted", "other repository")
            git(other, "add", "-A")
            git(other, "commit", "-qm", "Other repository")
        finally:
            os.umask(old)
        other_head = git(other, "rev-parse", "HEAD").strip()
        other_git = other / ".git"
        planted = self._tmp_dir() / "planted.gitconfig"
        planted.write_text("[grc]\n\tplanted = exported config file\n")
        planted.chmod(0o644)
        exported = {
            "GIT_DIR": str(other_git), "GIT_WORK_TREE": str(other),
            "GIT_COMMON_DIR": str(other_git),
            "GIT_INDEX_FILE": str(other_git / "index"),
            "GIT_NAMESPACE": "planted",
            "GIT_DISCOVERY_ACROSS_FILESYSTEM": "1",
            "GIT_OBJECT_DIRECTORY": str(other_git / "objects"),
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(other_git / "objects"),
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_REPLACE_REF_BASE": "refs/planted/",
            "GIT_CONFIG_GLOBAL": str(planted),
            "GIT_CONFIG_SYSTEM": str(planted),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "grc.planted",
            "GIT_CONFIG_VALUE_0": "exported count",
            "GIT_CONFIG_PARAMETERS": "'grc.planted'='exported parameters'",
        }
        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="recorded environment", argv=argv):
                child_env = self._extra_child_env(argv, exported)
                self.assertEqual(
                    sorted(name for name in child_env
                           if name.startswith("GIT_")),
                    ["GIT_CEILING_DIRECTORIES", "GIT_NO_LAZY_FETCH"])
        with self.subTest(case="real child"):
            root = self._extra_root(("test_git_selects_root.py",), body=(
                "import os\n"
                "import subprocess\n"
                "import unittest\n\n\n"
                "def git(*args):\n"
                "    return subprocess.run(['git', *args], capture_output=True,\n"
                "                          text=True, timeout=60)\n\n\n"
                "class GitSelectsTheRoot(unittest.TestCase):\n"
                "    def test_git_uses_the_validated_repository(self):\n"
                "        root = os.path.realpath(os.getcwd())\n"
                "        dot_git = os.path.join(root, '.git')\n"
                "        found = git('rev-parse', '--path-format=absolute',\n"
                "                    '--show-toplevel', '--git-dir',\n"
                "                    '--git-common-dir', '--git-path', 'objects',\n"
                "                    '--git-path', 'index')\n"
                "        self.assertEqual(found.returncode, 0, found.stderr)\n"
                "        self.assertEqual(found.stdout.splitlines(), [\n"
                "            root, dot_git, dot_git,\n"
                "            os.path.join(dot_git, 'objects'),\n"
                "            os.path.join(dot_git, 'index')])\n"
                "        with open(os.path.join(dot_git, 'HEAD')) as f:\n"
                "            ref = f.read().split()[1]\n"
                "        with open(os.path.join(dot_git, ref)) as f:\n"
                "            own = f.read().strip()\n"
                "        head = git('rev-parse', 'HEAD')\n"
                "        self.assertEqual(head.stdout.strip(), own, head.stderr)\n"
                "        other = git('cat-file', '-e', %r)\n"
                "        self.assertNotEqual(other.returncode, 0,\n"
                "                            'read the other repository commit')\n"
                "        planted = git('config', '--get', 'grc.planted')\n"
                "        self.assertEqual(planted.returncode, 1, planted.stdout)\n"
                "        self.assertEqual(planted.stdout, '')\n" % other_head),
                git=False)
            old = os.umask(0o022)
            try:
                git(root, "init", "-q")
                git(root, "add", "-A")
                git(root, "commit", "-qm", "Validated repository")
            finally:
                os.umask(old)
            code, out, err = self._cli(
                self._runner(), ["--extra-suite"], subprocess.Popen,
                extra=str(root), more=dict(exported, HOME=str(home)))
            self.assertEqual(code, 0, out + err)
            self.assertIn("tests.test_git_selects_root", out)
            self.assertIn("Ran 1 test in", err)

    def test_promisor_remote_in_the_extra_root_refused(self) -> None:
        """FLIP: a config that sets extensions.partialClone, a
        remote.<name>.promisor or a remote.<name>.partialCloneFilter
        makes git fetch each object missing from the root's .git from
        that promisor remote whenever it looks the object up, and the
        remote's URL can name another repository, which none of these
        checks reach; git reports the same directories with or without
        any of these settings. So a .git whose config sets any one of
        them, whatever its value, directly or through an include.path
        file outside the root, is refused before anything runs (exit 2,
        naming the variable, with a one-line reason), in the plain run
        and in --extra-suite, and so is a root that git itself made under
        umask 022 and set up as a partial clone of another repository,
        whose object git in that root then reads (shown here). A prior
        runner accepted each root, and the one before this change still
        accepted a partialCloneFilter alone, through which git fetches
        another repository's object
        (test_extra_root_check_runs_git_without_lazy_fetch shows it). A
        remote with no promisor setting is still accepted."""
        runner = self._runner()
        other = self._tmp_dir()
        include = self._tmp_dir() / "promisor.cfg"
        include.write_text('[remote "origin"]\n\tpromisor = true\n'
                           "\turl = %s\n" % other)
        include.chmod(0o644)
        reason = "has a config that sets %s, so git fetches each object"

        def config(text):
            def make(root):
                (root / ".git" / "config").write_text("[core]\n" + text)
            return make

        cases = (
            ("extensions.partialClone",
             config("[extensions]\n\tpartialClone = origin\n"
                    '[remote "origin"]\n\turl = %s\n' % other),
             "extensions.partialclone"),
            ("remote.<name>.promisor",
             config('[remote "origin"]\n\tpromisor = true\n'
                    "\turl = %s\n" % other),
             "remote.origin.promisor"),
            ("remote.<name>.promisor set to false",
             config('[remote "origin"]\n\tpromisor = false\n'),
             "remote.origin.promisor"),
            ("remote.<name>.partialCloneFilter alone",
             config('[remote "origin"]\n\turl = %s\n'
                    "\tpartialCloneFilter = blob:none\n" % other),
             "remote.origin.partialclonefilter"),
            ("both",
             config("[extensions]\n\tpartialClone = origin\n"
                    '[remote "origin"]\n\tpromisor = true\n'
                    "\turl = %s\n" % other),
             "extensions.partialclone, remote.origin.promisor"),
            ("remote.<name>.promisor in an include.path file",
             config("[include]\n\tpath = %s\n" % include),
             "remote.origin.promisor"))
        for label, make, names in cases:
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root()
                    make(root)
                    self._assert_one_line_refusal(runner, root, argv, ".git",
                                                  reason % names)
        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="a remote with no promisor setting is "
                                   "accepted", argv=argv):
                root = self._extra_root()
                config('[remote "origin"]\n\turl = %s\n' % other)(root)
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, argv, fake,
                                           extra=str(root))
                self.assertEqual(code, 0, out + err)
                self.assertEqual(len(fake.commands), 1 if argv else 2)
        with self.subTest(case="a partial clone git made under umask 022"):
            if shutil.which("git") is None:
                self.skipTest("git is not installed")
            env = self._git_env(self._tmp_dir())

            def git(cwd, *args):
                result = subprocess.run(["git", *args], cwd=cwd, env=env,
                                        capture_output=True, text=True,
                                        timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout

            source = self._extra_root(git=False)
            root = self._extra_root(git=False)
            old = os.umask(0o022)
            try:
                git(source, "init", "-q")
                git(source, "add", "-A")
                git(source, "commit", "-qm", "Other repository")
                blob = git(source, "rev-parse",
                           "HEAD:tests/test_extra_one.py").strip()
                git(root, "init", "-q")
                git(root, "config", "extensions.partialClone", "origin")
                git(root, "config", "remote.origin.url", str(source))
            finally:
                os.umask(old)
            for argv in ([], ["--extra-suite"]):
                self._assert_one_line_refusal(
                    runner, root, argv, ".git",
                    reason % "extensions.partialclone")
            read = subprocess.run(
                ["git", "cat-file", "-p", blob], cwd=root,
                env=dict(env, GIT_CEILING_DIRECTORIES=str(root.parent)),
                capture_output=True, text=True, timeout=60)
            self.assertEqual(read.returncode, 0, read.stderr)
            self.assertEqual(read.stdout, PASSING_MODULE)

    def test_extra_root_check_runs_git_without_lazy_fetch(self) -> None:
        """FLIP: every git command the extra-root check runs (git
        rev-parse and git config) has GIT_NO_LAZY_FETCH=1 in its
        environment, in place of an inherited value like every other
        GIT_* variable, in the plain run and in --extra-suite, so a
        lookup of an object missing from the root's .git fails instead
        of fetching the object from another repository. Git honours the
        variable: in a repository that git made under umask 022 and
        whose config names a remote with only a partialCloneFilter, git
        cat-file fails to read another repository's object with the
        variable set and reads it without it (shown here); the check
        refuses that root for the setting. A prior runner ran the
        check's git without the variable."""
        runner = self._runner()
        real_run = subprocess.run
        calls = []

        def recording_run(cmd, *args, **kwargs):
            if cmd and cmd[0] == "git":
                calls.append((list(cmd), dict(kwargs.get("env") or {})))
            return real_run(cmd, *args, **kwargs)

        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="the check's git environment", argv=argv):
                root = self._extra_root()
                calls.clear()
                fake = _RecordingPopen()
                with mock.patch.object(subprocess, "run", recording_run):
                    code, out, err = self._cli(
                        runner, argv, fake, extra=str(root),
                        more={"GIT_NO_LAZY_FETCH": "0"})
                self.assertEqual(code, 0, out + err)
                self.assertEqual(len(fake.commands), 1 if argv else 2)
                ran = sorted({cmd[cmd.index("--no-replace-objects") + 1]
                              for cmd, _ in calls})
                self.assertEqual(ran, ["config", "rev-parse"], calls)
                for cmd, env in calls:
                    self.assertEqual(env.get("GIT_NO_LAZY_FETCH"), "1", cmd)
        with self.subTest(case="git honours GIT_NO_LAZY_FETCH"):
            if shutil.which("git") is None:
                self.skipTest("git is not installed")
            env = self._git_env(self._tmp_dir())
            planted = "PLANTED = 'from another repository'\n"

            def git(cwd, *args):
                result = real_run(["git", *args], cwd=cwd, env=env,
                                  capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout

            source = self._extra_root(body=planted, git=False)
            root = self._extra_root(git=False)
            old = os.umask(0o022)
            try:
                git(source, "init", "-q")
                git(source, "add", "-A")
                git(source, "commit", "-qm", "Other repository")
                blob = git(source, "rev-parse",
                           "HEAD:tests/test_extra_one.py").strip()
                git(root, "init", "-q")
                git(root, "config", "remote.origin.url", str(source))
                git(root, "config", "remote.origin.partialCloneFilter",
                    "blob:none")
            finally:
                os.umask(old)
            for argv in ([], ["--extra-suite"]):
                self._assert_one_line_refusal(
                    runner, root, argv, ".git",
                    "has a config that sets remote.origin.partialclonefilter,"
                    " so git fetches each object")
            ceiling = dict(env, GIT_CEILING_DIRECTORIES=str(root.parent))

            def cat_file(option, **more):
                return real_run(["git", "cat-file", option, blob], cwd=root,
                                env=dict(ceiling, **more),
                                capture_output=True, text=True, timeout=60)

            held = cat_file("-e", GIT_NO_LAZY_FETCH="1")
            self.assertNotEqual(held.returncode, 0,
                                "the root's .git already holds the object")
            fenced = cat_file("-p", GIT_NO_LAZY_FETCH="1")
            self.assertNotEqual(fenced.returncode, 0, fenced.stdout)
            self.assertEqual(fenced.stdout, "")
            fetched = cat_file("-p")
            self.assertEqual(fetched.returncode, 0, fetched.stderr)
            self.assertEqual(fetched.stdout, planted)

    def test_extra_child_runs_git_without_lazy_fetch(self) -> None:
        """FLIP: the extra child's environment sets GIT_NO_LAZY_FETCH to
        1, in place of an inherited value (0 here), in the plain run and
        in --extra-suite, and the public child's launch is unchanged; so
        git that the extra suite runs in the root fails on an object
        missing from the root's .git instead of fetching it. Shown with a
        real --extra-suite run: the root is a repository git made under
        umask 022 whose only setting beyond git init's is a remote, with
        a URL naming another repository and a partialCloneFilter, which
        makes it a promisor remote. The check refuses that setting by
        name before the child starts, so it is added once the checks have
        passed, as a change after the check could add it. The extra suite
        runs git cat-file -p on the other repository's object, which the
        root lacks: the read fails with no output, the object is still
        missing afterwards, and the same read without the variable then
        fetches it. A prior runner passed the inherited value through,
        and the extra suite's read fetched the object."""
        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="recorded environment", argv=argv):
                child_env = self._extra_child_env(
                    argv, {"GIT_NO_LAZY_FETCH": "0"})
                self.assertEqual(child_env.get("GIT_NO_LAZY_FETCH"), "1")
        with self.subTest(case="real child"):
            if shutil.which("git") is None:
                self.skipTest("git is not installed")
            home = self._tmp_dir()
            env = self._git_env(home)
            planted = "PLANTED = 'from another repository'\n"

            def git(cwd, *args):
                result = subprocess.run(["git", *args], cwd=cwd, env=env,
                                        capture_output=True, text=True,
                                        timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout

            source = self._extra_root(body=planted, git=False)
            old = os.umask(0o022)
            try:
                git(source, "init", "-q")
                git(source, "add", "-A")
                git(source, "commit", "-qm", "Other repository")
            finally:
                os.umask(old)
            blob = git(source, "rev-parse",
                       "HEAD:tests/test_extra_one.py").strip()
            root = self._extra_root(("test_lazy_fetch.py",), body=(
                "import subprocess\n"
                "import unittest\n\n\n"
                "class LazyFetchTests(unittest.TestCase):\n"
                "    def test_missing_object_not_fetched(self):\n"
                "        read = subprocess.run(['git', 'cat-file', '-p', %r],\n"
                "                              capture_output=True, text=True,\n"
                "                              timeout=60)\n"
                "        self.assertNotEqual(read.returncode, 0, read.stdout)\n"
                "        self.assertEqual(read.stdout, '')\n" % blob),
                git=False)
            old = os.umask(0o022)
            try:
                git(root, "init", "-q")
                git(root, "config", "remote.origin.url", str(source))
            finally:
                os.umask(old)

            def popen(cmd, **kwargs):
                # The checks have passed: the setting they refuse is added
                # now, just before the extra child starts.
                old = os.umask(0o022)
                try:
                    git(root, "config", "remote.origin.partialCloneFilter",
                        "blob:none")
                finally:
                    os.umask(old)
                return subprocess.Popen(cmd, **kwargs)

            code, out, err = self._cli(
                self._runner(), ["--extra-suite"], popen, extra=str(root),
                more={"HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1",
                      "GIT_CONFIG_GLOBAL": os.devnull,
                      "GIT_NO_LAZY_FETCH": "0"})
            self.assertEqual(code, 0, out + err)
            self.assertIn("tests.test_lazy_fetch", out)
            self.assertIn("Ran 1 test in", err)
            self.assertEqual(git(root, "config", "--get-regexp",
                                 r"^remote\.origin\."),
                             "remote.origin.url %s\n"
                             "remote.origin.partialclonefilter blob:none\n"
                             % source)

            def cat_file(option, **more):
                return subprocess.run(
                    ["git", "cat-file", option, blob], cwd=root,
                    env=dict(env, GIT_CEILING_DIRECTORIES=str(root.parent),
                             **more),
                    capture_output=True, text=True, timeout=60)

            held = cat_file("-e", GIT_NO_LAZY_FETCH="1")
            self.assertNotEqual(held.returncode, 0,
                                "the extra suite's read fetched the object")
            fetched = cat_file("-p")
            self.assertEqual(fetched.returncode, 0, fetched.stderr)
            self.assertEqual(fetched.stdout, planted)

    def test_top_level_git_config_and_hooks_checked(self) -> None:
        """FLIP: git runs the commands .git/config names and the hooks
        under .git/hooks, so a test that runs git in the extra root runs
        them as this account. The top-level .git's own owner and mode, its
        config, and its hooks and every entry under them are therefore
        checked, as is every other entry under .git
        (test_top_level_git_directory_walked_like_any_other_entry): a
        group- or world-writable .git, .git/config, hooks directory or
        hook file (one in a subdirectory of hooks too), and a symlinked
        config, hooks directory or hook, are each refused before anything
        runs (exit 2, naming the variable), in the plain run and in
        --extra-suite. So is a repository that git made under umask 022
        and then committed to under umask 002, with the index,
        COMMIT_EDITMSG and logs/HEAD group-writable: the fixture sets
        those three to mode 0664 itself after the commit (checked here),
        since whether the commit leaves them group-writable depends on
        the temporary directory's default ACL and other filesystem
        defaults (a default ACL whose mask drops group write leaves them
        0644 even under umask 002), and the one-line refusal names one
        entry under .git that is group-writable after the commit and
        that mode change. An earlier runner skipped all of .git, so
        it accepted a world-writable .git and config, and git ran what
        another account could plant there."""
        runner = self._runner()
        elsewhere = self._tmp_dir()

        def git_dir(root):
            git = root / ".git"
            (git / "hooks").mkdir(parents=True)
            git.chmod(0o755)
            (git / "hooks").chmod(0o755)
            (git / "config").write_text("[core]\n")
            (git / "config").chmod(0o644)
            (git / "hooks" / "pre-push").write_text("#!/bin/sh\nexit 0\n")
            (git / "hooks" / "pre-push").chmod(0o755)
            return git

        def chmod(rel, mode):
            def make(root):
                git_dir(root)
                (root / rel).chmod(mode)
            return make

        def writable_hook_in_subdirectory(root):
            hooks = git_dir(root) / "hooks"
            (hooks / "lib").mkdir()
            (hooks / "lib").chmod(0o755)
            (hooks / "lib" / "common.sh").write_text("exit 0\n")
            (hooks / "lib" / "common.sh").chmod(0o664)

        def symlinked_config(root):
            config = git_dir(root) / "config"
            config.unlink()
            config.symlink_to(elsewhere / "config")

        def symlinked_hooks(root):
            hooks = git_dir(root) / "hooks"
            shutil.rmtree(hooks)
            hooks.symlink_to(elsewhere, target_is_directory=True)

        def symlinked_hook(root):
            hook = git_dir(root) / "hooks" / "pre-push"
            hook.unlink()
            hook.symlink_to(elsewhere / "pre-push")

        writable = "is group- or world-writable (mode %04o)"
        cases = (
            ("group-writable .git", chmod(".git", 0o775),
             ".git", writable % 0o775),
            ("world-writable .git", chmod(".git", 0o777),
             ".git", writable % 0o777),
            ("group-writable .git/config", chmod(".git/config", 0o664),
             ".git/config", writable % 0o664),
            ("world-writable .git/config", chmod(".git/config", 0o666),
             ".git/config", writable % 0o666),
            ("world-writable hooks directory", chmod(".git/hooks", 0o777),
             ".git/hooks", writable % 0o777),
            ("group-writable hook file",
             chmod(".git/hooks/pre-push", 0o775),
             ".git/hooks/pre-push", writable % 0o775),
            ("world-writable hook file",
             chmod(".git/hooks/pre-push", 0o777),
             ".git/hooks/pre-push", writable % 0o777),
            ("group-writable file in a subdirectory of hooks",
             writable_hook_in_subdirectory,
             ".git/hooks/lib/common.sh", writable % 0o664),
            ("symlinked .git/config", symlinked_config,
             ".git/config", "is a symlink"),
            ("symlinked hooks directory", symlinked_hooks,
             ".git/hooks", "is a symlink"),
            ("symlinked hook file", symlinked_hook,
             ".git/hooks/pre-push", "is a symlink"),
        )
        for label, make, rel, reason in cases:
            for argv in ([], ["--extra-suite"]):
                with self.subTest(case=label, argv=argv):
                    root = self._extra_root(git=False)
                    make(root)
                    fake = _RecordingPopen()
                    code, out, err = self._cli(runner, argv, fake,
                                               extra=str(root))
                    self.assertEqual(code, 2, out + err)
                    self.assertEqual(fake.commands, [],
                                     "an unsafe .git, config or hook must "
                                     "be refused before any suite runs")
                    self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                    self.assertIn("%s %s" % (root / rel, reason), err)
        for argv in ([], ["--extra-suite"]):
            with self.subTest(case="a commit under umask 002 is refused",
                              argv=argv):
                if shutil.which("git") is None:
                    self.skipTest("git is not installed")
                root = self._extra_root(git=False)
                env = self._git_env(self._tmp_dir())

                def git(*args):
                    result = subprocess.run(["git", *args], cwd=root,
                                            env=env, capture_output=True,
                                            text=True, timeout=60)
                    self.assertEqual(result.returncode, 0, result.stderr)

                old = os.umask(0o022)
                try:
                    git("init", "-q")
                finally:
                    os.umask(old)
                old = os.umask(0o002)
                try:
                    git("add", "-A")
                    git("commit", "-qm", "Commit under umask 002")
                finally:
                    os.umask(old)
                dot_git = root / ".git"
                # The group-writable state this case tests is set here,
                # not left to git and the umask: a default ACL on the
                # temporary directory whose mask drops group write (or
                # another filesystem default) leaves the files the commit
                # wrote without group write even under umask 002.
                for rel in ("index", "COMMIT_EDITMSG", "logs/HEAD"):
                    (dot_git / rel).chmod(0o664)
                written = set()
                for dirpath, dirnames, filenames in os.walk(dot_git):
                    for name in dirnames + filenames:
                        path = Path(dirpath) / name
                        if os.lstat(path).st_mode & 0o020:
                            written.add(path)
                for rel in ("index", "COMMIT_EDITMSG", "logs/HEAD"):
                    self.assertIn(dot_git / rel, written,
                                  "the fixture left .git/%s without "
                                  "group write" % rel)
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, argv, fake,
                                           extra=str(root))
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [])
                lines = err.splitlines()
                self.assertEqual(len(lines), 1, err)
                self.assertTrue(
                    lines[0].startswith("REFUSED: GRC_EXTRA_SUITE_ROOT="),
                    err)
                named = [path for path in written
                         if "%s is group- or world-writable" % path
                         in lines[0]]
                self.assertEqual(len(named), 1, err)

    def test_root_owner_and_mode_checked_before_tests_lookup(self) -> None:
        """FLIP: the extra root's owner and mode are checked before its
        tests/ is looked up, and a tests/ that cannot be inspected is
        refused with the error that stopped the lookup, so a directory
        this account cannot search is refused for its real cause (exit 2,
        naming the variable), never as one with "no tests/ directory". A
        prior runner looked tests/ up first and refused another account's
        directory, or a mode 000 one, as having no tests/. A root that
        really has no tests/ is still refused as such."""
        runner = self._runner()
        with self.subTest(case="another account's root without tests/"):
            root = self._tmp_dir()
            other = os.lstat(root).st_uid + 1
            fake = _RecordingPopen()
            with mock.patch.object(os, "geteuid", return_value=other):
                code, out, err = self._cli(runner, [], fake, extra=str(root))
            self.assertEqual(code, 2, out + err)
            self.assertEqual(fake.commands, [])
            self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
            self.assertIn("is owned by uid %d, not by this account (uid %d)"
                          % (other - 1, other), err)
            self.assertNotIn("has no tests/ directory", err)
        if os.geteuid() != 0:
            with self.subTest(case="a root this account cannot search"):
                root = self._extra_root()
                root.chmod(0)
                self.addCleanup(root.chmod, 0o700)
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, [], fake, extra=str(root))
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [])
                self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                self.assertIn("tests cannot be inspected", err)
                self.assertIn("Permission denied", err)
                self.assertNotIn("has no tests/ directory", err)
        with self.subTest(case="a root with no tests/"):
            root = self._tmp_dir()
            fake = _RecordingPopen()
            code, out, err = self._cli(runner, [], fake, extra=str(root))
            self.assertEqual(code, 2, out + err)
            self.assertEqual(fake.commands, [])
            self.assertIn("%s has no tests/ directory" % root, err)

    def test_extra_child_writes_and_reads_no_bytecode_cache(self) -> None:
        """FLIP: the extra child's environment sets
        PYTHONDONTWRITEBYTECODE=1 (over an inherited empty value, which
        does not stop the writes) and drops an inherited
        PYTHONPYCACHEPREFIX (a cache directory outside the checked root);
        the public child's launch stays as it was. A real child under
        umask 002 then leaves no __pycache__ in the extra root, so a
        second run is not refused for a group-writable one. A prior runner
        passed the environment through unchanged: the first passing run
        left a 0775 tests/__pycache__ and every later run was refused."""
        runner = self._runner()
        with self.subTest(case="recorded environment"):
            root = self._extra_root()
            fake = _RecordingPopen()
            code, out, err = self._cli(
                runner, [], fake, extra=str(root),
                more={"PYTHONDONTWRITEBYTECODE": "",
                      "PYTHONPYCACHEPREFIX": str(self._tmp_dir())})
            self.assertEqual(code, 0, out + err)
            self.assertEqual(len(fake.commands), 2)
            self.assertNotIn("env", fake.kwargs[0])
            child_env = fake.kwargs[1]["env"]
            self.assertEqual(child_env["PYTHONDONTWRITEBYTECODE"], "1")
            self.assertNotIn("PYTHONPYCACHEPREFIX", child_env)
        with self.subTest(case="real child under umask 002"):
            root = self._extra_root()
            old = os.umask(0o002)
            self.addCleanup(os.umask, old)
            for run in (1, 2):
                code, out, err = self._cli(runner, ["--extra-suite"],
                                           subprocess.Popen, extra=str(root))
                self.assertEqual(code, 0, "run %d: %s" % (run, out + err))
                caches = sorted(str(p) for p in root.rglob("__pycache__"))
                self.assertEqual(caches, [], "run %d" % run)

    def _extra_child_env(self, argv, more, root=None):
        """The environment the extra child is launched with, after the
        given variables are exported with a valid extra root."""
        runner = self._runner()
        root = self._extra_root() if root is None else root
        fake = _RecordingPopen()
        code, out, err = self._cli(runner, argv, fake, extra=str(root),
                                   more=more)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(len(fake.commands), 1 if argv else 2)
        if not argv:
            self.assertNotIn("env", fake.kwargs[0])
        return fake.kwargs[-1]["env"]

    def test_extra_child_drops_the_extra_suite_variable(self) -> None:
        """FLIP: the extra child's environment has no
        GRC_EXTRA_SUITE_ROOT, in the plain run and in --extra-suite, so a
        test that runs this runner does not start the extra suite again.
        A prior runner passed it through, and each nested run reran the
        extra suite."""
        for argv in ([], ["--extra-suite"]):
            with self.subTest(argv=argv):
                child_env = self._extra_child_env(argv, {})
                self.assertNotIn("GRC_EXTRA_SUITE_ROOT", child_env)
                self.assertEqual(child_env["GRC_PUBLIC_CHECKOUT"],
                                 str(REPO_ROOT))

    def test_extra_child_drops_the_guard_clone_variable(self) -> None:
        """FLIP: the extra child's environment has no
        GRC_GUARD_CLONE_ROOT (set by the pre-push guard's step 1c for
        this runner's own check), in the plain run and in --extra-suite.
        A prior runner passed it through to the suite's tests."""
        clone = self._tmp_dir()
        for argv in ([], ["--extra-suite"]):
            with self.subTest(argv=argv):
                child_env = self._extra_child_env(
                    argv, {"GRC_GUARD_CLONE_ROOT": str(clone)})
                self.assertNotIn("GRC_GUARD_CLONE_ROOT", child_env)

    def test_extra_child_drops_pythonpath(self) -> None:
        """FLIP: the extra child's environment has no PYTHONPATH, in the
        plain run and in --extra-suite, so an inherited entry cannot put
        a directory the checks do not cover on the child's import path;
        the public child's launch is
        unchanged. A real child then cannot import a module that only an
        exported PYTHONPATH names. A prior runner passed PYTHONPATH
        through, and the real child imported that module."""
        outside = self._tmp_dir()
        (outside / "planted_outside.py").write_text("VALUE = 1\n")
        (outside / "planted_outside.py").chmod(0o644)
        for argv in ([], ["--extra-suite"]):
            with self.subTest(argv=argv, case="recorded environment"):
                child_env = self._extra_child_env(
                    argv, {"PYTHONPATH": str(outside)})
                self.assertNotIn("PYTHONPATH", child_env)
        with self.subTest(case="real child"):
            root = self._extra_root(body=(
                "import importlib.util\n"
                "import os\n"
                "import unittest\n\n\n"
                "class NoPythonPath(unittest.TestCase):\n"
                "    def test_planted_module_unreachable(self):\n"
                "        self.assertNotIn('PYTHONPATH', os.environ)\n"
                "        self.assertIsNone(importlib.util.find_spec(\n"
                "            'planted_outside'))\n"))
            code, out, err = self._cli(self._runner(), ["--extra-suite"],
                                       subprocess.Popen, extra=str(root),
                                       more={"PYTHONPATH": str(outside)})
            self.assertEqual(code, 0, out + err)

    def test_extra_root_inside_the_guard_clone_refused(self) -> None:
        """FLIP: the pre-push guard's step 1c runs
        this runner from a temporary checkout, so "inside this repository"
        there means inside that checkout; the guard names the clone being
        pushed in GRC_GUARD_CLONE_ROOT, and an extra root inside that clone
        is refused (exit 2) before anything runs, in the plain run and in
        --extra-suite, as gate 36 refuses one inside this repository. An
        empty, relative, missing or non-directory GRC_GUARD_CLONE_ROOT is
        refused too. The same root is accepted with GRC_GUARD_CLONE_ROOT
        unset, a root outside the named clone is accepted with it set, and
        with GRC_EXTRA_SUITE_ROOT unset it is not read."""
        runner = self._runner()
        clone = self._tmp_dir()
        inside = self._extra_root(root=clone / "suite")
        outside = self._extra_root()
        (clone / "a-file").write_text("not a directory\n")
        for argv in ([], ["--extra-suite"]):
            with self.subTest(argv=argv, case="inside the clone"):
                fake = _RecordingPopen()
                code, out, err = self._cli(
                    runner, argv, fake, extra=str(inside),
                    more={"GRC_GUARD_CLONE_ROOT": str(clone)})
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [])
                self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                self.assertIn("%s lies inside the clone being pushed "
                              "(GRC_GUARD_CLONE_ROOT=%s)" % (inside, clone),
                              err)
            with self.subTest(argv=argv, case="outside the clone"):
                fake = _RecordingPopen()
                code, out, err = self._cli(
                    runner, argv, fake, extra=str(outside),
                    more={"GRC_GUARD_CLONE_ROOT": str(clone)})
                self.assertEqual(code, 0, out + err)
                self.assertEqual(len(fake.commands), 2 if not argv else 1)
            with self.subTest(argv=argv, case="no clone named"):
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, argv, fake,
                                           extra=str(inside))
                self.assertEqual(code, 0, out + err)
        for value, reason in (("", "is empty or not an absolute path"),
                              ("relative/clone",
                               "is empty or not an absolute path"),
                              (str(clone / "missing"), "cannot be resolved"),
                              (str(clone / "a-file"), "is not a directory")):
            with self.subTest(clone=value):
                fake = _RecordingPopen()
                code, out, err = self._cli(
                    runner, ["--extra-suite"], fake, extra=str(outside),
                    more={"GRC_GUARD_CLONE_ROOT": value})
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [])
                self.assertIn("GRC_GUARD_CLONE_ROOT=%r %s" % (value, reason),
                              err)
        with self.subTest(case="extra suite unset"):
            fake = _RecordingPopen()
            code, out, err = self._cli(runner, [], fake,
                                       more={"GRC_GUARD_CLONE_ROOT": ""})
            self.assertEqual(code, 0, out + err)
            self.assertEqual(len(fake.commands), 1)

    def test_extra_root_checked_again_before_its_run(self) -> None:
        """FLIP: every check runs again just before the extra child
        starts, so a tests/ swapped for a symlink, or a path retargeted
        to another root, while the public suite runs is refused (exit 2)
        after the public run, and no extra child starts."""
        runner = self._runner()
        probe = self._tmp_dir() / "probe"
        try:
            probe.symlink_to(self._tmp_dir(), target_is_directory=True)
        except OSError as exc:
            self.skipTest("symlinks unavailable: %s" % exc)
        root = self._extra_root()

        def swap(launched):
            if launched == 0:
                real = root / "real-tests"
                (root / "tests").rename(real)
                (root / "tests").symlink_to(real, target_is_directory=True)

        fake = _RecordingPopen(on_launch=swap)
        code, out, err = self._cli(runner, [], fake, extra=str(root))
        self.assertEqual(code, 2, out + err)
        self.assertEqual(len(fake.commands), 1)
        self.assertIn("symlinked tests/", err)
        self.assertIn("Suite results: public exit 0, extra exit 2", out)

        first = self._extra_root()
        second = self._extra_root()
        alias = self._tmp_dir() / "alias"
        alias.symlink_to(first, target_is_directory=True)

        def retarget(launched):
            if launched == 0:
                alias.unlink()
                alias.symlink_to(second, target_is_directory=True)

        fake = _RecordingPopen(on_launch=retarget)
        code, out, err = self._cli(runner, [], fake, extra=str(alias))
        self.assertEqual(code, 2, out + err)
        self.assertEqual(len(fake.commands), 1)
        self.assertIn("no longer names %s" % first, err)
        self.assertIn("Suite results: public exit 0, extra exit 2", out)

    def test_bad_values_refused_before_any_run(self) -> None:
        """FLIP: an empty, relative, missing, non-directory, in-repository
        or tests/-less value is refused (exit 2, naming the variable)
        before either suite runs."""
        runner = self._runner()
        base = self._tmp_dir()
        (base / "a-file").write_text("not a directory\n")
        (base / "no-tests").mkdir()
        # 0700 whatever the umask, as _extra_root's roots are, so the
        # root's owner and mode check (made before tests/ is looked up)
        # passes and the case is refused for having no tests/.
        (base / "no-tests").chmod(0o700)
        cases = (
            ("empty", "", "empty"),
            ("relative", "relative/suite", "not an absolute path"),
            ("missing", str(base / "missing"), "cannot be resolved"),
            ("file", str(base / "a-file"), "is not a directory"),
            ("no tests/", str(base / "no-tests"), "has no tests/ directory"),
            ("this skill", str(SUITE_ROOT), "inside this repository"),
            ("this repository", str(REPO_ROOT), "inside this repository"),
        )
        for label, value, reason in cases:
            with self.subTest(case=label):
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, [], fake, extra=value)
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [],
                                 "a bad GRC_EXTRA_SUITE_ROOT must be refused "
                                 "before any suite runs")
                self.assertIn("REFUSED: GRC_EXTRA_SUITE_ROOT=", err)
                self.assertIn(reason, err)

    def test_symlinked_path_resolved_symlinked_tests_refused(self) -> None:
        """A symlink in the path to the extra root is allowed, and the
        resolved path is the one used and printed; a symlinked tests/
        directory is refused before any run, like a symlinked
        subdirectory."""
        runner = self._runner()
        root = self._extra_root()
        links = self._tmp_dir()
        alias = links / "alias"
        try:
            alias.symlink_to(root, target_is_directory=True)
        except OSError as exc:
            self.skipTest("symlinks unavailable: %s" % exc)
        fake = _RecordingPopen()
        code, out, err = self._cli(runner, [], fake, extra=str(alias))
        self.assertEqual(code, 0, out + err)
        self.assertEqual(fake.kwargs[1]["cwd"], str(root))
        self.assertIn("Extra suite root (GRC_EXTRA_SUITE_ROOT): %s" % root,
                      out)
        shell = links / "shell"
        shell.mkdir()
        # 0700 whatever the umask, so the root's own mode check passes and
        # the symlinked tests/ is what is refused.
        shell.chmod(0o700)
        (shell / "tests").symlink_to(root / "tests", target_is_directory=True)
        fake = _RecordingPopen()
        code, out, err = self._cli(runner, [], fake, extra=str(shell))
        self.assertEqual(code, 2, out + err)
        self.assertEqual(fake.commands, [])
        self.assertIn("symlinked tests/", err)

    def test_shard_refused_verify_shards_runs_while_set(self) -> None:
        """FLIP: --shard covers this skill's suite only, so with the
        variable set it is refused (exit 2) before any child starts, not
        run with the extra suite left out silently, in both its forms
        (--shard I/K, and --shard I/K --results-record FILE with a valid
        record token, so the refusal is the extra-suite one);
        --verify-shards runs
        no test, so it neither reads nor checks the variable (the local
        server runs it after the whole runner) and starts its selection
        child whatever the value."""
        runner = self._runner()
        root = self._extra_root()
        for argv in (["--shard", "1/6"],
                     ["--shard", "1/6", "--results-record", "f"]):
            with self.subTest(argv=argv):
                fake = _RecordingPopen()
                code, out, err = self._cli(
                    runner, argv, fake, extra=str(root),
                    more={"GRC_REGRESSION_RECORD_TOKEN": RECORD_TOKEN})
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [])
                self.assertIn("GRC_EXTRA_SUITE_ROOT is set", err)
        for value in (str(root), "", "relative/suite"):
            with self.subTest(value=value):
                fake = _RecordingPopen()
                _code, out, err = self._cli(runner, ["--verify-shards", "6"],
                                            fake, extra=value)
                self.assertEqual(len(fake.commands), 1, out + err)
                self.assertIn("verify/6", fake.commands[0])
                self.assertNotIn("GRC_EXTRA_SUITE_ROOT", err)

    def test_extra_suite_mode_runs_the_extra_suite_alone(self) -> None:
        """FLIP: --extra-suite, the pre-push guard's step 1c, runs only the
        extra root's suite, in one child whose cwd is that root and whose
        environment adds GRC_PUBLIC_CHECKOUT; the public suite is not run
        again (the guard's six shards ran it)."""
        runner = self._runner()
        root = self._extra_root(("test_extra_one.py", "test_extra_two.py"))
        fake = _RecordingPopen()
        code, out, err = self._cli(runner, ["--extra-suite"], fake,
                                   extra=str(root))
        self.assertEqual(code, 0, out + err)
        self.assertEqual(len(fake.commands), 1)
        self.assertEqual(fake.commands[0][3:],
                         ["tests.test_extra_one", "tests.test_extra_two"])
        self.assertEqual(fake.kwargs[0]["cwd"], str(root))
        self.assertEqual(fake.kwargs[0]["env"]["GRC_PUBLIC_CHECKOUT"],
                         str(REPO_ROOT))
        self.assertIn("Extra suite root (GRC_EXTRA_SUITE_ROOT): %s" % root,
                      out)
        self.assertNotIn("Suite results", out)
        for codes, want in (((1,), 1), ((2,), 2)):
            with self.subTest(codes=codes):
                fake = _RecordingPopen(codes=codes)
                code, out, err = self._cli(runner, ["--extra-suite"], fake,
                                           extra=str(root))
                self.assertEqual(code, want, out + err)

    def test_extra_suite_mode_refusals(self) -> None:
        """--extra-suite is refused (exit 2) before any child starts when
        the variable is unset, empty or otherwise bad, and with any
        further argument."""
        runner = self._runner()
        root = self._extra_root()
        cases = (("unset", ["--extra-suite"], None, "but it is unset"),
                 ("empty", ["--extra-suite"], "", "empty"),
                 ("relative", ["--extra-suite"], "relative/suite",
                  "not an absolute path"),
                 ("further argument", ["--extra-suite", "x"], str(root),
                  "usage:"))
        for label, argv, value, reason in cases:
            with self.subTest(case=label):
                fake = _RecordingPopen()
                code, out, err = self._cli(runner, argv, fake, extra=value)
                self.assertEqual(code, 2, out + err)
                self.assertEqual(fake.commands, [])
                self.assertIn(reason, err)

    def test_argument_refusals_hold_under_an_exported_root(self) -> None:
        """FLIP: RegressionGateShardTests'
        test_cli_refuses_malformed_shard_arguments scrubs the environment,
        so with a valid GRC_EXTRA_SUITE_ROOT exported around it every
        argument there is still refused by the argument checks, never by
        the extra-suite rules."""
        root = self._extra_root()
        case = RegressionGateShardTests(
            "test_cli_refuses_malformed_shard_arguments")
        with mock.patch.dict(os.environ, {"GRC_EXTRA_SUITE_ROOT": str(root)}):
            case.test_cli_refuses_malformed_shard_arguments()

    def test_extra_child_real_run_sees_checkout_and_cwd(self) -> None:
        """A real child (no injected runner) for an extra root runs that
        root's own tests package with the root as cwd and the given
        environment, through every sentinel check."""
        runner = self._runner()
        root = self._extra_root(test_files=())
        (root / "tests" / "test_probe.py").write_text(
            "import os\n"
            "import unittest\n"
            "from pathlib import Path\n"
            "\n"
            "\n"
            "class ProbeTests(unittest.TestCase):\n"
            "    def test_public_checkout_named(self):\n"
            "        self.assertEqual(os.environ.get('GRC_PUBLIC_CHECKOUT'),"
            " %r)\n"
            "\n"
            "    def test_cwd_is_extra_root(self):\n"
            "        self.assertEqual(Path.cwd().resolve(), Path(%r))\n"
            % (str(REPO_ROOT), str(root)))
        child_env = dict(_minimal_environ(),
                         GRC_PUBLIC_CHECKOUT=str(REPO_ROOT))
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, _minimal_environ(), clear=True), \
                contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            code = runner["main"](repo_root=root, child_env=child_env)
        self.assertEqual(code, 0, out.getvalue() + err.getvalue())
        self.assertIn("tests.test_probe", out.getvalue())
        self.assertIn("Ran 2 tests", err.getvalue())


class ExtraSuiteRootWithoutGitTests(unittest.TestCase):
    """ExtraSuiteRootTests on a host without git."""

    def test_extra_root_cases_skip_without_git(self) -> None:
        """FLIP: an extra root that reaches the runner's git check is
        refused when git cannot be run, so on a host without git
        ExtraSuiteRootTests skips each case whose root reaches that
        check, fails none, and still runs each case that never reaches
        git. Here the class runs with PATH naming an empty directory, so
        no git is found: it has no failure or error, the acceptance case
        test_extra_root_runs_after_public_suite is skipped with the reason
        "git is not installed", and these cases, which never reach git,
        run with nothing in them skipped:
        test_unset_runs_public_suite_unchanged,
        test_incomplete_extra_suite_refused_before_any_run,
        test_unsafe_owner_or_mode_refused_before_any_run,
        test_argument_refusals_hold_under_an_exported_root and
        test_extra_child_real_run_sees_checkout_and_cwd. A prior fixture
        gave each root a .git with no such skip, and the class then
        failed on such a host; the one before this change skipped every
        case whose root it gave a .git, the last four of these among
        them."""
        empty = Path(tempfile.mkdtemp(prefix="gate36-no-git-")).resolve()
        self.addCleanup(shutil.rmtree, empty, ignore_errors=True)
        # A fresh loader: unittest -k sets its patterns on the default one.
        suite = unittest.TestLoader().loadTestsFromTestCase(
            ExtraSuiteRootTests)
        self.assertGreater(suite.countTestCases(), 1)
        result = unittest.TestResult()
        with mock.patch.dict(os.environ, {"PATH": str(empty)}):
            self.assertIsNone(shutil.which("git"))
            suite.run(result)
        problems = result.failures + result.errors
        self.assertEqual([test.id() for test, _ in problems], [],
                         "\n".join(text for _, text in problems))
        skipped = {test.id(): reason for test, reason in result.skipped}
        name = "ExtraSuiteRootTests.test_extra_root_runs_after_public_suite"
        self.assertEqual([reason for test, reason in skipped.items()
                          if test.endswith(name)],
                         ["git is not installed"], skipped)
        for never_reaches_git in (
                "test_unset_runs_public_suite_unchanged",
                "test_incomplete_extra_suite_refused_before_any_run",
                "test_unsafe_owner_or_mode_refused_before_any_run",
                "test_argument_refusals_hold_under_an_exported_root",
                "test_extra_child_real_run_sees_checkout_and_cwd"):
            self.assertFalse(any(".%s" % never_reaches_git in test
                                 for test in skipped),
                             (never_reaches_git, skipped))
        self.assertGreater(result.testsRun, 0)


# Results-record fixtures. One occurrence per outcome
# value the shard driver records, plus a class whose setUpClass raises
# SkipTest, whose occurrences are recorded as not_started.
RECORD_OUTCOME_MODULE = """\
import unittest


class OutcomeTests(unittest.TestCase):
    def test_a_passed(self):
        pass

    def test_b_failed(self):
        self.fail("recorded as failed")

    def test_c_error(self):
        raise RuntimeError("recorded as error")

    @unittest.skip("skipped on purpose")
    def test_d_skipped(self):
        pass

    @unittest.expectedFailure
    def test_e_expected_failure(self):
        self.fail("an expected failure")

    @unittest.expectedFailure
    def test_f_unexpected_success(self):
        pass


class NotStartedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("class set-up skipped on purpose")

    def test_a(self):
        pass

    def test_b(self):
        pass
"""

# Load order differs from sorted order (ZetaTests before AlphaTests), so a
# units_total that is not sorted is visible; ZetaTests holds two cases.
RECORD_REORDERED_MODULE = """\
import unittest


class AlphaTests(unittest.TestCase):
    def test_alpha(self):
        pass


class ZetaTests(unittest.TestCase):
    def test_one(self):
        pass

    def test_two(self):
        pass


def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(ZetaTests))
    suite.addTests(loader.loadTestsFromTestCase(AlphaTests))
    return suite
"""

# Writes what it sees of the record token at import time, inside a test,
# and in a subprocess the test starts, to env-probe.txt beside tests/.
RECORD_ENV_PROBE_MODULE = """\
import os
import subprocess
import sys
import unittest
from pathlib import Path

PROBE = Path(__file__).resolve().parents[1] / "env-probe.txt"
PROBE.write_text("import=%r\\n" % (
    os.environ.get("GRC_REGRESSION_RECORD_TOKEN"),))


class EnvProbeTests(unittest.TestCase):
    def test_probe(self):
        child = subprocess.run(
            [sys.executable, "-c",
             "import os; print(repr(os.environ.get("
             "'GRC_REGRESSION_RECORD_TOKEN')))"],
            capture_output=True, text=True, timeout=60)
        with PROBE.open("a") as fh:
            fh.write("test=%r\\nsubprocess=%s\\n" % (
                os.environ.get("GRC_REGRESSION_RECORD_TOKEN"),
                child.stdout.strip()))
"""

# A test whose subtests pass except ones that raise SkipTest: unittest
# reports each such skip on the subtest object and no success for the
# test. test_skips_one_subtest otherwise passes.
RECORD_SUBTEST_SKIP_MODULE = """\
import unittest


class SubtestSkipTests(unittest.TestCase):
    def test_plain_pass(self):
        pass

    def test_skips_one_subtest(self):
        for n in range(3):
            with self.subTest(n=n):
                if n == 1:
                    self.skipTest("subtest skipped on purpose")

    def test_skips_two_subtests(self):
        for n in range(3):
            with self.subTest(n=n):
                if n:
                    self.skipTest("subtest %d skipped" % n)
"""

# Subtests that fail, raise, or fail after a skipped subtest: unittest
# reports each through addSubTest on the parent, never addFailure or
# addError.
RECORD_SUBTEST_OUTCOME_MODULE = """\
import unittest


class SubtestOutcomeTests(unittest.TestCase):
    def test_a_failing_subtest(self):
        for n in range(2):
            with self.subTest(n=n):
                self.assertEqual(n, 0)

    def test_b_raising_subtest(self):
        for n in range(2):
            with self.subTest(n=n):
                if n:
                    raise RuntimeError("subtest raised on purpose")

    def test_c_skipped_then_failing_subtest(self):
        with self.subTest(n=0):
            self.skipTest("subtest skipped before a failure")
        with self.subTest(n=1):
            self.fail("subtest failed after a skip")
"""

# One test whose subtests mix an error with a skip or a failure, in each
# order: each is reported through addSkip (on the subtest object) or
# addSubTest on the parent, so its error is recorded only by addSubTest's
# explicit error call.
# Each order pair pins precedence together: one order alone would also pass
# under a first-recorded or a last-recorded rule, so keep both orders.
RECORD_SUBTEST_ERROR_MIX_MODULE = """\
import unittest


class SubtestErrorMixTests(unittest.TestCase):
    def test_a_skipped_then_raising_subtest(self):
        with self.subTest(n=0):
            self.skipTest("subtest skipped before an error")
        with self.subTest(n=1):
            raise RuntimeError("subtest raised after a skip")

    def test_b_raising_then_skipped_subtest(self):
        with self.subTest(n=0):
            raise RuntimeError("subtest raised before a skip")
        with self.subTest(n=1):
            self.skipTest("subtest skipped after an error")

    def test_c_failing_then_raising_subtest(self):
        with self.subTest(n=0):
            self.fail("subtest failed before an error")
        with self.subTest(n=1):
            raise RuntimeError("subtest raised after a failure")

    def test_d_raising_then_failing_subtest(self):
        with self.subTest(n=0):
            raise RuntimeError("subtest raised before a failure")
        with self.subTest(n=1):
            self.fail("subtest failed after an error")
"""

# A class whose setUpClass raises (not SkipTest): its tests never start
# and no outcome is recorded for them.
RECORD_SETUP_ERROR_MODULE = """\
import unittest


class PassingFirstTests(unittest.TestCase):
    def test_passes(self):
        pass


class BrokenSetUpClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise RuntimeError("class set-up raised on purpose")

    def test_a(self):
        pass

    def test_b(self):
        pass
"""

RECORD_TOKEN_ENV = "GRC_REGRESSION_RECORD_TOKEN"
RECORD_TOKEN = "gate36-record-token-5f1c"


def _no_child_popen(*args, **kwargs):
    """A popen for refusal tests: a refused request must spawn no child."""
    raise AssertionError("a refused --results-record request spawned a "
                         "child: %r" % (args[:1],))


class RegressionGateResultsRecordTests(unittest.TestCase):
    """Gate 36 --results-record, the offline tests of the results-record
    mode: ``--shard I/K --results-record FILE`` has the shard child write
    one JSON record of the shard's selected occurrences, carrying the
    per-shard token from GRC_REGRESSION_RECORD_TOKEN. Each test names in
    its docstring what it pins; each fails when the code it pins is
    removed or inverted. One flag is not pinned: O_EXCL is what refuses
    a symlink at FILE, and O_NOFOLLOW is defence in depth that no test
    pins. The same-file check's tests run on any filesystem, whether or
    not it folds case, and under any temporary directory, a symlinked
    one included, because _tmp_repo resolves its root first."""

    SHARD_COUNT = 6
    WEIGHTS = '{\n  "schema": 1,\n  "units": {}\n}\n'

    def _runner(self):
        return runpy.run_path(str(RUNNER_PATH))

    def _call(self, func, **kwargs):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = func(**kwargs)
        return code, out.getvalue(), err.getvalue()

    def _tmp_repo(self, files: dict[str, str]) -> Path:
        root = Path(tempfile.mkdtemp(prefix="gate36-record-")).resolve()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        (root / "tests").mkdir()
        (root / "tests" / "__init__.py").write_text("")
        for rel, body in files.items():
            (root / "tests" / rel).write_text(body)
        (root / "tests" / "regression-shard-weights.json").write_text(
            self.WEIGHTS)
        (root / "out").mkdir()
        return root

    def _env(self, token: str | None = RECORD_TOKEN, **extra) -> dict:
        env = dict(_minimal_environ(), **extra)
        if token is not None:
            env[RECORD_TOKEN_ENV] = token
        return env

    def _record_run(self, runner, root: Path, index: int, count: int,
                    path, env: dict | None = None, popen=None):
        kwargs = {"index": index, "count": count, "repo_root": root,
                  "results_record": str(path)}
        if popen is not None:
            kwargs["popen"] = popen
        with mock.patch.dict(os.environ, self._env() if env is None else env,
                             clear=True):
            return self._call(runner["shard_main"], **kwargs)

    def _load(self, path) -> dict:
        return json.loads(Path(path).read_text(encoding="utf-8"))

    def _outcome_record(self, runner) -> tuple[int, str, dict]:
        root = self._tmp_repo({"test_aa_outcomes.py": RECORD_OUTCOME_MODULE})
        path = root / "out" / "results.json"
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertTrue(path.is_file(), err)
        return code, err, self._load(path)

    def _assert_no_sentinel(self, err: str) -> None:
        self.assertNotIn("REGRESSION-SHARD-RESULT ", err)

    def test_record_schema_for_a_passing_shard(self) -> None:
        """Schema: a passing shard (exit 0) writes a record holding exactly
        schema 1, the token, the shard spec, units_total (every unit key of
        the whole load, sorted) and units with key, size and cases; the
        token is not printed. Pins the writer's record dict."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE,
                               "test_bb_reordered.py": RECORD_REORDERED_MODULE})
        everything = ["tests.test_aa_one:PassingTests#0",
                      "tests.test_bb_reordered:AlphaTests#0",
                      "tests.test_bb_reordered:ZetaTests#0"]
        sizes = {}
        for index in (1, 2):
            path = root / "out" / ("results-%d.json" % index)
            code, out, err = self._record_run(runner, root, index, 2, path)
            self.assertEqual(code, 0, err)
            self.assertNotIn(RECORD_TOKEN, out + err)
            record = self._load(path)
            self.assertEqual(sorted(record),
                             ["schema", "shard", "token", "units",
                              "units_total"])
            self.assertEqual(record["schema"], 1)
            self.assertIs(type(record["schema"]), int)
            self.assertEqual(record["token"], RECORD_TOKEN)
            self.assertEqual(record["shard"], "%d/2" % index)
            self.assertEqual(record["units_total"], everything,
                             "units_total is every unit key, sorted")
            self.assertTrue(record["units"])
            for unit in record["units"]:
                self.assertEqual(sorted(unit), ["cases", "key", "size"])
                self.assertIs(type(unit["size"]), int)
                for case in unit["cases"]:
                    self.assertEqual(sorted(case),
                                     ["id", "index", "outcome", "reason"])
                    self.assertEqual(case["outcome"], "passed")
                    self.assertEqual(case["reason"], "")
                sizes[unit["key"]] = unit["size"]
        self.assertEqual(sizes, {"tests.test_aa_one:PassingTests#0": 1,
                                 "tests.test_bb_reordered:AlphaTests#0": 1,
                                 "tests.test_bb_reordered:ZetaTests#0": 2})

    def test_record_written_for_a_failing_shard(self) -> None:
        """Outcomes: a shard that unittest reports as failed (exit 1) still
        writes its record, with the failing case recorded as failed."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_fails.py": FAILING_MODULE})
        path = root / "out" / "results.json"
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertEqual(code, 1, err)
        self.assertTrue(path.is_file(), "a failing shard writes its record")
        record = self._load(path)
        self.assertEqual(
            [(case["id"], case["outcome"]) for unit in record["units"]
             for case in unit["cases"]],
            [("tests.test_aa_fails.FailingTests.test_fails", "failed")])

    def test_record_has_one_case_per_outcome_value(self) -> None:
        """Outcomes: each outcome value the shard driver records appears
        for its case,
        with the skip reason for skipped and not_started (a setUpClass
        SkipTest) and an empty reason otherwise."""
        runner = self._runner()
        code, err, record = self._outcome_record(runner)
        self.assertEqual(code, 1, err)
        got = {".".join(case["id"].split(".")[-2:]):
               (case["outcome"], case["reason"])
               for unit in record["units"] for case in unit["cases"]}
        self.assertEqual(got, {
            "OutcomeTests.test_a_passed": ("passed", ""),
            "OutcomeTests.test_b_failed": ("failed", ""),
            "OutcomeTests.test_c_error": ("error", ""),
            "OutcomeTests.test_d_skipped": ("skipped", "skipped on purpose"),
            "OutcomeTests.test_e_expected_failure": ("expected_failure", ""),
            "OutcomeTests.test_f_unexpected_success":
                ("unexpected_success", ""),
            "NotStartedTests.test_a":
                ("not_started", "class set-up skipped on purpose"),
            "NotStartedTests.test_b":
                ("not_started", "class set-up skipped on purpose"),
        })
        self.assertEqual(
            sorted({outcome for outcome, _reason in got.values()}),
            sorted(runner["RESULTS_RECORD_OUTCOMES"]),
            "every outcome value the runner defines is exercised")

    def test_record_indexes_run_from_zero_to_size(self) -> None:
        """Indexes: in each unit, len(cases) == size, size is the unit's
        occurrence count, and the ordered (index, id) pairs are exactly
        the unit's occurrences in suite order numbered 0..size-1, so each
        index labels its own occurrence. The fixture's order within a
        class is known (unittest loads a class's test methods sorted by
        name), so a writer that reorders a unit's cases and numbers them
        afresh fails here."""
        runner = self._runner()
        _code, err, record = self._outcome_record(runner)
        prefix = "tests.test_aa_outcomes."
        expected = {
            "tests.test_aa_outcomes:OutcomeTests#0": [
                prefix + "OutcomeTests." + name for name in (
                    "test_a_passed", "test_b_failed", "test_c_error",
                    "test_d_skipped", "test_e_expected_failure",
                    "test_f_unexpected_success")],
            "tests.test_aa_outcomes:NotStartedTests#0": [
                prefix + "NotStartedTests.test_a",
                prefix + "NotStartedTests.test_b"],
        }
        sizes = {}
        for unit in record["units"]:
            self.assertEqual(len(unit["cases"]), unit["size"], err)
            self.assertEqual(
                [(case["index"], case["id"]) for case in unit["cases"]],
                list(enumerate(expected[unit["key"]])), err)
            sizes[unit["key"]] = unit["size"]
        self.assertEqual(sizes, {"tests.test_aa_outcomes:OutcomeTests#0": 6,
                                 "tests.test_aa_outcomes:NotStartedTests#0": 2})

    def test_record_digests_match_the_shard_outputs(self) -> None:
        """Digests: over six shards, unit_set_digest(units_total) equals
        each shard's units_sha256 output, the digest of its record's unit
        keys equals its selected_sha256 output, all six units_total lists
        agree, and the six selections are disjoint with union units_total
        (the checks a consumer of the record applies, run against the
        writer)."""
        runner = self._runner()
        files = {"test_m%d.py" % n: PASSING_MODULE for n in range(1, 7)}
        files["test_m7.py"] = RECORD_REORDERED_MODULE
        root = self._tmp_repo(files)
        digest = runner["unit_set_digest"]
        totals, selections = [], []
        for index in range(1, self.SHARD_COUNT + 1):
            path = root / "out" / ("results-%d.json" % index)
            outputs = root / "out" / ("github-output-%d.txt" % index)
            env = self._env(GITHUB_OUTPUT=str(outputs))
            code, _out, err = self._record_run(runner, root, index,
                                               self.SHARD_COUNT, path, env)
            self.assertEqual(code, 0, err)
            published = dict(line.partition("=")[::2] for line in
                             outputs.read_text(encoding="utf-8").splitlines()
                             if line.startswith(("units_sha256=",
                                                 "selected_sha256=")))
            record = self._load(path)
            keys = [unit["key"] for unit in record["units"]]
            self.assertEqual(digest(record["units_total"]),
                             published["units_sha256"])
            self.assertEqual(digest(keys), published["selected_sha256"])
            totals.append(record["units_total"])
            selections.append(keys)
        self.assertEqual(len(totals[0]), 8)
        for total in totals[1:]:
            self.assertEqual(total, totals[0])
        union = [key for keys in selections for key in keys]
        self.assertEqual(len(union), len(set(union)),
                         "the six selections are pairwise disjoint")
        self.assertEqual(sorted(union), totals[0],
                         "the six selections' union is units_total")

    def test_token_leaves_the_environment_before_test_modules_load(self) -> None:
        """The driver takes the token out of os.environ before importing any
        test module: a test module does not see it at import time or in a
        test, a subprocess a test starts does not inherit it, and the
        record still carries it."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_probe.py": RECORD_ENV_PROBE_MODULE})
        path = root / "out" / "results.json"
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertEqual(code, 0, err)
        self.assertEqual((root / "env-probe.txt").read_text(),
                         "import=None\ntest=None\nsubprocess=None\n")
        self.assertEqual(self._load(path)["token"], RECORD_TOKEN)

    def test_missing_or_empty_file_argument_refuses(self) -> None:
        """Refusal: --results-record with no FILE after it (CLI) exits 2
        with the malformed-form diagnostic, and an empty FILE
        (shard_main) exits 2 before any child is spawned (its popen
        refuses to spawn one)."""
        runner = self._runner()
        with mock.patch.dict(os.environ, self._env(), clear=True):
            code, _out, err = self._call(
                runner["cli"], argv=["--shard", "1/6", "--results-record"])
        self.assertEqual(code, 2, err)
        self.assertIn("--results-record is accepted only as --shard I/K "
                      "--results-record FILE", err)
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        code, _out, err = self._record_run(runner, root, 1, 1, "",
                                           popen=_no_child_popen)
        self.assertEqual(code, 2, err)
        self.assertIn("needs a nonempty FILE", err)

    def test_unset_or_empty_token_refuses_before_any_test_runs(self) -> None:
        """Refusal: with GRC_REGRESSION_RECORD_TOKEN unset or empty,
        shard_main exits 2, names the variable, spawns no child and
        creates no FILE."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        path = root / "out" / "results.json"
        for token in (None, ""):
            with self.subTest(token=token):
                code, _out, err = self._record_run(
                    runner, root, 1, 1, path, self._env(token),
                    popen=_no_child_popen)
                self.assertEqual(code, 2, err)
                self.assertIn(RECORD_TOKEN_ENV, err)
                self.assertFalse(os.path.lexists(path))

    def test_driver_refuses_a_record_it_cannot_honour(self) -> None:
        """Refusal in the child driver itself (exit 2, no FILE): an unset
        or empty token, a verify run, and a relative record path, so a
        caller that bypasses the parent's checks is still refused."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        path = root / "out" / "results.json"
        weights = str(root / "tests" / "regression-shard-weights.json")
        cases = (("1/1", str(path), None), ("1/1", str(path), ""),
                 ("verify/1", str(path), RECORD_TOKEN),
                 ("1/1", "out/results.json", RECORD_TOKEN))
        for spec, record_path, token in cases:
            with self.subTest(spec=spec, path=record_path, token=token):
                with mock.patch.dict(os.environ, self._env(token),
                                     clear=True):
                    proc = subprocess.run(
                        [sys.executable, "-c", runner["_SHARD_DRIVER"],
                         "tests.test_aa_one", "--shard-spec", spec,
                         "--tool", str(RUNNER_PATH), "--weights", weights,
                         "--results-record", record_path],
                        cwd=str(root), input="0" * 32 + "\n",
                        capture_output=True, text=True, timeout=120)
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertIn("REFUSED: a results record needs", proc.stderr)
                self.assertFalse(os.path.lexists(path))

    def test_relative_file_is_joined_to_the_working_directory_unresolved(self) -> None:
        """Relative FILE: shard_main makes a relative FILE absolute with
        os.path.join(os.getcwd(), results_record), so neither a symlink nor
        a ``..`` component is resolved before the kernel opens it. With
        link a symlink to out/sub, link/../results.json lands in out/, not
        in the working directory where os.path.abspath would put it, and
        the driver's argv carries the joined path unchanged."""
        self.addCleanup(os.chdir, os.getcwd())
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        (root / "cwd").mkdir()
        (root / "out" / "sub").mkdir()
        (root / "cwd" / "link").symlink_to(root / "out" / "sub")
        argvs = []

        def recording(args, **kwargs):
            argvs.append(list(args))
            return subprocess.Popen(args, **kwargs)

        os.chdir(root / "cwd")
        joined = os.path.join(os.getcwd(), "link/../results.json")
        code, _out, err = self._record_run(runner, root, 1, 1,
                                           "link/../results.json",
                                           popen=recording)
        self.assertEqual(code, 0, err)
        self.assertTrue((root / "out" / "results.json").is_file(),
                        "the record is not in out/: " + err)
        self.assertFalse(os.path.lexists(root / "cwd" / "results.json"))
        self.assertEqual(self._load(root / "out" / "results.json")["token"],
                         RECORD_TOKEN)
        self.assertEqual(len(argvs), 1)
        position = argvs[0].index("--results-record")
        self.assertEqual(argvs[0][position + 1], joined)

    def test_results_record_in_a_plain_run_refuses(self) -> None:
        """Refusal: --results-record without --shard (a plain run, or
        placed before --shard) exits 2 with the results-record refusal."""
        runner = self._runner()
        for argv in (["--results-record", "results.json"],
                     ["--results-record", "results.json", "--shard", "1/6"]):
            with self.subTest(argv=argv):
                with mock.patch.dict(os.environ, self._env(), clear=True):
                    code, _out, err = self._call(runner["cli"], argv=argv)
                self.assertEqual(code, 2, err)
                self.assertIn("--results-record is accepted only", err)

    def test_results_record_with_verify_shards_refuses(self) -> None:
        """Refusal: --results-record with --verify-shards exits 2 with the
        results-record refusal."""
        runner = self._runner()
        for argv in (["--verify-shards", "6", "--results-record",
                      "results.json"],
                     ["--results-record", "results.json",
                      "--verify-shards", "6"]):
            with self.subTest(argv=argv):
                with mock.patch.dict(os.environ, self._env(), clear=True):
                    code, _out, err = self._call(runner["cli"], argv=argv)
                self.assertEqual(code, 2, err)
                self.assertIn("--results-record is accepted only", err)

    def test_record_file_that_is_github_output_refuses(self) -> None:
        """FLIP (refusal): FILE that names the GITHUB_OUTPUT file, by
        the same path or through an alias (a ``..`` component, a
        symlinked directory, GITHUB_OUTPUT a dangling symlink to FILE,
        a hard link to an existing GITHUB_OUTPUT file), exits 2 before
        the shard starts (its popen refuses to spawn), so the parent
        never appends its outputs to the record; neither file is
        created or changed."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        out = root / "out"
        (root / "alias").symlink_to(out, target_is_directory=True)
        existing = out / "github-output-existing.txt"
        existing.write_text("precious\n")
        os.link(existing, out / "hard-link.json")
        (out / "github-output-link.txt").symlink_to(out / "linked.json")
        cases = (
            ("same path", out / "same.json", out / "same.json"),
            ("dot-dot", out / ".." / "out" / "dotdot.json",
             out / "dotdot.json"),
            ("symlinked directory", root / "alias" / "viadir.json",
             out / "viadir.json"),
            ("dangling symlink", out / "linked.json",
             out / "github-output-link.txt"),
            ("hard link", out / "hard-link.json", existing),
        )
        for name, path, github_output in cases:
            with self.subTest(alias=name):
                code, _out, err = self._record_run(
                    runner, root, 1, 1, path,
                    self._env(GITHUB_OUTPUT=str(github_output)),
                    popen=_no_child_popen)
                self.assertEqual(code, 2, err)
                self.assertIn("name the same file", err)
                self._assert_no_sentinel(err)
        for name in ("same.json", "dotdot.json", "viadir.json",
                     "linked.json"):
            self.assertFalse(os.path.lexists(out / name), name)
        self.assertEqual(existing.read_text(), "precious\n")

    def test_existing_names_of_one_file_are_one_file(self) -> None:
        """FLIP (rule 1, device and inode of existing names): with
        os.path.realpath stubbed to return its argument unresolved, so
        that the parent-and-final-name rule cannot match, an existing
        file and a symlink to it, and an existing file and a hard link to
        it, are one file, because os.stat follows the symlink as the
        writers would and a hard link shares the inode; two distinct
        existing files are not, and no file changes. Without rule 1 the
        first two assertions fail."""
        runner = self._runner()
        same_file = runner["_same_file_entry"]
        root = self._tmp_repo({})
        out = root / "out"
        target = out / "github-output.txt"
        target.write_text("earlier_step=1\n")
        (out / "symlink.json").symlink_to(target)
        os.link(target, out / "hard-link.json")
        (out / "other.txt").write_text("other\n")
        with mock.patch.object(os.path, "realpath",
                               lambda name, **_kwargs: name):
            self.assertTrue(same_file(str(out / "symlink.json"),
                                      str(target)))
            self.assertTrue(same_file(str(out / "hard-link.json"),
                                      str(target)))
            self.assertFalse(same_file(str(out / "other.txt"),
                                       str(target)))
        self.assertEqual(target.read_text(), "earlier_step=1\n")
        self.assertEqual(sorted(entry.name for entry in out.iterdir()),
                         ["github-output.txt", "hard-link.json",
                          "other.txt", "symlink.json"])

    def test_case_variant_names_in_one_directory_refuse(self) -> None:
        """FLIP (rule 2, on any filesystem): FILE and a GITHUB_OUTPUT whose
        absent final names in one directory are equal under
        str.casefold, names that differ only in case (named directly or
        through a symlinked directory) and names that differ by more
        than case (strasse.json and its sharp-s spelling, the stated
        residual's example), exit 2 before the shard starts (its popen
        refuses to spawn), whether or not the filesystem folds case, and
        no file is created. Without rule 2 neither name has a file, so
        nothing refuses and the popen fails the test. The sharp-s case
        tests rule 2's behaviour: a rule 2 that compares str.lower
        instead fails it. It pins that behaviour, not the residual's
        wording: restoring the earlier residual text, which named only
        names differing in case, in the docstrings or the tools README
        leaves this test passing."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        out = root / "out"
        (root / "alias").symlink_to(out, target_is_directory=True)
        cases = (("one directory", out / "results.json",
                  out / "RESULTS.json"),
                 ("symlinked directory", root / "alias" / "Results.JSON",
                  out / "results.json"),
                 ("full case folding", out / "stra\u00dfe.json",
                  out / "strasse.json"))
        for name, path, github_output in cases:
            with self.subTest(case=name):
                code, _out, err = self._record_run(
                    runner, root, 1, 1, path,
                    self._env(GITHUB_OUTPUT=str(github_output)),
                    popen=_no_child_popen)
                self.assertEqual(code, 2, err)
                self.assertIn("name the same file", err)
                self._assert_no_sentinel(err)
        self.assertEqual(list(out.iterdir()), [])

    def test_distinct_names_in_different_directories_run(self) -> None:
        """FLIP (no false refusal): FILE and a GITHUB_OUTPUT with the same
        absent final name in two different directories are distinct, so
        the shard runs (exit 0), FILE holds the one JSON record and
        GITHUB_OUTPUT the outputs. A rule 2 that compares final names
        without their parent directories refuses the run and fails
        it."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        (root / "out" / "one").mkdir()
        (root / "out" / "two").mkdir()
        path = root / "out" / "one" / "results.json"
        github_output = root / "out" / "two" / "results.json"
        code, _out, err = self._record_run(
            runner, root, 1, 1, path,
            self._env(GITHUB_OUTPUT=str(github_output)))
        self.assertEqual(code, 0, err)
        self.assertEqual(self._load(path)["token"], RECORD_TOKEN)
        self.assertIn("units_sha256=",
                      github_output.read_text(encoding="utf-8"))

    def test_lookup_error_refuses_with_no_child(self) -> None:
        """FLIP (rule 3, fail closed): a lookup the check needs that
        raises an error other than the absence of a final name refuses
        the run (exit 2, "cannot establish") before the shard starts, its
        popen refusing to spawn: an injected EIO from os.stat of an
        existing GITHUB_OUTPUT file, a GITHUB_OUTPUT whose directory is
        missing, one whose missing directory a later ``..`` would cancel
        (missing/../output.txt), and a GITHUB_OUTPUT that is a symbolic
        link to such a path: the parent's append would fail at the
        missing directory, which a resolution that lets ``..`` cancel it
        would not see. GITHUB_OUTPUT keeps its bytes, and neither FILE
        nor output.txt is created. A check that reads a failed lookup as
        distinct names, or that looks up only the resolved path, launches
        the child, and the popen fails the test."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        out = root / "out"
        path = out / "results.json"
        existing = out / "github-output.txt"
        existing.write_text("earlier_step=1\n")
        real_stat = os.stat

        def failing_stat(name, *args, **kwargs):
            if os.fspath(name) == str(existing):
                raise OSError(errno.EIO, "injected lookup error",
                              os.fspath(name))
            return real_stat(name, *args, **kwargs)

        link = out / "github-output-link.txt"
        link.symlink_to(out / "missing" / ".." / "output.txt")
        cases = (("injected EIO", existing, failing_stat),
                 ("missing directory", out / "missing" / "output.txt",
                  real_stat),
                 ("missing directory then ..",
                  out / "missing" / ".." / "output.txt", real_stat),
                 ("symlink to a missing directory then ..", link,
                  real_stat))
        for name, github_output, stat in cases:
            with self.subTest(case=name):
                with mock.patch.object(os, "stat", stat):
                    code, _out, err = self._record_run(
                        runner, root, 1, 1, path,
                        self._env(GITHUB_OUTPUT=str(github_output)),
                        popen=_no_child_popen)
                self.assertEqual(code, 2, err)
                self.assertIn("cannot establish whether", err)
                self._assert_no_sentinel(err)
                self.assertFalse(os.path.lexists(path))
                self.assertFalse(os.path.lexists(out / "output.txt"))
        self.assertEqual(existing.read_text(), "earlier_step=1\n")

    def _link_chain(self, directory: Path, stem: str, count: int,
                    end: Path) -> Path:
        """``count`` chained symbolic links in ``directory``, each naming
        the next by its absolute path and the last naming ``end``; the
        first link."""
        links = [directory / ("%s%02d" % (stem, i)) for i in range(count)]
        for link, target in zip(links, links[1:] + [end]):
            link.symlink_to(target)
        return links[0]

    def _directory_link_chain(self, root: Path, target: Path,
                              count: int) -> Path:
        """``count`` chained directory symbolic links under root/dirs,
        the first naming ``target``; the last link, whose lookup follows
        all ``count`` links."""
        dirs = root / "dirs"
        dirs.mkdir()
        previous = target
        for i in range(count):
            link = dirs / ("d%02d" % i)
            link.symlink_to(previous, target_is_directory=True)
            previous = link
        return previous

    def _require_linux_link_limit(self) -> None:
        if not sys.platform.startswith("linux"):
            self.skipTest("the 40-link limit of one lookup is Linux's")

    def test_symlink_limit_of_one_lookup_refuses_with_no_child(self) -> None:
        """FLIP (rule 3, the kernel's symbolic-link limit): a GITHUB_OUTPUT
        whose one lookup would follow 41 symbolic links, one more than
        Linux allows, refuses the run (exit 2, "cannot establish") before
        the shard starts, its popen refusing to spawn: a parent path
        through 30 chained directory links whose final name is a chain of
        11 links to an absent name, and chains of 41 final links to an
        existing file and to an absent name. The test first asserts that
        the kernel's os.stat of each raises ELOOP. Neither FILE nor any
        chain's end is created, and the existing file keeps its bytes. A
        walk that gives each parent lookup its own budget and counts only
        final-name links accepts the first case and launches the child,
        and the popen fails the test; the 41-link chains are refused both
        by the walk's own limit and by the os.stat of the name as
        spelled, either alone."""
        self._require_linux_link_limit()
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        out = root / "out"
        path = out / "results.json"
        existing = out / "github-output.txt"
        existing.write_text("earlier_step=1\n")
        deep = self._directory_link_chain(root, out, 30)
        cases = (("30 directory links then 11 final links",
                  deep / self._link_chain(out, "mixed", 11,
                                          out / "mixed.txt").name),
                 ("41 final links to an existing file",
                  self._link_chain(out, "file", 41, existing)),
                 ("41 final links to an absent name",
                  self._link_chain(out, "gone", 41, out / "gone.txt")))
        for name, github_output in cases:
            with self.subTest(case=name):
                with self.assertRaises(OSError) as caught:
                    os.stat(github_output)
                self.assertEqual(caught.exception.errno, errno.ELOOP)
                code, _out, err = self._record_run(
                    runner, root, 1, 1, path,
                    self._env(GITHUB_OUTPUT=str(github_output)),
                    popen=_no_child_popen)
                self.assertEqual(code, 2, err)
                self.assertIn("cannot establish whether", err)
                self._assert_no_sentinel(err)
                self.assertFalse(os.path.lexists(path))
        for end in ("mixed.txt", "gone.txt"):
            self.assertFalse(os.path.lexists(out / end), end)
        self.assertEqual(existing.read_text(), "earlier_step=1\n")

    def test_forty_links_in_one_lookup_are_not_refused(self) -> None:
        """FLIP (no false refusal at the kernel's limit): a GITHUB_OUTPUT
        whose one lookup follows exactly 40 symbolic links, the most
        Linux allows, is not refused: chains of 40 final links to an
        existing file and to an absent name in an existing directory,
        and a parent path through 30 chained directory links whose final
        name is a chain of 10 links to an absent name. The test first
        asserts that the kernel's os.stat of each finds the file or
        reports it absent (no ELOOP). The check returns no refusal, and
        no file is created or changed. The kernel's own ELOOP, from that
        os.stat or inside the check, can be transient under load, so a
        case that meets it is tried up to 10 times in all, and one that
        meets it every time fails. The check's own ELOOP (its text in
        lowercase) and any other refusal are never retried. A walk that
        raises ELOOP after its fortieth final link without inspecting
        the target reached through it refuses both 40-link chains and
        fails the test."""
        self._require_linux_link_limit()
        refusal = self._runner()["results_record_output_refusal"]
        root = self._tmp_repo({})
        out = root / "out"
        existing = out / "github-output.txt"
        existing.write_text("earlier_step=1\n")
        deep = self._directory_link_chain(root, out, 30)
        cases = (("40 final links to an existing file",
                  self._link_chain(out, "file", 40, existing), True),
                 ("40 final links to an absent name",
                  self._link_chain(out, "gone", 40, out / "gone.txt"),
                  False),
                 ("30 directory links then 10 final links",
                  deep / self._link_chain(out, "mixed", 10,
                                          out / "mixed.txt").name,
                  False))
        kernel_limit = os.strerror(errno.ELOOP)
        for name, github_output, exists in cases:
            with self.subTest(case=name):
                expected = "found" if exists else "absent"
                env = self._env(GITHUB_OUTPUT=str(github_output))
                for _attempt in range(10):
                    try:
                        info = os.stat(github_output)
                    except FileNotFoundError:
                        outcome = "absent"
                    except OSError as exc:
                        if exc.errno != errno.ELOOP:
                            raise
                        outcome = "limit"
                    else:
                        self.assertTrue(
                            os.path.samestat(info, os.stat(existing)))
                        outcome = "found"
                    if outcome != "limit":
                        self.assertEqual(outcome, expected)
                    with mock.patch.dict(os.environ, env, clear=True):
                        message = refusal(str(out / "results.json"))
                    if message is not None:
                        # Only the kernel's ELOOP text earns a retry.
                        self.assertIn(kernel_limit, message)
                    elif outcome != "limit":
                        break
                self.assertEqual(outcome, expected)
                self.assertIsNone(message)
        for end in ("results.json", "gone.txt", "mixed.txt"):
            self.assertFalse(os.path.lexists(out / end), end)
        self.assertEqual(existing.read_text(), "earlier_step=1\n")

    def test_check_creates_no_file_at_either_destination(self) -> None:
        """FLIP (no probe): the check creates, opens for writing or
        removes no file at either destination. For absent names it
        accepts (two directories), absent names it refuses (case
        variants in one directory) and an existing GITHUB_OUTPUT, no
        os.open call with a write, create, truncate or append flag and no
        open or io.open call with a w, a, x or + mode is made during the
        check, each directory's entries and modification time (first set
        to a fixed past value) are unchanged, and the existing file keeps
        its size, bytes and modification time. A check that creates a
        file at an absent name, even one it removes again, changes the
        directory's modification time and fails it; a check that opens a
        name for writing through those calls, even one that writes
        nothing, fails the open assertion."""
        runner = self._runner()
        refusal = runner["results_record_output_refusal"]
        root = self._tmp_repo({})
        one, two = root / "out" / "one", root / "out" / "two"
        one.mkdir()
        two.mkdir()
        existing = two / "github-output.txt"
        existing.write_text("earlier_step=1\n")
        past = 1_000_000_000 * 1_000_000_000
        write_flags = (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC
                       | os.O_APPEND)
        write_opens = []
        real_os_open, real_open = os.open, builtins.open

        def guarded_os_open(file, flags, *args, **kwargs):
            if flags & write_flags:
                write_opens.append(("os.open", file, flags))
            return real_os_open(file, flags, *args, **kwargs)

        def guarded_open(file, mode="r", *args, **kwargs):
            if set(mode) & set("wax+"):
                write_opens.append(("open", file, mode))
            return real_open(file, mode, *args, **kwargs)

        def snapshot():
            return ([(sorted(entry.name for entry in directory.iterdir()),
                      directory.stat().st_mtime_ns)
                     for directory in (one, two)],
                    existing.stat().st_size, existing.stat().st_mtime_ns)

        cases = (("accepted, both absent", one / "results.json",
                  two / "results.json", False),
                 ("refused, case variants", one / "results.json",
                  one / "RESULTS.json", True),
                 ("accepted, GITHUB_OUTPUT exists", one / "results.json",
                  existing, False))
        for name, path, github_output, refused in cases:
            with self.subTest(case=name):
                for entry in (one, two, existing):
                    os.utime(entry, ns=(past, past))
                before = snapshot()
                write_opens.clear()
                with (mock.patch.dict(
                        os.environ, {"GITHUB_OUTPUT": str(github_output)},
                        clear=True),
                      mock.patch.object(os, "open", guarded_os_open),
                      mock.patch.object(builtins, "open", guarded_open),
                      mock.patch.object(io, "open", guarded_open)):
                    message = refusal(str(path))
                self.assertEqual(write_opens, [])
                self.assertEqual(message is not None, refused, message)
                self.assertEqual(snapshot(), before)
        self.assertEqual(existing.read_text(), "earlier_step=1\n")

    def test_parent_directory_identity_decides_unresolved_spellings(
            self) -> None:
        """FLIP (the parent-directory comparison): with os.path.realpath
        stubbed to return its argument unresolved, two spellings of one
        directory (the directory and a symlink to it) with one final
        name are one entry, because the parents are compared by device
        and inode, while two final names in one directory are two. A
        comparison of the resolved path strings fails the first
        assertion."""
        runner = self._runner()
        same_file = runner["_same_file_entry"]
        root = self._tmp_repo({})
        out = root / "out"
        (root / "alias").symlink_to(out, target_is_directory=True)
        with mock.patch.object(os.path, "realpath",
                               lambda name, **_kwargs: name):
            self.assertTrue(same_file(str(root / "alias" / "x.json"),
                                      str(out / "x.json")))
            self.assertFalse(same_file(str(out / "x.json"),
                                       str(out / "y.json")))

    def test_existing_file_is_never_overwritten(self) -> None:
        """Refusal (O_EXCL): an existing FILE exits 2 with no sentinel and
        keeps its bytes."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        path = root / "out" / "results.json"
        path.write_text("precious\n")
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertEqual(code, 2, err)
        self.assertIn("cannot create the results record", err)
        self._assert_no_sentinel(err)
        self.assertEqual(path.read_text(), "precious\n")

    def test_symlinked_file_is_never_followed(self) -> None:
        """Refusal (O_EXCL): a symlink at FILE, dangling or pointing at an
        existing file, exits 2 with no sentinel; the link is not followed,
        so its target is neither created nor changed. O_EXCL is what
        refuses the symlink; O_NOFOLLOW is defence in depth that no test
        pins."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        existing = root / "out" / "existing.txt"
        existing.write_text("precious\n")
        dangling = root / "out" / "absent.txt"
        for name, target in (("dangling", dangling), ("existing", existing)):
            with self.subTest(link=name):
                link = root / "out" / ("link-%s.json" % name)
                os.symlink(target, link)
                code, _out, err = self._record_run(runner, root, 1, 1, link)
                self.assertEqual(code, 2, err)
                self.assertIn("cannot create the results record", err)
                self._assert_no_sentinel(err)
                self.assertTrue(link.is_symlink())
        self.assertFalse(os.path.lexists(dangling))
        self.assertEqual(existing.read_text(), "precious\n")

    def test_unwritable_file_refuses(self) -> None:
        """Refusal: a FILE that cannot be created (its directory does not
        exist) exits 2 with no sentinel."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE})
        path = root / "no-such-dir" / "results.json"
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertEqual(code, 2, err)
        self.assertIn("cannot create the results record", err)
        self._assert_no_sentinel(err)
        self.assertFalse(os.path.lexists(path))

    def _outcomes_by_id(self, record: dict) -> dict:
        return {case["id"].rpartition(".")[2]:
                (case["outcome"], case["reason"])
                for unit in record["units"] for case in unit["cases"]}

    def test_record_attaches_a_subtest_skip_to_its_test(self) -> None:
        """Outcomes (subtest skip): a SkipTest raised inside self.subTest
        reaches the result on the subtest object, and unittest reports no
        success for the test. The record attaches the skip to the test's
        occurrence, so an otherwise passing test with a skipped subtest is
        skipped with that reason (never error), the shard exits 0, and of
        two subtest skips in one test the first reason holds."""
        runner = self._runner()
        root = self._tmp_repo(
            {"test_aa_subskip.py": RECORD_SUBTEST_SKIP_MODULE})
        path = root / "out" / "results.json"
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertEqual(code, 0, err)
        self.assertEqual(self._outcomes_by_id(self._load(path)), {
            "test_plain_pass": ("passed", ""),
            "test_skips_one_subtest": ("skipped", "subtest skipped on purpose"),
            "test_skips_two_subtests": ("skipped", "subtest 1 skipped"),
        })

    def test_record_failing_and_raising_subtests(self) -> None:
        """Outcomes (addSubTest): a failing subtest makes its test failed,
        a subtest raising anything else makes it error, and a failing
        subtest after a skipped one makes its test failed (failed outranks
        skipped); the shard exits 1."""
        runner = self._runner()
        root = self._tmp_repo(
            {"test_aa_subtests.py": RECORD_SUBTEST_OUTCOME_MODULE})
        path = root / "out" / "results.json"
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertEqual(code, 1, err)
        self.assertEqual(self._outcomes_by_id(self._load(path)), {
            "test_a_failing_subtest": ("failed", ""),
            "test_b_raising_subtest": ("error", ""),
            "test_c_skipped_then_failing_subtest": ("failed", ""),
        })

    def test_record_error_outranks_a_mixed_skip_or_failure(self) -> None:
        """Outcomes (error precedence): a test whose subtests mix an error
        with a skip, or with a failure, in either order, is error with an
        empty reason; the shard exits 1. Pins addSubTest's explicit error
        call (FLIP: without it each test keeps its skip, with the skip's
        reason, or its failure, because record construction supplies error
        only to an occurrence with no outcome at all) and error's
        precedence over failed and skipped (FLIP: a precedence under which
        a failure or a skip outranks an error records skipped or failed)."""
        runner = self._runner()
        root = self._tmp_repo(
            {"test_aa_errormix.py": RECORD_SUBTEST_ERROR_MIX_MODULE})
        path = root / "out" / "results.json"
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertEqual(code, 1, err)
        outcomes = self._outcomes_by_id(self._load(path))
        fixtures = ["test_a_skipped_then_raising_subtest",
                    "test_b_raising_then_skipped_subtest",
                    "test_c_failing_then_raising_subtest",
                    "test_d_raising_then_failing_subtest"]
        self.assertEqual(sorted(outcomes), fixtures)
        for name in fixtures:
            with self.subTest(fixture=name):
                self.assertEqual(outcomes[name], ("error", ""))

    def test_record_occurrence_without_an_outcome_is_error(self) -> None:
        """Outcomes (no recorded outcome): the tests of a class whose
        setUpClass raises never start and record nothing; each is error
        with an empty reason, never passed, while the class run before it
        records passed; the shard exits 1."""
        runner = self._runner()
        root = self._tmp_repo(
            {"test_aa_setup_error.py": RECORD_SETUP_ERROR_MODULE})
        path = root / "out" / "results.json"
        code, _out, err = self._record_run(runner, root, 1, 1, path)
        self.assertEqual(code, 1, err)
        self.assertEqual(self._outcomes_by_id(self._load(path)), {
            "test_passes": ("passed", ""),
            "test_a": ("error", ""),
            "test_b": ("error", ""),
        })

    def test_cli_dispatches_a_results_record_shard(self) -> None:
        """Dispatch: cli() with ``--shard 2/2 --results-record FILE``
        calls shard_main with the parsed shard, FILE and cli()'s own
        child runner (FLIP: a distinct wrapper around subprocess.Popen
        is passed to cli() and must be the one forwarded, so a
        hard-coded subprocess.Popen fails), and that shard,
        run over a synthetic suite, exits 0 and writes its record (shard
        2/2, the token, its selected units). Pins cli()'s four-argument
        results-record branch: without it the form is refused (exit 2)."""
        runner = self._runner()
        root = self._tmp_repo({"test_aa_one.py": PASSING_MODULE,
                               "test_bb_reordered.py": RECORD_REORDERED_MODULE})
        path = root / "out" / "results.json"
        namespace = runner["cli"].__globals__
        real_shard_main = namespace["shard_main"]
        calls = []

        def shard_main_over_synthetic_suite(index, count, **kwargs):
            calls.append((index, count, dict(kwargs)))
            return real_shard_main(index, count, repo_root=root, **kwargs)

        launches = []

        def popen_wrapper(*args, **kwargs):
            launches.append(args[:1])
            return subprocess.Popen(*args, **kwargs)

        with mock.patch.dict(namespace,
                             {"shard_main": shard_main_over_synthetic_suite}):
            with mock.patch.dict(os.environ, self._env(), clear=True):
                code, out, err = self._call(
                    runner["cli"],
                    argv=["--shard", "2/2", "--results-record", str(path)],
                    popen=popen_wrapper)
        self.assertEqual(code, 0, err)
        self.assertEqual(calls, [(2, 2, {"popen": popen_wrapper,
                                         "results_record": str(path)})])
        self.assertEqual(len(launches), 1, "the wrapper started the child")
        self.assertNotIn(RECORD_TOKEN, out + err)
        record = self._load(path)
        self.assertEqual(record["shard"], "2/2")
        self.assertEqual(record["token"], RECORD_TOKEN)
        self.assertTrue(record["units"])
        self.assertEqual(len(record["units_total"]), 3)


class ReconcileRegressionShardsTests(unittest.TestCase):
    """.claude/skills/corpus-management/tools/reconcile-regression-shards.py: the gate 36 shard
    reconcile. The pre-push guard runs its local mode over its 6 local
    shards. No workflow runs it now: the quality workflow's 1 small
    GitHub job runs only the section 4 CI subset of gates and the delta
    gates, and the full suite runs on the local server for the
    local-quality commit status and in the nightly sweep. Its job mode
    reads NEEDS_RESULTS as the retired summary job supplied it. FLIP
    TABLE: it keeps the needed-jobs rule (every needed job must have
    succeeded, an empty needs context fails) and adds the per-module
    credited-start reconciliation that restores the serial runner's
    refusal of a module with no credited start."""

    TOOL = SUITE_ROOT / "tools" / "reconcile-regression-shards.py"
    MODULES = ["tests.test_aa_one", "tests.test_bb_two"]
    UNITS = "a" * 64

    def _tool(self):
        return runpy.run_path(str(self.TOOL))

    def _needs(self, credited_one, credited_two, result="success",
               units_two=UNITS):
        return {
            "lint": {"result": "success", "outputs": {}},
            "regression-shard-1": {"result": result, "outputs": {
                "credited": credited_one, "units_sha256": self.UNITS,
                "selected_sha256": "1" * 64}},
            "regression-shard-2": {"result": "success", "outputs": {
                "credited": credited_two, "units_sha256": units_two,
                "selected_sha256": "2" * 64}},
        }

    def test_shards_must_agree_on_the_unit_set(self) -> None:
        """FLIP TABLE (unit-set digests): two green shards whose total
        unit-set digests differ (two runners that discovered different
        suites) fail the check, however their credited counts sum; a
        missing or malformed digest output is a refusal."""
        tool = self._tool()
        counts = "tests.test_aa_one: 1\ntests.test_bb_two: 1\n"
        code, lines = tool["reconcile"](
            self._needs(counts, counts, units_two="b" * 64), self.MODULES)
        self.assertEqual(code, 1, lines)
        self.assertTrue(any("different unit sets" in line for line in lines),
                        lines)
        for output, value in (("units_sha256", None),
                              ("selected_sha256", None),
                              ("units_sha256", "A" * 64),
                              ("selected_sha256", "abc")):
            with self.subTest(output=output, value=value):
                needs = self._needs(counts, counts)
                if value is None:
                    del needs["regression-shard-2"]["outputs"][output]
                else:
                    needs["regression-shard-2"]["outputs"][output] = value
                code, lines = tool["reconcile"](needs, self.MODULES)
                self.assertEqual(code, 2, lines)

    def _output_file(self, root: Path, name: str, credited: str,
                     units: str = UNITS, selected: str = "1" * 64) -> str:
        """A GITHUB_OUTPUT file as .claude/skills/corpus-management/tools/run-linter-regression.py --shard
        writes it (digests, then the credited heredoc)."""
        path = root / name
        path.write_text("units_sha256=%s\nselected_sha256=%s\n"
                        "credited<<GRC-CREDITED-COUNTS\n%sGRC-CREDITED-COUNTS\n"
                        % (units, selected, credited), encoding="utf-8")
        return str(path)

    def test_local_shard_outputs_mode(self) -> None:
        """FLIP TABLE (pre-push guard local shards): --shard-outputs K
        reconciles the K GITHUB_OUTPUT files the guard's shards wrote, with
        each shard's exit status. Green only when every status is 0 and
        the outputs reconcile; a failing status fails; a missing shard
        (too few pairs), an unreadable, empty or unparseable file, or a
        bad status is a refusal."""
        root = Path(tempfile.mkdtemp(prefix="reconcile-local-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        # The tool finds tests/ beside its own tools/ directory (SP1), so it
        # runs as a copy in root/tools/ over the fixture modules in root/tests/.
        (root / "tools").mkdir()
        tool = root / "tools" / self.TOOL.name
        shutil.copyfile(self.TOOL, tool)
        (root / "tests").mkdir()
        (root / "tests" / "test_aa_one.py").write_text(PASSING_MODULE)
        (root / "tests" / "test_bb_two.py").write_text(PASSING_MODULE)
        one = self._output_file(root, "one", "tests.test_aa_one: 1\n"
                                             "tests.test_bb_two: 0\n")
        two = self._output_file(root, "two", "tests.test_aa_one: 0\n"
                                             "tests.test_bb_two: 1\n",
                                selected="2" * 64)
        other = self._output_file(root, "other", "tests.test_aa_one: 0\n"
                                                 "tests.test_bb_two: 1\n",
                                  units="b" * 64)
        empty = root / "empty"
        empty.write_text("", encoding="utf-8")
        broken = root / "broken"
        broken.write_text("credited<<END\ntests.test_aa_one: 1\n",
                          encoding="utf-8")

        def run(*args):
            return subprocess.run(
                [sys.executable, str(tool), "--shard-outputs", *args],
                cwd=root, env=_minimal_environ(), capture_output=True,
                text=True, timeout=120)

        green = run("2", "0", one, "0", two)
        self.assertEqual(green.returncode, 0, green.stdout + green.stderr)
        self.assertIn("the 2 shards discovered one unit set", green.stdout)
        failed = run("2", "0", one, "1", two)
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
        self.assertIn("regression-shard-2", failed.stdout)
        differ = run("2", "0", one, "0", other)
        self.assertEqual(differ.returncode, 1, differ.stdout + differ.stderr)
        self.assertIn("different unit sets", differ.stdout)
        for label, args in (
                ("missing-shard", ("2", "0", one)),
                ("no-count", ()),
                ("bad-count", ("x", "0", one, "0", two)),
                ("bad-status", ("2", "ok", one, "0", two)),
                ("absent-file", ("2", "0", one, "0", str(root / "absent"))),
                ("empty-file", ("2", "0", one, "0", str(empty))),
                ("unterminated", ("2", "0", one, "0", str(broken)))):
            with self.subTest(label=label):
                result = run(*args)
                self.assertEqual(result.returncode, 2,
                                 result.stdout + result.stderr)
        stray = subprocess.run([sys.executable, str(self.TOOL), "--other"],
                               cwd=root, env=_minimal_environ(),
                               capture_output=True, text=True, timeout=120)
        self.assertEqual(stray.returncode, 2, stray.stdout + stray.stderr)

    def test_local_mode_reads_the_runner_output_format(self) -> None:
        """The runner's own GITHUB_OUTPUT writer and the reconcile's
        local-mode parser agree: what one shard writes, the other reads
        back as the same three outputs."""
        runner = runpy.run_path(str(SUITE_ROOT / "tools" /
                                    "run-linter-regression.py"))
        tool = self._tool()
        root = Path(tempfile.mkdtemp(prefix="reconcile-format-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        target = root / "github-output"
        counts = {"tests.test_aa_one": 2, "tests.test_bb_two": 0}
        with mock.patch.dict(os.environ, {"GITHUB_OUTPUT": str(target)}):
            self.assertIsNone(runner["_write_credited_output"](
                counts, ("c" * 64, "d" * 64)))
        parsed = tool["parse_step_outputs"](target.read_text(encoding="utf-8"))
        self.assertEqual(parsed, {
            "units_sha256": "c" * 64, "selected_sha256": "d" * 64,
            "credited": "tests.test_aa_one: 2\ntests.test_bb_two: 0\n"})

    def test_green_sums_across_shards(self) -> None:
        tool = self._tool()
        code, lines = tool["reconcile"](
            self._needs("tests.test_aa_one: 1\ntests.test_bb_two: 0\n",
                        "tests.test_aa_one: 0\ntests.test_bb_two: 2\n"),
            self.MODULES)
        self.assertEqual(code, 0, lines)
        self.assertIn("credited starts tests.test_bb_two=2", lines)

    def test_zero_credited_module_fails(self) -> None:
        """FLIP TABLE: a module whose cross-shard total is zero (a wholly
        skipped module) fails the required check, as the serial runner's
        per-module refusal would."""
        tool = self._tool()
        code, lines = tool["reconcile"](
            self._needs("tests.test_aa_one: 1\ntests.test_bb_two: 0\n",
                        "tests.test_aa_one: 2\ntests.test_bb_two: 0\n"),
            self.MODULES)
        self.assertEqual(code, 1, lines)
        self.assertTrue(any(".claude/skills/corpus-management/tests/test_bb_two.py: 0 credited starts" in line
                            for line in lines), lines)

    def test_failed_cancelled_skipped_or_empty_needs_fail(self) -> None:
        """The needed-jobs rule is kept: a needed job that failed, was
        cancelled, was skipped or is missing its result fails the check,
        and an empty needs context never passes vacuously."""
        tool = self._tool()
        for bad in ("failure", "cancelled", "skipped", None):
            with self.subTest(result=bad):
                code, lines = tool["reconcile"](
                    self._needs("tests.test_aa_one: 1\ntests.test_bb_two: 1\n",
                                "tests.test_aa_one: 1\ntests.test_bb_two: 1\n",
                                result=bad),
                    self.MODULES)
                self.assertEqual(code, 1, lines)
        code, lines = tool["reconcile"]({}, self.MODULES)
        self.assertEqual(code, 2, lines)

    def test_missing_malformed_or_wrong_scope_output_refuses(self) -> None:
        """FLIP TABLE: a shard that published no counts, unreadable counts,
        or counts for a module set other than the on-disk one is a refusal
        (exit 2), never a pass."""
        tool = self._tool()
        base = "tests.test_aa_one: 1\ntests.test_bb_two: 1\n"
        for label, other in (
                ("missing", ""),
                ("malformed", "garbage"),
                ("negative", "tests.test_aa_one: -1\ntests.test_bb_two: 1\n"),
                ("duplicate", "tests.test_aa_one: 1\ntests.test_aa_one: 1\n"),
                ("wrong-set", "tests.test_aa_one: 1\n"),
                ("foreign-module",
                 "tests.test_aa_one: 1\ntests.test_zz_other: 1\n")):
            with self.subTest(label=label):
                code, lines = tool["reconcile"](self._needs(base, other),
                                                self.MODULES)
                self.assertEqual(code, 2, lines)
        no_shards = {"lint": {"result": "success", "outputs": {}}}
        code, lines = tool["reconcile"](no_shards, self.MODULES)
        self.assertEqual(code, 2, lines)

    def test_main_reads_needs_and_on_disk_modules(self) -> None:
        """End to end: main() reads NEEDS_RESULTS and the tests/ module set
        beside its own tools/ directory (found from the script's location,
        never the working directory), and fails closed without them."""
        import json
        root = Path(tempfile.mkdtemp(prefix="reconcile-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        # A copy of the tool in a skill layout of its own: <skill>/tools/ and
        # <skill>/tests/, the layout it derives its tests folder from.
        skill = root / "skill"
        (skill / "tools").mkdir(parents=True)
        tool = skill / "tools" / self.TOOL.name
        shutil.copyfile(self.TOOL, tool)
        (skill / "tests").mkdir()
        (skill / "tests" / "test_aa_one.py").write_text(PASSING_MODULE)
        (skill / "tests" / "test_bb_two.py").write_text(PASSING_MODULE)
        # The working directory holds a decoy tests/ with another module set;
        # the tool must not read it.
        elsewhere = root / "elsewhere"
        (elsewhere / "tests").mkdir(parents=True)
        (elsewhere / "tests" / "test_zz_other.py").write_text(PASSING_MODULE)
        needs = self._needs("tests.test_aa_one: 1\ntests.test_bb_two: 0\n",
                            "tests.test_aa_one: 0\ntests.test_bb_two: 1\n")
        env = dict(_minimal_environ(), NEEDS_RESULTS=json.dumps(needs))
        for cwd in (elsewhere, skill / "tests"):
            with self.subTest(cwd=cwd.name):
                green = subprocess.run([sys.executable, str(tool)],
                                       cwd=cwd, env=env, capture_output=True,
                                       text=True, timeout=120)
                self.assertEqual(green.returncode, 0,
                                 green.stdout + green.stderr)
        for env_missing in ({}, {"NEEDS_RESULTS": "not json"}):
            with self.subTest(env=env_missing):
                bad = subprocess.run(
                    [sys.executable, str(tool)], cwd=elsewhere,
                    env=dict(_minimal_environ(), **env_missing),
                    capture_output=True, text=True, timeout=120)
                self.assertEqual(bad.returncode, 2,
                                 bad.stdout + bad.stderr)
                self.assertIn("REFUSED", bad.stderr)


# Each relocated tool states the repository root literally, at the depth
# matching its own location, not through a shared import. This file is
# .claude/skills/corpus-management/tests/test_regression_gate.py, so its
# own statement of the root is parents[4].
MARKER_ROOT = Path(__file__).resolve().parents[4]
SKILL_REL = Path(".claude/skills/corpus-management")
_SH_SCRIPT_DIR_ROOT = re.compile(
    r'^REPO_ROOT="\$\(cd "\$\{SCRIPT_DIR\}/((?:\.\./)*\.\.)" && pwd\)"$', re.M)


class RepositoryRootMarkerTests(unittest.TestCase):
    """Every relocated tool's root statement resolves to the repository root.

    The marker: the resolved root holds README.md, .claude/ and .github/, and
    the skill directory (with its SKILL.md) sits under it. Each tool's root
    statement is read from its text and resolved from the tool's own
    location, so a wrong depth in any listed tool fails here.
    """

    PY_ROOTS = {
        "tools/lint_common.py": re.compile(
            r"^REPO_ROOT: Path = Path\(__file__\)\.resolve\(\)\.parents\[(\d+)\]$", re.M),
        "tools/aiqt_rules.py": re.compile(
            r"^    return Path\(__file__\)\.resolve\(\)\.parents\[(\d+)\]$", re.M),
    }
    SH_ROOTS = {
        "tools/run_all_audits.sh": _SH_SCRIPT_DIR_ROOT,
        "tools/run-pr-time-checks.sh": _SH_SCRIPT_DIR_ROOT,
        "tools/pre-push-guard.sh": _SH_SCRIPT_DIR_ROOT,
        "tools/check-portability.sh": re.compile(
            r'^REPO_ROOT="\$\(cd "\$\(dirname "\$\{BASH_SOURCE\[0\]\}"\)/'
            r'((?:\.\./)*\.\.)" && pwd\)"$', re.M),
        "tools/quick-guard.sh": re.compile(
            r'^cd "\$\(dirname "\$0"\)/((?:\.\./)*\.\.)" \|\| exit 2$', re.M),
    }

    def assert_marker(self, root, where):
        self.assertTrue((root / "README.md").is_file(), f"{where}: {root} has no README.md")
        self.assertTrue((root / ".claude").is_dir(), f"{where}: {root} has no .claude/")
        self.assertTrue((root / ".github").is_dir(), f"{where}: {root} has no .github/")
        self.assertTrue((root / SKILL_REL / "SKILL.md").is_file(),
                        f"{where}: {root} has no {SKILL_REL}/SKILL.md")

    def statement(self, rel, pattern):
        path = MARKER_ROOT / SKILL_REL / rel
        found = pattern.findall(path.read_text(encoding="utf-8"))
        self.assertEqual(len(found), 1, f"{rel}: expected one root statement, found {found}")
        return path, found[0]

    def test_own_root_holds_marker(self):
        self.assert_marker(MARKER_ROOT, "test_regression_gate.py")

    def test_python_tool_roots(self):
        for rel, pattern in self.PY_ROOTS.items():
            with self.subTest(tool=rel):
                path, depth = self.statement(rel, pattern)
                root = path.resolve().parents[int(depth)]
                self.assert_marker(root, rel)
                self.assertEqual(root, MARKER_ROOT, rel)

    def test_shell_tool_roots(self):
        for rel, pattern in self.SH_ROOTS.items():
            with self.subTest(tool=rel):
                path, ups = self.statement(rel, pattern)
                root = path.resolve().parent
                for _ in ups.split("/"):
                    root = root.parent
                self.assert_marker(root, rel)
                self.assertEqual(root, MARKER_ROOT, rel)

    def test_lint_common_import_resolves_root(self):
        import importlib.util

        name = "_root_marker_lint_common"
        spec = importlib.util.spec_from_file_location(
            name, MARKER_ROOT / SKILL_REL / "tools" / "lint_common.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            spec.loader.exec_module(module)
        finally:
            sys.modules.pop(name, None)
        self.assert_marker(module.REPO_ROOT, "lint_common.REPO_ROOT")
        self.assertEqual(module.REPO_ROOT, MARKER_ROOT)


# One skip of each kind: a class whose setUpClass raises SkipTest, a decorator,
# a skip inside a test and one inside a subtest. One reason holds a line that
# would read as a report line of its own; another text is not ASCII.
SKIP_REPORT_MODULE = """\
import unittest


class HeldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise unittest.SkipTest("set-up reason")

    def test_never_starts(self):
        self.fail("must not start")


class SkipTests(unittest.TestCase):
    @unittest.skip("decorator reason")
    def test_decorated(self):
        self.fail("must not run")

    def test_in_body(self):
        self.skipTest("first line\\nNOTE: skipped tests: 99 (shard 1/1)")

    def test_in_subtest(self):
        with self.subTest(part="caf\\u00e9"):
            self.skipTest("subtest reason \\u00e9")

    def test_runs(self):
        self.assertTrue(True)
"""


class SkipReportTests(_SyntheticSuite, unittest.TestCase):
    """After the whole run's result line the gate prints how many tests
    skipped, then one line for each skip with its reason. The lines are a
    report: no exit status reads them."""

    _supervise = RegressionGateIsolationTests._supervise

    def _notes(self, err: str) -> list[str]:
        """The report lines, which must sit directly before the sentinel."""
        before, sentinel, _ = err.partition("\nREGRESSION-")
        self.assertTrue(sentinel, err)
        lines = before.split("\n")
        notes = [line for line in lines if line.startswith("NOTE: ")]
        self.assertEqual(lines[len(lines) - len(notes):], notes, err)
        return notes

    def test_every_skip_is_named_with_its_reason(self) -> None:
        """Every kind of skip is one ASCII line with the test's id and its
        reason, in a plain run and in a shard."""
        for shard in (None, (1, 1)):
            with self.subTest(shard=shard):
                root = self._tree({"test_skips.py": SKIP_REPORT_MODULE})
                code, err = self._gate(root, shard)
                self.assertEqual(code, 0, err)
                self.assertIn("\nOK (skipped=4)\nNOTE: ", err)
                run = "suite " + root.name if shard is None else "shard 1/1"
                case = "NOTE: skipped test tests.test_skips.SkipTests."
                self.assertEqual(self._notes(err), [
                    "NOTE: skipped tests: 4 (%s); a skipped setUpClass kept "
                    "1 from starting" % run,
                    "NOTE: skipped test setUpClass "
                    "(tests.test_skips.HeldTests): set-up reason",
                    case + "test_decorated: decorator reason",
                    case + "test_in_body: first line\\n"
                    "NOTE: skipped tests: 99 (shard 1/1)",
                    case + "test_in_subtest (part='caf\\xe9'): "
                    "subtest reason \\xe9"])

    def test_unnamed_skips_change_no_exit_status(self) -> None:
        """A module result whose skip list is missing, or does not fit its
        skip count, is said to be so, and the run stays green."""
        result = '"cases": None}'
        self.assertEqual(FAKE_MODULE_PROCESS.count(result), 1)
        for skips in ("", ', "skips": []', ', "skips": "x"',
                      ', "skips": [["a", 1]]',
                      ', "skips": [["a", "b"], ["c", "d"]]'):
            stand_in = FAKE_MODULE_PROCESS.replace(
                "[0, 0, 0, 0, 0]", "[0, 0, 1, 0, 0]").replace(
                result, result[:-1] + skips + "}")
            for shard in (False, True):
                with self.subTest(skips=skips, shard=shard), \
                        mock.patch.dict(globals(),
                                        FAKE_MODULE_PROCESS=stand_in):
                    code, err = self._supervise(None, shard)
                    self.assertEqual(code, 0, err)
                    notes = self._notes(err)
                    self.assertEqual(len(notes), 3, err)
                    self.assertRegex(
                        notes[0], r"^NOTE: skipped tests: 2 \((suite|shard) ")
                    self.assertEqual(notes[1:], [
                        "NOTE: skipped tests not named: 1 of tests.test_aa",
                        "NOTE: skipped tests not named: 1 of tests.test_bb"])

    def test_echo_marker_and_token(self) -> None:
        """The no-argument run prints the audit runner's echo marker once
        when it is given a token, and no test process inherits the token.
        test_linters.py holds the marker equal to the audit runner's."""
        runner = self._runner()
        self.assertTrue("RUNNER_ECHO_MARKER" in runner, "no echo marker")
        name = runner["RUNNER_ECHO_TOKEN_ENV"]
        for token in ("0f1e2d3c", "", None):
            with self.subTest(token=token):
                seen = []

                def stub(**_kwargs):
                    seen.append(os.environ.get(name))
                    return 0

                env = _minimal_environ()
                if token is not None:
                    env[name] = token
                out = io.StringIO()
                with mock.patch.dict(os.environ, env, clear=True), \
                        mock.patch.dict(runner["cli"].__globals__,
                                        {"main": stub}), \
                        contextlib.redirect_stdout(out):
                    self.assertEqual(runner["cli"]([]), 0)
                self.assertEqual(seen, [None])
                self.assertEqual(
                    out.getvalue(),
                    runner["RUNNER_ECHO_MARKER"] + " " + token + "\n"
                    if token else "")


if __name__ == "__main__":
    unittest.main()
