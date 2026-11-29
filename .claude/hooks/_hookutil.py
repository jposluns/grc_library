"""Shared helpers for the PreToolUse Bash hooks. Not a hook itself.

The heredoc-stripping code lives here rather than in each hook, so the hooks that need it share
one implementation and one set of fixtures instead of duplicated copies that can drift apart.
"""

from __future__ import annotations

import os
import re
import shlex

# A heredoc INTRODUCER. Three angle brackets is a herestring, not a heredoc, and `a << b` is a
# shift: both are meant to be excluded by rejecting a bracket on either side of the pair and
# requiring a shell-word tag. A bracket before the pair matters: without that check the
# pattern matched the last two brackets of `<<< word`. The exclusion is still textual: a
# shift by a name, or `<<` in quotes or a comment, can match. Such a match with no
# terminator line is unreadable (UnreadableCommand), and each consumer decides whether that
# command can matter to it.
_HEREDOC = re.compile(r"(?<!<)<<-?(?!<)\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")

# Command words whose heredoc BODY is a program rather than data. Stripping one of those hides
# real commands: an interpreter or a remote shell EXECUTES what sits between the markers, and the
# guards demonstrably caught mutating version-control commands inside exactly that shape before
# the strip was introduced.
SHELL_INTERPRETERS = {
    "bash", "sh", "zsh", "dash", "ksh", "csh", "tcsh", "fish",
    "ssh", "sudo", "doas", "su", "docker", "podman", "kubectl", "nsenter", "chroot",
    "env", "nohup", "timeout", "xargs", "eval", "script",
}

# A body handed to a NON-shell interpreter is a program in another language, so scanning it for
# shell commands is a category error: the text of a shell command inside a python string is not a
# shell command. Such a body is stripped when its delimiter is quoted and no reading of its
# line's command word (command_words, which reads the first command of the line) is in
# SHELL_INTERPRETERS; it is kept when the delimiter is unquoted, since its substitutions run
# (property 2 of strip_heredocs), and when a shell is that word (``bash -c true; python3
# <<'EOF'`` keeps its body). What the hooks do not see in such a body (a subprocess it runs):
# row B10 of the table in the command-text hooks guide. Discovered as a FALSE CATCH the same day the
# interpreter rule was added, when a python heredoc containing a guard's own error strings tripped
# the guard.
NON_SHELL_INTERPRETERS = {"python", "python2", "python3", "perl", "ruby", "node", "php"}

INTERPRETERS = SHELL_INTERPRETERS | NON_SHELL_INTERPRETERS

# Wrapper words that PRECEDE the real command word and must be skipped to find it.
WRAPPERS = {"sudo", "doas", "env", "nohup", "command", "exec", "time", "timeout", "stdbuf",
            "nice", "ionice", "setsid", "script", "xargs"}

# The wrapper options that take a VALUE, per wrapper: the short option letters, and the long
# option names that take the next word when no = is given. A short letter takes the rest of
# its word when text follows it (-uroot, -s9), and else the next word, also at the end of a
# cluster (-Eu root). So `timeout -s KILL 5 cmd`, `sudo -u root cmd`, `env -C /dir cmd` and
# `nice -n 5 cmd` reach cmd. The sudo, xargs, stdbuf and ionice sets are the ones
# block-stdin-interpreter.py reads (SUDO_SHORT_OPTIONS, SUDO_LONG_OPTIONS,
# XARGS_ARGUMENT_CHARS, XARGS_LONG_ARGUMENTS, RUNNER_OPTIONS); sudo's -h is read as taking
# the next word, as that hook reads it outside its strict mode. The others follow each
# program's manual: env -u/-C, exec -a, GNU time -f/-o, timeout -k/-s, nice -n, doas -a/-C/-u
# and util-linux script -B/-c/-E/-I/-O/-m/-o/-T. A `--` word ends a wrapper's options, so
# the word after it is the program even when it starts with - (`env -- -tools/bash` runs
# -tools/bash, whose name is bash). A bare `time` as the first word is bash's time
# keyword, not a program: bash reads one -p and then one `--` as its options and runs the
# next word as the program even when it starts with - (`time -x/bash` runs -x/bash, and
# `time -f x cmd` runs -f), so that word is the command word (_after_time_keyword);
# command_indices also keeps the reading of GNU time's -f and -o, and the earlier one.
# nohup, command, setsid and the other options not listed take no value. What this table
# does not read: row B11 of the table in the command-text hooks guide.
WRAPPER_VALUE_OPTIONS = {
    "sudo": ("aCcDghpRrTtUu", frozenset((
        "auth-type", "close-from", "login-class", "chdir", "group", "host", "prompt",
        "chroot", "role", "command-timeout", "type", "other-user", "user"))),
    "doas": ("aCu", frozenset()),
    "env": ("Cu", frozenset(("chdir", "unset"))),
    "exec": ("a", frozenset()),
    "time": ("fo", frozenset(("format", "output"))),
    "timeout": ("ks", frozenset(("kill-after", "signal"))),
    "stdbuf": ("eio", frozenset(("error", "input", "output"))),
    "nice": ("n", frozenset(("adjustment",))),
    "ionice": ("cnPpu", frozenset(("class", "classdata", "pgid", "pid", "uid"))),
    "script": ("BcEImOoT", frozenset((
        "command", "echo", "log-in", "log-io", "log-out", "log-timing", "logging-format",
        "output-limit"))),
    "xargs": ("adEILnPs", frozenset((
        "arg-file", "delimiter", "max-args", "max-chars", "max-procs", "process-slot-var"))),
}


