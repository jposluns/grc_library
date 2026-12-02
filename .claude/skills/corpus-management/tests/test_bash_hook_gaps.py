"""Regression tests for the Bash guard hooks: two wrapper-option gaps (the bulk-add hook and the command-word helper), the fail-closed guard, the bulk-add text test.

What the hooks refuse, under what condition, and what they do not cover is stated in one
place, the table in .claude/skills/corpus-management/docs/guide-command-text-hooks.md;
this module does not restate it. GuaranteeTableTests checks that each row of that table
cites lines of code that hold the text the row quotes, and that the hook docstrings point
to its rows.
"""

import ast
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tokenize
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[4]
HOOKS = ROOT / ".claude" / "hooks"
GUIDE = ROOT / ".claude/skills/corpus-management/docs/guide-command-text-hooks.md"
GATE_111 = ROOT / ".claude/skills/corpus-management/tools/lint-hooks-syntax.py"
ESCAPE = "GRC_ALLOW_BULK_ADD"
G = "git"

# The five Bash guard hooks and the name each prints in its refusals.
NAMES = {
    "block-bulk-git-add": "bulk-git-add",
    "block-repeated-tool-failure": "repeated-tool-failure",
    "block-stdin-interpreter": "stdin-interpreter",
    "block-unbumped-version-commit": "unbumped-version-commit",
    "block-verification-pipes": "verification-pipes",
}
# The three hooks that allow a call to another tool before reading its command.
CHECK_TOOL_NAME = ("block-bulk-git-add", "block-stdin-interpreter",
                   "block-unbumped-version-commit")


def load(rel, name):
    """Load a hook or helper as a module (not __main__), with a unique module name."""
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def hook_env(**extra):
    env = {k: v for k, v in os.environ.items()
           if k not in (ESCAPE, "HOOK_STATE_FILE") and not k.startswith("GIT_")}
    env.update(extra)
    return env


def run_hook(path, payload, env=None, cwd=ROOT):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    return subprocess.run([sys.executable, "-I", str(path)], cwd=str(cwd), input=raw,
                          env=env if env is not None else hook_env(), capture_output=True,
                          text=True, timeout=60)


def bash(command):
    return {"tool_name": "Bash", "tool_input": {"command": command}}


def guide_table():
    """The guide's text, flattened, with its escaped table pipes restored. A later change moved
    each guarantee and residual statement of the hook docstrings, the guard comment and
    the guide's prose into the guide's table (GuaranteeTableTests), so the pins on that
    text read it here."""
    return " ".join(GUIDE.read_text(encoding="utf-8").replace("\\|", "|").split())


def refusal_prefix(hook):
    return ("BLOCKED (" + NAMES[hook] + "): internal error in " + hook + ".py, so the tool "
            "call is refused (fail closed): ")


def earlier_words(util):
    def words(line):
        tokens = util._line_tokens(line)
        i = util.command_index(tokens, False)
        return {os.path.basename(tokens[i])} if i < len(tokens) else set()
    return words


class CommandWordValueOptionTests(unittest.TestCase):
    """The command-word gap: command_word skips a wrapper option's value and stops at --; command_words
    keeps the earlier reading as well."""

    # (line, command_word, command_words)
    ROWS = (
        ("timeout -s KILL 5 git add -A", "git", {"git", "KILL"}),
        ("sudo -u root bash", "bash", {"bash", "root"}),
        ("sudo -Eu root bash", "bash", {"bash", "root"}),
        ("sudo -uroot bash", "bash", {"bash"}),
        ("sudo --user root bash", "bash", {"bash", "root"}),
        ("sudo --user=root bash", "bash", {"bash"}),
        ("env -C /r -u X A=1 bash", "bash", {"bash", "r"}),
        ("nice -n 5 bash", "bash", {"bash"}),
        ("nice -n -5 bash", "bash", {"bash"}),
        ("stdbuf -o L bash", "bash", {"bash", "L"}),
        ("stdbuf -oL bash", "bash", {"bash"}),
        ("xargs -I {} bash", "bash", {"bash", "{}"}),
        ("exec -a name bash", "bash", {"bash", "name"}),
        ("ionice -c 3 bash", "bash", {"bash"}),
        ("timeout 5 bash", "bash", {"bash"}),
        ("sudo -- bash", "bash", {"bash"}),
        # A dash-led program word after -- (the command-word gap): the earlier reading found no word.
        ("env -- -tools/bash", "bash", {"bash"}),
        ("sudo -u root -- -x/sh", "sh", {"sh", "root"}),
        ("env -- cat", "cat", {"cat"}),
        ("A=1 bash", "bash", {"bash"}),
        ("cat f", "cat", {"cat"}),
        ("sudo -u", "", set()),
        ("", "", set()),
    )

    def setUp(self):
        self.util = load(".claude/hooks/_hookutil.py", "_hookutil_command_words")

    def test_rows(self):
        for line, word, words in self.ROWS:
            with self.subTest(line=line):
                self.assertEqual(self.util.command_word(line), word)
                self.assertEqual(self.util.command_words(line), words)

    def test_earlier_reading_is_one_of_the_words(self):
        # command_words always holds the earlier reading's word, so no consumer that
        # checks every word loses what the earlier reading found.
        for line, _word, words in self.ROWS:
            with self.subTest(line=line):
                self.assertLessEqual(earlier_words(self.util)(line), words)

    def test_flip_earlier_reader_reads_the_option_value(self):
        # Without the value table the word after -u or -s is taken as the command, and a
        # dash-led program after -- is skipped as an option.
        self.assertEqual(earlier_words(self.util)("timeout -s KILL 5 git add -A"), {"KILL"})
        self.assertEqual(earlier_words(self.util)("sudo -u root bash"), {"root"})
        self.assertEqual(earlier_words(self.util)("env -- -tools/bash"), set())


class HeredocProgramAfterWrapperOptionTests(unittest.TestCase):
    """The command-word gap: a heredoc fed to a shell after a wrapper option and its value, or to a
    dash-led program after --, is a program."""

    KEPT = (
        "sudo -u root bash <<'EOF'\nPAYLOAD\nEOF",
        "timeout -s KILL 5 sh <<'EOF'\nPAYLOAD\nEOF",
        "env -C /tmp bash <<'EOF'\nPAYLOAD\nEOF",
        "sudo -Eu root bash <<'EOF'\nPAYLOAD\nEOF",
        "sudo --user root bash <<'EOF'\nPAYLOAD\nEOF",
        "env -- -tools/bash <<'EOF'\nPAYLOAD\nEOF",
        "sudo -u root -- -x/sh <<'EOF'\nPAYLOAD\nEOF",
    )
    # Sibling rows whose reading must not move.
    STRIPPED = (
        "sudo -u root cat > f <<'EOF'\nPAYLOAD\nEOF",
        "timeout -s KILL 5 cat > f <<'EOF'\nPAYLOAD\nEOF",
        "sudo --user=root cat > f <<'EOF'\nPAYLOAD\nEOF",
        "env -- -tools/cat > f <<'EOF'\nPAYLOAD\nEOF",
        "env -- cat > f <<'EOF'\nPAYLOAD\nEOF",
        "cat > f <<'EOF'\nPAYLOAD\nEOF",
        "python3 <<'EOF'\nPAYLOAD\nEOF",
    )
    STILL_KEPT = (
        "sudo -u bash cat > f <<'EOF'\nPAYLOAD\nEOF",     # the earlier reading kept it
        "bash <<'EOF'\nPAYLOAD\nEOF",
        "-tools/bash <<'EOF'\nPAYLOAD\nEOF",              # no wrapper: never skipped
        "sudo sh <<'EOF'\nPAYLOAD\nEOF",
        "cat > f <<EOF\nPAYLOAD\nEOF",                     # unquoted tag expands
    )

    def setUp(self):
        self.util = load(".claude/hooks/_hookutil.py", "_hookutil_heredoc_bodies")

    def test_program_bodies_are_kept(self):
        for command in self.KEPT + self.STILL_KEPT:
            with self.subTest(command=command):
                self.assertIn("PAYLOAD", self.util.strip_heredocs(command))

    def test_data_bodies_are_stripped(self):
        for command in self.STRIPPED:
            with self.subTest(command=command):
                self.assertNotIn("PAYLOAD", self.util.strip_heredocs(command))

    def test_flip_earlier_reader_strips_the_program_body(self):
        with mock.patch.object(self.util, "command_words", earlier_words(self.util)):
            for command in self.KEPT:
                with self.subTest(command=command):
                    self.assertNotIn("PAYLOAD", self.util.strip_heredocs(command))
            for command in self.STILL_KEPT:
                with self.subTest(command=command):
                    self.assertIn("PAYLOAD", self.util.strip_heredocs(command))

    def test_bulk_add_hook_sees_the_sweep_in_the_program_body(self):
        # The text test reads every heredoc body as text, so a sweep in a
        # body fed to a program that is not a shell is refused too; a named path is not.
        for refused, allowed in (
                ("sudo -u root bash <<'EOF'\n" + G + " add -A\nEOF",
                 "sudo bash <<EOF\n" + G + " add a.md\nEOF"),
                ("env -- -tools/bash <<'EOF'\n" + G + " add -A\nEOF",
                 "env -- -x/tee f <<EOF\n" + G + " add a.md\nEOF"),
                ("sudo -u root cat > f <<'EOF'\n" + G + " add -A\nEOF",
                 "cat > f <<EOF\n" + G + " add a.md\nEOF")):
            # The character rule: an allowed row has no quote, since a quote beside git add refuses.
            with self.subTest(command=refused):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(refused))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("tree-wide or unspecified scope", r.stderr)
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(allowed))
                self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout + r.stderr)


class BulkAddWrapperFormTests(unittest.TestCase):
    """The bulk-add gap: a sweep behind a wrapper option and its value (rows B1 and B11 of the guide
    table)."""

    REFUSED = (
        "timeout -s KILL 5 " + G + " add -A",
        "timeout --signal KILL 5 " + G + " add --all",
        "sudo -u root " + G + " add -A",
        "sudo -Eu root " + G + " commit -a",
        "sudo --user root " + G + " add .",
        "env -C /r " + G + " add .",
        "env -u HOME " + G + " add -u",
        "env -- -x/" + G + " add -A",
        "stdbuf -o L " + G + " add -u",
        "xargs -I {} " + G + " add -A",
        "exec -a name " + G + " add -A",
        "ionice -c idle " + G + " add -A",
        "nice -n 5 timeout -s TERM 5 " + G + " add -A",
        "timeout -s KILL 5 sh -c '" + G + " add -A'",
        "echo hi && sudo -u root " + G + " commit -am x",
    )
    # Sibling rows whose verdict must not move: named-path staging and other git commands
    # behind the same wrappers stay allowed.
    ALLOWED = (
        "timeout -s KILL 5 " + G + " add a.md",
        "sudo " + G + " add -- a.md b.md",
        "env -C /r " + G + " status --short",
        "env -- -x/" + G + " add a.md",
        "stdbuf -o L " + G + " add a.md",
        "sudo " + G + " commit -m 'message'",
    )
    # The text test: a wrapper's option or a directory that is a sweep token refuses, an
    # accepted false refusal, and xargs hands git pathspecs the text does not hold.
    OVER_REFUSED = (
        "sudo -u root " + G + " add -- a.md b.md",
        "sudo -u root " + G + " add -A -- executive/",
        "sudo -u root " + G + " commit -m 'message'",
        "xargs -I {} " + G + " add {}",
        # The escape is honoured only before git itself.
        ESCAPE + "=1 timeout -s KILL 5 " + G + " add -A",
    )
    # Refused by the earlier reading already: still refused.
    STILL_REFUSED = (
        "sudo -u " + G + " add -A",
        "sudo " + G + " add -A",
        "timeout 5 " + G + " add -A",
        "nice -n 5 " + G + " add -A",
        "env " + G + " add -A",
        "ionice -c 3 " + G + " add -A",          # a numeric value reads as a duration
        "nice -n 5 timeout -k 1 5 " + G + " add -A",
    )

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_wrappers")

    def test_wrapper_forms_are_refused_by_the_shipped_hook(self):
        for command in self.REFUSED:
            with self.subTest(command=command):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("BLOCKED (bulk-git-add): a git stage/commit with tree-wide",
                              r.stderr)

    def test_named_path_staging_and_siblings_are_allowed(self):
        for command in self.ALLOWED:
            with self.subTest(command=command):
                self.assertIsNone(self.hook.refusal(command))
        r = run_hook(HOOKS / "block-bulk-git-add.py", bash(self.ALLOWED[0]))
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout + r.stderr)

    def test_earlier_refusals_are_kept(self):
        for command in self.STILL_REFUSED:
            with self.subTest(command=command):
                self.assertIsNotNone(self.hook.refusal(command))

    def test_wrapper_options_that_are_sweep_tokens_refuse(self):
        for command in self.OVER_REFUSED:
            with self.subTest(command=command):
                self.assertIsNotNone(self.hook.refusal(command))

    def test_flip_without_the_text_test_the_wrapper_forms_are_allowed(self):
        for command in self.REFUSED + self.STILL_REFUSED:
            self.assertIsNotNone(self.hook.refusal(command), command)
        # The command-word reading is gone, and the text test alone finds
        # git behind a wrapper, so taking it out lets every wrapper form through.
        with mock.patch.object(self.hook, "sweep_text", lambda command: None):
            for command in self.REFUSED + self.STILL_REFUSED:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))

    def test_every_wrapper_form_of_a_sweep_is_refused(self):
        # The text test reads git anywhere, so each sweep is refused behind every wrapper,
        # alone or after another command, and a named path behind a wrapper whose own words
        # hold no sweep token is allowed.
        wrappers = ("", "sudo ", "sudo -u ", "sudo -u root ", "timeout 5 ", "timeout -s KILL 5 ",
                    "env ", "env -C /r ", "env -- ", "nice -n 5 ", "stdbuf -o L ",
                    "xargs -I {} ", "exec -a x ", "ionice -c 3 ", "A=1 sudo -u root ",
                    "sudo -u git ")
        sweeps = (G + " add -A", G + " commit -a", G + " add -- .", "sh -c '" + G + " add -A'",
                  G + " " + G + " add -A")
        allowed = 0
        for w in wrappers:
            for t in sweeps:
                for command in (w + t, "echo x; " + w + t):
                    with self.subTest(command=command):
                        self.assertIsNotNone(self.hook.refusal(command))
            if not any(self.hook.sweep_token(p) for p in self.hook.text_pieces(w)):
                allowed += 1
                with self.subTest(command=w + G + " add a.md"):
                    self.assertIsNone(self.hook.refusal(w + G + " add a.md"))
        self.assertGreater(allowed, 0)


class BulkAddUnsplittableSegmentTests(unittest.TestCase):
    """A sweep in a segment shlex cannot split (row B1 of the guide
    table)."""

    REFUSED = (
        G + " add -A  # stage it all, it's fine",
        "sudo -u root " + G + " add -A # don't",
        G + " commit -a # it's done",
        G + " add . # it's all",
    )
    # Siblings whose verdict must not move: named paths behind such a comment, and quoted
    # text that holds a separator and no sweep token.
    ALLOWED = (
        G + " commit -m x a.md # it's fine",      # a quote beside git add refuses
        G + " commit -m \"fix (scope)\"",
        G + " commit -m \"a; b\"",
        G + " commit -m \"it's (done)\"",
        "echo it's",
    )

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_unsplittable")

    def test_sweep_behind_an_unsplittable_comment_is_refused(self):
        for command in self.REFUSED:
            with self.subTest(command=command):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("tree-wide or unspecified scope", r.stderr)

    def test_siblings_are_allowed(self):
        for command in self.ALLOWED:
            with self.subTest(command=command):
                self.assertIsNone(self.hook.refusal(command))

    def test_flip_earlier_tokeniser_allows_the_sweep(self):
        # The text test reads every piece, comments included, and it is
        # the only reading left, so taking it out lets the sweep through.
        with mock.patch.object(self.hook, "sweep_text", lambda command: None):
            for command in self.REFUSED:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))


