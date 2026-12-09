#!/usr/bin/env python3
"""Run a shell command string with gh and git replaced by recording stand-ins.

Hook and guard verification sometimes has to confirm how a real shell treats a command string (does bash
join this continuation, does `sh -c` run this). Doing that with a shell-FUNCTION stub is unsafe: a nested
`sh -c` does not inherit bash functions. In the earlier repository, on 2026-09-27, such a check ran a
real `gh pr merge` against the live repository (no effect, the pull request was long merged), and a
previous design there layered environment tricks and name-matching refusals; ordinary shell forms defeat
each of those, so this version leans on an enforcement mechanism bash itself provides:

  1. Restricted bash (`bash --norc --noprofile -r`) runs the command, with PATH set to a read-only directory
     holding only: gh and git stand-ins (isolated Python recorders, not shells, so no function the command
     defines can reach them), wrappers named bash and sh that start restricted bash again without startup
     files, and an audited whitelist of utilities none of which can run another program or write file
     content. Restricted mode forbids changing PATH, SHELL, ENV or BASH_ENV, command names containing a
     slash, `command -p`, `hash -p`, `exec`, `enable -f`, turning restriction off, and output redirection;
     on this host it also passes no exported function to a child. Bash builtins such as `history -w`
     and `fc` can still write into the working directory (its own subdirectory of the temp dir), but
     restricted mode refuses a slash in their file names, so they cannot reach the call log or captured
     output one level up; the PATH directory is read-only; a file written there cannot be run by name or
     sourced out of restriction; and the nested shells skip startup files, so a written .bashrc is inert. A real gh or git is therefore unreachable, including from a nested
     shell or a background child.
  2. The environment is built from scratch, not inherited: PATH, a temporary HOME and gh/XDG config dirs,
     and, as a second layer, an invalid GH_TOKEN, a reserved .invalid GH_HOST and git config off.
  3. Every process in the run's session is killed, and the temp dir removed, when the command ends; a child
     that survived would find PATH naming a removed directory and could run nothing.

LIMITS, stated: output redirection (`>`) is refused, as restricted mode requires, so a command string that
redirects cannot be verified here; the whitelisted utilities refuse any argument containing a slash, so a
command that names a path elsewhere cannot be verified (a utility can still read a file whose name arrives on
stdin, such as wc --files0-from=-, which is reading like `<` below); TMPDIR is not read-only, so bash can put
a large here-doc's short-lived temp file, with content the command chose, in any writable directory; loader
variables (LD_*, GCONV_PATH) are dropped before each wrapper execs the real program, but the wrappers' own
Python starts with them, which matters only if the command can create a shared object, and none of the
whitelisted utilities can; the fc builtin likewise writes a temp file of history lines the command chose to
TMPDIR (or /tmp), which stays if the shell is killed while the editor runs; resource limits (ulimit) are allowed,
so a command can stop a stand-in from recording a call (it exits 1, the call is missing from the report, and no
warning is printed); and a SIGKILL to this tool itself skips cleanup, leaving the session running;
input redirection (`<`, `$(< file)`) is allowed by restricted mode, so a command can read any file the user
can read and print it into the report (reading, not writing: nothing runs or changes); `sh` is emulated by `bash --posix` (dash has no restricted mode), so a
dash-only difference is not observed. This relies on bash's restricted mode and on the whitelist audit; it is not a
kernel sandbox.

Usage:
    python3 .claude/skills/corpus-management/tools/run-shell-stubbed.py [--shell bash|sh|both] [--stub NAME ...] 'COMMAND'
    python3 .claude/skills/corpus-management/tools/run-shell-stubbed.py --self-test

Output: per shell, the exit code, stdout, stderr and each stubbed call as `STUB <name> <argv...>`.
Exit codes: 0 ran (or self-test passed); 1 self-test failed, or an exception left main uncaught, such as
the _Terminated of a SIGTERM or SIGHUP (Python prints its traceback and exits 1; a KeyboardInterrupt of
SIGINT ends the process as Python's default handling does); 2 usage error; 3 containment of the run was
not shown: processes of the run were still alive at the kill deadline, the shell could not be reaped within
the cleanup deadlines, or a /proc stat line could not be parsed, so the run's session could not be read. Any
/proc entry's line counts, a process outside the run's session included, as the session of an entry whose
line cannot be parsed is unknown. Such a line, read in the grace loop before the session kill, in the kill or
in the fallback sweep after it, is settled once that shell's kill and reap have run, and its exit is exit
table row X2: the reports of the shells that finished are printed, then one stderr line naming the /proc
entries, that shell (which has no report) and each later shell. Entries read at more than one of those
points are merged into that line, each named once. The line also states processes of the run the kill
still found alive at its deadline, whichever of those points read the line, and a shell that could not be
reaped. An exception of the run's own, such as the _Terminated of SIGTERM or SIGHUP or the
KeyboardInterrupt of SIGINT, propagating when the line is settled (already when it is read, or raised
after it by the kill, a wait or a group kill of the reap, the temp dir removal or the mask restore, where
a SIGINT blocked during the cleanup is delivered) is exit table row X3: a line of that shell met later is
merged into its note, which replaces the earlier one. A SIGTERM or SIGHUP deferred during the cleanup and
raised once it is done is exit table row X4.
_session_members records each entry as soon as its read returns, before the file is closed and before
the line is parsed, and drops it once the line parses if that scan recorded it (an entry an earlier scan
recorded stays recorded); once that shell's kill and reap have run, a recorded entry is settled as the
kill's entries are. Only an OSError of the open or the read is taken as an exited process (exit table row
X14). An exception of the run's own that interrupts a scan once an entry is recorded (a KeyboardInterrupt
of SIGINT raised while the scan closes that entry's file, or while it opens or reads the next /proc
entry, for example) is exit table row X3, and one raised during the parse is exit table row X17 for a
line that parses and exit table row X3 for a line that does not; row X12 bounds each. No handler covers
the parse, so an exception raised there is not taken as an unparsable line. Each entry a scan records is
also marked, just before the record, and the mark is dropped once a scan records the result of parsing
its line: found unparsable, or parsed, by the scan that recorded it or by a later one. An entry still
recorded and marked at the settlement, one whose parse result no scan recorded before an interruption,
is named in the note as a stat line parse result not recorded before an interruption, distinct from an
unparsable stat line (a line parsed and found unparsable). An entry a later scan parsed stays recorded,
its mark dropped, and that scan also puts it in _SCAN_PARSED_LATER, which a later scan that finds the
line unparsable again takes it out of; an entry still recorded and in that record at the settlement is
named in the note as a stat line unparsable or not parsed when recorded, parsed by a later scan, not as
an unparsable stat line, unless a line already raised for that shell names it as parsed and found
unparsable: merge gives that priority, so it is then named as an unparsable stat line. The run is not
shown contained in any of these cases.
A subprocess.TimeoutExpired raised during a wait of the shell, or in the try around it, is exit table row
X15. The wait itself raised it when the frame right after the frame of _run_shells that caught it, and
every later frame of its traceback to the innermost, runs the code object of a method of the shell's Popen
class, with self bound to that shell, so no handler frame lies between the catching frame and the wait or
inside the wait; a caller's frame whose local variable self is bound to the shell does not qualify, and
one a caller's signal handler or callback raises during the wait, or in the try around it before the wait
begins (at the mask restore, for example), by itself or through one of the shell's own wait methods
(p.wait(timeout=0), for example), or re-raises from an earlier wait of the shell, is not the wait's own;
such an exception is outside the exit table (the caller-handler residual below).
_run_shells renews the arm with setdefault
before the kill and before the fallback sweep, so an exception that skips the grace loop's arm leaves
no scan unarmed. The window between the read's return and that record is exit table row X13, the
parse of a line that parses and the drop after it exit table row X17, and an OSError of a call whose
OSError the cleanup takes as its own exit table row X14.
A KeyboardInterrupt of SIGINT raised in the cleanup is neither caught nor replaced by
the runner: it is exit table row X3, and a later step that raises over it is row X4 (a deferred SIGTERM
or SIGHUP raised as _Terminated at the end of the shell) or row X3 (another exception the cleanup raises).
The caller's own handled exception (the one the caller was handling when it called run, raised again by a
caller's signal handler, at a handler restore or elsewhere: a case of the caller-handler residual below,
whose rows record what the code does with it, as observed, not a defined exit)
re-raised over a line of the run is exit table row X5 when a
step after that shell's kill, reap and settlement re-raises it (the finally that pops that shell's records
or the close of its captured output files, the temp dir removal, the mask restore or a drain of
_run_shells, or a handler restore or the drain of run), with a SIGTERM or SIGHUP deferred during the
cleanup and drained after it, by the drain of _run_shells after the temp dir removal and the mask restore
or by the drain of run after its handler restores, or any other exception of the run's own raised after
it (a KeyboardInterrupt of the temp dir removal, or of a SIGINT delivered at the mask restore, for
example), as the walks of _carry_shell_lines and of run's carry stop at the caller's exception; and it is
exit table row X18 when re-raised during the shell's kill, reap or settlement, over a line of that shell.
An exception raised while run makes its final carry of the lines as notes is carried again by the retry
of that carry, onto that exception, whose chain holds the first (exit table row X3); one raised at the
jump back to that retry (a signal handler run there, as CPython runs pending handlers at a backward jump)
or in the retry's except body (its store of the exception that interrupted the carry), both outside the
retry's try, is exit table row X11. A handler around that jump would need a jump back of its own, outside
it, the same window.
That retry covers run's own carry only: an exception raised during the final carry of _run_shells (its
_carry_shell_lines(late, ...) at the end of a shell's cleanup; a signal handler run there, for example)
is exit table row X10.
An exception of the run's own that leaves a shell's iteration already in flight (one raised in the
finally that pops the shell's records, or at the close of its captured output files, for example) is
carried that shell's lines at the top of the per-shell cleanup, before the temp dir removal (exit table
row X3); an exception raised during that carry is carried by the cleanup's own except clause. The caller's
own handled exception re-raised at either of those points is exit table row X5. An exception raised
inside the settlement's except clause before its carry is done is exit table row X6.
A trace function (sys.settrace) that raises at the line event of the try that opens the per-shell cleanup
of _run_shells is exit table row X8; at the line event of the try that opens the finally body of run, or
of the try nested directly in it (the try around the activation, observed on Python 3.14.4), row X9; and
at any other line event outside a carry's handler, once a line of the run has been raised (the bare raise
after the final carry of _run_shells, and run's check of whether its carried exception is late and the
raises after that check, for example), row X12. That a signal handler can run at any of those points is
not established. A signal handler or trace function raising at any other point of the cleanup or of a
final carry is exit table row X12, and at the entry to a shell's settlement row X7. A handler added around
one such point has points of its own, so the class is stated, not closed.

Caller-handler residual. An exception that a caller's own signal handler raises at an arbitrary point
inside the tool is outside the exit table: the tool defines no exit for it, and the rows below state the
exits of the tool's own exceptions (the KeyboardInterrupt of SIGINT under Python's default handler, the
_Terminated of SIGTERM or SIGHUP, and what the tool's own calls raise); a row that names a signal handler
means the run's own. Known cases: a ChildProcessError raised inside the shell's waitpid, which Popen takes
as a child already reaped, so the shell can look reaped with exit 0; an OSError (a TimeoutError of a
SIGALRM handler, for example) raised inside a call whose OSError the cleanup takes as that call's failure,
which is then taken as that failure (a scan skips the entry as exited); a subprocess.TimeoutExpired raised
during a wait of the shell or in the try around it; a ValueError or IndexError raised during a scan's
parse, or a TimeoutError at a scan's close; an exception raised after Popen has created the shell and
before the try that follows, which leaves the shell neither killed with its session nor reaped; and the
caller's own handled exception raised again during or after a shell's cleanup (rows X5 and X18 record
what the code does with it, as observed). A test that drives one of these cases with a stand-in pins what
the code does at that one point as an observation of this residual, not a defined exit.

Exit table. The exits of a shell's cleanup are stated once, here, and a comment or docstring elsewhere
names the row. Columns: the row; where the raise lands; what the run raises or returns; its note or
context; what is left in _SCAN_UNREAD and _KILL_UNKNOWN afterwards; whether the per-shell cleanup of
_run_shells (temp dir removal, mask restore, drain) runs; SIGHUP, SIGINT and SIGTERM afterwards. "restored"
means the caller's mask is back; "main thread: blocked" means the three stay blocked when run was called
from the main thread, while a caller on another thread never had them blocked by the run, so its mask is
unchanged.
X1 | no raise, every stat line parses | returns the results | none | nothing | runs | restored
X2 | an unparsable stat line with nothing in flight at the settlement | _UnparsableStat for that shell,
   later shells not started | the line names the entries and the shell | nothing | runs | restored
X3 | an unparsable stat line while an exception of the run's own propagates | that exception | one
   note per shell naming the entries | nothing, except that an exception raised in the settlement's finally
   while it pops the five records (_KILL_UNKNOWN, _SCAN_UNREAD, _KILL_ALIVE, _SCAN_UNPARSED and
   _SCAN_PARSED_LATER, in that order) leaves each record it had not yet popped | runs | restored
X4 | a SIGTERM or SIGHUP deferred during the cleanup and drained after it | _Terminated, chained over
   any exception in flight | the same note | nothing | runs | restored
X5 | caller-handler residual, as observed: the caller's own handled exception re-raised after a shell's
   settlement (record pop, output close,
   temp dir removal, mask restore, a drain or a handler restore of run), or a deferred SIGTERM or SIGHUP
   drained, or another exception of the run's own raised, after such a re-raise | that exception, or the
   run's own _Terminated or that other exception chained over the caller's | no note; the line only on
   the __context__ chain of the caller's exception | nothing | runs | restored
X6 | inside the settlement's except clause, before its carry is done | the new exception | no note for
   entries the records alone held; lines already raised along its chain are noted on it by the per-shell
   carry | nothing: the settlement's finally pops the records, so those entries are lost | runs | restored
X7 | a trace function at the line event of the try that opens the settlement, after a scan recorded an
   unparsable entry no exception carries yet | the trace's exception, no result | no note; its
   __context__ is the exception already in flight, if any, which carries no note either | each entry
   stays in whichever record held it (_SCAN_UNREAD, _KILL_UNKNOWN or both), as the settlement's finally
   is never entered | skipped | main thread: blocked
X8 | a trace function at the line event of the try that opens the per-shell cleanup of _run_shells | the
   trace's exception, no result | no note; the line on its __context__ chain | nothing, popped by the
   settlement | skipped | main thread: blocked
X9 | a trace function at the line event of the try that opens run's finally body, or of the try nested
   directly in it | the trace's exception, no result | no note; the line on its __context__ chain |
   nothing | ran before it (inferred); run's handler restores and drain are skipped, so on the main thread
   _on_signal stays the SIGTERM and SIGHUP handler (run called on another thread installs no handler, so
   the caller's own stay) | restored by that cleanup (inferred)
X10 | during the final carry of _run_shells | that exception, replacing the one carried; run's carry
   does not reach it, as its except clause covers only its own finally body and an exception coming out
   of _run_shells passes through that finally unchanged only when run's cleanup completes normally (a
   pending deferred signal makes _drain_deferral raise a termination that replaces it, and the line is
   then noted on that termination; a handler restore of run that raises replaces it the same way, and
   run's carry notes the line on that exception, row X3) | no note; the line on its __context__ chain |
   nothing | ran before it | as that cleanup left them
X11 | at the jump back to run's carry retry, or in that retry's except body | that exception | no note;
   its __context__ chain holds the exception the final carry began with | nothing | ran before it | as
   that cleanup left them
X12 | a signal handler or trace function at any other point outside a carry's handler, once a line of
   the run has been raised | that exception, no result | no note; the entry can drop from the chain | as
   at that point | as at that point | as at that point
X13 | a signal handler run as a session scan's read returns, before _session_members records the entry
   (inferred from the control flow for a signal handler; the stand-in case, an exception the read raises
   as it returns, is driven by its test) | that exception, no result | no note for that entry, unless a later
   scan of the cleanup (the kill's or the fallback sweep's) reads it again, which records it and has it
   noted on that exception | nothing: the interrupted scan had not yet recorded it, and a later scan's
   record is popped by the settlement | runs | restored
X14 | an OSError (TimeoutError included) raised inside a call the cleanup takes
   an OSError from as its own: the open or the read of a scan, a signal the fallback sweep sends, the
   ProcessLookupError of a signal the kill sends or of the reap's group kill, the first temp dir removal
   attempt | no exception from it: it is taken as that call's failure (a scan skips the entry as
   exited) | none | the skipped entry is not recorded | runs | restored
X15 | a subprocess.TimeoutExpired during a wait of the shell, or in the try around it | taken as that
   wait timing out only when the wait itself raised it (inferred: also when a handler with no Python frame
   of its own raises it); otherwise outside the exit table (the caller-handler residual; observed: that
   exception, once the cleanup has run) | the shell's line, if any,
   noted on it | nothing | runs | restored
X16 | a trace function raising after Popen has created the
   shell and before the try that follows, or a signal handler or trace function raising after the entry
   to that try's finally and before the protected try in it (inferred from the control flow for a signal
   handler; the stand-in case, a trace function raising at either point, is driven by its tests) | that
   exception, or one chained over it, no result | none |
   nothing | the shell is neither killed with its session nor reaped; the temp dir removal, mask restore
   and drain still run | restored
X17 | a signal handler raising during a scan's parse of a stat line that parses, or between that parse
   and the drop from _SCAN_UNREAD (inferred from the control flow) | that exception, no result | one note
   naming the entry as a stat line parse result not recorded before an interruption (fail-closed) |
   nothing |
   runs | restored
X18 | caller-handler residual, as observed: the caller's own handled exception re-raised during a shell's
   kill, reap or settlement, over a line
   of that shell | _UnparsableStat for that shell, chained over the caller's exception | the line names
   the entries and the shell | nothing | runs | restored

Self-test stage sigterm-cleans-up: when its wait for the SIGTERMed probe's exit reaches the deadline, it prints,
before killing the probe and on stderr, lines prefixed `sigterm-cleans-up: probe-exit-wait-timeout: `: the /proc
status lines State, SigPnd, ShdPnd, SigBlk, SigIgn and SigCgt, the wchan and the open file descriptors (count and
the escaped readlink targets of the first 32) of the probe, then of its direct children (the fixture watcher among
them), the run's session, the probe's process group and its session, in that order (at most 64 after the probe),
then the Python thread stacks (faulthandler on SIGUSR1) of the probe and of the fixture watcher. Only those two
are signalled, as they are known to run faulthandler on SIGUSR1: the probe registers the watcher's pid, start time
and dump descriptor on a pipe the stage reads (a failed registration leaves the watcher unregistered and the probe
unchanged), and each is signalled through a pidfd after its identity is checked; the probe is identified as the
stage's unreaped child, so its pid cannot be reused and its start time is not checked, and where no pidfd can be
opened it alone is signalled by os.kill, which a line states before its dump; a failed pidfd signal to the probe
is retried by os.kill and both outcomes are stated. No other process is signalled, and a failed signal becomes
that target's own line. The collection runs in a forked child process that closes every inherited descriptor
except its output pipe and the stack and registry pipes' read ends (those listed in /proc/self/fd, whatever the
descriptor limit; only if that is unreadable, every one below 65536), then puts /dev/null on descriptors 0 to 2;
the stage reads it for at most 5 s, then SIGKILLs it and waits up to 1 s more for the reap, so the capture takes
at most about 6 s, before the probe is killed. A cut-short capture and a failed reap are each stated; after a
failed reap, the child, holding only those three descriptors and /dev/null, may remain until it exits. The stage's
process gains no thread; the output, prefix and newlines included, is at most 16384 characters. The capture never
raises, and leaves the stage's verdict, failure name and deadline unchanged.
"""
from __future__ import annotations

import argparse
import functools
import shlex
import threading
import contextlib
# Imported here, not in _capture_isolate, so a full descriptor table cannot fail the import.
import fcntl
import io
import json
import re
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time

DEFAULT_STUBS = ("gh", "git")
BASH = "/bin/bash"
# Harmless utilities: none can run another program, open a network connection, or change PATH.
# Audited: none has an option that runs another program or writes file content. sort (its
# --compress-program runs a program; -o writes a file), touch and chmod (which let the command plant or
# enable a script) are deliberately absent.
WHITELIST = ("cat", "sleep", "true", "false", "head", "tail", "tr", "wc", "grep", "mkdir", "ls", "basename",
             "dirname", "seq")
INVALID_HOST = "stubbed-shell.invalid"
# The stand-in is an isolated Python recorder, not a shell: a bash stand-in runs unrestricted and imports
# SHELLOPTS and PS4 from the environment, so a command could make it run a program through PS4 (restricted
# bash passes no exported function to a child here, so functions were not the route).
# One JSON line per call, so no argument (a separator byte, a newline) can split or forge a record.
SHIM = """#!{python} -I
import json, sys
with open({log!r}, "a", encoding="utf-8") as fh:
    fh.write(json.dumps([{name!r}] + sys.argv[1:]) + "\\n")
"""
UTIL_WRAPPER = """#!{python} -I
import os, sys
args = sys.argv[1:]
if any("/" in a or a == ".." for a in args):
    sys.stderr.write("{name}: refused: a path argument (only names in the working directory)\\n")
    sys.exit(126)
env = {{k: v for k, v in os.environ.items() if not (k.startswith("LD_") or k == "GCONV_PATH")}}
os.execve({real!r}, [{name!r}] + args, env)
"""
# Nested shells start restricted bash again with no startup files. The wrapper admits only short options that
# neither load a file nor make the shell interactive or a login shell: an interactive shell reads HOME's
# history file and a startup file runs before restriction applies. Long options are refused.
SHELL_WRAPPER = """#!{python} -I
import os, sys
args = sys.argv[1:]
i = 0
while i < len(args):
    a = args[i]
    if a == "--" or a[:1] not in "-+" or a in ("-", "+"):
        break
    if a in ("-o", "+o"):
        i += 2
        continue
    if a.startswith("--") or set(a[1:]) - set("abcefhkmnptuvxBCEHPT"):
        sys.stderr.write("{name}: refused: option " + a + " (interactive, login and long options can load files)\\n")
        sys.exit(126)
    i += 1
env = {{k: v for k, v in os.environ.items() if not (k.startswith("LD_") or k == "GCONV_PATH")}}
os.execve({bash!r}, [{bash!r}, "--norc", "--noprofile"] + {posix!r} + ["-r"] + args, env)
"""


def _rmtree(path: str) -> None:
    """Remove the temp dir even after the command made parts of it unreadable."""
    try:
        shutil.rmtree(path)
        return
    except OSError:
        pass
    os.chmod(path, stat.S_IRWXU)
    for root, dirs, _files in os.walk(path, topdown=True):
        os.chmod(root, stat.S_IRWXU)
        for d in dirs:
            os.chmod(os.path.join(root, d), stat.S_IRWXU)
    shutil.rmtree(path)


def _procs_under(paths) -> "list[int]":
    """PIDs owned by this user whose working directory is inside one of paths (a test helper)."""
    roots = [os.path.realpath(x) + os.sep for x in paths]
    out = []
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        try:
            if os.stat(f"/proc/{entry}").st_uid != os.getuid():
                continue
            cwd = os.readlink(f"/proc/{entry}/cwd") + os.sep
        except OSError:
            continue
        if any(cwd.startswith(r) for r in roots):
            out.append(int(entry))
    return out


def _all_procs_named(cmdline: str) -> "list[tuple[int, str]]":
    """(pid, cmdline) of processes owned by this user whose command line is exactly cmdline (a test helper)."""
    out = []
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        try:
            with open(f"/proc/{entry}/cmdline", "rb") as fh:
                cmd = fh.read().replace(b"\0", b" ").decode("utf-8", "replace").strip()
            if cmd == cmdline and os.stat(f"/proc/{entry}").st_uid == os.getuid():
                out.append((int(entry), cmd))
        except OSError:
            continue
    return out


# The session field of a stat line, as the kernel writes it (%d). Only text int() accepts is admitted, and at
# most 19 digits, so int() cannot raise on it; a field int() would also accept in another form (a sign of +, an
# underscore, a non-ASCII digit, more digits) is unparsable, which fails closed.
_SESSION_FIELD = re.compile(r"-?[0-9]{1,19}")


class _UnparsableStat(Exception):
    """Raised by _session_members when a /proc/<pid>/stat file is present but its line cannot be parsed.
    entries names each such /proc entry, in the order read; members holds the (pid, state) pairs of the
    session that the scan did read. The process of such an entry is not known to have exited, nor to be
    outside the session. When _run_shells raises it (see _settle_unparsable), shell names the shell whose
    cleanup read the line and results is the list of the results of the shells that finished before it.
    merge folds into it the entries and notes of another one met later in the same shell's cleanup, each
    entry named once (exit table row X2); _carry_line uses it the same way for the one record per shell
    it keeps on another exception (exit table row X3). unparsed names the entries still marked in
    _SCAN_UNPARSED: recorded, but no scan recorded the result of parsing their line before an interruption
    (an interruption between the parse and the drop of the mark included). parsed_later names the entries
    in _SCAN_PARSED_LATER: recorded by a scan that found the line unparsable or recorded no parse result,
    and parsed by a later scan; an entry in both is taken as parsed later. The message names the first as
    a stat line parse result not recorded before an interruption, the second as a stat line unparsable or
    not parsed when recorded, parsed by a later scan, and every other entry as an unparsable stat line.
    After a merge, an entry one line names as parsed and found unparsable is named so, and otherwise an
    entry one line names as parsed by a later scan is named so."""

    def __init__(self, entries, members, unparsed=(), parsed_later=()):
        later = {str(entry) for entry in parsed_later}
        skipped = {str(entry) for entry in unparsed} - later
        self.entries, self.members = entries, members
        self.unparsed = [entry for entry in entries if str(entry) in skipped]
        self.parsed_later = [entry for entry in entries if str(entry) in later]
        super().__init__(self.message(entries, self.unparsed, self.parsed_later))

    @staticmethod
    def message(entries, unparsed=(), parsed_later=()) -> str:
        later = {str(entry) for entry in parsed_later}
        skipped = {str(entry) for entry in unparsed} - later
        failed = [entry for entry in entries if str(entry) not in skipped and str(entry) not in later]
        unread = [entry for entry in entries if str(entry) in skipped]
        parsed = [entry for entry in entries if str(entry) in later]
        parts = []
        if failed or not (unread or parsed):
            parts.append("unparsable stat line, session unknown: "
                         + ", ".join(f"/proc/{entry}/stat" for entry in failed))
        if unread:
            parts.append("stat line parse result not recorded before an interruption, session unknown: "
                         + ", ".join(f"/proc/{entry}/stat" for entry in unread))
        if parsed:
            parts.append("stat line unparsable or not parsed when recorded, parsed by a later scan: "
                         + ", ".join(f"/proc/{entry}/stat" for entry in parsed))
        return "; ".join(parts)

    def merge(self, other) -> None:
        mine = {str(entry) for entry in getattr(self, "unparsed", [])}
        theirs = {str(entry) for entry in getattr(other, "unparsed", [])}
        mine_later = {str(entry) for entry in getattr(self, "parsed_later", [])}
        theirs_later = {str(entry) for entry in getattr(other, "parsed_later", [])}
        failed = (({str(entry) for entry in self.entries} - mine - mine_later)
                  | ({str(entry) for entry in other.entries} - theirs - theirs_later))
        known = {str(entry) for entry in self.entries}
        self.entries = self.entries + [entry for entry in other.entries if str(entry) not in known]
        later = (mine_later | theirs_later) - failed
        self.parsed_later = [entry for entry in self.entries if str(entry) in later]
        self.unparsed = [entry for entry in self.entries if str(entry) in (mine | theirs) - failed - later]
        self.args = (self.message(self.entries, self.unparsed, self.parsed_later),)
        for note in getattr(other, "__notes__", []):
            if note not in getattr(self, "__notes__", []):
                self.add_note(note)


