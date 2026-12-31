#!/usr/bin/env bash
#
# pre-push-guard.sh
#
# The single pre-push QA gate, run by the installed git pre-push hook:
#
#   .claude/skills/corpus-management/tools/install-git-hooks.sh       # once per clone, shared by worktrees
#   .claude/skills/corpus-management/tools/install-git-hooks.sh --check
#   git push -u origin <branch>
#
# A direct run remains available; every guarded push runs the guard again.
# Hook output streams through a regular file; direct pipes retain the pipe refusal.
# Git --no-verify and core.hooksPath can bypass hooks; see .claude/skills/corpus-management/tools/README.md.
#
# A push whose every changed path is site-only, or that is pages-only, and that
# clears every check below that would send it to the full guard, takes the FAST
# PATH described below; any other push runs the full guard. Unless a pass of an
# earlier full run is accepted (GRC_PASSED_RUN, below), both paths run every runner
# gate except the linter regression test suite (gate 36) gate by gate, and the
# FULL
# guard then runs gate 36 WHOLE, with the private store present, as six
# parallel local shards (replacing an earlier store-dependent list); the fast
# path leaves gate 36 to the local-quality run (a pages-only push runs the
# classes of it that a page can change). The quality workflow runs
# the CI subset of gates, informational collection detection, the web
# generator health check and the delta gates
# on each pull request, in 1 job ("Lint markdown corpus"); a further check
# runs the full suite, gate 36 whole included, and posts the
# local-quality commit status that merge requires. The full guard runs,
# stopping on the first failure:
#
#   1. Every .claude/skills/corpus-management/tools/run_all_audits.sh gate except gate 36, in runner order, by
#      the names and commands validated by the shared roster checker,
#      which both paths use before running any gate.
#      On this full path each gate runs with the runner's advisory echo, as
#      run_gate does: a per-gate GRC_RUNNER_ECHO_TOKEN, a passing gate's
#      DUE-SOON lines always shown, and its WARN and NOTE lines shown when
#      the gate opted in by printing the runner-echo marker with that token
#      (gates 6, 72, 106 and 113). The guard exits 2 if the roster check fails.
#   1b. Gate 36 whole, as REGRESSION_SHARD_COUNT (6) parallel local shards:
#      .claude/skills/corpus-management/tools/run-linter-regression.py
#      --shard i/6, each in its OWN temporary detached checkout of the exact
#      commit being pushed (git worktree add --detach into a mktemp
#      directory), so no shard's fixtures under the root tests/tmp are seen by
#      another shard's whole-repository scan (one shared working tree fails
#      VanishingScratchTests). Beside each checkout
#      sit symbolic links to whichever of this clone's own siblings exist (the
#      private store <repo-parent>/private, grc_library_private,
#      grc_library_ref and grc_library_scratch), and a relative GRC_STORE is
#      made absolute, so the store is reachable as it is for the serial run.
#      Each shard runs in its own process group with stdin from /dev/null;
#      its output goes to its own log file, its step outputs to its own
#      GITHUB_OUTPUT file, and its exit status is read directly from wait.
#      Each shard's skipped-test lines (a count, then each test's name and
#      reason) are printed from its log, with the total over the shards,
#      before the logs are removed.
#      When every shard exits 0, each shard's GITHUB_OUTPUT file must be
#      present and non-empty, or the step fails (exit 2) without running
#      the reconcile. .claude/skills/corpus-management/tools/reconcile-regression-shards.py --shard-outputs
#      then reconciles the six (every shard succeeded, all six discovered
#      one unit set, every module earned a credited start); after a shard
#      failure it still runs, for its report only. A shard failure, a
#      shard without step outputs, or a reconcile failure fails the push,
#      keeping every checkout and log and printing their paths. INT, TERM
#      or HUP during this step stops every shard's process group (TERM,
#      then KILL after 10 seconds), waits for the shards, keeps and names
#      every checkout and log, and exits 130, 143 or 129. A kept shard
#      directory (a failure or an interrupt) is reported as left behind,
#      with what it holds and any process still using it, and no removal
#      command, since this run has not ended yet; the next push's leftover
#      report (below) checks it again. The shard directory holds a
#      guard-owner record (this guard's pid, clone, start time, pid
#      namespace, boot id and machine id), and the same run record sits
#      beside the git record of each checkout, so a later push can tell a
#      live run's checkouts from leftovers. A passing run
#      removes each checkout with git worktree remove --force, then the
#      shard directory (only a real directory named grc-gate36-shards.*;
#      the sibling links are removed as links, never followed). This
#      cleanup acts on this run's own checkouts only. A failed removal is
#      reported with its path, and no repository-wide git command that
#      changes anything runs (no git worktree prune, which would also
#      clear the stale registrations of another live run or another
#      checkout of this repository); the one repository-wide git command
#      is the read-only git worktree list --porcelain. The guard says what
#      is left of that checkout and whether its registration is still
#      listed (or that its registration state could not be read, when
#      that listing fails); while its directory is left, it names the
#      shard directory (bash-quoted with printf %q) to remove once nothing
#      uses it; and unless the listing shows the registration gone, it
#      prints the command for that checkout alone (git worktree remove
#      --force -- <checkout>, bash-quoted with printf %q), to run in this
#      clone once its directory is gone. It never claims a removal that
#      failed.
#   1c. Only when GRC_EXTRA_SUITE_ROOT is set (it names an extra suite from
#      outside this repository; the docstring of
#      .claude/skills/corpus-management/tools/run-linter-regression.py, "Extra suite root"): the
#      six shards of step 1b run without it, since --shard covers this
#      skill's suite only and refuses it, and once they and their
#      reconcile pass the extra suite runs as its own step,
#      run-linter-regression.py --extra-suite, from the first shard's
#      checkout of the commit being pushed (so its GRC_PUBLIC_CHECKOUT
#      names that checkout), with the store as the shards have it,
#      GRC_GUARD_CLONE_ROOT set to this clone (so the runner, whose own
#      repository is then the checkout, also refuses a value inside this
#      clone), stdin from /dev/null, its own process group, tracked in
#      its own extra_pid, not in the shards' shard_pids (INT, TERM and HUP
#      stop that group alone, as they stop the shards' groups during step
#      1b; one that arrives while the extra suite is being started is held
#      until extra_pid is set, then acted on, and one that arrives after
#      it has ended is still reported as arriving during step 1c), and its
#      output in extra-suite.log in the
#      shard directory; its skipped-test lines are printed from that log
#      before it is removed. Its failure (a bad or empty value included, which
#      the runner refuses, exit 2) fails the push with its own exit
#      status, keeping every checkout and log. It has a time limit
#      (REGRESSION_EXTRA_SUITE_TIMEOUT, 3600 seconds): an extra suite
#      still running then is stopped as a signal stops it (TERM to its
#      process group, then KILL after 10 seconds, then a wait), and the
#      push fails with exit 124, naming the timeout and keeping every
#      checkout and log. Unset, this step does not
#      run and step 1b is unchanged. The fast path runs neither step.
#   1d. Only after an accepted pass (GRC_PASSED_RUN, below): the classes of
#      .claude/skills/corpus-management/tests/test_web_draft.py that need the
#      reference library (REFERENCE_TEST_CLASSES), which the earlier full run may
#      not have had. The library is GRC_REF_PATH or, when that is unset or empty,
#      ../grc_library_ref beside this checkout. A failure fails the push with
#      its own status; no library, or a skipped test, refuses the push (exit
#      4). A pages-only push runs this step too, in place of its listed classes;
#      a site-only push runs that whole file as its own step instead.
#   2. .claude/skills/corpus-management/tools/run-pr-time-checks.sh  - the per-PR D-numbered delta gates (D6 retired) plus
#                                     the history-aware trio (gates 45/40/31) against
#                                     the merge base.
#   3. .web/build.py --check         - web-generator health (parse + render, no write).
#
# It then prints one ADVISORY that never blocks: build-reference-manifest.py --check
# (reference-manifest drift against the reference folder).
#
# Maintainer-sibling checks (exit 4, on both paths, before the gates): on a
# push from the maintainer's own clone (identity below), the guard refuses when
# grc_library_private is absent or empty (1.19.8); when GRC_STORE is unset or
# empty and the sibling store <repo-parent>/private is not a directory, is a
# directory this account cannot enter or list, holds no valid marker file
# (.grc-ops-store.json) or resolves inside this repository; when GRC_STORE is
# none, which says there is no store; and
# when GRC_STORE is set but does not name an existing directory outside this
# repository (a missing path, a path that is not a directory, a directory this
# account cannot enter, or a directory whose real path is the repository root
# or inside it; a relative value is read against the repository root, as
# lint_common reads it) (the store rule: with GRC_STORE set to a path,
# lint_common takes GRC_STORE alone as the store and never consults
# <repo-parent>/private; with GRC_STORE unset or empty, the store is
# <repo-parent>/private only when that folder holds its marker; in every
# refused case the gates would not read the live operational store. With
# GRC_STORE unset or empty, every reader of lint_common.resolve_working looks
# up a file in grc_library_private/.working/, a transitional tree that may be
# stale, then in the repository's own .working/, when <repo-parent>/private
# is absent, not a directory, without a marker or inside the repository, and
# refuses a folder this account cannot enter or list or whose marker cannot
# be used. With GRC_STORE naming a path, a default reader (strict=False)
# falls through the same way when that path is absent, not a directory,
# inside the repository, or a directory this account cannot
# enter (which it still takes as the store, finding no file in it; on Python
# 3.11, whose pathlib exists() raises PermissionError on EACCES, that file
# lookup raises instead of falling through), and a directory lookup
# (resolve_working_dir) returns such an unenterable store itself; a strict
# reader (strict=True) refuses a GRC_STORE path that is present but not a
# directory, a directory it cannot search, or a path behind a
# missing intermediate component, and falls through like a default reader
# only for an absent store or a directory inside the repository that it can
# search; the remedy is to set GRC_STORE to the operational store's path or,
# with GRC_STORE unset, to provide the sibling store, with its marker, as a
# directory this account can enter and
# list); and when the reference folder is not a directory
# (the reference rule: the reference-manifest advisory above and the gate
# 36 shards read it, and without it a push passed with only the advisory's
# could-not-run line). No other store location is derived: the only documented
# default is <repo-parent>/private itself (the fleet-standard
# /opt/<project>/private is that same path when the clone sits at
# /opt/<project>/<clone>). Identity: the clone is the maintainer's when its
# origin URL (git remote get-url origin) ends in jposluns/grc_library or
# jposluns/grc_library_new, with or without .git, after a "/" or ":" (the
# https, scp-like host:owner/repo and ssh://host/owner/repo forms and local
# paths), matched as text and case-sensitively; jposluns/grc_library_new is
# accepted so that these checks work in grc_library_new clones before the flip.
# An adopter clone (any other origin, a fork owner ending in jposluns included)
# and CI are exempt. Residuals: identity keys on the origin URL here and on the
# push destination in .claude/skills/corpus-management/tools/pre-push-hook.py,
# which runs this guard for a push only when the destination's path,
# percent-decoded, case-folded, normalized by posixpath.normpath and with its
# trailing slashes and a final .git dropped, equals jposluns/grc_library or
# ends in /jposluns/grc_library (a "/" before the owner), so a push to the
# maintainer repository from a clone whose origin names another URL (another
# letter case, a trailing slash, a percent-encoded name or a query string among
# them) takes none of these checks, and a push through the installed hook to a
# jposluns/grc_library_new destination does not run this guard at all until
# pre-push-hook.py accepts the same set (a direct run of this guard takes the
# checks); a present store without a file resolve_working looks up still falls
# through to grc_library_private/.working/; a marker only has to hold a
# non-empty schema and store_id, so another project's marked store at
# <repo-parent>/private passes the store rule;
# an origin that is a relative path naming the owner first, such as
# jposluns/grc_library_new (no "/" or ":" before the owner), matches no
# identity entry above, so that clone takes none of these checks;
# an empty or partial grc_library_ref passes; and no test builds a
# repository whose real path is /, so the store rule's in-repository test for
# that root (the repository path's trailing "/" is stripped before matching,
# so every store is inside it) is not exercised by any test.
#
# Leftover report (strictly read-only; on both paths, before the gates): an
# interrupt, a KILL or a crash can leave shard checkouts, their shard
# directory and a process behind. Each push first reports what earlier runs
# of this guard in this clone left: the git worktrees registered with this
# clone whose path is <dir>/grc-gate36-shards.*/shard-<n>/<clone name>, and
# the directories named grc-gate36-shards.* under ${TMPDIR:-/tmp} that are
# owned by this user and are, or may be, this clone's (their guard-owner
# record names this clone, a checkout in them points into this clone's git
# directory, or something in them cannot be read), with every process whose
# working directory, root directory, open files or mapped files are inside
# one (read from /proc: every thread of a process is read for its own
# working directory, root directory and open files, since a thread can have
# its own, and a process whose thread-group leader has exited while other
# threads run is read thread by thread; the mappings of every thread are
# read when the leader is exiting or shows no mapping while other threads
# run). The report runs no git and starts
# and signals no process: it reads this clone's worktree registrations
# directly from <git common dir>/worktrees/*/ (gitdir, locked, HEAD and
# the run record), the common directory passed by the shell (git
# rev-parse --git-common-dir, which runs before the report and outside its
# bound). The final component of each path it reads in a leftover or a
# git record is never followed, and its type is read before it is opened,
# so a FIFO or other entry that is not a regular file is not opened unless
# it is swapped in (by one who can write its directory) between that check
# and the open, which are two lookups by name; the type of the open
# descriptor is then checked again, so it is closed unread; directories
# above it are resolved as usual. A git record that is a
# symbolic link is reported as unreadable. It stops, signals and deletes
# nothing of a leftover and
# changes no git state. A clean start prints nothing. Otherwise one block
# on stderr names each leftover by its path (a path holding anything but
# A-Z, a-z, 0-9 and _ . / + @ % = : , - is printed as a bash $'...' string
# whose every other byte, ! included, is escaped, so it is ASCII and safe
# to paste) and
# marks it REMOVABLE or INSPECT. Its advice is never stronger than what it
# proved. A leftover whose directory exists is REMOVABLE, with the commands
# that remove it (git worktree remove --force -- <checkout> for each
# registered checkout, whose HEAD is shown with the warning that --force
# discards its uncommitted changes and untracked files and that a commit
# no branch or tag holds is lost, then rm -rf -- <directory>), only when the scan
# finished and proved all of this: the directory is a real directory owned
# by this user; its guard-owner record is readable and names this clone;
# the run it names has ended (below); every checkout in it is registered
# with this clone, unlocked, and its .git points into this clone's git
# directory (a relative gitdir is read against the checkout); it holds
# nothing else but the guard's own logs, records and sibling links; this
# push does not run inside it; and every process /proc shows (kernel
# threads aside) was read (the working directory, root directory and open
# files of each of its threads, and its mapped files), with none using it.
# A thread still running that cannot be read makes its process
# unreadable; one that has exited, or whose entries are gone while the
# kernel marks it exiting (PF_EXITING), holds nothing. A process
# that cannot be read, whoever owns it and whatever the directory's mode,
# leaves use
# unknown, so for a non-root user on almost any host (any running a root
# daemon) an existing leftover is INSPECT. A registered checkout whose
# shard directory is gone leaves only its git record: it is REMOVABLE,
# with its HEAD shown and then git worktree remove -- <checkout>, which
# removes only that record, when the run record beside that git record
# names this clone and a run that has ended, the scan finished, the
# checkout is unlocked and no process is seen using the old path. A run
# has ended when, under the boot id it recorded, no process has its pid in
# its pid namespace or that pid started at another time; or when its boot
# id differs while its machine id (/etc/machine-id) is this machine's (an
# earlier boot). A differing boot id with another or unknown machine id,
# or an unknown boot id, proves nothing (another kernel may still run it).
# A copied machine id, or a VM restored from a memory snapshot (which
# keeps both the boot id and the machine id), defeats this check.
# Anything else is INSPECT, with the facts that are known, why it is not
# proven, and no removal command: unreadable or malformed metadata, git
# records included (reported as UNREADABLE, never dropped), an incomplete
# scan, mixed ownership, a live run or one whose state is unknown (another
# pid namespace or kernel, no /proc, no start time recorded), a process
# using it (this guard, the processes that started this push, a pre-push
# guard the report identified and a process with one among its parents are
# labelled), a
# registered checkout git would list as prunable while its directory
# exists, or a HEAD it cannot read (in a clone that keeps its refs in
# reftable, every git record holds the placeholder HEAD refs/heads/.invalid,
# reported as "reftable HEAD not read", so every leftover of such a clone
# stays INSPECT). A pre-push guard is known by identity, never by its
# command line: a process is one when its pid and start time are those of
# this guard or of a live run (a run record the scan read, of any clone,
# whose run is running: same boot id and pid namespace, matching start
# time), and was started by one when a parent is, the start time of each
# parent read, in a walk kept consistent (the process read again with
# another start time, a parent that started later than its child, or a
# child whose parent pid or start time changed once its parent was read,
# ends it as uncertain); a process whose start time or parents cannot be
# read consistently is said to be uncertain, not labelled. A run writes a
# run record only from its gate 36 step on (step 1b or a pages-only
# push's test classes, once its shard directory exists), and a passing run
# removes it with that directory (before steps 2 and 3); a site-only run, a pages-only
# run with an accepted pass, a roster validation failure and a full
# run before step 1b write none, so only the guards the report identified
# are labelled. A git record an older guard left with no run record also gets a
# manual inspection procedure, marked as not proved. A leftover a process
# uses also gets a manual stop procedure, marked as not proved and never a
# stop command: recheck the pid's start time and command line just before
# any signal, never for this guard, the processes that started this push,
# a pre-push guard, a process one started or a live guard run, then push
# again and remove the leftover only if that report marks it REMOVABLE.
# The scan has 3 seconds. An alarm ends the whole report at 5 seconds
# (counted from when its code starts), and the report stops waiting for
# the scan 1.5 seconds before that, so that it has that long to print
# what it found. When the scan bound is reached it says the report is
# INCOMPLETE, and nothing it lists has a removal command. A failed report
# is reported, and the push continues either way.
# .claude/skills/corpus-management/tools/README.md gives the rules in full.
#
# Coverage: a green full guard that accepted no pass of an earlier full run
# (GRC_PASSED_RUN, below) has run every runner gate, gate 36 included
# (whole, sharded, with the private store present), so its tests that skip
# or degrade where the store is absent have run here. A green fast path
# covers less (see its residual below).
#
# Site-only fast path (accelerated pushes when the change is web site content,
# not corpus or tooling).
#
#   Changed set: every record of the committed diff from the merge base of
#   BASE_REF (origin/main by default, the base .claude/skills/corpus-management/tools/run-pr-time-checks.sh uses)
#   to HEAD, read after the fetch below as
#     git --no-replace-objects diff --raw -z --no-abbrev --no-renames
#         --no-relative --ignore-submodules=none <merge base> HEAD --
#   Records and paths are NUL-delimited and every path is matched literally.
#   The fast path needs every record to be an added or modified regular file:
#   status A from mode 000000 to 100644 or 100755, or status M with both modes
#   100644 or both 100755. A deletion, a rename (a deletion plus an addition
#   under --no-renames), a type change, a mode change, a gitlink (160000) or a
#   symlink (120000) means the full guard, and so does a path holding a
#   character other than A-Z, a-z, 0-9 and . _ / + @ - (every path git would
#   quote is among them) or an empty, . or .. component.
#
#   The guard FAILS CLOSED to the full guard when HEAD_REF names anything other
#   than HEAD; when PRE_PUSH_GUARD_ALLOW_DIRTY is set (the working tree the
#   gates read may then hold changes the diff does not show); when git config
#   sets diff.ignoreSubmodules, diff.relative or any submodule.<name>.ignore
#   (each could hide a change from a diff; the diff options above override them
#   as well) or cannot be read; when git cannot read the merge base or finds
#   more than one; when the diff fails, is empty, or holds a record it cannot
#   parse. An invalid or unreadable roster, serial dispatcher or section 6
#   inventory stops either path before any audit gate.
#
#   Site-only paths: anything under .web/ (the templates and the vendored
#   .web/baseline/ files) except a .py file, anything under .web/site-card/ except
#   a .py file, .claude/skills/corpus-management/tests/test_web_draft.py, and the per-PR close-out surfaces
#   .working/CHANGELOG.md, README.md and NOTICE.md at the repository root. README.md and
#   NOTICE.md belong: a site PR also bumps the README library version, and a
#   site-template baseline or font-licence change also updates NOTICE.md; without
#   these two files in the set, such a PR would leave the site-only paths and take
#   the full guard. Both files are corpus-adjacent, so
#   every gate that scans them still runs. A .py file under .web/ (the generator
#   .web/build.py among them) or .web/site-card/ is tooling; the linter regression
#   suite tests .web/build.py and the .web/site-card/ scripts, and the fast path
#   does not run that suite, so a change to any such file takes the full guard.
#   Any other path (.claude/skills/corpus-management/tools/, any other test,
#   .claude/, .claude/skills/corpus-management/src/, .github/) means the full
#   guard, unless the push is pages-only (below).
#
#   The fast path runs, stopping on the first failure:
#     1. .claude/skills/corpus-management/tools/run-pr-time-checks.sh (unchanged; every delta gate, D3 included).
#     2. Every .claude/skills/corpus-management/tools/run_all_audits.sh gate except the linter regression suite
#        (gate 36), in runner order, by the names and commands from the validated
#        audit roster. As in the runner, a passing gate prints only OK and
#        a failing gate's output is printed in full; unlike the runner (and
#        unlike this guard's own FULL path, which echoes them), no advisory
#        line is echoed from a passing gate (neither the DUE-SOON lines the
#        runner shows for every gate nor the WARN and NOTE lines it shows for
#        the gates that opt in), and the step stops at the first failing
#        gate. The step ends with its elapsed time.
#     3. The palette gate .web/site-card/check_palette.py, with the arguments
#        .web/build.py passes it but without .web/build.py's pin check (step 4
#        runs .web/build.py, which makes that check).
#     4. .web/build.py --check and python3 -B .claude/skills/corpus-management/tests/test_web_draft.py.
#   It prints one FAST PATH line naming the changed paths, one line for each
#   other step it leaves out, then the reference manifest advisory, then a PASS
#   line with the elapsed time.
#
#   The skip lives here alone: the guard lists the runner's gates itself and,
#   unless a pass is accepted (below), runs each gate except 36, one at a time,
#   on BOTH paths, then, on the full path only, gate 36 as local shards, so
#   .claude/skills/corpus-management/tools/run_all_audits.sh
#   takes no skip option or variable and still runs gate 36 whole when invoked
#   directly (as the nightly sweep does). .github/workflows/quality.yml runs only
#   the CI subset that section 4 of the audit programme specification names (gate
#   36 is not in it); the gate-parity gate keeps that subset, run_all_audits.sh and
#   the pre-commit file in lock-step with section 6.
#
#   Skipped locally on the FAST PATH only, disclosed as left to the local-quality
#   run: gate 36 (every .claude/skills/corpus-management/tests/test_*.py module
#   and the completeness checks .claude/skills/corpus-management/tools/run-linter-regression.py makes; the
#   fast path still runs .claude/skills/corpus-management/tests/test_web_draft.py
#   directly as its own step). The guard prints its own summary.
#   That run holds gate 36 whole for the pull request head, and merge
#   requires the local-quality commit status it posts.
#
#   Pages-only: a push that is not site-only takes the fast path too when every
#   changed path is a .md file (mode 100644) in one of the 13 page folders, a
#   file generated from the pages (page_only_path names them), or README.md with
#   only the numbers of its version and date lines changed and every line in its
#   place. In a page folder, a CLAUDE.md, CLAUDE.local.md, AGENTS.md or GEMINI.md
#   and any path with a part that begins with a dot is no page. It
#   runs steps 1 and 2, .web/build.py --check, and the gate 36 test classes that
#   .claude/skills/corpus-management/data/page-test-classes.txt lists, as at most
#   REGRESSION_SHARD_COUNT parallel groups, each in its own checkout as in step
#   1b (same logs, signals and cleanup; no reconcile). A group passes only with
#   status 0, unittest's Ran line, a last line OK, and in each class at least one
#   test that ran and was not skipped (a skip inside a subTest counts for its
#   test). After an accepted pass (below) the listed
#   classes do not run, since the pass covers the whole of gate 36; step 1d runs
#   in their place. A missing or malformed list means the full guard.
#
#   Residual (what is lost on the fast path): local detection, before the push,
#   of a gate 36 failure a site-only change causes, or a pages-only change in a
#   class the list lacks; that failure first shows in
#   the local-quality run, and a failed or missing local-quality status still
#   blocks the merge. A gate 36 test that needs the private store skips or
#   degrades where it is absent, so it runs before merge only where the store
#   is present, such as a full-path push from a clone that has it. On the fast
#   path a passing gate's DUE-SOON, WARN and NOTE lines are not shown before
#   the push (the full path shows them, as the runner does).
#
# Accepted pass of an earlier full run (GRC_PASSED_RUN=<run id>): what has passed
# there and has not changed is not checked again here. The guard asks the
# program that this clone's own git config names, by its full path
# (git config --local grc.passedRunProgram <path>; there is no default),
# itself ("result RUN" and "verdict RUN", within
# PASSED_RUN_TIMEOUT seconds together) and reads only the part "== summary.txt"
# and the lines of the verdict, never the log after "== suite.log",
# which the tested code writes. select_passed_run (PASSED_RUN_PY) accepts only
# when all of this holds, each field being there exactly once:
#   - "result" ends with status 0, and "verdict" with 0 and outcome=pass in its
#     RUNQ-VERDICT line, or with 11 when that line ends with exactly
#     "outcome=noresult reason=legacy-run"
#     (the queue does not judge such a run itself; the lines below must hold);
#   - the run id has the form <date>T<time>-<12 hex>-<4 hex>, its 12 hex begin
#     the tested sha, and the verdict names the same run, sha and origin_main;
#   - "result" has one of two forms. In the old one, "== suite.log" follows the
#     summary line at once. In the new one, the summary line also ends with
#     run_user= and run_euid=, and the line "RUN started=yes" stands between it
#     and "== suite.log". A mix of the two, or another line there, is refused;
#   - "verdict" has the form that goes with it. With the old result it is the
#     lines LAST-LINE, DETAIL and RUNQ-VERDICT and no other. With the new one,
#     the line "RUN started=yes" stands once between LAST-LINE and DETAIL, and
#     the status is 11, the only one seen with that line. One new and one old
#     answer, or another line, is refused;
#   - summary: profile grc, exit 0, the full command of the parallel runner with
#     nothing added, and "All N audit gates passed." with N the number of gates
#     in this checkout's own roster;
#   - DETAIL: state=done log=complete failed=- missing=- infra=no class=merge;
#   - the tree of the tested sha is the tree of HEAD (the commit may differ);
#   - origin_main is refs/remotes/origin/main, is what the remote itself answers
#     for refs/heads/main now, and is the only merge base with HEAD (replaced
#     objects and grafts not read);
#   - origin pushes to the address it fetches from, and to no other;
#   - end= is not in the future and at most PASSED_RUN_MAX_AGE seconds old.
# Anything else, an unset variable, no program named, PRE_PUSH_GUARD_ALLOW_DIRTY
# and a HEAD_REF other than HEAD included, prints one line with the reason, and every gate
# runs as without the variable; the check itself never fails or passes a push.
# After an accepted pass the audit gates, gate 36 among them (and with it the
# listed test classes of a pages-only push), do not run, on either path, except
# those PASSED_RUN_RERUN_GATES names: their result depends on more than the tree. They read the day (6, 10, 27, 28, 31, 72), commits,
# commit messages or refs (6, 13, 31, 40, 45, 99), the operational store or
# another sibling, which the earlier full run may not have had (45, 59, 78, 81, 90, 107),
# or the origin URL (113), or run self-tests that read the clock and git (111).
# Every other step still runs: the checks before the gates, the leftover
# report, the fetch, step 1c when GRC_EXTRA_SUITE_ROOT is set (full path only,
# from one checkout), step 1d (full path and pages-only), steps 2 and 3, the
# fast path's other steps and the advisory.
# The guard names the gates that did not run and the run that is the proof.
# Residual: a gate 36 test outside test_web_draft.py that skips on the test
# machine for want of a sibling (its log names them) runs neither there nor
# here. The installed hook
# (.claude/skills/corpus-management/tools/pre-push-hook.py) passes GRC_PASSED_RUN
# to this guard but not GRC_PASSED_RUN_PROGRAM, so only a direct run of this guard
# can ask another program than the one git config names.
#
# Scope boundary: this guard gates PUSHES (the full guard's two post-commit /
# pre-push runners plus `.web/build.py --check` when .web/build.py is present,
# or the fast path's steps, where the build check always runs). The commit-time
# hygiene gate, `preflight-changelog.py`, gates COMMITS, because it judges
# newly-added lines that are already committed by push time. In a clone
# where .claude/skills/corpus-management/tools/install-git-hooks.sh has installed the pre-commit hook,
# .claude/skills/corpus-management/tools/check-changelog-preflight-commit.py runs it with --staged, judging
# the staged (index) lines, on each `git commit` that stages .working/CHANGELOG.md;
# in a clone without the installer, the `&&` chain
# (`python3 .claude/skills/corpus-management/tools/preflight-changelog.py && git commit`) remains the
# commit-time gate. The two helpers are complementary, not redundant.
#
# Usage:
#   git push -u origin <branch>
#   BASE_REF=origin/develop .claude/skills/corpus-management/tools/pre-push-guard.sh   # non-default base
#
# Exit codes: 1 for an installed-hook check failure, 2 when that check cannot look up the private store (a by-name store, or its marker, that is there but cannot be used); 0 only if the gate steps, the local gate 36 shards and their reconcile (after an accepted pass, the gates that still run and step 1d instead), the extra suite when GRC_EXTRA_SUITE_ROOT is set, run-pr-time-checks.sh and the web check (when .web/build.py is present) pass, or on the fast path only if every fast-path check passes; 3 if the guard REFUSES to run
# because stdout is piped (the pipe self-defence below, before any runner
# starts); 2 for a roster validation failure; 4 on a maintainer push (origin naming jposluns/grc_library or
# jposluns/grc_library_new; header, "Maintainer-sibling checks") when
# grc_library_private is absent or
# empty, when GRC_STORE is unset or empty and <repo-parent>/private is not a
# directory, is a directory this account cannot enter or list, or holds no
# usable marker, when GRC_STORE is none, when GRC_STORE is set
# but does not name an existing directory outside this repository that this
# account can enter, or when grc_library_ref
# is not a directory, and at step 1d on any push when there is no reference
# library or a test was skipped; 5 if
# the tracked working tree is dirty or
# its state cannot be read (the attestation-soundness check below). At the
# local gate 36 shards (step 1b): the first failing shard's own exit status, in
# shard order, when any shard fails; otherwise 2 when the shard run cannot be
# set up or a shard exited 0 without writing its step outputs; otherwise the
# reconcile's own status when it fails (1 for a failure, 2 for a refusal);
# otherwise, when GRC_EXTRA_SUITE_ROOT is set, the extra suite's own status
# when it fails (step 1c), or 124 when step 1c's time limit
# (REGRESSION_EXTRA_SUITE_TIMEOUT) stops the extra suite; 130, 143 or 129
# when SIGINT, SIGTERM or SIGHUP interrupts either step. A group of page test
# classes that exits 0 without the result the header asks for counts as a shard
# that failed with 2. Otherwise the
# first failing blocking check's non-zero rc (that check's own diagnostics are
# printed above).