class FailClosedInternalErrorTests(unittest.TestCase):
    """Endings of a Bash guard hook's own code before its verdict, each run against the
    hooks: what each ending does is stated in rows F3, F4, F9 and F12 of the guide table."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="fail-closed-")
        self.addCleanup(self.tmp.cleanup)
        self.state = os.path.join(self.tmp.name, "recent-blocks.jsonl")
        patcher = mock.patch.dict(os.environ, {"HOOK_STATE_FILE": self.state})
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop(ESCAPE, None)

    def env(self):
        return hook_env(HOOK_STATE_FILE=self.state)

    def _main(self, hook, payload, *argv):
        stderr = io.StringIO()
        raw = payload if isinstance(payload, str) else json.dumps(payload)
        escaped = None
        with mock.patch.object(sys, "stdin", io.StringIO(raw)), \
                contextlib.redirect_stderr(stderr):
            try:
                rc = hook.main(list(argv)) if argv else hook.main()
            except BaseException as exc:    # a KeyboardInterrupt would stop unittest itself
                escaped = exc
        if escaped is not None:
            self.fail("main() did not reach a verdict: it raised " + repr(escaped))
        return rc, stderr.getvalue()

    def assert_one_line(self, name, rc, stderr, error):
        self.assertEqual(rc, 2, stderr)
        self.assertTrue(stderr.endswith("\n"), repr(stderr))
        self.assertEqual(len(stderr.splitlines()), 1, repr(stderr))
        self.assertTrue(stderr.startswith(refusal_prefix(name)), stderr)
        self.assertIn(error, stderr)

    @staticmethod
    def boom(*_args, **_kwargs):
        raise RuntimeError("injected fault\nsecond line")

    ERROR = "RuntimeError: injected fault\\nsecond line"

    # (hook, function main() calls, payload, main()'s argv)
    CASES = (
        ("block-bulk-git-add", "refusal", bash(G + " status"), ()),
        ("block-verification-pipes", "shell_violation", bash("echo hi"), ()),
        ("block-stdin-interpreter", "decide", bash("echo hi"), ()),
        ("block-unbumped-version-commit", "is_commit", bash(G + " commit -m x"), ()),
        ("block-repeated-tool-failure", "decide", bash("echo hi"), ("hook",)),
    )

    def test_each_hook_refuses_an_internal_error_in_one_line(self):
        for name, target, payload, argv in self.CASES:
            with self.subTest(hook=name):
                hook = load(".claude/hooks/" + name + ".py", "_fail_closed_" + name.replace("-", "_"))
                with mock.patch.object(hook, target, self.boom):
                    rc, stderr = self._main(hook, payload, *argv)
                self.assert_one_line(name, rc, stderr, self.ERROR)

    def test_each_hook_refuses_keyboard_interrupt_and_system_exit(self):
        # These are not Exception subclasses, so a hook that
        # caught only Exception let them end it with no exit 2.
        for error, shown in ((KeyboardInterrupt(), "KeyboardInterrupt"),
                             (SystemExit(0), "SystemExit: 0"),
                             (GeneratorExit("closed"), "GeneratorExit: closed")):
            def raises(*_args, _error=error, **_kwargs):
                raise _error
            for name, target, payload, argv in self.CASES:
                with self.subTest(hook=name, error=shown):
                    hook = load(".claude/hooks/" + name + ".py",
                                "_fail_closed_base_" + name.replace("-", "_"))
                    with mock.patch.object(hook, target, raises):
                        rc, stderr = self._main(hook, payload, *argv)
                    self.assert_one_line(name, rc, stderr, shown)

    def test_same_refusal_line_in_every_hook(self):
        # The guard block is one text in all five hooks; only the line naming the hook differs.
        blocks = {}
        for name in NAMES:
            text = (HOOKS / (name + ".py")).read_text(encoding="utf-8")
            start = text.index("# FAIL-CLOSED GUARD (owner ruling).")
            end = text.index("# END FAIL-CLOSED GUARD\n", start)
            block = text[start:end]
            names_line = ("_FC_HOOK, _FC_FILE = " + repr(NAMES[name]) + ", "
                          + repr(name + ".py") + "\n")
            self.assertEqual(block.count(names_line), 1, name)
            blocks[name] = block.replace(names_line, "")
            self.assertEqual(text.count("def internal_error("), 1, name)
        self.assertEqual(len(set(blocks.values())), 1, sorted(blocks))
        for name in NAMES:
            hook = load(".claude/hooks/" + name + ".py", "_fail_closed_line_" + name.replace("-", "_"))
            self.assertEqual(hook._fc_line(ValueError("x")), refusal_prefix(name) + "ValueError: x")
            self.assertFalse(hook._FC_ARMED)

    def test_unbumped_read_path_errors_refuse(self):
        name = "block-unbumped-version-commit"
        hook = load(".claude/hooks/" + name + ".py", "_fail_closed_unbumped_read")
        error = subprocess.CalledProcessError(128, ["git", "diff"])
        for target, value in (("commit_target", self.boom), ("git", mock.Mock(side_effect=error))):
            with self.subTest(target=target), mock.patch.object(hook, "commit_target",
                                                                return_value=""), \
                    mock.patch.object(hook, target, value):
                rc, stderr = self._main(hook, bash(G + " commit -m x"))
                self.assert_one_line(name, rc, stderr,
                                     "RuntimeError" if target == "commit_target"
                                     else "CalledProcessError")

    def _candidate_run(self, hook, root, staged, deleted=()):
        """main() for `git commit -m x` with the given staged paths under root."""
        def git(_root, *args):
            if "--name-only" in args and "--diff-filter=D" in args:
                return "".join(p + "\n" for p in deleted)
            if "--name-only" in args:
                return "".join(p + "\n" for p in staged)
            # The date note's staged diff and staged text, as git gives them (row U6).
            if "--unified=0" in args:
                return ""
            if args[:1] == ("show",):
                return (root / args[1][1:]).read_text(encoding="utf-8")
            raise subprocess.CalledProcessError(128, ["git", *args])
        with mock.patch.object(hook, "commit_target", return_value=""), \
                mock.patch.object(hook, "project_root", return_value=root), \
                mock.patch.object(hook, "git", git):
            return self._main(hook, bash(G + " commit -m x"))

    def test_unbumped_candidate_read_error_refuses(self):
        # A read error on a staged .md candidate skipped it, so the commit
        # passed without its version check.
        name = "block-unbumped-version-commit"
        hook = load(".claude/hooks/" + name + ".py", "_fail_closed_unbumped_candidate")
        root = Path(self.tmp.name) / "repo"
        (root / "dir.md").mkdir(parents=True)
        rc, stderr = self._candidate_run(hook, root, ["dir.md"])
        self.assert_one_line(name, rc, stderr, "IsADirectoryError")
        rc, stderr = self._candidate_run(hook, root, ["gone.md"])
        self.assert_one_line(name, rc, stderr, "FileNotFoundError")
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            locked = root / "locked.md"
            locked.write_text("**Version:** 1.0.0\n", encoding="utf-8")
            locked.chmod(0)
            self.addCleanup(locked.chmod, 0o644)
            rc, stderr = self._candidate_run(hook, root, ["locked.md"])
            self.assert_one_line(name, rc, stderr, "PermissionError")

    def test_unbumped_staged_deletion_and_other_files_still_allow(self):
        hook = load(".claude/hooks/block-unbumped-version-commit.py",
                    "_fail_closed_unbumped_deletion")
        root = Path(self.tmp.name) / "repo2"
        (root / "notes").mkdir(parents=True)
        (root / "plain.md").write_text("no version here\n", encoding="utf-8")
        for staged, deleted in ((["gone.md"], ["gone.md"]),      # a staged deletion
                                (["notes"], []),                 # not .md: never read
                                (["missing.txt"], []),
                                (["plain.md"], [])):             # no Version line
            with self.subTest(staged=staged):
                rc, stderr = self._candidate_run(hook, root, staged, deleted)
                self.assertEqual((rc, stderr), (0, ""))

    def test_unbumped_payload_cwd_outside_a_repository_refuses(self):
        # The read-path example the docstring gives is a real input.
        name = "block-unbumped-version-commit"
        outside = Path(self.tmp.name) / "not-a-repo"
        outside.mkdir()
        env = self.env()
        env["GIT_CEILING_DIRECTORIES"] = str(Path(self.tmp.name))
        payload = dict(bash(G + " commit -m x"), cwd=str(outside))
        r = run_hook(HOOKS / (name + ".py"), payload, env=env)
        self.assert_one_line(name, r.returncode, r.stderr, "CalledProcessError")
        # Sibling: a -C commit still steps aside before anything is read.
        payload = dict(bash(G + " -C /nonexistent/w commit -m x"), cwd=str(outside))
        r = run_hook(HOOKS / (name + ".py"), payload, env=env)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        text = guide_table()
        self.assertNotIn("(a `git -C` target that is not a repository, for example)", text)
        self.assertIn("(a payload `cwd` that is not inside a Git repository, for example)",
                      text)

    def test_stdin_decoder_internal_error_is_one_line_and_input_error_a_parse_failure(self):
        # An unexpected error in the $'...' decoder became a parse failure.
        name = "block-stdin-interpreter"
        hook = load(".claude/hooks/" + name + ".py", "_fail_closed_stdin_decoder")
        with mock.patch.object(hook, "_decode_ansi_c", self.boom):
            rc, stderr = self._main(hook, bash("echo $'x' hi"))
        self.assert_one_line(name, rc, stderr, self.ERROR)
        r = run_hook(HOOKS / (name + ".py"), bash("echo $'\\c\ud800'"), env=self.env())
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("whose escapes could not be decoded (UnicodeEncodeError)", r.stderr)
        self.assertNotIn("internal error", r.stderr)

    def test_repeated_hook_refuses_without_its_state_helper(self):
        name = "block-repeated-tool-failure"
        hook = load(".claude/hooks/" + name + ".py", "_fail_closed_repeated_helper")
        with mock.patch.object(hook, "_hook_state", None):
            rc, stderr = self._main(hook, bash("echo hi"), "hook")
        self.assert_one_line(name, rc, stderr, "RuntimeError: the _hook_state helper is not loaded")

    def test_verification_pipes_refuses_without_its_recorder(self):
        # Verification-pipes loaded its _hook_state recorder
        # only once it had decided to refuse, and skipped the record when the load failed,
        # so a missing or broken helper never refused an allowed command. It now loads the
        # helper before the decision (guide row V11), as the other hooks load theirs.
        name = "block-verification-pipes"
        state = (HOOKS / "_hook_state.py").read_text(encoding="utf-8")
        helpers = (
            (None, "FileNotFoundError"),
            ("raise RuntimeError('broken helper (fixture)')\n",
             "RuntimeError: broken helper (fixture)"),
            (state + "\ndel record_block\n", "AttributeError"),
        )
        refused = "./.claude/skills/corpus-management/tools/run_all_audits.sh | tail -3"
        for i, (source, error) in enumerate(helpers):
            root, hooks = self._arena("pipes-helper-" + str(i), helpers={"_hook_state.py": source})
            for command in ("echo hi", refused):
                with self.subTest(error=error, command=command):
                    r = run_hook(hooks / (name + ".py"), bash(command), env=self.env(), cwd=root)
                    self.assert_one_line(name, r.returncode, r.stderr, error)
        # Siblings: with the helper in place the verdicts do not move.
        r = run_hook(HOOKS / (name + ".py"), bash("echo hi"), env=self.env())
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        r = run_hook(HOOKS / (name + ".py"), bash(refused), env=self.env())
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("BLOCKED (verification-pipes): (RM-10)", r.stderr)
        # Flip: loading the helper only at the recording site, as before, lets an allowed
        # command through with the helper missing.
        root, hooks = self._arena("pipes-helper-flip", edits={name + ".py": (
            'record_block = _load_sibling("_hook_state").record_block\n',
            'record_block = lambda *a: _load_sibling("_hook_state").record_block(*a)\n')},
            helpers={"_hook_state.py": None})
        r = run_hook(hooks / (name + ".py"), bash("echo hi"), env=self.env(), cwd=root)
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def _arena(self, label, edits=None, helpers=None):
        """A repository-shaped directory holding a copy of .claude/hooks. edits maps a hook
        file name to (old, new) text replaced once in its copy; helpers maps a helper file
        name to its replacement source, or None to leave it out."""
        root = Path(self.tmp.name) / label
        hooks = root / ".claude" / "hooks"
        shutil.copytree(HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
        for file, (old, new) in (edits or {}).items():
            text = (hooks / file).read_text(encoding="utf-8")
            self.assertEqual(text.count(old), 1, (file, old))
            (hooks / file).write_text(text.replace(old, new), encoding="utf-8")
        for file, source in (helpers or {}).items():
            if source is None:
                (hooks / file).unlink()
            else:
                (hooks / file).write_text(source, encoding="utf-8")
        return root, hooks

    def test_broken_partial_or_missing_helper_refuses_through_the_entry_point(self):
        # A partial helper raised AttributeError
        # outside every handler, and a helper's own SystemExit(0) or KeyboardInterrupt
        # ended the hook with no exit 2. A helper that ends the decision process with
        # exit 0 leaves no verdict record, so the line names that ending.
        util = (HOOKS / "_hookutil.py").read_text(encoding="utf-8")
        state = (HOOKS / "_hook_state.py").read_text(encoding="utf-8")
        cases = (
            ("block-bulk-git-add", "_hookutil.py", "raise RuntimeError('broken helper (fixture)')\n",
             "RuntimeError: broken helper (fixture)"),
            ("block-bulk-git-add", "_hookutil.py", None, "FileNotFoundError"),
            ("block-bulk-git-add", "_hookutil.py", util + "\ndel strip_heredocs\n",
             "AttributeError"),
            ("block-bulk-git-add", "_hookutil.py", "import sys\nsys.exit(0)\n",
             "NoVerdict: the decision process exited with status 0 without a verdict"),
            ("block-bulk-git-add", "_hookutil.py", "raise KeyboardInterrupt\n",
             "KeyboardInterrupt"),
            ("block-repeated-tool-failure", "_hook_state.py",
             "raise RuntimeError('broken helper (fixture)')\n",
             "RuntimeError: broken helper (fixture)"),
            ("block-repeated-tool-failure", "_hook_state.py", None, "FileNotFoundError"),
            ("block-repeated-tool-failure", "_hook_state.py",
             state + "\ndel subject_from_payload\n", "AttributeError"),
            ("block-repeated-tool-failure", "_hook_state.py", "import sys\nsys.exit(0)\n",
             "NoVerdict: the decision process exited with status 0 without a verdict"),
        )
        for i, (hook, helper, source, error) in enumerate(cases):
            with self.subTest(hook=hook, error=error):
                root, hooks = self._arena("helper-" + str(i), helpers={helper: source})
                r = run_hook(hooks / (hook + ".py"), bash(G + " add -A"), env=self.env(), cwd=root)
                self.assert_one_line(hook, r.returncode, r.stderr, error)

    def test_error_in_top_level_code_refuses(self):
        # An exception in a hook's top-level code, before main() runs.
        root, hooks = self._arena("top-level", edits={
            name + ".py": ("# END FAIL-CLOSED GUARD\n",
                           "# END FAIL-CLOSED GUARD\nraise MemoryError('injected at load')\n")
            for name in NAMES})
        for name in NAMES:
            with self.subTest(hook=name):
                r = run_hook(hooks / (name + ".py"), bash("echo hi"), env=self.env(), cwd=root)
                self.assert_one_line(name, r.returncode, r.stderr,
                                     "MemoryError: injected at load")

    def _blocked_hook(self, path, cwd):
        """A hook process blocked reading a payload that never ends."""
        proc = subprocess.Popen([sys.executable, "-I", str(path)], cwd=str(cwd),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, env=self.env())
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        proc.stdin.write(b"{")
        proc.stdin.flush()
        return proc

    def _finish(self, proc):
        """Wait for the hook to end on its own, its stdin still open, and return its exit
        code and output."""
        proc.wait(timeout=30)
        text = (proc.stdout.read() + proc.stderr.read()).decode("utf-8", "replace")
        for stream in (proc.stdin, proc.stdout, proc.stderr):
            stream.close()
        return proc.returncode, text

    def test_deadline_refuses(self):
        # A timeout: a hook that reaches no verdict ends itself before a host timeout would.
        root, hooks = self._arena("deadline", edits={
            name + ".py": ("_FC_DEADLINE_SECONDS = 30\n", "_FC_DEADLINE_SECONDS = 1\n")
            for name in NAMES})
        for name in NAMES:
            with self.subTest(hook=name):
                rc, text = self._finish(self._blocked_hook(hooks / (name + ".py"), root))
                self.assert_one_line(name, rc, text,
                                     "TimeoutError: no verdict within the hook's deadline of 1 s")

    MALFORMED = ("", "not json", "[]", "null", "7",
                 json.dumps({"tool_name": "Bash", "tool_input": []}),
                 json.dumps({"tool_name": "Bash", "tool_input": "x"}),
                 json.dumps({"tool_name": "Bash", "tool_input": {"command": ["git", "add", "-A"]}}),
                 json.dumps({"tool_name": "Bash", "tool_input": {"command": 5}}))

    def test_malformed_payload_refuses_in_one_line(self):
        # A malformed payload allowed; the fail-closed guard refuses it.
        for name in NAMES:
            for raw in self.MALFORMED:
                with self.subTest(hook=name, raw=raw):
                    r = run_hook(HOOKS / (name + ".py"), raw, env=self.env())
                    self.assert_one_line(name, r.returncode, r.stdout + r.stderr, ": ")

    def test_other_tool_and_empty_command_still_allow(self):
        for name in NAMES:
            raws = [json.dumps({"tool_name": "Bash", "tool_input": {}}),
                    json.dumps({"tool_name": "Bash", "tool_input": {"command": None}}),
                    json.dumps({"tool_name": "Bash"})]
            if name in CHECK_TOOL_NAME:
                raws.append(json.dumps({"tool_name": "Read",
                                        "tool_input": {"command": G + " add -A"}}))
                raws.append(json.dumps({"tool_name": "Read", "tool_input": []}))
            for raw in raws:
                with self.subTest(hook=name, raw=raw):
                    r = run_hook(HOOKS / (name + ".py"), raw, env=self.env())
                    self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_ordinary_verdicts_do_not_move(self):
        allowed = {
            "block-bulk-git-add": G + " add a.md",
            "block-verification-pipes": "echo hi",
            "block-stdin-interpreter": "echo hi",
            "block-repeated-tool-failure": "echo fresh-command",
            "block-unbumped-version-commit": "echo hi",
        }
        refused = {
            "block-bulk-git-add": (G + " add -A", "\nWHY: "),
            "block-verification-pipes": ("python3 .claude/skills/corpus-management/tools/"
                                         "lint-metadata.py | tail -n 5", "\nWHY: "),
            "block-stdin-interpreter": ("python3 -I - <<'EOF'\nEOF", "\nWHY: "),
        }
        for name, command in allowed.items():
            with self.subTest(hook=name, verdict="allow"):
                r = run_hook(HOOKS / (name + ".py"), bash(command), env=self.env())
                self.assertEqual((r.returncode, r.stderr), (0, ""))
        for name, (command, marker) in refused.items():
            with self.subTest(hook=name, verdict="refuse"):
                r = run_hook(HOOKS / (name + ".py"), bash(command), env=self.env())
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(marker, r.stderr)
                self.assertNotIn("internal error", r.stderr)

    def test_isolation_refusal_passes_through_unchanged(self):
        # The helper-isolation refusal is a verdict with its own one line: the guard must
        # neither swallow it nor add an internal-error line to it.
        root = Path(self.tmp.name) / "linked"
        (root / ".claude").mkdir(parents=True)
        shutil.copytree(HOOKS, root / "real-hooks", ignore=shutil.ignore_patterns("__pycache__"))
        os.symlink(root / "real-hooks", root / ".claude" / "hooks")
        for name in ("block-bulk-git-add", "block-repeated-tool-failure"):
            with self.subTest(hook=name):
                r = run_hook(root / ".claude" / "hooks" / (name + ".py"), bash("echo hi"),
                             env=self.env(), cwd=root)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertTrue(r.stderr.startswith("BLOCKED (hook-helper-isolation): "),
                                r.stderr)
                self.assertEqual(len(r.stderr.splitlines()), 1, r.stderr)

    def _linked(self, label, edits=None):
        """A repository whose .claude/hooks is a symlink to a copy of the hooks, so a hook
        that loads a helper through _load_sibling refuses it (helper isolation). edits maps
        a hook file name to (old, new) text replaced once in its copy."""
        root = Path(self.tmp.name) / label
        (root / ".claude").mkdir(parents=True)
        shutil.copytree(HOOKS, root / "real-hooks", ignore=shutil.ignore_patterns("__pycache__"))
        for file, (old, new) in (edits or {}).items():
            text = (root / "real-hooks" / file).read_text(encoding="utf-8")
            self.assertEqual(text.count(old), 1, (file, old))
            (root / "real-hooks" / file).write_text(text.replace(old, new), encoding="utf-8")
        os.symlink(root / "real-hooks", root / ".claude" / "hooks")
        return root, root / ".claude" / "hooks"

    @staticmethod
    def _isolation_refused(r):
        return (r.returncode == 2 and r.stderr.endswith("\n")
                and len(r.stderr.splitlines()) == 1
                and r.stderr.startswith("BLOCKED (hook-helper-isolation): "))

    def test_verification_pipes_isolation_refusal_on_every_call(self):
        # An earlier change made verification-pipes load its recorder
        # before the decision, so the helper-isolation refusal is reached on every call,
        # an allowed command included (rows F4 and V11). Each call here must end in that
        # refusal's own one line, not in an allow and not in the internal-error form.
        name = "block-verification-pipes"
        refused = "./.claude/skills/corpus-management/tools/run_all_audits.sh | tail -3"
        root, hooks = self._linked("pipes-linked")
        for command in ("echo hi", refused):
            with self.subTest(command=command):
                r = run_hook(hooks / (name + ".py"), bash(command), env=self.env(), cwd=root)
                self.assertTrue(self._isolation_refused(r), (r.returncode, r.stderr))
                self.assertNotIn("internal error", r.stderr)
        # Flip 1: the recorder loaded only at the recording site, as before that change, lets
        # the allowed command through, so the check above fails on it.
        root, hooks = self._linked("pipes-linked-lazy", edits={name + ".py": (
            'record_block = _load_sibling("_hook_state").record_block\n',
            'record_block = lambda *a: _load_sibling("_hook_state").record_block(*a)\n')})
        r = run_hook(hooks / (name + ".py"), bash("echo hi"), env=self.env(), cwd=root)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertFalse(self._isolation_refused(r))
        # Flip 2: a main() that hands the refusal to internal_error refuses in the
        # internal-error form instead, so the check above fails on it too.
        root, hooks = self._linked("pipes-linked-swallow", edits={name + ".py": (
            "            raise\n        return internal_error(exc)\n    try:\n"
            "        record_block(command",
            "            return internal_error(exc)\n        return internal_error(exc)\n"
            "    try:\n        record_block(command")})
        r = run_hook(hooks / (name + ".py"), bash("echo hi"), env=self.env(), cwd=root)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertTrue(r.stderr.startswith(refusal_prefix(name)), r.stderr)
        self.assertFalse(self._isolation_refused(r))

    def test_repeated_partial_helper_refuses_only_the_calls_that_reach_the_gap(self):
        # The earlier text of row R5 said every call refuses with a partial helper; a
        # missing function refuses only the calls that reach it.
        name = "block-repeated-tool-failure"
        state = (HOOKS / "_hook_state.py").read_text(encoding="utf-8")
        recorded = "echo recorded-once"
        with open(self.state, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"cmd": recorded, "hook": "example-guard",
                                 "ts": int(time.time())}) + "\n")
        rows = (
            # (function the helper lacks, command, refused with AttributeError)
            ("find_recent_block", "echo fresh", True),
            ("find_recent_block", "", False),
            ("consecutive_block_count", recorded, True),
            ("consecutive_block_count", "echo fresh", False),
            ("_state_paths", "", True),
            ("subject_from_payload", "", True),
        )
        for i, (missing, command, attribute_error) in enumerate(rows):
            root, hooks = self._arena("partial-" + str(i),
                                      helpers={"_hook_state.py": state + "\ndel " + missing + "\n"})
            with self.subTest(missing=missing, command=command):
                r = run_hook(hooks / (name + ".py"), bash(command), env=self.env(), cwd=root)
                if attribute_error:
                    self.assert_one_line(name, r.returncode, r.stderr, "AttributeError")
                else:
                    self.assertEqual((r.returncode, r.stderr), (0, ""))
        # A helper without record_block still refuses a resubmission, by row R1, not by an
        # internal error: the AttributeError is swallowed (row R6).
        root, hooks = self._arena("partial-record", helpers={
            "_hook_state.py": state + "\ndel record_block\n"})
        r = run_hook(hooks / (name + ".py"), bash(recorded), env=self.env(), cwd=root)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("BLOCKED (repeated-tool-failure): REPEAT-BLOCK", r.stderr)
        self.assertNotIn("internal error", r.stderr)
        r = run_hook(hooks / (name + ".py"), bash("echo fresh"), env=self.env(), cwd=root)
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_bulk_add_environment_variable_is_no_opt_out(self):
        # An inherited GRC_ALLOW_BULK_ADD=1 allowed before the
        # payload was read, so a sweep and a malformed payload both passed. Only the
        # leading assignment in the command text opts out, and the payload is always read.
        name = "block-bulk-git-add"
        env = hook_env(HOOK_STATE_FILE=self.state, **{ESCAPE: "1"})
        r = run_hook(HOOKS / (name + ".py"), bash(G + " add -A"), env=env)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("BLOCKED (bulk-git-add): a git stage/commit with tree-wide or "
                      "unspecified scope", r.stderr)
        for raw in self.MALFORMED:
            with self.subTest(raw=raw):
                r = run_hook(HOOKS / (name + ".py"), raw, env=env)
                self.assert_one_line(name, r.returncode, r.stdout + r.stderr, ": ")
        # Siblings: the leading assignment and named-path staging still allow.
        for command in (ESCAPE + "=1 " + G + " add -A", G + " add a.md"):
            with self.subTest(command=command):
                r = run_hook(HOOKS / (name + ".py"), bash(command), env=env)
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))
        hook = load(".claude/hooks/" + name + ".py", "_bulk_add_no_environment_opt_out")
        with mock.patch.dict(os.environ, {ESCAPE: "1"}):
            rc, stderr = self._main(hook, bash(G + " add -A"))
        self.assertEqual(rc, 2, stderr)
        self.assertIn("That leading assignment is the only opt-out: a GRC_ALLOW_BULK_ADD "
                      "variable the hook inherits from its environment is not read",
                      guide_table())


class ReferenceResidualTests(unittest.TestCase):
    """The reference and the gate 111 tool state the residuals as the code now behaves."""

    def _flat(self, path):
        return " ".join(path.read_text(encoding="utf-8").split())

    def test_guide_matches_the_command_word_reading(self):
        util = load(".claude/hooks/_hookutil.py", "_hookutil_reference")
        text = self._flat(GUIDE)
        self.assertNotIn("as starting with `KILL`", text)
        self.assertIn("reads `timeout -s KILL 5 git add -A` and `sudo -u root git add -A` as "
                      "starting with `git`", text)
        self.assertEqual(util.command_word("timeout -s KILL 5 git add -A"), "git")
        self.assertEqual(util.command_word("sudo -u root git add -A"), "git")
        self.assertIn("`env -- -tools/bash <<'EOF'` feeds its heredoc to `bash`", text)
        self.assertEqual(util.command_word("env -- -tools/bash"), "bash")
        # Its stated residue: env -S is not read as a value-taking option.
        self.assertIn("the command line inside `env -S` are not read as values", text)
        self.assertEqual(util.command_word("env -S 'git add -A'"), "git add -A")

    def test_guide_states_the_script_c_residual(self):
        # The command-word helper
        # still skips the script -c string, but the bulk-add hook's text test
        # reads its words, so that hook refuses it.
        text = self._flat(GUIDE)
        self.assertIn("The command string that `script -c` takes is skipped as that option's "
                      "value, so the command-word helper never reads it. The bulk-add hook's "
                      "text test still reads its words, so `script -q -c 'git add -A' "
                      "/dev/null` is refused.", text)
        self.assertNotIn("/dev/null` is allowed.", text)
        hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_reference")
        self.assertIsNotNone(hook.refusal("script -q -c '" + G + " add -A' /dev/null"))
        util = load(".claude/hooks/_hookutil.py", "_hookutil_script_c")
        self.assertNotEqual(util.command_word("script -q -c 'git add -A' /dev/null"), "git")

    def test_guide_states_fail_closed_and_its_limits(self):
        # The rule and every case outside it.
        text = self._flat(GUIDE)
        text = guide_table()
        for phrase in (
                "Every other ending of its decision, with exit 2 and one line, the same in "
                "every hook:",
                "`BLOCKED (<hook>): internal error in <file>, so the tool call is refused "
                "(fail closed): <error type>: <message>`",
                "Nothing for a call to another tool: these three hooks allow it before "
                "reading a command.",
                "Nesting too deep for its shell reader, as a verdict with its "
                "shell-complexity message, not as an internal error.",
                "An input error in the `$'...'` decoder as a parse failure (row S13)",
                "A state file that exists but cannot be read, and any other error inside the "
                "strict readers once the file is read, in the one line of row F3.",
                "Nothing it allows without a positive report: it exits 0, the only exit that "
                "allows, only at its acceptance point.",
                "ends the supervisor by that signal, neither with exit 0 nor with exit 2.",
                "No handler has to foresee an ending for it to refuse.",
                # A stop told from an ending (row F9).
                "Nothing in these cases: the guard does not intercept them, so it neither "
                "refuses them nor turns them into the exit 2 that blocks.",
                "`SIGKILL`, which no process can block or handle, ends the supervisor by "
                "that signal;",
                "a signal that arrives while Python starts and loads the guard's three "
                "imports, before the mask is set, which acts as it would without the guard:",
                "A missing or null `tool_name` is read as Bash,",
                "`time -x/bash <<'EOF'` feeds its heredoc to `bash`",
                "``GRC_ALLOW_BULK_ADD=1`` is honoured only when the raw command text "
                "begins with exactly ``GRC_ALLOW_BULK_ADD=1 git``",
                "The hook decides what is a sweep by a text test over the raw command text.",
                "a syntax error or a failed interpreter start, which stops Python before the "
                "hook's first line runs",
                "A host timeout shorter than the deadline, or one that expires while the "
                "supervisor is outside the wait row F10 bounds."):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertNotIn("A malformed payload still allows", text)
        self.assertNotIn("A segment that still cannot be split has no words,", text)
        self.assertNotIn("The escape is read only from segments", text)
        self.assertNotIn("then as whitespace-separated words", text)
        self.assertNotIn("a catchable signal", text)
        self.assertNotIn("no signal is pending for the supervisor.", text)
        self.assertNotIn("as no record too, so the repeated-failure hook allows", text)
        hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_deadline")
        self.assertIn("the hook's own deadline of 30 seconds", text)
        self.assertEqual(hook._FC_DEADLINE_SECONDS, 30)

    def test_gate_111_tool_no_longer_says_the_hooks_fail_open(self):
        # The gate tool no longer says the hooks fail open.
        text = self._flat(GATE_111)
        self.assertNotIn("hooks here FAIL OPEN by design", text)
        self.assertIn("The Bash guard hooks fail closed on every error they can catch once "
                      "they run", text)

    def test_stdin_hook_no_longer_claims_the_kill_reading(self):
        text = self._flat(HOOKS / "block-stdin-interpreter.py")
        self.assertNotIn("command_word reads ``timeout -s KILL 5 cmd`` as ``KILL``", text)
        self.assertIn("rows S1 to S17 and the hook-wide rows F1 to F15", text)


def whitespace_tokenise(raw):
    """An earlier bulk-add tokenizer: its last fallback split the text at whitespace."""
    try:
        return shlex.split(raw)
    except ValueError:
        pass
    try:
        return shlex.split(raw, comments=True)
    except ValueError:
        return raw.split()


def _shlex_words(raw):
    """An earlier escape tokenizer: shlex splits the segment whole, or no words."""
    try:
        return shlex.split(raw)
    except ValueError:
        return []


def segment_escape(hook, words=_shlex_words):
    """The earlier escape reader, for a flip: with the hook's heredocs stripped, the
    text is cut at && || ; and newline, and an escape assignment among the leading
    assignments of a segment is taken. words is the tokenizer it used. (One version also cut
    out a body only the newer command-word readings keep; this reader does not.)"""
    def escaped(command):
        text = hook.strip_heredocs(command)
        for raw in re.split(r"&&|\|\||[;\n]", text):
            for tok in words(raw.strip()):
                if tok == ESCAPE + "=1":
                    return True
                if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", tok):
                    break
        return False
    return escaped


class BulkAddQuotedTextTests(unittest.TestCase):
    """The tokenizer's last fallback read quoted
    text as words, so an escape in quoted text was taken as real. A segment that cannot be
    split has no words in the earlier reading, and the escape is read only from segments
    shlex splits whole. Under the owner's ruling the hook refuses by token, and a
    commit message that mentions a sweep flag is among the accepted false refusals (rows B1
    and B5 of the guide table); the refusal says to put such a message in a file and
    pass it with git commit -F <file>. The escape's one leading form (escaped) is
    stated in row B8; an escape after a separator is run here."""

    MESSAGES = (
        G + ' commit -m "stop using commit -a (it sweeps)"',
        G + ' commit -m "docs: drop the -am shortcut; stage named paths"',
        G + ' add a.md && ' + G + ' commit -m "note: avoid -a | use paths"',
        G + ' commit -m "mention --all; nothing else"',
    )
    QUOTED_ESCAPES = (
        'echo "x; ' + ESCAPE + '=1 y"; ' + G + ' add -A',
        'echo "x; ' + ESCAPE + '=1 # y"; ' + G + ' add -A',
        'echo "a && ' + ESCAPE + '=1 b" && ' + G + ' add .',
    )
    # Siblings whose verdict must not move.
    STILL_REFUSED = (
        G + " add -A  # stage it all, it's fine",
        "sudo -u root " + G + " add -A # don't",
        G + ' commit -am "x"',
        'echo "x"; ' + G + ' add -A',
        'echo "x"; ' + ESCAPE + "=1 " + G + " add -A",     # after a separator
        G + " add a.md # it's fine",                        # the character rule
    )
    STILL_ALLOWED = (
        ESCAPE + "=1 " + G + " add -A",
        G + ' commit -m "fix (scope)"',
        G + " commit -m x a.md # it's fine",
        G + ' commit -m "a message that mentions ' + ESCAPE + '=1 in passing"',
    )

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_quoted")

    def test_commit_messages_that_mention_a_flag_are_refused_with_the_file_advice(self):
        for command in self.MESSAGES:
            with self.subTest(command=command):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("tree-wide or unspecified scope", r.stderr)
                self.assertIn("Put a commit message that holds one in a file, written by "
                              "a command of its own, and pass it with git commit -F <file>",
                              r.stderr)

    def test_escape_in_quoted_text_does_not_allow_a_sweep(self):
        for command in self.QUOTED_ESCAPES:
            with self.subTest(command=command):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("tree-wide or unspecified scope", r.stderr)

    def test_siblings_do_not_move(self):
        for command in self.STILL_REFUSED:
            with self.subTest(command=command, verdict="refuse"):
                self.assertIsNotNone(self.hook.refusal(command))
        for command in self.STILL_ALLOWED:
            with self.subTest(command=command, verdict="allow"):
                self.assertIsNone(self.hook.refusal(command))

    def test_flip_whitespace_tokeniser_takes_the_escape(self):
        # The hook reads the escape from the raw text alone (escaped); the flip puts the
        # segment reader back with the earliest tokenizer.
        with mock.patch.object(self.hook, "escaped", segment_escape(self.hook, whitespace_tokenise)):
            for command in self.QUOTED_ESCAPES[:2]:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))


class TimeKeywordTests(unittest.TestCase):
    """A bare first word `time` is bash's time keyword. bash takes
    one -p and then one -- after it and runs the next word as the program even when it
    starts with - (bash -c 'time -zzq' says `-zzq: command not found`)."""

    # (line, command_word)
    ROWS = (
        ("time -x/bash", "bash"),
        ("time -p -- -x/sh", "sh"),
        ("time -- -zzq", "-zzq"),
        ("time -p -p", "-p"),
        ("time -f %e git", "-f"),
        ("time git add -A", "git"),
        ("time -p git", "git"),
        ("time sudo -u root bash", "bash"),
        ("A=1 time -f x git", "git"),          # after an assignment: GNU time
        ("/usr/bin/time -f x git", "git"),
        ("env time -o f git", "git"),
    )

    def setUp(self):
        self.util = load(".claude/hooks/_hookutil.py", "_hookutil_time")

    def test_rows(self):
        for line, word in self.ROWS:
            with self.subTest(line=line):
                self.assertEqual(self.util.command_word(line), word)

    def test_gnu_time_and_earlier_readings_are_kept(self):
        self.assertIn("git", self.util.command_words("time -f %e git add -A"))
        self.assertIn("git", self.util.command_words("time -o out git add -A"))

    def test_bash_shows_the_keyword_reading(self):
        bash_path = shutil.which("bash")
        if not bash_path:
            self.skipTest("no bash")
        r = subprocess.run([bash_path, "-c", "time -zzq-not-a-program"], capture_output=True,
                           text=True, timeout=60)
        self.assertIn("-zzq-not-a-program: command not found", r.stderr)

    def test_heredoc_fed_to_a_dash_led_program_after_time_is_kept(self):
        for line in ("time -x/bash <<'EOF'", "time -p -- -x/bash <<'EOF'", "time -p bash <<'EOF'"):
            with self.subTest(line=line):
                self.assertIn("PAYLOAD", self.util.strip_heredocs(line + "\nPAYLOAD\nEOF"))
        for line in ("time cat <<'EOF'", "time -p cat <<'EOF'", "time -f x cat <<'EOF'"):
            with self.subTest(line=line):
                self.assertNotIn("PAYLOAD", self.util.strip_heredocs(line + "\nPAYLOAD\nEOF"))

    def test_bulk_add_hook(self):
        for command, rc in (("time -x/" + G + " add -A", 2),
                            ("time -p -- -x/" + G + " add -A", 2),
                            ("time -x/bash <<'EOF'\n" + G + " add -A\nEOF", 2),
                            ("time -f %e " + G + " add -A", 2),
                            ("time " + G + " add a.md", 0),
                            # -p beside add reads as an interactive token, an accepted
                            # false refusal.
                            ("time -p " + G + " add a.md", 2),
                            # -x/bash holds an a, so the text test
                            # refuses it, an accepted false refusal.
                            ("time -x/bash <<'EOF'\n" + G + " add a.md\nEOF", 2),
                            ("time -x/sh <<EOF\n" + G + " add a.md\nEOF", 0),
                            # A quote beside git add refuses (the character rule).
                            ("time -x/sh <<'EOF'\n" + G + " add a.md\nEOF", 2)):
            with self.subTest(command=command):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(command))
                self.assertEqual(r.returncode, rc, r.stdout + r.stderr)

    def test_flip_without_the_keyword_reading_the_program_is_missed(self):
        tokens = self.util._line_tokens("time -x/bash")
        self.assertEqual(self.util.command_index(tokens, True, False), len(tokens))
        self.assertEqual(self.util.command_index(tokens, False), len(tokens))


class EscapeInNewProgramBodyTests(unittest.TestCase):
    """An escape line inside a heredoc body only the newer
    command-word readings keep allowed a sweep outside that body, which the earlier reading
    refused. Such an escape covered its own body only. Now the escape is read from the
    raw text alone, as its one leading form (escaped), stated in row B8 of the guide table;
    an escape in a heredoc body and one before a heredoc fed to another program are run."""

    E = ESCAPE + "=1"
    REFUSED = (
        "sudo -u root bash <<'EOF'\n" + E + " true\nEOF\n" + G + " add -A",
        "env -- -x/bash <<'EOF'\n" + E + " true\nEOF\n" + G + " add -A",
        "time -x/bash <<'EOF'\n" + E + " true\nEOF\n" + G + " add -A",
        "sudo -u root bash <<'EOF'\n" + G + " add -A\nEOF",
        # Allowed by the earlier reader, now refused.
        "sudo -u root bash <<'EOF'\n" + E + " " + G + " add -A\nEOF",
        E + " sudo -u root bash <<'EOF'\n" + G + " add -A\nEOF",
        "bash <<'EOF'\n" + E + " true\nEOF\n" + G + " add -A",
    )
    # Sibling whose verdict must not move: named paths.
    ALLOWED = (
        "sudo bash <<EOF\n" + G + " add a.md\nEOF\n" + G + " add b.md",   # no quote
    )

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_body_escape")
        self.util = load(".claude/hooks/_hookutil.py", "_hookutil_body_escape")

    def test_escape_in_a_new_body_does_not_reach_outside(self):
        for command in self.REFUSED:
            with self.subTest(command=command):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("tree-wide or unspecified scope", r.stderr)

    def test_siblings_are_allowed(self):
        for command in self.ALLOWED:
            with self.subTest(command=command):
                self.assertIsNone(self.hook.refusal(command))

    def test_added_program_bodies(self):
        self.assertEqual(self.util.added_program_bodies(
            "sudo -u root bash <<'EOF'\nA\nB\nEOF\ncat > f <<'X'\nC\nX"), ["A\nB"])
        self.assertEqual(self.util.added_program_bodies("bash <<'EOF'\nA\nEOF"), [])
        self.assertEqual(self.util.added_program_bodies("time -x/sh <<'EOF'\nA\nEOF"), ["A"])
        self.assertIn("A", self.util.strip_heredocs("sudo -u root bash <<'EOF'\nA\nEOF"))
        # An UnreadableCommand is caught: an unreadable command is strip_heredocs' to report.
        self.assertEqual(self.util.added_program_bodies(
            "sudo -u root bash <<'EOF'\nA\nEOF\ncat <<'NOEND'\nB"), ["A"])
        with self.assertRaises(self.util.UnreadableCommand):
            self.util.strip_heredocs("cat <<'NOEND'\nB")

    def test_flip_escape_read_from_segments_allows_each_escape_row(self):
        # The earlier segment reader takes each escape line, in a body
        # or before another program, so each row with an escape is allowed again.
        rows = [command for command in self.REFUSED if self.E in command]
        self.assertEqual(len(rows), 6)
        with mock.patch.object(self.hook, "escaped", segment_escape(self.hook)):
            for command in rows:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))


class ToolNameTests(unittest.TestCase):
    """A payload with no tool name allowed a Bash sweep. A
    missing or null tool name is read as Bash; what each tool name does is stated in rows
    F5 and F14 of the guide table."""

    def test_missing_or_null_tool_name_is_read_as_bash(self):
        for payload in ({"tool_input": {"command": G + " add -A"}},
                        {"tool_name": None, "tool_input": {"command": G + " add -A"}}):
            with self.subTest(payload=payload):
                r = run_hook(HOOKS / "block-bulk-git-add.py", payload)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("tree-wide or unspecified scope", r.stderr)
        r = run_hook(HOOKS / "block-stdin-interpreter.py",
                     {"tool_input": {"command": "python3 -I - <<'EOF'\nEOF"}})
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("\nWHY: ", r.stderr)
        with tempfile.TemporaryDirectory(prefix="tool-name-") as tmp:
            outside = Path(tmp) / "not-a-repo"
            outside.mkdir()
            env = hook_env(GIT_CEILING_DIRECTORIES=tmp)
            r = run_hook(HOOKS / "block-unbumped-version-commit.py",
                         {"tool_input": {"command": G + " commit -m x"}, "cwd": str(outside)},
                         env=env)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn(refusal_prefix("block-unbumped-version-commit"), r.stderr)

    def test_tool_name_of_another_type_refuses_in_one_line(self):
        for name in CHECK_TOOL_NAME:
            for value in (5, ["Bash"], {"x": 1}, True):
                with self.subTest(hook=name, value=value):
                    r = run_hook(HOOKS / (name + ".py"),
                                 {"tool_name": value, "tool_input": {"command": "echo hi"}})
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertEqual(r.stderr, refusal_prefix(name)
                                     + "TypeError: tool_name is not a string\n")

    def test_another_tool_still_allows(self):
        for name in CHECK_TOOL_NAME:
            for tool in ("Read", "bash", "Edit"):
                with self.subTest(hook=name, tool=tool):
                    r = run_hook(HOOKS / (name + ".py"),
                                 {"tool_name": tool, "tool_input": {"command": G + " add -A"}})
                    self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))


class RepeatedStateReadErrorTests(unittest.TestCase):
    """A state file that exists but cannot be read was read as
    holding no record, so the repeated-failure hook allowed; what it does now is stated in
    row R3 of the guide table."""

    NAME = "block-repeated-tool-failure"

    def run_with_state(self, state):
        return run_hook(HOOKS / (self.NAME + ".py"), bash("echo fresh-command"),
                        env=hook_env(HOOK_STATE_FILE=str(state)))

    def test_unreadable_state_refuses(self):
        with tempfile.TemporaryDirectory(prefix="state-") as tmp:
            directory = Path(tmp) / "a-directory"
            directory.mkdir()
            r = self.run_with_state(directory)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertTrue(r.stderr.startswith(refusal_prefix(self.NAME) + "IsADirectoryError"),
                            r.stderr)
            self.assertEqual(len(r.stderr.splitlines()), 1, r.stderr)
            if hasattr(os, "geteuid") and os.geteuid() != 0:
                locked = Path(tmp) / "locked.jsonl"
                locked.write_text("", encoding="utf-8")
                locked.chmod(0)
                try:
                    r = self.run_with_state(locked)
                finally:
                    locked.chmod(0o644)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertTrue(r.stderr.startswith(refusal_prefix(self.NAME)
                                                    + "PermissionError"), r.stderr)

    def test_missing_or_corrupt_state_still_allows(self):
        with tempfile.TemporaryDirectory(prefix="state-") as tmp:
            corrupt = Path(tmp) / "corrupt.jsonl"
            corrupt.write_text("this is not json\n{also not\n", encoding="utf-8")
            for state in (Path(tmp) / "missing.jsonl", Path(tmp) / "no-dir" / "x.jsonl", corrupt):
                with self.subTest(state=state.name):
                    r = self.run_with_state(state)
                    self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))


class OneLineAfterEarlierOutputTests(unittest.TestCase):
    """An error after a hook had printed a note left the note and
    the refusal line, two lines. When the version-bump hook prints its date note, and what
    the supervisor writes for an internal error, are stated in rows U9 and F3 of the guide
    table."""

    NAME = "block-unbumped-version-commit"

    def _main(self, auto_bump):
        hook = load(".claude/hooks/" + self.NAME + ".py", "_unbumped_note_then_error")
        with tempfile.TemporaryDirectory(prefix="note-then-error-") as tmp:
            root = Path(tmp)
            (root / "doc.md").write_text("**Version:** 1.0.0\n\nbody\n", encoding="utf-8")

            def git(_root, *args):
                return "doc.md\n" if "--name-only" in args else ""
            stderr = io.StringIO()
            with mock.patch.object(hook, "commit_target", return_value=""), \
                    mock.patch.object(hook, "project_root", return_value=root), \
                    mock.patch.object(hook, "git", git), \
                    mock.patch.object(hook, "stale_date_after_bump", return_value=["doc.md"]), \
                    mock.patch.object(hook, "offenders", return_value=["doc.md"]), \
                    mock.patch.object(hook, "try_auto_bump", auto_bump), \
                    mock.patch.object(sys, "stdin", io.StringIO(json.dumps(bash(G + " commit -m x")))), \
                    contextlib.redirect_stderr(stderr):
                try:
                    rc = hook.main()
                except BaseException as exc:
                    self.fail("main() did not reach a verdict: it raised " + repr(exc))
        return rc, stderr.getvalue()

    def test_late_error_after_a_pending_date_note_is_one_line(self):
        def interrupted(*_args):
            raise KeyboardInterrupt
        rc, stderr = self._main(interrupted)
        self.assertEqual(rc, 2, stderr)
        self.assertEqual(stderr, refusal_prefix(self.NAME) + "KeyboardInterrupt\n")

    def test_date_note_still_printed_with_a_verdict(self):
        rc, stderr = self._main(lambda *_args: False)
        self.assertEqual(rc, 2, stderr)
        self.assertTrue(stderr.startswith("NOTE (version-bump guard): a staged Version"), stderr)
        self.assertIn("\nBLOCKED (unbumped-version-commit): a commit containing", stderr)
        rc, stderr = self._main(lambda *_args: True)
        self.assertEqual(rc, 0, stderr)
        self.assertTrue(stderr.startswith("NOTE (version-bump guard): a staged Version"), stderr)
        self.assertIn("auto-bumped **Version:** (patch)", stderr)

    def test_supervisor_prints_only_the_error_line(self):
        with tempfile.TemporaryDirectory(prefix="note-then-error-arena-") as tmp:
            root = Path(tmp)
            hooks = root / ".claude" / "hooks"
            shutil.copytree(HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
            path = hooks / "block-bulk-git-add.py"
            text = path.read_text(encoding="utf-8")
            old = "        command = payload_command(sys.stdin)\n"
            self.assertEqual(text.count(old), 1)
            path.write_text(text.replace(old, (
                "        print('NOTE (fixture): printed before the error', file=sys.stderr)\n"
                "        sys.stderr.flush()\n" + old
                + "        raise RuntimeError('late (fixture)')\n")), encoding="utf-8")
            r = run_hook(path, bash("echo hi"), cwd=root)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertEqual(r.stderr, refusal_prefix("block-bulk-git-add")
                         + "RuntimeError: late (fixture)\n")
        self.assertEqual(r.stdout, "")


class PositiveAllowTests(unittest.TestCase):
    """Allow is a positive report. What lets a command through is stated
    in row F1 of the guide table; what every other ending and a signal for the supervisor
    do is stated in rows F3, F6, F7 and F8 of the guide table. The endings here are ones
    the earlier handlers did not cover: a crash, an abort, an exit status, a signal outside
    its list, SIGKILL of the decision itself."""

    MARK = "# END FAIL-CLOSED GUARD\n"
    # (code run in the decision process right after the guard, text the line must hold)
    ENDINGS = (
        ("import os\nos.abort()\n", "the decision process ended by signal SIGABRT"),
        ("import os, signal\nos.kill(os.getpid(), signal.SIGSEGV)\n",
         "the decision process ended by signal SIGSEGV"),
        ("import os\nos._exit(0)\n", "NoVerdict: the decision process exited with status 0"),
        ("import os\nos._exit(1)\n", "NoVerdict: the decision process exited with status 1"),
        ("import os\nos.write(_FC_VERDICT[0], b'ALLOW')\nos._exit(0)\n",
         "exited with status 0 without a verdict"),
        ("import os\nos.write(_FC_VERDICT[0], b'ALLOW ' + b'0' * 32 + b'\\n')\nos._exit(0)\n",
         "exited with status 0 without a verdict"),
        ("import os\nos.write(_FC_VERDICT[0], ('ALLOW ' + _FC_VERDICT[1] + '\\n').encode())\n"
         "os._exit(1)\n", "exited with status 1 without a verdict"),
    )

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="positive-allow-")
        self.addCleanup(self.tmp.cleanup)

    def _arena(self, label, injected):
        root = Path(self.tmp.name) / label
        hooks = root / ".claude" / "hooks"
        shutil.copytree(HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
        for name in NAMES:
            path = hooks / (name + ".py")
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count(self.MARK), 1, name)
            path.write_text(text.replace(self.MARK, self.MARK + injected), encoding="utf-8")
        return root, hooks

    def test_every_other_ending_of_the_decision_refuses_in_one_line(self):
        for i, (injected, shown) in enumerate(self.ENDINGS):
            root, hooks = self._arena("ending-" + str(i), injected)
            for name in NAMES:
                with self.subTest(hook=name, ending=shown):
                    r = run_hook(hooks / (name + ".py"), bash("echo hi"), cwd=root)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertEqual(r.stdout, "")
                    self.assertTrue(r.stderr.startswith(refusal_prefix(name)), r.stderr)
                    self.assertEqual(len(r.stderr.splitlines()), 1, r.stderr)
                    self.assertIn(shown, r.stderr)

    def test_the_exact_allow_record_is_the_only_allow(self):
        # Sibling: the record alone, with exit 0, is what allows, even with no main().
        root, hooks = self._arena("record", (
            "import os\nos.write(_FC_VERDICT[0], ('ALLOW ' + _FC_VERDICT[1] + '\\n').encode())\n"
            "os._exit(0)\n"))
        for name in NAMES:
            with self.subTest(hook=name):
                r = run_hook(hooks / (name + ".py"), bash(G + " add -A"), cwd=root)
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def _start(self, name):
        proc = subprocess.Popen([sys.executable, "-I", str(HOOKS / (name + ".py"))],
                                cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, env=hook_env())
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        return proc

    @staticmethod
    def _status(pid, field):
        try:
            text = Path("/proc/" + str(pid) + "/status").read_text()
        except OSError:
            return 0
        match = re.search(r"^" + field + r":\s*([0-9a-f]+)$", text, re.M)
        return int(match.group(1), 16) if match else 0

    # The one outer bound on each wait for the supervisor's mask (_wait_for_mask). The wait
    # has no per-step limit; this bound only turns a supervisor that neither blocks its
    # signals nor exits into a failed subtest instead of a hung shard. The old 20 s poll
    # failed on gate 36 shard 4 (8 shards in parallel); its log does not show whether it
    # ran out or stopped on the stray mask described below. The slowest wait seen while
    # this bound was set was 0.13 s (0.131 s, in the second loaded run; 3 gate 36 shards
    # in parallel beside the test, the most the run's process cap allowed), and the hook's
    # own decision deadline is 30 s; 300 s is far above both, and a stuck start still ends.
    # The hook's 30 s runs from its communicate call, not from the mask, and is separate
    # from this bound; see the comment beside the wait in _wait_for_mask.
    MASK_WAIT_SECONDS = 300

    def _wait_for_mask(self, proc):
        """Wait until the supervisor shows the hook's signal mask (blocking its signals is
        its first act) or has exited, whichever comes first. An exit first fails with its
        exit status and output; the whole wait is bounded once, by MASK_WAIT_SECONDS, and a
        mask first seen at that bound or after it fails as no mask.

        SigBlk must equal the hook's mask exactly: every valid signal (SIGKILL and SIGSTOP
        never show). The full mask, every signal blocked with 32 and 33 included, has also
        been observed in SigBlk; its cause is unconfirmed. valid_signals() leaves 32 and 33
        out, so that mask does not match.

        The exact-mask match is a readiness signal, not proof that the hook blocked its
        signals: a supervisor that does not block can still show that mask for a moment.
        The refusal assertions after the signal is sent are what catch a hook that does
        not block."""
        expected = 0
        for signum in signal.valid_signals():
            if signum not in (signal.SIGKILL, signal.SIGSTOP):
                expected |= 1 << (signum - 1)
        # This wait is bounded by MASK_WAIT_SECONDS: a matching mask must be seen with budget
        # still remaining in that interval. The hook's own decision deadline is the
        # communicate call with timeout=_FC_DEADLINE_SECONDS in block-bulk-git-add.py; a test
        # delayed past that deadline before it writes its payload is refused (accepted residual).
        deadline = time.monotonic() + self.MASK_WAIT_SECONDS
        while True:
            mask = self._status(proc.pid, "SigBlk")
            remaining = deadline - time.monotonic()
            if mask == expected and remaining > 0:
                return
            if remaining <= 0:
                self.fail("no signal mask within " + str(self.MASK_WAIT_SECONDS) + " s")
            if proc.poll() is not None:
                try:
                    out, err = proc.communicate(
                        timeout=max(deadline - time.monotonic(), 0))
                except subprocess.TimeoutExpired:
                    out, err = (b"", b"(its output was not collected within the"
                                b" remaining budget)")
                self.fail("the supervisor exited with status " + str(proc.returncode)
                          + " before its signal mask: "
                          + (out + err).decode("utf-8", "replace"))
            time.sleep(min(0.01, remaining))

    def _finish(self, proc, command):
        out, err = proc.communicate(json.dumps(bash(command)).encode("utf-8"), timeout=60)
        return proc.returncode, (out + err).decode("utf-8", "replace")

    SIGNALS = tuple(getattr(signal, name) for name in (
        "SIGTERM", "SIGINT", "SIGHUP", "SIGQUIT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGABRT",
        "SIGTRAP", "SIGBUS", "SIGSYS", "SIGIO", "SIGPWR", "SIGXCPU", "SIGVTALRM", "SIGPROF",
        "SIGSTKFLT", "SIGRTMIN", "SIGRTMAX", "SIGTSTP") if hasattr(signal, name))

    @unittest.skipUnless(Path("/proc/self/status").exists(), "needs /proc to see the mask")
    def test_any_signal_for_the_supervisor_refuses(self):
        # SIGABRT, SIGIO, SIGPWR, SIGTRAP, SIGBUS,
        # SIGRTMIN, SIGSYS and SIGSTKFLT ended the earlier hooks with no exit 2. The signal
        # arrives before the payload, and the payload is one the hook otherwise allows.
        cases = [("block-bulk-git-add", s) for s in self.SIGNALS]
        cases += [(name, s) for name in NAMES if name != "block-bulk-git-add"
                  for s in (signal.SIGTERM, signal.SIGABRT, signal.SIGRTMIN)]
        for name, signum in cases:
            with self.subTest(hook=name, signal=signal.Signals(signum).name):
                proc = self._start(name)
                self._wait_for_mask(proc)
                os.kill(proc.pid, signum)
                rc, text = self._finish(proc, "echo fresh-signal-command")
                self.assertEqual(rc, 2, text)
                self.assertEqual(text, refusal_prefix(name) + "InterruptedError: signal "
                                 + signal.Signals(signum).name + " before the verdict\n")

    def test_a_mask_seen_after_the_deadline_fails(self):
        # Boundary table: a matching mask first seen 1 s before the deadline returns; one
        # first seen exactly at the deadline, or 1 s after it, fails as no mask. Two
        # flips of the remaining-budget check in _wait_for_mask each fail a named case:
        # "remaining > 0" becoming "remaining >= 0" returns at the deadline, so the
        # "at the deadline" case fails; removing "and remaining > 0" returns late, so
        # the "after the deadline" case fails (and the "at the deadline" case with it).
        expected = 0
        for signum in signal.valid_signals():
            if signum not in (signal.SIGKILL, signal.SIGSTOP):
                expected |= 1 << (signum - 1)
        no_mask = "no signal mask within " + str(self.MASK_WAIT_SECONDS) + " s"
        proc = mock.Mock(pid=0)
        proc.poll.return_value = None
        for case, offset, failure in (("before the deadline", -1, None),
                                      ("at the deadline", 0, no_mask),
                                      ("after the deadline", 1, no_mask)):
            with self.subTest(case=case):
                later = self.MASK_WAIT_SECONDS + offset
                clock = [1000.0, 1000.0 + later]
                with mock.patch.object(self, "_status", return_value=expected), \
                        mock.patch.object(time, "monotonic", side_effect=clock):
                    if failure is None:
                        self.assertIsNone(self._wait_for_mask(proc))
                    else:
                        with self.assertRaises(self.failureException) as caught:
                            self._wait_for_mask(proc)
                        self.assertEqual(str(caught.exception), failure)
                proc.poll.assert_not_called()

    def test_a_mask_first_matching_at_the_deadline_fails(self):
        # The first read misses and the second matches, and the second read is exactly at
        # the deadline, where the remaining budget is 0, so the wait fails as no mask. The
        # remaining budget must be read again on every pass: a wait that computes it once
        # before the loop returns here.
        expected = 0
        for signum in signal.valid_signals():
            if signum not in (signal.SIGKILL, signal.SIGSTOP):
                expected |= 1 << (signum - 1)
        no_mask = "no signal mask within " + str(self.MASK_WAIT_SECONDS) + " s"
        proc = mock.Mock(pid=0)
        proc.poll.return_value = None
        clock = [1000.0, 1000.5, 1000.0 + self.MASK_WAIT_SECONDS]
        with mock.patch.object(self, "_status", side_effect=[0, expected]), \
                mock.patch.object(time, "monotonic", side_effect=clock):
            with self.assertRaises(self.failureException) as caught:
                self._wait_for_mask(proc)
        self.assertEqual(str(caught.exception), no_mask)
        proc.poll.assert_called_once_with()

    @unittest.skipUnless(Path("/proc/self/status").exists(), "needs /proc to see the mask")
    def test_signals_that_change_nothing_still_allow(self):
        for signum in (signal.SIGWINCH, signal.SIGCHLD, signal.SIGURG, signal.SIGPIPE):
            with self.subTest(signal=signal.Signals(signum).name):
                proc = self._start("block-bulk-git-add")
                self._wait_for_mask(proc)
                os.kill(proc.pid, signum)
                self.assertEqual(self._finish(proc, G + " add a.md"), (0, ""))

    @unittest.skipUnless(Path("/proc/self/status").exists(), "needs /proc to find the child")
    def test_sigkill_of_the_decision_refuses(self):
        for name in NAMES:
            with self.subTest(hook=name):
                proc = self._start(name)
                children = Path("/proc/" + str(proc.pid) + "/task/" + str(proc.pid)
                                + "/children")
                deadline = time.monotonic() + 20
                child = ""
                while not child and time.monotonic() < deadline:
                    try:
                        child = children.read_text().strip()
                    except OSError:
                        break
                    time.sleep(0.01)
                self.assertTrue(child, "no decision process")
                os.kill(int(child.split()[0]), signal.SIGKILL)
                rc, text = self._finish(proc, "echo hi")
                self.assertEqual(rc, 2, text)
                self.assertEqual(text, refusal_prefix(name) + "NoVerdict: the decision "
                                 "process ended by signal SIGKILL without a verdict\n")

    def test_guard_is_inert_when_loaded_as_a_module(self):
        for name in NAMES:
            hook = load(".claude/hooks/" + name + ".py", "_positive_allow_" + name.replace("-", "_"))
            self.assertFalse(hook._FC_SUPERVISOR)
            self.assertEqual(hook._FC_VERDICT, [])
            self.assertNotIn("_fc_on_signal", vars(hook))


class DocstringResidualTests(unittest.TestCase):
    """Two docstrings that no longer
    matched the code."""

    def _flat(self, name):
        return " ".join((HOOKS / name).read_text(encoding="utf-8").split())

    def test_version_bump_docstring_states_the_read_error_refusal(self):
        text = guide_table()
        self.assertNotIn("per-file read error skips only that file", text)
        self.assertIn("An error reading a staged `.md` candidate's working file, in the one "
                      "line of row F3.", text)
        self.assertIn("A staged deletion has no working file and no Version to bump, so it "
                      "is skipped.", text)

    def test_stdin_docstring_names_the_decoder_input_errors(self):
        text = guide_table()
        self.assertNotIn("or any error while decoding;", text)
        self.assertIn("or a ValueError or OverflowError while decoding;", text)


class QuotedSweepFlagTests(unittest.TestCase):
    """An earlier reader read a segment it could not split as no words, so
    a sweep flag before quoted text holding a separator was lost (`git commit -a -m "fix
    (scope)"`, refused before). A quote-aware reader refused it later; a token rule
    (owner ruling) refused it by token, and then the text test (sweep_text);
    the quote-aware reader and its own tests are gone. When a commit message is refused
    or allowed is stated in rows B1, B4 and B5 of the guide table (TokenSweepTests)."""

    REFUSED = (
        G + ' commit -a -m "fix (scope)"',
        G + ' commit -m "fix (scope)" -a',
        G + ' commit -am "x; y"',
        G + ' commit --all -m "a | b"',
        G + ' commit -a -m "fix $(date) (scope)"',
        "sudo -u root " + G + ' commit -a -m "x && y"',
        "sh -c '" + G + ' commit -a -m "fix (scope)"' + "'",
        # A quote after the escape's lead means the escape is ignored.
        ESCAPE + "=1 " + G + ' commit -a -m "fix (scope)"',
    )
    # Siblings: a genuine sweep elsewhere is still refused, and a quoted message that holds
    # no sweep token is allowed.
    STILL_REFUSED = (
        G + " add -A",
        'echo "$(' + G + ' add -A)"',
        G + ' add -A  # stage it all, it\'s fine',
        'echo "x; ' + G + " add -A # it's" + '"',
        # A quoted message beside git add (the character rule).
        G + ' add a.md && ' + G + ' commit -m "name paths (it is safer); done"',
    )
    ALLOWED = (
        G + ' commit -m "fix (scope)"',
        G + ' commit -m "name paths (it is safer); done" a.md',
    )

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_quoted_flag")

    def test_sweep_flag_before_quoted_separator_is_refused(self):
        for command in self.REFUSED:
            with self.subTest(command=command):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("tree-wide or unspecified scope", r.stderr)

    def test_siblings_do_not_move(self):
        for command in self.STILL_REFUSED:
            with self.subTest(command=command, verdict="refuse"):
                self.assertIsNotNone(self.hook.refusal(command))
        for command in self.ALLOWED:
            with self.subTest(command=command, verdict="allow"):
                r = run_hook(HOOKS / "block-bulk-git-add.py", bash(command))
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_flip_without_the_text_test_the_flag_is_missed(self):
        with mock.patch.object(self.hook, "sweep_text", lambda command: None):
            for command in self.REFUSED[:5]:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))


class TokenSweepTests(unittest.TestCase):
    """Under the owner's ruling the bulk-add hook refuses by token; a later change makes it a
    text test (sweep_text). The tests run a sweep token quoted or not, inside $( ) or
    inside a subshell within $( ) or not. An earlier quote-aware reader closed a substitution
    at the first parenthesis inside it; it is gone. Named-path
    staging is run too, and the refusal's git commit -F <file> advice. The token rule is
    stated in rows B1 and B2 of the guide table; the false refusals (the two review
    examples first in ACCEPTED, and the wrapper options, directories and later commands),
    accepted under the owner's ruling, in row B5; and the missed sweeps in row B6."""

    HOOK = HOOKS / "block-bulk-git-add.py"
    FORMS = (G + " add -A", G + " add --all", G + " add -u", G + " add --update",
             G + " add .", G + " add :/", G + " commit -a", G + " commit --all",
             G + " commit -am x")
    # Each wrapping holds the form where FORM stands.
    WRAPS = (("unquoted", "FORM"), ("double-quoted", 'echo "FORM"'),
             ("single-quoted", "echo 'FORM'"), ("inside $( )", "echo $(FORM)"),
             ("inside quoted $( )", 'echo "$(FORM)"'),
             ("inside $( (:) ; ... )", 'echo "$( (:) ; FORM )"'))
    # An earlier review example, as its reviewer wrote it.
    PAREN_IN_SUBSTITUTION = G + ' commit -m "fix $( (:) ; ' + G + " commit -a -m ' ; echo ' )\""
    NAMED = (G + " add a.md b.md", G + " add -- a.md", G + " add docs/a.md b.md",
             "sudo " + G + " add -- a.md b.md", G + " commit -m msg a.md",
             G + ' commit -m "fix (scope)" a.md',
             G + " add a.md && " + G + " commit -m fix",
             G + " commit -F msg.txt",
             ESCAPE + "=1 " + G + " commit -a -F msg.txt")
    # Accepted under the owner's ruling: two earlier review examples, a message that mentions a flag,
    # and the wrapper option, directory and later command.
    ACCEPTED = (G + ' commit -m "-a" -m "fix (scope)"',
                ESCAPE + "=1 " + G + ' commit -am "x; y"',
                G + ' commit -m "stop using commit -a (it sweeps)"',
                "sudo -u root " + G + " add -- a.md b.md", G + " add -A -- docs/",
                G + " add a.md && " + G + " commit -m x && " + G + " push -u origin topic",
                G + " commit -m x && ls -la",
                # The character rule: staging beside a quoted message.
                G + ' add a.md && ' + G + ' commit -m "fix (scope)"',
                G + ' add a.md && ' + G + ' commit -m "fix $(date) (scope)"')
    # A tree root beside a named path is a sweep token too; an earlier reader allowed both.
    ROOT_BESIDE_A_PATH = (G + " add a.md .", G + " add -- . a.md")
    FILE_ADVICE = ("Put a commit message that holds one in a file, written by a command of "
                   "its own, and pass it with git commit -F <file>")

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_token_sweep")

    def _refused(self, command):
        r = run_hook(self.HOOK, bash(command))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "")
        self.assertIn("BLOCKED (bulk-git-add): a git stage/commit with tree-wide or "
                      "unspecified scope", r.stderr)
        return r.stderr

    def test_each_sweep_form_is_refused_in_every_wrapping(self):
        self.assertEqual(len(self.FORMS) * len(self.WRAPS), 54)
        for form in self.FORMS:
            for name, wrap in self.WRAPS:
                command = wrap.replace("FORM", form)
                with self.subTest(form=form, wrapping=name):
                    self._refused(command)

    def test_a_parenthesis_inside_a_substitution_is_refused(self):
        self._refused(self.PAREN_IN_SUBSTITUTION)
        self.assertIsNotNone(self.hook.refusal(self.PAREN_IN_SUBSTITUTION))

    def test_named_path_staging_still_passes(self):
        for command in self.NAMED:
            with self.subTest(command=command):
                r = run_hook(self.HOOK, bash(command))
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_the_refusal_names_the_file_form_once(self):
        for command in (G + " add -A", "echo '" + G + " commit -a'") + self.ACCEPTED:
            with self.subTest(command=command):
                stderr = self._refused(command)
                self.assertIn(self.FILE_ADVICE, stderr)
                for marker in ("BLOCKED (", "\nWHY: ", "\nCONSIDER INSTEAD: ", "-F <file>"):
                    self.assertEqual(stderr.count(marker), 1, (marker, stderr))

    def test_accepted_false_refusals(self):
        for command in self.ACCEPTED:
            with self.subTest(command=command):
                self.assertIn(self.FILE_ADVICE, self._refused(command))

    def test_tree_root_beside_a_named_path_is_refused(self):
        for command in self.ROOT_BESIDE_A_PATH:
            with self.subTest(command=command):
                self.assertIn("names the tree, its parent or a directory",
                              self._refused(command))

    def test_the_quote_aware_reader_is_gone(self):
        for name in ("shell_pieces", "quoted_segments"):
            with self.subTest(name=name):
                self.assertFalse(hasattr(self.hook, name))
        source = (HOOKS / "block-bulk-git-add.py").read_text(encoding="utf-8")
        self.assertNotIn("quoted_segments", source)
        self.assertNotIn("shell_pieces", source)

    def test_text_pieces(self):
        pieces = self.hook.text_pieces
        self.assertEqual(pieces('echo "$( (:) ; git add -u )"'),
                         ["echo", ":", "git", "add", "-u"] * 2)
        # As written, quotes cut; with quotes and backslashes dropped, the word shows.
        self.assertEqual(pieces("g'i't commit -a && x"),
                         ["g", "i", "t", "commit", "-a", "x", "git", "commit", "-a", "x"])
        # Every backslash is dropped before either cut.
        self.assertEqual(pieces("git add \\\n-A"),
                         ["git", "add", "-A", "git", "add", "-A"])
        self.assertEqual(pieces("{git,add} -A"), ["{git,add}", "-A", "git", "add", "-A"])
        # A heredoc body is text, whatever program it is fed to.
        self.assertEqual(pieces("cat > f <<'EOF'\ngit add -A\nEOF"),
                         ["cat", "f", "EOF", "git", "add", "-A", "EOF"] * 2)

    def test_flip_without_the_text_test_these_are_allowed(self):
        quoted = [wrap.replace("FORM", form) for form in self.FORMS
                  for name, wrap in self.WRAPS if name in ("double-quoted", "single-quoted")]
        self.assertEqual(len(quoted), 18)
        rows = quoted + [self.PAREN_IN_SUBSTITUTION] + list(self.ROOT_BESIDE_A_PATH)
        for command in rows:
            self.assertIsNotNone(self.hook.refusal(command), command)
        with mock.patch.object(self.hook, "sweep_text", lambda command: None):
            for command in rows:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))

    def test_the_stated_residuals_hold(self):
        doc = guide_table()
        for phrase in ("``git commit -m x && ls -la``",
                       "``git commit -m \"x; git log\" -a``",
                       "``sudo -u root git add a.md``",
                       "git reached through an alias, a shell function, eval of encoded "
                       "text",
                       "a directory named without a trailing / (``git add docs``)",
                       "The native pre-commit staged-path check (check-staged-paths.py; see "
                       "Independent staging check below) stays the authority"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, doc)
        self.assertNotIn("THE TOKEN RULE", doc)
        self.assertNotIn("``git commit -m \"x; git log\" -a`` is allowed)", doc)

        # False refusals: a later command, a wrapper option, a directory, a heredoc body.
        for command in (G + " commit -m x && ls -la", G + " add a.md && cd ..",
                        "sudo -u root " + G + " add a.md", G + " add docs/",
                        "cat > msg <<'EOF'\n" + G + " add -A\nEOF\n" + G + " commit -F msg"):
            with self.subTest(command=command, verdict="refuse"):
                self.assertIsNotNone(self.hook.refusal(command))
        # A variable or a substitution beside add is refused (the character rule).
        for command in ("$GIT add -A", G + " add $(" + G + " ls-files -m)"):
            with self.subTest(command=command, verdict="refuse"):
                self.assertIsNotNone(self.hook.refusal(command))
        # Missed: what the text does not hold.
        for command in (G + " add docs", G + " add", G + " -c alias.s=add s -A", "$x $y -A"):
            with self.subTest(command=command, verdict="allow"):
                self.assertIsNone(self.hook.refusal(command))