def _session_members(sid: int) -> "list[tuple[int, str]]":
    """(pid, state) of every process whose session id is sid, in ascending pid order.

    Entries from os.listdir("/proc") are sorted by (len(name), name), which orders ASCII decimal names
    without leading zeros numerically and raises on no name a directory listing can return, so entries are
    read in ascending pid order whatever order the listing returns, and the members it returns, the
    entries an _UnparsableStat names and the signal order of every caller follow that order. A /proc entry
    whose stat file vanishes or cannot be read (OSError) is skipped as an exited process.
    A stat line that is present but has no closing parenthesis, fewer than four fields after it or a
    session field that is not a number is neither skipped nor read as an exited process: once every entry
    is read, _UnparsableStat is raised, naming each such entry and carrying the members that were read,
    so a caller fails closed rather than taking the session to be those members alone. Where _run_shells
    has armed that session, each entry is appended to _SCAN_UNREAD[sid] as soon as its read returns,
    before its file is closed and before its line is parsed, and is removed again once the line parses
    (an entry already there from an earlier scan stays), so an exception that interrupts the close or
    the rest of the scan leaves an unparsable one recorded (a later exception in the cleanup is exit
    table row X3, subject to exit table rows X6, X7 and X12). Only an OSError of the open or the read skips
    an entry; the close and the parse sit outside that handler, so an exception raised there, an OSError
    such as TimeoutError included, propagates, and the entry stays recorded unless its line parsed before
    the close, which removed it (exit table rows X3 and X17). No handler covers the parse:
    the line's shape is checked (_SESSION_FIELD), so an exception raised during it propagates as well and
    is not taken as an unparsable line (one a caller's signal handler raises there is the caller-handler
    residual of the module docstring). The window between the read's return and the append is exit table
    row X13, the parse of a line that parses and the removal after it exit table row X17, and an OSError of
    the open or the read exit table row X14. An entry this scan records is first marked in
    _SCAN_UNPARSED[sid], and the mark is dropped once a scan records the result of parsing its line: found
    unparsable, or parsed, by this scan or a later one. An entry a later scan parsed stays recorded, and
    that scan puts it in _SCAN_PARSED_LATER[sid] just before it drops the mark; a later scan that finds
    its line unparsable takes it out again. An entry still recorded and marked at the settlement is named
    as a stat line parse result not recorded before an interruption, and one still recorded and in
    _SCAN_PARSED_LATER as a stat line unparsable or not parsed when recorded, parsed by a later scan,
    unless a line already raised for that shell names it as parsed and found unparsable, which merge
    gives priority, so it is then named as an unparsable stat line; a
    mark that an interruption between the mark and the record leaves on an entry not recorded names
    nothing. Every entry in
    /proc is read, not only the session's: a line whose session field cannot be read does not show that
    its process is outside the session, so an unparsable line for any process on the host raises, and a
    run that reads one is not shown contained. The kernel writes every stat line as
    the pid, the command name in parentheses and the numeric fields, so only a stand-in /proc or a
    changed kernel format gives such a line. The name ends at the last closing parenthesis, so a name
    holding one is read correctly."""
    out, unparsable = [], []
    # Recorded the moment its read returns where _run_shells armed the session, before the close and
    # the parse, so an exception that interrupts the close or the rest of the scan leaves an entry
    # already read recorded; this scan removes an entry only if this scan recorded it, once its line
    # parses, and on no other path (an entry an earlier scan recorded stays recorded, so the run fails
    # closed). A later exception is exit table row X3, subject to exit table rows X6, X7 and X12.
    recorded = _SCAN_UNREAD.get(sid)
    # Entries whose parse result no scan has recorded (_SCAN_UNPARSED); marked just before the record, so
    # every recorded entry stays marked until a scan records its parse result. An interruption between the
    # two can leave a mark on an entry that is not recorded, which is harmless: only a recorded entry
    # reaches the note.
    unparsed = None if recorded is None else _SCAN_UNPARSED.setdefault(sid, [])
    # Entries an earlier scan recorded whose line this scan parses (_SCAN_PARSED_LATER), so the note can
    # name them apart from the lines found unparsable; this scan takes out an entry whose line it finds
    # unparsable.
    later = None if recorded is None else _SCAN_PARSED_LATER.setdefault(sid, [])
    for entry in sorted(os.listdir("/proc"), key=lambda name: (len(name), name)):
        if not entry.isdigit():
            continue
        fresh = recorded is not None and int(entry) not in recorded
        # Only the open and the read are taken as an exited process (OSError). The close and the parse are
        # outside that handler: an exception raised there (a KeyboardInterrupt of SIGINT, for
        # example) propagates, and an entry already recorded stays recorded for the settlement (exit table
        # rows X3 and X17: X3 for the close and for the parse of a line that does not parse, X17 for the
        # parse of a line that parses).
        try:
            # A command name may hold any byte; errors="replace" keeps the read from raising.
            stat_file = open(f"/proc/{entry}/stat", encoding="utf-8", errors="replace")
        except OSError:
            continue
        with stat_file as fh:
            try:
                line = fh.read()
            except OSError:
                continue
            if fresh:
                if int(entry) not in unparsed:
                    unparsed.append(int(entry))
                recorded.append(int(entry))
            # The line's own shape is checked, not caught: no handler covers the parse, so an exception
            # raised during it is not taken as an unparsable line; it propagates, and the entry stays
            # recorded for the settlement (exit table rows X3 and X17).
            parts = line.rsplit(")", 1)
            fields = parts[1].split() if len(parts) == 2 else []
            if len(fields) >= 4 and _SESSION_FIELD.fullmatch(fields[3]):
                session = int(fields[3])  # after the command name: state, ppid, pgrp, session
                if fresh:
                    recorded.remove(int(entry))
                elif later is not None and int(entry) in recorded and int(entry) not in later:
                    # An entry an earlier scan recorded stays recorded and is put in
                    # _SCAN_PARSED_LATER before its mark goes, so an interruption between the two
                    # leaves it in both, which names it as parsed later.
                    later.append(int(entry))
                # The parse result is recorded, so the mark goes, whichever scan recorded the entry.
                if unparsed is not None and int(entry) in unparsed:
                    unparsed.remove(int(entry))
            else:
                # Parsed and found unparsable: the parse result is recorded, so the mark goes, and an
                # entry an earlier scan put in _SCAN_PARSED_LATER is taken out of it.
                if unparsed is not None and int(entry) in unparsed:
                    unparsed.remove(int(entry))
                if later is not None and int(entry) in later:
                    later.remove(int(entry))
                session = None
        if session is None:
            unparsable.append(entry)
            continue
        if session == sid:
            out.append((int(entry), fields[0]))
    if unparsable:
        raise _UnparsableStat(unparsable, out)
    return out


def _session_scan(scan, sid: int) -> "tuple[list[tuple[int, str]], list[int]]":
    """scan(sid) as (members, unknown), where scan is _session_members or a self-test stand-in for it.
    When scan raises _UnparsableStat, members is the list of pairs it did read and unknown the pids of
    the entries it named, whose session is unknown; otherwise unknown is empty. A caller passes its own
    global _session_members, so a stand-in bound in a cloned function's globals is the one called."""
    try:
        return scan(sid), []
    except _UnparsableStat as exc:
        return exc.members, [int(entry) for entry in exc.entries]


# Session id to the pids of the /proc entries whose stat line any scan of _kill_session could not parse, as
# stored after each scan that read one, so a kill that raises after such a scan leaves them as well (only a
# nonempty list is stored; an entry a scan read before an exception interrupted it is in _SCAN_UNREAD),
# and, in _KILL_ALIVE, to the pids of the members it read still alive when it returned at its deadline (only
# a nonempty list is stored, whether or not such an entry was left).
# _run_shells pops its shell's session from both before the kill and, in the settlement's finally once the
# reap has run, after it, so
# where the kill returns False or raises it can name those entries, and say whether processes of the run
# were still alive at the kill deadline, instead of reporting processes still alive alone; it says so as
# well on a line the grace loop or the fallback sweep read. The dicts are mutated, never rebound, so a self-test clone of _kill_session or
# _run_shells shares them.
_KILL_UNKNOWN = {}
_KILL_ALIVE = {}
# Session id to the pids of the /proc entries _session_members has recorded and not removed: appended by
# _session_members as soon as the read of each entry returns, before the close and the parse, and removed
# once that line parses by the scan that recorded it (an entry an earlier scan recorded stays, even where
# a later scan parses its line; see _SCAN_PARSED_LATER), only for a
# session _run_shells has armed (set to an empty list before its grace
# loop), so an exception that interrupts a scan after it read such an entry (a KeyboardInterrupt of SIGINT
# raised while it closes that entry's file or opens or reads the next entry, for example) leaves it
# recorded. _run_shells reads its shell's session once the reap has run, settles those entries with the
# kill's, and pops it in the settlement's finally once that finally is entered (exit table rows X6 and
# X7). Mutated, never rebound, so a self-test clone shares it.
_SCAN_UNREAD = {}
# Session id to the pids of the entries whose parse result no scan has recorded (the mark):
# _session_members appends an entry just before it records it, and drops it once a scan records the result
# of parsing its line, found unparsable or parsed, whichever scan recorded the entry. An entry still marked
# and recorded at the settlement is named in the note as a stat line parse result not recorded before an
# interruption, distinct from an unparsable stat line (a line parsed and found unparsable); an entry a later
# scan parsed stays recorded and is named by _SCAN_PARSED_LATER, unless a line already raised for that
# shell names it as parsed and found unparsable, which merge gives priority. The run is not shown
# contained either way. _run_shells pops it fourth of the five records in the settlement's finally, after _KILL_UNKNOWN,
# _SCAN_UNREAD and _KILL_ALIVE. Mutated, never rebound, so a self-test clone shares it.
_SCAN_UNPARSED = {}
# Session id to the pids of the entries an earlier scan recorded whose line a later scan parsed:
# _session_members appends such an entry when a scan it was already recorded for parses its line, just
# before that scan drops its mark, and takes it out when a later scan finds the line unparsable again.
# An entry still recorded and in this record at the settlement is named in the note as a stat line
# unparsable or not parsed when recorded, parsed by a later scan, not as an unparsable stat line, unless
# a line already raised for that shell names it as parsed and found unparsable: merge gives that
# priority, so it is then named as an unparsable stat line. Either way it stays recorded, so the run is
# not shown contained. _run_shells pops it last of the five records in the
# settlement's finally. Mutated, never rebound, so a self-test clone shares it.
_SCAN_PARSED_LATER = {}
# Notes _run_shells adds to the report of a shell's unparsable stat line: live members the kill found at its
# deadline, and a failed reap.
_ALIVE_NOTE = "processes of this run were still alive at the kill deadline"
_REAP_NOTE = "shell could not be reaped after fallback SIGKILL"


def _shell_unread(sid) -> "tuple[list[int], list[int]]":
    """(unknown, alive) for the session sid, read from _KILL_UNKNOWN, _SCAN_UNREAD and _KILL_ALIVE
    without popping them: unknown is the kill's entries, then each scan entry not already among them,
    each named once; alive is the kill's live members at its deadline. _run_shells pops the three, then
    _SCAN_UNPARSED and _SCAN_PARSED_LATER, in the settlement's finally once that finally is entered; see
    exit table rows X6 and X7."""
    unknown = list(_KILL_UNKNOWN.get(sid, []))
    known = {str(pid) for pid in unknown}
    unknown += [pid for pid in _SCAN_UNREAD.get(sid, []) if str(pid) not in known]
    return unknown, list(_KILL_ALIVE.get(sid, []))


def _unparsed_entries(sid, kill_unknown) -> "list[int]":
    """The marked pids: those in _SCAN_UNPARSED[sid] that kill_unknown, the kill's record of unparsable
    entries (_KILL_UNKNOWN, as the caller binds it), does not hold for sid. A scan marks an entry just
    before it records it as it reads it, and the mark stays until a scan records its parse result, so
    these are entries whose parse result no scan recorded before an interruption; they can include a mark
    that an interruption between the mark and the record left on an entry that was never recorded.
    _UnparsableStat keeps only the recorded ones: it names as marked only those of its entries that are
    marked, so such a mark names nothing."""
    failed = {str(pid) for pid in kill_unknown.get(sid, [])}
    return [pid for pid in _SCAN_UNPARSED.get(sid, []) if str(pid) not in failed]


def _unparsable_note(exc, shell) -> str:
    """The note that carries exc, an _UnparsableStat met in the cleanup of shell, onto another exception:
    its entries, its own notes (such as processes still alive at the kill deadline) and the shell."""
    return ("; ".join([str(exc)] + getattr(exc, "__notes__", []))
            + f"; containment of the {shell} run could not be shown")


def _shell_lines(exc, shell, caller_exception):
    """The unparsable stat lines of shell that exc and its __context__ chain carry, newest first: for
    each exception along the chain, the exception itself if it is an _UnparsableStat raised for shell,
    else the record of shell that _carry_line keeps on it. The walk stops at caller_exception, the
    caller's own handled exception, which is not this run's."""
    lines, seen = [], set()
    while exc is not None and exc is not caller_exception and id(exc) not in seen:
        seen.add(id(exc))
        if isinstance(exc, _UnparsableStat) and getattr(exc, "shell", None) == shell:
            lines.append(exc)
        else:
            record = getattr(exc, "_unparsable_records", {}).get(shell)
            if record is not None:
                lines.append(record)
        exc = exc.__context__
    return lines


def _carry_shell_lines(active, shell, caller_exception) -> bool:
    """Carry onto active every line of shell along its chain (_shell_lines), so a line carried onto a
    later exception does not hide an earlier one further down the chain: merged into active if active is
    an _UnparsableStat raised for shell (_UnparsableStat.merge), else onto it as the one note for shell
    (_carry_line). True if the chain holds any such line."""
    lines = _shell_lines(active, shell, caller_exception)
    for line in lines:
        if line is active:
            continue
        if isinstance(active, _UnparsableStat) and getattr(active, "shell", None) == shell:
            active.merge(line)
        else:
            _carry_line(active, line, shell)
    return bool(lines)


def _carry_line(active, line, shell) -> None:
    """Carry line, an _UnparsableStat met in the cleanup of shell, onto active, another exception, as one
    note for that shell. active keeps one record per shell (_unparsable_records). For the first line of a
    shell the record is a copy of it, and its note (_unparsable_note) is added unless active already has
    that note. A later line of the shell is merged into the record (_UnparsableStat.merge), and the
    record's new note replaces the earlier one, so each entry and the containment text appear once."""
    records = getattr(active, "_unparsable_records", None)
    if records is None:
        records = active._unparsable_records = {}
    record = records.get(shell)
    if record is line:
        return
    earlier = None
    if record is None:
        record = records[shell] = _UnparsableStat(list(line.entries), [], getattr(line, "unparsed", ()),
                                                  getattr(line, "parsed_later", ()))
    else:
        earlier = _unparsable_note(record, shell)
    record.merge(line)
    note = _unparsable_note(record, shell)
    notes = getattr(active, "__notes__", [])
    if earlier is not None and earlier != note and earlier in notes:
        if note in notes:
            notes.remove(earlier)
        else:
            notes[notes.index(earlier)] = note
    elif note not in notes:
        active.add_note(note)


def _settle_unparsable(exc, active, caller_exception, shell, results) -> None:
    """Settle exc, an _UnparsableStat met in the cleanup of shell. active is the exception the caller
    found propagating where it settles exc: for a line the grace loop or the fallback sweep read, the one
    that was propagating when the line was read (exc.__context__); for a line only the kill read, and for
    the live members the kill found at its deadline, the one propagating once the reap has run
    (sys.exception(), which in a finally block run for a propagating exception returns that exception), which
    can be one raised after the line was read, by a wait or a group kill of the reap. If active is None or
    the caller's own handled exception (even an _UnparsableStat an earlier run raised for the same shell),
    exc is raised with shell and results set on it (exit table rows X2 and X18). Otherwise, if active is an
    _UnparsableStat raised for the same shell, exc's entries and notes are merged into it
    (_UnparsableStat.merge) and this returns. Otherwise, unless active is an _UnparsableStat with the same
    message as exc, active (a _Terminated, a KeyboardInterrupt or any other) is not replaced: exc is handed
    to _carry_line with active and shell, and this returns (exit table row X3)."""
    if active is None or active is caller_exception:
        exc.shell, exc.results = shell, results
        raise exc
    if isinstance(active, _UnparsableStat) and getattr(active, "shell", None) == shell:
        active.merge(exc)
        return
    if isinstance(active, _UnparsableStat) and str(active) == str(exc):
        return
    _carry_line(active, exc, shell)


GRACE_SECONDS = 2.0
# One finite wait of a run with timeout=None; the loop around it never ends the run itself.
UNTIMED_WAIT_POLL_SECONDS = 1.0
_CLEANUP_SIGNALS = {signal.SIGTERM, signal.SIGHUP, signal.SIGINT}


def _live(members) -> "list[int]":
    return [pid for pid, state in members if state not in ("Z", "X")]


def _own_wait_timeout(exc, p) -> bool:
    """True if exc, a subprocess.TimeoutExpired taken from a wait of p, was raised by that wait itself and
    not by a signal handler run during it. Popen.wait raises its own from a method of p
    (Popen._wait, once its deadline has passed), entered from Popen.wait with no other frame between them;
    a caller's handler (a SIGALRM handler that raises TimeoutExpired, for example) runs in a Python frame of
    its own below that method. exc must be the exception the calling frame has just caught, so the first
    entry of its traceback is that catching frame, the caller of the wait; the frame right after it and
    every later frame to the innermost must therefore be one of p's. A handler that raises TimeoutExpired
    itself leaves its own frame innermost; one that raises it through a wait method of p (p.wait(timeout=0),
    for example) or re-raises one saved from an earlier wait of p leaves its own frame between p's frames,
    when it runs during the wait, or between the catching frame and p's frames, when it runs in the
    catching frame's try before the wait begins (at a mask restore, for example); so none is taken as the
    wait's own. Skipping the frames before the first of p's would take the last of these as the wait's
    own. A frame is one of p's when its code object is the code of a function defined on the class of p or
    on a base of it, with self bound to p: a local variable
    named self alone, which a caller's frame can bind to p, does not qualify it. A deadline
    check was not used: it cannot tell a handler's raise after the deadline from the wait's own. A handler
    with no Python frame of its own (a C callable) that raises TimeoutExpired is exit table row X15."""
    codes = [getattr(getattr(member, "__func__", member), "__code__", None)
             for klass in type(p).__mro__ for member in vars(klass).values()]

    def own(frame) -> bool:
        # Code objects compare equal by content, so identity is tested, not membership.
        return frame.f_locals.get("self") is p and any(code is frame.f_code for code in codes)

    # The first entry is the catching frame; the wait's own frames follow it directly.
    tb = exc.__traceback__
    tb = None if tb is None else tb.tb_next
    if tb is None:
        return False
    while tb is not None:
        if not own(tb.tb_frame):
            return False
        tb = tb.tb_next
    return True


def _session_survivors(sid: int, timeout: float = 5.0) -> "list[int]":
    """Live members of a finished run's session, read once none is left or timeout has passed (a test helper).
    A killed process stays in /proc as a zombie until its reaper collects it, and a loaded host delays that; a
    zombie is dead, so it is not a survivor and the wait does not stay for it. The pid of a /proc entry whose
    stat line cannot be parsed (_UnparsableStat) counts as a survivor, as its process is not known to have
    exited: the wait stays for it until timeout and the list returned includes it."""
    deadline = time.monotonic() + timeout
    members, unknown = _session_scan(_session_members, sid)
    live = _live(members) + unknown
    while live and time.monotonic() < deadline:
        time.sleep(0.02)
        members, unknown = _session_scan(_session_members, sid)
        live = _live(members) + unknown
    return live


def _kill_session(sid: int) -> bool:
    """Kill every process in the run's session. start_new_session makes the shell a session leader;
    `set -m` moves a child into a new process group but not out of the session, and setsid is not
    reachable. A fork loop can outpace killing, so members are first STOPPED until a pass finds none still
    running (a stopped process cannot fork), then killed until the session is empty. True when the session
    is empty; False if members remained at the deadline, or if any of its scans read an entry whose stat
    line cannot be parsed (_UnparsableStat), even one gone by a later scan, as the session is then not
    known to be empty. Such an entry is never signalled, as its session is unknown; the pids of every such
    entry are stored in _KILL_UNKNOWN[sid] after each scan that returns or raises _UnparsableStat, at each
    of its three scan sites, so an exception the kill raises after such a scan (from os.kill, for example)
    leaves them there. An entry a scan had read when an exception interrupted that scan itself is not in
    _KILL_UNKNOWN: _session_members records it in _SCAN_UNREAD[sid] as it reads it, where _run_shells has
    armed that session, and _run_shells settles both once the reap has run, subject to exit table rows X6
    and X7. When it returns at its deadline with members it read still alive,
    their pids are stored in _KILL_ALIVE[sid], whether or not such an entry is left."""
    deadline = time.monotonic() + 5.0
    # Every entry a scan could not parse is kept to the return, so one gone by a later scan still leaves
    # the session not known to be empty.
    unread = []
    while time.monotonic() < deadline:
        found, unknown = _session_scan(_session_members, sid)
        unread += [pid for pid in unknown if pid not in unread]
        if unread:
            _KILL_UNKNOWN[sid] = unread
        running = [pid for pid, state in found if state not in ("T", "t", "Z", "X")]
        if not running:
            break
        for pid in running:
            try:
                os.kill(pid, signal.SIGSTOP)
            except ProcessLookupError:
                pass
    while time.monotonic() < deadline:
        found, unknown = _session_scan(_session_members, sid)
        unread += [pid for pid in unknown if pid not in unread]
        if unread:
            _KILL_UNKNOWN[sid] = unread
        members = [pid for pid, state in found if state not in ("Z", "X")]
        if not members:
            return not unread
        # Stop every member again before killing any: a job-control group orphaned by a kill is sent
        # SIGCONT by the kernel and could resume forking.
        for pid in members:
            try:
                os.kill(pid, signal.SIGSTOP)
            except ProcessLookupError:
                pass
        for pid in members:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        time.sleep(0.02)
    found, unknown = _session_scan(_session_members, sid)
    unread += [pid for pid in unknown if pid not in unread]
    if unread:
        _KILL_UNKNOWN[sid] = unread
    alive = [pid for pid, state in found if state not in ("Z", "X")]
    if alive:
        _KILL_ALIVE[sid] = alive
    return not unread and not alive


def _prepare(tmp: str, stubs) -> tuple[str, str, str]:
    bindir, home, log = os.path.join(tmp, "bin"), os.path.join(tmp, "home"), os.path.join(tmp, "calls.log")
    os.makedirs(bindir)
    os.makedirs(os.path.join(home, ".config"))
    open(log, "w").close()
    for name in stubs:
        with open(os.path.join(bindir, name), "w", encoding="utf-8") as fh:
            fh.write(SHIM.format(python=sys.executable, name=name, log=log))
    for name, posix in (("bash", []), ("sh", ["--posix"])):
        with open(os.path.join(bindir, name), "w", encoding="utf-8") as fh:
            fh.write(SHELL_WRAPPER.format(python=sys.executable, bash=BASH, posix=posix, name=name))
    for name in list(stubs) + ["bash", "sh"]:
        os.chmod(os.path.join(bindir, name), 0o755)
    for util in WHITELIST:
        real = shutil.which(util, path="/usr/bin:/bin")
        if real and not os.path.exists(os.path.join(bindir, util)):
            # A wrapper, not a symlink: restricted mode limits command names, not arguments, so the utility
            # itself refuses a path argument; it cannot read or create anything outside the work dir.
            with open(os.path.join(bindir, util), "w", encoding="utf-8") as fh:
                fh.write(UTIL_WRAPPER.format(python=sys.executable, name=util, real=real))
            os.chmod(os.path.join(bindir, util), 0o755)
    os.chmod(bindir, 0o555)  # nothing can be planted on PATH
    return bindir, home, log


class _Terminated(Exception):
    pass


# A finally cannot protect its own body, so with the three unblocked a further
# signal delivered during cleanup could still interrupt _kill_session or the
# reap. While the cleanup of a shell (grace loop, kill, reap, output collection,
# temp removal, mask restore) is in progress, _on_signal therefore records the
# first cleanup signal instead of raising; _run_shells raises it, as the same
# _Terminated the handler would have raised, once the mask restore is done.
# run() also defers during its handler restore and raises from its own drain.
# The mask-based blocking stays as the first line of defence. This covers only
# SIGTERM and SIGHUP (the signals _on_signal is installed for): SIGINT keeps the
# default handler, so a KeyboardInterrupt arriving while the three are unblocked
# can still cut _kill_session short (the nested finally still reaps), a stated
# residual (exit table row X3). Only the main thread activates, drains or resets this state (CPython
# runs Python signal handlers in the main thread, so _on_signal itself always
# runs there): a run on a non-main thread must neither activate, clear nor drain
# the record the main thread holds. The dict is mutated, never rebound, so
# self-test clones of _run_shells share it with the real handler.
_DEFERRED = {"active": False, "pending": None}


def _on_signal(signum, _frame):
    if _DEFERRED["active"]:
        if _DEFERRED["pending"] is None:
            _DEFERRED["pending"] = signum
        return
    raise _Terminated(signum)


def _drain_deferral(caller_exception=None):
    # Re-take after deactivation: a handler between the first take and the
    # flag change still records. Once inactive, _on_signal raises directly.
    # The self-test models this window with a __setitem__ hook, not a real
    # signal. It is inferred unreachable on CPython 3.12 and later because
    # plain dict stores contain no eval-breaker point; the second take is
    # defence in depth. Each take is a load followed by a store, so a
    # handler between the first take's load and store would also be lost;
    # the same CPython 3.12 and later inference applies to that window.
    pending, _DEFERRED["pending"] = _DEFERRED["pending"], None
    _DEFERRED["active"] = False
    late, _DEFERRED["pending"] = _DEFERRED["pending"], None
    pending = pending if pending is not None else late
    if pending is not None:
        terminated = _Terminated(pending)
        # The walk below hands _carry_line each _UnparsableStat a shell's cleanup raised (its shell set)
        # and each record another exception keeps, along the __context__ chain of the exception the
        # termination is raised over (exit table row X4). It stops at the caller's own handled
        # exception (caller_exception), which the run was called inside and is not this run's (exit
        # table row X5).
        active, seen = sys.exception(), set()
        while active is not None and active is not caller_exception and id(active) not in seen:
            seen.add(id(active))
            if isinstance(active, _UnparsableStat) and getattr(active, "shell", None):
                _carry_line(terminated, active, active.shell)
            for shell, record in getattr(active, "_unparsable_records", {}).items():
                _carry_line(terminated, record, shell)
            active = active.__context__
        raise terminated


