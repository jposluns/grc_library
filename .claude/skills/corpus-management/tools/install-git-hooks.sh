#!/bin/sh
# Install the git-native hooks the pre-commit framework does not manage.
#
# Currently: a pre-push dirty-tracked-tree backstop (.claude/skills/corpus-management/tools/git-hooks/pre-push), a pre-commit
# refusal of commits on a main/master checkout (.claude/skills/corpus-management/tools/git-hooks/pre-commit), of a
# commit that changes a Version or Date line or a generated output while the staged .claude/skills/corpus-management/data/taxonomy.yml,
# governance/portal.md or governance/maturity-scorecard.md is out of sync (the same tracked file, via
# .claude/skills/corpus-management/tools/check-generated-commit.py), and of a commit that stages .working/CHANGELOG.md while
# .claude/skills/corpus-management/tools/preflight-changelog.py --staged fails (the same tracked file, via
# .claude/skills/corpus-management/tools/check-changelog-preflight-commit.py), and a
# commit-msg per-commit Version-bump check (.claude/skills/corpus-management/tools/git-hooks/commit-msg), which also runs
# a local unmanaged hook kept as commit-msg-local.
# Run once per clone, alongside `pre-commit install`. Idempotent; refuses rather
# than clobbering an existing foreign hook, and refuses under a set core.hooksPath
# (or when git config cannot read it).
#
# KNOWN LIMITATION: the check-then-link/compare
# publish and upgrade paths have a residual TOCTOU window against a CONCURRENT adversarial
# writer to the shared hooks directory (e.g. a symlink swapped in between the
# existence check and the ln/cmp/mv). This does NOT enable a dirty-push bypass
# (the checker still runs on the real tree); it needs an attacker who can
# already write .git/hooks, which is a stronger position than this race. A
# race-safe redesign (exact-destination link that rejects an existing dest;
# no pathname chmod after validation) is tracked as a follow-up.
set -eu
# Check mode is read-only and store-dependent, like the local QA gates.
case "${1:-}" in
  --check)
    # A by-name store that cannot be read, or whose marker cannot, is not an absent one: its
    # refusal goes to stderr and the check exits 2, since it could not be made.
    present="$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1])
from lint_common import InaccessiblePath, private_store_roots
try:
    print(int(bool(private_store_roots())))
except InaccessiblePath as exc:
    sys.exit(f"install-git-hooks: cannot look up the private store ({exc}).")' "$(dirname "$0")")" || exit 2
    if [ "${GRC_STORE:-}" = none ]; then
      echo "NO-STORE: GRC_STORE=none, so install-git-hooks reads no operational store."
    fi
    if [ "$present" = 0 ]; then
      echo "install-git-hooks: check SKIP (no private store)."
      exit 0
    fi ;;
  "") ;;
  *) echo "usage: .claude/skills/corpus-management/tools/install-git-hooks.sh [--check]" >&2; exit 2 ;;
esac
root="$(git rev-parse --show-toplevel)"

# core.hooksPath: detect PRESENCE by `git config --get` EXIT STATUS. A present-
# but-empty value still redirects git's hook lookup, so a `[ -n "$value" ]` test
# would miss it. Exit 1 is unset; any other status is a config read failure (an
# unreadable or malformed file), which refuses rather than reading as unset.
hooks_path_rc=0
git -C "$root" config --get core.hooksPath >/dev/null || hooks_path_rc=$?
case "$hooks_path_rc" in
  0)
    echo "install-git-hooks: core.hooksPath is set; install the hooks" >&2
    echo "  there instead (this installer targets git's default hooks dir)." >&2
    exit 1 ;;
  1) ;;
  *)
    echo "install-git-hooks: cannot read core.hooksPath (git config exit $hooks_path_rc); refusing," >&2
    echo "  since an unread value may redirect git's hook lookup. Fix the git config, then re-run." >&2
    exit 1 ;;
esac