class TextTestTests(unittest.TestCase):
    """The owner's ruling applied literally: the bulk-add hook is a text test over
    the raw command text (sweep_text), stated in row B1 of the guide table. Every token-rule
    review finding came from reading
    structure (the nine findings of FINDINGS): each finding's example is
    refused, the structural reader and the helpers only it used are gone, named-path
    staging passes, and the refusal says to put a message that holds a sweep token in a
    file and pass it with -F <file>."""

    HOOK = HOOKS / "block-bulk-git-add.py"
    # Each token-rule review finding's example as its reviewer wrote it, with siblings.
    FINDINGS = (
        ("separator in a quoted message", G + ' commit -m "x; ' + G + ' log" -a'),
        ("quoted config value", G + ' -c core.editor="x; y" add -A'),
        ("quoted config value", G + ' -c core.editor="x; y" commit -a'),
        ("quoted redirect target", G + ' add -A >"x;y"; printf -- docs/'),
        ("bundle that holds a", G + " commit -am1"),
        ("bundle that holds a", G + ' commit -am"fix: typo"'),
        ("bundle that holds a", G + ' commit -am"wip-2"'),
        ("bundle that holds a", G + " commit -aF/tmp/msg"),
        ("redirect onto a git word", G + " commit >&" + G + " -a"),
        ("redirect onto a git word", G + " commit &>" + G + " -a"),
        ("redirect onto a git word", G + " commit >|" + G + " -a"),
        ("redirect onto a git word", G + " add >&" + G + " ."),
        ("redirect onto a git word", G + " add >|" + G + " -A"),
        ("exclude pathspec", G + " add -A -- ':!nothing'"),
        ("exclude pathspec", G + " add -A -- ':^nothing'"),
        ("exclude pathspec", G + " add ':!nothing'"),
        ("pathspec from a file", "echo . | " + G + " add --pathspec-from-file /dev/stdin"),
        ("pathspec from a file", G + " add --pathspec-from-file list.txt"),
        ("pathspec from a file", G + " add --pathspec-from-file=list.txt"),
        ("git word in a quoted message", G + ' commit -m "x; ' + G + ' log" -a'),
        ("global option value", G + " --config-env x=HOME commit -a"),
        ("global option value", G + " --config-env core.x=HOME add ."),
        ("global option value", G + " --attr-source HEAD add ."),
    )
    # The sweep tokens: the ones the owner's ruling names, the tree roots, an abbreviation and
    # an alias of a long sweep option, and xargs.
    TOKENS = ("-a", "-A", "--all", "-u", "--update", "--pathspec-from-file", ":/", ":!x",
              ":^x", ":(exclude)x", ".", "..", "docs/", "./", "-am1", "-av", "-ua", "*",
              "--no-ignore-removal", "--al", "--upd", "xargs")
    NAMED = (G + " add a.md", G + " add docs/a.md b.md", G + " commit -m msg a.md",
             G + " add -- a.md b.md", G + " commit -F msg.txt",
             G + ' commit -m "fix (scope)" a.md',
             G + " status --short", G + " log --all", "ls -la", "echo -a .")
    FILE_ADVICE = ("Put a commit message that holds one in a file, written by a command of "
                   "its own, and pass it with git commit -F <file>")
    # The structural reader and the helpers only it used (the token rule).
    GONE = ("segments", "_invocations", "_tokenise", "body", "has_sweep_flag", "violation",
            "token_words", "sweep_tokens", "_commit_sweep", "_segment_problems",
            "_GIT_VALUE_OPTIONS", "_COMMAND_BREAK", "_TOKEN_BREAK", "_SEPARATORS",
            "SWEEP_LONG", "command_indices", "WRAPPERS")

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_text_test")

    def test_each_token_rule_finding_is_refused(self):
        for name, command in self.FINDINGS:
            with self.subTest(finding=name, command=command):
                r = run_hook(self.HOOK, bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("BLOCKED (bulk-git-add): a git stage/commit with tree-wide or "
                              "unspecified scope", r.stderr)

    def test_a_quoted_git_word_does_not_hide_a_later_sweep(self):
        message = self.hook.refusal(G + ' commit -m "x; ' + G + ' log" -a')
        self.assertIsNotNone(message)
        self.assertIn("`-a` is a sweep flag", message)

    def test_each_sweep_token_refuses_anywhere(self):
        for token in self.TOKENS:
            for command in (G + " add " + token, G + " commit " + token,
                            "echo " + token + " && " + G + " add a.md",
                            G + " commit -m 'x " + token + " y' a.md",
                            "sudo " + token + " " + G + " commit"):
                with self.subTest(command=command):
                    self.assertIsNotNone(self.hook.refusal(command))
                    self.assertTrue(any(self.hook.sweep_token(p)
                                        for p in self.hook.text_pieces(command)))

    def test_git_and_add_or_commit_are_both_needed(self):
        for command in ("echo " + G + " -a", "add -A", "commit -a", "gitk add -A",
                        "legit commit -a", G + " log --all", G + " push -u origin b",
                        "echo .", G + "hub add -A"):
            with self.subTest(command=command, verdict="allow"):
                self.assertIsNone(self.hook.refusal(command))
        for command in ("/usr/bin/" + G + " add -A", "x/" + G + " commit -a",
                        "\\" + G + " add -A", "g'i't add .", '"' + G + '" add -A',
                        "{" + G + ",add} -A", G + " a'd'd -A"):
            with self.subTest(command=command, verdict="refuse"):
                self.assertIsNotNone(self.hook.refusal(command))

    def test_named_path_staging_passes(self):
        for command in self.NAMED:
            with self.subTest(command=command):
                r = run_hook(self.HOOK, bash(command))
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_the_refusal_says_to_put_the_message_in_a_file(self):
        for command in (G + " add -A", G + ' commit -m "drop -a" a.md'):
            with self.subTest(command=command):
                r = run_hook(self.HOOK, bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(self.FILE_ADVICE, r.stderr)
                self.assertIn("\nCONSIDER INSTEAD: stage the files you mean", r.stderr)
                self.assertNotIn("bounded form", r.stderr)

    def test_the_structural_reader_is_gone(self):
        source = self.HOOK.read_text(encoding="utf-8")
        for name in self.GONE:
            with self.subTest(name=name):
                self.assertFalse(hasattr(self.hook, name))
                self.assertIsNone(re.search(r"(?m)^(def |class )?" + re.escape(name)
                                            + r"\b[ (=]", source))
        for name in ("text_pieces", "sweep_token", "sweep_reason", "sweep_text"):
            with self.subTest(name=name):
                self.assertTrue(callable(getattr(self.hook, name)))

    def test_flip_without_the_text_test_each_finding_is_allowed(self):
        with mock.patch.object(self.hook, "sweep_text", lambda command: None):
            for name, command in self.FINDINGS:
                with self.subTest(finding=name, command=command):
                    self.assertIsNone(self.hook.refusal(command))

    def test_flip_the_brief_s_bundle_and_magic_rules_are_each_needed(self):
        # A bundle read only as letters (the token rule) misses -am1; a piece that starts with :
        # read only as the tree roots misses an exclusion.
        real = self.hook.sweep_token

        def token_rule_reading(piece):
            if (piece.startswith("-") and not piece.startswith("--")
                    and not re.fullmatch(r"-[A-Za-z]+", piece)):
                return False
            if piece.startswith(":") and piece not in (":", ":/", ":/."):
                return False
            return real(piece)
        self.assertIsNotNone(self.hook.refusal(G + " commit -am1"))
        self.assertIsNotNone(self.hook.refusal(G + " add ':!nothing'"))
        # The character rule is taken out too, since the magic row is quoted.
        with mock.patch.object(self.hook, "sweep_token", token_rule_reading), \
                mock.patch.object(self.hook, "character_rule", lambda command: None):
            self.assertIsNone(self.hook.refusal(G + " commit -am1"))
            self.assertIsNone(self.hook.refusal(G + " add ':!nothing'"))
            self.assertIsNotNone(self.hook.refusal(G + " commit -am x"))


class OptOutAndSplitTests(unittest.TestCase):
    """Each text-test review finding, with a test that fails without its fix.

    The escape's one form, stated in row B8 of the guide table; a
    quoted mention, a comment mention and a mention after a separator are run. How
    the text is cut, stated in row B1, with a $'...' or $"..." quote stuck inside a word;
    the four token-rule refusals the text test lost are back. Git stage is read as git
    add (row B1). Each flip puts the earlier reading back and shows the finding's rows are
    then allowed."""

    HOOK = HOOKS / "block-bulk-git-add.py"
    E = ESCAPE + "=1"
    # Each text-test review finding's example as its reviewer wrote it, with siblings.
    FINDINGS = (
        ("escape between separators", 'echo "x; ' + E + '; y"; ' + G + " add -A"),
        ("escape in quotes or a comment", "echo 'a; " + E + " 'b'; c'; " + G + " add -A"),
        ("escape in quotes or a comment", 'echo "a; ' + E + ' "b"; c"; ' + G + " commit -a -m x"),
        ("escape in quotes or a comment", "true # ; " + E + "\n" + G + " add -A"),
        ("dollar quote in a word", G + " add -$'A'"),
        ("dollar quote in a word", G + ' add -$"A"'),
        ("dollar quote in a word", G + " add -$''A"),
        ("dollar quote in a word", G + " add -$'u'"),
        ("dollar quote in a word", G + " commit -$'a' -m x"),
        ("dollar quote in a word", "g$'i't add -A"),
        ("git stage", G + " stage -A"),
        ("git stage", G + " stage :/"),
        ("git stage", "cd sub && " + G + " stage ."),
    )
    # A mention of the escape that is not the text's one leading form.
    MENTIONS = (
        ("double-quoted", 'echo "' + E + '" && ' + G + " add -A"),
        ("single-quoted", "echo '" + E + "'; " + G + " add -A"),
        ("quoted, between separators", 'echo "x; ' + E + '; y"; ' + G + " add -A"),
        ("a comment", "# " + E + "\n" + G + " add -A"),
        ("a comment after a command", "true # ; " + E + "\n" + G + " add -A"),
        ("after ;", "true; " + E + " " + G + " add -A"),
        ("after &&", "true && " + E + " " + G + " add -A"),
        ("after ||", "false || " + E + " " + G + " add -A"),
        ("after |", "true | " + E + " " + G + " add -A"),
        ("after &", "true & " + E + " " + G + " add -A"),
        ("after a newline", "true\n" + E + " " + G + " add -A"),
        ("in a heredoc body", "sudo -u root bash <<'EOF'\n" + E + " " + G + " add -A\nEOF"),
        ("before another program", E + " sudo " + G + " add -A"),
        ("after leading whitespace", " " + E + " " + G + " add -A"),
        ("with another value", ESCAPE + "=yes " + G + " add -A"),
    )
    # The mentions the earlier segment reader took (the flip).
    TAKEN_BEFORE = ("quoted, between separators", "a comment after a command", "after ;",
                    "after &&", "after ||", "after a newline", "in a heredoc body")
    # The split characters, none of which may follow the escape's lead.
    SPLIT = ("\t", "\n", "\r", "  ", ";", "&", "|", "(", ")", "<", ">", "`", "$", "'", '"',
             "\\")
    # The escape's one form, which still allows a sweep.
    HONOURED = (E + " " + G + " add -A", E + " " + G + " add .",
                E + " " + G + " commit -a -F msg.txt", E + " " + G + " add -A # all of it",
                E + " " + G + " stage -A")
    # Siblings whose verdict must not move.
    NAMED = (G + " add a.md", G + " stage a.md", G + " add docs/a.md b.md",
             G + " commit -m msg a.md", G + " commit -F msg.txt", G + " log --all",
             "stage -A", G + " status --short", G + ' commit -m "costs 5 (a lot)" a.md')

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_opt_out")

    def _refused(self, command):
        r = run_hook(self.HOOK, bash(command))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("BLOCKED (bulk-git-add): a git stage/commit with tree-wide or "
                      "unspecified scope", r.stderr)

    def test_each_text_test_finding_is_refused(self):
        for name, command in self.FINDINGS:
            with self.subTest(finding=name, command=command):
                self._refused(command)

    def test_a_quoted_comment_or_later_mention_enables_no_sweep(self):
        for name, command in self.MENTIONS:
            with self.subTest(mention=name, command=command):
                self.assertFalse(self.hook.escaped(command))
                self._refused(command)

    def test_any_split_character_after_the_lead_disables_the_escape(self):
        for ch in self.SPLIT:
            command = self.E + " " + G + " add -A" + ch + "x"
            with self.subTest(character=repr(ch)):
                self.assertFalse(self.hook.escaped(command))
                self.assertIsNotNone(self.hook.refusal(command))
        for command in (self.E + "  " + G + " add -A", self.E + " " + G + "x add -A",
                        self.E + " " + G + "/x add -A", self.E + " " + G + "\tadd -A"):
            with self.subTest(command=command):
                self.assertFalse(self.hook.escaped(command))

    def test_the_escape_s_one_form_still_allows(self):
        for command in self.HONOURED:
            with self.subTest(command=command):
                self.assertTrue(self.hook.escaped(command))
                r = run_hook(self.HOOK, bash(command))
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_a_dollar_quote_inside_a_word_hides_nothing(self):
        # The character rule refuses each row; no $-quote reading is needed.
        for name, command in self.FINDINGS:
            if name == "dollar quote in a word":
                with self.subTest(command=command):
                    self.assertIsNotNone(self.hook.character_rule(command))
        self.assertFalse(hasattr(self.hook, "_DOLLAR_QUOTE"))
        pieces = self.hook.text_pieces
        # Backslashes are dropped before either cut.
        self.assertIn("-A", pieces(G + " add -\\A")[:3])
        self.assertIn("git", pieces("\\" + G + " add -A")[:1])

    def test_git_stage_is_git_add(self):
        self.assertIn("stage", self.hook._VERBS)
        for command in (G + " stage -A", G + " stage :/", G + " stage .",
                        "sudo " + G + " stage -u"):
            with self.subTest(command=command):
                self.assertIsNotNone(self.hook.refusal(command))

    def test_named_path_staging_and_siblings_still_pass(self):
        for command in self.NAMED:
            with self.subTest(command=command):
                r = run_hook(self.HOOK, bash(command))
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_the_residuals_are_stated_where_the_hook_is_defined(self):
        doc = guide_table()
        for phrase in (
                "is honoured only when the raw command text begins with exactly "
                "``GRC_ALLOW_BULK_ADD=1 git``",
                "a mention in quotes, in a comment, after a separator or a newline, in a "
                "heredoc body,",
                "an intended sweep whose command needs one of those characters is refused",
                "``GRC_ALLOW_BULK_ADD=1 git commit -a -F msg.txt``",
                "stage (git's own name for add)",
                "``g'i't``, ``\\git`` and ``{git,add}`` show their words",
                "``git log --all && echo stage`` is refused too"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, doc)
        self.assertNotIn("It is read only from segments", doc)
        self.assertNotIn("never from quoted text", doc)

        message = self.hook.refusal(G + " add -A")
        self.assertIn("begin the command with " + self.E + " " + G + " and make it that one "
                      "git command", message)

    def test_flip_the_segment_escape_reader_takes_the_mentions(self):
        rows = ([command for name, command in self.FINDINGS[:4]]
                + [command for name, command in self.MENTIONS if name in self.TAKEN_BEFORE])
        self.assertEqual(len(rows), 11)
        for command in rows:
            self.assertIsNotNone(self.hook.refusal(command), command)
        with mock.patch.object(self.hook, "escaped", segment_escape(self.hook)):
            for command in rows:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))

    def test_flip_without_the_character_rule_the_dollar_quote_rows_pass(self):
        # The earlier $-quote reading is gone; the character rule refuses these.
        hook = self.hook
        rows = [command for name, command in self.FINDINGS
                if name == "dollar quote in a word"]
        self.assertEqual(len(rows), 6)
        with mock.patch.object(hook, "character_rule", lambda command: None), \
                mock.patch.object(hook, "filled_words", lambda command: []):
            for command in rows:
                with self.subTest(command=command):
                    self.assertIsNone(hook.refusal(command))

    def test_flip_without_stage_the_stage_rows_pass(self):
        rows = [command for name, command in self.FINDINGS if name == "git stage"]
        with mock.patch.object(self.hook, "_VERBS", ("add", "commit")):
            for command in rows:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))