def _after_wrapper(tokens: list[str], i: int, wrapper: str, values: bool) -> int:
    """The index of the first word after a wrapper's options and numeric durations.

    Every word that starts with - and every numeric duration (digits and dots, with an
    optional s, m, h or d) is skipped. With values=True each option in WRAPPER_VALUE_OPTIONS
    also skips the value it takes, and a `--` word ends the options, so the next word is
    returned even when it starts with - (as in `env -- -tools/bash`); with values=False
    no option takes a value and `--` is skipped like any option, which is the earlier
    reading (it read `timeout -s KILL 5 cmd` as starting with KILL).
    """
    shorts, longs = WRAPPER_VALUE_OPTIONS.get(wrapper, ("", frozenset())) if values \
        else ("", frozenset())
    while i < len(tokens):
        tok = tokens[i]
        if values and tok == "--":
            return i + 1                                    # the end of the options
        if tok.startswith("--"):
            name, equals, _value = tok[2:].partition("=")
            i += 2 if name in longs and not equals else 1
            continue
        if tok.startswith("-"):
            step = 1
            for k in range(1, len(tok)):
                if tok[k] in shorts:
                    if k == len(tok) - 1:
                        step = 2                            # its value is the next word
                    break                                   # else the rest is its value
            i += step
            continue
        if re.fullmatch(r"[\d.]+[smhd]?", tok):
            i += 1
            continue
        break
    return i


def _after_time_keyword(tokens: list[str], i: int) -> int:
    """The index of the program word after bash's time keyword, whose words start at i.

    bash takes one -p and then one `--` there; the next word is the program even when it
    starts with - (bash -c 'time -zzq' says `-zzq: command not found`), and a second -p
    is that program too."""
    if i < len(tokens) and tokens[i] == "-p":
        i += 1
    if i < len(tokens) and tokens[i] == "--":
        i += 1
    return i


def command_index(tokens: list[str], values: bool = True, keyword: bool = True) -> int:
    """The index of the effective command word in tokens; when there is none, an index of
    len(tokens) or more (a wrapper option that takes a value, at the end of the tokens,
    steps past the end: ``sudo --user`` and ``sudo -u`` give 3), so a caller tests
    i < len(tokens).

    Leading assignments, wrapper words and their options are skipped. values=True reads the
    values wrapper options take (WRAPPER_VALUE_OPTIONS) and, with keyword=True, reads a
    bare first word `time` as bash's time keyword (_after_time_keyword); keyword=False
    reads it as GNU time. values=False is the earlier reading.
    """
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if values and keyword and i == 0 and tok == "time":
            i = _after_time_keyword(tokens, 1)
            if i < len(tokens) and tokens[i].startswith("-"):
                return i                                    # a dash-led program
            continue
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", tok):
            i += 1
            continue
        base = os.path.basename(tok)
        if base in WRAPPERS:
            i = _after_wrapper(tokens, i + 1, base, values)
            continue
        return i
    return i


def command_indices(tokens: list[str]) -> list[int]:
    """The command-word indices of every reading, sorted: values read (with `time` read as
    bash's keyword, and as GNU time), and the earlier one.

    A consumer that checks every index here sees each command the earlier reading saw, so
    reading option values adds what it reaches and takes nothing away.
    """
    return sorted({command_index(tokens, True), command_index(tokens, True, False),
                   command_index(tokens, False)})


def _line_tokens(line: str) -> list[str]:
    try:
        return shlex.split(line, comments=False)
    except ValueError:
        return line.split()


