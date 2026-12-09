#!/usr/bin/env python3
"""Cross-destination load map audit.

The Corpus-Management skill is being split into a Claude Code plugin. Every
tracked path under ``.claude/`` is assigned one destination in
``.claude/corpus-management/destinations.toml``:

    P         plugin release (plugin root, at its ``.claude``-relative path)
    D         plugin source repository, outside the release
    R         stays in this repository
    R-legacy  an old path kept in this repository as a forwarder
    V         maintainer-only; moves to the private repository
    X         stays here until a fleet plugin replaces it, then retired

Every file load whose source and target have different destinations is
listed in ``.claude/corpus-management/load-map.toml``. This gate keeps both
files true. It fails (exit 1) when:

1. a tracked path under ``.claude/``, a named extra load source (the
   pre-commit configuration and the GitHub workflows), or a tracked file a
   load found below names (a load target, inside ``.claude/`` or outside
   it) has no destination;
2. in this repository (no fork declaration, see below), a path that only an
   adopter area classifies: every file this repository ships needs its own
   entry;
3. two destination entries have the same ``match``, or an entry that is not
   an adopter area matches no path it must classify (a stale entry);
4. the in-memory split (each path placed at its phase C location in its
   destination's tree) puts two paths at the same location of one tree, or
   a location is not a plain relative path;
5. a load found below crosses destinations and no load-map entry covers it,
   or a covering entry's ``route`` is not the source and target
   destinations;
6. a load-map entry covers no load found (a stale entry), or two load-map
   entries name the same source and target;
7. in a fork, an ``own`` entry of the fork declaration covers no path that
   only an adopter area classifies (a stale entry);
8. the fork declaration is tracked in a clone whose ``origin`` is the
   maintainer repository (read as ``pre-push-guard.sh`` reads it: a URL
   ending in ``jposluns/grc_library`` or ``jposluns/grc_library_new``, with
   or without ``.git``, after a ``/`` or ``:``), because that would switch
   this repository's own checks to fork mode;
9. a Python load source refers to the import machinery (below) and the
   load map's ``[[dynamic]]`` allowlist does not name it, or an allowlist
   entry names a file that refers to none of it and has no import whose
   declaration rule 11 asks for, declares a load that is
   not tracked, or cites for a declared load a line that does not hold the
   cited text, a text that does not name the load, or a comment or a
   string statement rather than code (below);
10. in this repository, a shipped file names, as a literal ``.claude/``
    path, a file inside an adopter area that this repository does not
    track, and no ``[[unshipped]]`` entry of the load map lists the pair, or
    an ``[[unshipped]]`` entry lists a pair the gate does not find;
11. a Python import statement names a module that is not in the standard
    library and that resolves to no tracked file (searched as below), or a
    relative import names, in a namespace package, a module that is not in
    the package portion that holds the importing file, and neither the
    source's ``[[dynamic]]`` declared loads, a ``[[published]]`` entry nor
    an ``[[external]]`` entry of the load map accounts for it; or
    a ``[[published]]`` or ``[[external]]`` entry is wrong or stale (below);
12. run on its own repository with no fork declaration tracked, the load
    map's ``[[dynamic]]`` allowlist and its declarations differ in size or
    digest from the pin this file holds, ``ALLOWLIST_SIZE`` and
    ``ALLOWLIST_SHA256`` (see The allowlist pin, below).

Maintainer-only paths. The V entries of the destination file do name
maintainer-only paths: each says that a tracked path moves to the private
repository and where it lands there. The destination file keeps them
because the in-memory split needs a destination and a location for every
tracked path, and a maintainer-only file that is still tracked here has to
land somewhere. Which paths are maintainer-only is decided by the
placement rule file, not here: a V entry records that decision for one
path, and this gate does not check the V entries against the placement
rule file (a check that the two agree belongs with that file). Nor does
this gate fail a maintainer-only file that a P, D or R entry classifies: a
new file under the skill folder takes that folder's P default, and so
would ship in the plugin release; a new file under an R prefix (such as
the project rules folder or the skill's ``specs/``) or a new workflow takes
R; and a tracked file outside ``.claude/`` that is not a load source and
that no load names is not classified at all. Of new files under an
existing prefix, only one that only an adopter area classifies fails
(rule 2); a new file under ``.claude/`` that no entry covers fails rule 1.

Loads found, statically, in each load source (``.py``, ``.sh``, ``.md``,
``.toml``, ``.json``, ``.yml`` and ``.yaml`` files git tracks under
``.claude/``, the shared audit roster, the git-hook dispatchers, ``.pre-commit-config.yaml`` and
``.github/workflows/*.yml`` and ``*.yaml``):

- every literal ``.claude/...`` text that names a tracked file;
- in Markdown, every relative link target that resolves to a tracked file;
- in Python, every import statement that resolves to a tracked module or
  package file: an absolute import (``import a.b``, ``from a import b``)
  searched in the source's own directory, and a relative import
  (``from . import x``, ``from ..pkg import y``) resolved against the
  source's package. Each package ``__init__.py`` on the way counts too, and
  a directory with tracked files but no ``__init__.py`` is a namespace
  package that the search goes through. A ``sys.path`` change is not
  evaluated: it is import machinery (below);
- in Python, every import of a module that a ``[[published]]`` entry names:
  a load of the file that entry names;
- in Python, each file the source's ``[[dynamic]]`` allowlist entry
  declares;
- in Python, every string constant that is the file name of a tracked file
  in the source's directory or a relative path from it to a tracked file;
- in shell, every word that is the file name (with a dot) of a tracked file
  in the source's own directory.

The import machinery. The gate does not read Python to infer what a
run-time load loads, and it does not decide by syntactic form whether a
name is the machinery: it reads the file's tokens. A Python load source
refers to the import machinery when one of its tokens names it, wherever
and however it is written (an import, an alias, an attribute, a keyword
argument, a match pattern, a function, class or parameter name, an
f-string field and a call all count the same; a comment names nothing).
Each name token is read as Python reads an identifier, normalized with
NFKC, so a spelling in look-alike letters (the mathematical or full-width
forms of ASCII letters) names what it normalizes to:

- a name token ``importlib``, ``runpy``, ``imp``, ``pkgutil``,
  ``zipimport``, ``builtins``, ``site``, the frozen import system
  (``_frozen_importlib``, ``_frozen_importlib_external``, the names
  ``_bootstrap`` and ``_bootstrap_external`` that ``importlib`` and
  ``zipimport`` give those two, and ``_imp``), ``__import__``,
  ``__builtins__``, ``__loader__``, ``__spec__``, ``__path__``,
  ``__package__``, ``meta_path``, ``path_hooks`` or
  ``path_importer_cache``, so an import
  of one of those modules or of a submodule of one (``importlib.util``)
  counts by its first name (``site`` because ``site.addsitedir`` and
  ``site.main`` change ``sys.path`` and run ``.pth`` files; ``__path__``
  because a package that assigns, extends or otherwise changes its own
  search path makes an import of its submodules load files from
  anywhere, as a ``sys.path`` change does; ``__package__`` because a
  module that assigns it makes its relative imports resolve against
  another package);
- a name token ``exec``, ``compile``, ``eval`` or ``execfile`` that does
  not follow a ``.`` (an attribute of that spelling, such as
  ``re.compile``, is another object);
- a binding of a module attribute that steers what an import loads.
  ``MACHINERY_MODULE_ATTRIBUTES`` lists every module attribute the gate
  treats as the machinery, in one place: ``__builtins__``, ``__loader__``,
  ``__spec__``, ``__path__``, ``__package__`` and ``__name__``. A binding
  is an assignment to the name (plain, augmented, annotated, by ``:=``, or
  as a ``for``, ``with``, ``except`` or match-capture target), a ``del``,
  ``global`` or ``nonlocal`` of it, an import, ``def``, ``class``,
  parameter or type parameter of that name, an attribute of that name
  assigned or deleted (``m.__name__ = ...``), a keyword argument of that
  name (``globals().update(__name__=...)``) and a string literal naming it
  (``globals()["__name__"] = ...``, ``setattr(m, "__name__", ...)``), each
  identifier read as Python reads it, normalized with NFKC. ``__name__``
  counts only so, because nearly every script reads it (``if __name__ ==
  "__main__"``), and a module whose ``__package__`` and ``__spec__`` are
  unset resolves its relative imports against the package ``__name__``
  gives; the other five also count wherever they are named (above), so a
  binding of one counts either way;
- a construct that changes which module an import loads without naming
  the machinery. ``NAMESPACE_MACHINERY`` lists the whole set, in one place:
  a star import (``from m import *``, absolute or relative), which loads
  each submodule a package's ``__all__`` names; a binding of a dunder name
  in a module's namespace, since the import system reads a module's dunder
  names (``__getattr__``, ``__path__``, ``__spec__`` and the others): an
  assignment to or deletion of a dunder name in the module's own scope (in
  any form the bullet above lists, a ``def``, ``class`` or import of that
  name included; a name bound in a function, lambda or class body, or a
  comprehension's own variable, binds in that scope and does not count,
  while a ``:=`` in a comprehension binds in the scope around it and
  does), a ``global`` of one in any scope, an attribute of that name
  assigned or deleted on any object (``m.__getattr__ = f``), and
  ``setattr`` or ``delattr`` (or a ``__setattr__`` or ``__delattr__``
  call) given one as a string; and a use of a namespace: ``globals()``,
  ``vars(...)``, ``locals()`` or an object's ``__dict__`` used in any way
  other than reading one key written as a string literal
  (``globals()["NAME"]``), so that any call on it
  (``globals().update(...)``, ``globals().__init__(...)``,
  ``globals().get(...)``), any use of it as a value (passed, stored,
  returned, compared or iterated: ``dict(globals())``, ``ns = globals()``,
  ``"x" in vars()``) and any assignment or deletion through it, whatever
  the key, counts, as does the built-in ``globals``, ``vars`` or
  ``locals`` named other than as the function of a call (``g =
  globals``). No list of the methods that change a namespace is kept:
  every use but that one read counts. Exemptions, each with its reason: a
  binding of ``__all__`` does not count as a dunder binding, because
  Python reads ``__all__`` only for a star import of the module, and every
  star import counts at the importer; and reading one key written as a
  string literal does not count as a namespace use, because it binds
  nothing and reads only the value that key's plain name reads;
- a string literal whose value, as Python reads it (escapes, implicit
  concatenation and an f-string's literal text included), is one of those
  module or dunder names, or a dotted name that starts with one of those
  modules;
- a name token ``sys`` (also after a ``.``, as in ``os.sys``), or a name
  an import binds to it with ``as``, other than where an import statement
  imports or binds it and other than followed by ``.`` and an attribute
  that is not ``path``, ``modules``, ``meta_path``, ``path_hooks`` or
  ``path_importer_cache`` and does not start with two underscores: so
  ``sys.path``, ``sys.modules``, ``sys.meta_path``, ``sys.path_hooks``,
  ``sys.__dict__``, and ``sys`` passed, stored, returned or named as a
  value (``getattr(sys, ...)``, ``vars(sys)``, ``s = sys``) all count; and
  an import from ``sys`` of one of those names, a dunder or ``*``.

What a token reading cannot see (a name built at run time, or the
machinery reached without naming it) is stated once, in the residual
below.

Such a file fails the gate (rule 9) unless the load map's ``[[dynamic]]``
allowlist names it. Each allowlist entry names one source, its declared
loads (``loads``, never empty) and a ``note`` that says how they were
declared. Each declared load is a table of the tracked file (``path``),
the line of the source that loads it (``line``, counted from 1, only LF
ending a line) and text that line holds (``text``), and, when the name of
the file comes from another tracked Python file (a caller that passes the
path as an argument, or a function the source calls that builds the
names), ``via``: that file, whose line is cited instead. Each declared
file is then a load like any other. The gate checks every declared load
against the cited file: the line exists and holds the text; the text names the file
(its file name, its module name as a whole word, which for a package's
``__init__.py`` or ``__main__.py`` is the package's directory name, compared
as a ``NAME`` token is (below): with no letter, digit, ``_``, ``-`` or
non-ASCII character on either side, and only when NFKC leaves the module
name unchanged, so no spelling Python reads as another name matches; or a glob pattern
ending in a file extension, such as ``test_*.py``, that its file name
matches; the module name also matches an identifier Python reads in the
cited text: a ``NAME`` token that Python's ``tokenize`` gives for the cited
line read in its whole source, lying wholly within the cited text, that is
an identifier as written and whose NFKC normalization, as Python applies
it to an identifier, equals the module name as written, so an import
spelled in other letters Python accepts names the module it imports, while
the contents of a string literal or a comment, and a spelling Python
rejects, name nothing); and the
text is code, not a comment and not in a docstring or
other bare string statement. Each failed check is a finding. Beyond that,
an allowlisted file's run-time loads are exactly its hand declarations:
the gate does not evaluate the cited code (no f-string, collection,
comparison, existence test, format specification or callback is read for
what it loads), so a declaration whose cited line names the file in code
is taken as written, and a run-time load that nobody declared is not
seen. That the cited code loads the file, and that the declarations list
every run-time load beyond the imports rule 11 reads, is what the reading
behind each declaration records. No regression test pins this
repository's allowlist, and the tests read fixture trees only: this file
holds the pin (rule 12 and The allowlist pin, below), so a change to the
allowlist or to what a file declares fails a strict run of this gate until
the pin is updated, and shows in this gate's own report.

Imports the gate cannot resolve (rule 11). A Python import statement whose
module is not in the standard library (``sys.stdlib_module_names``) and
resolves to no tracked file from the source's directory is accounted for
only by one of these. An import of a namespace package there (a directory
with tracked files and no ``__init__.py``), bare or ``from``, resolves
only when every name it imports is a tracked module or package there
(``import a.b`` when ``a`` and ``a/b``, ``a/b.py`` or ``a/b/__init__.py``
are; ``from a import b, c`` when each of ``b`` and ``c`` is); a ``from``
import of one records each imported name that is not as the module
``a.name``, which must be accounted for on its own; and an import whose
name is only partly found, with a namespace package on the way, does not
resolve. A relative import (``from . import b``, ``from .a import b``)
whose package, or a package it names, is a namespace package resolves the
same way, but only within the package portion that holds the importing
file: each name it imports must be a tracked module or package in that
directory (or in the directory below it that the import names), since
another portion of the package may provide any other; each name that is
not is recorded as the module ``.pkg.name`` (``pkg`` that directory's
name, the leading dot marking a relative import), accounted for only by
the source's declared loads:

- the source's ``[[dynamic]]`` entry declares a load of each module the
  import loads, each on its own: the module's file (``a/b.py`` for
  ``a.b``, or ``a/b/__init__.py`` for a package), the tracked
  ``__init__.py`` of every package above it in the same directories (a
  directory without one is a namespace package, which has no file), and,
  for ``from a.b import c``, the tracked ``c.py`` or ``c/__init__.py`` in
  the package's directory; so declaring a package's ``__init__.py`` does not
  cover a submodule the import loads. A ``from`` import of a namespace
  package found nowhere here is accounted for by declaring the submodules
  it imports, and an unresolved ``a.name`` by declaring that module's file;
  such an entry is accepted whether or not its source refers to the
  import machinery (it is stale only when the source does not, and has no
  import whose declaration this rule asks for);
- a ``[[published]]`` entry names the module (``module``), the tracked file
  that provides it (``path``), the allowlisted file that publishes it in
  ``sys.modules`` (``publisher``, whose declared loads include ``path``)
  and a ``note``; every import of the module is then a load of ``path``;
- an ``[[external]]`` entry names the module and a ``note``: a module this
  repository does not track (a third-party package), so no load.

Any other such import is a finding, a fork's own file's a ``NOTE`` line. A
``[[published]]`` or ``[[external]]`` entry is a finding when no load source
imports its module (stale; a ``NOTE`` line in a fork), when it names a
standard-library module, or when its module is named by both tables; a
``[[published]]`` entry also when its file or publisher is not tracked (a
``NOTE`` line in a fork) or its publisher does not declare its file; an
``[[external]]`` entry also when a tracked file is named after its module.

The declaration files are not load sources: they name every path by
design. They are load targets like any other file: in a fork, a file that
names the fork declaration loads it. Every path the gate classifies is
opened: a load target, a tracked path under ``.claude/`` or a load source
that is missing, is not a regular file or cannot be opened stops the gate
(exit 2), so a listed file the gate cannot read never passes unread.

Classification: an entry whose ``match`` ends in ``/`` is a directory prefix;
any other entry is an exact path. An exact entry wins over every prefix,
and a longer prefix wins over a shorter one. An entry may carry ``open``, a
reason why its destination awaits an owner decision; the gate lists every
such entry on every run that evaluates, as a ``NOTE`` line, and does not
fail on it, and a run that stops before evaluation (an invalid root, an
unreadable input or an argument error) lists none. A load-map entry names
one source file and one target file; a directory in either place breaks the
schema, because it would also cover loads that later files add.

Adopter forks. An entry may carry ``adopter = true``: a directory prefix
with destination R, kept in place, for one of the Claude Code
configuration folders where a fork adds its own files (``.claude/rules/``,
``skills/``, ``commands/``, ``agents/`` and ``hooks/``; any other match
breaks the schema). An adopter-area entry is never stale. Whether a path
that only an area classifies passes depends on the fork declaration
``.claude/corpus-management/adopter-paths.toml``, which this repository
never tracks and a fork adds (``schema = 1`` and ``own``, a list of exact
paths or directory prefixes, each inside an adopter area):

- No declaration tracked (this repository): such a path is a finding
  (rule 2), so a new shipped file under an area cannot pass unclassified.
- Declaration tracked (a fork): such a path that an ``own`` entry covers is
  the fork's own and stays in the fork's repository (R). The gate lists it
  and every crossing load from it as ``NOTE`` lines and does not fail on
  them; one no ``own`` entry covers is still a finding. A crossing load
  into such a path from a file this repository ships, when no load-map
  entry covers it, is a ``NOTE`` line only when the load map's
  ``[[unshipped]]`` list names that exact pair of shipped file and path;
  any other is a finding. The list holds the literal paths inside the
  adopter areas that shipped files name (test fixtures, examples, skip
  lists) without this repository tracking them; rule 10 keeps it equal to
  what the gate finds here, so a fork that adds a file at such a path does
  not fail, while a shipped file that comes to load a fork's file any other
  way does. A covering load-map entry is still checked.
- In a fork, a crossing load between two files this repository ships is
  checked as usual, also when the fork edited the source: a fork that
  makes a shipped file load a file of another destination adds a load-map
  entry for it, and an upstream pull can then conflict over the load map.
- In a fork, entries the fork made stale by pruning shipped files (as the
  adopter guide tells it to) are listed as ``NOTE`` lines, not failed: a
  destination entry that classifies no path, a load-map entry whose source
  or target is no longer tracked, and a ``[[dynamic]]`` entry whose source
  or a declared load is no longer tracked, and a ``[[published]]`` or
  ``[[external]]`` entry whose module no file imports any more or whose
  file or publisher is no longer tracked. A load-map entry whose source and
  target are both tracked but which covers no load is still a finding. A
  reference to the import machinery, and an import rule 11 cannot account
  for, in the fork's own file is a ``NOTE`` line. A fork that edits an
  allowlisted shipped file so that a cited line moves or changes updates
  that file's ``[[dynamic]]`` entry.

RESIDUAL, stated (the same text the gate prints once on every run that gets past loading the module; a crash while the module loads prints nothing):

    residual: the gate does not read what Python loads at run time: a file
    that refers to the import machinery passes only on the [[dynamic]]
    allowlist, whose declared loads are checked only for a cited line of
    code that names each one, not for what that code loads at run time, and
    whose loads beyond the imports rule 11 reads are complete only as far as
    the reading behind each declaration; the run-time loads of test modules
    that copy or run repository tools are not fully declared in the load
    map, and a separate backlog item covers a probe for them; the ten reads
    of the [freeze.files] paths of fleet-inventory.toml that
    lint-fleet-byte-binding.py makes (its line 186), and the same ten reads
    that fleet_records.py makes (its line 421), are undeclarable
    register-data reads, since their names come from the register's data
    and a via cites only a tracked Python file, and they are covered by
    this residual (paths built at run time are not seen); a module a
    [[published]] entry names is taken to be the file it lists, and a module an [[external]]
    entry names to be no tracked file; not seen as the import machinery: a
    name, attribute or key built at run time (getattr, a subscript or vars()
    with a computed name), or given as a string (getattr(os, "sys")), on an
    object other than the names the gate looks for, the import system
    reached through object introspection (__subclasses__, __globals__,
    frames, gc), a module namespace reached without naming globals, vars,
    locals or __dict__ (a frame's f_globals, a function's __globals__,
    getattr(m, "__dict__"), sys.modules[...].__dict__ read through another
    name, or a namespace a function receives as an argument from another
    file), a dunder name given to setattr or delattr as a computed name, a
    library function that imports by a name or path
    internally (unittest loaders and discovery, unittest.mock.patch targets,
    pickle, logging.config, pydoc.locate, multiprocessing, third-party
    plugin and entry-point loaders) or runs source text internally (code,
    codeop, timeit, doctest, pdb and breakpoint(), typing's evaluation of
    string annotations), a code object built from bytes (marshal,
    types.CodeType), code run in another process (subprocess, os.exec*, a
    shebang), interpreter start-up hooks (.pth files, sitecustomize,
    PYTHONPATH, PYTHONSTARTUP) and native code (ctypes); paths built at run
    time (an environment variable, a glob, a function argument, a call) are
    not seen, nor is code inside a string or a shell script, nor a directory
    named without a file; text that names a path outside .claude/ is not a
    load unless a Markdown link or a Python import or string resolves to it;
    a load whose target is untracked or absent is not checked here; which
    paths are maintainer-only is the placement rule file's decision: a V
    entry records it for one path and is not checked against that file, and
    a maintainer-only file that a P, D or R entry classifies passes; this
    repository is told from a fork only by whether the fork declaration is
    tracked, and only a clone whose origin names the maintainer repository
    is refused for tracking it; in a fork, a load from a shipped file into
    the fork's own file is not checked when the [[unshipped]] list names the
    pair; the executable split run (a read-only plugin copy and a project
    copy, each running the gates) is not part of this gate; the check is
    static and cannot see every way a module can steer an import: known
    gaps, for which this advisory gate reports nothing, are a dunder name
    bound by := in a lambda default inside a comprehension ([lambda
    x=(__getattr__ := f): x for i in s]), globals() or vars() called as an
    attribute of another object (b.globals() with b the builtins module,
    reached as print.__self__), the exemption for reading one key applied
    to another module's namespace (vars(os)["sys"]), whose reason holds
    only for a module's own namespace, and a cited text cut off inside a
    longer name (pkg.cafe cited where the line holds pkg.cafeteria),
    since the whole-word check reads only the cited text's own edges

usage: lint-cross-destination-loads.py [--root DIR] [--list-crossings] [--advisory]

``--root`` overrides the repository root (the default is derived from this
file's location); it exists for the regression tests, which point the gate
at synthetic trees. ``--list-crossings`` also prints every crossing load
found, as ``route source -> target``, for drafting load-map entries.

Advisory (owner ruling, 2026-11-29). The gate lands advisory first:
``run_all_audits.sh`` and the pre-commit hook run it with ``--advisory``,
and the pre-push guard, which runs the validated roster commands,
passes the same flag. With ``--advisory`` the gate prints each finding as a
``WARN`` line, and when it cannot evaluate it prints the reason as a
``WARN`` line too; it then prints the exit status it would have given and
exits 0, so it never fails the audit run, the commit or the push (an
uncaught error in the gate itself still exits non-zero). Run directly
without ``--advisory``, its exit status is unchanged: 1 on findings and 2
when it cannot evaluate. The known gaps the residual names are cases this
advisory gate reports nothing for. Making the gate blocking (dropping
``--advisory`` from the runner, the pre-commit hook and the gate's
``GATE_ARGV`` entry in ``lint-audit-gate-parity.py``) is a later owner
decision.

The allowlist pin (owner ruling, 2026-11-30). The pin lives in this file,
not in a test: ``ALLOWLIST_SIZE`` is the number of ``[[dynamic]]`` entries
and ``ALLOWLIST_SHA256`` the sha256 that ``allowlist_digest`` gives: of the
compact JSON, keys sorted, of the list of each entry's ``[source, loads]``
pair in load-map order, followed by the ``[[published]]`` and
``[[external]]`` entries, each hashed whole. Adding a file to the
allowlist, removing one, changing what one declares (a file, its cited line
or text) or changing a ``[[published]]`` or ``[[external]]`` entry, its
``note`` included, changes the digest; only a ``[[dynamic]]`` entry's
``note`` is left out of it. The gate checks the pin when it runs on its own
repository (``REPO_ROOT``, the repository this file sits in: no ``--root``,
or a ``--root`` naming that same directory) and no fork declaration is
tracked. A size or digest that differs from the pinned values is a finding
(rule 12), so run without ``--advisory`` the gate refuses with exit 1;
under ``--advisory`` it prints the finding as a ``WARN`` line and exits 0.
On another root given with ``--root``, and in a fork that tracks the fork
declaration, whose allowlist differs by design, the pin is not checked. A
fork never edits the pin in this file: a fork that changes its allowlist
adds the fork declaration (an empty ``own`` list is enough), so an upstream
change to the pin never conflicts with it. Every evaluated
run prints an ``allowlist pin:`` line with the allowlist's size and digest,
the pinned values and whether the pin was checked. To update the pin after
a reviewed change to the allowlist: run the gate on this repository, copy
the size and digest its ``allowlist pin:`` line prints into
``ALLOWLIST_SIZE`` and ``ALLOWLIST_SHA256`` in this file, and regenerate
this file's inventory pin with ``tests/refresh_cli_inventory.py`` (in the
skill folder), in the same change as the load-map edit. The regression
tests check the pin on fixture trees. One pin test runs the shipped gate,
this file, with ``--root`` on three fixture trees and checks that each run
prints that tree's allowlist size and digest and does not check the pin.
The other three pin tests each copy this file into a fixture tree, set the
copy's pin and run the copy on its own tree; one of them also runs the
shipped gate with ``--root`` on a fixture tree, where it passes. Two other
tests copy this file into a fixture tree, set the copy's pin to that
tree's allowlist and run the copy, which checks its pin and finds it
matching. ``test_runner_and_precommit_do_not_fail_on_a_finding`` runs it
through the audit runner's gate line and the pre-commit hook's entry,
both with ``--advisory``, and through that entry without it; it also
runs a second copy, pinned the same way, through the runner on a tree
that cannot evaluate, a run that stops before the pin check.
``test_a_planted_finding_fails_neither_the_suite_the_runner_nor_the_hook``
runs it without ``--advisory``, through the runner's gate line, through
the hook's entry and, when pre-commit is installed, through the
pre-commit framework; it also runs the shipped gate with ``--root``.
Every other test that runs this file runs the shipped gate with
``--root`` on a fixture tree. Other tests read this file's text without
running it, and tests of other tools that copy the whole tools folder or
the whole repository copy this file with its shipped pin and never run
it.

Under ``run_all_audits.sh`` the gate prints the runner-echo marker with the
runner's ``GRC_RUNNER_ECHO_TOKEN``, so its ``NOTE`` lines (OPEN entries and
adopter paths) show on a pass.

Exit codes:

    0   every path is classified and every crossing load is mapped.
    1   findings (rules 1 to 12 above).
    2   cannot evaluate: the root or ``.claude/`` is not a real directory,
        the repository guard refuses the git environment, the git file
        listing cannot be read, a declaration file is missing, is not
        valid TOML or breaks its schema (a ``[never]`` table, a load-map
        ``source`` or ``target`` that is a directory, an ``[[unshipped]]``
        or ``[[dynamic]]`` path that is a directory, a ``[[dynamic]]``
        entry with no declared ``loads``, a declared load that is not a
        table of ``path``, ``line`` and ``text``, a load named twice, or no
        ``note``, a ``[[published]]`` or ``[[external]]`` entry with other
        keys, a module that is not a top-level name or is named twice, an
        adopter area that is not one of the five folders, or an ``own``
        entry outside every adopter area breaks it), a load source cannot
        be read, decoded as UTF-8 or parsed as Python, or a path the gate
        classifies (a load target, a tracked path under ``.claude/`` or a
        load source) is missing, is not a regular file or cannot be
        opened. Never a pass.

With ``--advisory`` the exit status is 0 in each case above, and the status
the gate would have given is printed in a ``WARN`` line (see Advisory).
"""