set -u

# Pipe self-defence: refuse to run with stdout PIPED into another command, the
# shape that masks this guard's exit code (`guard | tail && push` pushes past a
# failing guard). Detection is `[ -p /dev/stdout ]`, not the spec's literal
# `[ -t 1 ]`: a tty-check fails every run whose stdout is a regular FILE, and
# every guard run the installed pre-push hook starts is one
# (.claude/skills/corpus-management/tools/pre-push-hook.py runs this guard with
# its stdout on a regular file that it copies to the hook's stdout as the run
# proceeds, and tail-safe.sh below captures to one). A tty-check would fail
# those sanctioned runs, while a pipe-check fails the masking shape (and every
# other stdout pipe, including the command substitution noted below) and
# passes both sanctioned patterns (plain run, and file-redirect capture
# `guard > log; CODE=$?`, the shape tail-safe.sh uses and pre-push-hook.py
# follows in Python). CI is unaffected (it invokes the runners directly, and
# its stdout is not this guard's concern). Documented override for a
# deliberate, judged pipe:
#   PRE_PUSH_GUARD_ALLOW_PIPE=1 .claude/skills/corpus-management/tools/pre-push-guard.sh | ...
# The sanctioned display-truncation path is .claude/skills/corpus-management/tools/tail-safe.sh, which
# captures to a regular file (so it passes this check) and preserves the
# real exit code. Note: command substitution (out=$(guard)) is also
# refused (its stdout is a pipe) even though it preserves the exit code;
# use a file-redirect capture instead, or the override deliberately.
if [ -p /dev/stdout ] && [ -z "${PRE_PUSH_GUARD_ALLOW_PIPE:-}" ]; then
  echo "pre-push-guard: REFUSING to run with stdout piped (RM-10: a pipe masks this guard's exit code). Run it standalone, use a file-redirect capture, or use .claude/skills/corpus-management/tools/tail-safe.sh -- .claude/skills/corpus-management/tools/pre-push-guard.sh. Deliberate override: PRE_PUSH_GUARD_ALLOW_PIPE=1." >&2
  exit 3
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../../../.." && pwd)"
REPO_NAME="$(basename "${REPO_ROOT}")"
cd "${REPO_ROOT}"

# grc_library_private defence-in-depth (layered assurance): on the maintainer's OWN clone (origin
# is jposluns/grc_library, or jposluns/grc_library_new before the flip), grc_library_private is
# a REQUIRED operational dependency. Fail LOUD at push time if it is absent, so a push authored
# without it (the Bash-write path the PreToolUse Edit/Write hook does not gate) is caught here
# too. This is identity-conditional: an adopter clone (any other origin) and CI are exempt
# (they legitimately have no grc_library_private). Exit 4 is the grc_library_private refuse
# code, shared by the store and reference checks after it (3 the pipe-refuse above, 5 the
# dirty-tree refuse below).
_origin="$(git remote get-url origin 2>/dev/null || true)"
# Boundary-anchored (a "/" or ":" before the owner) so a fork owner ending in "jposluns"
# is not misread as the maintainer. jposluns/grc_library_new is matched too, so these checks
# work in grc_library_new clones before the flip. Identity keys on origin here, and on the push
# destination in .claude/skills/corpus-management/tools/pre-push-hook.py (header,
# "Maintainer-sibling checks").
case "${_origin}" in
  */jposluns/grc_library|*:jposluns/grc_library|*/jposluns/grc_library.git|*:jposluns/grc_library.git|*/jposluns/grc_library_new|*:jposluns/grc_library_new|*/jposluns/grc_library_new.git|*:jposluns/grc_library_new.git)
    if [ ! -d "${REPO_ROOT}/../grc_library_private" ] || [ -z "$(ls -A "${REPO_ROOT}/../grc_library_private" 2>/dev/null)" ]; then
      echo "pre-push-guard: REFUSING to push (1.19.8 (closing PR #1030) _private-required): origin is the maintainer repo but grc_library_private is absent or empty. It holds the operational state the CLAUDE.md delegation directive points to; clone it (git clone <the companion folder's remote URL> ../grc_library_private) or grant access (--add-dir ../grc_library_private), then retry. An adopter clone is exempt." >&2
      exit 4
    fi
    # Store rule (header, "Maintainer-sibling checks"): with GRC_STORE unset or empty
    # the store is <repo-parent>/private when that folder holds its marker. When it is absent
    # or not a directory (a regular file, a dangling link), every reader of
    # lint_common.resolve_working looks up a file in grc_library_private/.working/, a
    # transitional tree that may be stale, then in the repository's own .working/, in place
    # of the live operational store. A folder with no marker is no store either, and every
    # reader refuses a folder this account cannot enter or list, or one whose marker cannot
    # be used. Refuse in every case rather than let the transitional tree stand in or a gate
    # fail. No other location is derived.
    if [ -z "${GRC_STORE:-}" ] && [ ! -d "${REPO_ROOT}/../private" ]; then
      echo "pre-push-guard: REFUSING to push (store-required): origin is the maintainer repo, GRC_STORE is unset (or empty) and the sibling store ${REPO_ROOT}/../private is absent or is not a directory (a regular file or a dangling link there counts as an absent store), so the gates would look up each file in grc_library_private/.working/ (a transitional tree that may be stale), then in this clone's .working/, in place of the live operational store. Set GRC_STORE to the operational store's path, or provide the sibling store at ../private, holding its .grc-ops-store.json marker, as a directory this account can enter, then retry. An adopter clone is exempt." >&2
      exit 4
    fi
    # A sibling store this account cannot enter: the same cd -P test as the GRC_STORE-set
    # branch below. Every reader refuses it; the test stands here to name the permission.
    if [ -z "${GRC_STORE:-}" ]; then
      if ! _sibling_real="$(cd -P -- "${REPO_ROOT}/../private" 2>/dev/null && pwd -P)" || [ -z "${_sibling_real}" ]; then
        echo "pre-push-guard: REFUSING to push (store-required): origin is the maintainer repo, GRC_STORE is unset (or empty) and the sibling store ${REPO_ROOT}/../private is a directory this account cannot enter. Every gate that reads the store refuses it as present but not searchable, rather than read grc_library_private/.working/ (a transitional tree that may be stale) in its place. Give this account search (execute) permission, and read permission, on the sibling store, or set GRC_STORE to the operational store's path, then retry. An adopter clone is exempt." >&2
        exit 4
      fi
      # The marker rule, asked of lint_common itself so that it has one implementation: a
      # folder with no marker, one that resolves inside the repository, one this account
      # cannot list and one whose marker cannot be used are each not the store.
      if ! _store_why="$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1])
from lint_common import REPO_ROOT, STORE_MARKER, InaccessiblePath, _store_dir
try:
    store = _store_dir(REPO_ROOT, strict=True)
except InaccessiblePath as exc:
    sys.exit(str(exc))
