#!/usr/bin/env python3
"""Tests for the /draft/ staging row behind ``.web/build.py --draft-branch``.

Run from the repository root: python3 -B .web/tools/test_web_staging.py

The default build (no option) renders the root row alone: no draft/ tree,
and _redirects and _headers are the build's REDIRECTS_FILE and HEADERS_FILE
byte for byte. With --draft-branch the build adds the non-indexable staging
row under /draft/ (About, Adopt, Details and the draft licence page in place
of Browse, Install and the root licence page), the /draft/* _headers block
and the staged _redirects form, and leaves every other root file unchanged.

Each build runs in a subprocess, so the module-level DRAFT_BRANCH flag of an
imported build module is never set by these tests.
"""
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BUILD = REPO_ROOT / ".web" / "build.py"
TIMEOUT = 900

NAV_RE = re.compile(r'<nav class="nav" aria-label="Site">(.*?)</nav>', re.S)
HREF_RE = re.compile(r'<a href="([^"]*)"')
MARKED_RE = re.compile(r'<a href="([^"]*)" aria-current="page"')
GITHUB = "https://github.com/jposluns/grc_library"
H1_RE = re.compile(r"<h1\b")
ROBOTS_RE = re.compile(r'<meta name="robots"')
DOC_BODY_OPEN = '<div class="doc-body">'
# The rendered body: from its wrapper to the wrapper's close, which the
# frameworks section, the related section or the Next block follows.
DOC_BODY_RE = re.compile(
    r'<div class="doc-body">\n(.*?)\n</div>\n+(?=<h2>Frameworks it maps to</h2>'
    r'|<h2>Related documents</h2>|<div class="next">)', re.S)
# Escaped markup a reader would see as literal tag text.
ESCAPED_TAG_RE = re.compile(r"&lt;/?[A-Za-z!]")
SAMPLE_DOCS = (
    "governance/policy-exception-and-risk-acceptance-management.md",
    "governance/template-quickstart.md",
)
HOLD_SENTENCE = "The full text of this document is on GitHub."
HOLDS_FILE = REPO_ROOT / ".web" / "draft-body-holds.txt"
BLOB_BASE = GITHUB + "/blob/main/"
# Rendered-body markup a held page must not carry inside its body wrapper.
BODY_BLOCK_RE = re.compile(r"<(?:h[1-6]|table|ul|ol|li|pre|blockquote)\b")