from __future__ import annotations

import argparse
import ast
import bisect
import fnmatch
import hashlib
import io
import json
import os
import posixpath
import re
import stat
import subprocess
import sys
import tokenize
import tomllib
import unicodedata
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import lint_common  # noqa: E402  (this file's own tools directory)

REPO_ROOT = Path(__file__).resolve().parents[4]
TAG = "lint-cross-destination-loads"

DESTINATIONS_PATH = ".claude/corpus-management/destinations.toml"
LOAD_MAP_PATH = ".claude/corpus-management/load-map.toml"
# The fork declaration: never tracked in this repository; a fork adds it.
FORK_PATH = ".claude/corpus-management/adopter-paths.toml"
DECLARATIONS = frozenset({DESTINATIONS_PATH, LOAD_MAP_PATH, FORK_PATH})

# The allowlist pin (rule 12): the number of [[dynamic]] entries of this
# repository's load map and the digest allowlist_digest gives for it. The
# docstring's "The allowlist pin" says when it is checked and how to update it.
ALLOWLIST_SIZE = 131
ALLOWLIST_SHA256 = "9b3583c6509de205116d4d6c064424e1346110128cff11f3a917aa6c371d88fc"
# The Claude Code configuration folders an adopter area may name.
ADOPTER_AREAS = (".claude/rules/", ".claude/skills/", ".claude/commands/",
                 ".claude/agents/", ".claude/hooks/")