# Worktree-safe hooks dir: in a linked worktree, .git is a FILE, not a dir, so
# do not assume "$root/.git/hooks". Resolve it via git.
hooks_rel="$(git -C "$root" rev-parse --git-path hooks)"
case "$hooks_rel" in
  /*) dest="$hooks_rel" ;;
  *)  dest="$root/$hooks_rel" ;;
esac
[ "${1:-}" = --check ] || mkdir -p "$dest"

# A persistent file in the shared hooks dir survives removal of the worktree
# that installed it. Resolve the active checkout on EACH invocation; the tracked
# shim and Python checker therefore still come from the checkout in use.
emit_pre_push() {
  cat <<'HOOK'
#!/bin/sh
# Managed by .claude/skills/corpus-management/tools/install-git-hooks.sh: full-guard pre-push dispatcher v7.
PATH=/usr/bin:/bin
export PATH
unset GIT_EXEC_PATH LD_PRELOAD LD_LIBRARY_PATH BASH_ENV ENV
set -eu
root="$(git rev-parse --show-toplevel)"
current_git_dir="$(git rev-parse --absolute-git-dir)"
own_git_dir="$(unset GIT_DIR GIT_WORK_TREE; cd "$root"; git rev-parse --absolute-git-dir)"
# Compare canonical paths, not inodes: aliases are not registered trees.
root="$(realpath "$root")"
current_git_dir="$(realpath "$current_git_dir")"
own_git_dir="$(realpath "$own_git_dir")"
registered=false
if [ ! -L "$root/.git" ]; then
  if [ -d "$root/.git" ]; then
    [ "$(realpath "$root/.git")" != "$current_git_dir" ] || registered=true
  elif [ -f "$root/.git" ] && [ -f "$current_git_dir/gitdir" ]; then
    linked_gitfile="$(cat "$current_git_dir/gitdir")"
    case "$linked_gitfile" in
      /*) ;;
      *) linked_gitfile="$current_git_dir/$linked_gitfile" ;;
    esac
    if [ "$(realpath "$root/.git")" = "$(realpath "$linked_gitfile")" ]; then
      registered=true
    fi
  elif [ -f "$root/.git" ] &&
       [ "$current_git_dir" != "$(dirname "$current_git_dir")/.git" ]; then
    # An ordinary .git directory belongs to its parent, not another gitfile.
    # Separate git dirs have no backlink; require core.worktree, read only
    # from their own config file so -c and GIT_CONFIG_* cannot change it.
    worktree="$(git config --file "$current_git_dir/config" --get core.worktree || :)"
    case "$worktree" in
      "") echo "pre-push: separate git dir without core.worktree; in its checkout run: git config core.worktree \"\$PWD\"" >&2
          exit 1 ;;
      /*) ;;
      *) worktree="$current_git_dir/$worktree" ;;
    esac
    if [ "$(realpath "$worktree")" = "$root" ] &&
       [ "$own_git_dir" = "$current_git_dir" ]; then
      registered=true
    fi
  fi
fi
if [ "$current_git_dir" != "$own_git_dir" ] || [ "$registered" != true ]; then
  echo "pre-push: refusing redirected work tree; use the repository's own checkout." >&2
  exit 1
fi
cd "$root"
if [ ! -f .claude/skills/corpus-management/tools/git-hooks/pre-push ] ||
   ! grep -Fxq 'python3 -I .claude/skills/corpus-management/tools/pre-push-hook.py "$@" < "$refs"' .claude/skills/corpus-management/tools/git-hooks/pre-push ||
   [ ! -f "$root/.claude/skills/corpus-management/tools/pre-push-hook.py" ]; then
  # Keep destination matching available even when the checkout predates it.
  if ! python3 -I - "$2" <<'PY'
import posixpath
import sys
from urllib.parse import unquote, urlsplit
url = unquote(sys.argv[1]).casefold().rstrip("/")
path = urlsplit(url).path if "://" in url else url.split(":", 1)[-1]
path = posixpath.normpath(path).rstrip("/")
if path.endswith(".git"):
    path = path[:-4].rstrip("/")
sys.exit(1 if path == "jposluns/grc_library" or path.endswith("/jposluns/grc_library") else 0)
PY
  then
    echo "pre-push: this checkout lacks the full guard; rebase onto the hook update before pushing." >&2
    exit 1
  fi
fi
[ -f .claude/skills/corpus-management/tools/git-hooks/pre-push ] || exit 0
exec sh "$root/.claude/skills/corpus-management/tools/git-hooks/pre-push" "$@"
HOOK
}

# Compare against the SAME emitter used for installation, including line endings.
if [ "${1:-}" = --check ]; then
  hook="$dest/pre-push"
  if [ ! -L "$hook" ] && [ -f "$hook" ] && [ -x "$hook" ] && emit_pre_push | cmp -s - "$hook"; then
    echo "install-git-hooks: check PASS (pre-push shim)."
    exit 0
  fi
  echo "install-git-hooks: check FAIL (missing, altered or non-executable pre-push shim); run .claude/skills/corpus-management/tools/install-git-hooks.sh." >&2
  exit 1
fi

# Installed commit shims refuse a missing tracked dispatcher, including on older branches.
# Wire new checks in the tracked dispatchers, never in these installed shims.
# Installed shims are compared byte for byte; editing an emitter makes existing
# installations foreign unless their exact previous contents are retained for upgrade.
# Keep the previous emitters unchanged solely for exact-content upgrade recognition.
emit_pre_commit() {
  cat <<'HOOK'
#!/bin/sh
# Managed by .claude/skills/corpus-management/tools/install-git-hooks.sh: commit-on-main pre-commit dispatcher v2.
set -eu
root="$(git rev-parse --show-toplevel)"
if [ ! -f "$root/.claude/skills/corpus-management/tools/git-hooks/pre-commit" ]; then
  echo "pre-commit: missing tracked dispatcher: $root/.claude/skills/corpus-management/tools/git-hooks/pre-commit; restore it before committing." >&2
  exit 1
fi
exec sh "$root/.claude/skills/corpus-management/tools/git-hooks/pre-commit" "$@"
HOOK
}

emit_pre_commit_v1() {
  cat <<'HOOK'
#!/bin/sh
# Managed by .claude/skills/corpus-management/tools/install-git-hooks.sh: commit-on-main pre-commit dispatcher v1.
set -eu
root="$(git rev-parse --show-toplevel)"
[ -f "$root/.claude/skills/corpus-management/tools/git-hooks/pre-commit" ] || exit 0
exec sh "$root/.claude/skills/corpus-management/tools/git-hooks/pre-commit" "$@"
HOOK
}

# The temp file in flight ($tmp) and any whose removal failed ($leftover) are retried
# by the EXIT trap, so an interrupted or partly failed run leaves nothing behind it can clean.
# $leftover is a NEWLINE-separated list, read back one quoted path per line, so a clone path with
# spaces or glob characters survives intact; each removal failure is tolerated so the rest still run.
tmp=""; leftover=""
cleanup() {
  if [ -n "$tmp" ]; then rm -f -- "$tmp" || :; fi
  printf '%s\n' "$leftover" | while IFS= read -r f; do
    if [ -n "$f" ]; then rm -f -- "$f" || :; fi
  done
}
trap cleanup 0
trap 'exit 1' HUP INT TERM

# The commit-msg dispatcher runs a LOCAL (unmanaged) hook kept as commit-msg-local FIRST, in every
# checkout, then refuses if the tracked dispatcher is missing.
emit_commit_msg() {
  cat <<'HOOK'
#!/bin/sh
# Managed by .claude/skills/corpus-management/tools/install-git-hooks.sh: version-bump commit-msg dispatcher v2.
set -eu
hooks="$(git rev-parse --git-path hooks)"
if [ -x "$hooks/commit-msg-local" ]; then "$hooks/commit-msg-local" "$@"; fi
root="$(git rev-parse --show-toplevel)"
if [ ! -f "$root/.claude/skills/corpus-management/tools/git-hooks/commit-msg" ]; then
  echo "commit-msg: missing tracked dispatcher: $root/.claude/skills/corpus-management/tools/git-hooks/commit-msg; restore it before committing." >&2
  exit 1
fi
exec sh "$root/.claude/skills/corpus-management/tools/git-hooks/commit-msg" "$@"
HOOK
}

emit_commit_msg_v1() {
  cat <<'HOOK'
#!/bin/sh
# Managed by .claude/skills/corpus-management/tools/install-git-hooks.sh: version-bump commit-msg dispatcher v1.
set -eu
hooks="$(git rev-parse --git-path hooks)"
if [ -x "$hooks/commit-msg-local" ]; then "$hooks/commit-msg-local" "$@"; fi
root="$(git rev-parse --show-toplevel)"
[ -f "$root/.claude/skills/corpus-management/tools/git-hooks/commit-msg" ] || exit 0
exec sh "$root/.claude/skills/corpus-management/tools/git-hooks/commit-msg" "$@"
HOOK
}

# install_one NAME EMITTER: idempotent; refuses rather than clobbering a foreign
# hook. Every step is checked explicitly, because a function called as
# `install_one ... || status=1` runs with `set -e` disabled. Returns 1 on any
# refusal or failure so the caller can report it after trying every hook.
install_one() {
  name="$1"; emit="$2"; hook="$dest/$name"; legacy="$hook.legacy"
  # Compare the complete managed contents, not just a marker. Never follow or
  # overwrite an existing symlink, including a dangling/legacy installation.
  if [ ! -L "$hook" ] && [ -f "$hook" ] && "$emit" | cmp -s - "$hook"; then
    if ! chmod 755 "$hook"; then
      echo "install-git-hooks: could not make $hook executable." >&2
      return 1
    fi
    echo "install-git-hooks: already installed ($hook)."
    return 0
  fi
  upgrade=false
  case "$name" in
    pre-commit|commit-msg)
      if [ ! -L "$hook" ] && [ -f "$hook" ] && "${emit}_v1" | cmp -s - "$hook"; then
        upgrade=true
      fi ;;
  esac
  if [ "$upgrade" = false ] && { [ -e "$hook" ] || [ -L "$hook" ]; }; then
    echo "install-git-hooks: refusing to overwrite the existing hook at $hook." >&2
    echo "  Remove it or integrate the managed $name check manually, then re-run." >&2
    if [ "$name" = "commit-msg" ]; then
      echo "  To keep a local commit-msg hook, rename it to commit-msg-local (the managed hook runs" >&2
      echo "  it first), then re-run this installer." >&2
    fi
    if [ "$name" = "pre-commit" ]; then
      echo "  If it is the pre-commit framework's hook: run 'pre-commit uninstall', re-run this" >&2
      echo "  installer, then 'pre-commit install' (the framework chains the managed hook as" >&2
      echo "  pre-commit.legacy)." >&2
      if [ ! -L "$legacy" ] && [ -f "$legacy" ] &&
         { "$emit" | cmp -s - "$legacy" || "${emit}_v1" | cmp -s - "$legacy"; }; then
        if "${emit}_v1" | cmp -s - "$legacy"; then
          echo "  NOTE: the managed hook at $legacy is stale (v1) and fails open when its tracked dispatcher is missing." >&2
          echo "  Use the uninstall, installer, reinstall sequence above to upgrade it." >&2
        fi
        # File contents cannot prove the active hook RUNS .legacy (a comment is not
        # behaviour), so the chain is never reported as installed. Verify it by behaviour.
        echo "  NOTE: a managed hook is present at $legacy, but whether the active hook runs it" >&2
        echo "  cannot be verified from file contents. Check by behaviour: on a main checkout," >&2
        echo "  'git commit --allow-empty -m probe' must be REFUSED by check-commit-on-main." >&2
      fi
    fi
    return 1
  fi
  # Publish a complete, executable file without replacing a concurrently installed
  # hook. The temporary file and destination share a filesystem, so ln is atomic.
  if ! tmp="$(mktemp "$dest/.$name.XXXXXX")"; then
    echo "install-git-hooks: could not create a temporary file in $dest." >&2
    tmp=""; return 1
  fi
  if ! "$emit" > "$tmp" || ! chmod 755 "$tmp"; then
    echo "install-git-hooks: could not prepare the $name hook." >&2
    rm -f -- "$tmp" || leftover="$leftover
$tmp"; tmp=""; return 1
  fi
  if [ "$upgrade" = true ]; then
    # Recheck the entire old shim immediately before atomic replacement.
    # As with initial publication, a concurrent hooks-dir writer is out of scope.
    if [ -L "$hook" ] || [ ! -f "$hook" ] ||
       ! "${emit}_v1" | cmp -s - "$hook"; then
      echo "install-git-hooks: $hook changed during upgrade; refusing." >&2
      rm -f -- "$tmp" || leftover="$leftover
$tmp"; tmp=""; return 1
    fi
    if ! mv -f "$tmp" "$hook"; then
      echo "install-git-hooks: could not upgrade $hook." >&2
      rm -f -- "$tmp" || leftover="$leftover
$tmp"; tmp=""; return 1
    fi
    tmp=""
    echo "upgraded: $hook (missing tracked dispatcher now refuses commits)"
    return 0
  fi
  if ! ln "$tmp" "$hook"; then
    echo "install-git-hooks: could not install $hook without overwriting an existing hook." >&2
    rm -f -- "$tmp" || leftover="$leftover
$tmp"; tmp=""; return 1
  fi
  echo "installed: $hook (resolves the active checkout at run time)"
  # A failed temp removal is recorded for the EXIT trap and makes this hook's result a failure.
  if ! rm -f -- "$tmp"; then
    echo "install-git-hooks: could not remove the temporary file $tmp (retried at exit)." >&2
    leftover="$leftover
$tmp"; tmp=""; return 1
  fi
  tmp=""
  return 0
}

status=0
install_one pre-push emit_pre_push || status=1
install_one pre-commit emit_pre_commit || status=1
install_one commit-msg emit_commit_msg || status=1
exit "$status"