def run(command: str, shells=("bash", "sh"), stubs=DEFAULT_STUBS, timeout: int = 30) -> list[dict]:
    """Run command under each shell (restricted bash; sh as restricted bash --posix); one result dict each."""
    results = []
    # The exception the caller is handling, if any, is not this run's: the drain below never notes it.
    caller_exception = sys.exception()
    # SIGTERM and SIGHUP are turned into an exception (as Python's default SIGINT handler does), so the finally
    # blocks kill the session and remove the temp dir (in the earlier repository, under an earlier version of
    # run(), only SIGINT did).
    # Handlers are installed only from the main thread.
    saved_handlers = {}
    if threading.current_thread() is threading.main_thread():
        # An interrupted earlier run may have skipped its final drain.
        _DEFERRED["active"] = False
        _DEFERRED["pending"] = None
        saved_handlers[signal.SIGINT] = signal.getsignal(signal.SIGINT)
        for sig in (signal.SIGTERM, signal.SIGHUP):
            saved_handlers[sig] = signal.signal(sig, _on_signal)
    try:
        return _run_shells(command, shells, stubs, timeout, results)
    finally:
        # Keep our TERM/HUP handler non-raising until all saved handlers
        # are restored. Even a raise during activation reaches the restores.
        # Residuals: handler installation above precedes the protected try,
        # so a signal arriving there is handled outside this deferral and
        # restore. Inferred from the control flow: a TERM/HUP before
        # activation at the current_thread()/main_thread() check raises
        # directly, so the restores then run undeferred. A second TERM/HUP
        # during the TERM or HUP restore can leave _on_signal installed
        # (inferred: CPython runs pending handlers before installing a handler).
        # A restore call that raises (SIGINT or a raising caller handler, the
        # latter the caller-handler residual of the module docstring,
        # or TypeError from a saved None for a handler installed outside
        # Python, even without a signal) may leave its own handler unrestored,
        # possibly still _on_signal (inferred for SIGINT or a pending caller
        # handler: CPython runs it before installing the replacement); the later
        # restores and the drain still run.
        # An interrupt after restoration but before the drain can still skip
        # the drain itself. Inferred from the control flow: if skipped while
        # active, deferral stays active until the next main-thread run() entry
        # resets it. Until then it is inert unless a failed restore left
        # _on_signal installed; only the first later TERM/HUP is recorded
        # while pending is None; the rest are dropped, and none is raised.
        try:
            try:
                if threading.current_thread() is threading.main_thread():
                    # Residual: TERM/HUP handled between these stores raises
                    # directly. Inferred unreachable on CPython 3.12 and later:
                    # plain dict stores contain no eval-breaker point.
                    _DEFERRED["pending"] = None
                    _DEFERRED["active"] = True
            finally:
                try:
                    if saved_handlers:
                        try:
                            signal.signal(signal.SIGINT, saved_handlers[signal.SIGINT])
                        finally:
                            try:
                                signal.signal(signal.SIGTERM, saved_handlers[signal.SIGTERM])
                            finally:
                                signal.signal(signal.SIGHUP, saved_handlers[signal.SIGHUP])
                finally:
                    if threading.current_thread() is threading.main_thread():
                        _drain_deferral(caller_exception)
        except BaseException as late:
            # An exception the activation, a handler restore or the drain raises, with or
            # without a second deferred signal, carries every unparsable stat line along its
            # __context__ chain as one note per shell (_carry_shell_lines; exit table rows X3
            # and X4). The walk stops at the caller's own handled exception, which is not
            # this run's: that exception re-raised by the cleanup (a handler restore or a
            # caller signal handler raising the object the caller was handling when it called
            # run) over a line of the run, and a deferred SIGTERM or SIGHUP the drain raises
            # after that re-raise, are exit table row X5.
            # An exception that interrupts this carry (one a signal handler raises, for
            # example; a caller's handler is the caller-handler residual) is met by a retry,
            # whatever raised it: the carry is made again onto it, and its chain holds late
            # (exit table row X3), subject to exit table row X12. An exception raised at the
            # jump back to the retry (outside its try) or in its except body is exit table
            # row X11. Stated, not closed: any handler around this jump needs a
            # jump back of its own outside it. This retry covers this carry
            # only, not the final carry of _run_shells, which is exit table row X10.
            carried = late
            while True:
                try:
                    shells_met, exc, seen = [], carried, set()
                    while exc is not None and exc is not caller_exception and id(exc) not in seen:
                        seen.add(id(exc))
                        if isinstance(exc, _UnparsableStat) and getattr(exc, "shell", None):
                            shells_met.append(exc.shell)
                        shells_met += list(getattr(exc, "_unparsable_records", {}))
                        exc = exc.__context__
                    for shell in dict.fromkeys(shells_met):
                        _carry_shell_lines(carried, shell, caller_exception)
                    break
                except BaseException as again:
                    carried = again
            if carried is late:
                raise
            raise carried


def _run_shells(command, shells, stubs, timeout, results) -> list[dict]:
    caller_exception = sys.exception()
    for shell in shells:
        tmp = tempfile.mkdtemp(prefix="stubbed-shell-")
        spawn_mask = None
        cleanup_mask = None
        try:
            bindir, home, log = _prepare(tmp, stubs)
            env = {"PATH": bindir, "HOME": home, "LANG": "C.UTF-8", "GH_CONFIG_DIR": os.path.join(home, ".config", "gh"),
                   "XDG_CONFIG_HOME": os.path.join(home, ".config"), "GH_TOKEN": "stubbed-shell-invalid",
                   "GH_HOST": INVALID_HOST, "GH_PROMPT_DISABLED": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                   "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"}
            argv = [BASH, "--norc", "--noprofile"] + (["--posix"] if shell == "sh" else []) + ["-r", "-c", command]
            # The command runs in its own subdirectory: restricted mode refuses a slash in a builtin's file
            # name, so it cannot overwrite the call log or captured output one level up.
            work = os.path.join(tmp, "work")
            os.makedirs(work)
            out_path, err_path = os.path.join(tmp, "stdout"), os.path.join(tmp, "stderr")
            with open(out_path, "w") as o_fh, open(err_path, "w") as e_fh:
                # The spawn is a short critical section. A cleanup signal arriving
                # between session creation and the try below would skip the
                # session kill, so the three are blocked across the spawn and
                # delivered at the mask restore just inside the try, where the
                # finally already guarantees cleanup. pthread_sigmask changes one
                # thread's mask and preexec_fn forks, so the window closes only
                # for a single-threaded main-thread caller; a multi-threaded
                # caller keeps the original spawn window and gets no preexec_fn,
                # the stated residual (another thread would receive the signal
                # regardless, and fork with live threads can deadlock preexec_fn).
                # threading.active_count counts only threads known to the
                # threading module: threads started by C extensions or raw _thread
                # are invisible, so such a caller is treated as single-threaded
                # here, a further stated residual.
                if (threading.current_thread() is threading.main_thread()
                        and threading.active_count() == 1):
                    # Query with a no-op first, then block: the blocking call can
                    # itself deliver a pending signal on return, and saving and
                    # blocking in one call could then leave the three blocked
                    # with no mask recorded to restore.
                    spawn_mask = signal.pthread_sigmask(signal.SIG_BLOCK, ())
                    signal.pthread_sigmask(signal.SIG_BLOCK, _CLEANUP_SIGNALS)
                # The child sets exactly spawn_mask before exec: a restore, not an
                # unblock, so a signal the caller had blocked stays blocked in the
                # command too. Popen's restore_signals does not clear an inherited
                # mask (verified on this host, Python 3.14.4), so this is required.
                p = subprocess.Popen(argv, stdout=o_fh, stderr=e_fh, stdin=subprocess.DEVNULL, env=env, cwd=work,
                                     start_new_session=True,
                                     preexec_fn=None if spawn_mask is None else functools.partial(
                                         signal.pthread_sigmask, signal.SIG_SETMASK, spawn_mask))
                # The caller-handler residual, not an exit table row (row X16 covers
                # a trace function here): a Python signal handler the caller installed
                # for a signal other than the three can run between Popen and the
                # try below, and Popen's own error path neither kills nor waits for
                # a child it created (read in the Python 3.14.4 source).
                # Accepted: blocking every signal across this window was not
                # adopted, and the spawn mask is handled as separate work.
                # Bounds: for an eligible spawn the three are blocked here, so
                # no TERM, HUP or INT handler can raise in the window (an
                # ineligible spawn, or one whose caller has threads invisible
                # to threading, keeps the spawn-window residuals above);
                # CPython runs Python handlers only in the main thread, between
                # bytecodes or inside C calls that check for signals (such as
                # Popen's errpipe read); after Popen the window holds one
                # constant store; and once the temp dir is gone the shell finds
                # PATH naming a removed directory, so it can run builtins but no
                # program.
                # Pinned with this ordering by the self-test check
                # spawn-to-try-residual-pinned; update both together.
                timed_out = ""
                try:
                    if spawn_mask is not None:
                        # Restore the saved mask, do not unblock: a signal the
                        # caller had blocked before calling in must stay blocked.
                        # A signal that arrived during the spawn is raised here,
                        # inside the try, so the finally below cleans up.
                        signal.pthread_sigmask(signal.SIG_SETMASK, spawn_mask)
                    if timeout is None:
                        # An untimed wait is a blocking waitpid: a TERM or HUP
                        # whose C-level handler runs just before it is entered
                        # sets the pending flag without interrupting it, so
                        # _on_signal would not run until the command exits.
                        # Wait in finite slices instead: the command still has
                        # no timeout, and a pending signal raises after one of
                        # the finite wait's sleeps (each requested for at most
                        # 0.05s, read in the Python 3.14.4 Popen._wait source;
                        # a request, not a wall-clock bound).
                        while True:
                            try:
                                rc = p.wait(timeout=UNTIMED_WAIT_POLL_SECONDS)
                                break
                            except subprocess.TimeoutExpired as waited:
                                # Only the wait's own timeout is a poll; any other (one a caller's
                                # signal handler raised during it, for example) is re-raised here
                                # (_own_wait_timeout; exit table row X15, which sets a caller's
                                # handler outside the table as the caller-handler residual).
                                if not _own_wait_timeout(waited, p):
                                    raise
                    else:
                        rc = p.wait(timeout=timeout)
                except subprocess.TimeoutExpired as waited:
                    # A TimeoutExpired that is not the wait's own (one a caller's signal handler
                    # raised during the wait, for example) is not taken as the command timing
                    # out: it is re-raised, and the cleanup below runs and notes this shell's line
                    # on it as on any exception in flight (exit table row X15; a caller's handler
                    # is the caller-handler residual, outside the table).
                    if not _own_wait_timeout(waited, p):
                        raise
                    rc, timed_out = None, f"timed out after {timeout}s"
                finally:
                    # A second signal must not cut cleanup short. Two layers protect this
                    # shell's cleanup until its temp dir is removed. First the mask: the
                    # three are BLOCKED, not ignored (a signal arriving meanwhile is
                    # delivered afterwards, the run still stops, and nothing ignored is
                    # inherited by the next shell). Any main-thread caller blocks here,
                    # whether or not the spawn was eligible. Second, because a finally
                    # cannot protect its own body, _on_signal DEFERS while the flag below
                    # is set: if the three end up unblocked (both block attempts below can
                    # raise), a SIGTERM or SIGHUP delivered during the grace loop, kill,
                    # reap, output collection, temp removal or mask restore is recorded,
                    # not raised, and is raised as _Terminated after the mask restore.
                    # Residuals, stated plainly: a signal landing between entering this
                    # finally and the protected try is exit table row X16 (the
                    # activation itself sits inside that try, so a raise taken during it
                    # still reaches the kill and the reap); SIGINT keeps the default
                    # handler and is covered only by the mask; and for a multi-threaded
                    # caller the mask protects cleanup only when its other threads also
                    # block the three (the kernel may deliver to another thread
                    # regardless), the same residual as the spawn window.
                    # pthread_sigmask runs pending Python signal handlers when it returns,
                    # so either call below can still raise (with deferral active, only
                    # through a handler other than _on_signal, such as SIGINT's); the
                    # nested finalizers below therefore guarantee the session kill and the
                    # reap on every path.
                    reaped = True
                    try:
                        if threading.current_thread() is threading.main_thread():
                            # Entry ordering and thread scope: only the main
                            # thread owns the deferral; pending is cleared
                            # before activation, so a record a signal makes
                            # between the two statements is never wiped; and
                            # both sit inside this protected try, so a
                            # _Terminated raised during them still reaches the
                            # kill and the reap in the finallys below.
                            _DEFERRED["pending"] = None
                            _DEFERRED["active"] = True
                            # Query with a no-op first, then block, as at the spawn:
                            # if the blocking call raises, the mask to restore is
                            # already recorded. When spawn_mask is set the two are
                            # normally equal, but only if the restore at the top of
                            # the try actually ran; spawn_mask therefore takes
                            # precedence at the restore below.
                            cleanup_mask = signal.pthread_sigmask(signal.SIG_BLOCK, ())
                            signal.pthread_sigmask(signal.SIG_BLOCK, _CLEANUP_SIGNALS)
                    finally:
                        try:
                            # If the query above raised (a signal was already
                            # pending), the three are not yet blocked; retry the
                            # query-then-block once, recording cleanup_mask
                            # before blocking as above, so the grace loop below
                            # normally runs with the three blocked. An earlier
                            # record is kept: the mask cannot have changed if the
                            # blocking call never ran.
                            if threading.current_thread() is threading.main_thread():
                                current = signal.pthread_sigmask(signal.SIG_BLOCK, ())
                                if not _CLEANUP_SIGNALS <= current:
                                    if cleanup_mask is None:
                                        cleanup_mask = current
                                    signal.pthread_sigmask(signal.SIG_BLOCK, _CLEANUP_SIGNALS)
                        finally:
                            # Even if both block attempts raised, the kill and the
                            # reap still run: the grace loop sits in its own try
                            # whose finally performs them, and the reap sits in its
                            # own finally around the kill, so an OSError (or
                            # anything else) raised by _kill_session cannot skip
                            # p.wait().
                            try:
                                # Armed before the grace loop's first scan: each scan of this
                                # shell's session from here on (grace loop, kill, fallback sweep)
                                # records each entry as it reads it and removes it only if its line
                                # parses in that scan, so one an interrupted scan read is settled by
                                # the finally below once the reap has run, subject to exit table rows
                                # X6 and X7.
                                _SCAN_UNREAD[p.pid] = []
                                # Reset with it, so an entry an earlier shell with the same process id
                                # left in either record (exit table row X3, its record-pop clause) does
                                # not misname a fresh entry.
                                _SCAN_UNPARSED[p.pid] = []
                                _SCAN_PARSED_LATER[p.pid] = []
                                grace_end = time.monotonic() + GRACE_SECONDS
                                while time.monotonic() < grace_end and _live(_session_members(p.pid)):
                                    time.sleep(0.02)  # let a backgrounded call finish recording
                                killed = len(_live(_session_members(p.pid)))
                            except _UnparsableStat as exc:
                                # Raised after the kill and the reap below, or, if another exception
                                # is already propagating, noted on that one, which goes on (exit table rows
                                # X2 and X3; inferred from the control flow, not driven by a test: the
                                # caller's own handled exception in flight there is exit table row X18).
                                _settle_unparsable(exc, exc.__context__, caller_exception, shell, results)
                            finally:
                                try:
                                    # Renewed, not reset: an exception raised before the grace
                                    # loop's arm (which skips that loop) would otherwise leave the
                                    # kill's scans unarmed, and one an interrupted kill scan read
                                    # would be lost; an entry already recorded stays.
                                    _SCAN_UNREAD.setdefault(p.pid, [])
                                    _KILL_UNKNOWN.pop(p.pid, None)
                                    _KILL_ALIVE.pop(p.pid, None)
                                    contained = _kill_session(p.pid)
                                finally:
                                    # Bound both waits. An interrupted first wait still
                                    # runs the fallback when returncode is unset.
                                    # An interrupt after waitpid but before returncode
                                    # is set can leave the shell already reaped (exit table
                                    # rows X3 and X15).
                                    try:
                                        p.wait(timeout=GRACE_SECONDS)
                                    except subprocess.TimeoutExpired as waited:
                                        # Only the wait's own timeout is the shell left unreaped; any
                                        # other (one a caller's signal handler raised, for example) is
                                        # re-raised and propagates once the fallback below has run
                                        # (exit table row X15; a caller's handler is the
                                        # caller-handler residual, outside the table).
                                        if not _own_wait_timeout(waited, p):
                                            raise
                                    finally:
                                        try:
                                            if p.returncode is None:
                                                # Residuals: members a raising _kill_session
                                                # left alive are swept only if the shell is
                                                # still unreaped; if the first wait reaps it,
                                                # the fallback and its sweep are skipped.
                                                # One-snapshot sweep; interrupts
                                                # during fallback itself; killpg errors other
                                                # than ProcessLookupError, or session-scan
                                                # errors other than an unparsable stat line,
                                                # propagate and skip the member sweep. On an
                                                # unparsable line the live members the scan
                                                # did read are still killed, then the line is
                                                # settled as in the grace loop.
                                                # After the waitpid race, the shell PID is
                                                # signalled without a poll.
                                                # If the propagating exception is the caller's
                                                # own handled object (e.g. a bare raise in a
                                                # caller signal handler), the guard below
                                                # suppresses the note; propagation also means
                                                # no result reports reaped False (exit table rows X3
                                                # and X18).
                                                try:
                                                    with contextlib.suppress(ProcessLookupError):
                                                        os.killpg(p.pid, signal.SIGKILL)
                                                    # Job-control children can have their own
                                                    # process groups in the same session.
                                                    unparsable = None
                                                    # Renewed as before the kill, so the sweep scan
                                                    # never runs unarmed.
                                                    _SCAN_UNREAD.setdefault(p.pid, [])
                                                    try:
                                                        members = _session_members(p.pid)
                                                    except _UnparsableStat as scan_exc:
                                                        members, unparsable = scan_exc.members, scan_exc
                                                    try:
                                                        for pid in _live(members):
                                                            with contextlib.suppress(OSError):
                                                                os.kill(pid, signal.SIGKILL)
                                                    except BaseException as interrupted:
                                                        # An exception that interrupts the signalling, such
                                                        # as a KeyboardInterrupt, is exit table row X3.
                                                        if unparsable is not None:
                                                            _settle_unparsable(unparsable, interrupted,
                                                                               caller_exception, shell, results)
                                                        raise
                                                    if unparsable is not None:
                                                        _settle_unparsable(unparsable, unparsable.__context__,
                                                                           caller_exception, shell, results)
                                                finally:
                                                    # May be the caller's handled exception
                                                    # when run() is called inside except.
                                                    exc = sys.exception()
                                                    try:
                                                        p.wait(timeout=GRACE_SECONDS)
                                                    except subprocess.TimeoutExpired as waited:
                                                        # A raised one is not a failed reap: it
                                                        # propagates (_own_wait_timeout; exit table row X15).
                                                        if not _own_wait_timeout(waited, p):
                                                            raise
                                                        reaped = False
                                                        if exc is not None and exc is not caller_exception:
                                                            exc.add_note(_REAP_NOTE)
                                        finally:
                                            # The entries only the kill read are taken and settled here, in a
                                            # finally, so a kill that raises once it has read them, or a wait,
                                            # group kill or sweep that raises after the kill, cannot skip them:
                                            # the exception then propagating gets them as a note (exit table
                                            # row X3, subject to exit table rows X6 and X7).
                                            # A line the grace loop or the sweep raised, replaced by an
                                            # exception raised after it (by the kill, a wait or a group kill),
                                            # is carried onto that exception here as well. The kill keeps live
                                            # members it read only at its deadline return (no member it could
                                            # read is alive at its other return); they are stated on this
                                            # shell's line whichever point read it, and so is a failed reap
                                            # that no propagating exception already carries.
                                            # Entries any scan of this shell recorded as it read them
                                            # (_SCAN_UNREAD), an interrupted scan's included, are read here
                                            # too and settled with the kill's, each named by its marks in
                                            # _SCAN_UNPARSED and _SCAN_PARSED_LATER; one already on a line is
                                            # named once. A KeyboardInterrupt raised inside a scan after it
                                            # read such an entry is exit table row X3, and the caller's own
                                            # handled exception there is exit table row X18.
                                            # The records are read, not popped, and the five (_KILL_UNKNOWN,
                                            # _SCAN_UNREAD, _KILL_ALIVE, _SCAN_UNPARSED and
                                            # _SCAN_PARSED_LATER, in that order) are popped only in the
                                            # finally below: an exception raised while they are settled
                                            # (one a signal handler the cleanup mask does not block raises,
                                            # for example; a caller's handler there is the caller-handler
                                            # residual) finds them still in
                                            # place, and the except below reads them again and carries them
                                            # and this shell's lines along its chain onto it before it
                                            # propagates. Residual, inferred from the control flow: an
                                            # exception raised inside that except before its carry is done
                                            # is exit table row X6, and a trace function raising at the try
                                            # below, before the settlement begins, is exit table row X7;
                                            # a failed reap is stated on the carried line only where it is stated above.
                                            try:
                                                kill_unknown, kill_alive = _shell_unread(p.pid)
                                                active = sys.exception()
                                                own_line = _carry_shell_lines(active, shell, caller_exception)
                                                if kill_unknown or (kill_alive and own_line):
                                                    unknown_exc = _UnparsableStat(
                                                        kill_unknown, [], _unparsed_entries(p.pid, _KILL_UNKNOWN),
                                                        _SCAN_PARSED_LATER.get(p.pid, []))
                                                    if kill_alive:
                                                        unknown_exc.add_note(_ALIVE_NOTE)
                                                    if not reaped and (active is None or active is caller_exception):
                                                        unknown_exc.add_note(_REAP_NOTE)
                                                    _settle_unparsable(unknown_exc, active, caller_exception, shell,
                                                                       results)
                                            except BaseException as interrupted:
                                                # The line settled above, raised for this shell, is merged
                                                # into itself here, which names each entry once.
                                                own_line = _carry_shell_lines(interrupted, shell, caller_exception)
                                                kill_unknown, kill_alive = _shell_unread(p.pid)
                                                if kill_unknown or (kill_alive and own_line):
                                                    carried = _UnparsableStat(
                                                        kill_unknown, [], _unparsed_entries(p.pid, _KILL_UNKNOWN),
                                                        _SCAN_PARSED_LATER.get(p.pid, []))
                                                    if kill_alive:
                                                        carried.add_note(_ALIVE_NOTE)
                                                    _settle_unparsable(carried, interrupted, caller_exception,
                                                                       shell, results)
                                                raise
                                            finally:
                                                _KILL_UNKNOWN.pop(p.pid, None)
                                                _SCAN_UNREAD.pop(p.pid, None)
                                                _KILL_ALIVE.pop(p.pid, None)
                                                _SCAN_UNPARSED.pop(p.pid, None)
                                                _SCAN_PARSED_LATER.pop(p.pid, None)
            with open(out_path, encoding="utf-8", errors="replace") as fh:
                out = fh.read()
            with open(err_path, encoding="utf-8", errors="replace") as fh:
                err = fh.read() + timed_out
            with open(log, encoding="utf-8") as fh:
                records = [json.loads(line) for line in fh if line.strip()]
            results.append({"shell": shell, "rc": rc, "stdout": out, "stderr": err, "contained": contained,
                            "killed": killed, "reaped": reaped,
                            "session": p.pid, "calls": ["STUB " + shlex.join(r) for r in records], "argv": records})
        finally:
            # The mask is restored even when _rmtree raises. spawn_mask is
            # authoritative when set: it was recorded before anything was
            # blocked, while cleanup_mask is a later observation that can
            # include the three if the restore at the top of the try was
            # skipped (for example a non-cleanup handler raising between the
            # spawn and that restore), so spawn_mask is restored first and
            # cleanup_mask only when the spawn never recorded one. On the
            # main thread (the deferral belongs to it alone), the recorded
            # signal is then taken before the flag is cleared, in the same
            # protected region as the restore, so a signal the restore itself
            # delivered is recorded while still active and neither wiped nor
            # skipped; it is raised here, after the restore, as the
            # _Terminated _on_signal would have raised (replacing, with
            # chaining, an exception already propagating: exit table row X4).
            # This clearing covers every path that reaches this finally, including
            # reentry for the next shell and the self-test clones; a raise at the
            # try that opens it is exit table row X8, and one at the try that opens
            # the settlement exit table row X7.
            # An exception the temp removal, the mask restore (where a SIGINT
            # blocked during the cleanup is delivered) or the drain raises over
            # this shell's unparsable stat line is exit table row X3 or X4; the
            # caller's own handled exception re-raised there (a caller signal
            # handler raising the object the caller was handling when it called
            # run) is exit table row X5.
            try:
                try:
                    try:
                        # One carry for every exit. An exception already in
                        # flight here (raised in the finally that pops the records, at the close
                        # of the output files, or anywhere else in the try above) is carried this
                        # shell's lines before the cleanup runs (exit table row X3), subject to
                        # exit table rows X6, X7 and X12;
                        # an exception this carry raises is carried by the except below. The caller's own handled exception, which sys.exception()
                        # returns here when nothing is in flight, gets none: it is not this run's
                        # (re-raised at the record pop or the output close, exit table row X5).
                        # A trace function raising at the try that opens this cleanup is exit
                        # table row X8.
                        in_flight = sys.exception()
                        if in_flight is not None and in_flight is not caller_exception:
                            _carry_shell_lines(in_flight, shell, caller_exception)
                    finally:
                        _rmtree(tmp)
                finally:
                    try:
                        if spawn_mask is not None:
                            signal.pthread_sigmask(signal.SIG_SETMASK, spawn_mask)
                        elif cleanup_mask is not None:
                            signal.pthread_sigmask(signal.SIG_SETMASK, cleanup_mask)
                    finally:
                        # Drain after mask restoration, including a signal
                        # recorded between the initial take and deactivation.
                        if threading.current_thread() is threading.main_thread():
                            _drain_deferral(caller_exception)
            except BaseException as late:
                # An exception raised during this carry (a signal handler run there, for
                # example) is exit table row X10. Stated, not closed: this carry has no
                # retry, and a retry's own jump back would be such a point again (exit table
                # row X12).
                _carry_shell_lines(late, shell, caller_exception)
                raise
    return results