CODES = ("P", "D", "R", "R-legacy", "V", "X")
# The tree each destination lands in at phase C; locations are unique per tree.
TREES = {"P": "the plugin release", "D": "the plugin source repository",
         "R": "this repository", "R-legacy": "this repository",
         "X": "this repository", "V": "the private repository"}

SCOPE = ".claude/"
EXTRA_SOURCES = (".pre-commit-config.yaml", ".claude/skills/corpus-management/data/audit-gates.txt")
WORKFLOW_DIR = ".github/workflows/"
WORKFLOW_SUFFIXES = (".yml", ".yaml")
SOURCE_SUFFIXES = (".py", ".sh", ".md", ".toml", ".json", ".yml", ".yaml")
GIT_HOOK_DIR = ".claude/skills/corpus-management/tools/git-hooks/"

PATH_TOKEN = re.compile(r"\.claude/[A-Za-z0-9_.@+/-]+")
MD_LINK = re.compile(r"\]\(\s*<?([^)\s>#]+)")
SHELL_WORD = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\.[A-Za-z0-9]+")

DEST_KEYS = frozenset({"match", "destination", "location", "open", "note", "adopter"})
LOAD_KEYS = frozenset({"source", "target", "route", "note"})
UNSHIPPED_KEYS = frozenset({"source", "target", "note"})
DYNAMIC_KEYS = frozenset({"source", "loads", "note"})
# A declared load: the file, the line of the source that loads it, and text
# that line holds naming it.
DECLARED_KEYS = frozenset({"path", "line", "text"})
PUBLISHED_KEYS = frozenset({"module", "path", "publisher", "note"})
EXTERNAL_KEYS = frozenset({"module", "note"})
# Rule 11: modules an import may name without a tracked file.
STDLIB = frozenset(sys.stdlib_module_names) | {"__future__"}
# A glob pattern in a cited text: a word with * or ?; it names a file only when
# it ends in a file extension (such as test_*.py).
GLOB_WORD = re.compile(r"[A-Za-z0-9_.*?-]*[*?][A-Za-z0-9_.*?-]*")

# The import machinery (rule 9). The gate does not read what a use of it
# loads, nor the syntactic form a name stands in: any token of a Python load
# source naming one of these counts (machinery_references; a name token is
# compared normalized with NFKC, as Python reads an identifier), and the file
# must be on the load map's [[dynamic]] allowlist with its run-time loads
# declared by hand. What a token reading cannot see is stated once, in
# RESIDUAL.
# Modules that load code by a name or a path given at run time, the module
# that holds the built-in __import__, exec, compile and eval, site, whose
# addsitedir and main change sys.path and run .pth files, and the frozen
# import system itself (_frozen_importlib and _frozen_importlib_external,
# which importlib and zipimport also hold as _bootstrap and
# _bootstrap_external, and _imp): as a name, an attribute, an imported name,
# a module imported or a string, as a name token or a string literal.
MACHINERY_MODULES = ("importlib", "runpy", "imp", "pkgutil", "zipimport", "builtins",
                     "site", "_frozen_importlib", "_frozen_importlib_external", "_imp",
                     "_bootstrap", "_bootstrap_external")
# Every module attribute the gate treats as import machinery, in one place,
# each with how it counts. A binding of any of them counts
# (module_attribute_bindings: an assignment, del, global or nonlocal, an
# import, def, class or parameter of the name, an attribute of the name
# assigned or deleted, a keyword argument of the name or a string literal
# naming it). "named": any name token or string literal naming it counts
# too, wherever it stands (machinery_references), so a binding counts
# either way. "bound": only a binding counts, because nearly every script
# reads it.
MACHINERY_MODULE_ATTRIBUTES = (
    # The module's builtins, which hold __import__, exec and eval.
    ("__builtins__", "named"),
    # The loader that loaded the module, which can load others.
    ("__loader__", "named"),
    # The module's import spec: its loader, and the package (its parent)
    # that the module's relative imports resolve against.
    ("__spec__", "named"),
    # A package's search path, which a package can assign or extend as
    # sys.path can be.
    ("__path__", "named"),
    # The package a module's relative imports resolve against, which a
    # module can assign.
    ("__package__", "named"),
    # The module's name: with __package__ and __spec__ unset, Python takes
    # the package of the module's relative imports from it.
    ("__name__", "bound"),
)
# The built-in import function and the module attributes that count wherever
# they are named: as a name token or a string literal.
MACHINERY_DUNDERS = ("__import__",) + tuple(
    name for name, counts in MACHINERY_MODULE_ATTRIBUTES if counts == "named")
# The constructs that change which module an import loads without naming
# the machinery: the whole set, in one place (namespace_machinery reads
# each). Each counts as the import machinery; what a static reading of them
# cannot see is stated once, in RESIDUAL.
NAMESPACE_MACHINERY = (
    # from <module> import *, absolute or relative: it loads each submodule
    # a package's __all__ names, and binds whatever the module holds.
    ("star import", "from <module> import *"),
    # The import system reads a module's dunder names (__getattr__,
    # __path__, __spec__ and the others), so a binding of one steers what an
    # import of or from the module loads.
    ("dunder binding", "an assignment to or deletion of a dunder name in the module's "
                       "own scope, a global of one, an attribute of that name assigned "
                       "or deleted, or setattr or delattr given one as a string"),
    # Any use of a namespace can bind any name, dunder names included
    # (globals().update(vars(other)) and globals().__init__(vars(other))
    # copy another module's), so every use but reading one named key counts;
    # no list of the methods that change a namespace is kept.
    ("namespace use", "globals(), vars(), locals() or an object's __dict__ used in any "
                      "way other than reading one key written as a string literal"),
)
# The namespaces a namespace use uses: a call of one of these built-ins (with
# any arguments), and an attribute of the name NAMESPACE_ATTRIBUTE. The
# built-ins themselves count too when named other than as a call's function.
NAMESPACE_CALLS = ("globals", "vars", "locals")
NAMESPACE_ATTRIBUTE = "__dict__"
# The calls that bind or delete an attribute named by a string.
ATTRIBUTE_SETTERS = ("setattr", "delattr", "__setattr__", "__delattr__")
# Exemption (named in the module docstring, with its reason): a dunder name
# Python reads from a module only for a star import of it, which counts at
# the importer, so a binding of it alone does not count.
STAR_ONLY_DUNDERS = ("__all__",)
# A comprehension runs in its own scope: its own variables bind there.
COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
# Attributes of the sys module that only the import system's state uses: as
# a name token anywhere, not only after sys.
STATE_NAMES = ("meta_path", "path_hooks", "path_importer_cache")
# Built-ins that run or prepare source text: as a name token that does not
# follow a "." (an attribute of that spelling, such as re.compile, is
# another object).
CODE_BUILTINS = ("exec", "compile", "eval", "execfile")
# Attributes of the sys module that hold the import system's state. Any
# other use of the module than reading an attribute not listed here (and not
# a dunder) counts too, so a second name for it cannot hide one.
SYS_STATE = ("path", "modules", "meta_path", "path_hooks", "path_importer_cache")
# Tokens that name nothing: comments, line breaks inside a statement,
# indentation and the stream's start and end.
UNNAMED_TOKENS = frozenset({tokenize.COMMENT, tokenize.NL, tokenize.INDENT, tokenize.DEDENT,
                            tokenize.ENCODING, tokenize.ENDMARKER})

# The maintainer repository's origin, matched as pre-push-guard.sh matches it.
MAINTAINER_ORIGIN = re.compile(r"[/:]jposluns/grc_library(?:_new)?(?:\.git)?\Z")

# The run_all_audits.sh run_gate opt-in: with this exact line followed by a
# space and the token run_gate passed in RUNNER_ECHO_TOKEN_ENV, the runner
# shows this gate's NOTE lines on a pass (run_gate holds the same string).
RUNNER_ECHO_MARKER = (
    "runner-echo: .claude/skills/corpus-management/tools/run_all_audits.sh shows this gate's advisory lines on a pass"
)
RUNNER_ECHO_TOKEN_ENV = "GRC_RUNNER_ECHO_TOKEN"

RESIDUAL = ("residual: the gate does not read what Python loads at run time: a "
            "file that refers to the import machinery passes only on the "
            "[[dynamic]] allowlist, whose declared loads are checked only for a "
            "cited line of code that names each one, not for what that code "
            "loads at run time, and whose loads beyond the imports rule 11 "
            "reads are complete only as far as the reading behind each "
            "declaration; the run-time loads of test modules that copy or run "
            "repository tools are not fully declared in the load map, and a "
            "separate backlog item covers a probe for them; the ten reads of "
            "the [freeze.files] paths of fleet-inventory.toml that "
            "lint-fleet-byte-binding.py makes (its line 186), and the same "
            "ten reads that fleet_records.py makes (its line 421), are "
            "undeclarable "
            "register-data reads, since their names come from the register's "
            "data and a via cites only a tracked Python file, and they are "
            "covered by this residual (paths built at run time are not seen); "
            "a module a "
            "[[published]] entry names is taken to be "
            "the file it lists, and a module an [[external]] entry names to be "
            "no tracked file; not seen as the import machinery: a name, "
            "attribute or key built at run time (getattr, a subscript or vars() "
            "with a computed name), or given as a string (getattr(os, \"sys\")), "
            "on an object other than the names the gate looks for, the import "
            "system reached through object introspection (__subclasses__, "
            "__globals__, frames, gc), a module namespace reached without "
            "naming globals, vars, locals or __dict__ (a frame's f_globals, a "
            "function's __globals__, getattr(m, \"__dict__\"), "
            "sys.modules[...].__dict__ read through another name, or a "
            "namespace a function receives as an argument from another file), "
            "a dunder name given to setattr or delattr as a computed name, a "
            "library function that imports by a "
            "name or path internally (unittest loaders and discovery, "
            "unittest.mock.patch targets, pickle, logging.config, pydoc.locate, "
            "multiprocessing, third-party plugin and entry-point loaders) or "
            "runs source text internally (code, codeop, timeit, doctest, pdb "
            "and breakpoint(), typing's evaluation of string annotations), a "
            "code object built from bytes (marshal, types.CodeType), code run "
            "in another process (subprocess, os.exec*, a shebang), interpreter "
            "start-up hooks (.pth files, sitecustomize, PYTHONPATH, "
            "PYTHONSTARTUP) and native code (ctypes); paths built at run time "
            "(an environment variable, a glob, a function argument, a call) are "
            "not seen, nor is code inside a string or a shell script, nor a "
            "directory named without a file; text that names a path outside "
            ".claude/ is not a load unless a Markdown link or a Python import "
            "or string resolves to it; a load whose target is untracked or "
            "absent is not checked here; which paths are maintainer-only is the "
            "placement rule file's decision: a V entry records it for one path "
            "and is not checked against that file, and a maintainer-only file "
            "that a P, D or R entry classifies passes; this repository is told "
            "from a fork only by whether the fork declaration is tracked, and "
            "only a clone whose origin names the maintainer repository is "
            "refused for tracking it; in a fork, a load from a shipped file "
            "into the fork's own file is not checked when the [[unshipped]] "
            "list names the pair; the executable split run (a read-only plugin "
            "copy and a project copy, each running the gates) is not part of "
            "this gate; the check is static and cannot see every way a module "
            "can steer an import: known gaps, for which this advisory gate "
            "reports nothing, are a dunder name bound by := in a lambda default "
            "inside a comprehension ([lambda x=(__getattr__ := f): x for i in "
            "s]), globals() or vars() called as an attribute of another object "
            "(b.globals() with b the builtins module, reached as "
            "print.__self__), the exemption for reading one key applied to "
            "another module's namespace (vars(os)[\"sys\"]), whose reason holds "
            "only for a module's own namespace, and a cited text cut off inside "
            "a longer name (pkg.cafe cited where the line holds "
            "pkg.cafeteria), since the whole-word check reads only the cited "
            "text's own edges")

class Unreadable(Exception):
    """An input the gate cannot evaluate (exit 2)."""


# ----------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------

def tracked_paths(root: Path) -> list[str]:
    """Sorted repository-relative paths ``git ls-files`` reports for ``root``."""
    refusal = lint_common.require_own_git_dir(root)
    if refusal is not None:
        raise Unreadable(f"the git file listing: {refusal}")
    try:
        proc = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                              capture_output=True, check=False)
    except OSError as exc:
        raise Unreadable("the git file listing: git could not run: "
                         f"{exc.strerror or exc}") from exc
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace").strip()
        raise Unreadable("the git file listing: git ls-files exited "
                         f"{proc.returncode}: {detail}")
    names = sorted({name for name in proc.stdout.decode("utf-8", errors="surrogateescape")
                    .split("\0") if name})
    if not any(name.startswith(SCOPE) for name in names):
        raise Unreadable("the git file listing: no tracked file under .claude/")
    return names


def origin_url(root: Path) -> str | None:
    """The ``origin`` remote URL git reports for ``root``, or None if none."""
    try:
        proc = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"],
                              capture_output=True, check=False)
    except OSError as exc:
        raise Unreadable("the origin remote: git could not run: "
                         f"{exc.strerror or exc}") from exc
    if proc.returncode != 0:
        return None
    return proc.stdout.decode("utf-8", errors="replace").strip()


def read_regular(root: Path, rel: str) -> bytes:
    """The bytes of the regular file ``rel`` under ``root``, or Unreadable."""
    full = os.path.join(root, rel)
    try:
        mode = os.lstat(full).st_mode
    except OSError as exc:
        raise Unreadable(f"{rel}: {exc.strerror or exc}") from exc
    if not stat.S_ISREG(mode):
        raise Unreadable(f"{rel}: not a regular file")
    try:
        with open(full, "rb") as fh:
            return fh.read()
    except OSError as exc:
        raise Unreadable(f"{rel}: {exc.strerror or exc}") from exc