if store is None:
    sys.exit(f"it holds no {STORE_MARKER} marker, or its real path is inside this repository")' "${SCRIPT_DIR}" 2>&1)"; then
        echo "pre-push-guard: REFUSING to push (store-required): origin is the maintainer repo, GRC_STORE is unset (or empty) and the sibling store ${REPO_ROOT}/../private is not a usable operational store: ${_store_why}. The gates would read grc_library_private/.working/ (a transitional tree that may be stale) in its place, or refuse to run. Set GRC_STORE to the operational store's path, or give the sibling store its marker and this account read and search permission on it, then retry. An adopter clone is exempt." >&2
        exit 4
      fi
    fi
    # GRC_STORE=none says there is no operational store. It is not a path, so it is tested
    # before one is built from it.
    if [ "${GRC_STORE:-}" = none ]; then
      echo "pre-push-guard: REFUSING to push (store-required): origin is the maintainer repo and GRC_STORE is set to none, which says there is no operational store, but a maintainer push needs the real store. Set GRC_STORE to the operational store's path, or unset it and provide the sibling store at ../private with its .grc-ops-store.json marker, then retry. An adopter clone is exempt." >&2
      exit 4
    fi
    # Store rule, GRC_STORE set to a path: lint_common takes GRC_STORE alone as the store (a
    # relative value read against the repository root), marker or not, and never consults
    # <repo-parent>/private while it is set. Unless GRC_STORE names an existing directory this
    # account can enter whose real path is outside the repository, the gates do not read the
    # live operational store: default readers look up a file in grc_library_private/.working/,
    # then the repository's own .working/, for a missing path, a non-directory or a directory
    # inside the repository; a directory this account cannot enter they still take as the
    # store, so a file lookup finds nothing there and falls through the same way (on Python
    # 3.11 it raises PermissionError instead) and a directory lookup returns it; strict readers
    # refuse a path that is present but not a directory, a directory they cannot search or a
    # path behind a missing intermediate component, and fall through like default readers
    # only for an absent store or a directory inside the repository that they can search.
    # Refuse it, naming GRC_STORE and the condition.
    if [ -n "${GRC_STORE:-}" ]; then
      case "${GRC_STORE}" in
        /*) _store_given="${GRC_STORE}" ;;
        *) _store_given="${REPO_ROOT}/${GRC_STORE}" ;;
      esac
      _store_why=""
      if [ ! -d "${_store_given}" ]; then
        _store_why="it does not name an existing directory"
      elif ! _store_real="$(cd -P -- "${_store_given}" 2>/dev/null && pwd -P)" || [ -z "${_store_real}" ]; then
        _store_why="it names a directory this account cannot enter, so its real path cannot be read"
      else
        _repo_real="$(pwd -P)"
        # The repository path without a trailing "/" (only / itself has one), stripped into a
        # variable of its own before the case, so a repository at / gives the pattern /*.
        _repo_prefix="${_repo_real%/}"
        case "${_store_real}/" in
          "${_repo_prefix}"/*) _store_why="its real path ${_store_real} is the repository root or inside this repository (${_repo_real})" ;;
        esac
      fi
      if [ -n "${_store_why}" ]; then
        echo "pre-push-guard: REFUSING to push (store-required): origin is the maintainer repo and GRC_STORE is set (to ${GRC_STORE}), but ${_store_why}, so the gates would not read the live operational store: while GRC_STORE is set, lint_common takes it alone as the store and never consults ../private; for a missing path, a non-directory or a directory inside this repository, the gates that read the store by default look up each file in grc_library_private/.working/ (a transitional tree that may be stale), then in this clone's .working/, in its place; a directory this account cannot enter they still take as the store, so a file lookup finds nothing there and falls through the same way (on Python 3.11 it fails with PermissionError instead) and a directory lookup returns it; the gates that read it strictly fall through like the default readers only for an absent store or a directory inside this repository that they can search, and refuse every other unusable path (one that is present but not a directory, a directory they cannot search, or a path behind an intermediate component that is missing, not a directory or not searchable). Set GRC_STORE to the operational store's path, an existing directory outside this repository, or unset it and provide the sibling store at ../private, then retry. An adopter clone is exempt." >&2
        exit 4
      fi
    fi
    # Reference rule: the reference-manifest advisory (end of this guard) and the gate
    # 36 shards read the reference folder; without it a maintainer push passed with
    # only the advisory's could-not-run line.
    if [ ! -d "${REPO_ROOT}/../grc_library_ref" ]; then
      echo "pre-push-guard: REFUSING to push (ref-required): origin is the maintainer repo but the reference folder ${REPO_ROOT}/../grc_library_ref is absent, so the reference-manifest advisory and the gate 36 shards would run without the reference corpus. Clone it beside this clone (../grc_library_ref), then retry. An adopter clone is exempt." >&2
      exit 4
    fi
    ;;
esac

# Working-tree-vs-committed-tree attestation soundness (a backstop for a change
# left out of git add). The runners below read the WORKING TREE, but `git push`
# ships the COMMITTED tree (HEAD). When a tracked file is modified or staged the
# two differ, so a green run here can still flip CI red (a
# regenerated-but-unstaged generated artefact, an
# unstaged stale-count fix, any unstaged edit to a gate-read file all present
# local-green / CI-red). Refuse on a dirty tracked tree so the working-tree
# attestation equals HEAD for tracked content and the "from HEAD" runs below
# are sound. Untracked new files (??) are out of scope here (a first-generation
# output never `git add`ed). FAIL CLOSED: if `git status` itself errors, the
# tree state cannot be attested, so refuse rather than treat an empty result as
# clean (ignorance must refuse, not permit; the guard-input soundness
# discipline). Exit 5 is the dirty-tree / unattestable-tree refuse code.
# Deliberate override, rare and announced on the console like the pipe override:
# PRE_PUSH_GUARD_ALLOW_DIRTY=1.
if [ -z "${PRE_PUSH_GUARD_ALLOW_DIRTY:-}" ]; then
  if ! _dirty="$(git status --porcelain --untracked-files=no)"; then
    echo "pre-push-guard: REFUSING to run: 'git status' failed, so the working-tree state cannot be attested against HEAD (the committed tree that ships). Fix the repository state, then retry. Deliberate override: PRE_PUSH_GUARD_ALLOW_DIRTY=1." >&2
    exit 5
  fi
  if [ -n "${_dirty}" ]; then
    echo "pre-push-guard: REFUSING to run: tracked files are modified or staged, so the working-tree gate run would not attest what HEAD (the committed tree that ships) contains. Commit or stash the changes, then retry. Deliberate override: PRE_PUSH_GUARD_ALLOW_DIRTY=1." >&2
    exit 5
  fi
else
  echo "pre-push-guard: NOTE: PRE_PUSH_GUARD_ALLOW_DIRTY is set; skipping the dirty-tracked-tree attestation check (deliberate override)." >&2
fi

# Validate the shared dispatcher even for a direct run. CI has no private store.
sh .claude/skills/corpus-management/tools/install-git-hooks.sh --check || exit $?

# The leftover report (header, "Leftover report"), in Python for its escaping,
# /proc reading and time bound. Mode "scan" reports what earlier runs left,
# on stderr; mode "left" reports one shard directory this run is keeping, on
# stdout; mode "identity" prints this guard's start time, pid namespace,
# boot id and machine id for its run records. The arguments are the mode,
# this clone's directory name, this guard's pid, this clone's git common
# directory as git rev-parse --git-common-dir names it to the shell (empty
# when that failed), and for "left" the shard directory. The report runs no
# git and starts and signals no process: it reads this clone's worktree
# registrations directly from <git common dir>/worktrees/*/ (gitdir,
# locked, HEAD and the run record), never following the final component of
# a path it reads and reading its type before opening it, and anything
# unreadable or malformed there is reported, never taken as clean. The scan
# runs in a worker thread with SCAN_BOUND seconds; the main thread stops
# waiting for it RENDER_MARGIN seconds before an alarm that ends the whole
# report at BOUND seconds and prints what the worker found so far in that
# margin, so a blocked call cannot hold the push. It stops, signals or
# removes nothing of a leftover, and it changes no git state.
LEFTOVER_PY='
import copy, errno, os, re, signal, stat, sys, threading, time
STARTED = time.monotonic()
# The alarm ends the whole report BOUND seconds after main arms it. The
# main thread stops waiting for the worker and for the lock RENDER_MARGIN
# seconds before that, at deadlines main derives from the alarm, so it has
# at least that long to render, write and flush what the worker found.
# SCAN_BOUND, the bound the worker checks itself, is derived from BOUND and
# RENDER_MARGIN and ends 0.5 seconds before those waits: the wait for the
# worker lasts 0.3 seconds past it and the wait for the lock 0.2 seconds
# more.
BOUND = 5
RENDER_MARGIN = 1.5
SCAN_BOUND = BOUND - RENDER_MARGIN - 0.5
PREFIX = "grc-gate36-shards."
OWNER = "guard-owner"
RUN_RECORD = "grc-guard-owner"
PF_KTHREAD = 0x00200000
PF_EXITING = 0x00000004
SHARD = re.compile("shard-[1-9][0-9]*")
OBJECT_ID = re.compile(b"[0-9a-f]{40}|[0-9a-f]{64}")
REF_NAME = re.compile(b"refs/[A-Za-z0-9_./+@-]+")
# The branch a clone that keeps its refs in reftable names in HEAD of each
# git record, in place of its real HEAD (which only its reftable holds).
REFTABLE_STUB = b"refs/heads/.invalid"
# The labels of a process that uses a leftover whose guard identity the
# report could not establish: it stays one that gets the stop procedure.
# UNSURE_PARENTS covers every way its ancestry is not established: its own
# start time or a parent cannot be read, or the walk is not consistent.
UNSURE_SELF = "whether it is a pre-push guard is unknown: its start time cannot be read"
UNSURE_PARENTS = "whether a pre-push guard started it is unknown: its ancestry could not be established consistently"
ROOT_FILES = ("guard-owner", "reconcile.log", "extra-suite.log")
SHARD_FILES = ("github-output", "shard.log", "worktree.log")
MAX_ITEMS = 64
MAX_RECORDS = 1024
MAX_LISTED = 50
MAX_MAPS = 8 << 20
SAFE = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_./+@%=:,-")
DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
FILE_FLAGS = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
mode, repo_name, guard_pid = sys.argv[1], sys.argv[2], sys.argv[3]
common_arg = sys.argv[4] if len(sys.argv) > 4 else ""
only = os.path.realpath(sys.argv[5]) if mode == "left" else None
lock = threading.Lock()
shared = {"snap": None, "stage": "starting", "done": False, "stop": False}
QUOTE = chr(39)
BACKSLASH = chr(92)

class Bounded(Exception):
    pass

def q(text):
    raw = os.fsencode(text)
    if raw and raw[:1] != b"-" and all(b in SAFE for b in raw):
        return text
    out = []
    for b in raw:
        if b in (39, 92):
            out.append(BACKSLASH + chr(b))
        elif 32 <= b < 127 and b != 33:
            out.append(chr(b))
        else:
            out.append(BACKSLASH + "x%02x" % b)
    return "$" + QUOTE + "".join(out) + QUOTE

def shown(raw, limit=100):
    text = "".join(chr(b) if 32 <= b < 127 else BACKSLASH + "x%02x" % b for b in raw)
    return text if len(text) <= limit else text[:limit] + "..."

def remaining():
    return STARTED + SCAN_BOUND - time.monotonic()

def root_of(path):
    shard_dir, name = os.path.split(path)
    root, shard = os.path.split(shard_dir)
    base = os.path.basename(root)
    if name == repo_name and SHARD.fullmatch(shard) and base.startswith(PREFIX) and len(base) > len(PREFIX):
        return root
    return None

def read_small(path, dir_fd=None):
    fd = os.open(path, FILE_FLAGS, dir_fd=dir_fd)
    try:
        return os.read(fd, 4096)
    finally:
        os.close(fd)

def read_all(path, regular=False):
    # Whole, to MAX_MAPS bytes; with regular, NotRegular unless the open
    # descriptor is a regular file (checked before anything is read).
    fd = os.open(path, FILE_FLAGS)
    try:
        if regular and not stat.S_ISREG(os.fstat(fd).st_mode):
            raise NotRegular(22, "it is not a regular file")
        chunks, size = [], 0
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                return b"".join(chunks)
            size += len(chunk)
            if size > MAX_MAPS:
                raise OSError(27, "too large to read")
            chunks.append(chunk)
    finally:
        os.close(fd)

def proc_stat(pid):
    try:
        data = read_small("/proc/%s/stat" % pid)
    except (FileNotFoundError, ProcessLookupError):
        return None
    rest = data[data.rindex(b")") + 2:].split()
    return rest[19].decode("ascii"), rest[1].decode("ascii")

def identity(pid):
    try:
        found = proc_stat(pid)
        start = found[0] if found and found[0].isdigit() else "-"
    except (OSError, ValueError, IndexError):
        start = "-"
    try:
        ns = os.readlink("/proc/%s/ns/pid" % pid)
    except OSError:
        ns = "-"
    if not ns or any(c.isspace() for c in ns):
        ns = "-"
    return start, ns

def boot_id():
    try:
        boot = read_small("/proc/sys/kernel/random/boot_id").strip().decode("ascii")
    except (OSError, UnicodeDecodeError):
        return "-"
    return boot if boot and not any(c.isspace() for c in boot) else "-"

def machine_id():
    # This machine id (/etc/machine-id, a symbolic link followed, as the
    # system may make it one), or - when it cannot be read or is not the 32
    # lower-case hexadecimal digits systemd writes ("uninitialized" among
    # them): fail closed.
    try:
        fd = os.open("/etc/machine-id", os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
        try:
            value = os.read(fd, 4096).strip().decode("ascii")
        finally:
            os.close(fd)
    except (OSError, UnicodeDecodeError):
        return "-"
    return value if re.fullmatch("[0-9a-f]{32}", value) else "-"

def parse_owner(data):
    # A run record (the guard-owner record of a shard directory, or the run
    # record beside the git record of a checkout), NUL-separated: pid,
    # clone, start time, pid namespace, boot id and machine id (- for one
    # that could not be read).
    parts = data.split(b"\0")
    if (len(parts) == 7 and parts[-1] == b"" and parts[0].isdigit()
            and parts[1][:1] == b"/" and (parts[2].isdigit() or parts[2] == b"-")
            and all(parts[3:6])):
        return {"pid": parts[0].decode("ascii"), "clone": os.fsdecode(parts[1]),
                "start": parts[2].decode("ascii"), "ns": os.fsdecode(parts[3]),
                "boot": os.fsdecode(parts[4]), "machine": os.fsdecode(parts[5])}
    return None

def record_state(owner):
    # Whether the run a record names has ended. Its pid, start time and pid
    # namespace mean something only under the kernel that ran it (its boot
    # id; the first pid namespace has the same name under every kernel), so
    # they are read only under the same boot id. Another boot id is another
    # kernel: an earlier boot of this machine only when the machine id is
    # this machine id too; otherwise another machine, VM or container that
    # shares this clone may still run it.
    pid, boot = owner["pid"], owner["boot"]
    if mode == "left" and pid == guard_pid:
        return "this", "this run made it and has not ended yet: the next push checks it again and prints the commands that remove it only once this run has ended and nothing uses it"
    now = boot_id()
    if boot == "-" or now == "-":
        return "unknown", "whether guard run pid %s ran under this kernel is unknown (%s), so whether it has ended is not proved" % (pid, "its boot id was not recorded" if boot == "-" else "the boot id of this kernel cannot be read")
    if boot == now:
        return run_state(owner)
    machine, here = owner["machine"], machine_id()
    if machine != "-" and machine == here:
        return "ended", "guard run pid %s ran during an earlier boot of this machine (its boot id differs, its machine id is this one)" % pid
    if machine == "-":
        why = "its machine id was not recorded"
    elif here == "-":
        why = "the machine id of this machine cannot be read"
    else:
        why = "its machine id %s is not this one" % shown(os.fsencode(machine))
    return "unknown", "guard run pid %s ran under another kernel (boot id %s), and %s, so it may still be running on another machine that shares this clone" % (pid, shown(os.fsencode(boot)), why)

def run_state(owner):
    pid, start, ns = owner["pid"], owner["start"], owner["ns"]
    if not os.path.isdir("/proc/self"):
        return "unknown", "whether guard run pid %s has ended is unknown (no /proc here)" % pid
    mine = identity("self")[1]
    if ns == "-" or mine == "-":
        return "unknown", "whether guard run pid %s has ended is unknown (its pid namespace %s)" % (pid, "was not recorded" if ns == "-" else "cannot be compared with this one, which cannot be read")
    if ns != mine:
        return "unknown", "guard run pid %s ran in another pid namespace (%s), so whether it has ended cannot be read from here" % (pid, shown(os.fsencode(ns)))
    try:
        found = proc_stat(pid)
    except (OSError, ValueError, IndexError):
        return "unknown", "whether guard run pid %s has ended is unknown (its /proc entry cannot be read)" % pid
    if found is None:
        return "ended", "no process %s exists" % pid
    if start == "-":
        return "unknown", "a process %s exists, and the record holds no start time to tell it from the run that made it" % pid
    if found[0] == start:
        return "running", "guard run pid %s is still running" % pid
    return "ended", "pid %s is now another process (its start time differs from the record)" % pid

def ancestors(pid):
    chain = []
    while pid and pid not in ("0", "1") and len(chain) < 64:
        chain.append(pid)
        try:
            found = proc_stat(pid)
        except (OSError, ValueError, IndexError):
            break
        if found is None:
            break
        pid = found[1]
    return chain

def unread_kind(pid):
    # What is known of a process whose working directory, root, descriptors
    # or mappings cannot be read, from its world-readable stat and status:
    # None for a kernel thread (PF_KTHREAD: it runs no user code, has no
    # memory map, shares the empty descriptor table and the working
    # directory of the kernel, so it cannot be using a leftover in any way
    # the scan reads); otherwise (own, privileged), where own is True when
    # its real or effective uid is yours and privileged is True when it may
    # be privileged (a uid of 0, any effective capability, or a status that
    # cannot be read). Every such process leaves use unknown.
    try:
        data = read_small("/proc/%s/stat" % pid)
        flags = int(data[data.rindex(b")") + 2:].split()[6])
        if flags & PF_KTHREAD:
            return None
    except (OSError, ValueError, IndexError):
        pass
    me = str(os.geteuid())
    own, uid_root, caps = True, None, None
    try:
        for line in read_all("/proc/%s/status" % pid).split(b"\n"):
            fields = line.decode("ascii", "replace").split()
            if line.startswith(b"Uid:") and len(fields) == 5:
                own = me in fields[1:3]
                uid_root = "0" in fields[1:]
            elif line.startswith(b"CapEff:") and len(fields) == 2:
                caps = int(fields[1], 16) != 0
    except (OSError, ValueError):
        pass
    return own, not (uid_root is False and caps is False)

def read_uses(base, roots, hits, maps=True):
    # The working directory, root, descriptors and (with maps) mappings of
    # the process or thread whose /proc directory is base, noted in hits.
    # True when its mappings were read and showed at least one mapping.
    def note(path, how):
        for root in roots:
            if path == root or path.startswith(root + os.sep):
                hits.setdefault(root, set()).add(how)
    note(os.readlink(base + "cwd"), "working directory")
    note(os.readlink(base + "root"), "root directory")
    for fd in os.listdir(base + "fd"):
        try:
            note(os.readlink(base + "fd/" + fd), "open file")
        except FileNotFoundError:
            pass
    if not maps:
        return False
    data = read_all(base + "maps")
    for line in data.split(b"\n"):
        parts = line.split(None, 5)
        if len(parts) == 6:
            path = os.fsdecode(parts[5])
            note(path, "mapped file")
            note(path.replace(BACKSLASH + "012", "\n"), "mapped file")
    return bool(data.strip())

def leader_exiting(base):
    # True when the thread-group leader whose /proc directory is base is
    # exiting (PF_EXITING in the flags of its stat) or has exited, and also
    # when its stat cannot be read or parsed, so that the caller then reads
    # the mappings of every thread (the more it reads, the more it finds).
    try:
        data = read_small(base + "stat")
        rest = data[data.rindex(b")") + 2:].split()
        return rest[0] in (b"Z", b"X", b"x") or bool(int(rest[6]) & PF_EXITING)
    except (OSError, ValueError, IndexError):
        return True

def thread_ended(base, exiting=False):
    # True when the thread whose /proc directory is base has exited (it is
    # gone, a zombie or dead): the kernel has then let go of its memory map,
    # descriptor table and working directory, so it holds nothing. With
    # exiting, asked only once an entry of the thread was found missing,
    # also when the kernel marks it exiting (PF_EXITING in the flags of its
    # stat) though it is not yet a zombie: an exiting thread lets go of its
    # memory map, then its descriptor table, then its working directory and
    # root, and an entry goes missing only once what it shows has been let
    # go, so by then it holds none of them. A thread whose entries are all
    # present is read, exiting or not.
    try:
        data = read_small(base + "stat")
    except (FileNotFoundError, ProcessLookupError):
        return True
    try:
        rest = data[data.rindex(b")") + 2:].split()
        if rest[0] in (b"Z", b"X", b"x"):
            return True
        return exiting and bool(int(rest[6]) & PF_EXITING)
    except (ValueError, IndexError):
        return False

def uses(pid, roots):
    # What of roots process pid uses. FileNotFoundError or ProcessLookupError
    # means it has gone; any other OSError, that it cannot be read. The
    # leader is read whole (working directory, root, descriptors and
    # mappings); then every other thread is read for its own working
    # directory, root and descriptors, since a thread can have its own
    # (unshare with CLONE_FS or CLONE_FILES). Mappings are not read per
    # thread while those of the leader stand for them: every thread of a
    # process shares one memory map. When the leader has exited while other
    # threads run, its entries are gone, so each thread is read whole. So
    # is each other thread when the leader, read whole, showed no mapping
    # or is exiting (leader_exiting) while other threads run: an exiting
    # leader can let go of the shared memory map for itself before its
    # working directory and root, so it can be read whole with no mapping
    # while the other threads still map files. A thread whose entries are missing
    # counts as read only when it is then seen to have exited or to be
    # exiting (thread_ended with exiting); a thread that cannot be read
    # otherwise makes the process one that cannot be read.
    hits = {}
    base = "/proc/%s/" % pid
    leader = True
    try:
        mapped = read_uses(base, roots, hits)
    except (FileNotFoundError, ProcessLookupError):
        if not os.path.lexists(base + "stat"):
            raise
        leader = False
    try:
        tids = sorted(os.listdir(base + "task"))
    except (FileNotFoundError, ProcessLookupError):
        if not os.path.lexists(base + "stat"):
            raise
        raise OSError("the threads of process %s cannot be listed" % pid)
    maps = not leader
    if leader and len(tids) > 1 and (not mapped or leader_exiting(base)):
        maps = True
    for tid in tids:
        if leader and tid == pid:
            continue
        thread = "%stask/%s/" % (base, tid)
        if thread_ended(thread):
            continue
        try:
            read_uses(thread, roots, hits, maps=maps)
        except (FileNotFoundError, ProcessLookupError):
            if not thread_ended(thread, exiting=True):
                raise OSError("thread %s of process %s cannot be read" % (tid, pid))
    return hits

def command_line(pid):
    # Its command line, from a thread still running when the thread-group
    # leader has exited (an exited leader has none).
    base = "/proc/%s/" % pid
    try:
        cmd = read_small(base + "cmdline")
        if not cmd:
            for tid in sorted(os.listdir(base + "task")):
                cmd = read_small("%stask/%s/cmdline" % (base, tid))
                if cmd:
                    break
    except OSError:
        return "(command line unreadable)"
    cmd = cmd.rstrip(b"\0").replace(b"\0", b" ")
    return shown(cmd) if cmd else "(no command line)"

def live_runs(scan):
    # The live guard runs, by identity, never by command line: this guard
    # (its pid and start time), and every run record the scan read (the
    # guard-owner record of each shard directory under TMPDIR, of another
    # clone too, read before such a directory is set aside, and the run
    # record beside each git record of this clone) whose run is running:
    # the same boot id and pid namespace, and a process with its pid and
    # its start time. A set of (pid, start time).
    runs = set()
    start = identity(guard_pid)[0]
    if start != "-":
        runs.add((guard_pid, start))
    for owner in scan.run_records:
        if remaining() <= 0:
            raise Bounded()
        if owner["start"] != "-" and record_state(owner)[0] in ("running", "this"):
            runs.add((owner["pid"], owner["start"]))
    return runs

def guard_label(pid, start, live):
    # "a pre-push guard" when (pid, start) is a live run; "started by a
    # pre-push guard" when the (pid, start time) of one of its parents is,
    # the start time of each parent read as it is reached; UNSURE_SELF or
    # UNSURE_PARENTS when what decides it cannot be read or is not
    # consistent (it is then not labelled as either); None otherwise. The
    # walk is kept consistent, so a pid reused while it runs cannot join
    # an unrelated chain: the
    # process reread must still have the start time given; a parent must
    # not have started later than its child; and once a parent is read,
    # its child is read again and must still have the same parent pid and
    # start time (when a parent exits, its children get another parent
    # before its pid can be reused, so a reused pid shows here). Any
    # inconsistency is UNSURE_PARENTS.
    if (pid, start) in live:
        return "a pre-push guard"
    if start == "-" and pid in {p for p, _s in live}:
        return UNSURE_SELF
    try:
        found = proc_stat(pid)
    except (OSError, ValueError, IndexError):
        return UNSURE_PARENTS
    if found is None or not found[0].isdigit() or found[0] != start:
        return UNSURE_PARENTS
    child, seen = (pid,) + found, 0
    parent = found[1]
    while parent not in ("0", "1"):
        seen += 1
        if seen > 64:
            return UNSURE_PARENTS
        try:
            found = proc_stat(parent)
            again = proc_stat(child[0])
        except (OSError, ValueError, IndexError):
            return UNSURE_PARENTS
        if found is None or not found[0].isdigit():
            return UNSURE_PARENTS
        if int(found[0]) > int(child[1]):
            return UNSURE_PARENTS
        if again != child[1:]:
            return UNSURE_PARENTS
        if (parent, found[0]) in live:
            return "started by a pre-push guard"
        child = (parent,) + found
        parent = found[1]
    return None

def new_checkout():
    return {"exists": None, "registered": False, "locked": None, "prunable": None,
            "gitdir": None, "detail": None, "head": None, "branch": None, "head_problem": None,
            "record": None, "record_state": None, "admin": None}

class Scan:
    def __init__(self):
        self.groups = {}
        self.notes = []
        self.here = None
        self.common = None
        self.reg_problem = None
        self.reg_unread = []
        self.run_records = []
        self.procs_read = False
        self.proc_note = None
        self.unread_own = 0
        self.unread_other = 0
        self.unread_privileged = 0

    def group(self, root):
        if root not in self.groups:
            self.groups[root] = {"exists": True, "read": False, "dir": False, "uid": None,
                                 "mode": None, "owner": None, "owner_ours": False,
                                 "run": None, "checkouts": {}, "unexpected": [],
                                 "unreadable": [], "problems": [], "truncated": False,
                                 "users": [], "inside": False}
        return self.groups[root]

def publish(scan, stage):
    with lock:
        if shared["stop"]:
            raise SystemExit
        shared["snap"] = copy.deepcopy(scan)
        shared["stage"] = stage

def read_owner(scan, root, g, rfd):
    try:
        data = read_file(OWNER, rfd)
    except FileNotFoundError:
        return
    except NotRegular:
        g["owner"] = "malformed"
        return
    except OSError as exc:
        g["owner"] = "unreadable"
        g["unreadable"].append((os.path.join(root, OWNER), exc.strerror))
        return
    owner = parse_owner(data)
    if owner is None:
        g["owner"] = "malformed"
    else:
        g["owner"] = owner
        g["owner_ours"] = os.path.realpath(owner["clone"]) == scan.here
        scan.run_records.append(owner)

class NotRegular(OSError):
    pass

def check_regular(name, dir_fd=None):
    # Its type, read without following its final component, before it is
    # ever opened, so a FIFO or other entry that is not a regular file is
    # not opened (opening a FIFO would complete the open of a writer
    # blocked on it): ELOOP for a symbolic link, NotRegular for anything
    # else that is not a regular file. This check and the open that follows
    # are two lookups by name, so an entry swapped in between them (by one
    # who can write its directory) is opened; each caller then checks the
    # type of the open descriptor and closes it unread when it is not a
    # regular file. (An O_PATH descriptor reopened through /proc/self/fd
    # would close the window, at the cost of a second open of each file
    # through /proc; it is not used, since a swap needs write access to
    # that directory and the descriptor check already keeps the report
    # from reading what was swapped in.)
    st = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
    if stat.S_ISLNK(st.st_mode):
        raise OSError(errno.ELOOP, os.strerror(errno.ELOOP))
    if not stat.S_ISREG(st.st_mode):
        raise NotRegular(22, "it is not a regular file")

def read_file(name, dir_fd=None):
    # A regular file, read no-follow (its first 4096 bytes), its type
    # checked before it is opened and again once it is open; NotRegular
    # when it is something else.
    check_regular(name, dir_fd)
    fd = os.open(name, FILE_FLAGS, dir_fd=dir_fd)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise NotRegular(22, "it is not a regular file")
        return os.read(fd, 4096)
    finally:
        os.close(fd)

def resolve_ref(scan, ref):
    # The commit the branch ref names, from its loose ref file in the git
    # common directory or else its packed-refs line, as (commit, None); or
    # (None, why) when neither can be read or it names no commit.
    if not REF_NAME.fullmatch(ref) or any(p in (b"", b".", b"..") for p in ref.split(b"/")):
        return None, "it is not a ref name this report reads"
    try:
        data = read_file(os.path.join(scan.common, os.fsdecode(ref)))
    except (FileNotFoundError, NotADirectoryError):
        data = None
    except OSError as exc:
        return None, "its ref file cannot be read (%s)" % exc.strerror
    if data is not None:
        if OBJECT_ID.fullmatch(data.strip()):
            return data.strip().decode("ascii"), None
        return None, "its ref file is not in a form this report reads"
    try:
        check_regular(os.path.join(scan.common, "packed-refs"))
        packed = read_all(os.path.join(scan.common, "packed-refs"), regular=True)
    except FileNotFoundError:
        return None, "no ref file or packed ref names it"
    except OSError as exc:
        return None, "packed-refs cannot be read (%s)" % exc.strerror
    for line in packed.split(b"\n"):
        parts = line.rstrip(b"\r").split(b" ")
        if len(parts) == 2 and parts[1] == ref and OBJECT_ID.fullmatch(parts[0]):
            return parts[0].decode("ascii"), None
    return None, "no ref file or packed ref names it"

def read_registrations(scan):
    # The checkouts registered with this clone, read directly from their
    # git records, <git common dir>/worktrees/<id>/, as git worktree list
    # reads them (the report runs no git): the checkout path is the gitdir
    # file without its trailing blanks and /.git (a relative one read
    # against the git record, as git reads it), locked is the reason in the
    # locked file ("" when it gives none), the commit is read from HEAD (a
    # branch through its ref), and an unlocked checkout whose .git the
    # gitdir names does not exist is prunable, with the reason git gives. Every
    # read is no-follow, its type read before it is opened. A git record
    # that git would skip (an entry that is not a directory or a symbolic
    # link, or has no gitdir file) is skipped; one that cannot be read or
    # is malformed (a symbolic link, as the record itself or as its gitdir
    # file, or an unreadable or empty gitdir) is kept in scan.reg_unread,
    # never dropped; HEAD that cannot be read (the placeholder HEAD of a
    # reftable clone among them) is kept as the head_problem of that
    # checkout. The run record beside each git record is read too. Returns
    # None, with the reason in scan.reg_problem, when the records cannot be
    # listed.
    base = os.path.join(scan.common, "worktrees")
    try:
        bfd = os.open(base, DIR_FLAGS)
    except FileNotFoundError:
        return []
    except OSError as exc:
        scan.reg_problem = "%s cannot be read (%s)" % (q(base), exc.strerror)
        return None
    records = []
    try:
        try:
            names = sorted(os.listdir(bfd))
        except OSError as exc:
            scan.reg_problem = "%s cannot be listed (%s)" % (q(base), exc.strerror)
            return None
        if len(names) > MAX_RECORDS:
            scan.reg_problem = "%s holds more than %d git records, more than the report reads" % (q(base), MAX_RECORDS)
            return None
        for name in names:
            if remaining() <= 0:
                raise Bounded()
            admin = os.path.join(base, name)
            # Its type first, without following it: git follows a symbolic
            # link here and reads the record it names, which the report
            # does not, so a link is kept as unreadable; git skips any
            # other entry that is not a directory, and so does the report.
            # (Opening a link with O_DIRECTORY and O_NOFOLLOW fails with
            # ENOTDIR, the error of an entry git skips, so the type is
            # read before, never inferred from that error.)
            try:
                st = os.stat(name, dir_fd=bfd, follow_symlinks=False)
            except FileNotFoundError:
                continue
            except OSError as exc:
                scan.reg_unread.append((admin, exc.strerror))
                continue
            if stat.S_ISLNK(st.st_mode):
                scan.reg_unread.append((admin, "it is a symbolic link, which the report does not follow"))
                continue
            if not stat.S_ISDIR(st.st_mode):
                continue
            try:
                afd = os.open(name, DIR_FLAGS, dir_fd=bfd)
            except FileNotFoundError:
                continue
            except OSError as exc:
                scan.reg_unread.append((admin, exc.strerror))
                continue
            try:
                record = read_registration(scan, admin, afd)
            finally:
                os.close(afd)
            if record is not None:
                records.append(record)
    finally:
        os.close(bfd)
    return records

def read_registration(scan, admin, afd):
    try:
        raw = read_file("gitdir", afd).rstrip()
    except FileNotFoundError:
        return None
    except OSError as exc:
        scan.reg_unread.append((os.path.join(admin, "gitdir"), exc.strerror))
        return None
    if not raw:
        scan.reg_unread.append((os.path.join(admin, "gitdir"), "it is empty"))
        return None
    dotgit = os.fsdecode(raw)
    path = os.fsdecode(raw[:-5] if raw.endswith(b"/.git") else raw)
    if not os.path.isabs(path):
        path = os.path.realpath(os.path.join(admin, path))
    r = {"worktree": path, "admin": admin, "locked": None, "prunable": None, "HEAD": None,
         "branch": None, "head_problem": None, "record": read_run_record(afd)}
    if isinstance(r["record"], dict):
        scan.run_records.append(r["record"])
    try:
        r["locked"] = os.fsdecode(read_file("locked", afd).strip())
    except FileNotFoundError:
        pass
    except OSError as exc:
        r["locked"] = "its lock file cannot be read (%s)" % exc.strerror
    if r["locked"] is None and not os.path.lexists(os.path.join(admin, dotgit)):
        r["prunable"] = "gitdir file points to non-existent location"
    try:
        head = read_file("HEAD", afd).strip()
    except OSError as exc:
        r["head_problem"] = "its HEAD cannot be read (%s)" % exc.strerror
        return r
    if head.startswith(b"ref: ") and head[5:].strip() == REFTABLE_STUB:
        r["head_problem"] = "reftable HEAD not read: its HEAD names %s, the placeholder a clone that keeps its refs in reftable writes there, and the report reads no reftable" % shown(REFTABLE_STUB)
    elif head.startswith(b"ref: "):
        ref = head[5:].strip()
        r["branch"] = os.fsdecode(ref)
        r["HEAD"], why = resolve_ref(scan, ref)
        if why:
            r["head_problem"] = "its HEAD names %s, whose commit cannot be read: %s" % (shown(ref), why)
    elif OBJECT_ID.fullmatch(head):
        r["HEAD"] = head.decode("ascii")
    else:
        r["head_problem"] = "its HEAD is not in a form this report reads"
    return r

def read_run_record(afd):
    # The run record a guard writes beside the git record of each checkout
    # it registers (RUN_RECORD in <git common dir>/worktrees/<id>/, open as
    # afd): a parsed record, or "missing", "unreadable" or "malformed".
    try:
        data = read_file(RUN_RECORD, afd)
    except FileNotFoundError:
        return "missing"
    except NotRegular:
        return "malformed"
    except OSError:
        return "unreadable"
    return parse_owner(data) or "malformed"

def read_checkout(scan, g, path, sfd, name):
    c = g["checkouts"].setdefault(path, new_checkout())
    c["exists"] = True
    try:
        cfd = os.open(name, DIR_FLAGS, dir_fd=sfd)
    except OSError as exc:
        c["gitdir"], c["detail"] = "unreadable", exc.strerror
        return
    try:
        try:
            check_regular(".git", cfd)
            fd = os.open(".git", FILE_FLAGS, dir_fd=cfd)
        except FileNotFoundError:
            c["gitdir"] = "missing"
            return
        except NotRegular:
            c["gitdir"], c["detail"] = "foreign", "its .git is not a file"
            return
        except OSError as exc:
            c["gitdir"], c["detail"] = "unreadable", exc.strerror
            return
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                c["gitdir"], c["detail"] = "foreign", "its .git is not a file"
                return
            line = os.read(fd, 4096)
        except OSError as exc:
            c["gitdir"], c["detail"] = "unreadable", exc.strerror
            return
        finally:
            os.close(fd)
    finally:
        os.close(cfd)
    if scan.common is None:
        c["gitdir"], c["detail"] = "unknown", "this clone repository directory is unknown"
        return
    if not line.startswith(b"gitdir: "):
        c["gitdir"], c["detail"] = "foreign", "its .git is not a gitdir: line"
        return
    target = os.fsdecode(line[len(b"gitdir: "):].rstrip(b"\r\n"))
    target = os.path.realpath(os.path.join(path, target))
    if os.path.dirname(target) == os.path.join(scan.common, "worktrees"):
        c["gitdir"] = "ours"
    else:
        c["gitdir"], c["detail"] = "foreign", "its .git names %s" % q(target)

def read_shard(scan, g, root, rfd, name):
    path = os.path.join(root, name)
    try:
        sfd = os.open(name, DIR_FLAGS, dir_fd=rfd)
    except OSError as exc:
        g["unreadable"].append((path, exc.strerror))
        return
    try:
        try:
            names = sorted(os.listdir(sfd))
        except OSError as exc:
            g["unreadable"].append((path, exc.strerror))
            return
        if len(names) > MAX_ITEMS:
            g["truncated"] = True
            names = names[:MAX_ITEMS]
        for entry in names:
            try:
                st = os.stat(entry, dir_fd=sfd, follow_symlinks=False)
            except FileNotFoundError:
                continue
            except OSError as exc:
                g["unreadable"].append((os.path.join(path, entry), exc.strerror))
                continue
            if entry == repo_name and stat.S_ISDIR(st.st_mode):
                read_checkout(scan, g, os.path.join(path, entry), sfd, entry)
            elif entry in SHARD_FILES and stat.S_ISREG(st.st_mode):
                continue
            elif stat.S_ISLNK(st.st_mode) and entry != repo_name:
                continue
            else:
                g["unexpected"].append(os.path.join(path, entry))
        for cpath, c in g["checkouts"].items():
            if os.path.dirname(cpath) == path and c["exists"] is None:
                c["exists"] = False
    finally:
        os.close(sfd)

def read_root(scan, root):
    g = scan.group(root)
    if g["read"]:
        return
    g["read"] = True
    if scan.here == root or scan.here.startswith(root + os.sep):
        g["inside"] = True
    try:
        st = os.lstat(root)
    except FileNotFoundError:
        g["exists"] = False
        return
    except OSError as exc:
        g["unreadable"].append((root, exc.strerror))
        return
    if not stat.S_ISDIR(st.st_mode):
        g["problems"].append("it is not a directory (it is a %s)" % ("symbolic link" if stat.S_ISLNK(st.st_mode) else "file or other entry"))
        return
    g["dir"], g["uid"], g["mode"] = True, st.st_uid, stat.S_IMODE(st.st_mode)
    try:
        rfd = os.open(root, DIR_FLAGS)
    except OSError as exc:
        g["unreadable"].append((root, exc.strerror))
        return
    try:
        read_owner(scan, root, g, rfd)
        try:
            names = sorted(os.listdir(rfd))
        except OSError as exc:
            g["unreadable"].append((root, exc.strerror))
            return
        if len(names) > MAX_ITEMS:
            g["truncated"] = True
            names = names[:MAX_ITEMS]
        for name in names:
            try:
                st = os.stat(name, dir_fd=rfd, follow_symlinks=False)
            except FileNotFoundError:
                continue
            except OSError as exc:
                g["unreadable"].append((os.path.join(root, name), exc.strerror))
                continue
            if SHARD.fullmatch(name) and stat.S_ISDIR(st.st_mode):
                read_shard(scan, g, root, rfd, name)
            elif not (name in ROOT_FILES and stat.S_ISREG(st.st_mode)):
                g["unexpected"].append(os.path.join(root, name))
    finally:
        os.close(rfd)

def relevant(g):
    if g["unreadable"] or g["inside"] or g["owner"] in ("unreadable", "malformed"):
        return True
    if isinstance(g["owner"], dict) and g["owner_ours"]:
        return True
    return any(c["registered"] or c["gitdir"] in ("ours", "unreadable", "unknown")
               for c in g["checkouts"].values())

def run():
    scan = Scan()
    publish(scan, "reading this clone repository directory")
    scan.here = os.path.realpath(".")
    if common_arg and os.path.isdir(common_arg):
        scan.common = os.path.realpath(common_arg)
    else:
        scan.reg_problem = "this clone repository directory is unknown"
        scan.notes.append("UNREADABLE: this clone repository directory is unknown (%s), so which checkouts are its own is unknown" % ("git rev-parse --git-common-dir failed in the guard" if not common_arg else "%s is not a directory" % q(common_arg)))
    publish(scan, "listing the temporary directory")
    if only is None:
        tmp = os.path.realpath(os.environ.get("TMPDIR") or "/tmp")
        try:
            entries = sorted(os.scandir(tmp), key=lambda e: e.name)
        except FileNotFoundError:
            entries = []
        except OSError as exc:
            entries = []
            scan.notes.append("UNREADABLE: the temporary directory %s cannot be listed (%s), so shard directories left there are unknown" % (q(tmp), exc.strerror))
        for entry in entries:
            if not (entry.name.startswith(PREFIX) and len(entry.name) > len(PREFIX)):
                continue
            try:
                st = entry.stat(follow_symlinks=False)
            except FileNotFoundError:
                continue
            except OSError as exc:
                scan.group(entry.path)["unreadable"].append((entry.path, exc.strerror))
                continue
            if st.st_uid != os.geteuid() or not stat.S_ISDIR(st.st_mode):
                continue
            scan.group(entry.path)
    else:
        scan.group(only)
    publish(scan, "reading the shard directories")
    for root in sorted(scan.groups):
        read_root(scan, root)
        publish(scan, "reading the shard directories")
    publish(scan, "reading the git worktree records")
    records = read_registrations(scan) if scan.common is not None else None
    if records is None:
        if scan.common is not None:
            scan.notes.append("UNREADABLE: %s, so the checkouts registered with this clone are unknown" % scan.reg_problem)
        records = []
    for path, err in scan.reg_unread:
        scan.notes.append("UNREADABLE: %s (%s), so whether that git record registers a checkout of a leftover is unknown; no leftover has a removal command while it cannot be read" % (q(path), err))
    for r in records:
        root = root_of(r["worktree"])
        if root is None or (only is not None and root != only):
            continue
        c = scan.group(root)["checkouts"].setdefault(r["worktree"], new_checkout())
        c["registered"], c["locked"], c["prunable"] = True, r["locked"], r["prunable"]
        c["head"], c["branch"], c["head_problem"] = r["HEAD"], r["branch"], r["head_problem"]
        c["admin"], c["record"] = r["admin"], r["record"]
    for root in sorted(scan.groups):
        read_root(scan, root)
        for path, c in scan.groups[root]["checkouts"].items():
            if c["exists"] is None and not scan.groups[root]["unreadable"]:
                c["exists"] = os.path.lexists(path)
        publish(scan, "reading the git worktree records")
    for root in [r for r, g in scan.groups.items() if not relevant(g)]:
        del scan.groups[root]
    gone = {path: c for g in scan.groups.values() if not g["exists"]
            for path, c in g["checkouts"].items() if c["registered"] and c["exists"] is False}
    if gone:
        publish(scan, "reading the run records of checkouts whose directory is gone")
        for path in sorted(gone):
            record = gone[path]["record"]
            if isinstance(record, dict):
                gone[path]["record_state"] = record_state(record)
        publish(scan, "reading the run records of checkouts whose directory is gone")
    publish(scan, "reading which processes use the leftovers")
    if scan.groups:
        for g in scan.groups.values():
            if isinstance(g["owner"], dict):
                g["run"] = record_state(g["owner"])
        roots = [r for r, g in scan.groups.items() if g["dir"] or not g["exists"]]
        if not os.path.isdir("/proc/self"):
            scan.proc_note = "processes cannot be read here (no /proc)"
        else:
            try:
                pids = sorted((n for n in os.listdir("/proc") if n.isdigit()), key=int)
            except OSError as exc:
                pids = []
                scan.proc_note = "processes cannot be listed (%s)" % exc.strerror
            me = str(os.getpid())
            family = ancestors(guard_pid)
            live = live_runs(scan)
            for pid in pids:
                if pid == me:
                    continue
                if remaining() <= 0:
                    raise Bounded()
                try:
                    hits = uses(pid, roots)
                except (FileNotFoundError, ProcessLookupError):
                    continue
                except OSError:
                    kind = unread_kind(pid)
                    if kind is not None:
                        if kind[0]:
                            scan.unread_own += 1
                        else:
                            scan.unread_other += 1
                        if kind[1]:
                            scan.unread_privileged += 1
                    continue
                for root, how in hits.items():
                    cmd = command_line(pid)
                    start = identity(pid)[0]
                    if pid == guard_pid:
                        label = "this guard"
                    elif pid in family:
                        label = "started this push"
                    else:
                        label = guard_label(pid, start, live)
                    scan.groups[root]["users"].append((pid, cmd, sorted(how), label, start))
            scan.procs_read = scan.proc_note is None
    publish(scan, "finishing")
    with lock:
        shared["done"] = True

def worker():
    try:
        run()
    except (SystemExit, Bounded):
        pass
    except BaseException as exc:
        with lock:
            shared["error"] = "%s: %s" % (type(exc).__name__, shown(str(exc).encode("utf-8", "replace")))

def checkout_line(path, c):
    if c["registered"]:
        what = "registered with this clone"
        if c["locked"] is not None:
            what += ", locked" + (": " + shown(os.fsencode(c["locked"])) if c["locked"] else "")
        if c["prunable"] is not None:
            what += "; git would list it as prunable" + (" (" + shown(os.fsencode(c["prunable"])) + ")" if c["prunable"] else "")
    else:
        what = "not registered with this clone"
    what += {True: "; its directory exists", False: "; its directory does not exist",
             None: "; whether its directory exists is unknown"}[c["exists"]]
    what += {"ours": "; its .git points into this clone", "missing": "; it has no .git file",
             "unreadable": "; its .git cannot be read (%s)" % c["detail"],
             "foreign": "; it is not a checkout of this clone (%s)" % c["detail"],
             "unknown": "; whose checkout it is is unknown (%s)" % c["detail"], None: ""}[c["gitdir"]]
    return "    checkout %s: %s" % (q(path), what)

def assess(root, g, complete, scan):
    reasons = []
    if not complete:
        reasons.append("the scan did not finish, so what it holds and whether a process uses it are not fully known")
    for path, err in g["unreadable"]:
        reasons.append("UNREADABLE: %s (%s); it is not reported as clean" % (q(path), err))
    reasons.extend(g["problems"])
    if scan.reg_problem:
        reasons.append("the checkouts registered with this clone are unknown (%s)" % scan.reg_problem)
    if scan.reg_unread:
        reasons.append("%d git record(s) of this clone cannot be read (listed below), so the checkouts registered with this clone are not fully known" % len(scan.reg_unread))
    if not g["exists"]:
        reasons.extend(gone_reasons(g, scan))
    elif g["dir"]:
        if g["uid"] != os.geteuid():
            reasons.append("it is owned by uid %d, not by you" % g["uid"])
        owner = g["owner"]
        if owner is None and g["read"] and not g["unreadable"]:
            reasons.append("it has no guard-owner record (an older guard made it, or its run stopped before writing one), so which run made it and whether that run has ended are unknown")
        elif owner == "malformed":
            reasons.append("its guard-owner record is not in the form this guard writes")
        elif isinstance(owner, dict):
            if not g["owner_ours"]:
                reasons.append("its guard-owner record names another clone, %s" % q(owner["clone"]))
            if g["run"] is None:
                reasons.append("whether guard run pid %s has ended was not read" % owner["pid"])
            elif g["run"][0] != "ended":
                reasons.append(g["run"][1])
    if g["inside"]:
        reasons.append("this push runs inside it (this clone, %s, is in it)" % q(scan.here))
    for path, c in sorted(g["checkouts"].items()):
        if c["locked"] is not None:
            reasons.append("checkout %s is locked" % q(path))
        if c["registered"] and c["head_problem"]:
            reasons.append("the git record of checkout %s: %s" % (q(path), c["head_problem"]))
        if c["exists"] is None:
            reasons.append("whether checkout %s exists is unknown" % q(path))
        elif c["exists"] and c["gitdir"] != "ours":
            reasons.append("checkout %s is not proven to be a checkout of this clone (see below)" % q(path))
        elif c["exists"] and not c["registered"]:
            reasons.append("checkout %s points into this clone, but no git record of this clone registers it" % q(path))
        if c["exists"] and c["prunable"] is not None:
            reasons.append("git would list checkout %s as prunable although its directory exists" % q(path))
    for path in g["unexpected"]:
        reasons.append("it holds %s, which this guard does not make" % q(path))
    if g["truncated"]:
        reasons.append("it holds more than %d entries in one directory, more than the report reads" % MAX_ITEMS)
    if g["users"]:
        reasons.append("%d process(es) use it, listed below" % len(g["users"]))
    elif complete:
        unread = scan.unread_own + scan.unread_other
        if not scan.procs_read:
            reasons.append("whether a process uses it is unknown (%s)" % (scan.proc_note or "the scan did not reach the processes"))
        elif unread and g["exists"]:
            reasons.append("%d process(es) could not be read (%d of yours, %d of other users; %d of them may be privileged), so whether one uses it is unknown: its mode does not exclude one, since a privileged or setuid process, or one handed a descriptor, can use it anyway" % (unread, scan.unread_own, scan.unread_other, scan.unread_privileged))
    if g["exists"]:
        removable = not reasons and isinstance(g["owner"], dict) and g["run"] is not None and g["run"][0] == "ended"
    else:
        removable = not reasons
    if not reasons and not removable:
        reasons.append("it is not proven to be a finished run of this guard in this clone")
    return removable, reasons

def gone_reasons(g, scan):
    # A shard directory that is gone leaves only git records of its
    # checkouts. git worktree remove -- <checkout> then removes only that
    # record (it cannot touch a directory that does not exist), so the one
    # thing to prove is that the run that registered the checkout, the only
    # run that could own it, has ended: the run record beside its git
    # record must name this clone and a run that has ended. The checks of
    # assess (scan complete, git records read, checkout unlocked and absent,
    # no process seen using the old path) apply too.
    reasons = []
    if not g["checkouts"]:
        reasons.append("its directory does not exist and no checkout of this clone is registered in it")
    for path, c in sorted(g["checkouts"].items()):
        record = c["record"]
        if not c["registered"] or c["exists"] is not False:
            continue
        if record is None:
            reasons.append("its directory does not exist, and the run record beside the git record of checkout %s was not read, so whether the run that registered it has ended is not proved" % q(path))
        elif record == "missing":
            reasons.append("its directory does not exist, and no run record beside the git record of checkout %s shows which run registered it (an older guard writes none, or its run stopped before writing it), so whether that run has ended is not proved" % q(path))
        elif record in ("unreadable", "malformed"):
            reasons.append("its directory does not exist, and the run record beside the git record of checkout %s is %s, so whether the run that registered it has ended is not proved" % (q(path), "unreadable" if record == "unreadable" else "not in the form this guard writes"))
        elif os.path.realpath(record["clone"]) != scan.here:
            reasons.append("the run record of checkout %s names another clone, %s" % (q(path), q(record["clone"])))
        elif c["record_state"] is None:
            reasons.append("whether guard run pid %s, which registered checkout %s, has ended was not read" % (record["pid"], q(path)))
        elif c["record_state"][0] != "ended":
            reasons.append("checkout %s: %s" % (q(path), c["record_state"][1]))
    return reasons

def manual_check(path, c):
    # For a git record an older guard left with no run record: the facts
    # known are printed above it; this is what a person checks by hand
    # before the narrow command, which the report does not prove and so
    # does not give as a removal command.
    head = shown(os.fsencode(c["head"])) if c["head"] else None
    lines = ["      NOT PROVED, so no removal command: no run record shows which run registered it. To check it by hand (its git record is %s):" % q(c["admin"]),
             "        1. that no run of this guard that could have registered it is still running, on this host or on another host, VM or container that shares this clone;"]
    if head:
        lines.append("        2. that HEAD %s is held by a branch or tag, or is not needed (git branch --all --contains %s; git tag --contains %s);" % (head, head, head))
    else:
        lines.append("        2. which commit its git record holds (the report could not read its HEAD), and that it is held by a branch or tag, or is not needed;")
    lines.append("        3. that the checkout directory still does not exist (ls -ld -- %s)." % q(path))
    lines.append("        Only then, by your own judgement: git worktree remove -- %s removes that git record alone." % q(path))
    return lines

def stop_check(g):
    # For a leftover a process uses: what a person checks by hand before
    # stopping one, marked NOT PROVED and never given as a command. There
    # is none while the run that made it is live (its processes belong to
    # that push), and none for this guard, the processes that started this
    # push, a pre-push guard or a process with a pre-push guard among its
    # parents (a live run of this guard, on this host). The leftover stays
    # INSPECT: the report of the next push decides whether it is REMOVABLE.
    # A guard is known by its identity (live_runs), never by its command
    # line; a process whose guard identity could not be read in full is not
    # labelled a guard and gets the procedure, whose step 2 checks it. Only
    # a run whose run record the scan read is known (a run writes one from
    # its gate 36 step on, and a fast-path run never does), so the
    # procedure says that only the guards the report identified are
    # labelled.
    run = g["run"]
    if run is not None and run[0] in ("running", "this"):
        return ["    no stop procedure: the guard run that made it has not ended, and the processes using it belong to that run; let that run end"]
    eligible = sorted((u for u in g["users"] if u[3] in (None, UNSURE_SELF, UNSURE_PARENTS)),
                      key=lambda u: int(u[0]))
    if not eligible:
        return ["    no stop procedure: each process using it is this guard, started this push, is a pre-push guard or was started by one"]
    lines = ["    NOT PROVED, so no stop command: the report does not prove that a process using it is abandoned. To stop one by hand (never this guard, a process that started this push, a pre-push guard or a process one started; only the guards the report identified are labelled above, and a guard run whose run record it did not read, such as a fast-path run, which writes none, is not), check:",
             "      1. that no run of this guard that could have made it is still running, on this host or on another host, VM or container that shares this clone (a live run uses its own shard directory: let it end);",
             "      2. that the process is not part of another push (no pre-push guard among its parents) and that stopping it loses nothing you need;",
             "      3. just before any signal, that the pid is still the process listed here, since a pid can be reused: its start time (field 22 of /proc/<pid>/stat) and its command line (/proc/<pid>/cmdline) must still be:"]
    for pid, cmd, _how, _label, start in eligible:
        if start == "-":
            lines.append("           pid %s: its start time could not be read, so it cannot be rechecked: do not signal it" % pid)
        else:
            lines.append("           pid %s: start time %s, command line %s" % (pid, start, cmd))
    lines.append("      Only then, by your own judgement, stop it (TERM before anything stronger); then push again, and remove the leftover only if the report of that push marks it REMOVABLE.")
    return lines

def render(root, g, complete, scan):
    removable, reasons = assess(root, g, complete, scan)
    lines = []
    if removable and not g["exists"]:
        lines.append("  %s: REMOVABLE: its directory does not exist, and the guard run that registered each checkout in it has ended (see below), so only the git record of each checkout is left" % q(root))
    elif removable:
        lines.append("  %s: REMOVABLE: guard run pid %s of this clone made it and has ended (%s); every process this /proc shows was read (kernel threads aside: the working directory, root directory and open files of each of its threads, and its mapped files), and none uses it there" % (q(root), g["owner"]["pid"], g["run"][1]))
    else:
        lines.append("  %s: INSPECT (no removal command), because:" % q(root))
        for reason in reasons:
            lines.append("    - " + reason)
    owner = g["owner"]
    if isinstance(owner, dict):
        lines.append("    guard-owner record: guard run pid %s, clone %s" % (owner["pid"], q(owner["clone"])))
    for path, c in sorted(g["checkouts"].items()):
        lines.append(checkout_line(path, c))
        gone = c["exists"] is False and c["registered"]
        if gone and isinstance(c["record"], dict):
            state = c["record_state"][1] if c["record_state"] else "whether it has ended was not read"
            lines.append("      its run record: guard run pid %s, clone %s (%s)" % (c["record"]["pid"], q(c["record"]["clone"]), state))
        # The HEAD of a checkout whose git record alone is left, and of one
        # that exists and is given git worktree remove --force (which also
        # discards its uncommitted changes and untracked files).
        if c["registered"] and c["head"] and (gone or (removable and c["exists"])):
            lines.append("      its git record holds HEAD %s%s; a commit made there that no branch or tag holds is lost with the record" % (shown(os.fsencode(c["head"])), " on " + shown(os.fsencode(c["branch"])) if c["branch"] else " (detached)"))
        if gone and c["record"] == "missing" and c["admin"] and c["locked"] is None and not removable:
            lines.extend(manual_check(path, c))
    for pid, cmd, how, label, _start in sorted(g["users"], key=lambda u: int(u[0])):
        lines.append("    used by pid %s%s: %s (%s)" % (pid, " (" + label + ")" if label else "", cmd, ", ".join(how)))
    if g["users"]:
        lines.extend(stop_check(g))
    if removable and not g["exists"]:
        lines.append("    to remove only the git record of each checkout (its HEAD is shown above):")
        for path, c in sorted(g["checkouts"].items()):
            lines.append("      git worktree remove -- %s" % q(path))
    elif removable:
        if g["checkouts"]:
            lines.append("    to remove it (git worktree remove --force discards the uncommitted changes and untracked files of each checkout, and a commit made there that no branch or tag holds is lost; the HEAD of each checkout is shown above):")
        else:
            lines.append("    to remove it:")
        for path, c in sorted(g["checkouts"].items()):
            lines.append("      git worktree remove --force -- %s" % q(path))
        lines.append("      rm -rf -- %s" % q(root))
    return lines

def main():
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.alarm(BOUND)
    # Both waits end by RENDER_MARGIN seconds before the alarm fires
    # (STARTED is read before the alarm is armed), so at least that long is
    # left to render, write and flush the report, unless a busy host delays
    # the main thread past that point; the wait for the lock then lasts
    # 0.05 seconds, so the main thread still tries to take the lock.
    waits_end = STARTED + BOUND - RENDER_MARGIN
    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    thread.join(max(0.0, waits_end - 0.2 - time.monotonic()))
    scan, complete, stage, error, held = Scan(), False, None, None, True
    # The exit path: with lock, stop the worker and take what it found.
    if lock.acquire(timeout=max(0.05, waits_end - time.monotonic())):
        try:
            shared["stop"] = True
            scan = shared["snap"] or Scan()
            complete = shared["done"]
            stage = shared["stage"]
            error = shared.get("error")
            held = False
        finally:
            lock.release()
    body = []
    groups = sorted(scan.groups.items())
    for root, g in [(r, g) for r, g in groups if relevant(g)][:MAX_LISTED]:
        body.extend(render(root, g, complete, scan))
    hidden = len([g for _r, g in groups if relevant(g)]) - MAX_LISTED
    if hidden > 0:
        body.append("  %d more leftover(s) are not listed here" % hidden)
    for note in scan.notes:
        body.append("  " + note)
    out = []
    if mode == "left":
        if body:
            out.append("Left behind by this run (nothing was removed; the next push reports it until it is removed):")
            out.extend(body)
    elif body:
        out.append("pre-push guard: LEFTOVERS of earlier runs of this guard in this clone (report only: the report ran no git and started and signalled no process; no process of a leftover was stopped or signalled, nothing was removed and no git state was changed; the push continues):")
        out.extend(body)
    if error:
        out.append("pre-push guard: the leftover scan failed (%s), so the report is INCOMPLETE; leftovers it had not reached are not listed, and none listed has a removal command." % error)
    elif not complete:
        if held:
            out.append("pre-push guard: the leftover scan is INCOMPLETE: its state could not be read within the %ds bound; leftovers are not listed." % BOUND)
        else:
            out.append("pre-push guard: the leftover scan is INCOMPLETE: its %gs scan bound (the whole report is bounded to %ds) was reached while %s; leftovers it had not reached are not listed, and none listed has a removal command." % (SCAN_BOUND, BOUND, stage))
    if out:
        sys.stdout.write("\n".join(out) + "\n")
    sys.stdout.flush()
    os._exit(0)

if mode == "identity":
    sys.stdout.write("%s %s %s %s\n" % (identity(guard_pid) + (boot_id(), machine_id())))
else:
    main()
'

# This clone's git common directory, which the leftover report reads the
# worktree registrations from (the report itself runs no git); empty when
# git cannot name it, which the report reports. git names it relative to
# the current directory, the repository root here, so a relative one is
# made absolute against that root. This git command runs before the
# report starts and is not under its 5-second bound (no bounded form is
# used: the guard does not rely on timeout(1)); a git that stalls here
# delays the push as any other git command of the guard would.
if ! GUARD_COMMON_DIR="$(git rev-parse --git-common-dir 2>/dev/null)"; then
    GUARD_COMMON_DIR=""
fi
case "${GUARD_COMMON_DIR}" in
    "" | /*) ;;
    *) GUARD_COMMON_DIR="${REPO_ROOT}/${GUARD_COMMON_DIR}" ;;
esac

# Runs the leftover report in mode $1 (see LEFTOVER_PY), with this clone's
# name, this guard's pid and this clone's git common directory, and any
# further arguments. Its status is captured inside an `if`, so an inherited
# errexit cannot end the guard; a failure is reported, never taken as a
# clean scan.
leftover_report() {
    local mode="$1" rc unknown how
    shift
    if python3 -I -c "${LEFTOVER_PY}" "${mode}" "${REPO_NAME}" "$$" "${GUARD_COMMON_DIR}" "$@"; then
        return 0
    else
        rc=$?
    fi
    if [ "${mode}" = left ]; then
        unknown="what this run left in ${1:-its shard directory} and whether a process uses it are unknown"
    else
        unknown="what earlier runs of this guard left is unknown"
    fi
    if [ "${rc}" -eq 142 ]; then
        how="was ended at its 5-second bound (any report output it printed may be incomplete)"
    else
        how="failed (rc=${rc})"
    fi
    echo "pre-push guard: WARNING: the leftover report (${mode}) ${how}, so ${unknown}; it stopped and removed nothing of a leftover." >&2
    return 0
}

leftover_report scan >&2

# Best-effort refresh of the merge base so the delta gates in
# run-pr-time-checks.sh compare against the true base ref (origin/main by
# default; whatever BASE_REF names otherwise). Fetching all of origin keeps
# the refresh correct under a BASE_REF override. Offline is tolerated:
# run-pr-time-checks.sh falls back to whatever base ref exists locally, and a
# stale base only risks a false PASS on the delta gates, which CI then catches.
if ! git fetch origin --quiet 2>/dev/null; then
  echo "pre-push-guard: WARNING: fetch of origin failed; delta gates use the locally available base, which may be stale." >&2
fi

# Site-only fast path selection (see the header). Any doubt leaves fast_path at
# 0 with the reason in full_reason, so the full guard runs.
BASE_REF="${BASE_REF:-origin/main}"
# The fast path leaves out the regression gate (36) from the validated roster.
# The full guard's local gate 36 shard count. The quality workflow runs no shard
# job; a regression test pins both.
REGRESSION_SHARD_COUNT=6
# The siblings each shard checkout's parent links back to this clone's own,
# so a shard reaches the private store and siblings as the serial run does.
REGRESSION_SHARD_SIBLINGS=(private grc_library_private grc_library_ref grc_library_scratch)
# Seconds a stopped shard's process group has after TERM before KILL.
REGRESSION_SHARD_STOP_GRACE=10
# Seconds step 1c's extra suite may run before the guard stops its
# process group and fails the push (exit 124).
REGRESSION_EXTRA_SUITE_TIMEOUT=3600
fast_path=0
fast_kind=site
PAGE_TESTS_LIST=.claude/skills/corpus-management/data/page-test-classes.txt
full_reason=""
changed_paths=()
fast_gates=()

# True when a changed path is site-only (see the header), matched literally.
# The allowed characters are listed one by one, not as ranges, so the match
# does not depend on the locale.
site_only_path() {
    local path="$1"
    case "${path}" in
        "" | *[!ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._/+@-]*) return 1 ;;
    esac
    case "/${path}/" in
        *//* | */./* | */../*) return 1 ;;
    esac
    # Python tooling, .web/build.py among it; * here also matches "/".
    case "${path}" in
        .web/*.py | .web/site-card/*.py) return 1 ;;
    esac
    case "${path}" in
        .web/?* | .web/site-card/?* | .claude/skills/corpus-management/tests/test_web_draft.py | .working/CHANGELOG.md | README.md | NOTICE.md) return 0 ;;
    esac
    return 1
}

# True when a changed path goes with a pages-only change (see the header).
# governance/portal.md and governance/maturity-scorecard.md are .md files of a
# page folder; the three named files are generated from the pages.
page_only_path() {
    local path="$1" line hunk="" old="" new=""
    local -r number_re='^[-+](\*\*(Date|Library Version|README Version):\*\* )[0-9]+([.-][0-9]+)*([^0-9.-].*)?$'
    local -r place_re='^@@ -([0-9,]+) \+([0-9,]+) @@'
    case "${path}" in
        "" | *[!ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._/+@-]*) return 1 ;;
    esac
    case "/${path}/" in
        *//* | */./* | */../*) return 1 ;;
    esac
    # An agent reads these as instructions or settings, in any folder. A path whose
    # first part begins with a dot passes only as one of the files named below.
    case "${path}" in
        */CLAUDE.md | */CLAUDE.local.md | */AGENTS.md | */GEMINI.md | */.*) return 1 ;;
    esac
    case "${path}" in
        ai/?*.md | architecture/?*.md | compliance/?*.md | crypto/?*.md | dev-security/?*.md \
            | executive/?*.md | governance/?*.md | operations/?*.md | privacy/?*.md \
            | resilience/?*.md | risk/?*.md | security/?*.md | supply-chain/?*.md) return 0 ;;
        .claude/skills/corpus-management/data/taxonomy.yml \
            | .claude/skills/corpus-management/data/narrative.yml \
            | .web/corpus-link-manifest.md) return 0 ;;
        README.md) ;;
        *) return 1 ;;
    esac
    # README.md: only the numbers of its version and date lines. With those numbers
    # left out, the removed and the added lines must be the same, and each hunk must
    # have one place and length on both sides, so that no line moves. The file header
    # ends at the first @@ line; a failed diff gives no line.
    while IFS= read -r line; do
        case "${line}" in
            @@*)
                [[ "${line}" =~ ${place_re} && "${BASH_REMATCH[1]}" = "${BASH_REMATCH[2]}" ]] || return 1
                hunk=1
                continue
                ;;
            [-+]*) [ -n "${hunk}" ] || continue ;;
            *) continue ;;
        esac
        [[ "${line}" =~ ${number_re} ]] || return 1
        case "${line}" in
            -*) old+="${BASH_REMATCH[1]}${BASH_REMATCH[4]}"$'\n' ;;
            *) new+="${BASH_REMATCH[1]}${BASH_REMATCH[4]}"$'\n' ;;
        esac
    done < <(git --no-replace-objects diff --no-ext-diff --no-textconv --no-color -U0 --inter-hunk-context=0 "$2" HEAD -- README.md)
    [ -n "${old}" ] && [ "${old}" = "${new}" ]
}