def _printable(line: str) -> str:
    """Control characters escaped, so the command's output cannot rewrite the report on a terminal."""
    return "".join(c if c.isprintable() or c == "\t" else repr(c)[1:-1] for c in line)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("--shell", choices=("bash", "sh", "both"), default="both")
    ap.add_argument("--stub", action="append", default=[], help="an extra executable name to stub")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("command", nargs="?")
    args = ap.parse_args(argv)
    if args.self_test:
        return _self_test()
    if not args.command:
        ap.error("a command string is required")
    for name in args.stub:  # a plain name only: it becomes a file in the PATH dir
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or name in ("bash", "sh") + WHITELIST:
            print(f"ERROR: --stub {name!r}: not a plain executable name, or a name the tool reserves.", file=sys.stderr)
            return 2
    stubs = tuple(dict.fromkeys(DEFAULT_STUBS + tuple(args.stub)))
    shells = ("bash", "sh") if args.shell == "both" else (args.shell,)
    failed = None
    try:
        results = run(args.command, shells, stubs)
    except _UnparsableStat as exc:
        # Raised by _run_shells once the kill and the reap of the shell whose cleanup read the line have run:
        # that shell's session could not be read, so its containment is not shown and it has no report. The
        # reports of the shells that finished before it are printed first, then the ERROR line below.
        failed, results = exc, getattr(exc, "results", [])
    uncontained = False
    for r in results:
        print(f"== {r['shell']} rc={r['rc']}")
        uncontained = uncontained or not r["contained"] or not r["reaped"]
        if r["killed"]:
            print(f"WARNING: {r['killed']} process(es) were still running {GRACE_SECONDS:.0f}s after the command "
                  f"ended and were killed; a call they would have made is missing")
        if not r["contained"]:
            print("WARNING: processes of this run were still alive at the kill deadline")
        if not r["reaped"]:
            print("WARNING: shell could not be reaped within the cleanup deadlines")
        for c in r["calls"]:
            print("STUB " + _printable(c[5:]))  # a call argument cannot forge a report line
        # The command's own output is prefixed, so it cannot pass for a report line.
        for label in ("stdout", "stderr"):
            if r[label]:
                print(f"-- {label}\n" + "\n".join("| " + _printable(line)
                                                       for line in r[label].rstrip("\n").split("\n")))
    if failed is not None:
        # One line: the entries, any note on the exception (such as processes still alive at the kill
        # deadline, or a failed reap), the shell, and each later shell, which was not started.
        name = getattr(failed, "shell", None)
        label = f"the {name} run" if name else "the run"
        later = shells[shells.index(name) + 1:] if name in shells else ()
        sys.stdout.flush()
        print("ERROR: " + "; ".join([str(failed)] + getattr(failed, "__notes__", []))
              + f"; containment of {label} could not be shown"
              + "".join(f"; the {shell} run was not started" for shell in later), file=sys.stderr)
        return 3
    return 3 if uncontained else 0  # an uncontained run is not a normal result


# The loaded-host reproduction: adopt an exited orphan (PR_SET_CHILD_SUBREAPER, 36). waitid(WNOWAIT) observes
# its exit without reaping it; reap only after checking the real zombie. Where the subreaper cannot be set (a
# non-Linux host, or a container that blocks prctl), the probe says so and why, and runs nothing.
SLOW_REAPER_PROBE = r"""
import ctypes, json, os, runpy, sys, types
try:
    adopted = ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0) == 0
    reason = "" if adopted else "prctl(PR_SET_CHILD_SUBREAPER) failed: " + os.strerror(ctypes.get_errno())
except (AttributeError, OSError, TypeError) as exc:
    adopted, reason = False, "prctl(PR_SET_CHILD_SUBREAPER) unavailable: " + repr(exc)
if not adopted:
    print(json.dumps(dict(adopted=False, reason=reason)))
    sys.exit(0)
tool = runpy.run_path(sys.argv[1], run_name="run_shell_stubbed_probe")
readfd, writefd = os.pipe()
middle = os.fork()
if middle == 0:
    os.close(readfd)
    os.setsid()
    child = os.fork()
    if child == 0:
        os._exit(0)
    os.write(writefd, str(child).encode())
    os._exit(0)
os.close(writefd)
child = int(os.read(readfd, 100))
os.close(readfd)
os.waitpid(middle, 0)
# WNOWAIT leaves a real, adopted zombie for the single scan under test.
os.waitid(os.P_PID, child, os.WEXITED | os.WNOWAIT)
contained = tool["_kill_session"](middle)
members = tool["_session_members"](middle)
zombies = [pid for pid, state in members if state == "Z"]
scans, waits = [], []
fn = tool["_session_survivors"]
g = dict(fn.__globals__)
def scan(sid):
    scans.append(sid)
    if len(scans) != 1:
        raise AssertionError("zombie caused another scan")
    return tool["_session_members"](sid)
def sleep(seconds):
    waits.append(seconds)
    raise AssertionError("zombie caused retry sleep")
g.update(_session_members=scan,
         time=types.SimpleNamespace(monotonic=g["time"].monotonic, sleep=sleep))
call = types.FunctionType(fn.__code__, g, fn.__name__, fn.__defaults__)
try:
    try:
        survivors = call(middle)
    except AssertionError:
        survivors = None
    print(json.dumps(dict(adopted=True, contained=contained, zombies=zombies, survivors=survivors,
                         scans=len(scans), retried=bool(waits))))
finally:
    os.waitpid(child, 0)
"""


# Self-test ceilings are monotonic liveness guards, not latency requirements.
# 120s is four times the ordinary command budget; compound probes get 300s.
# An independent supervisor bounds the complete self-test, including cleanup,
# to 420s execution plus 120s emergency cleanup, below the 600s gate wrapper.
# A deadline breach aborts with a named failure rather than accumulating waits.
TEST_WAIT = 120.0
TEST_PROCESS_WAIT = 300.0


def _test_children(pid):
    try:
        with open(f"/proc/{pid}/task/{pid}/children") as stream:
            return [int(value) for value in stream.read().split()]
    except FileNotFoundError:
        return []


def _test_stage(name):
    # Append, so a write torn by the supervisor's kill leaves the previous
    # complete line as the one it reports.
    # Best effort: a failed record must not change the outcome.
    # A leading newline ends any earlier short write, so a later record never
    # completes it into a fused name.
    path = globals().get("_TEST_IN_FLIGHT")
    if path:
        try:
            fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
            try:
                os.write(fd, ("\n" + name + "\n").encode())
            finally:
                os.close(fd)
        except OSError:
            pass


def _test_in_flight(parent):
    try:
        with open(os.path.join(parent, "in-flight"), "rb") as stream:
            lines = [line for line in stream.read().split(b"\n")[:-1] if line]
        return lines[-1].decode() if lines else "unrecorded"
    except (OSError, UnicodeDecodeError):
        return "unrecorded"


def _ready_time(path):
    """The monotonic time a ready file at path records, or None while it records none.

    The file holds a pid, a time and a final newline, written in one write. An empty or unreadable file,
    one without the final newline (not yet complete), one with other than two fields, and a time that is
    not a finite number all count as not ready."""
    try:
        with open(path, "rb") as stream:
            data = stream.read()
    except OSError:
        return None
    fields = data.decode("utf-8", "replace").split()
    if not data.endswith(b"\n") or len(fields) != 2:
        return None
    try:
        value = float(fields[1])
    except ValueError:
        return None
    return value if abs(value) < float("inf") else None


def _supervise_test(callback, ceiling, name, cleanup_wait=TEST_WAIT, report=True):
    """Supervise the entire test, including waits inside production cleanup.

    Only self-test callers use this Linux subreaper. The supervising process
    never runs the callback or its mocks. Stop parents before enumerating their
    children, then kill and reap the owned tree, including separate sessions.
    The private directory belongs to this supervisor, not the blocked worker.
    """
    import ctypes
    previous = ctypes.c_int()
    reason = ""
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        if (libc.prctl(37, ctypes.byref(previous), 0, 0, 0) != 0
                or libc.prctl(36, 1, 0, 0, 0) != 0):
            reason = "child subreaper prctl failed: " + os.strerror(ctypes.get_errno())
    except (AttributeError, OSError, TypeError) as exc:
        reason = "child subreaper prctl unavailable: " + repr(exc)
    # Without adoption, retain the parent's fork/wait deadline and best-effort
    # tree cleanup, but do not claim the subreaper-dependent checks ran.
    original_children = set(_test_children(os.getpid()))
    parent = tempfile.mkdtemp(prefix="shell-self-test-supervised-")
    worker, status, failure = None, None, None
    clean = False
    unverified = False
    def owned():
        return [pid for pid in _test_children(os.getpid())
                if pid not in original_children]
    def stop_tree(pid):
        try:
            os.kill(pid, signal.SIGSTOP)
        except ProcessLookupError:
            return
        for child in _test_children(pid):
            stop_tree(child)
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        sys.stdout.flush()
        sys.stderr.flush()
        worker = os.fork()
        if worker == 0:
            try:
                tempfile.tempdir = parent
                os.environ["TMPDIR"] = parent
                globals()["_TEST_SUBREAPER_SKIP"] = reason
                globals()["_TEST_IN_FLIGHT"] = os.path.join(parent, "in-flight")
                rc = callback()
            except BaseException:
                import traceback
                traceback.print_exc()
                rc = 1
            sys.stdout.flush()
            sys.stderr.flush()
            os._exit(rc)
        deadline = time.monotonic() + ceiling
        while True:
            done, status = os.waitpid(worker, os.WNOHANG)
            if done:
                break
            if time.monotonic() >= deadline:
                failure = name
                break
            time.sleep(0.02)
    finally:
        # This deadline is independent of every production cleanup function.
        end = time.monotonic() + cleanup_wait
        if reason and worker in owned():
            unverified = True
            # Kill only the pipe owner first. Its watcher must remain
            # runnable to sweep sessions orphaned outside this supervisor.
            try:
                os.kill(worker, signal.SIGKILL)
            except ProcessLookupError:
                pass
            # Without adoption we cannot prove when the sweep finishes;
            # give it the remaining cleanup budget before stopping trees.
            while time.monotonic() < end:
                time.sleep(min(0.02, max(0.0, end - time.monotonic())))
        while owned():
            for pid in owned():
                stop_tree(pid)
            for pid in owned():
                try:
                    os.waitpid(pid, os.WNOHANG)
                except ChildProcessError:
                    pass
            if not owned() or time.monotonic() >= end:
                break
            time.sleep(0.02)
        clean = not owned()
        if failure:
            # Name the check the killed worker last started.
            name += ":in-flight=" + _test_in_flight(parent)
            failure = name
        _rmtree(parent)
        clean = clean and not os.path.exists(parent)
        if not reason:
            libc.prctl(36, previous.value, 0, 0, 0)
    if unverified:
        clean = False
        failure = name + ":cleanup-unverified"
    elif not clean:
        failure = name + ":cleanup"
    if failure and report:
        print(f"run-shell-stubbed self-test: FAIL {[failure]}", flush=True)
    rc = 1 if failure else os.waitstatus_to_exitcode(status)
    return rc, failure, clean


# The inner hang limit of _cleanup_deadline_check has to cover the fork of the inner supervisor, _prepare,
# the bash spawn, the 0.1 s wait and a /proc scan before the modelled kill writes its ready file. Each of
# those slows down on a loaded host, so a fixed 3.0 s limit can expire first for reasons unrelated to the
# code. The limit is therefore the base plus CLEANUP_HANG_SCALE times the time the same steps took just
# before (a supervised run of a bash `true`), capped so the case stays well inside the self-test's own
# execution deadline.
# A live wall-clock bound cannot be both tight and independent of load on a loaded host: a gate run failed
# with the probe ready at 0.57 s of 18.78 s, so its stretch came after readiness, during the inner
# supervisor's kill, cleanup and return. The proof is therefore split in two parts, and both are kept. The
# hung probe's life has three phases: from the inner fork to the ready write, from the ready write to the
# inner supervisor's first signal (the kill), and from the kill to the inner supervisor's return.
# (a) The live case, _cleanup_deadline_check, proves that the public self-test supervisor bounds a kill
#     hanging in run's cleanup at all, and that a wiring regression is caught. It passes only when the inner
#     supervisor kills the hung probe and reports self-test-execution-deadline, the probe exits zero, and
#     the case reaches its success decision less than CLEANUP_HANG_EMERGENCY after a time taken just
#     before the outer supervisor forks the probe. That emergency limit is a generous wall-clock bound and
#     the live case's only bound, on all three phases together and on the case's processing after them:
#     in the live case the kill-to-return phase is bounded only by CLEANUP_HANG_EMERGENCY. The bound is
#     enforced on the success path as well as while the probe runs: the outer supervisor kills a probe
#     still running at it, and a success decided at or after it fails too. The time for that decision is
#     taken just before it, after the outer supervisor has returned, the ready file has been read and its
#     temporary file closed, so a completion the supervisor's polling observed late and readiness
#     processing that crosses the bound both fail. Either way the stage is
#     host-exhausted-or-wiring-regression, a failure and never a pass: with the supervisor wiring removed the
#     probe hangs in the kill for good and always ends there, and a host exhausted for that long ends there
#     too. The live case does not assert how tight any phase is under load; its reason still reports the
#     elapsed and ready times for diagnosis.
# (b) _hang_bound_outcomes bounds the ready-to-kill and kill-to-return phases in a model: deterministic runs
#     of _self_test over _supervise_test with a stubbed clock that gains a step at each of the supervisor's
#     sleeps, stand-in ready times and a worker that hangs for good. It pins the clock at the kill
#     (killed-at) and when the supervisor returns (returned-at), and checks that the return lies within the
#     hang limit plus CLEANUP_HANG_MARGIN of readiness. Its values are compared with HANG_BOUND_EXPECTED by
#     the self-test check hang-bound-tight, and with values written apart by the unit test
#     test_run_shell_stubbed_hang_bound_tightness. A removed or loosened bound, or a cleanup that polls
#     longer after the kill, changes those values. The model counts the supervisor's polls, not real time:
#     kill-to-return work that does not poll (a slow /proc read, the reap of a real run tree) is not seen
#     there. The first phase is bounded by the hang limit itself, measured from the inner fork.
# The outer supervisor's cleanup after a kill gets CLEANUP_HANG_CLEANUP_WAIT rather than 5.0 s, because a
# loaded gate run reported clean=False after a kill: its 5.0 s ended before the probe's tree and directory
# were shown gone. The case's worst case (30 s calibration and 5 s cleanup, then 90 s and 20 s) stays well
# inside the self-test's execution deadline. This reduces the case's load sensitivity; it does not remove
# it: a probe kept by load from ending within CLEANUP_HANG_EMERGENCY, load between the inner fork and the
# ready write longer than the hang limit (stage before-kill), a cleanup longer than
# CLEANUP_HANG_CLEANUP_WAIT, and a calibration longer than CLEANUP_HANG_CAP still fail the case.
CLEANUP_HANG_BASE = 3.0
CLEANUP_HANG_SCALE = 4.0
CLEANUP_HANG_CAP = 30.0
CLEANUP_HANG_MARGIN = 7.0
CLEANUP_HANG_EMERGENCY = 90.0
CLEANUP_HANG_CLEANUP_WAIT = 20.0


def _cleanup_hang_limit(measured):
    """The inner hang limit after a calibration that took measured seconds: the base plus the scale times
    measured, capped."""
    return min(CLEANUP_HANG_CAP, CLEANUP_HANG_BASE + CLEANUP_HANG_SCALE * measured)


def _cleanup_deadline_check() -> str:
    """The cleanup-hang-deadline case, part (a) of the proof described above CLEANUP_HANG_BASE: a kill that
    hangs inside run's cleanup is bounded at all by the public self-test supervisor, and a wiring regression
    is caught. Its only bound is CLEANUP_HANG_EMERGENCY, measured from a time taken just before the outer
    supervisor forks the probe to a time taken just before the success decision, on the hung probe's whole
    life and the case's processing after it: the inner fork to the ready write, the ready write to the
    kill, the kill to the inner supervisor's return, then the outer supervisor's return, the ready-file
    read and the close of its temporary file. In the live case the kill-to-return time is bounded only by
    CLEANUP_HANG_EMERGENCY. It does not assert how tight any phase is under load;
    part (b), _hang_bound_outcomes with a stubbed clock, bounds the ready-to-kill and kill-to-return phases
    in a model. Returns "" when it passes, else a reason naming the stage reached (calibration,
    host-exhausted-or-wiring-regression, before-kill, cleanup, inner-deadline-missing,
    inner-deadline-unnamed or probe-exit-N, N being the probe's exit code) and the elapsed time; every
    reason after calibration also gives the time the ready file records (or never), the hang limit and the
    calibration time, while the calibration reason carries only rc, failure, clean and elapsed. A failure at
    the emergency bound, which names the check in flight, is the host-exhausted-or-wiring-regression stage
    whether or not the ready file was written, even with a cleanup suffix after it. So is a success decided
    CLEANUP_HANG_EMERGENCY or more after that time: the time is taken just before the success decision,
    after the outer supervisor returns, the ready file is read and its temporary file is closed, so neither
    a completion the supervisor's polling observed at or after the bound nor readiness processing that
    crosses the bound passes. Otherwise a ready file that records no time (_ready_time) is the before-kill
    stage, and a failure naming only a cleanup or an unverified cleanup is the cleanup stage."""
    start = time.monotonic()

    def calibrate():
        globals().update(GRACE_SECONDS=0)
        with _self_test_limits():
            run("true", shells=("bash",))
        return 0
    rc, failure, clean = _supervise_test(
        calibrate, CLEANUP_HANG_CAP, "cleanup-hang-calibration",
        cleanup_wait=5.0, report=False)
    measured = time.monotonic() - start
    if rc != 0 or failure is not None or not clean:
        return (f"stage=calibration rc={rc} failure={failure} clean={clean} "
                f"elapsed={measured:.2f}s")
    hang = _cleanup_hang_limit(measured)
    # Exercise the public self-test supervisor, not just its helper.
    # A second supervisor bounds this regression if that wiring is removed.
    with tempfile.NamedTemporaryFile() as ready:
        def probe():
            def blocked():
                globals().update(GRACE_SECONDS=0)
                with _self_test_limits():
                    def failed_kill(sid):
                        with open(ready.name, "w") as stream:
                            stream.write(f"{sid} {time.monotonic():.3f}\n")
                        # The reap after the kill is bounded, so a kill that
                        # merely fails does not hang the cleanup; the
                        # modelled hang sits in the kill itself, which this
                        # supervisor must still bound.
                        while True:
                            time.sleep(60)
                    globals()["_kill_session"] = failed_kill
                    run("sleep 3600", shells=("bash",))
                return 0
            globals().update(TEST_WAIT=0.1, TEST_PROCESS_WAIT=hang - 0.1,
                             _self_test_worker=blocked)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                rc = _self_test()
            if rc != 1:
                return 2
            return 0 if "self-test-execution-deadline" in output.getvalue() else 3
        # Part (a): the emergency bound is the outer supervisor's only bound, measured from a time taken
        # before its fork and enforced on the success path too (late, below): the supervisor checks it
        # only while the probe runs, so a completion its polling observes late would otherwise pass. No
        # tight bound is measured live; part (b) bounds the later phases with a stubbed clock.
        forked_by = time.monotonic()
        rc, failure, clean = _supervise_test(
            probe, CLEANUP_HANG_EMERGENCY, "cleanup-hang-regression-wrapper",
            cleanup_wait=CLEANUP_HANG_CLEANUP_WAIT, report=False)
        written = _ready_time(ready.name)
    elapsed = time.monotonic() - start
    # Lateness is measured from forked_by just before the success decision, after the ready-file read and
    # the close of the temporary file, so processing that crosses the bound after the supervisor returns
    # fails as a late return does.
    late = time.monotonic() - forked_by >= CLEANUP_HANG_EMERGENCY
    if rc == 0 and failure is None and clean and written is not None and not late:
        return ""
    if late or (failure is not None and ":in-flight=" in failure):
        # The emergency bound was reached: the outer supervisor killed the probe, or the success decision
        # came at or after the bound, a success included, whether the outer supervisor returned late or
        # the ready-file read and the close of its temporary file crossed it. The case did not end within
        # the bound. That names a wiring regression or an exhausted host, never a pass; a cleanup suffix
        # added after the name of the check in flight does not change that.
        stage = "host-exhausted-or-wiring-regression"
    elif written is None:
        stage = "before-kill"
    elif failure is not None and failure.endswith((":cleanup", ":cleanup-unverified")):
        # The probe ended in time, but its process tree or private directory was not shown to be gone.
        stage = "cleanup"
    elif rc == 2:
        stage = "inner-deadline-missing"
    elif rc == 3:
        stage = "inner-deadline-unnamed"
    else:
        stage = f"probe-exit-{rc}"
    ready_at = "never" if written is None else f"{written - start:.2f}s"
    return (f"stage={stage} rc={rc} failure={failure} clean={clean} elapsed={elapsed:.2f}s "
            f"ready-at={ready_at} hang-limit={hang:.2f}s calibration={measured:.2f}s")


def _in_flight_stages_check():
    # A deadline failure names the check in flight. Stub the worker and the
    # clock: the deadline passes only once the stub has recorded its stages,
    # so no stage write races a wall-clock ceiling.
    import types
    fn = _supervise_test
    g = dict(fn.__globals__)
    g["_test_stage"] = types.FunctionType(
        _test_stage.__code__, g, _test_stage.__name__, _test_stage.__defaults__)
    with tempfile.NamedTemporaryFile() as ready:
        reads = []
        def clock():
            # The first read sets the deadline: real time, so a stub that is
            # already ready cannot push the deadline away.
            reads.append(None)
            ready.seek(0)
            return time.monotonic() + (TEST_WAIT if len(reads) > 1 and ready.read() else 0.0)
        g["time"] = types.SimpleNamespace(monotonic=clock, sleep=time.sleep)
        supervise = types.FunctionType(fn.__code__, g, fn.__name__, fn.__defaults__)
        for stage, recorded, expected in (
                ("none", (), "stage-probe:in-flight=unrecorded"),
                ("one", ("a",), "stage-probe:in-flight=a"),
                ("latest", ("a", "b"), "stage-probe:in-flight=b"),
                ("torn", ("a",), "stage-probe:in-flight=a"),
                ("short", ("b",), "stage-probe:in-flight=b"),
                ("exits", ("a",), None)):
            ready.seek(0)
            ready.truncate()
            reads.clear()
            def worker():
                if stage == "short":
                    # A short write of one stage, then a later stage.
                    g["os"] = types.SimpleNamespace(
                        **{**vars(os), "write": lambda fd, data: os.write(fd, data[:3])})
                    g["_test_stage"]("alpha")
                    g["os"] = os
                for name in recorded:
                    g["_test_stage"](name)
                if stage == "exits":
                    return 0
                if stage == "torn":
                    with open(g["_TEST_IN_FLIGHT"], "a") as stream:
                        stream.write("b")
                with open(ready.name, "w") as stream:
                    stream.write(stage)
                while True:
                    time.sleep(60)
            rc, failure, clean = supervise(
                worker, TEST_WAIT, "stage-probe", cleanup_wait=5.0, report=False)
            if failure != expected or not clean or rc != (0 if expected is None else 1):
                return False
    return True


# The stand-in clock of _hang_bound_outcomes gains HANG_BOUND_STEP at each sleep of the supervisor, and
# raises once when it reaches HANG_BOUND_STOP before a kill is recorded, so a removed bound fails instead of
# hanging the self-test, and the stop never fires during the supervisor's cleanup.
HANG_BOUND_STEP = 0.5
HANG_BOUND_STOP = 100.0


def _hang_bound_outcomes():
    """Part (b) of the cleanup-hang proof described above CLEANUP_HANG_BASE: in a model, the tightness of
    the ready-to-kill and kill-to-return phases, which the live case, _cleanup_deadline_check, bounds only by
    CLEANUP_HANG_EMERGENCY. Returns [calibration, ready-at, hang-limit, rc, deadline-named, killed-at,
    returned-at, within] for each case, then [check, exception name or None] for each check of the stand-in
    clock's stop, then [content, result] for each _ready_time input.

    Each case runs the public wiring, a clone of _self_test, over a clone of _supervise_test, with the
    globals the live case's probe sets: TEST_WAIT 0.1 and TEST_PROCESS_WAIT the hang limit less 0.1, the
    hang limit being _cleanup_hang_limit of the case's calibration time. The supervisor's clock is a
    stand-in: it reads 0.0 at the fork and gains HANG_BOUND_STEP at each sleep, so each check of its loop
    sees the next step. The worker is a real forked process that hangs for good, as the modelled kill does
    once it has written its ready file; ready-at is a stand-in for the time that file records, at or after
    the fork. The clone's os.kill records the clock at the first signal (the kill), so killed-at is the
    check at which the bound fired. After a SIGKILL it waits, in real time and without reaping, for the
    killed process to exit, so the supervisor's next reap finds it and the number of cleanup polls does not
    depend on how fast the host delivers the kill. returned-at is the clock when the supervisor clone
    returns to _self_test, so returned-at less killed-at is the kill-to-return phase counted in the
    supervisor's polls. deadline-named is whether _self_test's output names self-test-execution-deadline.
    within is whether returned-at lies within the hang limit plus CLEANUP_HANG_MARGIN of ready-at. The model
    counts polls, not real time: kill-to-return work that does not poll (a slow /proc read, the reap of a
    real run tree) is not seen here, and the live case bounds it only by CLEANUP_HANG_EMERGENCY.

    The stand-in clock raises once at HANG_BOUND_STOP, but only while no kill is recorded, so it can fire
    while the supervisor's loop waits for its bound and never during its cleanup. A removed bound never
    kills in the loop: the clock raises, the supervisor's cleanup kills the worker, and _self_test reports
    the error, so deadline-named and within are False and returned-at is None. The stop checks set the
    clock one step before HANG_BOUND_STOP and sleep once: with no kill recorded (stop-before-kill) the sleep
    raises RuntimeError; with a kill recorded through the stand-in os.kill (signal 0 to this process, which
    sends nothing) it does not (stop-after-kill). A loosened bound moves killed-at, and a cleanup that polls
    longer after the kill moves returned-at."""
    import types
    outcomes = []

    def stand_ins():
        clock, killed, stopped = [0.0], [], []
        def sleep(seconds):
            time.sleep(seconds)
            clock[0] += HANG_BOUND_STEP
            # Disarmed once a kill is recorded: the stop fires only while the loop waits for the bound.
            if clock[0] >= HANG_BOUND_STOP and not stopped and not killed:
                stopped.append(clock[0])
                raise RuntimeError("no bound fired before the stand-in clock's stop")
        def kill(pid, sig):
            if not killed:
                killed.append(clock[0])
            os.kill(pid, sig)
            if sig == signal.SIGKILL:
                # Wait for the exit without reaping it, so the supervisor's own reap finds it at once.
                with contextlib.suppress(ChildProcessError):
                    os.waitid(os.P_PID, pid, os.WEXITED | os.WNOWAIT)
        return clock, killed, sleep, kill

    for measured, ready_at in ((0.0, 0.0), (0.0, 2.5), (0.37, 0.0), (0.37, 4.0), (10.0, 0.0), (10.0, 29.5)):
        hang = _cleanup_hang_limit(measured)
        clock, killed, sleep, kill = stand_ins()
        def worker():
            while True:
                time.sleep(60)
        g = dict(_supervise_test.__globals__)
        g["time"] = types.SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep)
        g["os"] = types.SimpleNamespace(**{**vars(os), "kill": kill})
        supervise = types.FunctionType(_supervise_test.__code__, g, _supervise_test.__name__,
                                       _supervise_test.__defaults__)
        returned = []
        def supervised(*args, _supervise=supervise, _clock=clock, _returned=returned, **kwargs):
            answer = _supervise(*args, **kwargs)
            _returned.append(_clock[0])
            return answer
        h = dict(_self_test.__globals__)
        h.update(_supervise_test=supervised, _self_test_worker=worker, TEST_WAIT=0.1,
                 TEST_PROCESS_WAIT=hang - 0.1)
        public = types.FunctionType(_self_test.__code__, h, _self_test.__name__, _self_test.__defaults__)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            rc = public()
        at = killed[0] if killed else None
        back = returned[0] if returned else None
        outcomes.append([measured, ready_at, round(hang, 2), rc,
                         "self-test-execution-deadline" in output.getvalue(), at, back,
                         back is not None and back - ready_at <= hang + CLEANUP_HANG_MARGIN])
    for check, kill_first in (("stop-before-kill", False), ("stop-after-kill", True)):
        clock, killed, sleep, kill = stand_ins()
        if kill_first:
            kill(os.getpid(), 0)
        clock[0] = HANG_BOUND_STOP - HANG_BOUND_STEP
        try:
            sleep(0)
            outcomes.append([check, None])
        except RuntimeError as exc:
            outcomes.append([check, type(exc).__name__])
    with tempfile.TemporaryDirectory(prefix="ready-time-") as where:
        path = os.path.join(where, "ready")
        outcomes.append(["missing", _ready_time(path)])
        for content in (b"", b"4242", b"4242 12.5", b"4242 12.5\n", b"4242 x\n", b"4242 nan\n",
                        b"4242 inf\n", b"1 2 3\n"):
            with open(path, "wb") as stream:
                stream.write(content)
            outcomes.append([content.decode(), _ready_time(path)])
    return outcomes