def check_openable(root: Path, rel: str, role: str) -> None:
    """Unreadable unless ``rel`` is a regular file that opens for reading."""
    full = os.path.join(root, rel)
    try:
        mode = os.lstat(full).st_mode
        if not stat.S_ISREG(mode):
            raise Unreadable(f"{role} {rel}: not a regular file")
        with open(full, "rb"):
            pass
    except OSError as exc:
        raise Unreadable(f"{role} {rel}: {exc.strerror or exc}") from exc


def read_toml(root: Path, rel: str) -> dict:
    data = read_regular(root, rel)
    try:
        return tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise Unreadable(f"{rel}: not valid UTF-8 TOML: {exc}") from exc


def _plain_relative(value: str) -> bool:
    return (bool(value) and not value.startswith("/") and "\\" not in value
            and all(part not in ("", ".", "..") for part in value.rstrip("/").split("/")))


def parse_destinations(doc: dict) -> list[dict]:
    """The validated destination entries, or Unreadable."""
    where = DESTINATIONS_PATH
    if "never" in doc:
        raise Unreadable(f"{where}: a [never] table is not allowed: this gate does not "
                         "define maintainer-only paths (the placement rule file does)")
    if set(doc) - {"schema", "path"} or doc.get("schema") != 1:
        raise Unreadable(f"{where}: the top level holds schema = 1 and [[path]] only")
    entries = doc.get("path")
    if not isinstance(entries, list) or not entries:
        raise Unreadable(f"{where}: no [[path]] entry")
    for index, entry in enumerate(entries, start=1):
        label = f"{where}: [[path]] entry {index}"
        if not isinstance(entry, dict) or set(entry) - DEST_KEYS:
            raise Unreadable(f"{label}: the allowed keys are {sorted(DEST_KEYS)}")
        for key in ("match", "destination", "location"):
            if not isinstance(entry.get(key), str):
                raise Unreadable(f"{label}: {key} must be a string")
        for key in ("open", "note"):
            if key in entry and (not isinstance(entry[key], str) or not entry[key].strip()):
                raise Unreadable(f"{label}: {key} must be a nonempty string")
        if entry["destination"] not in CODES:
            raise Unreadable(f"{label}: destination {entry['destination']!r} is not one "
                             f"of {', '.join(CODES)}")
        if not _plain_relative(entry["match"]):
            raise Unreadable(f"{label}: match {entry['match']!r} is not a plain "
                             "repository-relative path")
        if entry["match"].endswith("/") != entry["location"].endswith("/"):
            raise Unreadable(f"{label}: a directory match needs a directory location "
                             "(both end in /), an exact match an exact location")
        if "adopter" in entry:
            if entry["adopter"] is not True:
                raise Unreadable(f"{label}: adopter must be true when present")
            if (not entry["match"].endswith("/") or entry["destination"] != "R"
                    or entry["location"] != entry["match"]):
                raise Unreadable(f"{label}: an adopter area is a directory prefix with "
                                 "destination R that stays where it is "
                                 "(location equal to match)")
            if entry["match"] not in ADOPTER_AREAS:
                raise Unreadable(f"{label}: adopter area {entry['match']!r} is not one of "
                                 f"{', '.join(ADOPTER_AREAS)}")
    return entries


def parse_fork(doc: dict, entries: list[dict]) -> list[str]:
    """The validated ``own`` entries of the fork declaration, or Unreadable."""
    where = FORK_PATH
    if set(doc) - {"schema", "own"} or doc.get("schema") != 1:
        raise Unreadable(f"{where}: the top level holds schema = 1 and own only")
    own = doc.get("own")
    if not isinstance(own, list) or not all(isinstance(item, str) for item in own):
        raise Unreadable(f"{where}: own must be a list of strings")
    areas = [entry["match"] for entry in entries if entry.get("adopter")]
    for item in own:
        if not _plain_relative(item):
            raise Unreadable(f"{where}: own entry {item!r} is not a plain "
                             "repository-relative path")
        if not any(item.startswith(area) for area in areas):
            raise Unreadable(f"{where}: own entry {item!r} is not inside an adopter "
                             f"area of {DESTINATIONS_PATH}")
    if len(set(own)) != len(own):
        raise Unreadable(f"{where}: own names a path twice")
    return own


def _parse_named(doc: dict, table: str, keys: frozenset, lists: tuple) -> list[dict]:
    """The validated ``[[table]]`` entries of the load map, or Unreadable.

    Each holds a ``source`` file, an optional nonempty ``note``, string keys
    and the list-of-strings keys named in ``lists``.
    """
    where = LOAD_MAP_PATH
    entries = doc.get(table, [])
    if not isinstance(entries, list):
        raise Unreadable(f"{where}: {table} must be an array of tables")
    for index, entry in enumerate(entries, start=1):
        label = f"{where}: [[{table}]] entry {index}"
        if not isinstance(entry, dict) or set(entry) - keys:
            raise Unreadable(f"{label}: the allowed keys are {sorted(keys)}")
        for key in sorted(keys - {"note"}):
            value = entry.get(key)
            if key in lists:
                if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
                    raise Unreadable(f"{label}: {key} must be a list of strings")
                paths = value
            else:
                if not isinstance(value, str):
                    raise Unreadable(f"{label}: {key} must be a string")
                paths = (value,)
            for path in paths:
                if not _plain_relative(path) or path.endswith("/"):
                    raise Unreadable(f"{label}: {key} {path!r} is not a plain "
                                     "repository-relative file path")
        if "note" in entry and (not isinstance(entry["note"], str)
                                or not entry["note"].strip()):
            raise Unreadable(f"{label}: note must be a nonempty string")
    return entries


def _plain_file(value) -> bool:
    return isinstance(value, str) and _plain_relative(value) and not value.endswith("/")


def parse_dynamic(doc: dict) -> list[dict]:
    """The validated ``[[dynamic]]`` entries, or Unreadable.

    Each holds a ``source`` file, a nonempty ``note`` and a nonempty list of
    declared loads, each a table of exactly ``path`` (a file), ``line`` (a
    line number, counted from 1, of the cited file: the source, or the file
    ``via`` names when it is given) and ``text`` (text that line holds),
    and an optional ``via``: a plain repository-relative path of a file
    other than the source, which ``check_declared_lines`` reports as a
    finding when it is not a tracked Python load source.
    """
    where = LOAD_MAP_PATH
    entries = doc.get("dynamic", [])
    if not isinstance(entries, list):
        raise Unreadable(f"{where}: dynamic must be an array of tables")
    for index, entry in enumerate(entries, start=1):
        label = f"{where}: [[dynamic]] entry {index}"
        if not isinstance(entry, dict) or set(entry) - DYNAMIC_KEYS:
            raise Unreadable(f"{label}: the allowed keys are {sorted(DYNAMIC_KEYS)}")
        if not _plain_file(entry.get("source")):
            raise Unreadable(f"{label}: source {entry.get('source')!r} is not a plain "
                             "repository-relative file path")
        label = f"{label} ({entry['source']})"
        note = entry.get("note")
        if not isinstance(note, str) or not note.strip():
            raise Unreadable(f"{label}: note must say what the run-time loads are and "
                             "how they were declared")
        loads = entry.get("loads")
        if not isinstance(loads, list):
            raise Unreadable(f"{label}: loads must be a list of declared loads")
        if not loads:
            raise Unreadable(f"{label}: declares no loads; an allowlist entry with no "
                             "declared loads is refused: declare, from reading the "
                             "source, each tracked file its run-time loads load")
        for number, load in enumerate(loads, start=1):
            item = f"{label}: declared load {number}"
            if (not isinstance(load, dict) or not DECLARED_KEYS <= set(load)
                    or set(load) - DECLARED_KEYS - {"via"}):
                raise Unreadable(f"{item}: a declared load is a table of "
                                 f"{sorted(DECLARED_KEYS)} and an optional via: the file, "
                                 "the line that names it, text that line holds naming it, "
                                 "and the file holding that line when it is not the source")
            if not _plain_file(load["path"]):
                raise Unreadable(f"{item}: path {load['path']!r} is not a plain "
                                 "repository-relative file path")
            if "via" in load and (not _plain_file(load["via"])
                                  or load["via"] == entry["source"]):
                raise Unreadable(f"{item} ({load['path']}): via {load['via']!r} is not a "
                                 "plain repository-relative path of another file")
            line = load["line"]
            if isinstance(line, bool) or not isinstance(line, int) or line < 1:
                raise Unreadable(f"{item} ({load['path']}): line must be a line number "
                                 "of the source, counted from 1")
            text = load["text"]
            if (not isinstance(text, str) or not text.strip() or text != text.strip()
                    or "\n" in text or "\r" in text):
                raise Unreadable(f"{item} ({load['path']}): text must be nonempty text "
                                 "of the cited line, with no surrounding space")
        paths = [load["path"] for load in loads]
        if len(set(paths)) != len(paths):
            raise Unreadable(f"{label}: loads names a file twice")
    return entries


def _parse_modules(doc: dict, table: str, keys: frozenset) -> list[dict]:
    """The validated ``[[published]]`` or ``[[external]]`` entries, or Unreadable."""
    where = LOAD_MAP_PATH
    entries = doc.get(table, [])
    if not isinstance(entries, list):
        raise Unreadable(f"{where}: {table} must be an array of tables")
    seen: set[str] = set()
    for index, entry in enumerate(entries, start=1):
        label = f"{where}: [[{table}]] entry {index}"
        if not isinstance(entry, dict) or set(entry) != keys:
            raise Unreadable(f"{label}: the keys are exactly {sorted(keys)}")
        module = entry["module"]
        if not isinstance(module, str) or not module.isidentifier():
            raise Unreadable(f"{label}: module {module!r} is not a top-level module name")
        if module in seen:
            raise Unreadable(f"{label}: module {module} is named twice")
        seen.add(module)
        for key in sorted(keys - {"module", "note"}):
            if not _plain_file(entry[key]):
                raise Unreadable(f"{label}: {key} {entry[key]!r} is not a plain "
                                 "repository-relative file path")
        if not isinstance(entry["note"], str) or not entry["note"].strip():
            raise Unreadable(f"{label}: note must be a nonempty string")
    return entries


def parse_load_map(doc: dict):
    """The validated (load, unshipped, dynamic, published, external) entries,
    or Unreadable."""
    where = LOAD_MAP_PATH
    tables = {"schema", "load", "unshipped", "dynamic", "published", "external"}
    if set(doc) - tables or doc.get("schema") != 1:
        raise Unreadable(f"{where}: the top level holds schema = 1, [[load]], "
                         "[[unshipped]], [[dynamic]], [[published]] and [[external]] only")
    unshipped = _parse_named(doc, "unshipped", UNSHIPPED_KEYS, ())
    dynamic = parse_dynamic(doc)
    published = _parse_modules(doc, "published", PUBLISHED_KEYS)
    external = _parse_modules(doc, "external", EXTERNAL_KEYS)
    loads = doc.get("load", [])
    if not isinstance(loads, list):
        raise Unreadable(f"{where}: load must be an array of tables")
    routes = {f"{a}->{b}" for a in CODES for b in CODES if a != b}
    for index, entry in enumerate(loads, start=1):
        label = f"{where}: [[load]] entry {index}"
        if not isinstance(entry, dict) or set(entry) - LOAD_KEYS:
            raise Unreadable(f"{label}: the allowed keys are {sorted(LOAD_KEYS)}")
        for key in ("source", "target", "route"):
            if not isinstance(entry.get(key), str):
                raise Unreadable(f"{label}: {key} must be a string")
        if "note" in entry and (not isinstance(entry["note"], str)
                                or not entry["note"].strip()):
            raise Unreadable(f"{label}: note must be a nonempty string")
        if not _plain_relative(entry["source"]) or not _plain_relative(entry["target"]):
            raise Unreadable(f"{label}: source and target must be plain "
                             "repository-relative paths")
        for key in ("source", "target"):
            if entry[key].endswith("/"):
                raise Unreadable(f"{label}: {key} {entry[key]!r} is a directory "
                                 f"prefix; an entry names one {key} file, because a "
                                 "prefix would also cover loads that later files add")
        if entry["route"] not in routes:
            raise Unreadable(f"{label}: route {entry['route']!r} is not SOURCE->TARGET "
                             f"with two different codes of {', '.join(CODES)}")
    return loads, unshipped, dynamic, published, external


# ----------------------------------------------------------------------
# Classification and the in-memory split
# ----------------------------------------------------------------------

def _covers(match: str, path: str) -> bool:
    return path.startswith(match) if match.endswith("/") else path == match


def classify(entries: list[dict], path: str) -> dict | None:
    """The winning entry for ``path``: an exact entry, else the longest prefix."""
    best = None
    for entry in entries:
        match = entry["match"]
        if not _covers(match, path):
            continue
        if not match.endswith("/"):
            return entry
        if best is None or len(match) > len(best["match"]):
            best = entry
    return best


def location(entry: dict, path: str) -> str:
    """The phase C location of ``path`` under its winning ``entry``."""
    if entry["match"].endswith("/"):
        return entry["location"] + path[len(entry["match"]):]
    return entry["location"]


def load_sources(tracked: list[str]) -> list[str]:
    """The tracked files read for loads, declaration files excluded."""
    out = []
    for rel in tracked:
        if rel in DECLARATIONS:
            continue
        in_scope = rel.startswith(SCOPE) and (
            rel.endswith(SOURCE_SUFFIXES)
            or (rel.startswith(GIT_HOOK_DIR) and "/" not in rel[len(GIT_HOOK_DIR):]))
        extra = rel in EXTRA_SOURCES or (
            rel.startswith(WORKFLOW_DIR) and rel.endswith(WORKFLOW_SUFFIXES)
            and "/" not in rel[len(WORKFLOW_DIR):])
        if in_scope or extra:
            out.append(rel)
    return out