# Splits the listed test classes into page_groups (indexed from 1), at most
# REGRESSION_SHARD_COUNT: the slowest class first, each to the group with the
# least measured time so far. False when the list or the times cannot be read,
# or the list is empty or malformed.
page_groups=()
load_page_tests() {
    local groups
    [ ! -L "${PAGE_TESTS_LIST}" ] || return 1
    groups="$(python3 -I -c '
import json, re, sys
names = [x for x in open(sys.argv[1], encoding="utf-8").read().splitlines() if x and x[0] != "#"]
units = json.load(open(sys.argv[2], encoding="utf-8"))["units"]
if not names or not all(re.fullmatch(r"test_[a-z_]+\.[A-Za-z0-9_]+", x) for x in names):
    sys.exit(1)
cost = {x: 0.1 + units.get("tests.%s:%s#0" % tuple(x.split(".")), 0) for x in names}
groups = [[0] for _ in range(min(int(sys.argv[3]), len(cost)))]
for x in sorted(cost, key=cost.get, reverse=True):
    group = min(groups, key=lambda g: g[0])
    group[0] += cost[x]
    group.append("tests." + x)
for group in groups:
    print(*group[1:])
' "${PAGE_TESTS_LIST}" .claude/skills/corpus-management/tests/regression-shard-weights.json \
        "${REGRESSION_SHARD_COUNT}" 2>/dev/null)" && [ -n "${groups}" ] || return 1
    mapfile -t -O 1 page_groups <<< "${groups}"
}