class SpanInsideAWordTests(unittest.TestCase):
    """Three escape-reader review findings (a fourth, an inherited escape variable, is
    in FailClosedInternalErrorTests).

    An empty substitution or a parameter expansion inside a word hid a sweep
    flag or the git word. An earlier change cut the text a third time to read such spans; the character rule
    removes that reading; those rows and that change's stated residuals are decided by the
    character rule (rows B4 and B5; CharacterRuleTests). The shared helper no longer
    documents the heredoc escape an earlier change removed. The refusal message and the
    false-refusal residual name stage."""

    HOOK = HOOKS / "block-bulk-git-add.py"
    # The first finding's rows as its reviewer wrote them.
    FINDINGS = (G + " add -``A", G + " add -$()A", G + " add -${x:-A}", G + " add -${x-A}",
                G + " add -${x}A", G + " add -$@A", "gi``t add -A", G + " commit -``a -m x",
                G + " st``age -A")
    # More rows of the same class.
    MORE = (G + " add -$( )A", G + " add -` `A", G + " add -${x:+A}", G + " add -$1A",
            G + " add -${x:-${y}}A", G + " a${x}dd -A", "g${x:-i}t add -A")
    # A flag of dashes and a span, and a word a span could make git.
    COULD = (G + " add -$x", G + " add -${x}", G + " add --${x}", "g$x add -A",
             "${x}it add -A", "/usr/bin/g$x add -A")
    # The earlier stated residuals: the character rule refuses them.
    RESIDUALS = (G + " add -v$x", "$GIT add -A", "/usr/bin/$x add -A", G + " a$x -A",
                 G + " add -$(printf A)")
    # The earlier form readings, now gone.
    GONE = ("joined_words", "could_be_git", "expansion_flag", "_EXPANSION", "_DOLLAR_QUOTE")

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_span_in_word")

    def _refused(self, command):
        r = run_hook(self.HOOK, bash(command))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("BLOCKED (bulk-git-add): a git stage/commit with tree-wide or "
                      "unspecified scope", r.stderr)

    def test_each_span_finding_is_refused(self):
        for command in self.FINDINGS + self.MORE + self.COULD + self.RESIDUALS:
            with self.subTest(command=command):
                self._refused(command)

    def test_the_third_cut_is_gone(self):
        source = self.HOOK.read_text(encoding="utf-8")
        for name in self.GONE:
            with self.subTest(name=name):
                self.assertFalse(hasattr(self.hook, name))
                self.assertNotIn(name, source)
        doc = " ".join(self.hook.__doc__.split())
        self.assertNotIn("third", doc)
        # A hidden git word still keeps an unreadable command refused (could_reach_git).
        self.assertTrue(self.hook.could_reach_git("gi``t add -A <<NOEND"))
        self.assertTrue(self.hook.could_reach_git("g$x add -A <<NOEND"))
        self.assertFalse(self.hook.could_reach_git("echo hi <<NOEND"))

    def test_the_refusal_and_the_residual_name_stage(self):
        for command in (G + " stage -A", G + " log --all && echo stage"):
            with self.subTest(command=command):
                message = self.hook.refusal(command)
                self.assertIn("it refuses a command whose text holds git, add, stage or "
                              "commit, and such a token anywhere", message)
                self.assertNotIn("holds git, add or commit,", message)
        doc = guide_table()
        self.assertIn("whenever the text also holds git and add, stage or commit:", doc)
        self.assertNotIn("holds git and add or commit:", doc)

    def test_the_helper_states_no_heredoc_escape(self):
        util = load(".claude/hooks/_hookutil.py", "_hookutil_no_heredoc_escape")
        doc = " ".join(util.added_program_bodies.__doc__.split())
        self.assertNotIn("escape", doc)
        self.assertNotIn("covers that body only",
                         " ".join((HOOKS / "_hookutil.py").read_text(encoding="utf-8").split()))
        self.assertIn("An UnreadableCommand is caught, not raised: a command "
                      "strip_heredocs cannot read is its to report", doc)
        # Sibling: what it returns does not move.
        self.assertEqual(util.added_program_bodies("time -x/sh <<'EOF'\nA\nEOF"), ["A"])
        self.assertEqual(util.added_program_bodies("bash <<'EOF'\nA\nEOF"), [])