def command_word(line: str) -> str:
    """The effective command word of a line, skipping assignments, wrappers and their arguments.

    A wrapper option's value is skipped with it (WRAPPER_VALUE_OPTIONS), so `sudo -u root
    bash` is bash and `timeout -s KILL 5 cmd` is cmd, not KILL; after `--` the next word is
    the program even when it starts with -, so `env -- -tools/bash` is bash; after bash's
    time keyword the next word is the program, so `time -x/bash` is bash.
    """
    tokens = _line_tokens(line)
    i = command_index(tokens, True)
    return os.path.basename(tokens[i]) if i < len(tokens) else ""


def command_words(line: str) -> set[str]:
    """The command word of a line under every reading of command_indices."""
    tokens = _line_tokens(line)
    return {os.path.basename(tokens[i]) for i in command_indices(tokens) if i < len(tokens)}


def _earlier_words(line: str) -> set[str]:
    """The command word of a line under the earlier reading only (command_index, values
    False): the reading that decided which heredoc bodies were kept before wrapper option values were read."""
    tokens = _line_tokens(line)
    i = command_index(tokens, False)
    return {os.path.basename(tokens[i])} if i < len(tokens) else set()


class UnreadableCommand(Exception):
    """strip_heredocs cannot read the command with certainty, and each consumer decides.

    Raised when a heredoc introducer has no terminator line. The introducer may be real, so
    the rest of the command is its unclosed body, or false (inside quotes or a comment), so
    bash reads no heredoc there and a later quoted body is still data. The text alone does
    not tell the two apart, and each reading hides something the other shows, so neither is
    chosen. What the bulk-add hook (block-bulk-git-add.py) does with it: row B7 of the
    table in the command-text hooks guide. Deliberately not a ValueError, so no tokeniser
    fallback catches it.
    """


def strip_heredocs(command: str) -> str:
    """Remove heredoc BODIES that are DATA; keep bodies that are PROGRAMS.

    Three properties the first version got wrong, each proved by a verifier probe:

    1. A body introduced by an interpreter or a remote shell IS executed. Stripping it hid real
       mutating commands from the guards, a live weakening rather than a theoretical one. Those
       bodies are KEPT. The program is read by command_words: with the values wrapper options
       take (`sudo -u root bash <<'EOF'` is bash, where the earlier reading saw root and
       stripped the body), past a `--` that ends a wrapper's options even to a program word
       that starts with - (`env -- -tools/bash <<'EOF'` is bash, where the earlier reading
       saw no program), and also the earlier way, so every body the earlier reading kept is
       still kept.
    2. An UNQUOTED tag expands command substitutions in the body, so a substitution written there
       runs. Only a quoted tag is inert. Unquoted bodies are KEPT.
    3. An introducer with no matching terminator cannot be read with certainty. Swallowing the
       remainder of the command was a universal bypass for every guard downstream. Keeping
       the remainder whole is right only when the introducer is real: a false one (quoted,
       or in a comment) is not a heredoc to bash, so a later quoted body is data, and
       keeping it let that data satisfy an escape check. Neither guess is safe, so this
       raises UnreadableCommand and each consumer decides; what the bulk-add hook does:
       row B7 of the table in the command-text hooks guide.

    A stripped body keeps its terminator line as well as its introducer: dropping the
    terminator left an unclosed introducer, so a later reader of the stripped text could take
    the lines after it as here-document body.
    """
    return _strip(command, None)


def added_program_bodies(command: str) -> list[str]:
    """The heredoc bodies strip_heredocs keeps as programs only under the newer readings
    (a wrapper option's value, a `--`, bash's time keyword), which the earlier reading
    (_earlier_words) stripped as data; each is the text between its introducer and
    terminator lines, in order. An UnreadableCommand is caught, not raised: a command
    strip_heredocs cannot read is its to report, and the list ends where the reading
    stops. Any other exception from the reading propagates."""
    bodies: list[str] = []
    try:
        _strip(command, bodies)
    except UnreadableCommand:
        pass
    return bodies


def _strip(command: str, added: list[str] | None) -> str:
    """strip_heredocs; when added is a list, each body kept only by the newer readings is
    appended to it."""
    lines = command.split("\n")
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        words = command_words(line)
        for quote, tag in _HEREDOC.findall(line):
            end = None
            for j in range(i, len(lines)):
                if lines[j].strip() == tag:
                    end = j
                    break
            if end is None:                                 # property 3
                raise UnreadableCommand("heredoc tag " + tag + " has no terminator line, so "
                                        "the command cannot be read with certainty")
            inert = bool(quote) and not words & SHELL_INTERPRETERS  # properties 1 and 2
            if (added is not None and not inert and bool(quote)
                    and not _earlier_words(line) & SHELL_INTERPRETERS):
                added.append("\n".join(lines[i:end]))
            if inert:
                out.append(lines[end])                      # keep the terminator
                i = end + 1
            else:
                out.extend(lines[i:end + 1])
                i = end + 1
    return "\n".join(out)