def check_classification(tracked: list[str], entries: list[dict],
                         own: list[str] | None, sources: list[str],
                         loads: set[tuple[str, str]]):
    """Return (findings, destination by path, OPEN entries, adopter paths, notes).

    ``own`` is None in this repository (no fork declaration tracked) and the
    fork declaration's ``own`` entries in a fork.
    """
    findings: list[str] = []
    notes: list[str] = []
    seen: dict[str, int] = {}
    for index, entry in enumerate(entries, start=1):
        if entry["match"] in seen:
            findings.append(f"{DESTINATIONS_PATH}: entries {seen[entry['match']]} and "
                            f"{index} both match {entry['match']!r}")
        seen.setdefault(entry["match"], index)
    loaders: dict[str, str] = {}
    for source, target in sorted(loads):
        loaders.setdefault(target, source)
    must = sorted({path for path in tracked if path.startswith(SCOPE)}
                  | {path for path in sources if not path.startswith(SCOPE)}
                  | set(loaders))
    dest: dict[str, str] = {}
    used: set[int] = set()
    adopter_paths: dict[str, str] = {}
    own_used: set[str] = set()
    trees: dict[tuple[str, str], str] = {}
    for path in must:
        entry = classify(entries, path)
        if entry is None:
            if path.startswith(SCOPE) or path in sources:
                findings.append(f"{path}: unclassified: no {DESTINATIONS_PATH} entry "
                                "matches it")
            else:
                findings.append(f"{path}: unclassified load target: no "
                                f"{DESTINATIONS_PATH} entry matches it, and "
                                f"{loaders[path]} loads it")
            continue
        used.add(id(entry))
        dest[path] = entry["destination"]
        if entry.get("adopter"):
            covering = [item for item in (own or ()) if _covers(item, path)]
            if covering:
                adopter_paths[path] = entry["match"]
                own_used.update(covering)
            elif own is None:
                findings.append(f"{path}: unclassified: only the adopter area "
                                f"{entry['match']} matches it, and this repository "
                                f"(no {FORK_PATH} tracked) gives every file it ships "
                                f"its own {DESTINATIONS_PATH} entry; a fork lists its "
                                f"own files in {FORK_PATH} (own) instead, as the "
                                "adopter guide says")
            else:
                findings.append(f"{path}: unclassified: only the adopter area "
                                f"{entry['match']} matches it; list it in {FORK_PATH} "
                                "own if it is this fork's own file")
        where = location(entry, path)
        if not _plain_relative(where):
            findings.append(f"{path}: phase C location {where!r} is not a plain "
                            "relative path")
            continue
        key = (TREES[entry["destination"]], where)
        if key in trees:
            findings.append(f"{path}: split collision: {trees[key]} also lands at "
                            f"{where!r} in {key[0]}")
        else:
            trees[key] = path
    for index, entry in enumerate(entries, start=1):
        if id(entry) not in used and not entry.get("adopter"):
            text = (f"{DESTINATIONS_PATH}: entry {index} ({entry['match']!r}) "
                    "classifies no tracked path")
            if own is None:
                findings.append(text + " (stale)")
            else:
                notes.append(text + " (this fork removed what it matched)")
    for item in own or ():
        if item not in own_used:
            findings.append(f"{FORK_PATH}: own entry {item!r} covers no path that only an "
                            "adopter area classifies (stale)")
    opened = [entry for entry in entries if "open" in entry]
    return findings, dest, opened, adopter_paths, notes


# ----------------------------------------------------------------------
# Load discovery
# ----------------------------------------------------------------------

def _resolve(base_dir: str, ref: str, tracked: set[str]) -> str | None:
    if not ref or ref.startswith(("/", "http:", "https:", "mailto:")):
        return None
    candidate = posixpath.normpath(posixpath.join(base_dir, ref))
    return candidate if candidate in tracked else None


def _path_tokens(text: str, tracked: set[str]):
    for match in PATH_TOKEN.finditer(text):
        token = match.group(0).rstrip(".")
        if token in tracked:
            yield token


def _inside(path: str | None) -> str | None:
    """``path`` normalized, or None when it leaves the repository root."""
    if path is None:
        return None
    norm = posixpath.normpath(path) if path else "."
    if norm == ".." or norm.startswith("../") or norm.startswith("/"):
        return None
    return "" if norm == "." else norm


def _parent(path: str | None) -> str | None:
    if path is None or path in ("", "."):
        return None
    return posixpath.dirname(path)


def tracked_dirs(tracked: set[str]) -> frozenset[str]:
    """Every directory that holds a tracked file, at any depth."""
    dirs: set[str] = set()
    for rel in tracked:
        parent = posixpath.dirname(rel)
        while parent and parent not in dirs:
            dirs.add(parent)
            parent = posixpath.dirname(parent)
    return frozenset(dirs)


def _module_files(search_dir: str, dotted: str, tracked: set[str],
                  dirs: frozenset[str]) -> list[str]:
    """Tracked files that importing ``dotted`` from ``search_dir`` loads.

    A directory with an ``__init__.py`` is a regular package (its
    ``__init__.py`` loads); one with tracked files but no ``__init__.py`` is
    a namespace package, which Python imports through without a file.
    """
    found: list[str] = []
    here = search_dir
    for part in dotted.split("."):
        if not part:
            return found
        module = posixpath.join(here, part + ".py") if here else part + ".py"
        package = posixpath.join(here, part) if here else part
        init = posixpath.join(package, "__init__.py")
        if init in tracked:
            found.append(init)
            here = package
            continue
        if module in tracked:
            found.append(module)
            return found
        if package in dirs:
            here = package
            continue
        return found
    return found


def _resolution(search_dir: str, dotted: str, tracked: set[str],
                dirs: frozenset[str]) -> tuple[str | None, bool]:
    """How importing ``dotted`` from ``search_dir`` resolves to tracked files:
    ``package``, ``module`` or ``namespace`` (a directory with tracked files
    and no ``__init__.py``) for its last name, or None when a name of it is
    none of these there; and whether a namespace package lies on the way
    (the last name included). Searched in the order Python searches one
    directory: a package, then a module, then a namespace package."""
    here = search_dir
    through = False
    kind: str | None = None
    parts = dotted.split(".")
    for number, part in enumerate(parts, start=1):
        if not part:
            return None, through
        package = posixpath.join(here, part) if here else part
        module = posixpath.join(here, part + ".py") if here else part + ".py"
        if posixpath.join(package, "__init__.py") in tracked:
            kind = "package"
        elif module in tracked:
            return ("module" if number == len(parts) else None), through
        elif package in dirs:
            kind = "namespace"
            through = True
        else:
            return None, through
        here = package
    return kind, through


# The type-parameter nodes this Python has (3.12 and later).
TYPE_PARAMS = tuple(getattr(ast, name) for name in ("TypeVar", "ParamSpec", "TypeVarTuple")
                    if hasattr(ast, name))


def module_attribute_bindings(tree: ast.Module) -> list[tuple[int, str]]:
    """(line, shown text) of every binding in ``tree`` of a name that
    ``MACHINERY_MODULE_ATTRIBUTES`` lists.

    Deliberately broad: an assignment to the name in any form (plain,
    augmented, annotated, ``:=``, a ``for``, ``with``, ``except`` or
    match-capture target), a ``del``, ``global`` or ``nonlocal`` of it, an
    import, ``def``, ``class``, parameter or type parameter of that name,
    an attribute of that name assigned or deleted, a keyword argument of
    that name and a string literal naming it (a key or an attribute name
    given as a string) all count, in any scope. Python's parser has
    already normalized every identifier in ``tree`` with NFKC; a string
    literal is compared as Python reads it, unnormalized.
    """
    watched = frozenset(name for name, _counts in MACHINERY_MODULE_ATTRIBUTES)
    found: set[tuple[int, str]] = set()
    for node in ast.walk(tree):
        names: list[str | None] = []
        literal = False
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            names = [node.id]
        elif isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load):
            names = [node.attr]
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            names = list(node.names)
        elif isinstance(node, ast.alias):
            names = [node.asname or node.name.split(".")[0]]
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names = [node.name]
        elif isinstance(node, ast.arg):
            names = [node.arg]
        elif isinstance(node, ast.ExceptHandler):
            names = [node.name]
        elif isinstance(node, ast.keyword):
            names = [node.arg]
        elif isinstance(node, (ast.MatchAs, ast.MatchStar)):
            names = [node.name]
        elif isinstance(node, ast.MatchMapping):
            names = [node.rest]
        elif TYPE_PARAMS and isinstance(node, TYPE_PARAMS):
            names = [node.name]
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            names, literal = [node.value], True
        for name in names:
            if name in watched:
                found.add((getattr(node, "lineno", 0), repr(name) if literal else name))
    return sorted(found)


def _steering_dunder(name) -> bool:
    """Whether ``name`` is a dunder name whose binding counts (not ``__all__``)."""
    return (isinstance(name, str) and len(name) > 4 and name.startswith("__")
            and name.endswith("__") and name not in STAR_ONLY_DUNDERS)


def _comprehension_walrus_targets(node: ast.AST) -> list[ast.AST]:
    """The target of every ``:=`` in the comprehension ``node`` outside its
    first iterable (which runs in the scope around it), nested
    comprehensions included and function, lambda and class bodies left out:
    a ``:=`` in a comprehension binds in the scope around the comprehension,
    not in the comprehension's own."""
    found: list[ast.AST] = []
    first = node.generators[0].iter
    stack = [child for child in ast.iter_child_nodes(node)]
    while stack:
        child = stack.pop()
        if child is first:
            continue
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda,
                              ast.ClassDef)):
            continue
        if isinstance(child, ast.NamedExpr):
            found.append(child.target)
        stack.extend(ast.iter_child_nodes(child))
    return found


def _module_scope(tree: ast.Module) -> list[ast.AST]:
    """Every node of ``tree`` that runs in the module's own scope, so that
    only a module-level binding is read as one: function and lambda bodies
    and parameters, class bodies, and a comprehension's own scope (its
    variables, element and conditions) are left out (their names bind
    elsewhere), while a ``def`` or ``class`` statement itself, its
    decorators, defaults and bases, a comprehension's first iterable, and
    the target of a ``:=`` inside a comprehension (which binds in the scope
    around it) are kept."""
    found: list[ast.AST] = []
    stack: list[ast.AST] = [tree]
    while stack:
        node = stack.pop()
        found.append(node)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            children = list(getattr(node, "decorator_list", ())) + list(node.args.defaults) \
                + [value for value in node.args.kw_defaults if value is not None]
        elif isinstance(node, ast.ClassDef):
            children = list(node.decorator_list) + list(node.bases) \
                + [keyword.value for keyword in node.keywords]
        elif isinstance(node, COMPREHENSIONS):
            children = [node.generators[0].iter] + _comprehension_walrus_targets(node)
        else:
            children = list(ast.iter_child_nodes(node))
        stack.extend(children)
    return found


def namespace_machinery(tree: ast.Module) -> list[tuple[int, str]]:
    """(line, shown text) of every construct ``NAMESPACE_MACHINERY`` lists.

    Deliberately broad: a star import of any module; a binding of a dunder
    name in a module's namespace (a binding in the module's own scope in any
    form, ``_module_scope``, a ``global`` of one in any scope, an attribute
    of that name assigned or deleted on any object, and ``setattr``,
    ``delattr``, ``__setattr__`` or ``__delattr__`` given one as a string
    literal); and, in any scope, a use of ``globals()``, ``vars(...)``,
    ``locals()`` or an object's ``__dict__`` other than reading one key
    written as a string literal (any call on it, any use of it as a value,
    any assignment or deletion through it), and the built-in ``globals``,
    ``vars`` or ``locals`` named other than as the function of a call. No
    list of methods is kept: every use but that read counts. The two
    exemptions, each with its reason in the module docstring: a binding of
    ``__all__`` (``STAR_ONLY_DUNDERS``) and that read. Python's parser has
    already normalized every identifier in ``tree`` with NFKC.
    """
    found: set[tuple[int, str]] = set()
    parents: dict[ast.AST, ast.AST] = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node

    def add(node: ast.AST, shown: str) -> None:
        found.add((getattr(node, "lineno", 0), shown))

    def namespace(node) -> bool:
        return ((isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                 and node.func.id in NAMESPACE_CALLS)
                or (isinstance(node, ast.Attribute) and node.attr == NAMESPACE_ATTRIBUTE))

    def one_key_read(node) -> bool:
        parent = parents.get(node)
        return (isinstance(parent, ast.Subscript) and parent.value is node
                and isinstance(parent.ctx, ast.Load)
                and isinstance(parent.slice, ast.Constant)
                and isinstance(parent.slice.value, str))

    for node in _module_scope(tree):
        names: list[str | None] = []
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            names = [node.id]
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names = [node.name]
        elif isinstance(node, ast.alias):
            names = [node.asname or node.name.split(".")[0]]
        elif isinstance(node, ast.ExceptHandler):
            names = [node.name]
        elif isinstance(node, (ast.MatchAs, ast.MatchStar)):
            names = [node.name]
        elif isinstance(node, ast.MatchMapping):
            names = [node.rest]
        for name in names:
            if _steering_dunder(name):
                add(node, name)
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and any(alias.name == "*" for alias in node.names):
            add(node, ast.unparse(node))
        elif isinstance(node, ast.Global):
            for name in node.names:
                if _steering_dunder(name):
                    add(node, f"global {name}")
        elif isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load):
            if _steering_dunder(node.attr):
                add(node, ast.unparse(node))
        elif isinstance(node, ast.Call) and isinstance(node.func, (ast.Name, ast.Attribute)):
            func = node.func.id if isinstance(node.func, ast.Name) else node.func.attr
            if func in ATTRIBUTE_SETTERS and any(
                    isinstance(arg, ast.Constant) and _steering_dunder(arg.value)
                    for arg in node.args):
                add(node, ast.unparse(node.func))
        # A use of a namespace other than reading one named key, shown with
        # what uses it (globals().update, globals()[x]).
        parent = parents.get(node)
        if namespace(node) and not one_key_read(node):
            holder = (parent if isinstance(parent, (ast.Attribute, ast.Subscript))
                      and parent.value is node else node)
            add(node, ast.unparse(holder))
        elif (isinstance(node, ast.Name) and node.id in NAMESPACE_CALLS
              and not (isinstance(parent, ast.Call) and parent.func is node)):
            add(node, node.id)
    return sorted((line, shown if len(shown) <= 100 else shown[:97] + "...")
                  for line, shown in found)