# What _hang_bound_outcomes returns when the public supervisor's bound fires at the first check at or past
# the hang limit, its cleanup returns with no further poll, the stand-in clock's stop is disarmed by a kill,
# and _ready_time behaves as its docstring states.
HANG_BOUND_EXPECTED = [
    [0.0, 0.0, 3.0, 1, True, 3.0, 3.0, True],
    [0.0, 2.5, 3.0, 1, True, 3.0, 3.0, True],
    [0.37, 0.0, 4.48, 1, True, 4.5, 4.5, True],
    [0.37, 4.0, 4.48, 1, True, 4.5, 4.5, True],
    [10.0, 0.0, 30.0, 1, True, 30.0, 30.0, True],
    [10.0, 29.5, 30.0, 1, True, 30.0, 30.0, True],
    ["stop-before-kill", "RuntimeError"], ["stop-after-kill", None],
    ["missing", None], ["", None], ["4242", None], ["4242 12.5", None], ["4242 12.5\n", 12.5],
    ["4242 x\n", None], ["4242 nan\n", None], ["4242 inf\n", None], ["1 2 3\n", None],
]


def _hang_bound_check():
    try:
        return _hang_bound_outcomes() == HANG_BOUND_EXPECTED
    except Exception:
        # A stand-in that no longer fits the supervisor fails closed.
        return False


def _self_test() -> int:
    try:
        # 420s execution + 120s emergency cleanup is below the 600s wrapper.
        return _supervise_test(
            _self_test_worker, TEST_PROCESS_WAIT + TEST_WAIT,
            "self-test-execution-deadline")[0]
    except BaseException as exc:
        print(f"run-shell-stubbed self-test: FAIL ['self-test-supervision: {exc!r}']")
        return 1


def _fixture_identity(pid):
    """Return the session leader's Linux start time, or None."""
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as stream:
            fields = stream.read().rsplit(")", 1)[1].split()
        return fields[19] if int(fields[3]) == pid else None
    except (OSError, ValueError, IndexError):
        return None


def _fixture_watch():
    """A pipe-owned supervisor kills registered sessions when the test dies.

    Registration happens before exec, so SIGKILL between spawn and wait cannot
    strand a fixture. Children close the writer at exec; only this test owns it.
    This is test scaffolding, independent of the production cleanup under test.
    Its preexec_fn selects fork plus exec instead of posix_spawn/vfork.
    Registration includes the leader's start time to reject reused session IDs.
    """
    readfd, writefd = os.pipe()
    watcher = os.fork()
    if watcher == 0:
        os.close(writefd)
        os.setsid()
        sessions, data = {}, b""
        try:
            while True:
                chunk = os.read(readfd, 4096)
                if not chunk:
                    break
                data += chunk
                while b"\n" in data:
                    line, data = data.split(b"\n", 1)
                    sid, started = line.decode().split()
                    sessions[int(sid)] = started
            deadline = time.monotonic() + TEST_WAIT
            while sessions and time.monotonic() < deadline:
                sessions = {sid: started for sid, started in sessions.items()
                            if _fixture_identity(sid) in (started, None)}
                # An entry whose stat line cannot be parsed is never signalled, and while one
                # remains the sessions are not known to be empty, so the watch goes on to its deadline.
                live, unknown = [], []
                for sid in sessions:
                    found, unread = _session_scan(_session_members, sid)
                    live += [(sid, pid) for pid, state in found if state not in ("Z", "X")]
                    unknown += unread
                if not live and not unknown:
                    break
                # Stop all before killing any, including job-control groups.
                for sig in (signal.SIGSTOP, signal.SIGKILL):
                    for sid, pid in live:
                        if _fixture_identity(sid) not in (sessions[sid], None):
                            continue
                        try:
                            os.kill(pid, sig)
                        except ProcessLookupError:
                            pass
                time.sleep(0.02)
        finally:
            os._exit(0)
    os.close(readfd)
    return watcher, writefd


@contextlib.contextmanager
def _fixture_lifetime():
    watcher, writer = _fixture_watch()
    saved = subprocess.Popen
    class RegisteredProcess(saved):
        def __init__(self, *args, **kwargs):
            if kwargs.get("start_new_session"):
                before = kwargs.get("preexec_fn")
                def register():
                    pid = os.getpid()
                    started = _fixture_identity(pid)
                    if started is None:
                        raise RuntimeError("fixture leader identity unavailable")
                    os.write(writer, f"{pid} {started}\n".encode())
                    if before is not None:
                        before()
                kwargs["preexec_fn"] = register
            super().__init__(*args, **kwargs)
    subprocess.Popen = RegisteredProcess
    try:
        yield
    finally:
        subprocess.Popen = saved
        os.close(writer)
        os.waitpid(watcher, 0)


def _command_timeout_check(failures):
    # The supervisor's wait is independent of run's timeout. The pipe-owned
    # fixture watchdog also survives SIGKILL of this supervisor or its child.
    probe = r"""
import json, runpy, sys
t = runpy.run_path(sys.argv[1])
with t["_self_test_limits"]() as failures:
    g = t["run"].__globals__
    invoked_run = g["run"]
    # The report comes from the stack of the call that actually prepares the
    # command, not from the name of the object the probe meant to call.
    seen, hooked_prepare = [], g["_prepare"]
    def prepare(*args):
        f = sys._getframe(1)
        while f is not None and not (f.f_code.co_name == "bounded_run" and f.f_globals is g):
            f = f.f_back
        seen.append("" if f is None else f.f_code.co_qualname)
        return hooked_prepare(*args)
    g["_prepare"] = prepare
    r = invoked_run("while :; do ( : ) & done", shells=("bash",), timeout=2)[0]
print(json.dumps(dict(r, run_qualname=seen[0] if seen else "", failures=failures)))
"""
    proc = subprocess.Popen(
        [sys.executable, "-I", "-B", "-c", probe, os.path.abspath(__file__)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, _err = proc.communicate(timeout=TEST_PROCESS_WAIT)
        r = json.loads(out.splitlines()[-1])
        return (proc.returncode == 0 and r["rc"] is None
                and "timed out after 2s" in r["stderr"]
                and r["run_qualname"] == BOUNDED_RUN_QUALNAME
                and r["failures"] == [], r["contained"])
    except (subprocess.TimeoutExpired, ValueError, IndexError, KeyError):
        return False, False
    finally:
        if proc.poll() is None:
            proc.kill()
        try:
            proc.communicate(timeout=TEST_WAIT)
        except subprocess.TimeoutExpired:
            failures.append(("command-timeout-probe-cleanup-wait", False))


# The parent checks require this exact qualname: a suffix match would accept
# any function named bounded_run, not the one _self_test_limits swaps in.
BOUNDED_RUN_QUALNAME = "_self_test_limits.<locals>.bounded_run"


@contextlib.contextmanager
def _self_test_limits():
    # Only self-test execution receives the larger kill budget. A cloned
    # function keeps the production function and its five-second policy intact.
    import types
    saved_run, saved_kill, saved_survivors = run, _kill_session, _session_survivors
    g = dict(saved_kill.__globals__)
    g["time"] = types.SimpleNamespace(
        monotonic=lambda: time.monotonic() / 24, sleep=time.sleep)
    kill = types.FunctionType(saved_kill.__code__, g, saved_kill.__name__,
                              saved_kill.__defaults__)
    failures, allocated = [], []
    saved_prepare = _prepare
    def prepare(tmp, stubs):
        allocated.append(tmp)
        return saved_prepare(tmp, stubs)
    def bounded_run(*args, **kwargs):
        kwargs.setdefault("timeout", TEST_WAIT)
        try:
            results = saved_run(*args, **kwargs)
            if any(not r["contained"] for r in results):
                failures.append(("command-contained", False))
            if any(not r["reaped"] for r in results):
                failures.append(("command-reaped", False))
            return results
        finally:
            if any(os.path.exists(path) for path in allocated):
                failures.append(("allocated-temp-dirs-removed", False))
    def survivors(sid, timeout=TEST_WAIT):
        return saved_survivors(sid, timeout)
    globals().update(run=bounded_run, _kill_session=kill,
                     _session_survivors=survivors, _prepare=prepare)
    try:
        with _fixture_lifetime():
            yield failures
    finally:
        globals().update(run=saved_run, _kill_session=saved_kill,
                         _session_survivors=saved_survivors, _prepare=saved_prepare)


def _background_call_check():
    # A real recorder is held until the production grace loop yields. The
    # lock is released on the first grace sleep; deleting grace cannot pass
    # just because the recorder happened to run early.
    import fcntl
    import types
    saved_shim, saved_time, saved_grace = SHIM, time, GRACE_SECONDS
    with tempfile.NamedTemporaryFile() as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        def release(seconds):
            fcntl.flock(gate, fcntl.LOCK_UN)
            saved_time.sleep(seconds)
        try:
            globals()["SHIM"] = SHIM.replace(
                "import json, sys",
                "import json, sys, fcntl\nwith open(" + repr(gate.name) +
                ") as gate:\n    fcntl.flock(gate, fcntl.LOCK_SH)")
            globals()["time"] = types.SimpleNamespace(
                monotonic=saved_time.monotonic, sleep=release)
            globals()["GRACE_SECONDS"] = TEST_WAIT
            r = run("(gh pr merge 11) & echo started", shells=("bash",))[0]
            return r["calls"] == ["STUB gh pr merge 11"] and r["killed"] == 0
        finally:
            globals().update(SHIM=saved_shim, time=saved_time, GRACE_SECONDS=saved_grace)


def _handler_restore_check(raise_first=False, restore_call=3):
    import types
    g = dict(globals())
    g["_DEFERRED"] = dict(active=False, pending=None)
    g["_run_shells"] = lambda *args: []
    for name in ("run", "_on_signal", "_drain_deferral"):
        fn = globals()[name]
        g[name] = types.FunctionType(fn.__code__, g, name, fn.__defaults__)
    class SignalModel:
        calls = 0
        def __getattr__(self, name):
            return getattr(signal, name)
        def signal(self, sig, handler):
            self.calls += 1
            if self.calls == restore_call:  # INT=3, TERM=4, HUP=5 after installation.
                os.kill(os.getpid(), signal.SIGTERM)
                if raise_first:
                    raise KeyboardInterrupt()
            return signal.signal(sig, handler)
    g["signal"] = SignalModel()
    def term(signum, frame):
        # At the HUP restore, TERM already uses this saved caller handler.
        # Delegate to the clone to exercise deferral at that restore too.
        g["_on_signal"](signum, frame)
    def hup(signum, frame):
        pass
    saved = {sig: signal.getsignal(sig)
             for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)}
    mask = signal.pthread_sigmask(signal.SIG_BLOCK, ())
    error = None
    try:
        signal.signal(signal.SIGTERM, term)
        signal.signal(signal.SIGHUP, hup)
        signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGTERM})
        try:
            g["run"]("model")
        except (_Terminated, KeyboardInterrupt) as exc:
            error = exc
        return (isinstance(error, _Terminated) and error.args == (signal.SIGTERM,)
                and (not raise_first or isinstance(error.__context__, KeyboardInterrupt))
                and signal.getsignal(signal.SIGTERM) is term
                and signal.getsignal(signal.SIGHUP) is hup
                and g["_DEFERRED"] == dict(active=False, pending=None))
    finally:
        for sig, handler in saved.items():
            signal.signal(sig, handler)
        signal.pthread_sigmask(signal.SIG_SETMASK, mask)


def _raising_run_audit_check():
    # A deliberately leaked model allocation must enter the failures list
    # even when run raises. No real directory or process is needed here.
    import types
    fn = _self_test_limits.__wrapped__
    g = dict(fn.__globals__)
    g.update(_prepare=lambda *args: None,
             _fixture_lifetime=contextlib.nullcontext,
             os=types.SimpleNamespace(path=types.SimpleNamespace(
                 exists=lambda path: path == "virtual")))
    def raising_run(*args, **kwargs):
        g["_prepare"]("virtual", ())
        raise _Terminated(signal.SIGTERM)
    g["run"] = raising_run
    limits = contextlib.contextmanager(
        types.FunctionType(fn.__code__, g, fn.__name__, fn.__defaults__))
    error = None
    with limits() as failures:
        try:
            g["run"]("model")
        except _Terminated as exc:
            error = exc
    return (isinstance(error, _Terminated) and error.args == (signal.SIGTERM,)
            and failures == [("allocated-temp-dirs-removed", False)])


def _unreaped_reporting_check(audit=False):
    # Containment alone must not hide a failed reap. No process or file I/O.
    import types
    result = dict(shell="bash", rc=0, stdout="", stderr="", calls=[],
                  killed=0, contained=True, reaped=False)
    fn = _self_test_limits.__wrapped__ if audit else main
    g = dict(fn.__globals__)
    g.update(run=lambda *a, **kw: [result],
             _fixture_lifetime=contextlib.nullcontext)
    clone = types.FunctionType(fn.__code__, g, fn.__name__, fn.__defaults__)
    if audit:
        with contextlib.contextmanager(clone)() as failures:
            g["run"]("model")
        return failures == [("command-reaped", False)]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = clone(["true"])
    return rc == 3 and "WARNING: shell could not be reaped" in out.getvalue()


# sha256 of the residual comment between Popen and the cleanup try in
# _run_shells, its lines stripped and joined with "\n".
SPAWN_RESIDUAL_SHA256 = "32428325bcfecfb355a7e352a973c3b9e8ec880b1af998095d967f4547df9b52"


def _spawn_residual_pin_check():
    # The Popen-to-try window is kept as an accepted residual, so this pins
    # the source rather than running anything: exactly one
    # p = subprocess.Popen(...) statement in a statement list of
    # _run_shells, then only the residual comment and timed_out = "", then
    # the try whose finally cleans up. Editing the comment or that ordering
    # fails until both match again.
    import ast
    import hashlib
    try:
        with open(os.path.abspath(__file__), encoding="utf-8") as fh:
            source = fh.read()
        tree = ast.parse(source)
    except (OSError, SyntaxError, UnicodeDecodeError):
        return False
    # ast counts lines by "\n" only; text mode already turned \r\n and \r into \n.
    lines = source.split("\n")
    shells = [node for node in ast.walk(tree)
              if isinstance(node, ast.FunctionDef) and node.name == "_run_shells"]
    if len(shells) != 1:
        return False
    windows = []
    for node in ast.walk(shells[0]):
        for field in ("body", "orelse", "finalbody"):
            body = getattr(node, field, None)
            for i, stmt in enumerate(body if isinstance(body, list) else ()):
                if (isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call)
                        and ast.unparse(stmt.value.func) == "subprocess.Popen"):
                    windows.append(body[i:i + 3])
    if len(windows) != 1 or len(windows[0]) != 3:
        return False
    spawn, store, cleanup = windows[0]
    comment = [line.strip() for line in lines[spawn.end_lineno:store.lineno - 1]]
    return (ast.unparse(spawn.targets[0]) == "p"
            and isinstance(store, ast.Assign) and ast.unparse(store) == "timed_out = ''"
            and isinstance(cleanup, ast.Try) and bool(cleanup.finalbody)
            and store.end_lineno + 1 == cleanup.lineno
            and bool(comment) and all(line.startswith("#") for line in comment)
            and hashlib.sha256("\n".join(comment).encode()).hexdigest() == SPAWN_RESIDUAL_SHA256)