# Runs one group of page test classes as python3 -m unittest does, then writes to
# the file of its first argument each class and how many of its tests ran and were
# not skipped. A group that ends early or fails leaves that file empty.
PAGE_TESTS_PY='
import os, sys, unittest
sys.path[0] = os.getcwd()
ran = set()

class Result(unittest.TextTestResult):
    def startTest(self, test):
        super().startTest(test)
        ran.add(test.id())

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        # A skip inside a subTest gives the subTest, which names its test.
        ran.discard(getattr(test, "test_case", test).id())

class Runner(unittest.TextTestRunner):
    resultclass = Result

result = unittest.main(None, argv=["unittest", *sys.argv[2:]], testRunner=Runner, exit=False).result
if result.wasSuccessful():
    with open(sys.argv[1], "w", encoding="utf-8") as report:
        for name in sys.argv[2:]:
            print(name, sum(test.rpartition(".")[0] == name for test in ran), file=report)
sys.exit(not result.wasSuccessful())
'

# Why a group that ended with status 0 (its directory is $1) did not pass; prints
# nothing when it did. Its log must hold unittest's Ran line and end with its OK
# line (skipped tests allowed), and every class must have run a test that was not
# skipped. No listed class is exempt: each has such a test without any sibling.
page_group_fault() {
    local last name tests idle=""
    last="$(tail -n 1 "$1/shard.log")"
    if ! grep -aqE '^Ran [0-9]+ tests? in ' "$1/shard.log" || ! [[ "${last}" =~ ^OK(\ \([a-z0-9=,\ ]+\))?$ ]] \
            || [ ! -s "$1/github-output" ]; then
        echo "it ended with status 0 but without unittest's Ran line and a last line OK"
        return
    fi
    while read -r name tests; do
        [ "${tests}" != 0 ] || idle+=" ${name}"
    done < "$1/github-output"
    [ -z "${idle}" ] || echo "no test ran, or every test was skipped, in:${idle}"
}