def machinery_references(tree: ast.Module, text: str, rel: str) -> list[tuple[int, str]]:
    """(line, source text) of every reference ``text`` makes to the import machinery.

    Deliberately broad (see the module docstring): every name token is read,
    wherever it stands and whatever syntactic form holds it, so no alias,
    nested binding, keyword argument, match pattern or other spelling hides
    one, and nothing is read for what it loads. Each name token is
    compared normalized with NFKC, as Python reads an identifier, so a
    look-alike spelling is the name it stands for. String literals are read
    from ``tree``, the same text parsed, so their value is the one Python
    reads. A reference inside an import statement is shown as that
    statement, any other as its name. A binding of a module attribute
    ``MACHINERY_MODULE_ATTRIBUTES`` lists counts too
    (``module_attribute_bindings``), as does each construct
    ``NAMESPACE_MACHINERY`` lists (``namespace_machinery``).
    """
    named = frozenset(MACHINERY_MODULES) | frozenset(MACHINERY_DUNDERS) | frozenset(STATE_NAMES)
    try:
        tokens = [token for token in tokenize.generate_tokens(io.StringIO(text).readline)
                  if token.type not in UNNAMED_TOKENS]
    except (tokenize.TokenError, SyntaxError) as exc:
        raise Unreadable(f"{rel}: cannot read as Python tokens: {exc}") from exc
    lines = text.split("\n")
    # Python normalizes an identifier with NFKC (a mathematical or full-width
    # letter reads as the ASCII letter), so each name token is compared so.
    names = [unicodedata.normalize("NFKC", token.string) if token.type == tokenize.NAME
             else token.string for token in tokens]

    def word(index: int) -> str | None:
        if 0 <= index < len(tokens) and tokens[index].type in (tokenize.NAME, tokenize.OP):
            return names[index]
        return None

    def ends_statement(index: int) -> bool:
        return tokens[index].type == tokenize.NEWLINE or word(index) == ";"

    # The import statement (first and last token) each token stands in.
    clause: dict[int, tuple[int, int]] = {}
    index = 0
    while index < len(tokens):
        if (word(index) in ("import", "from") and tokens[index].type == tokenize.NAME
                and (index == 0 or ends_statement(index - 1) or word(index - 1) == ":")):
            last = index
            while last + 1 < len(tokens) and not ends_statement(last + 1):
                last += 1
            for inside in range(index, last + 1):
                clause[inside] = (index, last)
            index = last + 1
            continue
        index += 1

    def shown(index: int, name: str) -> str:
        if index not in clause:
            return name
        first, last = clause[index]
        (row, col), (end_row, end_col) = tokens[first].start, tokens[last].end
        raw = "\n".join(lines[row - 1:end_row])
        raw = raw[col:len(raw) - len(lines[end_row - 1]) + end_col]
        return " ".join(raw.split())

    # The names an import binds to sys with "as".
    sys_names = {"sys"}
    for index in range(len(tokens) - 2):
        if (index in clause and word(index) == "sys" and word(index + 1) == "as"
                and tokens[index + 2].type == tokenize.NAME):
            sys_names.add(names[index + 2])

    found: set[tuple[int, str]] = set()

    def add(line: int, source: str) -> None:
        found.add((line, source if len(source) <= 100 else source[:97] + "..."))

    for index, token in enumerate(tokens):
        if token.type != tokenize.NAME:
            continue
        name = names[index]
        after_dot = word(index - 1) == "."
        if name in named or (name in CODE_BUILTINS and not after_dot):
            add(token.start[0], shown(index, name))
            continue
        if name not in sys_names:
            continue
        if word(index + 1) == "." and index + 2 < len(tokens) \
                and tokens[index + 2].type == tokenize.NAME:
            attribute = names[index + 2]
            if attribute in SYS_STATE or attribute.startswith("__"):
                add(token.start[0], shown(index, f"{name}.{attribute}"))
            continue
        if index in clause and not after_dot:
            # Imported or bound by an import: only a from-import of sys's
            # state, a dunder or * from it counts.
            first, last = clause[index]
            if name == "sys" and word(index - 1) == "from" and index - 1 == first:
                rest = [names[k] for k in range(index + 2, last + 1)]
                if any(item in SYS_STATE or item == "*" or item.startswith("__")
                       for item in rest):
                    add(token.start[0], shown(index, name))
            continue
        add(token.start[0], shown(index, name))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            value = node.value
            parts = value.split(".")
            if value in named or (parts[0] in MACHINERY_MODULES and len(parts) > 1
                                  and all(part.isidentifier() for part in parts)):
                add(getattr(node, "lineno", 0), repr(value))
    for line, source in module_attribute_bindings(tree):
        add(line, source)
    for line, source in namespace_machinery(tree):
        add(line, source)
    return sorted(found)


def _python_targets(rel: str, text: str, tracked: set[str], dirs: frozenset[str],
                    refs: list[tuple[int, str]] | None = None,
                    unresolved: list[tuple[int, str]] | None = None):
    """Yield the tracked files ``rel`` loads by its imports and string constants.

    Each reference to the import machinery is appended to ``refs`` as (line,
    source text); what it loads is not read (the [[dynamic]] allowlist
    declares that). Each absolute import of a module that is not in the
    standard library and resolves to no tracked file is appended to
    ``unresolved`` as (line, module, names), ``names`` being the names a
    ``from`` import imports (rule 11). An import of a namespace package,
    absolute or relative, bare or ``from``, resolves only when every name it
    imports is a tracked module or package in the package portion it is
    searched in (for a relative import, the one that holds ``rel``); a
    ``from`` import of one appends each imported name that is not as the
    module ``package.name`` (``.package.name`` for a relative import).
    """
    base_dir = posixpath.dirname(rel)
    try:
        tree = ast.parse(text, filename=rel)
    except (SyntaxError, ValueError, MemoryError) as exc:
        raise Unreadable(f"{rel}: cannot parse as Python: {exc}") from exc
    if refs is not None:
        refs.extend(machinery_references(tree, text, rel))

    def note_unresolved(line: int, dotted: str, resolved: bool,
                        names: tuple[str, ...] = ()) -> None:
        if (unresolved is not None and not resolved
                and dotted.split(".")[0] not in STDLIB):
            unresolved.append((line, dotted, names))

    def note_relative(node: ast.ImportFrom, package: str, regular: bool) -> None:
        # A relative import resolves within the package portion that holds
        # the importing file. Where that package, or one the import names, is
        # a namespace package, another portion may provide a name not found
        # here: each such name is recorded, as .package.name, to be declared.
        if unresolved is None:
            return
        names = tuple(alias.name for alias in node.names if alias.name != "*")
        dotted = "." + posixpath.basename(package)
        if node.module:
            kind, through = _resolution(package, node.module, tracked, dirs)
            dotted += "." + node.module
            if kind is None:
                if through or not regular:
                    unresolved.append((node.lineno, dotted, names))
                return
            if kind != "namespace":
                return
            prefix = node.module + "."
        else:
            if regular:
                return
            prefix = ""
        for name in names:
            if _resolution(package, prefix + name, tracked, dirs)[0] is None:
                unresolved.append((node.lineno, f"{dotted}.{name}", ()))

    def resolves(dotted: str, found: list[str]) -> bool:
        # A namespace package has no file of its own: an import of one
        # resolves only when every name of it resolves. Otherwise, as before,
        # a tracked file found for the import resolves it.
        kind, through = _resolution(base_dir, dotted, tracked, dirs)
        return kind is not None or (bool(found) and not through)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found = _module_files(base_dir, alias.name, tracked, dirs)
                note_unresolved(node.lineno, alias.name, resolves(alias.name, found))
                yield from found
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0:
                if node.module:
                    found = _module_files(base_dir, node.module, tracked, dirs)
                    submodules = [file for alias in node.names
                                  for file in _module_files(
                                      base_dir, f"{node.module}.{alias.name}", tracked, dirs)]
                    names = tuple(alias.name for alias in node.names if alias.name != "*")
                    kind, _ = _resolution(base_dir, node.module, tracked, dirs)
                    if kind == "namespace" and names:
                        # Each name a namespace package imports is a
                        # submodule or subpackage: each resolves on its own.
                        for name in names:
                            dotted = f"{node.module}.{name}"
                            note_unresolved(node.lineno, dotted,
                                            _resolution(base_dir, dotted, tracked, dirs)[0]
                                            is not None)
                    else:
                        # A star import of a namespace package names no
                        # module: it resolves to nothing, as before.
                        note_unresolved(node.lineno, node.module,
                                        kind != "namespace" and resolves(node.module, found),
                                        names)
                    yield from found
                    yield from submodules
            else:
                package = base_dir
                for _ in range(node.level - 1):
                    package = _inside(_parent(package))
                if package is None:
                    continue
                init = posixpath.join(package, "__init__.py") if package else "__init__.py"
                if init in tracked:
                    yield init
                if node.module:
                    yield from _module_files(package, node.module, tracked, dirs)
                    prefix = node.module + "."
                else:
                    prefix = ""
                for alias in node.names:
                    if alias.name != "*":
                        yield from _module_files(package, prefix + alias.name, tracked, dirs)
                if package:
                    note_relative(node, package, init in tracked)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            value = node.value
            if "\n" in value or len(value) > 200:
                continue
            target = _resolve(base_dir, value, tracked)
            if target is not None:
                yield target


def _shell_targets(rel: str, text: str, tracked: set[str]):
    base_dir = posixpath.dirname(rel)
    for match in SHELL_WORD.finditer(text):
        sibling = posixpath.join(base_dir, match.group(0))
        if sibling in tracked:
            yield sibling


def discover_loads(root: Path, sources: list[str], tracked: set[str],
                   refs: dict[str, list[tuple[int, str]]] | None = None,
                   texts: dict[str, str] | None = None,
                   unresolved: dict[str, list[tuple[int, str]]] | None = None
                   ) -> set[tuple[str, str]]:
    """Every (source, target) load found in ``sources``.

    Each Python source's references to the import machinery go to ``refs``,
    by source, as (line, source text); each source's text goes to ``texts``;
    each Python source's imports that rule 11 must account for go to
    ``unresolved``, by source, as (line, module, names).
    """
    loads: set[tuple[str, str]] = set()
    dirs = tracked_dirs(tracked)
    for rel in sources:
        data = read_regular(root, rel)
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise Unreadable(f"{rel}: not valid UTF-8: {exc}") from exc
        if texts is not None:
            texts[rel] = text
        targets = set(_path_tokens(text, tracked))
        if rel.endswith(".md"):
            base_dir = posixpath.dirname(rel)
            for match in MD_LINK.finditer(text):
                target = _resolve(base_dir, match.group(1), tracked)
                if target is not None:
                    targets.add(target)
        elif rel.endswith(".py"):
            found: list[tuple[int, str]] = []
            missing: list[tuple[int, str]] = []
            targets.update(_python_targets(rel, text, tracked, dirs, found, missing))
            if found and refs is not None:
                refs[rel] = sorted(found)
            if missing and unresolved is not None:
                unresolved[rel] = sorted(set(missing))
        elif rel.endswith(".sh") or rel.startswith(GIT_HOOK_DIR):
            targets.update(_shell_targets(rel, text, tracked))
        targets.discard(rel)
        loads.update((rel, target) for target in targets)
    return loads


def dynamic_loads(dynamic: list[dict], tracked: set[str]) -> set[tuple[str, str]]:
    """The (source, target) loads the [[dynamic]] allowlist declares, tracked ends only."""
    return {(entry["source"], load["path"]) for entry in dynamic
            for load in entry["loads"]
            if entry["source"] in tracked and load["path"] in tracked}


def _word_character(char: str) -> bool:
    """Whether ``char`` continues a word: a letter, digit, ``_`` or ``-``,
    or any character Python's tokenizer reads as part of an identifier
    (every non-ASCII character is: a combining mark or other character
    that continues an identifier joins it, and any other is an error)."""
    return char.isalnum() or char in "_-" or not char.isascii()


def _whole_word(stem: str, text: str) -> bool:
    """Whether ``text`` holds the module name ``stem`` as a whole word that
    Python reads as that name, compared as ``SourceTokens.identifiers``
    compares a ``NAME`` token: the word's NFKC normalization, as Python
    normalizes an identifier, must equal the module name as written. A
    word is the stem with no word character (``_word_character``) on either
    side, so it is the whole run Python would read; a stem that NFKC
    changes is never matched raw, since Python reads any identifier spelled
    so as another name (its NFKC form)."""
    if unicodedata.normalize("NFKC", stem) != stem:
        return False
    start = text.find(stem)
    while start != -1:
        end = start + len(stem)
        if ((start == 0 or not _word_character(text[start - 1]))
                and (end == len(text) or not _word_character(text[end]))):
            return True
        start = text.find(stem, start + 1)
    return False


def names_load(text: str, path: str, identifiers: frozenset[str] = frozenset()) -> bool:
    """Whether ``text`` names the file ``path``: its file name, its module
    name as a whole word Python reads as that name (``_whole_word``: a
    ``.py`` file's stem; for a package's ``__init__.py`` or
    ``__main__.py``, the package's directory name) or as
    one of ``identifiers``, the names Python reads in ``text``
    (``SourceTokens.identifiers``: each already normalized as Python
    normalizes an identifier, compared with the module name as written), or
    a glob pattern ending in a file extension that its file name
    matches."""
    base = posixpath.basename(path)
    if base in text:
        return True
    stem = None
    if base in ("__init__.py", "__main__.py"):
        stem = posixpath.basename(posixpath.dirname(path))
    elif base.endswith(".py"):
        stem = base[:-3]
    if stem and _whole_word(stem, text):
        return True
    if stem and stem in identifiers:
        return True
    return any(re.search(r"\.[A-Za-z0-9]+\Z", pattern) and fnmatch.fnmatchcase(base, pattern)
               for pattern in GLOB_WORD.findall(text))


class SourceTokens:
    """One reading of a Python source by Python's own ``tokenize``: the
    column where a comment starts on each line, and the identifiers on each
    line (``NAME`` tokens only, so the contents of a string literal or a
    comment are never read as a name)."""

    def __init__(self, text: str) -> None:
        self.comments: dict[int, int] = {}
        self.names: dict[int, list[tuple[int, int, str]]] = {}
        try:
            for token in tokenize.generate_tokens(io.StringIO(text).readline):
                if token.type == tokenize.COMMENT:
                    self.comments.setdefault(token.start[0], token.start[1])
                elif token.type == tokenize.NAME and token.start[0] == token.end[0]:
                    self.names.setdefault(token.start[0], []).append(
                        (token.start[1], token.end[1], token.string))
        except (tokenize.TokenError, SyntaxError):
            pass

    def identifiers(self, line: int, start: int, end: int) -> frozenset[str]:
        """The names Python reads from the ``NAME`` tokens lying wholly within
        columns ``start`` to ``end`` of ``line``: a token that is an
        identifier as written (Python rejects any other spelling), normalized
        with NFKC, as Python normalizes an identifier."""
        return frozenset(unicodedata.normalize("NFKC", spelled)
                         for first, last, spelled in self.names.get(line, ())
                         if start <= first and last <= end and spelled.isidentifier())