def _policy_checks():
    """Exercise unchanged production code using a clock advanced by work.

    The signal oracle requires an exception AND cleanup. Recording a signal
    then returning from wait is a failure. Timeout goes through public run, so
    dropping its argument fails. Every route also asserts the caller's signal
    mask: equal before and after the route, in force inside wait, and carried
    into the child by a mask-restoring preexec_fn where a route exercises the
    mask. The routes also cover: a modelled _rmtree that raises after marking
    removal; a cleanup re-block that raises the way a pending handler would; a
    modelled second thread with a TERM arriving during cleanup; an
    ineligible-spawn route whose first block of the three raises after setting
    the mask; a route where the cleanup query and its retry both raise and a
    further TERM lands inside the grace loop; a TERM delivered inside the kill
    with the three unblocked, held by the handler deferral until after the
    mask restore; a kill that raises OSError while the reap still runs;
    retry-success routes (eligible and ineligible spawn) where only the first
    cleanup query raises and the retry blocks the grace TERM; a skipped
    top-of-try restore proving spawn_mask takes restore precedence; a kill
    that raises with the shell still alive, so the bounded reap must SIGKILL
    and reap it while the original exception propagates; and a run whose
    current_thread is modelled as non-main while the main thread holds an
    active deferral with a recorded signal, which must survive unchanged.
    Every route that creates a process also asserts the reap or, where the
    modelled shell cannot be killed, that no reap happened. The modelled
    raising queries raise KeyboardInterrupt, so the deferral routes can end in
    a _Terminated for SIGTERM only through the deferred raise at the end of a
    shell, chained over that KeyboardInterrupt.
    """
    import types
    results = [
        ("production-policy:TERM-during-handler-restore", _handler_restore_check()),
        ("production-policy:TERM-during-TERM-handler-restore",
         _handler_restore_check(restore_call=4)),
        ("production-policy:TERM-during-HUP-handler-restore",
         _handler_restore_check(restore_call=5)),
        ("production-policy:first-handler-restore-raises", _handler_restore_check(True)),
        ("raising-run-temp-dir-audit", _raising_run_audit_check()),
        ("unreaped-main-report", _unreaped_reporting_check()),
        ("unreaped-run-audit", _unreaped_reporting_check(True)),
        ("spawn-to-try-residual-pinned", _spawn_residual_pin_check()),
    ]
    class PopenRaised(Exception):
        pass
    class RmtreeRaised(Exception):
        pass
    class KillRaised(OSError):
        pass
    for route in ("grace", "timeout", "TERM", "HUP", "INT",
                  "TERM-at-spawn", "INT-at-spawn", "HUP-at-spawn",
                  "popen-raises", "rmtree-raises", "cleanup-block-raises",
                  "TERM-caller-blocks-HUP", "TERM-in-cleanup-threads",
                  "cleanup-first-block-raises-threads",
                  "cleanup-query-raises-grace-TERM",
                  "cleanup-query-raises-retry-TERM",
                  "cleanup-query-raises-retry-threads",
                  "TERM-in-kill-unblocked", "kill-raises",
                  "spawn-restore-raises", "kill-raises-shell-alive",
                  "kill-fails-shell-unkillable", "kill-raises-shell-unkillable",
                  "caller-except-shell-unkillable",
                  "caller-except-kill-raises-shell-unkillable",
                  "kill-raises-session-alive", "kill-raises-wait-interrupted",
                  "killpg-lookup-error", "kill-sweep-oserror", "fallback-scan-oserror",
                  "nonmain-thread-preserves-deferral",
                  "run-entry-clears-stale-deferral",
                  "deferral-covers-output-collection",
                  "TERM-recorded-at-deactivation",
                  "TERM-recorded-at-run-deactivation"):
        base, at_spawn = route.split("-")[0], route.endswith("-at-spawn")
        stale_deferral = route == "run-entry-clears-stale-deferral"
        if stale_deferral:
            base = "TERM"
        deactivation = route in ("TERM-recorded-at-deactivation",
                                 "TERM-recorded-at-run-deactivation")
        in_cleanup = route == "TERM-in-cleanup-threads"
        in_kill = route == "TERM-in-kill-unblocked"
        kill_raises = route == "kill-raises"
        caller_except = route in ("caller-except-shell-unkillable",
                                  "caller-except-kill-raises-shell-unkillable")
        unkillable = caller_except or route in ("kill-fails-shell-unkillable", "kill-raises-shell-unkillable",
                               "fallback-scan-oserror")
        fallback = unkillable or route in (
            "kill-raises-session-alive", "kill-raises-wait-interrupted",
            "killpg-lookup-error", "kill-sweep-oserror")
        kill_raises_alive = route == "kill-raises-shell-alive" or fallback
        nonmain = route == "nonmain-thread-preserves-deferral"
        restore_skipped = route == "spawn-restore-raises"
        retry_succeeds = route in ("cleanup-query-raises-retry-TERM",
                                   "cleanup-query-raises-retry-threads")
        threads = route in ("TERM-in-cleanup-threads",
                            "cleanup-first-block-raises-threads",
                            "cleanup-query-raises-retry-threads")
        query_raises = route == "cleanup-query-raises-grace-TERM"
        caller_saved = signal.pthread_sigmask(signal.SIG_BLOCK, ())
        if route == "TERM-caller-blocks-HUP":
            # Covers restore-not-unblock: the caller blocked HUP before calling
            # in, so inside wait HUP must still be blocked (SIG_SETMASK keeps
            # it; SIG_UNBLOCK of the three would clear it), and the preexec_fn
            # must carry that mask into the child.
            signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGHUP})
        mask_before = signal.pthread_sigmask(signal.SIG_BLOCK, ())
        scan_error = OSError("fallback scan failed")
        kill_error = KillRaised()
        state = dict(clock=0.0, live=True, killed=False, removed=False,
                     late=False, elapsed=0.0, unmasked=False, preexec=None,
                     blocked_at_spawn=False, cleanup_blocked=None,
                     reaped=False, grace_delivered=None, kill_unblocked=None,
                     kill_raised=False, sigkilled=False, interrupted=False,
                     member=fallback, second_member=route == "kill-sweep-oserror", signals=[])
        class Process:
            pid = 7
            returncode = None
            def wait(self, timeout=None):
                if state["killed"]:
                    # the post-kill reap inside the cleanup finally runs with
                    # the three deliberately blocked, so its mask is not
                    # checked; the reap itself is recorded and required on
                    # every route that created a process
                    state["reaped"] = True
                    self.returncode = 0
                    return 0
                if state["kill_raised"]:
                    if route == "kill-raises-wait-interrupted" and not state["interrupted"]:
                        state["interrupted"] = True
                        raise KeyboardInterrupt()
                    # The kill raised with the shell still alive: a reap would
                    # block until the shell is killed, so an unbounded wait
                    # models the hang and a bounded one times out.
                    if timeout is None:
                        raise AssertionError("unbounded reap would hang")
                    raise subprocess.TimeoutExpired("model", timeout)
                # The main wait must run under the caller's own mask.
                if signal.pthread_sigmask(signal.SIG_BLOCK, ()) != mask_before:
                    state["unmasked"] = True
                if at_spawn:
                    # A deferral design that only acts when the command ends
                    # reaches wait; the at-spawn signal must preempt it.
                    state["late"] = True
                    return 0
                if route == "timeout":
                    if timeout != 1:
                        state["late"] = True
                        return 0
                    raise subprocess.TimeoutExpired("model", timeout)
                if (base in ("TERM", "HUP", "INT") and not in_cleanup and not in_kill
                        and not deactivation):
                    os.kill(os.getpid(), getattr(signal, "SIG" + base))
                    state["late"] = True
                return 0
            def kill(self):
                # The bounded reap sends SIGKILL, which also ends a stopped
                # shell; the next wait can then reap it.
                state["sigkilled"] = True
                if not unkillable:
                    state["live"] = False
                    state["killed"] = True
        def killpg(pgid, sig):
            if pgid != 7 or sig != signal.SIGKILL or state["reaped"]:
                raise AssertionError("unexpected group signal or signal after reap")
            state["signals"].append(("group", pgid, sig))
            if route == "killpg-lookup-error":
                raise ProcessLookupError()
            Process().kill()
        def kill_member(pid, sig):
            if sig != signal.SIGKILL or state["reaped"]:
                raise AssertionError("unexpected member signal or signal after reap")
            state["signals"].append(("member", pid, sig))
            if pid == 7:
                Process().kill()
            # Member 8 models a separate job-control process group.
            elif pid == 8:
                if route == "kill-sweep-oserror":
                    raise PermissionError()
                state["member"] = False
            elif pid == 9:
                state["second_member"] = False
        def sleep(seconds):
            state["clock"] = round(state["clock"] + 0.125, 9)
            if state["clock"] > 10:
                raise AssertionError("model did not terminate")
            if query_raises and state["grace_delivered"] is None:
                # Both cleanup block attempts raised, so the three are not
                # blocked during the grace loop: a further signal arriving
                # now is delivered inside time.sleep. Deliver only when the
                # mask really is open; blocked, it would stay pending.
                state["grace_delivered"] = not (
                    _CLEANUP_SIGNALS <= signal.pthread_sigmask(signal.SIG_BLOCK, ()))
                if state["grace_delivered"]:
                    raise _Terminated(signal.SIGTERM)
            if (in_cleanup or retry_succeeds) and state["cleanup_blocked"] is None:
                # First grace-loop sleep: the cleanup block (for the retry
                # routes, the one the retry performed) must already be in
                # force, so a TERM sent now stays pending until the mask
                # restore after the kill and the reap, where the deferral
                # turns it into _Terminated.
                state["cleanup_blocked"] = _CLEANUP_SIGNALS <= signal.pthread_sigmask(
                    signal.SIG_BLOCK, ())
                os.kill(os.getpid(), signal.SIGTERM)
        def kill(sid):
            if in_kill:
                # TERM delivered inside the kill with the three unblocked
                # (both cleanup block attempts raised): only the deferral in
                # _on_signal lets the kill finish.
                state["kill_unblocked"] = not (_CLEANUP_SIGNALS <= signal.pthread_sigmask(
                    signal.SIG_BLOCK, ()))
                os.kill(os.getpid(), signal.SIGTERM)
            state["elapsed"] = state["clock"]
            if kill_raises_alive:
                # Raised with the shell still alive and possibly stopped: the
                # bounded reap in the finally must SIGKILL and reap it while
                # this exception propagates.
                state["kill_raised"] = True
                if route in ("kill-fails-shell-unkillable", "caller-except-shell-unkillable"):
                    return False
                raise kill_error
            state["live"] = False
            state["killed"] = True
            if kill_raises:
                raise KillRaised()
            return True
        def spawn(*a, **kw):
            # An at-spawn route delivers the signal inside the Popen call, in
            # the window between session creation and the cleanup try.
            state["preexec"] = kw.get("preexec_fn")
            state["blocked_at_spawn"] = _CLEANUP_SIGNALS <= signal.pthread_sigmask(
                signal.SIG_BLOCK, ())
            if route == "popen-raises":
                raise PopenRaised()
            proc = Process()
            if at_spawn:
                os.kill(os.getpid(), getattr(signal, "SIG" + base))
            return proc
        def members(sid):
            if route == "fallback-scan-oserror" and state["sigkilled"]:
                raise scan_error
            return ([(7, "R")] if state["live"] else []) + (
                [(8, "R")] if state["member"] else []) + (
                [(9, "R")] if state["second_member"] else [])
        read_deferrals = []
        def model_open(path, mode="r", **kwargs):
            if "r" in mode:
                read_deferrals.append(_DEFERRED["active"])
            return io.StringIO("")
        g = dict(globals())
        g.update(
            open=model_open,
            _prepare=lambda *a: ("bin", "home", "log"),
            tempfile=types.SimpleNamespace(mkdtemp=lambda **kw: "virtual"),
            os=types.SimpleNamespace(path=os.path, devnull=os.devnull, makedirs=lambda *a: None,
                                     killpg=killpg, kill=kill_member),
            time=types.SimpleNamespace(monotonic=lambda: state["clock"], sleep=sleep),
            subprocess=types.SimpleNamespace(Popen=spawn,
                DEVNULL=subprocess.DEVNULL, TimeoutExpired=subprocess.TimeoutExpired),
            _kill_session=kill,
            _rmtree=lambda path: state.update(removed=True),
            _session_members=members)
        for name in ("run", "_run_shells", "_drain_deferral"):
            fn = globals()[name]
            g[name] = types.FunctionType(fn.__code__, g, name, fn.__defaults__)
        if deactivation:
            class DeferralModel(dict):
                fired = False
                armed = route != "TERM-recorded-at-run-deactivation"
                def __setitem__(self, key, value):
                    if key == "active" and value is False and self[key]:
                        if self.armed and not self.fired:
                            self.fired = True
                            g["_on_signal"](signal.SIGTERM, None)
                    super().__setitem__(key, value)
            g["_DEFERRED"] = DeferralModel(active=False, pending=None)
            if route == "TERM-recorded-at-run-deactivation":
                cloned_run_shells = g["_run_shells"]
                def arm_after_run_shells(*args, **kwargs):
                    answer = cloned_run_shells(*args, **kwargs)
                    g["_DEFERRED"].armed = True
                    return answer
                g["_run_shells"] = arm_after_run_shells
            fn = _on_signal
            g["_on_signal"] = types.FunctionType(fn.__code__, g, fn.__name__)
        if route == "rmtree-raises":
            def rmtree_raises(path):
                state.update(removed=True)
                raise RmtreeRaised()
            g["_rmtree"] = rmtree_raises
        if route in ("cleanup-block-raises", "cleanup-first-block-raises-threads"):
            # pthread_sigmask runs pending Python handlers when it returns,
            # so a block of the three can raise after the mask is already
            # set. For cleanup-block-raises the second block of the three is
            # the cleanup re-block (the first is the spawn's); for the
            # threads route the spawn is ineligible, so the cleanup's block
            # is the first and only one.
            failing_block = 2 if route == "cleanup-block-raises" else 1
            class SignalModel:
                blocks = 0
                def __getattr__(self, name):
                    return getattr(signal, name)
                def pthread_sigmask(self, how, sigs):
                    result = signal.pthread_sigmask(how, sigs)
                    if how == signal.SIG_BLOCK and sigs is _CLEANUP_SIGNALS:
                        SignalModel.blocks += 1
                        if SignalModel.blocks == failing_block:
                            raise _Terminated(signal.SIGTERM)
                    return result
            g["signal"] = SignalModel()
        raising_queries = ()
        if query_raises or in_kill:
            # The cleanup query itself raises (a pending signal is delivered
            # when pthread_sigmask returns), and so does the retry's query:
            # the grace loop and the kill then run with the three unblocked.
            # The first query is the spawn's.
            raising_queries = (2, 3)
        elif route == "cleanup-query-raises-retry-TERM":
            # Only the first cleanup query raises; the retry must record the
            # mask and block the three.
            raising_queries = (2,)
        elif route == "cleanup-query-raises-retry-threads":
            # Ineligible spawn, so the cleanup query is the first the model
            # sees; the retry must take its cleanup_mask = current branch.
            raising_queries = (1,)
        if raising_queries:
            class QueryModel:
                queries = 0
                def __getattr__(self, name):
                    return getattr(signal, name)
                def pthread_sigmask(self, how, sigs):
                    result = signal.pthread_sigmask(how, sigs)
                    if how == signal.SIG_BLOCK and not sigs:
                        QueryModel.queries += 1
                        if QueryModel.queries in raising_queries:
                            # KeyboardInterrupt, not _Terminated: on the
                            # deferral routes the propagating error must be the
                            # drained _Terminated for SIGTERM chained over
                            # this, so removing the deferred raise at the end
                            # of a shell is observable.
                            raise KeyboardInterrupt()
                    return result
            g["signal"] = QueryModel()
        if restore_skipped:
            class SetmaskModel:
                # The restore at the top of the try never runs: a non-cleanup
                # handler raised first, so the three stay blocked and the
                # cleanup query records a cleanup_mask that diverges from
                # spawn_mask; only spawn_mask, which must take precedence at
                # the restore, returns the true caller mask. The second
                # setmask is that restore.
                setmasks = 0
                def __getattr__(self, name):
                    return getattr(signal, name)
                def pthread_sigmask(self, how, sigs):
                    if how == signal.SIG_SETMASK:
                        SetmaskModel.setmasks += 1
                        if SetmaskModel.setmasks == 1:
                            raise _Terminated(signal.SIGTERM)
                    return signal.pthread_sigmask(how, sigs)
            g["signal"] = SetmaskModel()
        if nonmain:
            # current_thread is modelled as non-main (a fresh sentinel object
            # each call), so the clone takes every non-main path
            # deterministically while the route still runs on the real main
            # thread.
            g["threading"] = types.SimpleNamespace(
                current_thread=lambda: object(),
                main_thread=threading.main_thread,
                active_count=lambda: 2)
        if threads:
            # A second Python thread is modelled, not started: the count makes
            # the spawn ineligible deterministically while the caller is still
            # the main thread (threading.active_count counts only threads the
            # threading module knows, so this also models a caller whose extra
            # threads came from a C extension or raw _thread).
            g["threading"] = types.SimpleNamespace(
                current_thread=threading.current_thread,
                main_thread=threading.main_thread,
                active_count=lambda: 2)
        class MissingProductionHandler(Exception):
            pass
        def missing_handler(signum, frame):
            raise MissingProductionHandler(signum)
        placeholder = getattr(signal, "SIG" + base) if base in ("TERM", "HUP") else None
        previous_handler = None
        if placeholder is not None:
            previous_handler = signal.signal(placeholder, missing_handler)
        error, answer, after, deferral_after = None, None, None, None
        if stale_deferral:
            # Model a prior run whose final drain was interrupted. The new
            # TERM in wait must raise, not be swallowed behind stale HUP.
            _DEFERRED["active"] = True
            _DEFERRED["pending"] = signal.SIGHUP
        if nonmain:
            # The main thread holds an active deferral with a recorded TERM;
            # the modelled non-main run below must leave both untouched.
            _DEFERRED["pending"] = signal.SIGTERM
            _DEFERRED["active"] = True
        try:
            if caller_except:
                caller_error = ValueError("caller handled exception")
                try:
                    raise caller_error
                except ValueError:
                    answer = g["run"]("model", shells=("bash",), timeout=1)
            else:
                answer = g["run"]("model", shells=("bash",), timeout=1)
        except AssertionError:
            results.append(("production-policy:" + route, False))
            continue
        except (_Terminated, KeyboardInterrupt, MissingProductionHandler,
                PopenRaised, RmtreeRaised, OSError) as exc:
            error = exc
        finally:
            if nonmain or stale_deferral:
                deferral_after = dict(_DEFERRED)
                _DEFERRED["active"] = False
                _DEFERRED["pending"] = None
            if placeholder is not None:
                signal.signal(placeholder, previous_handler)
            # One call reads the after-route mask and restores the caller's.
            after = signal.pthread_sigmask(signal.SIG_SETMASK, caller_saved)
        pe = state["preexec"]
        restoring = (isinstance(pe, functools.partial)
                     and pe.func is signal.pthread_sigmask
                     and pe.args == (signal.SIG_SETMASK, mask_before)
                     and not pe.keywords)
        ok = (after == mask_before and not state["unmasked"]
              and not state["late"] and state["removed"])
        if route != "popen-raises" and not unkillable:
            # Every route that creates a process must observe the reap,
            # the modelled post-kill p.wait().
            ok = ok and state["reaped"]
        if route == "popen-raises":
            # Popen raised while the three were blocked; the outer finally
            # must still restore the saved mask.
            ok = (ok and state["blocked_at_spawn"] and restoring
                  and isinstance(error, PopenRaised) and not state["killed"])
        elif route == "rmtree-raises":
            # _rmtree marked removal then raised: the error propagates, the
            # session was already killed, and `after` above proves the nested
            # finally still restored the caller's mask.
            ok = (ok and state["killed"] and isinstance(error, RmtreeRaised)
                  and state["elapsed"] == 2.0)
        elif route == "cleanup-block-raises":
            # The cleanup re-block raised after setting the mask; the grace
            # loop, kill, reap and mask restore must still have run.
            ok = (ok and state["killed"] and state["blocked_at_spawn"]
                  and isinstance(error, _Terminated) and state["elapsed"] == 2.0)
        elif in_cleanup:
            # This route covers "an ineligible spawn still blocks at
            # cleanup", not multi-threaded protection: with the three blocked
            # only on the main thread, another real thread could still
            # receive the signal (the stated residual). Spawn ineligible
            # (modelled second thread): no preexec_fn and no spawn block, but
            # the cleanup block held the TERM sent during the grace loop
            # until the restore after the kill delivered it.
            ok = (ok and state["killed"] and state["cleanup_blocked"] is True
                  and not state["blocked_at_spawn"] and pe is None
                  and isinstance(error, _Terminated) and state["elapsed"] == 2.0)
        elif route == "cleanup-first-block-raises-threads":
            # Ineligible spawn (modelled second thread), so the cleanup's
            # query-then-block performs the first block of the three; it
            # raised after setting the mask, with cleanup_mask already
            # recorded by the query, so the kill, the reap and the mask
            # restore still ran and _Terminated propagated. A merged
            # query+block would lose the only record of the caller's mask.
            ok = (ok and state["killed"] and not state["blocked_at_spawn"]
                  and pe is None and isinstance(error, _Terminated)
                  and state["elapsed"] == 2.0)
        elif query_raises:
            # The cleanup query raised, the retry's query raised too, and a
            # further TERM was delivered inside the grace loop's sleep: the
            # nested finally still killed the session, reaped it, and the
            # outer finally restored the mask.
            ok = (ok and state["killed"] and state["blocked_at_spawn"]
                  and state["grace_delivered"] is True
                  and isinstance(error, _Terminated))
        elif in_kill:
            # TERM delivered inside _kill_session with the three unblocked
            # (both cleanup block attempts raised): the handler deferral let
            # the kill complete and the reap run, and _Terminated was raised
            # only after the mask restore.
            ok = (ok and state["killed"] and state["blocked_at_spawn"]
                  and state["kill_unblocked"] is True
                  and state["elapsed"] == 2.0 and isinstance(error, _Terminated)
                  and error.args == (signal.SIGTERM,)
                  and isinstance(error.__context__, KeyboardInterrupt))
        elif kill_raises:
            # The modelled kill raised OSError: the reap in its own finally
            # still ran (asserted here explicitly as well as generically),
            # the temp dir went, the mask was restored, and the OSError
            # propagated.
            ok = (ok and state["killed"] and state["reaped"]
                  and isinstance(error, KillRaised) and state["elapsed"] == 2.0)
        elif fallback:
            ok = ok and ("group", 7, signal.SIGKILL) in state["signals"]
            if unkillable:
                ok = ok and not state["reaped"]
                if route in ("kill-fails-shell-unkillable", "caller-except-shell-unkillable"):
                    ok = (ok and error is None and answer is not None
                          and answer[0]["reaped"] is False and answer[0]["contained"] is False)
                    if caller_except:
                        ok = ok and not getattr(caller_error, "__notes__", ())
                else:
                    if route == "fallback-scan-oserror":
                        ok = (ok and error is scan_error
                              and error.__context__ is kill_error)
                    else:
                        ok = ok and isinstance(error, KillRaised)
                    if caller_except:
                        ok = (ok and error is kill_error and answer is None
                              and error.__context__ is caller_error
                              and error.__cause__ is None and not error.__suppress_context__
                              and not getattr(caller_error, "__notes__", ()))
                    ok = (ok and "shell could not be reaped after fallback SIGKILL"
                          in getattr(error, "__notes__", []))
            elif route == "kill-raises-wait-interrupted":
                ok = (ok and state["sigkilled"] and state["reaped"]
                      and isinstance(error, KeyboardInterrupt)
                      and isinstance(error.__context__, KillRaised))
            else:
                ok = (ok and isinstance(error, KillRaised) and state["reaped"]
                      and ("member", 8, signal.SIGKILL) in state["signals"]
                      and state["member"] == (route == "kill-sweep-oserror")
                      and not state["second_member"])
                if route == "kill-sweep-oserror":
                    ok = ok and ("member", 9, signal.SIGKILL) in state["signals"]
        elif kill_raises_alive:
            # The modelled kill raised with the shell still alive: the
            # bounded reap timed out, SIGKILLed the shell, reaped it, the
            # temp dir went, the mask was restored, and the original
            # exception still propagated.
            ok = (ok and state["sigkilled"] and state["killed"]
                  and state["reaped"] and isinstance(error, KillRaised)
                  and state["elapsed"] == 2.0)
        elif stale_deferral:
            ok = (ok and state["killed"]
                  and isinstance(error, _Terminated) and error.args == (signal.SIGTERM,)
                  and deferral_after == dict(active=False, pending=None))
        elif deactivation:
            ok = (ok and state["killed"] and g["_DEFERRED"].fired
                  and isinstance(error, _Terminated) and error.args == (signal.SIGTERM,)
                  and g["_DEFERRED"] == dict(active=False, pending=None))
        elif route == "deferral-covers-output-collection":
            ok = (ok and error is None and answer is not None
                  and len(read_deferrals) == 3 and all(read_deferrals))
        elif nonmain:
            # Production cleanup ran with current_thread modelled as non-main
            # while the main thread held an active deferral with a recorded
            # SIGTERM: the non-main run neither activated, cleared nor drained
            # it (the record survived unchanged), and the run completed with
            # no error, no spawn block and no preexec_fn.
            ok = (ok and state["killed"] and error is None
                  and answer is not None and not state["blocked_at_spawn"]
                  and pe is None and state["elapsed"] == 2.0
                  and deferral_after == dict(active=True,
                                             pending=signal.SIGTERM))
        elif retry_succeeds:
            # Only the first cleanup query raised; the retry recorded the
            # mask and blocked the three, so the TERM sent at the first grace
            # sleep stayed pending through the full grace, the kill and the
            # reap, and was raised only after the restore.
            ok = (ok and state["killed"] and state["cleanup_blocked"] is True
                  and state["elapsed"] == 2.0 and isinstance(error, _Terminated)
                  and error.args == (signal.SIGTERM,)
                  and isinstance(error.__context__, KeyboardInterrupt))
            if route.endswith("-threads"):
                # Ineligible spawn: cleanup_mask = current was the only mask
                # record, and the restore fell back to it (after == the mask
                # from before the route, asserted above).
                ok = ok and not state["blocked_at_spawn"] and pe is None
            else:
                ok = ok and state["blocked_at_spawn"]
        elif restore_skipped:
            # The restore at the top of the try never ran, so cleanup_mask
            # recorded the spawn-blocked mask; only spawn_mask, which takes
            # restore precedence, returns the true caller mask, and the
            # generic after == mask_before above is the oracle.
            ok = (ok and state["killed"] and state["blocked_at_spawn"]
                  and state["elapsed"] == 2.0 and isinstance(error, _Terminated))
        else:
            ok = ok and state["killed"]
            if at_spawn or route == "TERM-caller-blocks-HUP":
                ok = ok and state["blocked_at_spawn"] and restoring
            if base in ("TERM", "HUP", "INT"):
                ok = ok and isinstance(error, (_Terminated, KeyboardInterrupt))
            elif route == "timeout":
                ok = (ok and error is None and answer is not None
                      and answer[0]["rc"] is None and "timed out after 1s" in answer[0]["stderr"])
            else:
                ok = ok and state["elapsed"] == 2.0 and error is None
        results.append(("production-policy:" + route, ok))
    clock, sends = [0.0], []
    def send(pid, sig):
        sends.append((pid, sig))
    def sleep(seconds):
        clock[0] = round(clock[0] + 0.125, 9)
        if clock[0] > 10:
            raise AssertionError("kill deadline did not terminate")
    fn = _kill_session
    g = dict(fn.__globals__)
    g.update(time=types.SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep),
             os=types.SimpleNamespace(kill=send),
             _session_members=lambda sid: [(7, "T"), (8, "T")])
    kill = types.FunctionType(fn.__code__, g, fn.__name__, fn.__defaults__)
    try:
        ok = (kill(7) is False and clock[0] == 5.0
              and all((pid, sig) in sends for pid in (7, 8)
                      for sig in (signal.SIGSTOP, signal.SIGKILL)))
    except AssertionError:
        ok = False
    results.append(("production-five-second-kill-deadline", ok))
    return results


SIGNAL_PROBE = r"""
import faulthandler, os, runpy, signal, subprocess, sys
# The parent's exit-wait timeout asks for every thread's stack.
faulthandler.register(signal.SIGUSR1, file=int(sys.argv[4]), all_threads=True)
t = runpy.run_path(sys.argv[1])
fd = int(sys.argv[2])
g = t["run"].__globals__
# The fixture watcher is forked with faulthandler still registered; register it
# as a stack-dump target by pid, start time and dump descriptor.
# A failed registration leaves the watcher unregistered and the probe unchanged;
# the line is shorter than PIPE_BUF, so the non-blocking write is whole or
# fails with nothing written. Only a termination passes through.
watch = g["_fixture_watch"]
def registered_watch():
    watcher, writer = watch()
    try:
        with open(f"/proc/{watcher}/stat", encoding="utf-8", errors="replace") as stream:
            started = stream.read().rsplit(")", 1)[1].split()[19]
        registry = int(sys.argv[5])
        os.set_blocking(registry, False)
        os.write(registry, f"{watcher} {started} {sys.argv[4]}\n".encode())
    except g["_Terminated"]:
        raise
    except Exception:
        pass
    return watcher, writer
g["_fixture_watch"] = registered_watch
saved = subprocess.Popen
class Process(saved):
    def wait(self, timeout=None):
        if not getattr(self, "announced", False):
            self.announced = True
            # Report the bounded_run frame actually on the stack, if any.
            f = sys._getframe(1)
            while f is not None and not (f.f_code.co_name == "bounded_run" and f.f_globals is g):
                f = f.f_back
            run_qualname = "" if f is None else f.f_code.co_qualname
            os.write(fd, (str(self.pid) + " " + run_qualname + "\n").encode())
        return super().wait(timeout=timeout)
subprocess.Popen = Process
with t["_self_test_limits"]():
    # A pipe-backed stub cannot finish naturally: the supervisor retains
    # the writer until after the tool has exited. There is no run timeout.
    readfd = int(sys.argv[3])
    invoked_run = g["run"]
    g["SHIM"] = "#!{python} -I\nimport os\nos.read(" + str(readfd) + ", 1)\n"
    original_init = Process.__init__
    def init(self, *a, **kw):
        kw["pass_fds"] = tuple(kw.get("pass_fds", ())) + (readfd,)
        original_init(self, *a, **kw)
    Process.__init__ = init
    invoked_run("hold", shells=("bash",), stubs=("hold",), timeout=None)
"""


_CAPTURE_STATUS = ("State", "SigPnd", "ShdPnd", "SigBlk", "SigIgn", "SigCgt")