# Read the same numbered commands as the serial runner, then reserve gate 36
# for the full guard's shard step.
runner_gates=()
runner_numbers=()
roster_total=0
if gate_commands="$(python3 -I .claude/skills/corpus-management/tools/lint-audit-gate-parity.py --roster-commands .claude/skills/corpus-management/tools/run_all_audits.sh)" \
    && [ -n "${gate_commands}" ]; then
    while IFS='|' read -r number name command; do
        roster_total=$((roster_total + 1))
        [ "${number}" != 36 ] || continue
        runner_gates+=("${name}|${command#python3 }")
        runner_numbers+=("${number}")
    done <<< "${gate_commands}"
else
    echo "pre-push-guard: audit roster validation failed." >&2
    exit 2
fi

# Sets fast_path to 1 when the push qualifies, filling changed_paths and
# fast_gates; otherwise returns with the reason in full_reason.
select_fast_path() {
    local hiding rc merge_base record_re header path shown ended=0 mode site_no="" page_no=""
    if [ -n "${HEAD_REF:-}" ] && [ "${HEAD_REF}" != "HEAD" ]; then
        full_reason="HEAD_REF is ${HEAD_REF}, not HEAD, so the changed set would not describe the tree the gates read"
        return
    fi
    if [ -n "${PRE_PUSH_GUARD_ALLOW_DIRTY:-}" ]; then
        full_reason="PRE_PUSH_GUARD_ALLOW_DIRTY is set, so the working tree may hold changes outside the committed diff"
        return
    fi
    # git config exits 1 when no key matches. The status is captured inside an
    # `if`, so an inherited errexit (SHELLOPTS) cannot end the guard here.
    if hiding="$(git config --name-only --get-regexp '^(diff\.ignoresubmodules|diff\.relative|submodule\..+\.ignore)$')"; then
        rc=0
    else
        rc=$?
    fi
    if [ "${rc}" -eq 0 ]; then
        full_reason="git config sets ${hiding//$'\n'/, }, which could hide a change from the changed set"
        return
    elif [ "${rc}" -ne 1 ]; then
        full_reason="git config cannot be read (rc=${rc}), so a setting that hides changes cannot be ruled out"
        return
    fi
    if ! merge_base="$(git --no-replace-objects merge-base --all "${BASE_REF}" HEAD 2>/dev/null)" \
            || [ -z "${merge_base}" ]; then
        full_reason="the merge base of ${BASE_REF} and HEAD cannot be read"
        return
    fi
    if [[ "${merge_base}" == *$'\n'* ]]; then
        full_reason="${BASE_REF} and HEAD have more than one merge base"
        return
    fi
    # Each record is a header field and a path field, each NUL-terminated. The
    # diff's own exit status follows as one more field, "END <rc>", so a failed
    # or cut-short diff cannot pass for a complete one. The status is captured
    # inside an `if`, so an inherited errexit cannot drop that field.
    record_re='^:([0-7]{6}) ([0-7]{6}) ([0-9a-f]{40}|[0-9a-f]{64}) ([0-9a-f]{40}|[0-9a-f]{64}) ([A-Z])$'
    while IFS= read -r -d '' header; do
        if [ "${ended}" -eq 1 ]; then
            full_reason="the changed set has data after the end of git diff's output"
            return
        fi
        case "${header}" in
            "END 0") ended=1; continue ;;
            "END "*)
                full_reason="git diff ${merge_base} HEAD failed (rc=${header#END }), so the changed set cannot be read"
                return
                ;;
        esac
        if ! [[ "${header}" =~ ${record_re} ]]; then
            printf -v shown '%q' "${header}"
            full_reason="the changed-set record ${shown} cannot be read"
            return
        fi
        if ! IFS= read -r -d '' path; then
            full_reason="a changed-set record has no path"
            return
        fi
        printf -v shown '%q' "${path}"
        case "${BASH_REMATCH[5]}:${BASH_REMATCH[1]}:${BASH_REMATCH[2]}" in
            A:000000:100644 | A:000000:100755 | M:100644:100644 | M:100755:100755) ;;
            *)
                full_reason="${shown} is not an added or modified regular file with its mode unchanged (status ${BASH_REMATCH[5]}, mode ${BASH_REMATCH[1]} to ${BASH_REMATCH[2]})"
                return
                ;;
        esac
        mode="${BASH_REMATCH[2]}"
        if [ -z "${site_no}" ] && ! site_only_path "${path}"; then
            site_no="${shown} is not a site-only path"
        fi
        if [ -z "${page_no}" ] && { [ "${mode}" != 100644 ] || ! page_only_path "${path}" "${merge_base}"; }; then
            page_no="${shown} is not a pages-only change"
        fi
        if [ -n "${site_no}" ] && [ -n "${page_no}" ]; then
            full_reason="${site_no}, and ${page_no}"
            return
        fi
        changed_paths+=("${path}")
    done < <(if git --no-replace-objects diff --raw -z --no-abbrev --no-renames --no-relative \
                    --ignore-submodules=none "${merge_base}" HEAD --; then
                 printf 'END 0\0'
             else
                 printf 'END %s\0' "$?"
             fi)
    if [ "${ended}" -ne 1 ] || [ -n "${header}" ]; then
        full_reason="the changed set ends before git diff's exit status, so it cannot be read"
        return
    fi
    if [ "${#changed_paths[@]}" -eq 0 ]; then
        full_reason="the changed set against ${BASE_REF} is empty"
        return
    fi

    if [ -n "${site_no}" ]; then
        if ! load_page_tests; then
            full_reason="${site_no}, and ${PAGE_TESTS_LIST} cannot be used (missing, empty or malformed)"
            return
        fi
        fast_kind=pages
    fi
    fast_gates=("${runner_gates[@]}")
    fast_path=1
}
select_fast_path

# The accepted pass of an earlier full run (header, "Accepted pass of an earlier
# full run"): the seconds the program's answers may take together and the
# greatest age of a run in seconds.
PASSED_RUN_TIMEOUT=60
PASSED_RUN_MAX_AGE=86400
# The gates that run although a pass was accepted (the header gives each
# one's reason). A gate that reads the day, git history, the store or a sibling
# belongs here. A regression test looks for such reads in each gate's own script
# only, so it does not find those of 99 and 111, which are in files they run.
PASSED_RUN_RERUN_GATES=(6 10 13 27 28 31 40 45 59 72 78 81 90 99 107 111 113)
# The classes of test_web_draft.py that need the reference library (step 1d).
REFERENCE_TEST_CLASSES=(MscRegisterClaimPinTests HmrcHandbookClaimsTests ProgrammeClaimsTests MscRegisterClaimsAndStatusTests)
passed_run=""
passed_skipped=0
gates_shown=""

# Prints "ACCEPTED <run id>" and exits 0, or prints the reason and exits 1. The
# arguments are the run id, the program, the roster's gate count, the time limit
# and the greatest age. It changes nothing.
PASSED_RUN_PY='
import datetime, os, re, signal, subprocess, sys, time
run, program = sys.argv[1:3]
gates, bound, max_age = map(int, sys.argv[3:6])
deadline = time.monotonic() + bound
COMMAND = "python3 .claude/skills/corpus-management/tools/run_all_audits_parallel.py --shards 64"
OID = "([0-9a-f]{40}|[0-9a-f]{64})"
WORD = "([^\\s\"=]+)"
TEXT = "\"([^\"]*)\""
SUMMARY = (("orch", WORD), ("profile", WORD), ("repo", "([^\"=]+)"), ("sha", OID), ("origin_main", OID),
           ("command", TEXT), ("start", TEXT), ("end", TEXT), ("wall_s", "([0-9]+)"), ("exit", "([0-9]+)"),
           ("result", TEXT), ("host", WORD), ("via", WORD))
# The new form of the two answers: this line follows the summary, which ends with these fields,
# and in the verdict it follows LAST-LINE.
STARTED = "RUN started=yes"
STARTED_SUMMARY = SUMMARY + (("run_user", WORD), ("run_euid", "([0-9]+)"))
DETAIL = {"state": "done", "log": "complete", "failed": "-", "missing": "-", "infra": "no", "class": "merge"}
# The status and the end of the verdict on a good run the queue does not judge.
LEGACY_STATUS, LEGACY_END = 11, b" outcome=noresult reason=legacy-run\n"
# The hours from UTC of the time zones an earlier full run prints.
ZONES = {"EST": -5, "EDT": -4, "UTC": 0}

def refuse(reason):
    print(reason)
    sys.exit(1)

def call(command, what, failed="exited %d", legacy=False):
    # The command leads its own process group, which is stopped whole at the
    # limit, so a child that holds the pipe cannot hold the push.
    global status
    try:
        child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError as exc:
        refuse("%s cannot be run (%s)" % (what, exc.strerror or type(exc).__name__))
    try:
        out = child.communicate(timeout=max(0, deadline - time.monotonic()))[0]
    except subprocess.TimeoutExpired:
        refuse("%s gave no answer within the limit of %d seconds" % (what, bound))
    finally:
        if child.returncode is None:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait()
    status = child.returncode
    if status and not (legacy and status == LEGACY_STATUS and out.endswith(LEGACY_END)):
        refuse(what + " " + failed % status)
    # Only LF ends a line: the tested code chooses some of these bytes.
    return out.decode("ascii", "backslashreplace").split("\n")

def git(what, *args):
    lines = call(["git", "--no-replace-objects", *args], what, "cannot be read (git exited %d)")
    if len(lines) != 2 or lines[1] or not re.fullmatch(OID, lines[0].split("\t")[0]):
        refuse("%s is not one object" % what)
    return lines[0].split("\t")[0]

def fields(line, start, form, what):
    bare = re.sub("\"[^\"]*\"", "\"\"", line)
    for name, _ in form:
        found = len(re.findall("(?<![^ ])" + name + "=", bare))
        if found != 1:
            refuse("the %s has the field %s %d times, not once" % (what, name, found))
    match = re.fullmatch(start + " ".join(name + "=" + value for name, value in form), line)
    if match is None:
        refuse("the %s has another form" % what)
    return dict(zip((name for name, _ in form), match.groups()))

def need(what, got, expected):
    if got != expected:
        refuse("%s is %s, not %s" % (what, ascii(got), ascii(expected)))

if not re.fullmatch("[0-9]{8}T[0-9]{6}-[0-9a-f]{12}-[0-9a-f]{4}", run):
    refuse("the run id %s has another form" % ascii(run))
if not os.path.isabs(program) or not os.path.isfile(program):
    refuse("the program %s is missing" % ascii(program))

lines = call([program, "result", run], "the program (result)")
if lines[0] != "== summary.txt":
    refuse("the result has another form")
if lines[2:3] == ["== suite.log"]:
    form = SUMMARY
elif lines[2:4] == [STARTED, "== suite.log"]:
    form = STARTED_SUMMARY
else:
    refuse("the result has another form")
summary = fields(lines[1], "", form, "summary")
need("the profile", summary["profile"], "grc")
need("the exit status", summary["exit"], "0")
need("the result", summary["result"], "All %d audit gates passed." % gates)
need("the command", summary["command"], COMMAND)
sha = summary["sha"]
need("the start of the tested sha", sha[:12], run.split("-")[1])

lines = call([program, "verdict", run], "the program (verdict)", legacy=True)
if form is STARTED_SUMMARY:
    if lines[1:2] != [STARTED]:
        refuse("the verdict has another form")
    need("the status of a verdict with the line " + STARTED, status, LEGACY_STATUS)
    del lines[1]
if len(lines) != 4 or lines[3] or not lines[0].startswith("LAST-LINE ") \
        or not lines[1].startswith("DETAIL ") or not lines[2].startswith("RUNQ-VERDICT v1 "):
    refuse("the verdict has another form")
detail = fields(lines[1], "DETAIL ", tuple((name, "([^ ]+)") for name in DETAIL), "DETAIL line")
for name, value in DETAIL.items():
    need("the verdict field " + name, detail[name], value)
words = lines[2].split(" ")
for name, value in (("run", run), ("sha", sha), ("main", summary["origin_main"])):
    need("the %s the verdict names" % name, [w for w in words if w.startswith(name + "=")], [name + "=" + value])
need("the outcome of the verdict", [w for w in words if "outcome=" in w],
     ["outcome=noresult" if status else "outcome=pass"])

try:
    stamp, zone = summary["end"].rsplit(" ", 1)
    if not re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}", stamp):
        raise ValueError
    end = datetime.datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S").replace(
        tzinfo=datetime.timezone(datetime.timedelta(hours=ZONES[zone])))
except (KeyError, ValueError, OverflowError):
    refuse("the end time %s cannot be read" % ascii(summary["end"]))
age = (datetime.datetime.now(datetime.timezone.utc) - end).total_seconds()
if age < 0:
    refuse("the end time %s is in the future" % ascii(summary["end"]))
if age > max_age:
    refuse("the run ended %d seconds ago, more than %d" % (age, max_age))

# --no-replace-objects leaves grafts on; an empty graft file switches them off.
os.environ["GIT_GRAFT_FILE"] = "/dev/null"
# The addresses are not printed: one can hold a password.
fetches, pushes = (call(["git", "remote", "get-url", *args, "origin"], "the address of origin",
                        "cannot be read (git exited %d)") for args in ((), ("--push", "--all")))
if pushes != fetches:
    refuse("origin pushes to another address than the one it fetches from")
head = git("HEAD", "rev-parse", "--verify", "HEAD^{commit}")
main = git("refs/remotes/origin/main", "rev-parse", "--verify", "refs/remotes/origin/main^{commit}")
need("the origin/main the run was tested on", summary["origin_main"], main)
need("the origin/main the remote answers now",
     git("main at the remote", "ls-remote", "origin", "refs/heads/main"), main)
need("the merge base of origin/main and HEAD", git("the merge base", "merge-base", "--all", main, head), main)
need("the tree of the tested commit", git("the tree of the tested commit", "rev-parse", "--verify", sha + "^{tree}"),
     git("the tree of HEAD", "rev-parse", "--verify", head + "^{tree}"))
print("ACCEPTED " + run)
'