SELF_TEST = [
    ("cat > f <<'EOF'\nPAYLOAD\nEOF",                       False),
    ("cat > f <<EOF\nPAYLOAD\nEOF",                         True),
    ("bash <<'EOF'\nPAYLOAD\nEOF",                          True),
    ("sh <<'EOF'\nPAYLOAD\nEOF",                            True),
    ("ssh host <<'EOF'\nPAYLOAD\nEOF",                      True),
    ("sudo sh <<'EOF'\nPAYLOAD\nEOF",                       True),
    ("python3 <<'EOF'\nPAYLOAD\nEOF",                       False),  # not shell: category error
]

# An introducer with no terminator: strip_heredocs must raise UnreadableCommand, never return.
SELF_TEST_UNREADABLE = [
    "cat > f <<'NOEND'\nPAYLOAD\n",
    "cat > f <<'NOEND' <<'EOF'\nPAYLOAD\nEOF",               # unterminated tag first
    "cat > f <<NOEND <<'EOF'\nPAYLOAD\nEOF",                 # and its body expands
    "cat > f <<'NOEND'\nPAYLOAD\ncat > g <<'EOF'\nBODY\nEOF",
    "echo \"<<NOEND\"\ncat > f <<'EOF'\nPAYLOAD\nEOF",           # false introducer in quotes
    "# <<NOEND\ncat > f <<'EOF'\nPAYLOAD\nEOF",                # false introducer in a comment
    "echo \"<<NOEND\"; cat > f <<'EOF'\nPAYLOAD\nEOF",          # quoted, joined by ; on one line
]

# EXACT stripped output. A stripped body keeps its introducer AND its terminator, so a later
# reader of the stripped text still sees a closed here-document and never takes the lines
# after it as body. Every tag here is terminated, so each is read exactly as before.
SELF_TEST_EXACT = [
    ("cat > f <<'EOF'\nPAYLOAD\nEOF\nAFTERWARDS",            "cat > f <<'EOF'\nEOF\nAFTERWARDS"),
    ("cat > f <<'EOF'\nPAYLOAD\nEOF",                        "cat > f <<'EOF'\nEOF"),
    ("cat > f <<'EOF'\nPAYLOAD\nEOF\ncat > g <<'END'\nBODY\nEND",
     "cat > f <<'EOF'\nEOF\ncat > g <<'END'\nEND"),
    ("cat > f <<-'EOF'\n\tPAYLOAD\n\tEOF",                  "cat > f <<-'EOF'\n\tEOF"),
    ("cat > f <<EOF\nPAYLOAD\nEOF",                          "cat > f <<EOF\nPAYLOAD\nEOF"),
    ("echo a <<< 'PAYLOAD'",                                  "echo a <<< 'PAYLOAD'"),  # herestring
]


def _self_test() -> int:
    bad = 0
    for command, must_survive in SELF_TEST:
        survived = "PAYLOAD" in strip_heredocs(command)
        if survived != must_survive:
            bad += 1
            print("FAIL " + repr(command) + ": survived=" + str(survived)
                  + " want=" + str(must_survive))
    tail = strip_heredocs("cat > f <<'EOF'\nPAYLOAD\nEOF\nAFTERWARDS")
    if "AFTERWARDS" not in tail:
        bad += 1
        print("FAIL: text after a stripped heredoc did not survive")
    for command, want in SELF_TEST_EXACT:
        got = strip_heredocs(command)
        if got != want:
            bad += 1
            print("FAIL " + repr(command) + ": got=" + repr(got) + " want=" + repr(want))
    for command in SELF_TEST_UNREADABLE:
        try:
            got = strip_heredocs(command)
        except UnreadableCommand:
            continue
        bad += 1
        print("FAIL " + repr(command) + ": read as " + repr(got) + ", want UnreadableCommand")
    total = len(SELF_TEST) + 1 + len(SELF_TEST_EXACT) + len(SELF_TEST_UNREADABLE)
    print(str(total - bad) + "/" + str(total) + " heredoc cases pass")
    return 1 if bad else 0


if __name__ == "__main__":
    import sys
    sys.exit(_self_test())