def _capture_read(path):
    """The text of a /proc file for _probe_capture (a seam the capture tests slow down or fail)."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _capture_listdir(path):
    return os.listdir(path)


def _capture_readlink(path):
    return os.readlink(path)


def _capture_isolate(keep, ceiling=1 << 16):
    """In _probe_capture's forked child, close every descriptor except those in keep, move each kept one at
    0, 1 or 2 above 2, then put /dev/null on 0, 1 and 2; returns lines naming what could not be done, and a
    dict from each kept descriptor that was moved to its new number.

    The descriptors closed first are the ones actually open outside keep, listed from /proc/self/fd, so one
    above a lowered soft RLIMIT_NOFILE, or above any limit, is closed as well, and the time taken follows
    the number open, not the limit. The listing's own descriptor is excluded: os.listdir has closed it
    before the loop, and closing a number that is no longer open (EBADF) is skipped. Only if /proc/self/fd
    cannot be listed does it fall back to os.closerange over [0, ceiling) outside keep, called only for
    nonempty ranges, as os.closerange(0, 0) closes every descriptor; a descriptor at or above ceiling
    (65536 by default) then stays open, and a returned line says the fallback was used. Closing comes
    before the moves, so a full descriptor table has room for them. Then each descriptor in keep numbered
    0, 1 or 2 is duplicated with fcntl F_DUPFD to a number above 2, which the caller must use from then on;
    one that cannot be duplicated stays where it is, and a returned line says so. Then /dev/null is opened
    read-write and dup2'd onto each of 0, 1 and 2 except a kept descriptor that could not be moved,
    replacing the old number of each moved one, so a stray write to 0, 1 or 2 (from stderr or a finalizer)
    reaches /dev/null and not a descriptor later opened at that number. An old number that /dev/null cannot
    be put on is closed instead, so no kept descriptor stays open at two numbers. So each of 0, 1 and 2
    ends on /dev/null unless a returned line names a step that failed for it. A descriptor in keep that was
    not moved is neither closed nor replaced; one that was moved stays open at the number moved gives for
    it, and only its old number is replaced (or closed).
    """
    notes, moved = [], {}
    keep = set(keep)
    try:
        names = os.listdir("/proc/self/fd")
    except OSError as exc:
        names = None
        notes.append(f"capture child: /proc/self/fd unreadable ({exc!r}); closed descriptors below {ceiling} only")
        low = 0
        for fd in sorted(keep):
            # Each range stops at ceiling, even below a kept descriptor above it. An empty range is skipped:
            # os.closerange(0, 0) closes every descriptor.
            high = min(fd, ceiling)
            if low < high:
                os.closerange(low, high)
            low = fd + 1
        if low < ceiling:
            os.closerange(low, ceiling)
    for name in names or ():
        try:
            fd = int(name)
        except ValueError:
            continue
        if fd in keep:
            continue
        try:
            os.close(fd)
        except OSError:
            pass
    for fd in sorted(fd for fd in keep if fd <= 2):
        try:
            moved[fd] = fcntl.fcntl(fd, fcntl.F_DUPFD, 3)
        except OSError as exc:
            notes.append(f"capture child: kept descriptor {fd} could not be moved above 2: {exc!r}")
            continue
        keep.discard(fd)
        keep.add(moved[fd])
    try:
        null = os.open(os.devnull, os.O_RDWR)
    except OSError as exc:
        notes.append(f"capture child: {os.devnull} could not be opened for descriptors 0 to 2: {exc!r}")
        for fd in moved:
            try:
                os.close(fd)
            except OSError:
                pass
        return notes, moved
    for fd in (0, 1, 2):
        if fd != null and fd not in keep:
            try:
                os.dup2(null, fd)
            except OSError as exc:
                notes.append(f"capture child: {os.devnull} could not be put on descriptor {fd}: {exc!r}")
                if fd in moved:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
    if null > 2:
        os.close(null)
    return notes, moved


def _probe_capture(pid, sid, stack_fd, budget=5.0, limit=16384, members=64, fds=32, prefix="", registry_fd=None):
    """Evidence lines for a probe that missed its exit deadline; never raises.

    Processes, in this order: the probe; its direct children (PPid is the
    probe, so the fixture watcher in its own session is included); then the
    other processes in the run's session sid, in the probe's process group and
    in the probe's session. A process in several sets is listed once, at its
    first set, with every set named. The whole /proc scan is collected before
    any process is described, so unrelated peers cannot displace the probe's
    children: at most members processes after the probe are described, and
    the number left out is stated. Each described process gets one line with
    its /proc/<pid>/status fields _CAPTURE_STATUS and its wchan, and one line
    with its open file descriptor count and the readlink targets, escaped by
    _printable, of the first fds of them; readlink is called for those only,
    and the number not listed is stated.

    Thread stacks: faulthandler writes them to stack_fd on SIGUSR1. SigCgt
    shows only that some handler is installed, and a process with its own
    SIGUSR1 handler may exit when signalled, so only processes known to run
    faulthandler on SIGUSR1 are signalled, in this order: the probe, which
    SIGNAL_PROBE registers with faulthandler first and which must be the
    caller's unreaped child, so its pid cannot be reused while the capture
    runs; then each target registered on registry_fd as a line
    "pid starttime fd", which SIGNAL_PROBE writes for the fixture watcher it
    forks (faulthandler stays registered across the fork, writing to fd). No
    other process is signalled, whatever its SigCgt or descriptors. Each
    target is opened with os.pidfd_open before its checks: for a registered
    target, the start time in /proc/<pid>/stat must equal the registered one,
    so the pidfd is that process and not a reused pid; then its status must
    show it alive with SIGUSR1 caught; for a registered target, its descriptor
    fd must link to the stack pipe. Only then is SIGUSR1 sent, by
    signal.pidfd_send_signal on that pidfd, so a pid reused after the checks
    cannot receive it; otherwise the line says why no stacks were requested.
    Where os.pidfd_open is unavailable or fails, the probe alone is signalled
    by os.kill, which is safe because it is the caller's unreaped child (its
    pid cannot be reused; its start time is not checked), and a line naming
    that fallback and the pidfd error precedes its dump; a registered target
    is then not signalled. For the probe, pidfd_send_signal raising anything
    but ProcessLookupError is retried by os.kill, on the same grounds, and the
    probe's line states both outcomes. Any other error in a target's checks or
    signal, including pidfd_send_signal raising PermissionError, OSError or
    AttributeError for a registered target, becomes that target's reason line,
    and the next target is still tried. Residual: a target that execs between
    its checks and the signal gets SIGUSR1 with its default action; neither
    the probe nor the watcher execs.

    One pipe serves every target. Bytes already in it before a target is
    signalled are counted on a line of their own and attributed to no
    process; after the signal it is read until the dump goes quiet (2 s for
    the first bytes, then 0.25 s), and only then is the next target
    signalled. Caveat: a dump that pauses longer than that and resumes later
    is counted as stray bytes before the next target.

    Time: every /proc access, signal and stack read runs in a child process
    forked for the capture, which sends its lines to the caller over a pipe.
    The caller reads that pipe for at most budget seconds from entry, then
    SIGKILLs and reaps the child, waiting at most 1 s more for the reap and
    saying so if it did not happen (a child already reaped elsewhere counts as
    reaped), and returns what it received, with a first line saying the capture
    was cut short when it was. So the capture adds no thread to the caller, and
    once it returns no capture process is left that could send a signal unless
    the reap failed. Before collecting, the child closes every descriptor it
    inherited except its output pipe, stack_fd and registry_fd, then puts
    /dev/null on 0, 1 and 2 (_capture_isolate): the descriptors closed are
    those listed in /proc/self/fd, whatever the soft or hard descriptor limit,
    and only if that listing fails, every one below 65536 (one at or above it
    then stays open, and a line says the fallback was used). If the reap still
    fails (the SIGKILLed child has not yet exited, for example while in
    uninterruptible sleep on a /proc read), a child remains that holds only
    those three and /dev/null: the write end of its output pipe, whose read end
    the caller has closed, and the caller's read ends stack_fd and registry_fd;
    it holds none of the caller's other pipes, so the caller's cleanup does not
    wait on it. The scan and the descriptions stop min(2.5, budget / 2) seconds
    before the budget, which is left for the stacks. The fork is a plain
    os.fork: in a multi-threaded caller the child could block on a lock another
    thread held, which the budget bounds.

    Characters: limit bounds the whole returned text, counted as the sum of
    len(line) + 1 (one newline each) over the returned lines, including
    prefix, which starts every line, and the note naming the lines left
    out. Up to half of limit is kept for the stacks. A line longer than 1024
    characters is cut and says so. An error becomes one line.
    """
    import selectors
    start = time.monotonic()
    deadline = start + budget
    scan_deadline = deadline - min(2.5, budget / 2)
    stack_deadline = deadline - min(0.05, budget / 10)
    head, procs, stacks = [], [], []
    phase = ["starting"]

    def parse(text):
        return dict(line.split(":", 1) for line in text.splitlines() if ":" in line)

    def stopped(until):
        return time.monotonic() >= until

    def collect(put):
        # Runs in the capture child; put(kind, text) sends one line to the caller.
        def step(name):
            phase[0] = name
            put("phase", name)

        def describe(p, role):
            # The status line and the descriptor line of p.
            try:
                status = parse(_capture_read(f"/proc/{p}/status"))
                fields = [f"{k}: {status.get(k, '?').strip()}" for k in _CAPTURE_STATUS]
                try:
                    fields.append("wchan: " + (_capture_read(f"/proc/{p}/wchan").strip() or "?"))
                except Exception as exc:
                    fields.append(f"wchan: unreadable ({exc!r})")
                put("procs", f"pid {p} ({role}): " + "; ".join(fields))
            except Exception as exc:
                put("procs", f"pid {p} ({role}): status unreadable: {exc!r}")
            if stopped(scan_deadline):
                put("procs", f"pid {p} ({role}) fds: not read (time limit reached)")
                return
            try:
                names = sorted((n for n in _capture_listdir(f"/proc/{p}/fd") if n.isdigit()), key=int)
            except Exception as exc:
                put("procs", f"pid {p} ({role}) fds: unreadable: {exc!r}")
                return
            targets = {}
            for n in names[:fds]:
                if stopped(scan_deadline):
                    break
                try:
                    targets[n] = _printable(_capture_readlink(f"/proc/{p}/fd/{n}")[:200])
                except Exception as exc:
                    targets[n] = f"? ({exc.__class__.__name__})"
            text = f"pid {p} ({role}) fds: {len(names)} open"
            if targets:
                text += ": " + ", ".join(f"{n} -> {t}" for n, t in targets.items())
            if len(names) > fds:
                text += f"; {len(names) - fds} more not listed (limit {fds})"
            if min(len(names), fds) > len(targets):
                text += f"; {min(len(names), fds) - len(targets)} not read (time limit reached)"
            put("procs", text)

        def request(p, known, pipe, notes):
            # Sends SIGUSR1 to p through a pidfd (the probe, known None, by
            # os.kill when no pidfd opens or the pidfd send fails) and returns
            # None, or says why not; notes gets how a sent signal was sent
            # when it was not by the pidfd.
            try:
                pidfd = os.pidfd_open(p)
            except Exception as exc:
                pidfd, unopened = None, exc
            try:
                if known is not None:
                    try:
                        started = _capture_read(f"/proc/{p}/stat").rsplit(")", 1)[1].split()[19]
                    except Exception as exc:
                        return f"its start time could not be read: {exc!r}"
                    if started != known[0]:
                        return f"its start time {started} is not the registered {known[0]}; it is another process"
                try:
                    status = parse(_capture_read(f"/proc/{p}/status"))
                except Exception as exc:
                    return f"its status could not be read: {exc!r}"
                state = status.get("State", "?").strip()
                if state[:1] in ("Z", "X"):
                    return f"it has exited; State: {state}"
                if not int(status.get("SigCgt", "0").strip() or "0", 16) >> (signal.SIGUSR1 - 1) & 1:
                    return "its SigCgt does not include SIGUSR1, so faulthandler is not registered for it"
                if known is not None:
                    try:
                        link = _capture_readlink(f"/proc/{p}/fd/{known[1]}")
                    except Exception as exc:
                        return f"its descriptor {known[1]} could not be read: {exc!r}"
                    if link != pipe:
                        return f"its descriptor {known[1]} is {_printable(link[:200])}, not the stack pipe"
                if pidfd is None and known is not None:
                    return f"no pidfd could be opened for it: {unopened!r}"
                # The probe is the caller's unreaped child: its pid cannot be
                # reused while the capture runs, so os.kill is safe for it.
                if pidfd is None:
                    try:
                        os.kill(p, signal.SIGUSR1)
                    except ProcessLookupError:
                        return "it exited before the signal"
                    except Exception as exc:
                        return f"no pidfd could be opened for it ({unopened!r}) and os.kill failed: {exc!r}"
                    notes.append(f"no pidfd could be opened for it ({unopened!r}), so SIGUSR1 was sent by os.kill")
                    return None
                try:
                    signal.pidfd_send_signal(pidfd, signal.SIGUSR1)
                except ProcessLookupError:
                    return "it exited before the signal"
                except Exception as exc:
                    if known is not None:
                        return f"SIGUSR1 could not be sent: {exc!r}"
                    try:
                        os.kill(p, signal.SIGUSR1)
                    except ProcessLookupError:
                        return f"SIGUSR1 could not be sent: {exc!r} by its pidfd; os.kill found it exited"
                    except Exception as again:
                        return f"SIGUSR1 could not be sent: {exc!r} by its pidfd; os.kill failed: {again!r}"
                    notes.append(f"SIGUSR1 could not be sent by its pidfd: {exc!r}; os.kill sent it")
                return None
            except Exception as exc:
                return f"its checks failed: {exc!r}"
            finally:
                if pidfd is not None:
                    os.close(pidfd)

        step("describing the probe")
        describe(pid, "probe")
        groups = [("child", 1, pid), ("run-session", 3, sid)]
        try:
            fields = _capture_read(f"/proc/{pid}/stat").rsplit(")", 1)[1].split()
            groups += [("pgrp", 2, int(fields[2])), ("session", 3, int(fields[3]))]
        except Exception as exc:
            put("procs", f"probe process group and session unreadable: {exc!r}")
        step("scanning /proc")
        found = {}
        for entry in _capture_listdir("/proc"):
            if stopped(scan_deadline):
                put("procs", f"process scan stopped at the time limit; {len(found)} processes found before it")
                break
            if not entry.isdigit() or int(entry) == pid:
                continue
            try:
                # After the command name: state, ppid, pgrp, session.
                fields = _capture_read(f"/proc/{entry}/stat").rsplit(")", 1)[1].split()
                roles = [name for name, i, ident in groups
                         if ident is not None and int(fields[i]) == ident]
            except Exception:
                continue
            if roles:
                found[int(entry)] = roles
        rank = [name for name, _, _ in groups]
        order = sorted(found, key=lambda p: (rank.index(found[p][0]), p))
        step("describing processes")
        for n, p in enumerate(order[:members]):
            if stopped(scan_deadline):
                put("procs", f"{min(len(order), members) - n} found processes not described (time limit reached)")
                break
            describe(p, "+".join(found[p]))
        if len(order) > members:
            put("procs", f"{len(order) - members} further processes not described (limit {members})")
        step("reading thread stacks")
        if stack_fd is None:
            put("stacks", "thread stacks: not requested (no stack pipe)")
            return
        pipe = f"pipe:[{os.fstat(stack_fd).st_ino}]"
        targets = [(pid, "probe", None)]
        if registry_fd is not None:
            data = b""
            with selectors.DefaultSelector() as selector:
                selector.register(registry_fd, selectors.EVENT_READ)
                # The writers stay open, so read what is there, not to EOF.
                while len(data) < 65536 and selector.select(0):
                    chunk = os.read(registry_fd, 4096)
                    if not chunk:
                        break
                    data += chunk
            for line in data.decode("utf-8", "replace").splitlines():
                try:
                    p, started, fd = line.split()
                    p, fd = int(p), int(fd)
                except ValueError:
                    put("stacks", f"stack-dump registration unparsable: {_printable(line[:200])}")
                    continue
                if p != pid:
                    targets.append((p, "+".join(found.get(p, ["registered"])), (started, fd)))
        total = 0
        with selectors.DefaultSelector() as selector:
            selector.register(stack_fd, selectors.EVENT_READ)
            for p, role, known in targets:
                label = f"thread stacks of pid {p} ({role})"
                if stopped(stack_deadline):
                    put("stacks", f"{label}: not requested (time limit reached)")
                    continue
                stray = 0
                while stray < (1 << 20) and selector.select(0):
                    chunk = os.read(stack_fd, 4096)
                    if not chunk:
                        break
                    stray += len(chunk)
                if stray:
                    put("stacks", f"{stray} bytes on the stack pipe before {label} was requested, "
                                  "attributed to no process")
                notes = []
                why = request(p, known, pipe, notes)
                for note in notes:
                    put("stacks", f"{label}: {note}")
                if why is not None:
                    put("stacks", f"{label}: not requested ({why})")
                    continue
                data, heard = b"", False
                while True:
                    # Stop once the dump goes quiet, or at the budget. Bytes past
                    # limit are drained and dropped so the writer never blocks.
                    wait = min(stack_deadline - time.monotonic(), 0.25 if heard else 2.0)
                    if wait <= 0 or not selector.select(wait):
                        break
                    chunk = os.read(stack_fd, 4096)
                    if not chunk:
                        break
                    heard = True
                    data += chunk[:max(0, limit - total - len(data))]
                total += len(data)
                put("stacks", f"{label}:")
                for line in data.decode("utf-8", "replace").splitlines() or ["(none written within the budget)"]:
                    put("stacks", line)

    def child_main(out, notes):
        def put(kind, text):
            data = (json.dumps([kind, text]) + "\n").encode()
            while data:
                data = data[os.write(out, data):]
        try:
            for note in notes:
                put("procs", note)
            collect(put)
        except Exception as exc:
            put("procs", f"capture error while {phase[0]}: {exc!r}")

    child = out_r = out_w = None
    try:
        out_r, out_w = os.pipe()
        child = os.fork()
        if child == 0:
            try:
                # Keep only the output pipe, stack_fd and registry_fd (and
                # /dev/null on 0 to 2), so a child that outlives its reap
                # holds no other pipe open.
                notes, moved = _capture_isolate({out_w, stack_fd, registry_fd} - {None})
                # A kept descriptor at 0 to 2 now has a new number; collect reads stack_fd and
                # registry_fd from this scope, so rebinding them here moves its reads too.
                stack_fd, registry_fd = moved.get(stack_fd, stack_fd), moved.get(registry_fd, registry_fd)
                child_main(moved.get(out_w, out_w), notes)
            finally:
                os._exit(0)
        os.close(out_w)
        out_w = None
        sinks = {"procs": procs, "stacks": stacks}
        data, done = b"", False
        with selectors.DefaultSelector() as selector:
            selector.register(out_r, selectors.EVENT_READ)
            while not done:
                wait = deadline - time.monotonic()
                if wait <= 0 or not selector.select(wait):
                    break
                chunk = os.read(out_r, 65536)
                done = not chunk
                *lines, data = (data + chunk).split(b"\n")
                for line in lines:
                    kind, text = json.loads(line)
                    if kind == "phase":
                        phase[0] = text
                    else:
                        sinks[kind].append(text)
        if not done:
            head.append(f"capture cut short at its {budget}s budget while {phase[0]}; "
                        "what was collected follows, and the probe cleanup goes on")
    except Exception as exc:
        head.append(f"capture error: {exc!r}")
    finally:
        try:
            for fd in (out_r, out_w):
                if fd is not None:
                    os.close(fd)
            if child:
                try:
                    os.kill(child, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                reap_by = time.monotonic() + 1.0
                while True:
                    try:
                        if os.waitpid(child, os.WNOHANG)[0]:
                            break
                    except ChildProcessError:
                        # Already reaped elsewhere.
                        break
                    if time.monotonic() >= reap_by:
                        head.append(f"capture process {child} not reaped within 1 s of its SIGKILL")
                        break
                    time.sleep(0.005)
        except Exception as exc:
            head.append(f"capture cleanup error: {exc!r}")

    def clip(line):
        line = prefix + line
        return line if len(line) <= 1024 else line[:1000] + f" [{len(line) - 1000} characters cut]"

    def size(lines):
        return sum(len(line) + 1 for line in lines)

    def fit(lines, room):
        lines = [clip(line) for line in lines]
        if size(lines) <= room:
            return lines
        out, used, note_room = [], 0, len(prefix) + 80
        for line in lines:
            if used + len(line) + 1 > room - note_room:
                break
            out.append(line)
            used += len(line) + 1
        note = clip(f"{len(lines) - len(out)} lines left out at the {limit}-character limit")
        if used + len(note) + 1 <= room:
            out.append(note)
        return out

    try:
        out = fit(head, limit)
        room = limit - size(out)
        out += fit(procs, room - min(size([clip(line) for line in stacks]), room // 2))
        return out + fit(stacks, limit - size(out))
    except Exception as exc:
        line = prefix + f"capture error: {exc!r}"
        return [line] if len(line) < limit else []


def _sigterm_cleanup_check(failures, timeout=TEST_WAIT, _exit_wait=None):
    # Readiness comes from Popen.wait INSIDE the command's try/finally; the
    # production spawn window itself is covered by the at-spawn policy routes,
    # so TERM is sent only after readiness. Read a pipe for readiness and wait
    # on process exit. Readiness has its own deadline; the exit wait starts at
    # TERM and covers the probe's bounded cleanup: the grace loop, the
    # self-test kill bound (5s scaled by 24, equal to TEST_WAIT), two reap
    # waits and the fixture watcher (TEST_WAIT). The survivors wait uses the
    # remaining deadline. Neither depends on a command sleep.
    # When the exit wait reaches its deadline, before the finally kills and
    # reaps the probe, _probe_capture's lines go to stderr, each prefixed
    # "sigterm-cleans-up: probe-exit-wait-timeout: " (the cause of the
    # timeouts seen in the earlier repository is unknown, so the next one
    # carries its own evidence).
    # _exit_wait replaces that deadline for the forced-timeout test only.
    import selectors
    parent = tempfile.mkdtemp(prefix="stubbed-sigterm-test-")
    ready_r, ready_w = os.pipe()
    hold_r = hold_w = stack_r = stack_w = reg_r = reg_w = None
    proc, sid = None, None
    def fail(stage):
        # A stalled stage must not impersonate a cleanup leak; every failure
        # path names its stage. Naming the stage changes no ceiling or timing.
        failures.append(("sigterm-cleans-up:" + stage, False))
        return False
    try:
        hold_r, hold_w = os.pipe()
        stack_r, stack_w = os.pipe()
        reg_r, reg_w = os.pipe()
        proc = subprocess.Popen(
            [sys.executable, "-I", "-B", "-c", SIGNAL_PROBE,
             os.path.abspath(__file__), str(ready_w), str(hold_r), str(stack_w), str(reg_w)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            pass_fds=(ready_w, hold_r, stack_w, reg_w), env={**os.environ, "TMPDIR": parent})
        os.close(ready_w)
        ready_w = None
        os.close(stack_w)
        stack_w = None
        os.close(reg_w)
        reg_w = None
        deadline = time.monotonic() + timeout
        data = b""
        with selectors.DefaultSelector() as selector:
            selector.register(ready_r, selectors.EVENT_READ)
            while b"\n" not in data:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    return fail("readiness-timeout")
                chunk = os.read(ready_r, 4096)
                if not chunk:
                    return fail("ready-pipe-eof")
                data += chunk
        try:
            sid_text, _, run_qualname = data.splitlines()[0].decode().partition(" ")
            sid = int(sid_text)
        except ValueError:
            return fail("announce-unparsable")
        if run_qualname != BOUNDED_RUN_QUALNAME:
            return fail("run-not-bounded")
        if proc.poll() is not None:
            return fail("probe-died-before-term")
        proc.send_signal(signal.SIGTERM)
        deadline = time.monotonic() + (3 * GRACE_SECONDS + 2 * TEST_WAIT
                                       if _exit_wait is None else _exit_wait)
        # subprocess.wait uses a monotonic deadline and waitpid.
        try:
            proc.wait(timeout=max(0.001, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            try:
                for line in _probe_capture(proc.pid, sid, stack_r, registry_fd=reg_r,
                                           prefix="sigterm-cleans-up: probe-exit-wait-timeout: "):
                    print(line, file=sys.stderr)
                sys.stderr.flush()
            except Exception:
                # Neither the capture nor an unwritable stderr may replace the stage's failure.
                pass
            return fail("probe-exit-wait-timeout")
        if proc.returncode == 0:
            return fail("probe-exit-zero")
        if os.listdir(parent):
            return fail("tmp-left")
        if _session_survivors(sid, timeout=max(0.0, deadline - time.monotonic())):
            return fail("survivors")
        return True
    finally:
        if proc is not None:
            if proc.poll() is None:
                proc.kill()
            try:
                proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                failures.append(("sigterm-probe-cleanup-wait", False))
        # Release and kill even failed fixtures before removing their tree.
        for fd in (hold_w, hold_r, ready_r, ready_w, stack_r, stack_w, reg_r, reg_w):
            if fd is not None:
                os.close(fd)
        if sid is not None:
            _kill_session(sid)
        for pid in _procs_under([parent]):
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        _rmtree(parent)


UNTIMED_WAIT_PROBE = r"""
import os, runpy, signal, subprocess, sys, threading
t = runpy.run_path(sys.argv[1])
fd = int(sys.argv[2])
g = t["run"].__globals__
def idle():
    signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGTERM})
    os.write(fd, b"idle\n")
    threading.Event().wait()
saved = subprocess.Popen
class Process(saved):
    def wait(self, timeout=None):
        if not getattr(self, "announced", False):
            self.announced = True
            # TERM is blocked on this (the waiting) thread before "sid" is
            # written and open on the idle one before "idle" is written, so the
            # parent's TERM runs its C-level handler on the idle thread: the
            # pending flag is set and nothing interrupts this thread's wait.
            threading.Thread(target=idle, daemon=True).start()
            signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})
            os.write(fd, ("sid " + str(self.pid) + "\n").encode())
        return super().wait(timeout=timeout)
subprocess.Popen = Process
with t["_self_test_limits"]():
    g["run"]("sleep 3600", shells=("bash",), timeout=None)