class CharacterRuleTests(unittest.TestCase):
    """Within the owner's ruling: one conservative character rule replaces the form-by-form
    readings of the earlier versions.

    The rule is stated in row B4 of the guide table, its false refusals in row B5 and the
    staged-path backstop in row B6. Every earlier review example is refused here (the
    parameter-expansion, brace-sequence and empty-substitution rows included), plain
    named-path staging with literal path tokens passes, and each flip takes the rule or one
    part of it out and shows the rows it decides are then allowed."""

    HOOK = HOOKS / "block-bulk-git-add.py"
    # Review findings, as their reviewers wrote them: a single-item brace sequence, an
    # empty substitution and a parameter expansion.
    HIDDEN_WORD = (("brace sequence", "g{i..i}t add -A"),
                   ("brace sequence", G + " {a..a}dd -A"),
                   ("brace sequence", G + " st{a..a}ge -A"),
                   ("empty substitution", G + " add -$(true)A"),
                   ("empty substitution", "gi$(:)t add -A"),
                   ("parameter expansion", "unset x; gi${x:+z}t add -A"),
                   ("parameter expansion", "x=i; g${x:-no}t add -A"))
    # The special characters, each of which refuses beside git and add.
    CHARS = ("$", "`", "{", "}", "\\", "'", '"', "*", "?", "[", "]")
    # Plain named-path staging with literal path tokens, and siblings that hold no add or
    # stage beside such a character.
    NAMED = (G + " add a.md", G + " add docs/a.md b.md", G + " add -- a.md b.md",
             G + " stage a.md", G + " commit -m msg a.md", G + " commit -F msg.txt",
             G + ' commit -m "fix (scope)" a.md', G + " log --format='%h %s' -n 3",
             'echo "$HOME" && ls', ESCAPE + "=1 " + G + " add -A",
             ESCAPE + "=1 " + G + " commit -a -F msg.txt")
    # Legitimate commands the rule refuses, as the hook states.
    FALSE_REFUSALS = (G + ' add "my notes.md"', G + ' add "$f"', G + " add $dir/a.md",
                      G + " add '*.md'", G + ' add a.md && ' + G + ' commit -m "fix (scope)"',
                      'echo "$x" stage', G + ' commit -m "$msg" a.md',
                      G + ' commit -m "$(cat msg)"', G + " log -1 HEAD@{1}",
                      G + " diff -- '*.py'")
    # Stated residuals: git and the verb, or git and the flag of a commit, both supplied.
    MISSED = ("$x $y -A", "$x commit -$y")

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_character_rule")

    def _refused(self, command):
        r = run_hook(self.HOOK, bash(command))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("BLOCKED (bulk-git-add): a git stage/commit with tree-wide or "
                      "unspecified scope", r.stderr)
        return r.stderr

    @classmethod
    def examples(cls):
        """Every earlier review example: each finding's rows as the reviewers wrote
        them, the form readings' own rows and their stated residuals."""
        return ([command for _, command in TextTestTests.FINDINGS]
                + [command for _, command in OptOutAndSplitTests.FINDINGS]
                + list(SpanInsideAWordTests.FINDINGS + SpanInsideAWordTests.MORE
                       + SpanInsideAWordTests.COULD + SpanInsideAWordTests.RESIDUALS)
                + [command for _, command in cls.HIDDEN_WORD])

    @classmethod
    def rule_rows(cls):
        """The examples the character rule decides: the token rule alone allows them."""
        return ([command for name, command in OptOutAndSplitTests.FINDINGS
                 if name == "dollar quote in a word" and "g$" not in command]
                + list(SpanInsideAWordTests.FINDINGS[:6]) + [G + " st``age -A",
                                                            G + " commit -``a -m x"]
                + list(SpanInsideAWordTests.MORE[:6]) + list(SpanInsideAWordTests.COULD[:3])
                + [G + " add -v$x", G + " a$x -A", G + " add -$(printf A)"]
                + [command for _, command in cls.HIDDEN_WORD])

    def test_every_earlier_review_example_is_refused(self):
        rows = self.examples()
        self.assertEqual(len(rows), 23 + 13 + 9 + 7 + 6 + 5 + 7)
        for command in rows:
            with self.subTest(command=command):
                self._refused(command)

    def test_plain_named_path_staging_passes(self):
        for command in self.NAMED:
            with self.subTest(command=command):
                r = run_hook(self.HOOK, bash(command))
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_each_character_refuses_beside_git_and_add(self):
        self.assertIsNone(self.hook.refusal(G + " add a.md"))
        for ch in self.CHARS:
            for command in (G + " add a" + ch + ".md", G + " stage a.md b" + ch,
                            "GIT add a.md && echo " + ch):
                with self.subTest(command=command):
                    self.assertIsNotNone(self.hook.character_rule(command))
                    self.assertIsNotNone(self.hook.refusal(command))
        # git, or add or stage, alone beside a quote or a backslash is not refused by it.
        for command in (G + ' commit -m "x" a.md', "echo 'add'", "echo a\\b stage"):
            with self.subTest(command=command):
                self.assertIsNone(self.hook.character_rule(command))

    def test_a_filled_word_may_be_git_add_or_stage(self):
        for command in ("g{i..i}t add -A", "$GIT add a.md", G + " st{a..a}ge a.md",
                        G + " $verb a.md", G + " commit -m `x` a.md"):
            with self.subTest(command=command):
                self.assertIsNotNone(self.hook.character_rule(command))
        self.assertEqual(self.hook.filled_words("g{i..i}t add 'a b' $x"), ["g{i..i}t", "$x"])
        for command in self.MISSED:
            with self.subTest(command=command, verdict="missed"):
                self.assertIsNone(self.hook.refusal(command))

    def test_the_opt_out_lead_is_kept(self):
        self.assertIsNone(self.hook.shell_char(ESCAPE + "=1 " + G + " add a.md"))
        self.assertEqual(self.hook.shell_char(ESCAPE + "=1 " + G + " add 'a.md'"), "'")
        for command in (ESCAPE + "=1 " + G + " add -A", ESCAPE + "=1 " + G + " stage ."):
            with self.subTest(command=command):
                self.assertIsNone(self.hook.refusal(command))
        for command in (ESCAPE + "=1 " + G + ' add "a.md"', ESCAPE + "=1 " + G + " add $f",
                        "echo '" + ESCAPE + "=1' && " + G + " add a.md"):
            with self.subTest(command=command):
                self.assertIsNotNone(self.hook.refusal(command))

    def test_the_stated_false_refusals_and_residuals_hold(self):
        for command in self.FALSE_REFUSALS:
            with self.subTest(command=command, verdict="refuse"):
                self.assertIsNotNone(self.hook.refusal(command))
        doc = guide_table()
        for phrase in (
                "The character rule (character_rule).",
                "Its trigger, exactly as implemented: the raw text holds an expansion, "
                "quoting or pattern character, one of $ ` { } \\ ' \" * ? [ or ], outside a "
                "leading ``GRC_ALLOW_BULK_ADD=1`` (row B8),",
                "The character rule refuses legitimate commands as well. Under branch (1): "
                "a quoted path or "
                "one built at run time (``git add \"my notes.md\"``, ``git add \"$f\"``, "
                "``git add $dir/a.md``), a glob (``git add '*.md'``)",
                "``git commit -m \"$msg\" a.md``, ``git commit -m \"$(cat msg)\"``, "
                "``git log -1 HEAD@{1}``, ``git diff -- '*.py'``",
                "(``$x $y -A``)", "(``$x commit -$y``)",
                "it is the backstop for anything this text rule cannot see"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, doc)
        # Stated once, in the table.
        self.assertEqual(doc.count("it is the backstop for anything this text rule cannot "
                                   "see"), 1)
        self.assertEqual(doc.count("refuses legitimate commands"), 1)
        for gone in ("third cut", "-v$x", "(``-$(printf A)``)", "``$GIT``"):
            with self.subTest(gone=gone):
                self.assertNotIn(gone, doc)
        self.assertNotIn("third time", doc)

    def test_the_refusal_names_stage_and_the_character(self):
        stderr = self._refused(G + ' add "$f"')
        self.assertIn("it refuses a command whose text holds git, add, stage or commit, and "
                      "such a token anywhere", stderr)
        self.assertIn("The text holds git, add or stage and `\"`, an expansion, quoting or "
                      "pattern character.", stderr)
        self.assertIn("Name each path as plain text.", stderr)
        for marker in ("BLOCKED (", "\nWHY: ", "\nCONSIDER INSTEAD: ", "-F <file>"):
            self.assertEqual(stderr.count(marker), 1, (marker, stderr))

    def test_flip_without_the_rule_the_examples_it_decides_pass(self):
        rows = self.rule_rows()
        self.assertEqual(len(rows), 5 + 6 + 2 + 6 + 3 + 3 + 7)
        for command in rows:
            self.assertIsNotNone(self.hook.refusal(command), command)
        with mock.patch.object(self.hook, "character_rule", lambda command: None), \
                mock.patch.object(self.hook, "filled_words", lambda command: []):
            for command in rows:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))
            # Sibling: the token rule alone still refuses a literal sweep.
            for command in (G + " add -A", G + " stage .", G + " commit -am1"):
                with self.subTest(command=command, verdict="refuse"):
                    self.assertIsNotNone(self.hook.refusal(command))

    def test_flip_each_part_of_the_rule_is_needed(self):
        import re
        hidden = ("g{i..i}t add -A", G + " st{a..a}ge -A", G + " {a..a}dd -A",
                  "gi${x:+z}t add -A")
        for command in hidden:
            self.assertIsNotNone(self.hook.refusal(command), command)
        # Without the filled word, a hidden git word or verb passes.
        with mock.patch.object(self.hook, "filled_words", lambda command: []):
            for command in hidden:
                with self.subTest(command=command, part="filled word"):
                    self.assertIsNone(self.hook.refusal(command))
        # Without the quoting characters, a quoted path passes.
        quoted = (G + " add 'my notes.md'", G + ' add "a.md"', G + " add a\\ b.md")
        for command in quoted:
            self.assertIsNotNone(self.hook.refusal(command), command)
        with mock.patch.object(self.hook, "_SHELL_CHARS", re.compile(r"[$`{}*?\[\]]")):
            for command in quoted:
                with self.subTest(command=command, part="quoting characters"):
                    self.assertIsNone(self.hook.refusal(command))
        # Without the opt-out lead's exception, nothing moves: the lead holds none of them.
        self.assertIsNone(self.hook.refusal(ESCAPE + "=1 " + G + " add -A"))