class SourceIndex:
    """One parse of a Python source, indexed for the declared-load checks at
    the line numbers in ``lines``: the innermost statement spanning each."""

    def __init__(self, text: str, rel: str, lines) -> None:
        self.tree = ast.parse(text, filename=rel)
        needed = sorted(set(lines))
        self.statements: dict[int, tuple[tuple[int, int], ast.stmt]] = {}
        for node in ast.walk(self.tree):
            if not isinstance(node, ast.stmt):
                continue
            start, end = node.lineno, node.end_lineno or node.lineno
            for line in needed[bisect.bisect_left(needed, start):
                               bisect.bisect_right(needed, end)]:
                key = (end - start, -start)
                held = self.statements.get(line)
                if held is None or key < held[0]:
                    self.statements[line] = (key, node)

    def statement_at(self, line: int) -> ast.stmt | None:
        """The innermost statement that spans ``line``, or None."""
        held = self.statements.get(line)
        return None if held is None else held[1]


def check_declared_lines(dynamic: list[dict], texts: dict[str, str]) -> list[str]:
    """Rule 9: each declared load cites a line of code that names it: a line
    of its source, or of the tracked Python file ``via`` names (the file
    that names what the source loads, such as its caller passing the path as
    an argument). The cited code is not evaluated: an allowlisted file's
    run-time loads are exactly its declarations."""
    findings: list[str] = []
    needed: dict[str, list[int]] = {}
    for entry in dynamic:
        if entry["source"] in texts and entry["source"].endswith(".py"):
            for load in entry["loads"]:
                needed.setdefault(load.get("via", entry["source"]), []).append(load["line"])
    indexes: dict[str, tuple] = {}
    for rel, wanted in needed.items():
        if rel in texts and rel.endswith(".py"):
            indexes[rel] = (texts[rel].split("\n"), SourceIndex(texts[rel], rel, wanted),
                            SourceTokens(texts[rel]))
    for number, entry in enumerate(dynamic, start=1):
        source = entry["source"]
        if source not in texts or not source.endswith(".py"):
            continue  # not a tracked Python load source: check_dynamic reports it
        for load in entry["loads"]:
            path, line, cited = load["path"], load["line"], load["text"]
            where = load.get("via", source)
            label = (f"{LOAD_MAP_PATH}: [[dynamic]] entry {number} ({source}) declares "
                     f"{path} at line {line}" + (f" of {where}" if where != source else ""))
            if where not in indexes:
                findings.append(f"{label}, but {where} is not a tracked Python load source")
                continue
            lines, index, tokens = indexes[where]
            if line > len(lines):
                findings.append(f"{label}, past the end of the source ({len(lines)} "
                                "line(s))")
                continue
            raw = lines[line - 1]
            if cited not in raw:
                findings.append(f"{label}, but that line does not hold the cited text "
                                f"{cited!r}")
                continue
            # Each place the cited text stands on the line, with the names
            # Python reads there, read from the line in its whole source.
            starts = [start for start in range(len(raw)) if raw.startswith(cited, start)]
            identifiers = {start: tokens.identifiers(line, start, start + len(cited))
                           for start in starts}
            if not names_load(cited, path, frozenset().union(*identifiers.values())):
                findings.append(f"{label}, but the cited text {cited!r} does not name it "
                                "(by its file name, its module name or a glob its file "
                                "name matches)")
                continue
            # The part of the cited text before a comment must name the file.
            column = tokens.comments.get(line)
            in_code = [(cited if column is None else cited[:max(0, column - start)],
                        identifiers[start]) for start in starts]
            statement = index.statement_at(line)
            if statement is None or not any(names_load(part, path, names)
                                            for part, names in in_code):
                findings.append(f"{label}, but the cited text names it only in a comment, "
                                "not in code")
                continue
            if (isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant)
                    and isinstance(statement.value.value, str)):
                findings.append(f"{label}, but the cited text is in a docstring or other "
                                "string statement, not code")
                continue
    return findings


def _provides(path: str, module: str) -> bool:
    """Whether the file ``path`` is the top-level module ``module``."""
    base = posixpath.basename(path)
    return base == module + ".py" or (
        base == "__init__.py" and posixpath.basename(posixpath.dirname(path)) == module)


def _package_dirs(path: str, dotted: str) -> list[str] | None:
    """When the file ``path`` is the module ``dotted`` (``x/a/b.py`` or
    ``x/a/b/__init__.py`` for ``a.b``), the directory of each package above
    it, outermost first; otherwise None."""
    parts = dotted.split(".")
    base = posixpath.basename(path)
    if base == "__init__.py":
        here = posixpath.dirname(path)
    elif base.endswith(".py"):
        here = path[:-3]
    else:
        return None
    if posixpath.basename(here) != parts[-1]:
        return None
    dirs: list[str] = []
    for part in reversed(parts[:-1]):
        here = posixpath.dirname(here)
        if posixpath.basename(here) != part:
            return None
        dirs.append(here)
    return dirs[::-1]


def undeclared_modules(module: str, names: tuple[str, ...], declared: set[str],
                       tracked: set[str]) -> list[str] | None:
    """What the declared files leave out of an import of ``module`` (and of
    ``names``, for a from-import): None when no declared file is the module
    (nor, for a namespace package, one of the submodules imported), else the
    tracked files of the modules the import loads that are not declared,
    each module on its own: every package ``__init__.py`` above the module
    and, for a from-import, each imported submodule."""
    def missing_for(provider: str, dotted: str) -> list[str]:
        inits = [posixpath.join(folder, "__init__.py")
                 for folder in _package_dirs(provider, dotted) or ()]
        return [init for init in inits if init in tracked and init not in declared]

    best: list[str] | None = None
    for provider in sorted(declared):
        if _package_dirs(provider, module) is None:
            continue
        missing = missing_for(provider, module)
        if posixpath.basename(provider) == "__init__.py":
            package = posixpath.dirname(provider)
            for name in names:
                for candidate in (posixpath.join(package, name + ".py"),
                                  posixpath.join(package, name, "__init__.py")):
                    if candidate in tracked and candidate not in declared:
                        missing.append(candidate)
        if best is None or len(missing) < len(best):
            best = missing
    if best is not None or not names:
        return best
    # A namespace package: no file of its own; each name it imports is a
    # submodule, declared on its own.
    provided: dict[str, list[str]] = {}
    for name in names:
        for provider in sorted(declared):
            if _package_dirs(provider, f"{module}.{name}") is not None:
                missing = missing_for(provider, f"{module}.{name}")
                if name not in provided or len(missing) < len(provided[name]):
                    provided[name] = missing
    if not provided:
        return None
    return [file for name in names for file in provided.get(name, [f"{module}.{name}"])]


def published_loads(unresolved: dict[str, list[tuple[int, str]]],
                    published: list[dict]) -> set[tuple[str, str]]:
    """(source, file) for each import of a module a [[published]] entry names."""
    files = {entry["module"]: entry["path"] for entry in published}
    return {(source, files[item[1].split(".")[0]])
            for source, found in unresolved.items() for item in found
            if item[1].split(".")[0] in files}


def check_imports(unresolved: dict[str, list[tuple[int, str]]], dynamic: list[dict],
                  published: list[dict], external: list[dict], tracked: set[str],
                  adopter_paths: dict[str, str], fork: bool):
    """Rule 11: every import of a module that is not in the standard library
    and resolves to no tracked file is accounted for. Returns (findings, notes)."""
    findings: list[str] = []
    notes: list[str] = []
    tables: dict[str, tuple[str, int, dict]] = {}
    for table, entries in (("published", published), ("external", external)):
        for index, entry in enumerate(entries, start=1):
            module = entry["module"]
            label = f"{LOAD_MAP_PATH}: [[{table}]] entry {index} ({module})"
            if module in tables:
                findings.append(f"{label}: the module is also a [[{tables[module][0]}]] "
                                "entry")
                continue
            tables[module] = (table, index, entry)
            if module in STDLIB:
                findings.append(f"{label}: names a standard-library module")
    declared = {}
    for entry in dynamic:
        declared.setdefault(entry["source"], entry)
    used: set[str] = set()
    for source, found in sorted(unresolved.items()):
        for line, module, names in found:
            relative = module.startswith(".")
            top = module.split(".")[0]
            if not relative and top in tables:
                used.add(top)
                continue
            entry = declared.get(source)
            files = {load["path"] for load in entry["loads"]} if entry is not None else set()
            missing = undeclared_modules(module.lstrip("."), names, files, tracked)
            if missing == []:
                continue
            if relative:
                message = (f"{source}:{line}: imports {module}, a relative import in a "
                           "namespace package of a module that is not in the package "
                           "portion holding the source (another portion may provide it)")
                if missing is not None:
                    message += (f"; the source's declared loads leave out "
                                f"{', '.join(missing)}, which the import also loads")
                if source in adopter_paths:
                    notes.append(f"{message} (the fork's own file, not checked)")
                else:
                    findings.append(f"{message}; declare the file it loads on the source's "
                                    f"{LOAD_MAP_PATH} [[dynamic]] entry")
                continue
            message = (f"{source}:{line}: imports {module}, which is not a standard-library "
                       "module and resolves to no tracked file from the source's directory")
            if missing is not None:
                message += (f"; the source's declared loads leave out {', '.join(missing)}, "
                            "which the import also loads: declare each module on its own")
            if source in adopter_paths:
                notes.append(f"{message} (the fork's own file, not checked)")
            elif missing is not None:
                findings.append(message)
            else:
                findings.append(f"{message}; declare the file it loads on the source's "
                                f"{LOAD_MAP_PATH} [[dynamic]] entry, or name the module in a "
                                "[[published]] entry (a module another file publishes in "
                                "sys.modules) or an [[external]] entry (a module this "
                                "repository does not track)")
    for module, (table, index, entry) in sorted(tables.items()):
        label = f"{LOAD_MAP_PATH}: [[{table}]] entry {index} ({module})"
        if module not in used:
            (notes if fork else findings).append(
                f"{label}: no load source imports the module" + (
                    ": this fork removed its importers" if fork else " (stale)"))
        if table == "published":
            gone = [entry[key] for key in ("path", "publisher") if entry[key] not in tracked]
            if gone:
                text = f"{label}: {' and '.join(gone)} not tracked"
                (notes if fork else findings).append(
                    text + (": this fork removed it" if fork else " (stale)"))
                continue
            publisher = declared.get(entry["publisher"])
            if publisher is None or entry["path"] not in {
                    load["path"] for load in publisher["loads"]}:
                findings.append(f"{label}: its publisher {entry['publisher']} is not on the "
                                f"[[dynamic]] allowlist with {entry['path']} among its "
                                "declared loads")
        elif any(_provides(path, module) for path in tracked if path.endswith(".py")):
            findings.append(f"{label}: a tracked file is named after the module; an "
                            "import of it is a load to declare, not an external module")
    return findings, notes


def check_dynamic(refs: dict[str, list[tuple[int, str]]], dynamic: list[dict],
                  sources: list[str], tracked: set[str], adopter_paths: dict[str, str],
                  fork: bool, asked: set[str] = frozenset()):
    """Rule 9: a file that refers to the import machinery is on the allowlist.

    Returns (findings, notes). A [[dynamic]] entry names one Python load
    source and the tracked files its run-time loads load (``loads``, each
    then a load like any other); an entry whose source refers to no import
    machinery and is not in ``asked`` (the sources with an import whose
    declaration rule 11 asks for), or that declares a load that is not
    tracked, is stale.
    """
    findings: list[str] = []
    notes: list[str] = []
    declared: dict[str, int] = {}
    for index, entry in enumerate(dynamic, start=1):
        source = entry["source"]
        if source in declared:
            findings.append(f"{LOAD_MAP_PATH}: [[dynamic]] entries {declared[source]} and "
                            f"{index} both name {source}")
            continue
        declared[source] = index
        if source not in tracked and fork:
            notes.append(f"{LOAD_MAP_PATH}: [[dynamic]] entry {index} ({source}) names a "
                         "file no longer tracked: this fork removed it")
            continue
        if source not in sources or not source.endswith(".py"):
            findings.append(f"{LOAD_MAP_PATH}: [[dynamic]] entry {index}: {source} is not "
                            "a tracked Python load source (stale)")
            continue
        if source not in refs and source not in asked:
            findings.append(f"{LOAD_MAP_PATH}: [[dynamic]] entry {index}: {source} refers "
                            "to no import machinery (stale): remove it from the allowlist")
        for target in (load["path"] for load in entry["loads"]):
            if target not in tracked:
                text = (f"{LOAD_MAP_PATH}: [[dynamic]] entry {index} ({source}) declares "
                        f"the load {target}, which is not tracked")
                if fork:
                    notes.append(text + ": this fork removed it")
                else:
                    findings.append(text + " (stale)")
    for source, found in sorted(refs.items()):
        if source in declared:
            continue
        line, text = found[0]
        message = (f"{source}:{line}: refers to the import machinery ({text}; "
                   f"{len(found)} reference(s) in all)")
        if source in adopter_paths:
            notes.append(f"{message} (the fork's own file, not checked)")
        else:
            findings.append(f"{message}; a file that does is allowed only on the "
                            f"{LOAD_MAP_PATH} [[dynamic]] allowlist, with the files its "
                            "run-time loads load declared by hand")
    return findings, notes


def unshipped_mentions(sources: list[str], texts: dict[str, str], tracked: set[str],
                       entries: list[dict]) -> set[tuple[str, str]]:
    """(source, path) for each literal ``.claude/`` file path a load source names
    that is not tracked and that only an adopter area classifies."""
    dirs = tracked_dirs(tracked)
    found: set[tuple[str, str]] = set()
    for rel in sources:
        for match in PATH_TOKEN.finditer(texts.get(rel, "")):
            token = match.group(0).rstrip(".")
            if (token in tracked or token.endswith("/") or token in dirs
                    or not _plain_relative(token)):
                continue
            entry = classify(entries, token)
            if entry is not None and entry.get("adopter"):
                found.add((rel, token))
    return found


def check_unshipped(unshipped: list[dict], mentions: set[tuple[str, str]],
                    tracked: set[str], fork: bool) -> list[str]:
    """Rule 10, in this repository: the [[unshipped]] list is exactly the
    literal paths shipped files name inside an adopter area and do not track.

    In a fork the list is not compared (the fork's own files are tracked
    there); it only narrows the NOTE for loads into them (check_loads).
    """
    findings: list[str] = []
    seen: dict[tuple[str, str], int] = {}
    for index, entry in enumerate(unshipped, start=1):
        pair = (entry["source"], entry["target"])
        if pair in seen:
            findings.append(f"{LOAD_MAP_PATH}: [[unshipped]] entries {seen[pair]} and "
                            f"{index} both name {pair[0]} -> {pair[1]}")
        seen.setdefault(pair, index)
        if not fork and pair not in mentions:
            findings.append(f"{LOAD_MAP_PATH}: [[unshipped]] entry {index} ({pair[0]} -> "
                            f"{pair[1]}): {pair[0]} does not name that untracked "
                            "adopter-area path (stale)")
    if not fork:
        for source, target in sorted(mentions - set(seen)):
            findings.append(f"{source} -> {target}: names a path that only an adopter "
                            "area classifies and this repository does not track; a fork "
                            "that adds that file would load it unmapped; list the pair "
                            f"in a {LOAD_MAP_PATH} [[unshipped]] entry or name no such "
                            "path")
    return findings