# Sets passed_run when the pass of the run GRC_PASSED_RUN names is accepted, and
# then leaves in runner_gates and fast_gates only the gates that still run.
# Otherwise it prints one line with the reason and changes nothing. Its status
# is captured inside an `if`, so an inherited errexit cannot end the guard.
select_passed_run() {
    local answer i number kept_numbers="" skipped_numbers=""
    local -a kept=()
    # The variable is for tests. Only the clone's own config file counts, and no
    # path is built in: an unset or unreadable setting names no program.
    local program="${GRC_PASSED_RUN_PROGRAM:-}"
    [ -n "${program}" ] || program="$(git config --local --get-all grc.passedRunProgram 2>/dev/null)" || program=""
    if [ -z "${GRC_PASSED_RUN:-}" ]; then
        answer="GRC_PASSED_RUN is not set"
    elif [ -n "${PRE_PUSH_GUARD_ALLOW_DIRTY:-}" ]; then
        answer="PRE_PUSH_GUARD_ALLOW_DIRTY is set, so the working tree may differ from the tested one"
    elif [ -n "${HEAD_REF:-}" ] && [ "${HEAD_REF}" != "HEAD" ]; then
        answer="HEAD_REF is not HEAD"
    elif [ -z "${program}" ]; then
        answer="git config grc.passedRunProgram names no program to ask"
    elif answer="$(python3 -I -c "${PASSED_RUN_PY}" "${GRC_PASSED_RUN}" "${program}" \
                "${roster_total}" "${PASSED_RUN_TIMEOUT}" "${PASSED_RUN_MAX_AGE}" 2>/dev/null)" \
            && [ "${answer}" = "ACCEPTED ${GRC_PASSED_RUN}" ]; then
        for i in "${!runner_gates[@]}"; do
            number="${runner_numbers[i]}"
            case " ${PASSED_RUN_RERUN_GATES[*]} " in
                *" ${number} "*) kept+=("${runner_gates[i]}"); kept_numbers+=" ${number}" ;;
                *) skipped_numbers+=" ${number}" ;;
            esac
        done
        if [ "${#kept[@]}" -eq "${#PASSED_RUN_RERUN_GATES[@]}" ]; then
            passed_run="${GRC_PASSED_RUN}"
            passed_skipped=$((roster_total - ${#kept[@]}))
            gates_shown="only those that run after an accepted pass"
            runner_gates=("${kept[@]}")
            [ "${fast_path}" -ne 1 ] || fast_gates=("${kept[@]}")
            echo "pre-push guard: PASSED RUN ACCEPTED: run ${passed_run} passed all ${roster_total} audit gates on this tree and this origin/main."
            echo "pre-push guard: gates that do not run here (${passed_skipped}):${skipped_numbers} 36"
            echo "pre-push guard: gates that run here all the same (${#kept[@]}):${kept_numbers}"
            return 0
        fi
        answer="PASSED_RUN_RERUN_GATES names a gate this checkout's roster does not have"
    fi
    answer="${answer//$'\n'/ }"
    echo "pre-push guard: no passed run is accepted (${answer:-the check of the run failed}); every gate of this path runs here."
}

# One fast-path step: run it and, on a non-zero status, report it and exit with
# that status. The status is captured inside an `if` that keeps it (not the
# negated `if !` form the capture note below warns of), so an inherited errexit
# cannot end the guard before the report.
fast_step() {
    local label="$1"
    shift
    local rc
    echo ""
    echo "=== pre-push guard fast path: ${label} ==="
    if "$@"; then rc=0; else rc=$?; fi
    if [ "${rc}" -ne 0 ]; then
        echo ""
        echo "pre-push guard FAILED at ${label} (rc=${rc}). Fix the artefact; do not push."
        exit "${rc}"
    fi
}

# One FULL-path audit gate, with the runner's advisory echo: as in
# .claude/skills/corpus-management/tools/run_all_audits.sh run_gate, the gate runs with a fresh per-gate
# GRC_RUNNER_ECHO_TOKEN (CSPRNG, /dev/urandom fallback, else empty and said
# so); on a pass its DUE-SOON lines are always shown, and its WARN and NOTE
# lines too when the gate opted in by printing the runner-echo marker line
# with this run's token (gates 6, 72, 106 and 113; the token is the part data
# cannot forge). A failing gate's output is printed in full before the guard
# exits with the gate's status. The status is captured inside an `if`, as in
# fast_step.
audit_gate_echo() {
    local prefix="$1"
    local label="$2"
    shift 2
    local out rc token marker advisory
    token="$(python3 -c 'import secrets; print(secrets.token_hex(16))' 2>/dev/null)"
    [[ "${token}" =~ ^[0-9a-f]{32}$ ]] || token="$(od -An -N16 -tx1 /dev/urandom 2>/dev/null | tr -d ' \n')"
    [[ "${token}" =~ ^[0-9a-f]{32}$ ]] || token=""
    printf '%-66s ... ' "${prefix}: ${label}"
    if out="$(GRC_RUNNER_ECHO_TOKEN="${token}" "$@" 2>&1)"; then rc=0; else rc=$?; fi
    if [ "${rc}" -ne 0 ]; then
        echo "FAIL (rc=${rc})"
        printf '%s\n' "${out}"
        echo ""
        echo "pre-push guard FAILED at ${label} (rc=${rc}). Fix the artefact; do not push."
        exit "${rc}"
    fi
    echo "OK"
    [ -n "${token}" ] || echo "      NOTE: no random source for the advisory-echo token; this gate's advisory WARN/NOTE lines are not shown"
    marker="runner-echo: .claude/skills/corpus-management/tools/run_all_audits.sh shows this gate's advisory lines on a pass"
    advisory='^DUE-SOON'
    if [ -n "${token}" ] \
        && printf '%s\n' "${out}" | grep -xF -- "${marker} ${token}" >/dev/null; then
        advisory='^(DUE-SOON|WARN|NOTE)'
    fi
    printf '%s\n' "${out}" | grep -E "${advisory}" | sed 's/^/      /' || true
}

# One FAST-path audit gate: like .claude/skills/corpus-management/tools/run_all_audits.sh, a passing
# gate's output stays hidden (its advisory lines are not echoed here; the
# header discloses that) and a
# failing gate's output is printed in full before the guard exits with the
# gate's status. The status is captured inside an `if`, as in fast_step.
audit_gate() {
    local prefix="$1"
    local label="$2"
    shift 2
    local out rc
    printf '%-66s ... ' "${prefix}: ${label}"
    if out="$("$@" 2>&1)"; then rc=0; else rc=$?; fi
    if [ "${rc}" -ne 0 ]; then
        echo "FAIL (rc=${rc})"
        printf '%s\n' "${out}"
        echo ""
        echo "pre-push guard FAILED at ${label} (rc=${rc}). Fix the artefact; do not push."
        exit "${rc}"
    fi
    echo "OK"
}

# Gate 36 whole, as REGRESSION_SHARD_COUNT parallel local shards (header,
# step 1b). shard_root and shard_dirs (indexed from 1) name the temporary
# directories, so a failure can keep and print them; shard_pids (indexed
# from 1) holds each running shard's pid, which is also its process group.
# extra_pid holds the pid (and process group) of the extra suite while step
# 1c runs it, and is empty otherwise; step 1c starts only once every shard
# has been waited for and shard_pids is cleared, so a signal then stops the
# extra suite alone, never a shard pid that has ended (and may be reused).
# extra_step is set from just before step 1c starts the extra suite until
# the signal trap is reset, so a signal in that span is handled as one
# during step 1c, whether or not extra_pid is set yet or still.
shard_root=""
shard_dirs=()
shard_pids=()
extra_pid=""
extra_step=""

# A failed local shard run: keep every checkout and log, print where they
# are, and exit with rc.
shard_fail() {
    local rc="$1" message="$2" i
    trap - INT TERM HUP
    echo ""
    echo "pre-push guard FAILED at gate 36 local shards (rc=${rc}): ${message}."
    if [ -n "${shard_root}" ]; then
        echo "The shard checkouts and logs are kept for inspection under ${shard_root}:"
        for i in "${!shard_dirs[@]}"; do
            echo "  shard ${i}: ${shard_dirs[i]} (checkout ${shard_dirs[i]}/${REPO_NAME}, log ${shard_dirs[i]}/shard.log)"
        done
        # What is left (the directory, its checkouts and any process still
        # using it), with no removal command while this run lasts; the next
        # push reports it again until it is removed.
        leftover_report left "${shard_root}"
    fi
    echo "Fix the artefact; do not push."
    exit "${rc}"
}

# INT, TERM or HUP during the shard step or step 1c (the trap
# run_gate36_shards sets): TERM every running process group (each shard's
# during step 1b, the extra suite's, extra_pid, alone during step 1c, or
# none once the extra suite has ended and been waited for), KILL
# any group still alive after REGRESSION_SHARD_STOP_GRACE seconds, wait for
# each, then keep and name every checkout and log and exit 128 + the signal
# number. Further signals are ignored while the groups are stopped.
shard_interrupted() {
    local name="$1" rc="$2" i alive deadline during stopping stopped
    local -a pids=()
    trap '' INT TERM HUP
    if [ -n "${extra_step}" ]; then
        # Step 1c runs the extra suite alone: every shard was waited for
        # and shard_pids cleared before it started. A signal that arrived
        # while it was being started was held until extra_pid was set, so
        # extra_pid is empty here only once the extra suite has ended and
        # been waited for.
        during="the gate 36 extra suite (step 1c)"
        if [ -n "${extra_pid}" ]; then
            pids[1]="${extra_pid}"
            stopping="stopping the extra suite's process group"
            stopped="the extra suite's process group was stopped and waited for"
        else
            stopping="the extra suite has already ended and been waited for"
            stopped="the extra suite had already ended and been waited for"
        fi
    else
        for i in "${!shard_pids[@]}"; do
            pids[i]="${shard_pids[i]}"
        done
        during="the gate 36 local shards"
        stopping="stopping every shard's process group"
        stopped="every shard's process group was stopped and waited for"
    fi
    echo ""
    echo "pre-push guard: SIG${name} received during ${during}; ${stopping}."
    for i in "${!pids[@]}"; do
        kill -TERM -- "-${pids[i]}" 2>/dev/null || kill -TERM "${pids[i]}" 2>/dev/null || true
    done
    deadline=$((SECONDS + REGRESSION_SHARD_STOP_GRACE))
    while :; do
        alive=""
        for i in "${!pids[@]}"; do
            if kill -0 -- "-${pids[i]}" 2>/dev/null; then
                alive="${alive:+${alive} }${i}"
            fi
        done
        [ -n "${alive}" ] || break
        if [ "${SECONDS}" -ge "${deadline}" ]; then
            if [ -n "${extra_pid}" ]; then
                echo "pre-push guard: the extra suite is still running ${REGRESSION_SHARD_STOP_GRACE}s after TERM; sending KILL."
            else
                echo "pre-push guard: shard(s) ${alive} still running ${REGRESSION_SHARD_STOP_GRACE}s after TERM; sending KILL."
            fi
            for i in ${alive}; do
                kill -KILL -- "-${pids[i]}" 2>/dev/null || true
            done
            break
        fi
        sleep 0.2
    done
    for i in "${!pids[@]}"; do
        wait "${pids[i]}" 2>/dev/null || true
    done
    shard_fail "${rc}" "interrupted by SIG${name}; ${stopped}"
}

# Step 1c's extra suite still running REGRESSION_EXTRA_SUITE_TIMEOUT
# seconds after it started: stop its process group as shard_interrupted
# does (TERM, then KILL after REGRESSION_SHARD_STOP_GRACE seconds, then a
# wait for its leader), keep and name every checkout and log, and exit
# 124, naming the timeout. Signals are ignored while the group is stopped.
extra_suite_timed_out() {
    local deadline
    trap '' INT TERM HUP
    echo ""
    echo "pre-push guard: the gate 36 extra suite (step 1c) is still running ${REGRESSION_EXTRA_SUITE_TIMEOUT}s after it started; stopping the extra suite's process group."
    kill -TERM -- "-${extra_pid}" 2>/dev/null || kill -TERM "${extra_pid}" 2>/dev/null || true
    deadline=$((SECONDS + REGRESSION_SHARD_STOP_GRACE))
    while kill -0 -- "-${extra_pid}" 2>/dev/null; do
        if [ "${SECONDS}" -ge "${deadline}" ]; then
            echo "pre-push guard: the extra suite is still running ${REGRESSION_SHARD_STOP_GRACE}s after TERM; sending KILL."
            kill -KILL -- "-${extra_pid}" 2>/dev/null || true
            break
        fi
        sleep 0.2
    done
    wait "${extra_pid}" 2>/dev/null || true
    shard_fail 124 "the extra suite (GRC_EXTRA_SUITE_ROOT) timed out: it was still running ${REGRESSION_EXTRA_SUITE_TIMEOUT}s after it started (step 1c time limit); the extra suite's process group was stopped and waited for"
}

# With the argument pages it runs the test classes of page_groups instead, one
# group in each checkout, without the reconcile and step 1c.
run_gate36_shards() {
    local kind="${1:-whole}"
    local -a group=()
    local count="${REGRESSION_SHARD_COUNT}" commit parent store i dir tree rc started
    local sibling ran verdict first_rc=0 failed="" reconcile_rc no_output="" out shown left
    local list_rc root_shown then_run remove_rc extra_deadline
    local extra_signal="" extra_signal_rc="" skipped skip_total=0 skip_shards=0
    local identity owner_start owner_ns owner_boot owner_machine admin
    local -a statuses=() faults=() pairs=() unremoved=()
    local shards="${count}" done_as="gate 36 passed as ${count} local shards"
    if [ -n "${passed_run}" ]; then
        # An accepted pass (select_passed_run), full path only: no shard runs. Step 1c is not
        # one of the audit gates, so it still runs when it is set, from one
        # checkout of the commit being pushed.
        echo ""
        echo "=== pre-push guard 1b/3: gate 36 NOT RUN here; run ${passed_run} is the proof ==="
        [ -n "${GRC_EXTRA_SUITE_ROOT+set}" ] || return 0
        count=1
        shards=0
        done_as="the extra suite passed (gate 36 itself did not run here)"
    fi
    trap 'shard_interrupted INT 130' INT
    trap 'shard_interrupted TERM 143' TERM
    trap 'shard_interrupted HUP 129' HUP
    if [ "${kind}" = pages ]; then
        count="${#page_groups[@]}"
        shards="${count}"
        done_as="the gate 36 test classes for pages passed as ${count} local shards"
        echo ""
        echo "=== pre-push guard fast path: the gate 36 test classes for pages, as ${count} parallel local shards, each in its own checkout of the commit being pushed ==="
    elif [ "${shards}" -gt 0 ]; then
        echo ""
        echo "=== pre-push guard 1b/3: linter regression suite (gate 36) whole, as ${count} parallel local shards, each in its own checkout of the commit being pushed ==="
    fi
    started=${SECONDS}
    if ! commit="$(git rev-parse --verify --quiet 'HEAD^{commit}')" || [ -z "${commit}" ]; then
        shard_fail 2 "HEAD cannot be read, so the commit being pushed cannot be checked out"
    fi
    if ! parent="$(cd "${REPO_ROOT}/.." && pwd -P)"; then
        shard_fail 2 "the directory holding this clone cannot be read, so its siblings cannot be linked"
    fi
    if ! shard_root="$(mktemp -d "${TMPDIR:-/tmp}/grc-gate36-shards.XXXXXX")" || [ -z "${shard_root}" ]; then
        shard_root=""
        shard_fail 2 "cannot create the temporary shard directory"
    fi
    # Its physical path, so each checkout's path is the one git registers.
    if ! dir="$(cd "${shard_root}" && pwd -P)" || [ -z "${dir}" ]; then
        shard_fail 2 "the temporary shard directory ${shard_root} cannot be resolved"
    fi
    shard_root="${dir}"
    # The guard-owner record: this guard's pid, this clone, and this guard's
    # start time, pid namespace, boot id and machine id (read from /proc and
    # /etc/machine-id, - when they cannot be read), NUL-separated, so a
    # later push's leftover report knows the directory is this clone's and
    # tells this run, while it lasts, from a finished one even after its pid
    # is reused or under another kernel.
    if ! identity="$(python3 -I -c "${LEFTOVER_PY}" identity "${REPO_NAME}" "$$")"; then
        identity="- - - -"
    fi
    read -r owner_start owner_ns owner_boot owner_machine <<< "${identity}"
    if ! printf '%s\0%s\0%s\0%s\0%s\0%s\0' "$$" "${REPO_ROOT}" "${owner_start:--}" "${owner_ns:--}" \
            "${owner_boot:--}" "${owner_machine:--}" > "${shard_root}/guard-owner"; then
        shard_fail 2 "cannot write ${shard_root}/guard-owner"
    fi
    # A relative GRC_STORE is read against the repository root, so it is made
    # absolute here to keep naming this clone's store from a shard checkout.
    # The value none is not a path (it says there is no store), so it is kept.
    store="${GRC_STORE:-}"
    if [ -n "${store}" ] && [ "${store}" != none ] && [ "${store#/}" = "${store}" ]; then
        store="${REPO_ROOT}/${store}"
    fi
    for ((i = 1; i <= count; i++)); do
        dir="${shard_root}/shard-${i}"
        tree="${dir}/${REPO_NAME}"
        shard_dirs[i]="${dir}"
        if ! mkdir "${dir}" || ! : > "${dir}/github-output"; then
            shard_fail 2 "cannot create ${dir}"
        fi
        if ! git worktree add --detach "${tree}" "${commit}" > "${dir}/worktree.log" 2>&1; then
            cat "${dir}/worktree.log"
            shard_fail 2 "git worktree add --detach of ${commit} into ${tree} failed"
        fi
        # The run record beside the checkout's git record
        # (<git common dir>/worktrees/<id>/grc-guard-owner): the guard-owner
        # fields, boot id and machine id among them, so that once the shard
        # directory is gone (a reboot, or a temporary-directory cleaner) a
        # later leftover report can prove that the run which registered the
        # checkout has ended. git worktree remove and prune delete it with
        # the record. Without it that report keeps the record INSPECT, so a
        # failure to write it is noted and the run goes on.
        if admin="$(unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_PREFIX
                    git -C "${tree}" rev-parse --absolute-git-dir 2>/dev/null)" \
                && [ -n "${admin}" ] && [ -d "${admin}" ] \
                && printf '%s\0%s\0%s\0%s\0%s\0%s\0' "$$" "${REPO_ROOT}" "${owner_start:--}" \
                    "${owner_ns:--}" "${owner_boot:--}" "${owner_machine:--}" \
                    > "${admin}/grc-guard-owner"; then
            :
        else
            echo "pre-push guard: NOTE: could not write the run record beside the git record of ${tree}; if this run's shard directory is removed before the checkout is, a later push cannot prove this run has ended, and reports that record as INSPECT." >&2
        fi
        for sibling in "${REGRESSION_SHARD_SIBLINGS[@]}"; do
            if [ -e "${parent}/${sibling}" ] || [ -L "${parent}/${sibling}" ]; then
                if ! ln -s "${parent}/${sibling}" "${dir}/${sibling}"; then
                    shard_fail 2 "cannot link ${dir}/${sibling} to ${parent}/${sibling}"
                fi
            fi
        done
    done
    # Each shard runs its own checkout's runner, from that checkout, with its
    # own GITHUB_OUTPUT file and log and stdin from /dev/null; Git's
    # repository variables are cleared so a git command in a test reads the
    # shard's checkout. Job control is on only while the shards start, so
    # each shard (a subshell that execs the runner) leads its own process
    # group, which the signal trap stops whole.
    set -m
    for ((i = 1; i <= shards; i++)); do
        (
            cd "${shard_dirs[i]}/${REPO_NAME}" || exit 2
            unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_PREFIX
            # --shard covers this skill's suite only and refuses an extra
            # suite root, so the shards run without it; step 1c runs that
            # suite on its own.
            unset GRC_EXTRA_SUITE_ROOT
            if [ -n "${store}" ]; then
                export GRC_STORE="${store}"
            fi
            if [ "${kind}" = pages ]; then
                cd .claude/skills/corpus-management || exit 2
                read -r -a group <<< "${page_groups[i]}"
                # -u keeps what a test prints before unittest's last line.
                exec python3 -u -B -c "${PAGE_TESTS_PY}" "${shard_dirs[i]}/github-output" "${group[@]}"
            fi
            export GITHUB_OUTPUT="${shard_dirs[i]}/github-output"
            exec python3 .claude/skills/corpus-management/tools/run-linter-regression.py --shard "${i}/${count}"
        ) < /dev/null > "${shard_dirs[i]}/shard.log" 2>&1 &
        shard_pids[i]=$!
    done
    set +m
    # Each exit status is read directly from wait, inside an `if` that keeps
    # it, so an inherited errexit cannot end the guard before the report.
    for ((i = 1; i <= shards; i++)); do
        if wait "${shard_pids[i]}"; then rc=0; else rc=$?; fi
        faults[i]=""
        if [ "${kind}" = pages ] && [ "${rc}" -eq 0 ]; then
            faults[i]="$(page_group_fault "${shard_dirs[i]}")"
            [ -z "${faults[i]}" ] || rc=2
        fi
        statuses[i]="${rc}"
        ran="$(grep -E '^Ran [0-9]+ tests? in ' "${shard_dirs[i]}/shard.log" | tail -n 1 || true)"
        verdict="$(grep -E '^(OK|FAILED)( \(.*\))?$' "${shard_dirs[i]}/shard.log" | tail -n 1 || true)"
        echo "gate 36 local shard ${i}/${count}: rc=${rc}; ${ran:-no Ran line}; ${verdict:-no result line} (log ${shard_dirs[i]}/shard.log)"
        # The skipped-test lines are a report: they decide no exit status.
        grep -a '^NOTE: skipped test' "${shard_dirs[i]}/shard.log" | sed 's/^/      /' || true
        skipped="$(sed -n -E 's/^NOTE: skipped tests: ([0-9]{1,9}) \(shard .*/\1/p' "${shard_dirs[i]}/shard.log" | tail -n 1 || true)"
        if [ -n "${skipped}" ]; then
            skip_total=$((skip_total + 10#${skipped}))
            skip_shards=$((skip_shards + 1))
        fi
        if [ "${rc}" -ne 0 ]; then
            failed="${failed:+${failed}, }${i}"
            [ "${first_rc}" -ne 0 ] || first_rc="${rc}"
        elif [ "${kind}" = whole ] && [ ! -s "${shard_dirs[i]}/github-output" ]; then
            no_output="${no_output:+${no_output}, }${i}"
        fi
    done
    shard_pids=()
    [ "${kind}" = pages ] || [ "${shards}" -eq 0 ] || echo "gate 36 skipped tests: ${skip_total} (${skip_shards} of ${count} shards reporting)"
    for ((i = 1; i <= shards; i++)); do
        if [ "${statuses[i]}" -ne 0 ]; then
            echo ""
            echo "--- gate 36 local shard ${i}/${count} failed (rc=${statuses[i]}); the last 60 lines of ${shard_dirs[i]}/shard.log:"
            tail -n 60 "${shard_dirs[i]}/shard.log"
            if [ "${kind}" = pages ]; then
                echo "--- its classes: ${page_groups[i]}; its failures:"
                [ -z "${faults[i]}" ] || { echo "${faults[i]}"; continue; }
                grep -aE '^(FAIL|ERROR): ' "${shard_dirs[i]}/shard.log" || echo "(none reported: the run ended early)"
            fi
        fi
        pairs+=("${statuses[i]}" "${shard_dirs[i]}/github-output")
    done
    # A shard that exited 0 must have written its step outputs; without them
    # the reconcile has nothing of that shard to check, so it is not run.
    if [ -z "${failed}" ] && [ -n "${no_output}" ]; then
        shard_fail 2 "shard(s) ${no_output} of ${count} exited 0 but wrote no step outputs (GITHUB_OUTPUT file missing or empty), so the reconcile was not run"
    fi
    if [ "${kind}" = pages ] && [ -n "${failed}" ]; then
        shard_fail "${first_rc}" "shard(s) ${failed} of ${count} failed; the failing test classes are named above"
    fi
    if [ "${kind}" = whole ] && [ "${shards}" -gt 0 ]; then
        # The reconcile reads .claude/skills/corpus-management/tests/ from the first shard's checkout (the commit
        # being pushed), with that checkout's own tool.
        echo ""
        echo "gate 36 local shard reconcile (.claude/skills/corpus-management/tools/reconcile-regression-shards.py --shard-outputs ${count}):"
        if (cd "${shard_dirs[1]}/${REPO_NAME}" \
                && exec python3 .claude/skills/corpus-management/tools/reconcile-regression-shards.py --shard-outputs "${count}" "${pairs[@]}") \
                > "${shard_root}/reconcile.log" 2>&1; then
            reconcile_rc=0
        else
            reconcile_rc=$?
        fi
        sed 's/^/      /' "${shard_root}/reconcile.log"
        if [ -n "${failed}" ]; then
            shard_fail "${first_rc}" "shard(s) ${failed} of ${count} failed (reconcile rc=${reconcile_rc})"
        fi
        if [ "${reconcile_rc}" -ne 0 ]; then
            shard_fail "${reconcile_rc}" "the shard reconcile failed (rc=${reconcile_rc})"
        fi
    fi
    # Step 1c (header): the optional extra suite, once the shards and their
    # reconcile passed, as its own step, from the first shard's checkout
    # (the commit being pushed), in its own process group, tracked in
    # extra_pid, which the signal trap stops alone. A set but empty value
    # still runs it, so the runner's refusal of that value fails the push.
    # GRC_GUARD_CLONE_ROOT names this clone, since the runner's own
    # repository is then the shard checkout.
    if [ "${kind}" = whole ] && [ -n "${GRC_EXTRA_SUITE_ROOT+set}" ]; then
        echo ""
        echo "=== pre-push guard 1c/3: the extra suite GRC_EXTRA_SUITE_ROOT names, as its own step (run-linter-regression.py --extra-suite), from the first shard's checkout of the commit being pushed ==="
        # Every shard was waited for above; no shard pid is signalled from
        # here on, and a signal is handled as one during step 1c
        # (extra_step). While the extra suite is being started, INT, TERM
        # and HUP are only recorded (the first of them), so none is acted
        # on before extra_pid names the new process group; a recorded one
        # is acted on as soon as it does. The subshell starts with each
        # of them at the disposition the guard inherited, as before: bash
        # resets a trapped signal in a subshell.
        shard_pids=()
        extra_step=1
        trap '[ -n "${extra_signal}" ] || { extra_signal=INT; extra_signal_rc=130; }' INT
        trap '[ -n "${extra_signal}" ] || { extra_signal=TERM; extra_signal_rc=143; }' TERM
        trap '[ -n "${extra_signal}" ] || { extra_signal=HUP; extra_signal_rc=129; }' HUP
        set -m
        (
            cd "${shard_dirs[1]}/${REPO_NAME}" || exit 2
            unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_PREFIX
            if [ -n "${store}" ]; then
                export GRC_STORE="${store}"
            fi
            export GRC_GUARD_CLONE_ROOT="${REPO_ROOT}"
            exec python3 .claude/skills/corpus-management/tools/run-linter-regression.py --extra-suite
        ) < /dev/null > "${shard_root}/extra-suite.log" 2>&1 &
        extra_pid=$!
        set +m
        trap 'shard_interrupted INT 130' INT
        trap 'shard_interrupted TERM 143' TERM
        trap 'shard_interrupted HUP 129' HUP
        if [ -n "${extra_signal}" ]; then
            shard_interrupted "${extra_signal}" "${extra_signal_rc}"
        fi
        # A bounded wait: poll the extra suite's leader once a second and
        # stop its group once REGRESSION_EXTRA_SUITE_TIMEOUT seconds have
        # passed; then read its exit status from wait, as before. Each
        # pause is a background sleep waited for with the wait builtin,
        # which a trapped INT, TERM or HUP interrupts at once (bash can
        # leave an INT trap unrun when a foreground command that did not
        # die of SIGINT was running as it arrived).
        extra_deadline=$((SECONDS + REGRESSION_EXTRA_SUITE_TIMEOUT))
        while kill -0 "${extra_pid}" 2>/dev/null; do
            if [ "${SECONDS}" -ge "${extra_deadline}" ]; then
                extra_suite_timed_out
            fi
            sleep 1 &
            wait "$!" 2>/dev/null || true
        done
        if wait "${extra_pid}"; then rc=0; else rc=$?; fi
        extra_pid=""
        ran="$(grep -E '^Ran [0-9]+ tests? in ' "${shard_root}/extra-suite.log" | tail -n 1 || true)"
        verdict="$(grep -E '^(OK|FAILED)( \(.*\))?$' "${shard_root}/extra-suite.log" | tail -n 1 || true)"
        echo "gate 36 extra suite: rc=${rc}; ${ran:-no Ran line}; ${verdict:-no result line} (log ${shard_root}/extra-suite.log)"
        grep -a '^NOTE: skipped test' "${shard_root}/extra-suite.log" | sed 's/^/      /' || true
        if [ "${rc}" -ne 0 ]; then
            echo ""
            echo "--- gate 36 extra suite failed (rc=${rc}); the last 60 lines of ${shard_root}/extra-suite.log:"
            tail -n 60 "${shard_root}/extra-suite.log"
            shard_fail "${rc}" "the extra suite (GRC_EXTRA_SUITE_ROOT) failed (rc=${rc})"
        fi
    fi
    trap - INT TERM HUP
    # A passing run removes every temporary checkout, then the shard
    # directory. rmtree removes the sibling links as links and never follows
    # them, and it runs only on a real directory named grc-gate36-shards.*.
    # A failed rmtree is reported as one line (its exit status, then the
    # exception type and message, or a fallback text when the removal ended
    # without a message, for example by a signal), not as a traceback. That
    # line and the WARNING after it name the shard directory bash-quoted
    # with printf %q, so neither is split by a newline or CR in its path.
    for ((i = 1; i <= count; i++)); do
        tree="${shard_dirs[i]}/${REPO_NAME}"
        if out="$(git worktree remove --force "${tree}" 2>&1)"; then
            :
        else
            rc=$?
            unremoved+=("${tree}")
            echo "pre-push guard: WARNING: git worktree remove --force failed (rc=${rc}) for the shard checkout ${tree}: ${out//$'\n'/ }" >&2
        fi
    done
    printf -v root_shown '%q' "${shard_root}"
    case "${shard_root##*/}" in
        grc-gate36-shards.?*)
            if [ -d "${shard_root}" ] && [ ! -L "${shard_root}" ]; then
                if out="$(python3 -I -c $'import shutil, sys\ntry:\n    shutil.rmtree(sys.argv[1])\nexcept Exception as error:\n    sys.exit("%s: %s" % (type(error).__name__, error))' "${shard_root}" 2>&1)"; then
                    rc=0
                else
                    remove_rc=$?
                    rc=1
                    out="${out//$'\n'/ }"
                    echo "pre-push guard: removing the shard directory ${root_shown} failed (rc=${remove_rc}): ${out:-the removal process printed no message}" >&2
                fi
            else
                rc=1
            fi
            ;;
        *) rc=1 ;;
    esac
    if [ "${rc}" -ne 0 ]; then
        echo "pre-push guard: WARNING: could not remove the shard directory ${root_shown}." >&2
    fi
    if [ "${#unremoved[@]}" -gt 0 ]; then
        # Report only, for this run's own checkouts: no repository-wide git
        # command that changes anything runs here, since git worktree prune
        # would also clear the stale registrations of another live run or
        # another checkout of this repository. The one repository-wide git
        # command is the read-only git worktree list --porcelain; its exit
        # status is kept, so a listing that fails is reported as such, never
        # as a registration that is gone. Each checkout git could not remove
        # is named alone, with what is left of it, the shard directory to
        # remove while its directory is left, and, unless the listing shows
        # its registration gone, the command for it alone, to run in this
        # clone.
        if out="$(git worktree list --porcelain 2>/dev/null)"; then list_rc=0; else list_rc=$?; fi
        for tree in "${unremoved[@]}"; do
            printf -v shown '%q' "${tree}"
            if [ -e "${tree}" ] || [ -L "${tree}" ]; then
                left="its directory is left"
                then_run="Remove the shard directory ${root_shown} once nothing uses it; once its directory is gone, run in this clone:"
            else
                left="its directory is gone"
                then_run="Run in this clone:"
            fi
            if [ "${list_rc}" -ne 0 ]; then
                echo "pre-push guard: WARNING: the shard checkout ${tree} was not removed by git worktree remove; ${left} and its registration state could not be read (git worktree list failed, rc=${list_rc}), so it may still be registered. ${then_run} git worktree remove --force -- ${shown}" >&2
            elif [[ $'\n'"${out}"$'\n' == *$'\n'"worktree ${tree}"$'\n'* ]]; then
                echo "pre-push guard: WARNING: the shard checkout ${tree} was not removed by git worktree remove; ${left} and it is still registered. ${then_run} git worktree remove --force -- ${shown}" >&2
            elif [ "${left}" = "its directory is left" ]; then
                echo "pre-push guard: WARNING: the shard checkout ${tree} was not removed by git worktree remove; ${left} and its registration is no longer listed by git worktree list. Remove the shard directory ${root_shown} once nothing uses it." >&2
            else
                echo "pre-push guard: WARNING: the shard checkout ${tree} was not removed by git worktree remove; ${left} and its registration is no longer listed by git worktree list." >&2
            fi
        done
        echo "pre-push guard: ${done_as} in $((SECONDS - started))s; ${#unremoved[@]} of ${count} shard checkouts could not be removed by git worktree remove."
        return 0
    fi
    echo "pre-push guard: ${done_as} in $((SECONDS - started))s; the shard checkouts were removed."
}

# Step 1d (header). A run in which no test was skipped ends with a plain "OK";
# unittest adds the number of skipped tests to that line.
run_reference_tests() {
    local ref="${GRC_REF_PATH:-${REPO_ROOT}/../grc_library_ref}" out rc
    echo ""
    echo "=== pre-push guard 1d/3: the tests of test_web_draft.py that need the reference library ==="
    if [ ! -d "${ref}" ]; then
        echo "pre-push guard: REFUSING to push: there is no reference library at ${ref}, so the tests that need it cannot run; set GRC_REF_PATH or put one beside this checkout."
        exit 4
    fi
    if out="$(GRC_REF_PATH="${ref}" python3 -B .claude/skills/corpus-management/tests/test_web_draft.py \
                "${REFERENCE_TEST_CLASSES[@]}" 2>&1)"; then rc=0; else rc=$?; fi
    if [ "${rc}" -ne 0 ]; then
        printf '%s\n' "${out}"
        echo ""
        echo "pre-push guard FAILED at the reference library tests (rc=${rc}). Fix the artefact; do not push."
        exit "${rc}"
    fi
    if [ "${out##*$'\n'}" != OK ]; then
        echo "pre-push guard: REFUSING to push: not every test that needs the reference library ran and passed (last line: ${out##*$'\n'})."
        exit 4
    fi
    echo "pre-push guard: the reference library tests passed, none skipped."
}

select_passed_run
# No later step, gate or test sees them.
unset GRC_PASSED_RUN GRC_PASSED_RUN_PROGRAM
if [ "${fast_path}" -eq 1 ]; then
    if [ "${fast_kind}" = pages ] && [ -n "${passed_run}" ]; then
        echo "=== pre-push guard FAST PATH: pages-only change, and run ${passed_run} is the proof of the linter regression suite (gate 36), so the test classes in ${PAGE_TESTS_LIST} do not run here; of that suite only the tests that need the reference library (step 1d) run. Changed paths (${#changed_paths[@]}): ${changed_paths[*]} ==="
    elif [ "${fast_kind}" = pages ]; then
        echo "=== pre-push guard FAST PATH: pages-only change, so of the linter regression suite (gate 36) only the test classes in ${PAGE_TESTS_LIST} run here; the full suite still runs before merge. Changed paths (${#changed_paths[@]}): ${changed_paths[*]} ==="
    else
        echo "=== pre-push guard FAST PATH: every changed path is site-only, so .claude/skills/corpus-management/tools/run_all_audits.sh runs here without the linter regression suite (gate 36), which is left to the local-quality run; the full suite still runs before merge. Changed paths (${#changed_paths[@]}): ${changed_paths[*]} ==="
    fi
    # One line for each other step this path leaves out.
    if [ -n "${passed_run}" ]; then
        echo "pre-push guard fast path: step 1, ${passed_skipped} of ${roster_total} audit gates NOT RUN here (gate 36 among them, numbers above); run ${passed_run} is the proof."
        [ "${fast_kind}" = pages ] || echo "pre-push guard fast path: step 1d NOT RUN here; test_web_draft.py runs whole instead, and its tests that need the reference library may skip."
    fi
    [ -z "${GRC_EXTRA_SUITE_ROOT+set}" ] || echo "pre-push guard fast path: step 1c NOT RUN here; the extra suite GRC_EXTRA_SUITE_ROOT names runs on the full path only."
    fast_step "run-pr-time-checks.sh (delta + history-aware gates)" .claude/skills/corpus-management/tools/run-pr-time-checks.sh
    echo ""
    echo "=== pre-push guard fast path: ${#fast_gates[@]} .claude/skills/corpus-management/tools/run_all_audits.sh gates (${gates_shown:-all but gate 36}) ==="
    gates_started=${SECONDS}
    for key in "${fast_gates[@]}"; do
        # The command's plain tokens split into an array at single spaces, with
        # no pathname expansion, and run as that array.
        read -r -a gate_words <<< "${key#*|}"
        audit_gate "pre-push guard fast path gate" "${key%%|*}" python3 "${gate_words[@]}"
    done
    echo "pre-push guard fast path: ${#fast_gates[@]} runner gates passed in $((SECONDS - gates_started))s."
    if [ "${fast_kind}" = site ]; then
        fast_step "palette gate (.web/site-card/check_palette.py, with .web/build.py's arguments)" \
            python3 -I .web/site-card/check_palette.py --site grclibrary --palettes .web/baseline/palettes.css
    fi
    fast_step ".web/build.py --check (web-generator health, from HEAD)" python3 .web/build.py --check
    if [ "${fast_kind}" = pages ] && [ -n "${passed_run}" ]; then
        # The pass covers the whole of gate 36, the listed classes included.
        run_reference_tests
    elif [ "${fast_kind}" = pages ]; then
        run_gate36_shards pages
    else
        fast_step ".claude/skills/corpus-management/tests/test_web_draft.py (web draft tests)" python3 -B .claude/skills/corpus-management/tests/test_web_draft.py
    fi
else
    echo "pre-push-guard: running the full guard (${full_reason})."

    # Every runner gate but gate 36, in runner order, by the runner's own
    # name and command (the same reading the fast path uses), each with
    # the runner's advisory echo (audit_gate_echo, as run_gate echoes);
    # then gate 36 whole, as local shards (step 1b).
    echo "=== pre-push guard 1/3: .claude/skills/corpus-management/tools/run_all_audits.sh gates (${gates_shown:-all but the linter regression suite, gate 36, which runs next as local shards}) ==="
    gates_started=${SECONDS}
    for key in "${runner_gates[@]}"; do
        read -r -a gate_words <<< "${key#*|}"
        audit_gate_echo "pre-push guard gate" "${key%%|*}" python3 "${gate_words[@]}"
    done
    echo "pre-push guard: ${#runner_gates[@]} runner gates passed in $((SECONDS - gates_started))s."
    run_gate36_shards
    [ -z "${passed_run}" ] || run_reference_tests

    echo ""
    echo "=== pre-push guard 2/3: run-pr-time-checks.sh (delta + history-aware gates) ==="
    .claude/skills/corpus-management/tools/run-pr-time-checks.sh
    rc=$?
    if [ "${rc}" -ne 0 ]; then
        echo ""
        echo "pre-push guard FAILED at run-pr-time-checks.sh (rc=${rc}). Fix the artefact; do not push."
        exit "${rc}"
    fi

    if [ -f .web/build.py ]; then
        echo ""
        echo "=== pre-push guard 3/3: .web/build.py --check (web-generator health, from HEAD) ==="
        python3 .web/build.py --check
        rc=$?
        if [ "${rc}" -ne 0 ]; then
            echo ""
            echo "pre-push guard FAILED at .web/build.py --check (rc=${rc}). Fix the generator or templates; do not push."
            exit "${rc}"
        fi
    else
        echo ""
        echo "=== pre-push guard 3/3: .web/build.py --check SKIPPED (.web/build.py absent; not applicable here) ==="
    fi
fi

# Advisory, never blocking: reference-acquisition manifest drift. The manifest
# lists every trusted-bucket entry in the reference folder, and its --check is not a CI
# gate (CI has no reference base), so a reference ingest leaves it stale until someone
# regenerates it. Failing here would force an unrelated PR to carry the regeneration, so the
# drift is reported, not blocked. With the sibling absent the check no-ops (exit 0, saying it did
# not check) only when no repository-redirecting git variable is set, git reads this checkout's own
# repository and the raw origin read is one clean line that the generator positively places as a
# non-maintainer origin (an https, http or ssh URL or a user@host:owner/repo form) and a second
# origin read with every GIT_ variable removed agrees (the generator's docstring gives the rule); anywhere else it exits 4 (cannot evaluate),
# which the could-not-run advisory below reports without blocking. Known residuals (the
# generator's docstring lists them in full): git configuration that the generator's two origin
# reads share (the repository's own config, the HOME and XDG global files, the
# system file), such as a url.<base>.insteadOf rewrite or a remote.origin.url, that makes the
# printed origin of a maintainer clone a fork URL still takes the no-op, as do the repository
# layouts lint_common.require_own_git_dir lists as its own residuals. Configuration supplied
# through GIT_ variables (GIT_CONFIG_COUNT and its pairs, GIT_CONFIG_PARAMETERS from git -c,
# GIT_CONFIG_GLOBAL, GIT_CONFIG_SYSTEM, GIT_CONFIG_NOSYSTEM, and safe.directory supplied that
# way) reaches only the generator's first read, since the second runs with no GIT_ variable, so a
# difference it makes to the origin makes the two reads disagree and gives exit 4.
# On a maintainer push (origin jposluns/grc_library or jposluns/grc_library_new) the sibling
# is never absent here: the
# reference check near the top refuses that push first (exit 4).
echo ""
echo "=== pre-push guard advisory: build-reference-manifest.py --check (reference manifest vs the reference base; does not block) ==="
# The status is captured inside an `if`, so an inherited errexit (SHELLOPTS) cannot end the guard
# here; drift is reported only for exit 1 together with the generator's DRIFT line (exit 1 alone
# could also be an interpreter-level failure).
if manifest_out=$(python3 .claude/skills/corpus-management/tools/build-reference-manifest.py --check 2>&1); then rc=0; else rc=$?; fi
printf '%s\n' "${manifest_out}"
if [ "${rc}" -eq 1 ] && [[ "${manifest_out}" == *"--check: DRIFT"* ]]; then
    echo "pre-push guard ADVISORY: .claude/skills/corpus-management/registers/reference-acquisition-manifest.md has drifted from the reference base. Not blocking this push; regenerate it (python3 .claude/skills/corpus-management/tools/build-reference-manifest.py) in its own PR next."
elif [ "${rc}" -ne 0 ]; then
    echo "pre-push guard ADVISORY: the reference-manifest check could not run (rc=${rc}; see its message above). Not blocking this push."
fi

echo ""
if [ -n "${passed_run}" ]; then
    echo "pre-push guard: ${passed_skipped} of ${roster_total} audit gates did not run here; the proof of their pass is run ${passed_run}."
fi
if [ "${fast_path}" -eq 1 ]; then
    echo "=== pre-push guard PASS (FAST PATH, ${fast_kind}-only change, ${SECONDS}s): the ${fast_kind} checks are green. Safe to push; the full suite runs before merge. ==="
else
    echo "=== pre-push guard PASS: all applicable checks green. Safe to push. ==="
fi
exit 0