class InteractiveStagingAndTriggerTests(unittest.TestCase):
    """Review findings on the character rule, each with rows that fail without the fix.

    Interactive staging (git add or git stage with -p, --patch, -i or
    --interactive, an abbreviation of the long names, or a short bundle that holds p or i),
    stated in row B3 of the guide table, is run with its answers from a pipe, a heredoc, a
    redirect and nowhere, and git commit -i and the git commit -p residual (row B6) are run
    too. The character rule's trigger is stated exactly as
    implemented in row B4 of the guide table, and the commands unrelated to staging that its
    second branch refuses are listed among the false refusals. A file named xargs
    and a dash-led file name are named among the false refusals. The guide's
    hook table no longer says a pathspec built at run time is not seen."""

    HOOK = HOOKS / "block-bulk-git-add.py"
    # Interactive staging, fed by a pipe, a heredoc or a redirect, or not fed at all.
    INTERACTIVE = ("yes | " + G + " add -p", G + " add -i <<EOF\nu\n1-9\n\nq\nEOF",
                   G + " add --patch < answers.txt", G + " add -p", G + " add -i",
                   G + " add --interactive", G + " stage -p", G + " stage -i",
                   "yes | " + G + " stage --patch", G + " stage --interactive <<EOF\nq\nEOF",
                   G + " add -vp a.md", G + " add --patc", G + " add --inter",
                   G + " add --patch=x", "cd sub && " + G + " add -ip")
    # Siblings: the interactive tokens are read beside add or stage only.
    NOT_INTERACTIVE = (G + " commit -i -m x a.md", G + " commit -p -m x",
                       G + " add -N a.md", G + " add --intent-to-add a.md",
                       G + " add -v a.md", G + " log -p", "ls -p", G + " add -I a.md",
                       G + " add --ignore-errors a.md")
    # The character rule's branches: (1) git and add or stage, and any special character;
    # (2) one of git, add and stage, and a filled word anywhere.
    BRANCH_1 = (G + " add 'a.md'", G + " stage a\\ b.md", G + ' add "a.md"')
    BRANCH_2 = (G + " log -1 HEAD@{1}", G + " diff -- '*.py'", G + ' commit -m "$msg" a.md',
                G + " status && echo $HOME", 'echo "$x" stage', "echo add *.md",
                "grep -n stage src/*.py")
    NEITHER = (G + ' commit -m "x" a.md', "echo 'add'", "echo a\\b stage", "ls *.md",
               "echo $HOME", G + " log --format='%h %s' -n 3")
    # The false refusals the docstring lists for branch (2) and the token rule's filled
    # word, as the hook states them.
    UNRELATED_DOC = ('``git commit -m "$msg" a.md``', '``git commit -m "$(cat msg)"``',
                     "``git log -1 HEAD@{1}``", "``git diff -- '*.py'``",
                     "``git status && echo $HOME``", '``echo "$x" stage``',
                     "``echo add *.md``", "``grep -n stage src/*.py``",
                     "``ls -la *.md && echo commit``")
    UNRELATED_GUIDE = ('`git commit -m "$msg" a.md`', "`git log -1 HEAD@{1}`",
                       "`git diff -- '*.py'`", "`git status && echo $HOME`",
                       '`echo "$x" stage`', "`echo add *.md`", "`grep -n stage src/*.py`",
                       "`ls -la *.md && echo commit`")
    # File names that read as a sweep or an interactive token, and siblings that do not.
    NAMES = (G + " add xargs", G + " add -- -a.md", G + " add -- -pv", G + " stage -- -u.md",
             "time -p " + G + " add a.md")
    NAME_SIBLINGS = (G + " add x-args.md", G + " add docs/-a.md", G + " add -- b-a.md",
                     G + " add xargs.md", G + " add -- -p.md", "env -- -x/" + G + " add a.md")

    def setUp(self):
        self.hook = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_interactive")
        self.doc = self.guide = guide_table()

    def _refused(self, command):
        r = run_hook(self.HOOK, bash(command))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "")
        self.assertIn("BLOCKED (bulk-git-add): a git stage/commit with tree-wide or "
                      "unspecified scope", r.stderr)
        return r.stderr

    def _allowed(self, command):
        r = run_hook(self.HOOK, bash(command))
        self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_interactive_staging_is_refused_fed_or_not(self):
        for command in self.INTERACTIVE:
            with self.subTest(command=command):
                stderr = self._refused(command)
                self.assertIn("stages interactively", stderr)
                self.assertIn("a pipe, a heredoc or a redirect", stderr)

    def test_interactive_tokens_are_read_beside_add_or_stage_only(self):
        for command in self.NOT_INTERACTIVE:
            with self.subTest(command=command):
                self._allowed(command)
        token = self.hook.interactive_token
        for piece in ("-p", "-i", "--patch", "--interactive", "--pat", "--inter", "-vp",
                      "-ip", "--patch=x", "--i"):
            with self.subTest(piece=piece):
                self.assertTrue(token(piece))
        for piece in ("-v", "-N", "-I", "--intent-to-add", "--ignore-errors", "--", "-",
                      "p", "a.md", "--pathspec-from-file", "-x/git", "-p.md", "-p1"):
            with self.subTest(piece=piece):
                self.assertFalse(token(piece))
        # A sweep token keeps its own reason when both are present.
        self.assertIn("`-A` is a sweep flag", self.hook.refusal(G + " add -p -A"))

    def test_flip_without_the_interactive_tokens_the_rows_pass(self):
        for command in self.INTERACTIVE:
            self.assertIsNotNone(self.hook.refusal(command), command)
        with mock.patch.object(self.hook, "interactive_token", lambda piece: False):
            for command in self.INTERACTIVE:
                with self.subTest(command=command):
                    self.assertIsNone(self.hook.refusal(command))

    def test_the_trigger_holds_as_stated(self):
        for command in self.BRANCH_1 + self.BRANCH_2:
            with self.subTest(command=command, verdict="refuse"):
                self.assertIsNotNone(self.hook.character_rule(command))
        for command in self.BRANCH_2:
            with self.subTest(command=command, branch=2):
                pieces = self.hook.text_pieces(command)
                both = (any(self.hook._is_git(p) for p in pieces)
                        and any(p in ("add", "stage") for p in pieces))
                self.assertFalse(both)
                self.assertTrue(self.hook.filled_words(command))
        for command in self.NEITHER:
            with self.subTest(command=command, verdict="allow"):
                self.assertIsNone(self.hook.character_rule(command))
                self.assertIsNone(self.hook.refusal(command))
        # add, stage and commit count only in lower case; git in any case.
        self.assertIsNone(self.hook.refusal(G + " ADD -A"))
        self.assertIsNotNone(self.hook.refusal("GIT add -A"))

    def test_the_trigger_is_stated_as_implemented(self):
        for phrase in (
                "Its trigger, exactly as implemented: the raw text holds an expansion, "
                "quoting or pattern character, one of $ ` { } \\ ' \" * ? [ or ], outside a "
                "leading ``GRC_ALLOW_BULK_ADD=1`` (row B8), and either (1) the pieces "
                "include git in any case (or a path ending in /git) and add or stage, or (2) "
                "the pieces include at least one of git, add and stage, and the text holds a "
                "filled word (filled_words).",
                "Branch (2) does not check what the filled word is or where it stands: one "
                "literal git, add or stage and any filled word anywhere refuse.",
                "The pieces add, stage and commit count only as written, in lower case.",
                "A quote or a backslash with no filled word refuses only when the pieces "
                "include both git and add or stage"):
            with self.subTest(phrase=phrase):
                self.assertEqual(self.doc.count(phrase), 1)
        self.assertNotIn("any command that holds add or stage beside such a character",
                         self.doc)
        self.assertNotIn("When the text holds git in any case together with add or stage, "
                         "the command is refused if", self.doc)
        # character_rule points to row B4, which states the trigger.
        rule = " ".join(self.hook.character_rule.__doc__.split())
        self.assertIn("The trigger, exactly as implemented, and what the rule refuses: row B4",
                      rule)
        self.assertNotIn("(2) they include at least one of git, add and stage", rule)
        b4 = " ".join(GuaranteeTableTests.rows()["B4"][3].replace("\\|", "|").split())
        self.assertIn("Its trigger, exactly as implemented:", b4)
        self.assertIn("(2) the pieces include at least one of git, add and stage, and the "
                      "text holds a filled word (filled_words).", b4)


    def test_unrelated_commands_it_refuses_are_listed(self):
        for command in self.BRANCH_2 + ("ls -la *.md && echo commit",
                                        G + ' commit -m "$(cat msg)"'):
            with self.subTest(command=command):
                self._refused(command)
        start = self.doc.index("False refusals, accepted under")
        false_refusals = self.doc[start:self.doc.index("Missed sweeps:")]
        for phrase in self.UNRELATED_DOC:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, false_refusals)
        self.assertIn("Under branch (2), commands unrelated to staging:", false_refusals)


    def test_file_names_that_read_as_tokens_are_stated(self):
        for command in self.NAMES:
            with self.subTest(command=command, verdict="refuse"):
                self._refused(command)
        for command in self.NAME_SIBLINGS:
            with self.subTest(command=command, verdict="allow"):
                self._allowed(command)
        start = self.doc.index("False refusals, accepted under")
        false_refusals = self.doc[start:self.doc.index("Missed sweeps:")]
        for phrase in ("a file named xargs (``git add xargs``)",
                       "a dash-led name that holds a, A or u (``git add -- -a.md``)",
                       "a dash-led file name of letters only (``git add -- -pv``)",
                       "(``time -p git add a.md``,",
                       "interactive staging of a named path (``git add -p a.md``)",
                       "``mkdir -p d && git add d/a.md``,"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, false_refusals)


    def test_the_missed_interactive_and_edit_forms_are_stated(self):
        for command in ("yes | " + G + " commit -p -m x", G + " commit --interactive",
                        "GIT_EDITOR=true " + G + " add -e", G + " add --edit"):
            with self.subTest(command=command):
                self.assertIsNone(self.hook.refusal(command))
        start = self.doc.index("Missed sweeps:")
        missed = self.doc[start:self.doc.index("The native pre-commit staged-path check")]
        for phrase in ("(``yes | git commit -p -m x``)", "``git add -e`` (``--edit``)"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, missed)


    def test_the_guide_table_drops_the_run_time_residual(self):
        row = [line for line in GUIDE.read_text(encoding="utf-8").splitlines()
               if line.startswith("| B10 | `block-bulk-git-add.py` |")]
        self.assertEqual(len(row), 1)
        self.assertNotIn("built at run time", row[0])
        self.assertIn("Script files, shell heredocs fed to a script, and subprocess staging "
                      "can escape detection.", row[0])
        for command in (G + " add $FILES", G + " add $(" + G + " ls-files -m)"):
            with self.subTest(command=command):
                self._refused(command)


class StatedTokenAndGlobNameResidualTests(unittest.TestCase):
    """Review findings on the stated residuals, each with rows that fail without the fix.

    The bulk-add docstring listed -p=value and -i=value as interactive tokens,
    which interactive_token does not read (git rejects both and stages nothing); row B3
    of the guide table now gives =value to the two long names only and names -p=x among
    the pieces that are not bundles. The stdin hook's residual on a name built by
    a glob listed two commands as allowed that the hook refuses in the command text; that
    residual is now row S16 of the guide table (DocstringPassTests covers the feeds beyond
    a pipe, a <, a here-document, a here-string and a <( )). Each command the residual lists
    as allowed is allowed here, and each it lists as refused is refused."""

    BULK = HOOKS / "block-bulk-git-add.py"
    STDIN = HOOKS / "block-stdin-interpreter.py"
    # The glob-name residual's commands, as the stdin hook's docstring lists them.
    GLOB_ALLOWED = ("bash -c '/usr/bin/pyth?n3'", "bash -c '/usr/bin/pyth?n3 -'")
    GLOB_REFUSED = ("/usr/bin/pyth?n3", "/bin/ba?h < /abs/run.sh",
                    "bash -c '/bin/ba?h < /abs/run.sh'", "cat x | bash -c '/usr/bin/pyth?n3'",
                    "bash -c 'cat /abs/run.sh | /bin/ba?h'",
                    "bash -c 'cat /abs/run.sh | /usr/bin/pyth?n3 -'")
    # Siblings the residual's wording covers without naming them.
    GLOB_ALLOWED_SIBLINGS = ("sh -c '/usr/bin/pyth?n3'", "bash -c '/bin/ba?h /abs/run.sh'",
                             "bash -c '/usr/bin/pyth?n3 /abs/s.py > /abs/out'")
    GLOB_REFUSED_SIBLINGS = ("bash -c '/usr/bin/pyth?n3 <<< x'",
                             "bash -c '/usr/bin/pyth?n3 <<EOF\nx\nEOF'",
                             "bash -c '/usr/bin/pyth?n3 < <(cat /abs/run.sh)'",
                             "bash -c '/usr/bin/pyth?n3' <<< x",
                             "bash -c '/usr/bin/pyth?n3' < /abs/run.sh",
                             "bash -c 'cat x | /usr/bin/pyth?n3 /abs/s.py'",
                             "/bin/ba?h /abs/run.sh",
                             "cat <<EOF\n$(cat /abs/run.sh | /bin/ba?h)\nEOF")

    def setUp(self):
        self.bulk = load(".claude/hooks/block-bulk-git-add.py", "_bulk_add_stated_tokens")
        self.bulk_doc = guide_table()
        text = guide_table()
        start = text.index("* a name built by a glob inside a -c string")
        self.glob_residual = text[start:text.index("* an env -S value inside a -c string")]

    def test_the_interactive_tokens_are_stated_as_read(self):
        self.assertNotIn("-p, --patch, -i and --interactive (alone or with =value)",
                         self.bulk_doc)
        for phrase in (
                "stage: -p and -i, --patch and --interactive (the two long names alone or "
                "with =value),",
                "so ``-x/git``, ``-p.md`` and ``-p=x`` are not bundles here: git rejects "
                "``-p=x`` and ``-i=x`` and stages nothing)"):
            with self.subTest(phrase=phrase):
                self.assertEqual(self.bulk_doc.count(phrase), 1)
        token = self.bulk.interactive_token
        for piece in ("-p=x", "-i=x", "-vp=x", "-p=", "-i="):
            with self.subTest(piece=piece, token=False):
                self.assertFalse(token(piece))
        for piece in ("--patch=x", "--interactive=x", "--inter=x", "--patc="):
            with self.subTest(piece=piece, token=True):
                self.assertTrue(token(piece))
        # The hook's verdicts follow the token test; git itself rejects -p=x and -i=x.
        self.assertIsNone(self.bulk.refusal(G + " add -p=x"))
        self.assertIsNone(self.bulk.refusal(G + " add -i=x"))
        for command in (G + " add --patch=x", G + " add --interactive=x"):
            with self.subTest(command=command):
                self.assertIn("stages interactively", self.bulk.refusal(command))

    def test_the_glob_name_residual_lists_what_the_hook_does(self):
        for command in self.GLOB_ALLOWED + self.GLOB_ALLOWED_SIBLINGS:
            with self.subTest(command=command, verdict="allow"):
                r = run_hook(self.STDIN, bash(command))
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))
        for command in self.GLOB_REFUSED + self.GLOB_REFUSED_SIBLINGS:
            with self.subTest(command=command, verdict="refuse"):
                r = run_hook(self.STDIN, bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("BLOCKED (stdin-interpreter): ", r.stderr)
        for command in self.GLOB_ALLOWED + self.GLOB_REFUSED:
            with self.subTest(command=command, stated=True):
                self.assertIn("``" + command + "``", self.glob_residual)
        allowed = self.glob_residual[self.glob_residual.index("in any other command"):
                                     self.glob_residual.index("): allowed.")]
        for command in self.GLOB_ALLOWED:
            with self.subTest(command=command, listed="allowed"):
                self.assertIn("``" + command + "``", allowed)
        for command in self.GLOB_REFUSED:
            with self.subTest(command=command, listed="refused"):
                self.assertNotIn("``" + command + "``", allowed)
        for phrase in ("In the command text itself such a name is refused in every "
                       "command, fed or not,",
                       "in every command it reads as receiving a feed and in every "
                       "command of a shell that itself receives one."):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.glob_residual)
        self.assertNotIn("In an ordinary command such a name is refused only by that rule",
                         self.glob_residual)
        self.assertNotIn("as ``bash < /abs/run.sh`` is allowed): allowed.",
                         self.glob_residual)


class DocstringPassTests(unittest.TestCase):
    """A pass over the behaviour statements of the touched hooks, helpers, guide and gate
    111 tool (docstrings, residual entries and comments), each read beside the code that
    implements it. Each test pins a statement that differed from its code: it checks the
    behaviour, which did not change, and the corrected text, so it fails on the earlier
    text. The stdin hook's account of the bulk-add hook, commit_target and the feeds
    of the glob-name residual are among them."""

    STDIN = HOOKS / "block-stdin-interpreter.py"
    # Commands the deny-by-default rule reads as receiving a feed beyond a pipe, a <, a
    # here-document, a here-string and a <( ): the corrected residual names these.
    GLOB_REFUSED = ("bash -c '/bin/ba?h < /abs/run.sh'",
                    "bash -c 'echo x > >(/usr/bin/pyth?n3)'",
                    "bash -c 'exec < /abs/f; /usr/bin/pyth?n3'",
                    "bash -c 'cat x | (true); /usr/bin/pyth?n3'",
                    "cat x | bash -c '/usr/bin/pyth?n3'")
    GLOB_REFUSED_SIBLINGS = ("bash -c 'while read l; do /usr/bin/pyth?n3; done < /abs/list'",
                             "bash -c 'cat x | { /usr/bin/pyth?n3; }'",
                             "bash -c 'cat x | echo $(/usr/bin/pyth?n3)'",
                             "bash -c 'f() { /usr/bin/pyth?n3; }; cat x | f'",
                             "bash -c '/usr/bin/pyth?n3 3</abs/f'",
                             "bash -c 'cat x | diff <(/usr/bin/pyth?n3) /abs/b'",
                             "bash -c '{ true; } < /abs/f; /usr/bin/pyth?n3'")
    GLOB_ALLOWED = ("bash -c '/usr/bin/pyth?n3'", "bash -c '/usr/bin/pyth?n3 -'",
                    "bash -c 'echo $(/usr/bin/pyth?n3)'")
    GLOB_ALLOWED_SIBLINGS = ("bash -c 'echo x > /abs/out; /usr/bin/pyth?n3 /abs/s.py'",
                             "bash -c '/usr/bin/pyth?n3 /dev/stdin'",
                             "bash -c 'cat < /abs/f; /usr/bin/pyth?n3'")
    LOADERS = ("block-bulk-git-add", "block-repeated-tool-failure", "block-verification-pipes")

    @staticmethod
    def flat(text):
        return " ".join(text.split())

    def read(self, path):
        return self.flat(path.read_text(encoding="utf-8"))

    def test_stdin_hook_states_the_bulk_add_rule(self):
        # The bulk-add hook splits no segment and has no fallback; it refuses an
        # unreadable heredoc only when a word could be git.
        source = (HOOKS / "block-bulk-git-add.py").read_text(encoding="utf-8")
        self.assertNotIn("import shlex", source)
        self.assertNotIn("def segments", source)
        bulk = load(".claude/hooks/block-bulk-git-add.py", "_pass_bulk_rule")
        self.assertIsNone(bulk.refusal("echo \"<<NOEND\"; ls"))
        self.assertIn("cannot read with certainty",
                      bulk.refusal("echo \"<<NOEND\"\n" + G + " status"))
        text = guide_table()
        self.assertNotIn("reads a segment it cannot split again with fallbacks", text)
        self.assertIn("block-bulk-git-add reads no command structure and applies its text "
                      "test to the raw text, and refuses a command whose heredocs it cannot "
                      "read only when a word of it could be git)", text)

    def test_commit_target_states_what_it_returns(self):
        # No cd or -C is applied or resolved, and no filesystem is read.
        hook = load(".claude/hooks/block-unbumped-version-commit.py", "_pass_commit_target")
        target = hook.commit_target
        boom = AssertionError("commit_target read the filesystem")
        with mock.patch("os.path.realpath", side_effect=boom), \
                mock.patch("os.stat", side_effect=boom), \
                mock.patch("os.lstat", side_effect=boom), \
                mock.patch.object(Path, "resolve", side_effect=boom):
            self.assertEqual(target(G + " commit -m x", "/r"), "/r")
            self.assertEqual(target(G + " status && " + G + " commit -m x", "/r"), "/r")
            for cmd in ("cd /a && " + G + " commit -m x", "pushd /a && " + G + " commit -m x",
                        G + " -C /a commit -m x", G + " -C . commit -m x",
                        "cd /a\n" + G + " commit -m x", G + " add 'a b' && " + G + " commit",
                        "env " + G + " commit -m x", "true | " + G + " commit -F -"):
                with self.subTest(cmd=cmd):
                    self.assertIsNone(target(cmd, "/r"))
        doc = self.flat(target.__doc__)
        self.assertNotIn("resolve -C symlinks", doc)
        self.assertNotIn("then any `cd <dir>` earlier in the same command", doc)
        self.assertIn("Text-derived; reads no filesystem.", doc)
        self.assertIn("Every other text returns None: a `cd <dir>` or a `-C <dir>` is never "
                      "applied or resolved.", doc)

    def test_glob_name_residual_names_the_feeds_the_rule_reads(self):
        # The deny-by-default rule reads more feeds than the five once listed.
        for command in self.GLOB_REFUSED + self.GLOB_REFUSED_SIBLINGS:
            with self.subTest(command=command, verdict="refuse"):
                r = run_hook(self.STDIN, bash(command))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("BLOCKED (stdin-interpreter): ", r.stderr)
        for command in self.GLOB_ALLOWED + self.GLOB_ALLOWED_SIBLINGS:
            with self.subTest(command=command, verdict="allow"):
                r = run_hook(self.STDIN, bash(command))
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))
        text = guide_table()
        residual = text[text.index("* a name built by a glob inside a -c string"):
                        text.index("* an env -S value inside a -c string")]
        allowed = residual[residual.index("in any other command"):
                           residual.index("): allowed.")]
        for command in self.GLOB_REFUSED:
            with self.subTest(command=command, listed="refused"):
                self.assertIn("``" + command + "``", residual)
                self.assertNotIn("``" + command + "``", allowed)
        for command in self.GLOB_ALLOWED:
            with self.subTest(command=command, listed="allowed"):
                self.assertIn("``" + command + "``", allowed)
        self.assertNotIn("receives standard input (a pipe, a < redirection, a here-document, "
                         "a here-string or a <( ) process substitution) or in a shell", residual)
        for phrase in ("every command inside a >( ) process substitution",
                       "of a group or compound a pipe feeds",
                       "of a level in which a group, a compound or an exec of "
                       "redirections is given a < redirection (``exec <`` included)",
                       "inside a substitution written in a fed command",
                       "in the body of a function a fed command calls"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, residual)

    def test_stdin_refusal_examples_are_marked_refused(self):
        # The examples after "unless its only feed is a < redirection from a named file, as
        # below" are refused; they are not examples of that exception.
        stdin = load(".claude/hooks/block-stdin-interpreter.py", "_pass_stdin_examples")
        for command in ("bash 00<<<'echo hi'", "cat x | { cat; bash; }",
                        "cat /abs/a | diff <(bash) /abs/b", "cat x | tee >(python3)"):
            with self.subTest(command=command):
                self.assertIsNotNone(stdin.decide(command))
        self.assertIsNone(stdin.decide("bash < /abs/run.sh"))
        self.assertIn("from a named file, as below (refused: ``bash 00<<<'echo hi'``",
                      guide_table())

    def test_deny_by_default_docstring_points_to_the_full_lists(self):
        # Its consumer list and its refusal tests are those of the module docstring, not
        # the shorter lists it once gave as complete.
        stdin = load(".claude/hooks/block-stdin-interpreter.py", "_pass_stdin_dbd")
        rule = stdin._deny_by_default
        for command in ("exec < /abs/f; $SHELL", "f() { $SHELL; }; cat x | f",
                        "cat x | a[0]=1 cat", "cat x | (( $(true) ))", "cat x | (( 1 )) cat",
                        "cat x | python3", "cat x | eval '$SHELL'"):
            with self.subTest(command=command, verdict="refuse"):
                self.assertIsNotNone(rule(command))
        for command in ("cat x | grep y", "while read -r l; do bash; done < /abs/list",
                        "cat x | (( 1 ))"):
            with self.subTest(command=command, verdict="allow"):
                self.assertIsNone(rule(command))
        # The docstring points to row S11, which holds the full lists.
        doc = self.flat(rule.__doc__)
        self.assertNotIn("The command that receives a feed (a consumer) is the command after "
                         "a pipe", doc)
        self.assertNotIn("an assignment before it has a subscript", doc)
        self.assertIn("(_check_consumer) and the lines refused because their consumers cannot "
                      "be located: row S11 of the command-text hooks guide.", doc)
        s11 = " ".join(GuaranteeTableTests.rows()["S11"][3].replace("\\|", "|").split())
        for phrase in ("every command of a level in which a group, a compound or an exec of "
                       "redirections is given a < redirection",
                       "A command word that names a function the line defines is read through "
                       "that function's body",
                       "an assignment before it has a subscript",
                       "it is an arithmetic command that names a listed interpreter, holds a $( "
                       "or backtick substitution or has a further word"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, s11)

    def test_verifier_command_position_comment_names_the_runner(self):
        pipes = load(".claude/hooks/block-verification-pipes.py", "_pass_pipes_position")
        tool = ".claude/skills/corpus-management/tools/run_all_audits.sh"
        for command in ("timeout 600 " + tool + " | tail -5",
                        "A=1 timeout 600 B=2 python3 " + tool + " | tail -5",
                        "env A=1 bash " + tool + " | head"):
            with self.subTest(command=command):
                self.assertTrue(pipes.piped_verifier(command))
        self.assertFalse(pipes.piped_verifier("grep -n X " + tool + " | head"))
        text = self.flat(re.sub(r"\n[ \t]*# ?", "\n", (HOOKS / "block-verification-pipes.py")
                                .read_text(encoding="utf-8")))
        self.assertNotIn("an interpreter (python3 [-m] / bash / sh / env)", text)
        # The comment names python as well as python3.
        self.assertNotIn("an interpreter (python3 [-m] / bash / sh)", text)
        self.assertIn("optionally preceded by env assignments, a runner (timeout <duration> "
                      "or env) and assignments after it, an interpreter (python or python3 "
                      "[-m] / bash / sh), and a path prefix.", text)
        self.assertTrue(pipes.piped_verifier("python -m " + tool + " | tail -5"))

    def test_guard_block_names_the_hooks_it_describes(self):
        for name in NAMES:
            source = (HOOKS / (name + ".py")).read_text(encoding="utf-8")
            with self.subTest(hook=name):
                self.assertEqual("if _fc_other_tool(payload)" in source,
                                 name in CHECK_TOOL_NAME)
                self.assertEqual("\ndef _load_sibling(" in source, name in self.LOADERS)
                text = self.flat(re.sub(r"\n[ \t]*# ?", "\n", source))
                self.assertNotIn("True for a call to a tool other than Bash, which the hook "
                                 "allows", text)
                # The docstring points to rows F5 and F14 for which hooks call it.
                self.assertNotIn("Only the hooks that call this (block-bulk-git-add, "
                                 "block-stdin-interpreter and block-unbumped-version-commit) "
                                 "allow such a call; the other two never call it.", text)
                self.assertIn("Which hooks call this, and what each does with the result: "
                              "rows F5 and F14 of the table in the command-text hooks guide.",
                              text)
                self.assertIn("In a hook without _load_sibling it is never True.", text)
                self.assertIn("rows F1 to F15 of the table in", text)
        self.assertIn("passed on unchanged, not in the internal-error form of row F3.",
                      guide_table())
        stdin = load(".claude/hooks/block-stdin-interpreter.py", "_pass_stdin_guard")
        self.assertFalse(stdin._fc_isolation_refusal(SystemExit(2)))
        self.assertFalse(stdin._fc_other_tool({"tool_name": "Bash"}))
        self.assertTrue(stdin._fc_other_tool({"tool_name": "Read"}))

    def test_unbumped_eligibility_states_generated_and_double_bom(self):
        source = (HOOKS / "block-unbumped-version-commit.py").read_text(encoding="utf-8")
        self.assertIn("if p in GENERATED:\n                    continue", source)
        self.assertIn("or ftext.startswith(BOM * 2):\n                    versioned.add(p)",
                      source)
        hook = load(".claude/hooks/block-unbumped-version-commit.py", "_pass_unbumped_doc")
        self.assertTrue(hook.GENERATED)
        doc = guide_table()
        self.assertIn("other than a generated artefact (GENERATED: regenerated, never "
                      "hand-bumped)", doc)
        self.assertIn("or begins with two UTF-8 BOMs (malformed, so it is selected and its "
                      "commit judged)", doc)

    def test_hook_state_reader_states_its_errors(self):
        state = load(".claude/hooks/_hook_state.py", "_pass_hook_state")
        record = {"cmd": "x", "hook": "h", "ts": 1}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.jsonl"
            with mock.patch.dict(os.environ, {"HOOK_STATE_FILE": str(path)}):
                self.assertEqual(state._read_records(strict=True), [])
                path.write_text("not json\n[1]\n" + json.dumps(record) + "\n", encoding="utf-8")
                for strict in (False, True):
                    with self.subTest(corrupt=True, strict=strict):
                        self.assertEqual(state._read_records(strict=strict), [record])
                path.write_text("[" * 200000 + "\n", encoding="utf-8")
                for strict in (False, True):
                    with self.subTest(deep=True, strict=strict):
                        with self.assertRaises(RecursionError):
                            state._read_records(strict=strict)
                self.assertIsNone(state.find_recent_block("x"))
                self.assertEqual(state.consecutive_block_count(), 0)
                with self.assertRaises(RecursionError):
                    state.find_recent_block("x", strict=True)
                path.unlink()
                path.mkdir()
                self.assertEqual(state._read_records(), [])
                with self.assertRaises(OSError):
                    state._read_records(strict=True)
        doc = self.flat(state._read_records.__doc__)
        self.assertNotIn("Empty on any error", doc)
        self.assertIn("A corrupt line (one json.loads rejects with a ValueError) and a line "
                      "that is not a JSON object are skipped and the rest kept, with or "
                      "without strict.", doc)
        self.assertIn("raises in both modes", doc)

    def test_hookutil_states_which_non_shell_bodies_are_stripped(self):
        util = load(".claude/hooks/_hookutil.py", "_pass_hookutil")
        self.assertNotIn("PAYLOAD", util.strip_heredocs("python3 <<'EOF'\nPAYLOAD\nEOF"))
        self.assertIn("PAYLOAD", util.strip_heredocs("python3 <<EOF\nPAYLOAD\nEOF"))
        text = self.flat(re.sub(r"\n[ \t]*# ?", "\n",
                                (HOOKS / "_hookutil.py").read_text(encoding="utf-8")))
        self.assertNotIn("shell command. Those bodies are stripped. RESIDUE", text)
        self.assertIn("Such a body is stripped when its delimiter is quoted and no reading "
                      "of its line's command word", text)

    def test_guide_and_gate_111_statements(self):
        bulk = load(".claude/hooks/block-bulk-git-add.py", "_pass_bulk_guide")
        source = (HOOKS / "block-bulk-git-add.py").read_text(encoding="utf-8")
        self.assertNotIn("command_word", source)
        self.assertIn("sweep flag", bulk.refusal("time -x/" + G + " add -A"))
        self.assertIn("reads the answers", bulk.refusal("cat > m <<'EOF'\n" + G
                                                        + " add -p\nEOF"))
        self.assertIn("cannot read with certainty", bulk.refusal("cat <<NOEND\n$x add -A"))
        self.assertIsNone(bulk.refusal("cat <<NOEND\necho hi"))
        lint = load(".claude/skills/corpus-management/tools/lint-hooks-syntax.py",
                    "_pass_gate_111")
        self.assertFalse(lint.offers_self_test(HOOKS / "_hook_state.py"))
        self.assertTrue(lint.offers_self_test(HOOKS / "block-bulk-git-add.py"))
        lint_source = GATE_111.read_text(encoding="utf-8")
        self.assertIn("stdin=subprocess.DEVNULL", lint_source)
        self.assertNotIn("stdin closed", self.flat(lint.__doc__))
        self.assertIn("stdin read from /dev/null", self.flat(lint.__doc__))
        guide = self.read(GUIDE)
        for gone in ("The bulk-add parser already detects some literal Git commands",
                     "does not separately reject dynamic program prefixes",
                     "Gate 111 compiles and self-tests every hook",
                     "feeds its heredoc to `bash` and `time -x/git add -A` is refused"):
            with self.subTest(gone=gone):
                self.assertNotIn(gone, guide)
        for phrase in ("The bulk-add hook's text test reads a heredoc body as text",
                       "a filled word, which the shell could turn into Git.",
                       "The bulk-add hook decides nothing by the helper's command word",
                       "runs the self-test of each one that offers `--self-test`"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, guide)

    def test_module_docstring_states_the_text_test(self):
        bulk = load(".claude/hooks/block-bulk-git-add.py", "_pass_bulk_module_doc")
        for command in ("timeout -s KILL 5 " + G + " add -A", "sudo -u root " + G + " add -A",
                        G + " add -A  # stage it all, it's fine"):
            with self.subTest(command=command):
                self.assertIsNotNone(bulk.refusal(command))
        doc = guide_table()
        self.assertNotIn("reads a wrapper option's value as its value", doc)
        self.assertNotIn("is read again, so it no longer hides a sweep", doc)
        self.assertIn("The hook decides what is a sweep by a text test over the raw command "
                      "text. It reads no command structure for that", doc)