def holds_entries():
    return [line.strip() for line in
            HOLDS_FILE.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")]


def staging_doc_rel(path):
    return f"draft/documents/{path[:-3]}/index.html"


# Runs the build in a subprocess with DRAFT_BODY_HOLDS_FILE repointed to a
# temporary holds file (argv: build.py, holds file, build options).
REPOINT_DRIVER = (
    "import importlib.util, sys\n"
    "spec = importlib.util.spec_from_file_location('web_build_holds', sys.argv[1])\n"
    "mod = importlib.util.module_from_spec(spec)\n"
    "spec.loader.exec_module(mod)\n"
    "from pathlib import Path\n"
    "mod.DRAFT_BODY_HOLDS_FILE = Path(sys.argv[2])\n"
    "sys.exit(mod.main(sys.argv[3:]))\n"
)

STAGED_REDIRECT_RULES = (
    "/draft/decide/choices/ /draft/decide/decision-narratives/ 301\n",
    "/draft/decide/choices /draft/decide/decision-narratives/ 301\n",
    "/draft/decide/choices/index.html /draft/decide/decision-narratives/ 301\n",
    "/draft/browse/ /draft/about/ 301\n",
    "/draft/browse /draft/about/ 301\n",
    "/draft/browse/index.html /draft/about/ 301\n",
    "/draft/install/ /draft/adopt/ 301\n",
    "/draft/install /draft/adopt/ 301\n",
    "/draft/install/index.html /draft/adopt/ 301\n",
    "/draft /draft/ 301\n",
    "/draft/index.html /draft/ 301\n",
)


def load_build_module():
    spec = importlib.util.spec_from_file_location("web_build_staging", BUILD)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_build(*args):
    return subprocess.run(
        [sys.executable, "-I", "-B", str(BUILD), *args],
        cwd=REPO_ROOT, capture_output=True, text=True, timeout=TIMEOUT,
    )


def tree_hashes(root):
    hashes = {}
    for dirpath, _dirs, names in os.walk(root):
        for name in names:
            full = Path(dirpath) / name
            rel = full.relative_to(root).as_posix()
            hashes[rel] = hashlib.sha256(full.read_bytes()).hexdigest()
    return hashes


def nav_of(html):
    found = NAV_RE.findall(html)
    if len(found) != 1:
        raise AssertionError(f"expected one site nav, found {len(found)}")
    return found[0]


class StagingBuildTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.mod = load_build_module()
        cls.tmp = Path(tempfile.mkdtemp(prefix="web-staging-"))
        cls.default_out = cls.tmp / "default"
        cls.branch_out = cls.tmp / "branch"
        for out, extra in ((cls.default_out, ()),
                           (cls.branch_out, ("--draft-branch",))):
            proc = run_build(*extra, "--out", str(out))
            if proc.returncode != 0:
                raise AssertionError(
                    f"build {extra} failed rc {proc.returncode}:\n"
                    f"{proc.stdout}\n{proc.stderr}")
        cls.default = tree_hashes(cls.default_out)
        cls.branch = tree_hashes(cls.branch_out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def read(self, out, rel):
        return (out / rel).read_text(encoding="utf-8")

    def staging_html(self):
        return sorted(rel for rel in self.branch
                      if rel.startswith("draft/") and rel.endswith(".html"))

    # -- the module at import --------------------------------------------

    def test_module_keeps_single_root_row_at_import(self):
        self.assertFalse(self.mod.DRAFT_BRANCH)
        self.assertEqual(len(self.mod.VARIANTS), 1)
        self.assertEqual(self.mod.active_variants(), self.mod.VARIANTS)
        self.assertEqual(self.mod.VARIANTS[0].url_prefix, "")
        self.assertEqual(self.mod.render_redirects_file(),
                         self.mod.REDIRECTS_FILE)
        self.assertEqual(self.mod.render_headers_file(),
                         self.mod.HEADERS_FILE)
        self.assertFalse(self.mod.is_staging_variant(self.mod.STAGING_VARIANT))

    def test_staging_pages_table(self):
        pages = dict((out, tpl) for tpl, out in self.mod.STAGING_PAGES)
        self.assertEqual(pages["about/index.html"], "about.html")
        self.assertEqual(pages["adopt/index.html"], "adopt.html")
        self.assertEqual(pages["license/index.html"], "license-draft.html")
        self.assertEqual(pages["details/index.html"], "details.html")
        names = {tpl for tpl, _ in self.mod.STAGING_PAGES}
        for gone in ("browse.html", "install.html", "license.html"):
            self.assertNotIn(gone, names)
        self.assertNotIn("use/index.html", pages)

    # -- the default build -----------------------------------------------

    def test_default_build_has_no_draft_tree(self):
        self.assertFalse(any(rel.startswith("draft/") for rel in self.default))
        self.assertFalse((self.default_out / "draft").exists())

    def test_default_redirects_and_headers_unchanged(self):
        redirects = self.read(self.default_out, "_redirects")
        headers = self.read(self.default_out, "_headers")
        self.assertEqual(redirects, self.mod.REDIRECTS_FILE)
        self.assertEqual(headers, self.mod.HEADERS_FILE)
        self.assertIn("/draft/* /:splat 301\n", redirects)
        self.assertIn("/draft / 301\n", redirects.splitlines(True))
        self.assertNotIn("/draft/", headers)
        self.assertNotIn("X-Robots-Tag", headers)

    # -- --check ---------------------------------------------------------

    def test_check_with_draft_branch_accepted(self):
        proc = run_build("--check", "--draft-branch")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("web-generator --check OK", proc.stdout)

    # -- the staging tree ------------------------------------------------

    def test_staging_pages_present(self):
        for rel in ("draft/index.html", "draft/about/index.html",
                    "draft/adopt/index.html", "draft/details/index.html",
                    "draft/license/index.html", "draft/documents/index.html",
                    "draft/documents/governance/template-quickstart/index.html"):
            self.assertIn(rel, self.branch, rel)

    def test_no_browse_install_or_use_page(self):
        for top in ("draft/browse/", "draft/install/", "draft/use/"):
            self.assertFalse(any(rel.startswith(top) for rel in self.branch),
                             top)

    def test_staging_licence_is_the_draft_template(self):
        html = self.read(self.branch_out, "draft/license/index.html")
        self.assertIn('<div class="callout">', html)
        root = self.read(self.branch_out, "license/index.html")
        self.assertNotEqual(html, root)

    def test_about_carries_browse_values(self):
        html = self.read(self.branch_out, "draft/about/index.html")
        self.assertNotIn("{{", html)
        self.assertIn('<ol class="entries">', html)
        self.assertIn("/draft/contributors/", html)

    def test_every_staging_page_carries_noindex(self):
        pages = self.staging_html()
        self.assertTrue(pages)
        for rel in pages:
            html = self.read(self.branch_out, rel)
            self.assertIn('<meta name="robots" content="noindex,nofollow">',
                          html, rel)

    def test_headers_hold_the_draft_block(self):
        headers = self.read(self.branch_out, "_headers")
        self.assertEqual(
            headers, self.mod.HEADERS_FILE + self.mod.DRAFT_HEADERS_BLOCK)
        self.assertIn("/draft/*\n  ! Content-Security-Policy\n", headers)
        self.assertIn("  X-Robots-Tag: noindex\n", headers)

    def test_redirects_hold_each_new_rule_and_no_splat(self):
        redirects = self.read(self.branch_out, "_redirects")
        lines = redirects.splitlines(True)
        for rule in STAGED_REDIRECT_RULES:
            self.assertEqual(lines.count(rule), 1, rule)
        self.assertNotIn(":splat", redirects)
        self.assertNotIn("/draft / 301\n", lines)
        self.assertNotIn("/draft/ /draft/ 301\n", lines)
        self.assertFalse(any(" /decide/decision-narratives/" in line
                             and line.startswith("/draft")
                             for line in lines))
        kept = [line for line in self.mod.REDIRECTS_FILE.splitlines(True)
                if not line.startswith("/draft")]
        self.assertEqual(redirects, "".join(STAGED_REDIRECT_RULES) + "".join(kept))

    def test_no_link_to_staging_browse_or_install(self):
        for rel in self.staging_html():
            html = self.read(self.branch_out, rel)
            for bad in ('href="/draft/browse/', 'href="/draft/install/'):
                self.assertNotIn(bad, html, rel)

    def test_top_bar_lists_exactly_five_links(self):
        want = ["/draft/about/", "/draft/adopt/", "/draft/details/",
                "/draft/for-ai/", GITHUB]
        for rel in ("draft/index.html", "draft/about/index.html",
                    "draft/adopt/index.html", "draft/details/index.html",
                    "draft/license/index.html", "draft/404.html",
                    "draft/documents/governance/template-quickstart/index.html"):
            nav = nav_of(self.read(self.branch_out, rel))
            self.assertEqual(HREF_RE.findall(nav), want, rel)
        root_nav = nav_of(self.read(self.branch_out, "index.html"))
        self.assertNotIn("/about/", HREF_RE.findall(root_nav))
        self.assertIn("/browse/", HREF_RE.findall(root_nav))

    def test_current_page_marks(self):
        expected = {
            "draft/index.html": [],
            "draft/about/index.html": ["/draft/about/"],
            "draft/adopt/index.html": ["/draft/adopt/"],
            "draft/details/index.html": ["/draft/details/"],
            "draft/for-ai/index.html": ["/draft/for-ai/"],
            "draft/ai/index.html": ["/draft/about/"],
            "draft/types/policy/index.html": ["/draft/about/"],
            "draft/documents/index.html": ["/draft/details/"],
            "draft/documents/governance/template-quickstart/index.html":
                ["/draft/details/"],
            "draft/decide/index.html": ["/draft/details/"],
            "draft/crosswalk/index.html": ["/draft/details/"],
            "draft/standards/index.html": ["/draft/details/"],
            "draft/search/index.html": ["/draft/details/"],
            "draft/license/index.html": [],
            "draft/contributors/index.html": [],
        }
        for rel, marks in expected.items():
            nav = nav_of(self.read(self.branch_out, rel))
            self.assertEqual(MARKED_RE.findall(nav), marks, rel)

    # -- the staging document pages (full Markdown body) -------------------

    def doc_body(self, html):
        found = DOC_BODY_RE.findall(html)
        if len(found) != 1:
            raise AssertionError(f"expected one document body, found {len(found)}")
        return found[0]

    def staging_doc_pages(self):
        return [rel for rel in self.staging_html()
                if rel.startswith("draft/documents/")
                and rel != "draft/documents/index.html"]

    def test_staging_document_pages_have_one_h1_and_a_body(self):
        # Held pages (the body-hold list) carry the GitHub link paragraph in
        # place of a rendered body; they are checked by the hold tests below
        # and excluded from the rendered-body check here.
        held = {staging_doc_rel(p) for p in holds_entries()}
        pages = self.staging_doc_pages()
        self.assertGreater(len(pages), 300)
        for rel in pages:
            html = self.read(self.branch_out, rel)
            self.assertEqual(len(H1_RE.findall(html)), 1, rel)
            body = self.doc_body(html)
            self.assertTrue(body.strip(), rel)
            if rel not in held:
                self.assertNotIn(HOLD_SENTENCE, html, rel)
            self.assertIn("Read the full text on GitHub", html, rel)
            # The body follows the record block and the GitHub link.
            self.assertLess(html.index("</dl>"), html.index(DOC_BODY_OPEN), rel)
            self.assertLess(html.index("Read the full text on GitHub"),
                            html.index(DOC_BODY_OPEN), rel)

    def test_sample_documents_render_with_no_escaped_tag_text(self):
        for doc in SAMPLE_DOCS:
            rel = f"draft/documents/{doc[:-3]}/index.html"
            html = self.read(self.branch_out, rel)
            body = self.doc_body(html)
            self.assertRegex(body, r"<h2 id=\"[^\"]+\">", rel)
            self.assertIsNone(ESCAPED_TAG_RE.search(body), rel)
            self.assertIsNone(ESCAPED_TAG_RE.search(html), rel)
            self.assertNotIn("{{", html, rel)

    def test_render_failure_fails_loudly_with_its_path(self):
        tmp = Path(tempfile.mkdtemp(prefix="web-staging-doc-"))
        saved = self.mod.REPO_ROOT
        try:
            (tmp / "governance").mkdir()
            (tmp / "governance" / "bad.md").write_text(
                "# Title\n\nsee ![alt](x.png)\n", encoding="utf-8")
            self.mod.REPO_ROOT = tmp
            with self.assertRaises(self.mod.BuildError) as cm:
                self.mod.staging_document_body("governance/bad.md")
        finally:
            self.mod.REPO_ROOT = saved
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertIn("governance/bad.md", str(cm.exception))
        self.assertIn("failed to render", str(cm.exception))

    # -- the body-hold list ----------------------------------------------

    def assert_held_page(self, path, out=None):
        rel = staging_doc_rel(path)
        html = self.read(self.branch_out if out is None else out, rel)
        body = self.doc_body(html)
        url = BLOB_BASE + path
        self.assertEqual(
            body,
            f'<p><a href="{url}" target="_blank" rel="noopener noreferrer">'
            f'{HOLD_SENTENCE}<span class="vh"> (opens in a new tab)</span>'
            "</a></p>", rel)
        self.assertIsNone(BODY_BLOCK_RE.search(body), rel)
        self.assertEqual(html.count(HOLD_SENTENCE), 1, rel)
        # The record block's link to the same blob URL is still there.
        self.assertIn(f'<a class="start" href="{url}" target="_blank"', html,
                      rel)
        self.assertIn("Read the full text on GitHub", html, rel)

    def test_held_page_has_no_rendered_body(self):
        # The tracked list is empty since the seven holds were lifted; the
        # hold rendering is exercised on a repointed one-entry holds file.
        self.assertEqual(holds_entries(), [])
        path = "governance/register-canonical-citations.md"
        unheld = self.read(self.branch_out, staging_doc_rel(path))
        self.assertNotIn(HOLD_SENTENCE, unheld)
        tmp = Path(tempfile.mkdtemp(prefix="web-staging-holds-"))
        try:
            holds = tmp / "holds.txt"
            holds.write_text(f"# one hold\n{path}\n", encoding="utf-8")
            out = tmp / "out"
            proc = subprocess.run(
                [sys.executable, "-I", "-B", "-c", REPOINT_DRIVER,
                 str(BUILD), str(holds), "--draft-branch", "--out", str(out)],
                cwd=REPO_ROOT, capture_output=True, text=True,
                timeout=TIMEOUT,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assert_held_page(path, out)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_every_held_page_passes_the_structural_check(self):
        for path in holds_entries():
            with self.subTest(path=path):
                self.assert_held_page(path)

    def test_unheld_sample_bodies_unchanged(self):
        held = set(holds_entries())
        for doc in SAMPLE_DOCS:
            self.assertNotIn(doc, held)
            html = self.read(self.branch_out, staging_doc_rel(doc))
            body = self.doc_body(html)
            self.assertNotIn(HOLD_SENTENCE, html, doc)
            self.assertRegex(body, r"<h2 id=\"[^\"]+\">", doc)
            # The page body is the renderer's own output for the document,
            # with the staging prefix in place of {{BASE}}.
            want = self.mod.staging_document_body(doc).replace(
                "{{BASE}}", "/draft")
            for old, new in self.mod.STAGING_LINK_SWAPS:
                want = want.replace("/draft" + old, "/draft" + new)
            self.assertEqual(body, want, doc)

    def test_unknown_holds_entry_fails_the_build(self):
        tmp = Path(tempfile.mkdtemp(prefix="web-staging-holds-"))
        try:
            holds = tmp / "holds.txt"
            unknown = "governance/no-such-document-for-holds.md"
            holds.write_text(
                HOLDS_FILE.read_text(encoding="utf-8") + unknown + "\n",
                encoding="utf-8")
            for options in (("--check", "--draft-branch"),
                            ("--draft-branch", "--out", str(tmp / "out"))):
                proc = subprocess.run(
                    [sys.executable, "-I", "-B", "-c", REPOINT_DRIVER,
                     str(BUILD), str(holds), *options],
                    cwd=REPO_ROOT, capture_output=True, text=True,
                    timeout=TIMEOUT,
                )
                self.assertNotEqual(proc.returncode, 0, options)
                self.assertIn(unknown, proc.stderr, options)
                self.assertIn(str(holds), proc.stderr, options)
                self.assertFalse((tmp / "out").exists(), options)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_holds_loader_refuses_a_duplicate_and_skips_comments(self):
        tmp = Path(tempfile.mkdtemp(prefix="web-staging-holds-"))
        try:
            holds = tmp / "holds.txt"
            holds.write_text("# note\n\n  a/b.md  \n#c/d.md\n",
                             encoding="utf-8")
            self.assertEqual(self.mod.load_draft_body_holds(holds),
                             ("a/b.md",))
            holds.write_text("a/b.md\n\na/b.md\n", encoding="utf-8")
            with self.assertRaises(self.mod.BuildError) as cm:
                self.mod.load_draft_body_holds(holds)
            self.assertIn("duplicate", str(cm.exception))
            self.assertIn("a/b.md", str(cm.exception))
            self.assertIn(str(holds), str(cm.exception))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_holds_file_constant_points_at_the_tracked_file(self):
        self.assertEqual(self.mod.DRAFT_BODY_HOLDS_FILE, HOLDS_FILE)
        self.assertEqual(self.mod.DRAFT_BODY_HOLD_SENTENCE, HOLD_SENTENCE)

    def test_default_build_reads_no_holds_file(self):
        # A default build with the holds constant pointed at a missing file
        # still succeeds, so it never opens the file.
        tmp = Path(tempfile.mkdtemp(prefix="web-staging-holds-"))
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-B", "-c", REPOINT_DRIVER,
                 str(BUILD), str(tmp / "missing.txt"), "--check"],
                cwd=REPO_ROOT, capture_output=True, text=True,
                timeout=TIMEOUT,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        for rel in self.default:
            if rel.endswith(".html"):
                html = self.read(self.default_out, rel)
                self.assertNotIn(HOLD_SENTENCE, html, rel)

    def test_root_document_pages_have_no_body(self):
        rel = "documents/governance/template-quickstart/index.html"
        for tree in (self.default_out, self.branch_out):
            html = self.read(tree, rel)
            self.assertNotIn(DOC_BODY_OPEN, html)
            self.assertNotIn("doc-body.css", html)

    def test_staging_404_has_exactly_one_robots_meta(self):
        html = self.read(self.branch_out, "draft/404.html")
        self.assertEqual(len(ROBOTS_RE.findall(html)), 1)
        self.assertIn('<meta name="robots" content="noindex,nofollow">', html)
        root = self.read(self.default_out, "404.html")
        self.assertEqual(len(ROBOTS_RE.findall(root)), 1)
        self.assertEqual(root, self.read(self.branch_out, "404.html"))

    def test_default_build_has_no_document_body_and_no_new_asset(self):
        self.assertNotIn("assets/doc-body.css", self.default)
        self.assertFalse(any(rel.endswith("doc-body.css")
                             for rel in self.default))
        for rel in self.default:
            if rel.endswith(".html"):
                html = self.read(self.default_out, rel)
                self.assertNotIn(DOC_BODY_OPEN, html, rel)
                self.assertNotIn("doc-body.css", html, rel)

    def test_stylesheet_copied_and_linked_from_staging_documents_only(self):
        source = REPO_ROOT / ".web" / "static" / "doc-body.css"
        self.assertEqual(self.branch["draft/assets/doc-body.css"],
                         hashlib.sha256(source.read_bytes()).hexdigest())
        link = '<link rel="stylesheet" href="/draft/assets/doc-body.css">'
        docs = set(self.staging_doc_pages())
        for rel in self.staging_html():
            html = self.read(self.branch_out, rel)
            if rel in docs:
                self.assertEqual(html.count(link), 1, rel)
            else:
                self.assertNotIn("doc-body.css", html, rel)

    def test_stylesheet_alignment_classes(self):
        css = (REPO_ROOT / ".web" / "static" / "doc-body.css").read_text(
            encoding="utf-8")
        for side in ("left", "center", "right"):
            self.assertRegex(
                css, r"th\.align-" + side + r", \.doc-body td\.align-" + side
                + r" \{ text-align: " + side + r"; \}")
        self.assertNotRegex(css, r"url\(|@import|expression\(")
        template = (REPO_ROOT / ".web" / "templates-draft"
                    / "document-full.html").read_text(encoding="utf-8")
        self.assertNotRegex(template, r"<style\b|\sstyle\s*=")
        self.assertIn(
            '<link rel="stylesheet" href="{{BASE}}/assets/doc-body.css">',
            template)

    def test_staging_table_alignment_uses_classes_not_style(self):
        for rel in self.staging_doc_pages():
            html = self.read(self.branch_out, rel)
            self.assertNotRegex(html, r"<t[hd][^>]*\sstyle=", rel)

    def test_root_files_unchanged_but_headers_and_redirects(self):
        root = {rel: digest for rel, digest in self.branch.items()
                if not rel.startswith("draft/")}
        self.assertEqual(sorted(root), sorted(self.default))
        changed = sorted(rel for rel in root if root[rel] != self.default[rel])
        self.assertEqual(changed, ["_headers", "_redirects"])


if __name__ == "__main__":
    unittest.main()