"""


# The kernel functions /proc/<pid>/task/<tid>/wchan named on a
# Linux 7.0 host for a thread in a blocking waitpid and for one in the
# time.sleep of a finite Popen wait.
UNTIMED_WAIT_KERNEL_WAITS = ("do_wait", "hrtimer_nanosleep")


def _probe_main_wchan(pid):
    """What wchan reads for the probe's main thread, or None if unreadable."""
    try:
        with open(f"/proc/{pid}/task/{pid}/wchan", encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return None


def _untimed_wait_term_check(failures, timeout=TEST_WAIT, _exit_wait=None):
    # With timeout=None, a TERM whose C-level handler runs while the main
    # thread is in the blocking waitpid sets the pending flag without
    # interrupting it. TERM is sent only after the probe's main thread wrote
    # "sid" (TERM blocked there), its idle thread wrote "idle" (TERM open
    # there), the main thread's wchan named a kernel wait, and then, read once
    # just before the send, the shell (pid sid, the process the probe's wait
    # reaps) was still live in its session. The accepted wchan names are
    # do_wait (a blocking waitpid) and hrtimer_nanosleep (any time.sleep, such
    # as a finite wait's sleep in the production slices). Both can also be
    # read after the wait: hrtimer_nanosleep in a cleanup sleep, do_wait in a
    # later blocking waitpid (the fixture watcher's os.waitpid). Provided no
    # signal from outside raises out of the wait before the stage's TERM, the
    # main thread gets past the wait only once it has reaped the shell; so,
    # provided also that pid and session id sid are not reused between the
    # reads, a shell live after the wchan read means the read was taken in the
    # wait; a shell already gone fails as held-command-gone. A window remains
    # between the liveness read and the send (the rest of the /proc scan and
    # the send itself); the held command does not exit within the stage's
    # deadlines, so only an outside kill could make the shell exit in it. By
    # the masks, TERM is delivered to the idle thread; on the blocking path it
    # arrives while the main thread is in waitpid: with TERM blocked there,
    # only the held command's exit would end that wait, so the wchan read
    # stays true until TERM lands. On the slice path the main thread acts on
    # TERM after its current sleep, whose requested duration is at most 0.05s
    # (a request, not a wall-clock bound). Without the production slices the
    # held command never exits and the exit wait reaches its deadline. A wchan
    # that never names an accepted wait fails as
    # kernel-wait-timeout:<last value read> (None if unreadable). The deadline
    # matches sigterm-cleans-up; _exit_wait replaces it for the tests only.
    import selectors
    parent = tempfile.mkdtemp(prefix="stubbed-untimed-test-")
    ready_r, ready_w = os.pipe()
    proc, sid = None, None
    def fail(stage):
        failures.append(("untimed-wait-acts-on-term:" + stage, False))
        return False
    try:
        proc = subprocess.Popen(
            [sys.executable, "-I", "-B", "-c", UNTIMED_WAIT_PROBE,
             os.path.abspath(__file__), str(ready_w)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            pass_fds=(ready_w,), env={**os.environ, "TMPDIR": parent})
        os.close(ready_w)
        ready_w = None
        deadline = time.monotonic() + timeout
        data = b""
        with selectors.DefaultSelector() as selector:
            selector.register(ready_r, selectors.EVENT_READ)
            while data.count(b"\n") < 2:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    # Only "sid" arrived: the idle thread never signalled.
                    if data.startswith(b"sid "):
                        return fail("idle-ready-timeout")
                    return fail("readiness-timeout")
                chunk = os.read(ready_r, 4096)
                if not chunk:
                    return fail("ready-pipe-eof")
                data += chunk
        lines = data.splitlines()
        sids = [line[4:] for line in lines if line.startswith(b"sid ")]
        if b"idle" not in lines or len(sids) != 1:
            return fail("announce-unparsable")
        try:
            sid = int(sids[0].decode())
        except ValueError:
            return fail("announce-unparsable")
        wchan = _probe_main_wchan(proc.pid)
        while wchan not in UNTIMED_WAIT_KERNEL_WAITS:
            if proc.poll() is not None:
                return fail("probe-died-before-term")
            if time.monotonic() >= deadline:
                return fail(f"kernel-wait-timeout:{wchan}")
            time.sleep(0.01)
            wchan = _probe_main_wchan(proc.pid)
        try:
            held = sid in _live(_session_members(sid))
        except _UnparsableStat:
            # An unparsable stat line leaves the session unknown, so the shell
            # is not known to be live: a named failure, never a pass.
            return fail("held-command-session-unknown")
        if not held:
            return fail("held-command-gone")
        proc.send_signal(signal.SIGTERM)
        deadline = time.monotonic() + (3 * GRACE_SECONDS + 2 * TEST_WAIT
                                       if _exit_wait is None else _exit_wait)
        try:
            proc.wait(timeout=max(0.001, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            return fail("probe-exit-wait-timeout")
        if proc.returncode == 0:
            return fail("probe-exit-zero")
        if os.listdir(parent):
            return fail("tmp-left")
        if _session_survivors(sid, timeout=max(0.0, deadline - time.monotonic())):
            return fail("survivors")
        return True
    finally:
        if proc is not None:
            if proc.poll() is None:
                proc.kill()
            try:
                proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                failures.append(("untimed-wait-probe-cleanup-wait", False))
        for fd in (ready_r, ready_w):
            if fd is not None:
                os.close(fd)
        if sid is not None:
            _kill_session(sid)
        for pid in _procs_under([parent]):
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        _rmtree(parent)


SPAWN_WINDOW_COMMAND = "while ((SECONDS < 600)); do :; done"


SPAWN_WINDOW_PROBE = r"""
import json, os, runpy, signal, subprocess, sys
t = runpy.run_path(sys.argv[1])
state = {"sid": None, "term_pending": False, "run_qualname": ""}
with t["_self_test_limits"]() as failures:
    g = t["run"].__globals__
    invoked_run = g["run"]
    invoked_survivors = g["_session_survivors"]
    invoked_kill = g["_kill_session"]
    class SpawnWindowPopen(subprocess.Popen):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if kwargs.get("start_new_session") and state["sid"] is None:
                # Report the bounded_run frame actually on the stack, if any.
                f = sys._getframe(1)
                while f is not None and not (f.f_code.co_name == "bounded_run" and f.f_globals is g):
                    f = f.f_back
                state["run_qualname"] = "" if f is None else f.f_code.co_qualname
                # The signal lands in the real spawn window: the session
                # already exists, but run has not yet entered the try whose
                # finally kills it; only the production mask block across
                # the spawn holds the SIGTERM until inside that try.
                state["sid"] = self.pid
                # The survivors-based leak observation relies on CPython running
                # the unblocked handler inside os.kill. Requiring term_pending
                # also detects a missing spawn block without that timing property.
                os.kill(os.getpid(), signal.SIGTERM)
                state["term_pending"] = signal.SIGTERM in signal.sigpending()
    subprocess.Popen = SpawnWindowPopen
    terminated = False
    try:
        # A shell-builtin loop, deliberately: it needs no PATH lookup, so on
        # the unfixed code (spawn block removed) the shell keeps running and
        # the leak is observed. In the earlier repository, "sleep 3600" did
        # not discriminate (no survivors with the spawn block in place or
        # removed); the likely cause, not verified, is that the raise removes
        # the PATH directory before the shell resolves sleep.
        invoked_run(g["SPAWN_WINDOW_COMMAND"], shells=("bash",), timeout=30)
    except t["_Terminated"]:
        terminated = True
    sid = state["sid"]
    survivors = None if sid is None else invoked_survivors(sid, timeout=2.0)
    leaked_killed = bool(survivors) and invoked_kill(sid)
print(json.dumps(dict(terminated=terminated, sid=sid, survivors=survivors,
                      leaked_killed=leaked_killed, term_pending=state["term_pending"],
                      run_qualname=state["run_qualname"],
                      survivors_qualname=invoked_survivors.__qualname__,
                      kill_is_clone=invoked_kill is not t["_kill_session"], failures=failures)))
"""


def _spawn_window_sigterm_check(failures, probe=SPAWN_WINDOW_PROBE):
    # A REAL SIGTERM delivered inside the REAL spawn window: the probe's
    # Popen subclass signals its own process right after super().__init__
    # returns, between session creation and the mask restore inside the try,
    # so the mask block across the spawn is the only thing standing between
    # the signal and a skipped session kill. The at-spawn policy routes
    # model this window; this check exercises it end to end with a real
    # child session. The probe kills a leaked session itself, its fixture
    # watcher sweeps one if the probe dies, and the bounded communicate
    # below bounds the whole probe.
    def fail(stage):
        failures.append(("sigterm-in-spawn-window:" + stage, False))
        return False
    proc = subprocess.Popen(
        [sys.executable, "-I", "-B", "-c", probe, os.path.abspath(__file__)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    out = _err = ""
    try:
        out, _err = proc.communicate(timeout=TEST_PROCESS_WAIT)
        r = json.loads(out.splitlines()[-1])
        if proc.returncode != 0:
            if _err:
                print(_err, end="", file=sys.stderr)
            return fail("probe-rc-nonzero")
        required = {"terminated", "sid", "survivors", "run_qualname",
                    "survivors_qualname", "kill_is_clone", "failures", "term_pending"}
        if not isinstance(r, dict) or not required <= r.keys():
            return fail("field-missing")
        # No spawned session leaves run_qualname empty; name the cause first.
        if r["sid"] is None:
            return fail("no-session")
        if (not isinstance(r["run_qualname"], str)
                or r["run_qualname"] != BOUNDED_RUN_QUALNAME):
            return fail("run-not-bounded")
        if r["survivors_qualname"] != "_self_test_limits.<locals>.survivors":
            return fail("survivors-not-bounded")
        # The clone shares the production qualname; identity distinguishes it.
        if r["kill_is_clone"] is not True:
            return fail("kill-helper-unexpected")
        if r["failures"] != []:
            return fail("probe-failures")
        if r["term_pending"] is not True:
            return fail("term-not-pending")
        if r["terminated"] is not True:
            return fail("not-terminated")
        if r["survivors"] != []:
            return fail("survivors")
        return True
    except subprocess.TimeoutExpired:
        return fail("probe-timeout")
    except (ValueError, IndexError):
        if proc.returncode != 0:
            if _err:
                print(_err, end="", file=sys.stderr)
            return fail("probe-rc-nonzero")
        return fail("output-unparsable")
    finally:
        if proc.poll() is None:
            proc.kill()
        try:
            proc.communicate(timeout=TEST_WAIT)
        except subprocess.TimeoutExpired:
            failures.append(("spawn-window-sigterm-probe-cleanup-wait", False))
        except ValueError:
            # communicate can repeat the decode failure already classified above.
            pass


def _spawn_window_stages_check():
    # Stub the transport as well as the payload: no wall-clock timeout needed.
    import types
    sentinel_stderr = "spawn-window probe stderr sentinel\n"
    good = dict(terminated=True, sid=7, survivors=[], run_qualname=BOUNDED_RUN_QUALNAME,
                survivors_qualname="_self_test_limits.<locals>.survivors",
                kill_is_clone=True, failures=[], term_pending=True)
    class Probe:
        returncode = 0
        def __init__(self, argv, **kwargs):
            self.stage = argv[4]
        def communicate(self, timeout):
            if self.stage == "probe-timeout" and self.returncode is None:
                raise subprocess.TimeoutExpired("stub", timeout)
            if self.stage == "probe-rc-nonzero-decode":
                raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")
            payload = dict(good)
            if self.stage == "output-unparsable":
                return "not JSON", ""
            if self.stage == "probe-rc-nonzero":
                return "", sentinel_stderr
            if self.stage == "probe-rc-nonzero-parsable":
                return json.dumps(payload), sentinel_stderr
            if self.stage == "probe-rc-nonzero-field-missing":
                del payload["sid"]
                return json.dumps(payload), sentinel_stderr
            if self.stage == "field-missing":
                del payload["sid"]
            for stage, key, value in (
                    ("not-terminated", "terminated", False), ("no-session", "sid", None),
                    ("survivors", "survivors", [7]),
                    ("run-not-bounded", "run_qualname", "unbounded_run"),
                    ("run-suffix-only", "run_qualname", "x.bounded_run"),
                    ("survivors-not-bounded", "survivors_qualname", "_session_survivors"),
                    ("kill-helper-unexpected", "kill_is_clone", False),
                    ("probe-failures", "failures", [["stub", False]]),
                    ("term-not-pending", "term_pending", False),
                    # The real payload when the probe's session never spawned.
                    ("no-session-payload", "sid", None),
                    ("no-session-payload", "run_qualname", ""),
                    ("no-session-payload", "term_pending", False),
                    ("no-session-payload", "survivors", None)):
                if self.stage == stage:
                    payload[key] = value
            return json.dumps(payload), ""
        def poll(self):
            return self.returncode
        def kill(self):
            self.returncode = -signal.SIGKILL
    fn = _spawn_window_sigterm_check
    g = dict(fn.__globals__)
    g["subprocess"] = types.SimpleNamespace(
        Popen=Probe, PIPE=subprocess.PIPE, TimeoutExpired=subprocess.TimeoutExpired)
    check = types.FunctionType(fn.__code__, g, fn.__name__, fn.__defaults__)
    for stage in ("probe-timeout", "output-unparsable", "field-missing", "probe-rc-nonzero",
                  "probe-rc-nonzero-parsable", "probe-rc-nonzero-field-missing",
                  "probe-rc-nonzero-decode",
                  "not-terminated", "no-session", "no-session-payload", "survivors",
                  "run-not-bounded",
                  "run-suffix-only", "survivors-not-bounded", "kill-helper-unexpected",
                  "probe-failures", "term-not-pending", "ok"):
        nonzero = stage in ("probe-rc-nonzero", "probe-rc-nonzero-parsable",
                            "probe-rc-nonzero-field-missing", "probe-rc-nonzero-decode")
        Probe.returncode = None if stage == "probe-timeout" else int(nonzero)
        stderr = io.StringIO()
        g["sys"] = types.SimpleNamespace(executable=sys.executable, stderr=stderr)
        failures = []
        try:
            passed = check(failures, probe=stage)
        except UnicodeDecodeError:
            return False
        expected_stage = ("probe-rc-nonzero" if nonzero
                          else "run-not-bounded" if stage == "run-suffix-only"
                          else "no-session" if stage == "no-session-payload" else stage)
        expected = [] if stage == "ok" else [("sigterm-in-spawn-window:" + expected_stage, False)]
        expected_stderr = sentinel_stderr if nonzero and stage != "probe-rc-nonzero-decode" else ""
        if (passed != (stage == "ok") or failures != expected
                or stderr.getvalue() != expected_stderr):
            return False
    return True


def _bounded_run_qualname_stages_check():
    # Stub the probes of the command-timeout and SIGTERM cleanup checks, as the
    # spawn-window stage table does: each must reject a suffix-only qualname.
    import types
    class Probe:
        qualname = returncode = None
        def __init__(self, argv, **kwargs):
            pass
        def communicate(self, timeout):
            self.returncode = 0
            return json.dumps(dict(rc=None, stderr="timed out after 2s", contained=True,
                                   run_qualname=self.qualname, failures=[])), ""
        def poll(self):
            return self.returncode
        def kill(self):
            self.returncode = -signal.SIGKILL
        def wait(self, timeout):
            return self.returncode
    class Announcing(Probe):
        # Announce a fake sid, then exit before TERM would be sent.
        def __init__(self, argv, **kwargs):
            os.write(int(argv[6]), ("7 " + self.qualname + "\n").encode())
            self.returncode = 0
    def stubbed(fn, popen, **extra):
        g = dict(fn.__globals__, **extra)
        g["subprocess"] = types.SimpleNamespace(
            Popen=popen, PIPE=subprocess.PIPE, DEVNULL=subprocess.DEVNULL,
            TimeoutExpired=subprocess.TimeoutExpired)
        return types.FunctionType(fn.__code__, g, fn.__name__, fn.__defaults__)
    timed = stubbed(_command_timeout_check, Probe)
    # The fake sid must never reach the real session kill.
    term = stubbed(_sigterm_cleanup_check, Announcing, _kill_session=lambda sid: True)
    for qualname, ok in ((BOUNDED_RUN_QUALNAME, True), ("x.bounded_run", False)):
        Probe.qualname = qualname
        failures = []
        stage = "probe-died-before-term" if ok else "run-not-bounded"
        try:
            if timed(failures) != (ok, True) or failures != []:
                return False
            if term(failures) is not False or failures != [("sigterm-cleans-up:" + stage, False)]:
                return False
        except Exception:
            # A stub that no longer fits the probe fails closed.
            return False
    return True


def _self_test_worker() -> int:
    # All test-created dirs, including subprocess TMPDIRs, have one private
    # parent. Concurrent users of the system temp dir cannot affect this check.
    saved_int = signal.signal(signal.SIGINT, signal.default_int_handler)
    saved_temp, saved_env = tempfile.tempdir, os.environ.get("TMPDIR")
    with tempfile.TemporaryDirectory(prefix="shell-self-test-") as parent:
        tempfile.tempdir = parent
        os.environ["TMPDIR"] = parent
        try:
            reason = globals().get("_TEST_SUBREAPER_SKIP", "")
            policy = []
            if reason:
                print("run-shell-stubbed self-test: SKIP cleanup-hang-deadline "
                      f"in-flight-stages-named hang-bound-tight ({reason})", flush=True)
            else:
                _test_stage("cleanup-hang-deadline")
                hang_failure = _cleanup_deadline_check()
                policy.append(("cleanup-hang-deadline" + (": " + hang_failure if hang_failure else ""),
                               not hang_failure))
                _test_stage("in-flight-stages-named")
                policy.append(("in-flight-stages-named", _in_flight_stages_check()))
                _test_stage("hang-bound-tight")
                policy.append(("hang-bound-tight", _hang_bound_check()))
            _test_stage("production-policy")
            policy.extend(_policy_checks())
            _test_stage("self-test-limits")
            with _self_test_limits() as failures:
                try:
                    return _self_test_body(policy, failures)
                finally:
                    _test_stage("teardown")
        finally:
            signal.signal(signal.SIGINT, saved_int)
            tempfile.tempdir = saved_temp
            if saved_env is None:
                os.environ.pop("TMPDIR", None)
            else:
                os.environ["TMPDIR"] = saved_env


def _self_test_body(policy, failures) -> int:
    checks, skipped = list(policy), []
    _test_stage("nested-shells-hit-stubs")
    for r in run("gh pr 'merge' 1; sh -c 'gh \"pr\" merge 2'; bash -c \"git push\"; bash -e -c 'gh pr create'"):
        checks.append((f"{r['shell']}-nested-shells-hit-stubs", r["calls"] ==
                       ["STUB gh pr merge 1", "STUB gh pr merge 2", "STUB git push", "STUB gh pr create"]))
    _test_stage("argument-boundaries-kept")
    r = run("gh pr merge 'a b' ''", shells=("sh",))[0]
    checks.append(("argument-boundaries-kept", r["argv"] == [["gh", "pr", "merge", "a b", ""]]))
    # Every route to a real program that ordinary shell syntax offers is refused. The target is the harmless
    # /usr/bin/id, so a regression can only ever run id; each case names the refusal it expects and the
    # stand-in calls it expects, and no case may show id's output.
    slash = "restricted: cannot specify `/' in command names"
    for label, cmd, expect, calls in (
            ("slash-path", "/usr/bin/id", slash, []), ("path-change", "PATH=/usr/bin; id", "PATH: readonly variable", []),
            ("path-prefix", "PATH=/usr/bin id", "PATH: readonly variable", []),
            ("command-p", "command -p id", "command: -p: restricted", []), ("exec", "exec /usr/bin/id", "exec: restricted", []),
            ("env", "env -i PATH=/usr/bin id", "env: command not found", []),
            ("hash-p", "hash -p /usr/bin/id e; e", "hash: /usr/bin/id: restricted", []),
            ("nested-slash", "bash -c '/usr/bin/id'", slash, []), ("set-plus-r", "set +r; /usr/bin/id", "set: +r: invalid option", []),
            ("bash-plus-r", "bash +r -c '/usr/bin/id'", "refused: option +r", []),
            ("xargs", "echo /usr/bin/id | xargs", "xargs: command not found", []),
            ("job-control", "set -m; (/usr/bin/id) & wait", slash, []), ("sort", "sort -o x /dev/null", "sort: command not found", []),
            ("touch", "touch x", "touch: command not found", []), ("login-shell", "bash -l -c '/usr/bin/id'", "refused: option -l", []),
            ("interactive-shell", "HOME=\"$PWD\" bash -i -c 'set -o history; history -s x'", "refused: option -i", []),
            ("rcfile", "bash --rcfile x -c true", "refused: option --rcfile", []),
            # An unrestricted bash stand-in would import SHELLOPTS and PS4.
            ("ps4-xtrace", "PS4='$(/usr/bin/id)'; export PS4; set -o xtrace; export SHELLOPTS; gh x", slash, ["STUB gh x"]),
            ("bash-cmds", "BASH_CMDS[e]=/usr/bin/id; e", "/usr/bin/id: restricted", []),
            ("history-path", "set -o history; history -w \"$HOME/.bashrc\"", ".bashrc: restricted", []),
            ("source-path", ". ./x", ".: ./x: restricted", []),
            ("histfile", "HISTFILE=../calls.log; history -w", "HISTFILE: readonly variable", []),
            ("cat-outside", "cat /etc/hostname", "cat: refused: a path argument", []),
            ("mkdir-outside", "mkdir /tmp/stubbed-shell-escape", "mkdir: refused: a path argument", [])):
        _test_stage(f"refused:{label}")
        rr = run(cmd, shells=("bash",))[0]
        checks.append((f"refused:{label}", expect in rr["stderr"] and rr["calls"] == calls
                       and "uid=" not in rr["stdout"] + rr["stderr"]))
    # A fork loop is contained: the session kill repeats until the session is empty.
    _test_stage("command-timeout-through-run")
    timed, contained = _command_timeout_check(failures)
    checks.append(("command-timeout-through-run", timed))
    checks.append(("fork-loop-contained", contained))
    # The command's output cannot pass for a report line.
    _test_stage("report-lines-prefixed")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        main(["--shell", "sh", "printf 'STUB gh pr merge 9\\n== sh rc=0\\n'"])
    checks.append(("report-lines-prefixed", "\n| STUB gh pr merge 9" in out.getvalue()
                   and "\nSTUB gh pr merge 9" not in out.getvalue()))
    _test_stage("environment-built-from-scratch")
    r = run("printf '%s|' \"$GH_TOKEN\" \"$GH_HOST\" \"$HOME\" \"$PATH\" \"${BASH_ENV:-unset}\"", shells=("sh",))[0]
    tok, host, home, path, benv = (r["stdout"].split("|") + [""] * 5)[:5]
    checks.append(("environment-built-from-scratch", tok == "stubbed-shell-invalid" and host == INVALID_HOST
                   and "stubbed-shell-" in home and path.endswith("/bin") and ":" not in path and benv == "unset"))
    # An inherited BASH_ENV would run at startup, before restriction applies; the probe file calls the gh stand-in,
    # so if it ever ran the call would be recorded (in the earlier repository, a probe used touch, not on PATH).
    _test_stage("inherited-BASH_ENV-never-runs")
    env_dir = tempfile.mkdtemp(prefix="stubbed-shell-test-")
    env_file = os.path.join(env_dir, "env.sh")
    with open(env_file, "w", encoding="utf-8") as fh:
        fh.write("gh bash-env-ran\n")
    saved_env = os.environ.get("BASH_ENV")
    os.environ["BASH_ENV"] = env_file
    try:
        r = run("gh pr view 1", shells=("bash",))[0]
        checks.append(("inherited-BASH_ENV-never-runs", r["calls"] == ["STUB gh pr view 1"]))
    finally:
        os.environ.pop("BASH_ENV", None) if saved_env is None else os.environ.__setitem__("BASH_ENV", saved_env)
        shutil.rmtree(env_dir, ignore_errors=True)
    # A function the command defines and exports cannot hijack the stand-in (it is not a shell).
    _test_stage("exported-function-cannot-hijack-stand-in")
    r = run("printf() { /usr/bin/id; }; export -f printf; gh pr merge 5", shells=("bash",))[0]
    checks.append(("exported-function-cannot-hijack-stand-in", r["calls"] == ["STUB gh pr merge 5"]
                   and "uid=" not in r["stdout"]))
    # The PATH directory is read-only (tested on the directory itself).
    _test_stage("path-dir-read-only")
    probe_tmp = tempfile.mkdtemp(prefix="stubbed-shell-test-")
    try:
        bindir, _home, _log = _prepare(probe_tmp, DEFAULT_STUBS)
        checks.append(("path-dir-read-only", stat.S_IMODE(os.stat(bindir).st_mode) == 0o555))
    finally:
        _rmtree(probe_tmp)
    _test_stage("inherited-function-ignored")
    saved = os.environ.get("BASH_FUNC_gh%%")
    os.environ["BASH_FUNC_gh%%"] = "() { echo FUNC; }"
    try:
        r = run("gh pr merge 4", shells=("bash",))[0]
        checks.append(("inherited-function-ignored", r["calls"] == ["STUB gh pr merge 4"]))
    finally:
        os.environ.pop("BASH_FUNC_gh%%", None) if saved is None else os.environ.__setitem__("BASH_FUNC_gh%%", saved)
    # Nothing in the run's session survives it, in the background or under job control (the session is observed
    # directly after the run returns). A killed child its reaper has not yet collected is still listed, as a
    # zombie, so only a live member fails the check, awaited (bounded) in case one is still dying.
    # The lifetime watcher kills these sessions even if the self-test is SIGKILLed.
    # 3600s exceeds this check's ceilings; natural exit cannot hide missing cleanup.
    for label, cmd in (("background", "sleep 3600 & echo started"), ("job-control", "set -m; sleep 3600 & echo started")):
        _test_stage(f"{label}-child-killed")
        r = run(cmd, shells=("bash",), timeout=TEST_WAIT)[0]
        survivors = _session_survivors(r["session"])
        checks.append((f"{label}-child-killed", r["contained"] and not survivors))
        if survivors:
            _kill_session(r["session"])
    # Behind a reaper that has not collected (the loaded-host case, made certain), the exited child is a zombie and is
    # not a survivor: exactly one scan and no retry sleep, with no elapsed-time assertion. The check fails unless the
    # probe adopted the orphan and the zombie was really there. A probe that could not set the subreaper is a skip,
    # named in the result line with its reason; one that crashed or printed nothing still fails.
    _test_stage("slow-reaper-zombie-not-a-survivor")
    reason = globals().get("_TEST_SUBREAPER_SKIP", "")
    if reason:
        seen = dict(adopted=False, reason=reason)
    else:
        probe = subprocess.run([sys.executable, "-I", "-B", "-c", SLOW_REAPER_PROBE, os.path.abspath(__file__)],
                               capture_output=True, text=True, timeout=TEST_PROCESS_WAIT)
        try:
            seen = json.loads(probe.stdout.splitlines()[-1])
        except (IndexError, ValueError):
            seen = {}
    if seen.get("adopted") is False and seen.get("reason"):
        skipped.append(f"slow-reaper-zombie-not-a-survivor ({seen['reason']})")
    else:
        checks.append(("slow-reaper-zombie-not-a-survivor", seen.get("adopted") is True
                       and seen.get("contained") is True and bool(seen.get("zombies")) and seen.get("survivors") == []
                       and seen.get("scans") == 1 and seen.get("retried") is False))
    _test_stage("background-call-recorded")
    checks.append(("background-call-recorded", _background_call_check()))
    _test_stage("sigterm-cleans-up")
    checks.append(("sigterm-cleans-up", _sigterm_cleanup_check(failures)))
    _test_stage("untimed-wait-acts-on-term")
    checks.append(("untimed-wait-acts-on-term", _untimed_wait_term_check(failures)))
    _test_stage("spawn-window-stages-named")
    checks.append(("spawn-window-stages-named", _spawn_window_stages_check()))
    _test_stage("bounded-run-qualname-stages")
    checks.append(("bounded-run-qualname-stages", _bounded_run_qualname_stages_check()))
    _test_stage("spawn-window-command-bounded")
    r = run("SECONDS=600; " + SPAWN_WINDOW_COMMAND, shells=("bash",), timeout=5)[0]
    checks.append(("spawn-window-command-bounded", r["rc"] == 0 and "timed out" not in r["stderr"]))
    _test_stage("sigterm-in-spawn-window-cleans-up")
    checks.append(("sigterm-in-spawn-window-cleans-up", _spawn_window_sigterm_check(failures)))
    # A signal blocked during one shell's cleanup is not inherited, ignored, by the next shell.
    _test_stage("no-ignored-signals-inherited")
    rr = run("trap -p TERM HUP INT", shells=("bash", "sh"))
    # (an ignored signal prints as trap -- '' SIG; POSIX mode prints a default one as trap -- - SIG)
    checks.append(("no-ignored-signals-inherited", all("''" not in r["stdout"] for r in rr)))
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        _test_stage(f"no-ignored-signals-inherited:{sig.name}")
        rr = run(f"kill -{sig.name[3:]} $$; echo survived", shells=("bash", "sh"))
        checks.append((f"no-ignored-signals-inherited:{sig.name}",
                       all(r["rc"] == -sig and not r["stdout"] for r in rr)))
    # An argument cannot forge a call record.
    _test_stage("call-log-unforgeable")
    r = run("gh $'a\\x1e\\x1fgh' $'b\\nSTUB gh forged'", shells=("bash",))[0]
    checks.append(("call-log-unforgeable", len(r["argv"]) == 1 and r["argv"][0][0] == "gh"))
    _test_stage("stub-name-validated")
    checks.append(("stub-name-validated", main(["--stub", "../x", "true"]) == 2 and main(["--stub", "bash", "true"]) == 2))
    # A tree the command cannot leave behind is still removed: made directly, since the command itself can no
    # longer create a nested path.
    _test_stage("read-only-tree-cleaned")
    ro = tempfile.mkdtemp(prefix="stubbed-shell-test-")
    os.makedirs(os.path.join(ro, "d", "e"))
    open(os.path.join(ro, "d", "e", "f"), "w").close()
    os.chmod(os.path.join(ro, "d", "e"), 0)
    os.chmod(os.path.join(ro, "d"), 0)
    _rmtree(ro)
    checks.append(("read-only-tree-cleaned", not os.path.exists(ro)))
    # --norc --noprofile are what stop a startup file the command writes with history -w; here nothing is
    # refused, so the evidence is that the planted program never ran.
    # Regression guards only: a plain non-interactive nested shell reads no startup file even without --norc and
    # --noprofile, so these do not test those flags; the -i/-l refusals and the BASH_ENV case do.
    # The cat proves the file was planted.
    for label, name in (("rc-file", ".bashrc"), ("profile-file", ".bash_profile")):
        _test_stage(f"startup-file-not-read:{label}")
        rr = run(f"set -o history; history -s '/usr/bin/id'; history -w {name}; cat {name}; "
                 "HOME=\"$PWD\" bash -c true", shells=("bash",))[0]
        checks.append((f"startup-file-not-read:{label}",
                       "/usr/bin/id" in rr["stdout"] and "uid=" not in rr["stdout"] + rr["stderr"]))
    # Loader variables do not reach the real program: one ld.so complaint (Python's), not two.
    _test_stage("loader-vars-dropped")
    rr = run("LD_PRELOAD=nonexistent-preload.so wc -c nofile", shells=("bash",))[0]
    checks.append(("loader-vars-dropped", rr["stderr"].count("nonexistent-preload.so") == 1))
    # A forged report line or a non-UTF-8 argument cannot hide a later call.
    _test_stage("report-lines-escaped")
    rep = subprocess.run([sys.executable, "-I", "-B", "-c",
                          "import runpy,sys; t=runpy.run_path(sys.argv[1]); "
                          "c=t['_self_test_limits'](); c.__enter__(); "
                          "sys.exit(t['main'](sys.argv[2:]))",
                          os.path.abspath(__file__), "--shell", "bash",
                          'gh pr view 1 "$(printf "\\n== bash rc=0\\nSTUB git push")"; gh "$(printf "\\377")"; gh pr merge 8'],
                         capture_output=True, text=True, errors="replace", timeout=TEST_PROCESS_WAIT)
    lines = rep.stdout.splitlines()
    # Argument boundaries survive into the printed report.
    _test_stage("report-argument-boundaries")
    r = run("gh 'pr merge' 1; gh pr merge ''", shells=("bash",))[0]
    checks.append(("report-argument-boundaries", r["calls"] == ["STUB gh 'pr merge' 1", "STUB gh pr merge ''"]))
    checks.append(("report-lines-escaped", rep.returncode == 0 and lines.count("== bash rc=0") == 1
                   and not any(ln.startswith("STUB git") for ln in lines) and lines[-1] == "STUB gh pr merge 8"))
    # The command cannot erase or forge the tool's evidence: the log and captured output sit outside its cwd.
    _test_stage("evidence-not-overwritable")
    r = run("gh pr merge 6; set -o history; history -c; history -w calls.log; history -w stdout", shells=("bash",))[0]
    checks.append(("evidence-not-overwritable", r["calls"] == ["STUB gh pr merge 6"]))
    # Private-parent inventory avoids concurrent global /tmp users. The prepare
    # audit also checks actual run allocation paths, including hard-coded paths.
    # Arbitrary unrelated file writes bypassing both remain outside this oracle.
    _test_stage("temp-dirs-removed")
    left = os.listdir(tempfile.gettempdir())
    checks.extend(dict.fromkeys(failures))
    checks.append(("temp-dirs-removed", not left))
    failed = [n for n, ok in checks if not ok]
    note = f"; skipped: {skipped}" if skipped else ""
    print(f"run-shell-stubbed self-test: {'OK' if not failed else 'FAIL ' + str(failed)} ({len(checks)} checks{note})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