class CopiedNotesDocstringTests(unittest.TestCase):
    """The version-bump hook's docstring promised that a signal
    for the hook prints nothing the hook printed before. What the output holds when the
    supervisor fails after it copied an allowed decision's output is stated in rows U9 and
    F13 of the guide table
    (AcceptancePointTests.test_error_after_copied_output_ends_with_the_one_line)."""

    def test_version_bump_docstring_states_the_copied_notes_case(self):
        text = guide_table()
        self.assertIn("When the supervisor fails after it copied an allowed decision's output, "
                      "the NOTE lines are printed and the one line ends the output (row F13).",
                      text)
        self.assertNotIn("and nothing it printed before: a malformed payload", text)


# A supervisor run inside a harness that can inject a signal at a chosen point: the
# harness runs the hook as __main__ (runpy), so the guard is the supervisor in this
# process, and its decision process is the unmodified hook file.
HARNESS = """import atexit, os, runpy, signal, subprocess, sys, _signal
hook = sys.argv.pop(1)
mode = os.environ["LATE_MODE"]
late = getattr(signal, os.environ.get("LATE_SIGNAL", "SIGTERM"))
def send():
    os.kill(os.getpid(), late)
if mode == "exit":
    real_exit = os._exit
    def late_exit(code):
        send()
        real_exit(code)
    os._exit = late_exit
    atexit.register(send)
elif mode == "unblock":
    real_mask = _signal.pthread_sigmask
    def late_mask(how, mask):
        if how == _signal.SIG_SETMASK and not set(mask):
            send()
        return real_mask(how, mask)
    _signal.pthread_sigmask = late_mask
elif mode == "copy":
    real_communicate = subprocess.Popen.communicate
    def noted(self, *args, **kwargs):
        out, err = real_communicate(self, *args, **kwargs)
        return out + b"OUT NOTE (fixture)\\n", err + b"ERR NOTE (fixture, no newline)"
    subprocess.Popen.communicate = noted
    real_write = os.write
    def late_write(fd, data):
        n = real_write(fd, data)
        if fd == 2 and b"ERR NOTE" in data:
            send()
        return n
    os.write = late_write
runpy.run_path(hook, run_name="__main__")
"""


class AcceptancePointTests(unittest.TestCase):
    """Two review findings. First: a signal for the supervisor after its
    last pending-signal check, during Python's exit, was left blocked and the supervisor
    exited 0. A fix moved the exit 0 into _fc_accept (row F1 of the guide table), which
    restores each refusing signal's default action, checks, unblocks and exits at once;
    what a signal that arrives later does is stated in row F8 of the guide table. Second:
    the earlier supervisor appended the one line to a last line of copied output that had no newline;
    what the supervisor writes now is stated in row F13 of the guide table."""

    NAME = "block-bulk-git-add"

    def _run(self, mode, late="SIGTERM", command=None, name=None):
        name = name or self.NAME
        with tempfile.TemporaryDirectory(prefix="late-signal-") as tmp:
            harness = Path(tmp) / "harness.py"
            harness.write_text(HARNESS, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-I", str(harness), str(HOOKS / (name + ".py"))],
                cwd=str(ROOT), input=json.dumps(bash(command or G + " add a.md")),
                env=hook_env(LATE_MODE=mode, LATE_SIGNAL=late), capture_output=True,
                text=True, timeout=60)

    def test_harness_alone_still_allows(self):
        # Sibling: the harness without an injection does not move the verdict.
        r = self._run("none")
        self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))
        r = self._run("none", command=G + " add -A")
        self.assertEqual(r.returncode, 2, r.stderr)

    def test_signal_at_the_exit_never_leaves_with_exit_0(self):
        # The signal is sent from os._exit (the exit used now) and from an atexit handler
        # (the earlier exit, through SystemExit and Python's shutdown).
        for name in NAMES:
            with self.subTest(hook=name):
                r = self._run("exit", name=name, command="echo fresh-late-signal")
                self.assertEqual(r.returncode, -signal.SIGTERM, r.stdout + r.stderr)

    def test_signal_while_unblocking_never_leaves_with_exit_0(self):
        r = self._run("unblock")
        self.assertEqual(r.returncode, -signal.SIGTERM, r.stdout + r.stderr)

    def test_signals_that_change_nothing_still_allow_at_the_exit(self):
        for late in ("SIGWINCH", "SIGCHLD", "SIGURG", "SIGPIPE"):
            with self.subTest(signal=late):
                r = self._run("exit", late=late)
                self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))

    def test_error_after_copied_output_ends_with_the_one_line(self):
        r = self._run("copy")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        line = (refusal_prefix(self.NAME)
                + "InterruptedError: signal SIGTERM before the verdict")
        self.assertEqual(r.stderr, "ERR NOTE (fixture, no newline)\n" + line + "\n")
        self.assertEqual(r.stderr.splitlines()[-1], line)
        self.assertEqual(r.stdout, "OUT NOTE (fixture)\n")


class SignalResidualTests(unittest.TestCase):
    """Signals 32 and 33 are never blocked (glibc reserves them,
    and signal.valid_signals() leaves them out), so either one ends the supervisor by
    that signal; no residual list named them. Every signal the platform can deliver to a
    waiting supervisor is sent here, and each must end as row F6, F7 or F9 of the guide
    table states; the guide states the residual and its reason."""

    HARMLESS = {"SIGCHLD", "SIGCONT", "SIGURG", "SIGWINCH", "SIGPIPE", "SIGXFSZ"}

    @staticmethod
    def _name(signum):
        try:
            return signal.Signals(signum).name
        except ValueError:
            return "signal number " + str(signum)

    @unittest.skipUnless(Path("/proc/self/status").exists() and hasattr(signal, "SIGRTMAX"),
                         "needs /proc and real-time signals")
    def test_every_signal_refuses_changes_nothing_or_is_a_stated_residual(self):
        residual = {signal.SIGKILL, signal.SIGSTOP} | (set(range(1, signal.SIGRTMAX + 1))
                                                         - set(signal.valid_signals()))
        self.assertTrue({32, 33} <= residual or sys.platform != "linux", residual)
        helper = PositiveAllowTests()
        name = "block-bulk-git-add"
        for signum in range(1, signal.SIGRTMAX + 1):
            if signum == signal.SIGSTOP:
                continue                            # stops the process: a stated residual
            label = self._name(signum)
            with self.subTest(signal=label):
                proc = helper._start(name)
                try:
                    helper._wait_for_mask(proc)
                    os.kill(proc.pid, signum)
                    rc, text = helper._finish(proc, G + " add a.md")
                finally:
                    proc.kill()
                    proc.wait()
                if signum in residual:
                    self.assertEqual((rc, text), (-signum, ""))
                elif label in self.HARMLESS:
                    self.assertEqual((rc, text), (0, ""))
                else:
                    self.assertEqual(rc, 2, text)
                    self.assertEqual(text, refusal_prefix(name) + "InterruptedError: signal "
                                     + label + " before the verdict\n")

    def test_the_residual_and_its_reason_are_stated(self):
        guide = guide_table()
        self.assertIn("signals 32 and 33, which glibc reserves for its threads, so "
                      "`signal.valid_signals()` leaves them out and neither "
                      "`signal.pthread_sigmask` nor `signal.signal` can block or handle them, "
                      "and either ends the supervisor by that signal;", guide)
        self.assertIn("A stop signal (`SIGTSTP`, `SIGTTIN` or `SIGTTOU`) that arrives after "
                      "the check pauses the exit 0 until the process is continued", guide)
        for name in NAMES:
            with self.subTest(hook=name):
                text = " ".join(line.lstrip("# ") for line in (HOOKS / (name + ".py"))
                                .read_text(encoding="utf-8").splitlines())
                self.assertIn("rows F1 to F15 of the table in", text)
                self.assertNotIn("blocks every signal that can be blocked", text)