def check_loads(loads: set[tuple[str, str]], dest: dict[str, str],
                load_map: list[dict], adopter_paths: dict[str, str],
                tracked: set[str], fork: bool,
                unshipped: frozenset[tuple[str, str]] = frozenset()):
    """Return (findings, crossings, adopter crossings, notes) against the map."""
    findings: list[str] = []
    notes: list[str] = []
    pairs: dict[tuple[str, str], int] = {}
    for index, entry in enumerate(load_map, start=1):
        pair = (entry["source"], entry["target"])
        if pair in pairs:
            findings.append(f"{LOAD_MAP_PATH}: entries {pairs[pair]} and {index} both map "
                            f"{pair[0]} -> {pair[1]}")
        pairs.setdefault(pair, index)
    crossings = sorted((dest[s], dest[t], s, t) for s, t in loads
                       if s in dest and t in dest and dest[s] != dest[t])
    used: set[int] = set()
    adopter_crossings = []
    for src_dest, tgt_dest, source, target in crossings:
        route = f"{src_dest}->{tgt_dest}"
        covering = [(index, entry) for index, entry in enumerate(load_map, start=1)
                    if _covers(entry["source"], source) and _covers(entry["target"], target)]
        if not covering:
            # A fork's own file: loads from it are listed, not failed. A load
            # into it from a shipped file is listed only when the
            # [[unshipped]] list names that pair (this repository cannot map
            # a path it does not track); any other is a finding.
            # adopter_paths is empty in this repository.
            if source in adopter_paths:
                adopter_crossings.append(("from", route, source, target))
                continue
            if target in adopter_paths and (source, target) in unshipped:
                adopter_crossings.append(("into", route, source, target))
                continue
            if target in adopter_paths:
                findings.append(f"{source} -> {target}: unmapped {route} load from a "
                                "shipped file into this fork's own file, and no "
                                f"{LOAD_MAP_PATH} [[unshipped]] entry names the pair; "
                                f"add a {LOAD_MAP_PATH} entry")
                continue
            findings.append(f"{source} -> {target}: unmapped {route} load; add a "
                            f"{LOAD_MAP_PATH} entry")
            continue
        for index, entry in covering:
            used.add(index)
            if entry["route"] != route:
                findings.append(f"{LOAD_MAP_PATH}: entry {index} says route "
                                f"{entry['route']} but covers {source} -> {target}, "
                                f"which is {route}")
    for index, entry in enumerate(load_map, start=1):
        if index not in used:
            text = (f"{LOAD_MAP_PATH}: entry {index} ({entry['source']} -> "
                    f"{entry['target']}) covers no crossing load found")
            gone = [path for path in (entry["source"], entry["target"])
                    if path not in tracked]
            if fork and gone:
                notes.append(f"{text} ({' and '.join(gone)} no longer tracked: this "
                             "fork removed it)")
            else:
                findings.append(text + " (stale)")
    return findings, crossings, adopter_crossings, notes


# ----------------------------------------------------------------------
# The allowlist pin (rule 12)
# ----------------------------------------------------------------------

def allowlist_digest(doc: dict) -> tuple[int, str]:
    """The number of ``[[dynamic]]`` entries of the load map ``doc`` and the
    sha256 of the compact JSON, keys sorted, of the list of each entry's
    [source, loads] pair in load-map order, followed by the ``[[published]]``
    and ``[[external]]`` entries."""
    allow = doc.get("dynamic", [])
    canonical = json.dumps([[[entry["source"], entry["loads"]] for entry in allow],
                            doc.get("published", []), doc.get("external", [])],
                           separators=(",", ":"), sort_keys=True)
    return len(allow), hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def own_repository(root: Path) -> bool:
    """Whether ``root`` is the repository this file sits in (``REPO_ROOT``),
    the one tree whose allowlist the pin describes."""
    try:
        return os.path.samefile(root, REPO_ROOT)
    except OSError:
        return False


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def evaluate(root: Path) -> dict:
    """Run every check on ``root``; raises Unreadable when it cannot."""
    tracked = tracked_paths(root)
    tracked_set = set(tracked)
    entries = parse_destinations(read_toml(root, DESTINATIONS_PATH))
    map_doc = read_toml(root, LOAD_MAP_PATH)
    load_map, unshipped, dynamic, published, external = parse_load_map(map_doc)
    # This repository never tracks the fork declaration; a fork adds it.
    own = (parse_fork(read_toml(root, FORK_PATH), entries)
           if FORK_PATH in tracked else None)
    fork = own is not None
    sources = load_sources(tracked)
    refs: dict[str, list[tuple[int, str]]] = {}
    texts: dict[str, str] = {}
    unresolved: dict[str, list[tuple[int, str, tuple[str, ...]]]] = {}
    loads = discover_loads(root, sources, tracked_set, refs, texts, unresolved)
    # The files a [[dynamic]] entry declares are loads like any other, and so
    # is the file a [[published]] entry names, for each import of its module.
    loads |= {(source, target) for source, target in dynamic_loads(dynamic, tracked_set)
              if source in sources}
    loads |= {(source, target) for source, target in published_loads(unresolved, published)
              if target in tracked_set}
    targets = {target for _, target in loads}
    for target in sorted(targets):
        check_openable(root, target, "load target")
    # Every other path the gate classifies is opened too, so a listed file
    # that is missing or unreadable never passes unread.
    for rel in sorted({path for path in tracked if path.startswith(SCOPE)}
                      | set(sources) - targets):
        if rel not in targets:
            check_openable(root, rel, "classified path")
    findings, dest, opened, adopter_paths, notes = check_classification(
        tracked, entries, own, sources, loads)
    # A source with an import that rule 11 asks it to declare (a relative
    # import's name, or an absolute import no [[published]] or [[external]]
    # entry names) keeps its [[dynamic]] entry whether or not it refers to
    # the import machinery.
    modules = {entry["module"] for entry in published} | {entry["module"] for entry in external}
    asked = {source for source, found in unresolved.items()
             if any(module.startswith(".") or module.split(".")[0] not in modules
                    for _, module, _ in found)}
    dynamic_findings, dynamic_notes = check_dynamic(
        refs, dynamic, sources, tracked_set, adopter_paths, fork, asked)
    findings += dynamic_findings
    findings += check_declared_lines(dynamic, texts)
    notes += dynamic_notes
    import_findings, import_notes = check_imports(
        unresolved, dynamic, published, external, tracked_set, adopter_paths, fork)
    findings += import_findings
    notes += import_notes
    findings += check_unshipped(
        unshipped, unshipped_mentions(sources, texts, tracked_set, entries),
        tracked_set, fork)
    load_findings, crossings, adopter_crossings, load_notes = check_loads(
        loads, dest, load_map, adopter_paths, tracked_set, fork,
        frozenset((entry["source"], entry["target"]) for entry in unshipped))
    if fork:
        # Rule 8: the maintainer repository never tracks the fork declaration.
        url = origin_url(root)
        if url is not None and MAINTAINER_ORIGIN.search(url):
            findings.append(f"{FORK_PATH}: tracked in a clone whose origin ({url}) is the "
                            "maintainer repository, which never tracks the fork "
                            "declaration; remove it")
    # Rule 12: the allowlist pin, checked on this gate's own repository
    # outside a fork (the docstring's "The allowlist pin").
    allowlist = allowlist_digest(map_doc)
    pinned = (ALLOWLIST_SIZE, ALLOWLIST_SHA256)
    if fork:
        pin_state = "not checked: a fork"
    elif not own_repository(root):
        pin_state = "not checked: not this gate's own repository"
    else:
        pin_state = "checked"
        if allowlist != pinned:
            findings.append(
                f"{LOAD_MAP_PATH}: the [[dynamic]] allowlist and its declarations do not "
                f"match the pin in this gate ({allowlist[0]} entr(ies), sha256 "
                f"{allowlist[1]}; pinned {pinned[0]}, sha256 {pinned[1]}); in this "
                "repository, review the change, then update ALLOWLIST_SIZE and "
                "ALLOWLIST_SHA256 (rule 12); a fork never edits the pin but adds the "
                f"fork declaration {FORK_PATH} (an empty own list is enough)")
    return {"findings": findings + load_findings, "dest": dest, "opened": opened,
            "adopter_paths": adopter_paths, "adopter_crossings": adopter_crossings,
            "fork": fork, "notes": notes + load_notes,
            "crossings": crossings, "n_sources": len(sources), "n_map": len(load_map),
            "n_unshipped": len(unshipped), "n_dynamic": len(dynamic),
            "n_referring": len(refs), "n_published": len(published),
            "n_external": len(external),
            "n_declared": sum(len(entry["loads"]) for entry in dynamic),
            "allowlist": allowlist, "pinned": pinned, "pin_state": pin_state}


def main(argv: list[str] | None = None) -> int:
    # The runner-echo marker comes first, then the stated residual, once,
    # before anything that can end the run (an argument error, a root that
    # is not a real directory, an input that cannot be read, findings or a
    # pass), so every exit path, advisory runs included, prints it exactly
    # once, and the runner shows a run's WARN lines even when it cannot
    # evaluate.
    token = os.environ.get(RUNNER_ECHO_TOKEN_ENV, "")
    if token:
        print(RUNNER_ECHO_MARKER + " " + token)
    print(f"{TAG}: {RESIDUAL}")
    parser = argparse.ArgumentParser(
        prog="lint-cross-destination-loads.py",
        description="Cross-destination load map audit.")
    parser.add_argument("--root", default=None,
                        help="repository root to check (default: this repository)")
    parser.add_argument("--list-crossings", action="store_true",
                        help="also print every crossing load found")
    parser.add_argument("--advisory", action="store_true",
                        help="print each finding, and the reason a run cannot evaluate, "
                             "as a WARN line and exit 0 (the audit runner and the "
                             "pre-commit hook pass it: the gate is advisory)")
    args = parser.parse_args(argv)
    status = _audit(args)
    if args.advisory and status:
        reason = "findings" if status == 1 else "cannot evaluate, never a pass"
        print(f"WARN: {TAG}: ADVISORY: this gate is advisory, so this run exits 0; "
              f"run without --advisory it exits {status} ({reason})")
        return 0
    return status


def _audit(args: argparse.Namespace) -> int:
    """One run of the gate, returning its exit status (0, 1 or 2) whether or
    not ``--advisory`` is given. Under ``--advisory`` each finding, and the
    reason a run cannot evaluate, is printed on stdout as a ``WARN`` line,
    which the audit runner shows on a pass (``main`` prints the runner-echo
    marker, then the stated residual, before this runs, so both are printed
    even when the run cannot evaluate); ``main`` then exits 0."""
    warn = "WARN: " if args.advisory else ""
    out = sys.stdout if args.advisory else sys.stderr
    root = Path(args.root) if args.root is not None else REPO_ROOT
    for path in (root, root / ".claude"):
        if os.path.islink(path) or not path.is_dir():
            print(f"{warn}{TAG}: cannot evaluate: {path} is not a real directory "
                  "(never a pass)", file=out)
            return 2
    try:
        result = evaluate(root)
    except Unreadable as exc:
        print(f"{warn}{TAG}: cannot read {exc}", file=out)
        print(f"{warn}{TAG}: cannot evaluate (never a pass)", file=out)
        return 2

    dest = result["dest"]
    counts = {code: 0 for code in CODES}
    for path, code in dest.items():
        if path.startswith(SCOPE):
            counts[code] += 1
    total = sum(counts.values())
    outside = sum(1 for path in dest if not path.startswith(SCOPE))
    print(f"{TAG}: {total} tracked path(s) under .claude/ classified: "
          + ", ".join(f"{code} {counts[code]}" for code in CODES))
    print(f"{TAG}: {outside} path(s) outside .claude/ classified (extra load sources "
          "and load targets)")
    opened = result["opened"]
    print(f"{TAG}: {len(opened)} classification(s) OPEN, awaiting an owner decision:")
    for entry in opened:
        print(f"NOTE: OPEN {entry['match']} ({entry['destination']}): {entry['open']}")
    adopter_paths = result["adopter_paths"]
    adopter_crossings = result["adopter_crossings"]
    if result["fork"]:
        print(f"{TAG}: fork: {FORK_PATH} is tracked; {len(adopter_paths)} path(s) it "
              f"lists as the fork's own (R); {len(adopter_crossings)} unmapped crossing "
              "load(s) from or into them, not checked")
    else:
        print(f"{TAG}: this repository: {FORK_PATH} is not tracked, so a path only an "
              "adopter area classifies is a finding")
    for path, match in sorted(adopter_paths.items()):
        print(f"NOTE: adopter area {match}: {path}")
    for kind, route, source, target in adopter_crossings:
        if kind == "from":
            print(f"NOTE: adopter load, not checked: {route} {source} -> {target}")
        else:
            print(f"NOTE: shipped load into the fork's own file, not checked: {route} "
                  f"{source} -> {target}")
    for line in result["notes"]:
        print(f"NOTE: {line}")
    crossings = result["crossings"]
    print(f"{TAG}: {result['n_sources']} load source(s) read; {len(crossings)} crossing "
          f"load(s) found; {result['n_map']} load-map entr(ies)")
    print(f"{TAG}: {result['n_referring']} load source(s) refer to the import "
          f"machinery; {result['n_dynamic']} [[dynamic]] allowlist entr(ies); "
          f"{result['n_unshipped']} [[unshipped]] entr(ies)")
    print(f"{TAG}: {result['n_declared']} declared load(s), each checked against its "
          f"cited line; {result['n_published']} [[published]] and "
          f"{result['n_external']} [[external]] module entr(ies)")
    size, digest = result["allowlist"]
    print(f"{TAG}: allowlist pin: {size} [[dynamic]] entr(ies), sha256 {digest}; pinned "
          f"{result['pinned'][0]}, sha256 {result['pinned'][1]}; {result['pin_state']}")
    if args.list_crossings:
        for src_dest, tgt_dest, source, target in crossings:
            print(f"  {src_dest}->{tgt_dest} {source} -> {target}")
    findings = result["findings"]
    if findings:
        for line in findings:
            print(f"{warn}{TAG}: {line}")
        print(f"{warn}{TAG}: FAIL: {len(findings)} finding(s)")
        return 1
    print(f"{TAG}: OK: every path is classified and every crossing load is mapped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