class StrictStateReaderTests(unittest.TestCase):
    """The repeated-failure hook checked only that
    the state file could be read, and _hook_state's readers still returned any later error
    as no record, so the hook allowed; the helper's docstring still said a broken state
    file never blocks. The hook now calls the readers with strict=True; what each case then
    does is stated in row R3 of the guide table."""

    NAME = "block-repeated-tool-failure"
    DEEP = "[" * 200000 + "]" * 200000

    def _state(self, tmp, *lines):
        state = Path(tmp) / "recent-blocks.jsonl"
        state.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
        return state

    def test_error_inside_a_reader_after_the_file_is_read_refuses(self):
        with tempfile.TemporaryDirectory(prefix="strict-state-") as tmp:
            record = json.dumps({"cmd": "echo other", "hook": "x", "ts": int(time.time())})
            state = self._state(tmp, record, self.DEEP)
            r = run_hook(HOOKS / (self.NAME + ".py"), bash("echo fresh-command"),
                         env=hook_env(HOOK_STATE_FILE=str(state)))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(r.stderr.startswith(refusal_prefix(self.NAME) + "RecursionError"),
                        r.stderr)
        self.assertEqual(len(r.stderr.splitlines()), 1, r.stderr)

    def test_readers(self):
        state_helper = load(".claude/hooks/_hook_state.py", "_hook_state_strict")
        with tempfile.TemporaryDirectory(prefix="strict-state-") as tmp:
            deep = self._state(tmp, self.DEEP)
            corrupt = Path(tmp) / "corrupt.jsonl"
            corrupt.write_text("this is not json\n{also not\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"HOOK_STATE_FILE": str(deep)}):
                # The default stays failure-tolerant, for the recording hooks.
                self.assertIsNone(state_helper.find_recent_block("echo x"))
                self.assertEqual(state_helper.consecutive_block_count(), 0)
                with self.assertRaises(RecursionError):
                    state_helper.find_recent_block("echo x", strict=True)
                with self.assertRaises(RecursionError):
                    state_helper.consecutive_block_count(strict=True)
            for path in (Path(tmp) / "missing.jsonl", corrupt):
                with self.subTest(state=path.name), \
                        mock.patch.dict(os.environ, {"HOOK_STATE_FILE": str(path)}):
                    self.assertIsNone(state_helper.find_recent_block("echo x", strict=True))
                    self.assertEqual(state_helper.consecutive_block_count(strict=True), 0)
            with mock.patch.dict(os.environ, {"HOOK_STATE_FILE": str(Path(tmp))}):
                with self.assertRaises(IsADirectoryError):
                    state_helper.find_recent_block("echo x", strict=True)

    def test_repeat_block_still_found(self):
        # Sibling: a genuine repeat still refuses with the hook's own message.
        with tempfile.TemporaryDirectory(prefix="strict-state-") as tmp:
            record = json.dumps({"cmd": "echo repeat-me", "hook": "verification-pipes",
                                 "ts": int(time.time())})
            state = self._state(tmp, "{not json", record)
            r = run_hook(HOOKS / (self.NAME + ".py"), bash("echo repeat-me"),
                         env=hook_env(HOOK_STATE_FILE=str(state)))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertTrue(r.stderr.startswith("BLOCKED (repeated-tool-failure): REPEAT-BLOCK"),
                        r.stderr)

    def test_helper_docstring_states_the_strict_readers(self):
        text = " ".join((HOOKS / "_hook_state.py").read_text(encoding="utf-8").split())
        self.assertNotIn("NEVER blocks a real command", text)
        self.assertIn("`block-repeated-tool-failure.py` passes strict=True to both; what it "
                      "then refuses: rows R3 and R4 of the table in the command-text hooks "
                      "guide.", text)
        hook = " ".join((HOOKS / (self.NAME + ".py")).read_text(encoding="utf-8").split())
        self.assertNotIn("so the hook allows in those cases (a stated residual)", hook)


class StatementScopeTests(unittest.TestCase):
    """The review findings on the DocstringPassTests pass (nine in all),
    each a statement that said more or less than its code, and the statements of the same
    kind (every, any, all, always, never about what the code refuses or allows) that a
    search of the same files found. Each test checks the behaviour and the corrected text,
    so it fails on the earlier text; test_subject_read_error_refuses also fails on the
    earlier code, the one code fix: _hook_state.subject_from_payload read an error as an
    empty subject, so the repeated-failure hook allowed."""

    REPEATED = HOOKS / "block-repeated-tool-failure.py"

    @staticmethod
    def flat(text):
        return " ".join(text.split())

    def code_text(self, path):
        """The file's text with each comment marker dropped, flattened."""
        return self.flat(re.sub(r"\n[ \t]*# ?", "\n", path.read_text(encoding="utf-8")))

    def test_glob_name_residual_names_the_level_feeds_it_reads(self):
        # A plain command given a < feeds only itself; a group, a compound or an
        # exec of redirections given a < feeds every command of its level.
        stdin = load(".claude/hooks/block-stdin-interpreter.py", "_scope_stdin_level_feeds")
        self.assertIsNone(stdin.decide("bash -c 'cat < /abs/f; /usr/bin/pyth?n3'"))
        for command in ("bash -c '{ true; } < /abs/f; /usr/bin/pyth?n3'",
                        "bash -c 'while false; do :; done < /abs/f; /usr/bin/pyth?n3'",
                        "bash -c 'exec < /abs/f; /usr/bin/pyth?n3'"):
            with self.subTest(command=command):
                self.assertIsNotNone(stdin.decide(command))
        text = guide_table()
        residual = text[text.index("* a name built by a glob inside a -c string"):
                        text.index("* an env -S value inside a -c string")]
        self.assertNotIn("of a level given a < redirection", residual)
        self.assertIn("of a level in which a group, a compound or an exec of redirections is "
                      "given a < redirection (``exec <`` included)", residual)

    def test_bulk_add_command_with_no_git_word_needs_a_filled_word(self):
        # With no git word, the token rule needs a filled word as well.
        bulk = load(".claude/hooks/block-bulk-git-add.py", "_scope_bulk_filled_word")
        self.assertIsNone(bulk.refusal("ls -la && echo commit"))
        self.assertIsNotNone(bulk.refusal("ls -la *.md && echo commit"))
        doc = guide_table()
        self.assertNotIn("a command with no git in it refuses when it holds add, stage or "
                         "commit and a sweep token", doc)
        self.assertIn("a command with no git in it refuses when it holds a filled word, add, "
                      "stage or commit, and a sweep token (``ls -la *.md && echo commit``); "
                      "with no filled word it passes (``ls -la && echo commit``).", doc)


    def test_hookutil_states_which_quoted_bodies_are_kept(self):
        # A quoted body is kept when any reading of its line's command word is a
        # shell, whatever program the heredoc is fed to.
        util = load(".claude/hooks/_hookutil.py", "_scope_util_quoted_bodies")
        for command in ("bash -c true; python3 <<'EOF'\nPAYLOAD\nEOF",
                        "sudo -u bash cat > f <<'EOF'\nPAYLOAD\nEOF"):
            with self.subTest(command=command):
                self.assertIn("PAYLOAD", util.strip_heredocs(command))
        self.assertNotIn("PAYLOAD", util.strip_heredocs("python3 <<'EOF'\nPAYLOAD\nEOF"))
        text = self.code_text(HOOKS / "_hookutil.py")
        self.assertNotIn("Those bodies are stripped when the delimiter is quoted;", text)
        self.assertIn("Such a body is stripped when its delimiter is quoted and no reading of "
                      "its line's command word (command_words, which reads the first command "
                      "of the line) is in SHELL_INTERPRETERS;", text)

    @unittest.skipUnless(Path("/proc/self/status").exists(), "needs /proc to see the mask")
    def test_a_signal_the_hook_was_started_with_ignored_changes_nothing(self):
        # A signal ignored at launch stays SIG_IGN in the supervisor, so it is not
        # one that refuses; the same signal not ignored refuses.
        helper = PositiveAllowTests()

        def ignore():
            signal.signal(signal.SIGINT, signal.SIG_IGN)
            signal.signal(signal.SIGHUP, signal.SIG_IGN)

        for signum, ignored in ((signal.SIGINT, True), (signal.SIGHUP, True),
                                (signal.SIGINT, False)):
            with self.subTest(signal=signal.Signals(signum).name, ignored=ignored):
                proc = subprocess.Popen(
                    [sys.executable, "-I", str(HOOKS / "block-bulk-git-add.py")],
                    cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE, env=hook_env(),
                    preexec_fn=ignore if ignored else None)
                try:
                    helper._wait_for_mask(proc)
                    os.kill(proc.pid, signum)
                    rc, text = helper._finish(proc, G + " add a.md")
                finally:
                    proc.kill()
                    proc.wait()
                if ignored:
                    self.assertEqual((rc, text), (0, ""))
                else:
                    self.assertEqual(rc, 2, text)
        for name in NAMES:
            with self.subTest(hook=name):
                text = self.code_text(HOOKS / (name + ".py"))
                self.assertIn("rows F1 to F15 of the table in", text)
                self.assertNotIn("the deadline; a signal for the supervisor; or an error", text)
        guide = self.flat(GUIDE.read_text(encoding="utf-8"))
        self.assertIn("and any signal the hook was started with ignored (`nohup` ignores "
                      "`SIGHUP`, for example).", guide)

    def test_command_index_may_step_past_the_end(self):
        # A value option at the end of the tokens steps past len(tokens).
        util = load(".claude/hooks/_hookutil.py", "_scope_util_index_past_end")
        for tokens in (["sudo", "--user"], ["sudo", "-u"]):
            with self.subTest(tokens=tokens):
                self.assertEqual(util.command_index(tokens), 3)
        self.assertEqual(util.command_word("sudo -u"), "")
        self.assertEqual(util.command_index(["sudo"]), 1)
        doc = self.flat(util.command_index.__doc__)
        self.assertNotIn("or len(tokens) if there is none", doc)
        self.assertIn("when there is none, an index of len(tokens) or more", doc)

    def test_added_program_bodies_lets_other_errors_through(self):
        # Only UnreadableCommand is caught.
        util = load(".claude/hooks/_hookutil.py", "_scope_util_other_errors")
        self.assertEqual(util.added_program_bodies(
            "sudo -u root bash <<'EOF'\nA\nEOF\ncat <<'NOEND'\nB"), ["A"])
        with mock.patch.object(util, "command_words", side_effect=RuntimeError("injected")):
            with self.assertRaises(RuntimeError):
                util.added_program_bodies("sudo -u root bash <<'EOF'\nA\nEOF")
        doc = self.flat(util.added_program_bodies.__doc__)
        self.assertNotIn("Never raises", doc)
        self.assertIn("Any other exception from the reading propagates.", doc)

    def test_guide_states_what_a_corrupt_state_line_does(self):
        # A corrupt line is skipped; a matching record elsewhere still refuses.
        record = json.dumps({"cmd": "echo repeat-me", "hook": "verification-pipes",
                             "ts": int(time.time())})
        with tempfile.TemporaryDirectory(prefix="scope-state-") as tmp:
            state = Path(tmp) / "recent-blocks.jsonl"
            state.write_text("{not json\n" + record + "\n", encoding="utf-8")
            env = hook_env(HOOK_STATE_FILE=str(state))
            refused = run_hook(self.REPEATED, bash("echo repeat-me"), env=env)
            allowed = run_hook(self.REPEATED, bash("echo something-else"), env=env)
        self.assertEqual(refused.returncode, 2, refused.stderr)
        self.assertTrue(refused.stderr.startswith("BLOCKED (repeated-tool-failure): "
                                                  "REPEAT-BLOCK"), refused.stderr)
        self.assertEqual((allowed.returncode, allowed.stdout + allowed.stderr), (0, ""))
        guide = self.flat(GUIDE.read_text(encoding="utf-8"))
        self.assertNotIn("and a corrupt line in it, as holding no record, so the "
                         "repeated-failure hook allows in those cases.", guide)
        self.assertIn("A corrupt line (one `json.loads` rejects) is skipped and the records on "
                      "the other lines are kept, so the hook decides by those records: one that "
                      "matches the command still refuses it.", guide)

    def test_guard_states_what_the_deadline_bounds(self):
        # The deadline is the timeout of child.communicate only; the copy of the
        # child's output comes after it, outside the deadline.
        for name in NAMES:
            with self.subTest(hook=name):
                source = (HOOKS / (name + ".py")).read_text(encoding="utf-8")
                self.assertEqual(source.count("timeout=_FC_DEADLINE_SECONDS"), 1)
                wait = source.index("child.communicate(timeout=_FC_DEADLINE_SECONDS)")
                self.assertLess(wait, source.index("_fc_write(1, out)"))
                text = self.code_text(HOOKS / (name + ".py"))
                self.assertNotIn("and a host timeout shorter than the deadline. The block", text)
        self.assertIn("The deadline bounds only that wait: the supervisor's own start, the "
                      "start of the decision process, the copying of its output and the write "
                      "of the refusal line fall outside it", guide_table())

    def test_module_summary_states_what_the_hooks_do(self):
        # The two hooks that read no tool name read another tool's payload, and a
        # signal that does not refuse changes nothing.
        with tempfile.TemporaryDirectory(prefix="scope-tool-") as tmp:
            state = Path(tmp) / "recent-blocks.jsonl"
            state.write_text(json.dumps({"cmd": "q\nh", "hook": "x", "ts": int(time.time())})
                             + "\n", encoding="utf-8")
            env = hook_env(HOOK_STATE_FILE=str(state))
            ask = {"tool_name": "AskUserQuestion",
                   "tool_input": {"questions": [{"question": "q", "header": "h"}]}}
            r = run_hook(self.REPEATED, ask, env=env)
            self.assertEqual(r.returncode, 2, r.stderr)
            tool = ".claude/skills/corpus-management/tools/run_all_audits.sh | tail -5"
            read = {"tool_name": "Read", "tool_input": {"command": tool}}
            r = run_hook(HOOKS / "block-verification-pipes.py", read, env=env)
            self.assertEqual(r.returncode, 2, r.stderr)
            for name in CHECK_TOOL_NAME:
                with self.subTest(hook=name):
                    r = run_hook(HOOKS / (name + ".py"), {"tool_name": "Read", "tool_input":
                                                          {"command": G + " add -A | tail"}},
                                 env=env)
                    self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))
        doc = self.flat(__doc__)
        self.assertNotIn("and no signal reached the hook; every other ending refuses", doc)
        self.assertNotIn("A call to another tool still allows.", doc)
        self.assertIn("this module does not restate it", doc)
        self.assertIn("The repeated-failure and verification-pipe hooks never read `tool_name`: "
                      "they read another tool's payload as they read a Bash call's.",
                      guide_table())

    def test_subject_read_error_refuses(self):
        # The search's code fix: an error reading the subject refused nothing.
        with tempfile.TemporaryDirectory(prefix="scope-subject-") as tmp:
            env = hook_env(HOOK_STATE_FILE=str(Path(tmp) / "recent-blocks.jsonl"))
            for payload in ({"tool_name": "Bash", "tool_input": {"questions": 5}},
                            {"tool_name": "AskUserQuestion", "tool_input": {}, "toolInput": 5}):
                with self.subTest(payload=payload):
                    r = run_hook(self.REPEATED, payload, env=env)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertTrue(r.stderr.startswith(
                        refusal_prefix("block-repeated-tool-failure")), r.stderr)
                    self.assertEqual(len(r.stderr.splitlines()), 1, r.stderr)
            # Siblings whose verdict must not move.
            for payload in (bash("echo hi"),
                            {"tool_name": "AskUserQuestion", "tool_input": {"questions": "q"}},
                            {"tool_name": "AskUserQuestion", "tool_input":
                             {"questions": [{"question": "q", "header": "h"}]}}):
                with self.subTest(payload=payload):
                    r = run_hook(self.REPEATED, payload, env=env)
                    self.assertEqual((r.returncode, r.stdout + r.stderr), (0, ""))
        state = load(".claude/hooks/_hook_state.py", "_scope_hook_state")
        self.assertEqual(state.subject_from_payload({"tool_input": {"questions": 5}}), "")
        with self.assertRaises(TypeError):
            state.subject_from_payload({"tool_input": {"questions": 5}}, strict=True)
        self.assertIn("subject_from_payload(payload, strict=True)",
                      self.REPEATED.read_text(encoding="utf-8"))

    def test_pipe_hook_states_where_it_reads_a_verifier(self):
        # Search: the docstring said it blocks any command that pipes a verifier into a
        # filter; it reads the verifier at command position only.
        pipes = load(".claude/hooks/block-verification-pipes.py", "_scope_pipes")
        for command in ("sudo " + G + " push | tail", "if " + G + " push | tail; then :; fi",
                        "echo y | " + G + " push | tail", "time " + G + " push | tail",
                        "bash -c '" + G + " push | tail'"):
            with self.subTest(command=command, verdict="allow"):
                self.assertFalse(pipes.piped_verifier(command))
        for command in ("env " + G + " push | tail", "timeout 600 " + G + " push | tail",
                        "A=1 " + G + " push | tail", "true && " + G + " push | tail",
                        "x=$(" + G + " push | tail)"):
            with self.subTest(command=command, verdict="refuse"):
                self.assertTrue(pipes.piped_verifier(command))
        doc = self.flat(pipes.__doc__)
        self.assertNotIn("BLOCKS (exit 2, reason on stderr) any command that", doc)
        guide = guide_table()
        self.assertIn("Command position (`COMMAND_POS`):", guide)
        self.assertIn("as a later stage of a pipeline joined by `|` (`echo y | git push | "
                      "tail`), or inside a shell string (`bash -c 'git push | tail'`).", guide)

    def test_other_universal_statements_say_what_the_code_does(self):
        # Search: statements that said a signal for the hook always refuses, that no signal
        # leaves with exit 0, that a hook that hangs refuses, and that every function of
        # _hook_state is failure-tolerant.
        for name in NAMES:
            with self.subTest(hook=name):
                text = self.code_text(HOOKS / (name + ".py"))
                self.assertNotIn("ends the supervisor by that signal and never with exit 0", text)
                self.assertNotIn("so no signal that refuses and arrives before the exit leaves "
                                 "with exit 0.", text)
                self.assertIn("What a signal that arrives after the check does: rows F7 and F8",
                              text)
        guide = guide_table()
        self.assertNotIn("so a hook that hangs refuses", guide)
        self.assertNotIn("so a decision that hangs refuses before any longer host timeout",
                         guide)
        self.assertIn("The hook does not promise to refuse before a longer host timeout ends "
                      "it", guide)
        state = load(".claude/hooks/_hook_state.py", "_scope_state_doc")
        self.assertIn("By default every public function is failure-tolerant", state.__doc__)
        with tempfile.TemporaryDirectory(prefix="scope-deep-") as tmp:
            path = Path(tmp) / "state.jsonl"
            path.write_text("[" * 200000 + "\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"HOOK_STATE_FILE": str(path)}):
                with self.assertRaises(RecursionError):
                    state._read_records()               # private: not failure-tolerant
                self.assertIsNone(state.find_recent_block("x"))
        for cls, phrase in ((FailClosedInternalErrorTests, "what each ending does is stated "
                             "in rows F3, F4, F9 and F12 of the guide table."),
                            (PositiveAllowTests, "what every other ending and a signal for "
                             "the supervisor do is stated in rows F3, F6, F7 and F8 of the "
                             "guide table."),
                            (AcceptancePointTests, "what a signal that arrives later does is "
                             "stated in row F8 of the guide table.")):
            with self.subTest(cls=cls.__name__):
                self.assertIn(phrase, self.flat(cls.__doc__))


class GuaranteeTableTests(unittest.TestCase):
    """The guide's table is the one place that states what each Bash hook
    refuses, under what condition and what it does not cover. Each row cites code lines
    that hold the text it quotes; the hook docstrings, the guard comment and this module's
    summary point to its rows instead of restating them; and the rows that cover the earlier
    review findings say what the code does."""

    CITATION = re.compile(r"`([A-Za-z0-9_.-]+):(\d+)` `([^`]+)`")
    PREFIXES = {"block-bulk-git-add": "B", "block-repeated-tool-failure": "R",
                "block-stdin-interpreter": "S", "block-unbumped-version-commit": "U",
                "block-verification-pipes": "V"}

    @staticmethod
    def flat(text):
        return " ".join(text.split())

    @classmethod
    def rows(cls):
        rows, in_table = {}, False
        for line in GUIDE.read_text(encoding="utf-8").splitlines():
            if line.startswith("| Row | Hook |"):
                in_table = True
                continue
            if in_table:
                if not line.startswith("|"):
                    break
                cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
                if not cells[0].startswith("---"):
                    rows[cells[0]] = cells
        return rows

    def text(self, rid):
        return self.flat(" ".join(self.rows()[rid][2:5])).replace("\\|", "|")

    @staticmethod
    def source(name):
        return ROOT / ".claude" / "settings.json" if name == "settings.json" else HOOKS / name

    def test_each_row_cites_lines_that_hold_the_text_it_quotes(self):
        rows = self.rows()
        self.assertGreater(len(rows), 60)
        for rid, cells in rows.items():
            with self.subTest(row=rid):
                self.assertEqual(len(cells), 6, cells)
                found = self.CITATION.findall(cells[5])
                self.assertTrue(found, cells[5])
                for name, number, excerpt in found:
                    lines = self.source(name).read_text(encoding="utf-8").split("\n")
                    self.assertIn(excerpt, lines[int(number) - 1], (name, number))

    def test_guard_rows_cite_the_line_in_each_hook_they_name(self):
        rows = self.rows()
        loaders = {"block-bulk-git-add.py", "block-repeated-tool-failure.py",
                   "block-verification-pipes.py"}
        tool_name = {name + ".py" for name in CHECK_TOOL_NAME}
        for n in range(1, 16):
            rid = "F" + str(n)
            with self.subTest(row=rid):
                names = {name for name, _n, _e in self.CITATION.findall(rows[rid][5])}
                expected = {"F4": loaders, "F14": tool_name}.get(
                    rid, {name + ".py" for name in NAMES})
                self.assertEqual(names, expected)

    def test_docstrings_guard_and_summary_point_to_rows_that_exist(self):
        rows = self.rows()
        for name, prefix in self.PREFIXES.items():
            with self.subTest(hook=name):
                text = (HOOKS / (name + ".py")).read_text(encoding="utf-8")
                doc = self.flat(ast.get_docstring(ast.parse(text)))
                found = re.search(r"rows (%s)1 to \1(\d+) and the hook-wide rows F1 to F15"
                                  % prefix, doc)
                self.assertIsNotNone(found, doc)
                own = sorted(int(r[1:]) for r in rows if r[0] == prefix)
                self.assertEqual(own, list(range(1, int(found.group(2)) + 1)))
                for word in ("fails CLOSED", "fail closed", "exactly one line", "esidual",
                             "RESIDUAL", "REFUSED", "BLOCKS", "refused", "allows only"):
                    self.assertNotIn(word, doc)
                guard = self.flat(text[text.index("# FAIL-CLOSED GUARD"):
                                       text.index("import _signal as _fc_signal")])
                self.assertIn("rows F1 to F15 of the # table in", guard)
                for phrase in ("never with exit 0", "exactly one line", "Residue"):
                    self.assertNotIn(phrase, guard)
        summary = self.flat(__doc__)
        self.assertIn("this module does not restate it", summary)
        for phrase in ("exactly one line", "changes nothing", "refuses the tool call"):
            self.assertNotIn(phrase, summary)

    def test_rows_cover_the_stop_signal_and_pipe_findings(self):
        # A stop signal after the acceptance check.
        self.assertIn("neither with exit 0 nor with exit 2", self.text("F8"))
        self.assertIn("pauses the exit 0 until the process is continued, and the process "
                      "then exits 0", self.text("F8"))
        # Python, and a stage after |&, are read.
        self.assertIn("an optional `python`, `python3`", self.text("V2"))
        self.assertIn("a stage after `|&` is read", self.text("V2"))
        pipes = load(".claude/hooks/block-verification-pipes.py", "_table_pipes")
        for command, piped in (
                ("python .claude/skills/corpus-management/tools/lint-metadata.py | tail", True),
                ("echo y |& git push | tail", True),
                ("echo y | git push | tail", False),
                ("if git push | tail; then :; fi", False)):
            with self.subTest(command=command):
                self.assertEqual(bool(pipes.piped_verifier(command)), piped)
        # The helper-isolation refusal keeps its own line.
        self.assertIn("not in the internal-error form of row F3", self.text("F4"))
        # Verification-pipes loads its recorder before the decision.
        self.assertIn("main() loads the helper before the decision", self.text("V11"))
        # An allow does not establish that no sweep token was written.
        self.assertIn("An allow does not establish that no sweep token was written",
                      self.text("B9"))
        bulk = load(".claude/hooks/block-bulk-git-add.py", "_table_bulk")
        self.assertIsNone(bulk.refusal(G + " log --all"))
        # The one line is delivered only when standard error can be written.
        self.assertIn("The line of row F3 is delivered only when standard error can be "
                      "written", self.text("F12"))
        # No promise to beat a longer host timeout.
        self.assertIn("The hook does not promise to refuse before a longer host timeout "
                      "ends it", self.text("F11"))
        guide = self.flat(GUIDE.read_text(encoding="utf-8"))
        for phrase in ("never with exit 0", "so a decision that hangs refuses before any "
                       "longer host timeout"):
            self.assertNotIn(phrase, guide)

    def test_rows_cover_the_partial_helper_and_deadline_findings(self):
        # A partial repeated-failure helper refuses only the calls that reach the
        # function it lacks (behaviour: FailClosedInternalErrorTests).
        self.assertIn("A partial helper refuses only a call that reaches a function it lacks.",
                      self.text("R5"))
        self.assertNotIn("Every call, in the one line of row F3, when its `_hook_state` helper "
                         "is missing, broken or partial.", self.text("R5"))
        # SIGSTOP pauses the supervisor; it does not end it.
        self.assertIn("pauses the supervisor until it is continued (`SIGCONT`)", self.text("F9"))
        self.assertIn("a stop only delays the ending", self.text("F9"))
        # The deadline kills the decision process, not what it started.
        self.assertIn("`child.kill()` sends `SIGKILL` to the decision process alone",
                      self.text("F10"))
        # The decision process always runs isolated; the supervisor may not.
        self.assertIn("the supervisor starts the decision process with -I itself",
                      self.text("S15"))
        for name in NAMES:
            with self.subTest(hook=name):
                text = (HOOKS / (name + ".py")).read_text(encoding="utf-8")
                self.assertEqual(text.count("child.kill()"), 1)
                self.assertEqual(text.count('[sys.executable, "-I", _fc_os.path.abspath('
                                            '__file__), _FC_DECIDE,'), 1)

    # Review findings: phrases that stated a guarantee or residue
    # in a function or test-class docstring rather than pointing to a row.
    RESTATED = ("refuses in one line", "refuses it in one line", "every other way out",
                "the only exit 0", "so main() refuses", "so the hook refuses",
                "Residue, stated", "refuses the line in one line", "is refused rather than",
                "the residue the guard states",
                # Later review findings.
                "the fail-closed line every Bash guard hook", "as every Bash guard hook refuses",
                "nothing planted beside", "can never break the caller", "so that hook allows it",
                "that hook allows it", "so a caller that reads it allows")

    def test_function_and_test_class_docstrings_point_to_rows(self):
        sources = ([HOOKS / (name + ".py") for name in NAMES]
                   + [HOOKS / "_hookutil.py", HOOKS / "_hook_state.py", Path(__file__),
                      Path(__file__).with_name("test_linters.py")])
        for path in sources:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    continue
                if path == Path(__file__) and not (isinstance(node, ast.ClassDef)
                                                   and node.name.endswith("Tests")):
                    continue
                doc = self.flat(ast.get_docstring(node) or "")
                for phrase in self.RESTATED:
                    with self.subTest(file=path.name, name=node.name, phrase=phrase):
                        self.assertNotIn(phrase, doc)
        guard = load(".claude/hooks/block-bulk-git-add.py", "_table_guard_docs")
        for func, rows in ((guard.internal_error, "rows F3 and F12"),
                           (guard._fc_supervise, "rows F1 to F15"),
                           (guard._fc_run, "rows F2 to F4 and F12"),
                           (guard._fc_accept, "row F1."),
                           (guard._fc_refusing, "rows F6 and F7")):
            with self.subTest(func=func.__name__):
                self.assertIn(rows, self.flat(func.__doc__))

    # Comments that promised the refusal "in one line", which
    # row F12 says can fail, and comments that stated a guarantee no row held.
    COMMENT_PHRASES = ("fail closed, in one line", "fails closed, in one line",
                       "refuses the command in one line", "refuses in one line",
                       "nothing planted beside", "RESIDUE, stated", "Residue, stated",
                       "still refuses in the real target", "still refuses it.")
    POINTER = re.compile(r"\brows? ([A-Z][0-9]+(?:(?:,? and |, | to )[A-Z][0-9]+)*)")

    @staticmethod
    def comments(text):
        tokens = tokenize.generate_tokens(io.StringIO(text).readline)
        return [" ".join(tok.string.lstrip("#").split()) for tok in tokens
                if tok.type == tokenize.COMMENT]

    def texts(self):
        """(file name, docstring or comment text) for the five hooks, the two helpers and
        this module."""
        for path in ([HOOKS / (name + ".py") for name in NAMES]
                     + [HOOKS / "_hookutil.py", HOOKS / "_hook_state.py", Path(__file__)]):
            text = path.read_text(encoding="utf-8")
            for node in ast.walk(ast.parse(text)):
                if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)):
                    yield path.name, self.flat(ast.get_docstring(node) or "")
            for comment in self.comments(text):
                yield path.name, comment

    def test_comments_point_to_rows_instead_of_restating_them(self):
        for path in ([HOOKS / (name + ".py") for name in NAMES]
                     + [HOOKS / "_hookutil.py", HOOKS / "_hook_state.py"]):
            joined = " ".join(self.comments(path.read_text(encoding="utf-8")))
            for phrase in self.COMMENT_PHRASES:
                with self.subTest(file=path.name, phrase=phrase):
                    self.assertNotIn(phrase, joined)

    def test_every_row_a_docstring_or_comment_names_exists(self):
        rows = self.rows()
        named = 0
        for name, text in self.texts():
            for found in self.POINTER.finditer(text):
                for rid in re.findall(r"[A-Z][0-9]+", found.group(1)):
                    named += 1
                    with self.subTest(file=name, row=rid):
                        self.assertIn(rid, rows)
        self.assertGreater(named, 100)

    def test_rows_cover_the_strict_mode_and_filter_findings(self):
        # _decide_one's refusals with strict False.
        stdin = load(".claude/hooks/block-stdin-interpreter.py", "_table_stdin_strict")
        self.assertIn("the refusals of rows S1 to S7 apply in both modes",
                      self.flat(stdin._decide_one.__doc__))
        for command in ("cat x | a=1 while python3", "cat x | a=1 while b[ 0 ]=2 python3"):
            with self.subTest(command=command):
                self.assertIsNotNone(stdin.decide(command))
        # The text of row F3 no longer says a partial helper ends the decision
        # at load time in every loader hook.
        self.assertNotIn("a missing, broken or partial helper in a hook that loads one at "
                         "load time", self.text("F3"))
        self.assertIn("in the bulk-add hook, a helper without a name it binds at load time; "
                      "a partial helper of the repeated-failure hook is row R5", self.text("F3"))
        # The text of row V1 names every filter and verifier the code holds.
        pipes = load(".claude/hooks/block-verification-pipes.py", "_table_pipes_filters")
        filters = re.fullmatch(r"\(\?:(.*)\)\\b", pipes.FILTERS).group(1).split("|")
        for name in filters + ["run-linter-regression.py", "build-*.py with `--check`"]:
            with self.subTest(name=name):
                self.assertIn(name, self.text("V1"))
        # What row F5 says: its tool_input checks run after row F14's early allow.
        self.assertIn("checked in those three hooks only once row F14 has not allowed the "
                      "call", self.text("F5"))
        self.assertIn('`{"tool_name": "Read", "tool_input": []}` is allowed there',
                      self.text("F5"))
        # The helper-isolation statement is row I1, whose evidence is a test
        # class that exists.
        linters = Path(__file__).with_name("test_linters.py").read_text(encoding="utf-8")
        self.assertIn("class HookSiblingImportIsolationTests(", linters)
        for test in re.findall(r"`(test_[a-z_]+)`", self.text("I1")):
            with self.subTest(test=test):
                self.assertIn("    def " + test + "(self):", linters)
        for name in ("block-bulk-git-add", "block-repeated-tool-failure",
                     "block-verification-pipes"):
            with self.subTest(hook=name):
                doc = self.flat(ast.get_docstring(next(
                    node for node in ast.walk(ast.parse(
                        (HOOKS / (name + ".py")).read_text(encoding="utf-8")))
                    if isinstance(node, ast.FunctionDef) and node.name == "_load_sibling")))
                self.assertIn("row I1 of the table in the command-text hooks guide", doc)
                self.assertNotIn("can execute", doc)


class DateNoteErrorRefusesTests(unittest.TestCase):
    """An error while the version-bump hook works out its date-lag NOTE refuses the commit,
    in the one line of row F3, as every other error in its inspection does (row U6 of the
    guide table). A staged deletion is not read for the NOTE, so deleting a document does
    not raise there."""

    NAME = "block-unbumped-version-commit"

    def _main(self, root, git, stale):
        hook = load(".claude/hooks/" + self.NAME + ".py", "_unbumped_note_error")
        stderr = io.StringIO()
        with mock.patch.object(hook, "commit_target", return_value=""), \
                mock.patch.object(hook, "project_root", return_value=root), \
                mock.patch.object(hook, "git", git), \
                mock.patch.object(hook, "stale_date_after_bump", stale), \
                mock.patch.object(sys, "stdin", io.StringIO(json.dumps(bash(G + " commit -m x")))), \
                contextlib.redirect_stderr(stderr):
            try:
                rc = hook.main()
            except BaseException as exc:
                self.fail("main() did not reach a verdict: it raised " + repr(exc))
        return rc, stderr.getvalue()

    def test_error_in_the_note_refuses(self):
        def broken(*_args):
            raise RuntimeError("note (fixture)")
        with tempfile.TemporaryDirectory(prefix="note-error-") as tmp:
            root = Path(tmp)
            # notes.md carries no Version, so no candidate is selected: before the fix the
            # swallowed error left nothing to inspect and the commit was allowed.
            (root / "notes.md").write_text("body\n", encoding="utf-8")

            def git(_root, *args):
                return "notes.md\n" if "--name-only" in args else ""
            rc, stderr = self._main(root, git, broken)
            self.assertEqual(rc, 2, stderr)
            self.assertEqual(stderr, refusal_prefix(self.NAME) + "RuntimeError: note (fixture)\n")
            # The same error beside a versioned candidate with nothing to bump refuses too.
            (root / "doc.md").write_text("**Version:** 1.0.0\n\nbody\n", encoding="utf-8")

            def git2(_root, *args):
                return "doc.md\nnotes.md\n" if "--name-only" in args else ""
            rc, stderr = self._main(root, git2, broken)
            self.assertEqual(rc, 2, stderr)
            self.assertEqual(stderr, refusal_prefix(self.NAME) + "RuntimeError: note (fixture)\n")

    def test_git_error_in_the_note_refuses(self):
        with tempfile.TemporaryDirectory(prefix="note-git-error-") as tmp:
            root = Path(tmp)
            (root / "notes.md").write_text("body\n", encoding="utf-8")

            def git(_root, *args):
                if args[:1] == ("show",):
                    raise subprocess.CalledProcessError(128, ["git", *args])
                return "notes.md\n" if args[-1] == "--name-only" else ""
            rc, stderr = self._main(root, git, lambda *_a: [])
            self.assertEqual(rc, 2, stderr)
            self.assertTrue(stderr.startswith(refusal_prefix(self.NAME) + "CalledProcessError"),
                            stderr)

    def test_staged_deletion_is_not_read_for_the_note(self):
        """Real git: a commit that deletes documents from the index and stages an
        unversioned one is allowed with no output; git show of a deleted path would fail.
        kept.md is deleted with its working file kept (git rm --cached), so the candidate
        loop reads it and does not look up the deletions; old.md is deleted outright."""
        with tempfile.TemporaryDirectory(prefix="note-deletion-") as tmp:
            root = Path(tmp)
            env = hook_env(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

            def run(*args):
                subprocess.run(["git", "-C", str(root), *args], check=True,
                               capture_output=True, env=env)
            run("init", "-q")
            (root / "old.md").write_text("**Version:** 1.0.0\n\nbody\n", encoding="utf-8")
            # Contents unlike each other, so git reads no deletion and addition as a rename.
            (root / "kept.md").write_text("kept: one file\nof two lines\n", encoding="utf-8")
            run("add", "old.md", "kept.md")
            run("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q",
                "-m", "base")
            (root / "notes.md").write_text("notes\n", encoding="utf-8")
            run("add", "notes.md")
            run("rm", "-q", "--cached", "kept.md")
            hook = load(".claude/hooks/" + self.NAME + ".py", "_unbumped_note_deletion")
            real_git = hook.git
            shows = []

            def git(r, *args):
                if args[:1] == ("show",):
                    shows.append(args[1])
                with mock.patch.dict(os.environ, env, clear=True):
                    return real_git(r, *args)
            for deleted in ("kept.md", "kept.md and old.md"):
                with self.subTest(deleted=deleted):
                    if deleted != "kept.md":
                        run("rm", "-q", "old.md")
                    shows.clear()
                    rc, stderr = self._main(root, git, hook.stale_date_after_bump)
                    self.assertEqual((rc, stderr), (0, ""))
                    self.assertEqual(shows, [":notes.md"])


if __name__ == "__main__":
    unittest.main()
