"""The licence map and the checks that read it: gate 15's map check, gate 1's README value.

Synthetic trees live in a temporary directory with their own git index, so no
test changes this repository.
"""
import contextlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# The repository root, stated literally for this file's location
# (<root>/.claude/skills/corpus-management/tests/).
ROOT = Path(__file__).resolve().parents[4]
TOOLS = ROOT / ".claude/skills/corpus-management/tools"
sys.path.insert(0, str(TOOLS))


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, TOOLS / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GATE = _load("licence_gate", "lint-license-consistency.py")
ENGINE = GATE._engine()
METADATA = _load("licence_metadata_gate", "lint-metadata.py")

DOCUMENTS, TOOL = ENGINE.CANONICAL_LICENSE, ENGINE.TOOL_LICENSE
SMALL_MAP = """\
schema_version = 1

[licences."CC BY-SA 4.0"]
spdx = "CC-BY-SA-4.0"
text = "LICENSE"

[licences."Apache-2.0"]
spdx = "Apache-2.0"
text = "LICENSES/Apache-2.0.txt"

[licences."owner terms"]

[[area]]
name = "Documents"
licence = "CC BY-SA 4.0"
origin = "own"
paths = ["risk/**", "tools/*.md", "LICENSE", "LICENSES/**"]

[[area]]
name = "Tools"
licence = "Apache-2.0"
origin = "own"
paths = ["tools/*.py", "LICENSES/licence-map.toml"]

[[area]]
name = "Lists"
licence = "CC BY-SA 4.0"
origin = "own"
reason = "Titles from another publisher."
paths = ["tools/titles.py"]

[[area]]
name = "Copied"
licence = "Apache-2.0"
origin = "copied"
terms = "vendor/NOTICE"
paths = ["vendor/**"]
"""
DOCUMENT = "# T\n\n**Document Title:** T\\\n**License:** CC BY-SA 4.0\n\nText.\n"
FILES = {
    "LICENSE": (ROOT / "LICENSE").read_text(encoding="utf-8"),
    "LICENSES/Apache-2.0.txt": (ROOT / "LICENSES/Apache-2.0.txt").read_text(encoding="utf-8"),
    "LICENSES/licence-map.toml": SMALL_MAP,
    "risk/policy.md": DOCUMENT,
    "tools/README.md": DOCUMENT,
    "tools/run.py": "print(1)\n",
    "tools/titles.py": "T = 1\n",
    "vendor/NOTICE": "n\n",
    "vendor/rule.md": "# Rule\n",
}


class SmallTree(unittest.TestCase):
    """A small repository whose map and files a test changes one at a time."""

    def run_gate(self, changes=None, paths=(), links=None):
        """Exit status and output of the gate on the small tree with ``changes`` made."""
        files = {**FILES, **(changes or {})}
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, env, clear=True):
            root = Path(d).resolve()
            for rel, text in files.items():
                if text is not None:
                    (root / rel).parent.mkdir(parents=True, exist_ok=True)
                    (root / rel).write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
            for rel, target in (links or {}).items():
                (root / rel).symlink_to(target)
            for args in (["init", "-q"], ["add", "-A"]):
                subprocess.run(["git", "-C", d, *args], check=True, capture_output=True)
            out = io.StringIO()
            with patch.object(GATE, "REPO_ROOT", root), \
                    patch.object(GATE, "DEFAULT_PATHS", [str(root)]), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    code = GATE.main(["gate", *(str(root / p) for p in paths)])
                except SystemExit as exc:
                    code = exc.code
        return code, out.getvalue()

    def assert_finding(self, changes, *texts, links=None):
        code, out = self.run_gate(changes, links=links)
        self.assertEqual(code, 1, out)
        for text in texts:
            self.assertIn(text, out)

    def assert_refused(self, changes, text):
        code, out = self.run_gate(changes)
        self.assertEqual(code, 2, out)
        self.assertIn(text, out)

    def test_small_tree_passes(self):
        code, out = self.run_gate()
        self.assertEqual(code, 0, out)
        self.assertIn(f"{len(FILES)} tracked file(s)", out)

    def test_file_without_a_licence_fails(self):
        for rel in ("setup.cfg", "tools/new.sh", "newdomain/policy.md"):
            with self.subTest(rel=rel):
                self.assert_finding({rel: DOCUMENT if rel.endswith(".md") else "x\n"},
                                    f"=== {rel} ===", "no area of the licence map names this file")

    def test_document_under_the_tool_licence_in_the_map_fails(self):
        wider = SMALL_MAP.replace('"tools/*.py", ', '"tools/*.py", "tools/README.md", ')
        self.assert_finding({"LICENSES/licence-map.toml": wider, "tools/README.md": "# T\n"},
                            "=== tools/README.md ===", "puts a document or page under Apache-2.0")

    def test_page_and_image_under_the_tool_licence_fail(self):
        for suffix in ("html", "css", "svg", "png"):
            with self.subTest(suffix=suffix):
                area = {"name": "x", "licence": TOOL, "origin": "own", "paths": ["a/**"]}
                self.assertTrue(ENGINE.file_findings(f"a/x.{suffix}", {"areas": [area]}))

    def test_document_that_declares_the_tool_licence_fails(self):
        text = DOCUMENT.replace(DOCUMENTS, TOOL)
        self.assert_finding({"risk/policy.md": text}, "'Apache-2.0' differs from canonical 'CC BY-SA 4.0'",
                            "'Apache-2.0' differs from the licence map ('CC BY-SA 4.0')")

    def test_own_notice_that_declares_the_tool_licence_fails(self):
        # The field check skips the name NOTICE.md; the map check does not.
        self.assert_finding({"risk/NOTICE.md": DOCUMENT.replace(DOCUMENTS, TOOL)},
                            "=== risk/NOTICE.md ===", "differs from the licence map")

    def test_document_with_a_metadata_block_and_no_licence_fails(self):
        self.assert_finding({"risk/policy.md": "# T\n\n**Document Title:** T\n\nText.\n"},
                            "=== risk/policy.md ===", "no License field")

    def test_tool_under_the_document_licence_without_a_reason_fails(self):
        bare = SMALL_MAP.replace('reason = "Titles from another publisher."\n', "")
        self.assert_finding({"LICENSES/licence-map.toml": bare},
                            "=== tools/titles.py ===", "under CC BY-SA 4.0 without a reason")

    def test_spdx_line_that_differs_from_the_map_fails(self):
        self.assert_finding({"tools/run.py": "# SPDX-License-Identifier: CC-BY-SA-4.0\n"},
                            "=== tools/run.py ===", "SPDX identifier 'CC-BY-SA-4.0'")
        self.assert_finding({"risk/policy.md": "**SPDX-License-Identifier:** Apache-2.0\\\n" + DOCUMENT},
                            "=== risk/policy.md ===", "SPDX identifier 'Apache-2.0'")
        code, out = self.run_gate({"tools/run.py": "# SPDX-License-Identifier: Apache-2.0\n"})
        self.assertEqual(code, 0, out)

    def test_changed_licence_text_fails(self):
        for rel, name in (("LICENSE", DOCUMENTS), ("LICENSES/Apache-2.0.txt", TOOL)):
            with self.subTest(rel=rel):
                self.assert_finding({rel: FILES[rel] + "x"},
                                    f"the text of {name} is not the official licence text")

    def test_entry_for_a_file_that_is_not_tracked_fails(self):
        self.assert_finding({"tools/titles.py": None}, "names 'tools/titles.py', which is not a tracked file")
        self.assert_finding({"vendor/NOTICE": None}, "names 'vendor/NOTICE', which is not a tracked file")

    def test_folder_entry_that_names_no_file_passes(self):
        wider = SMALL_MAP.replace('"tools/*.py", ', '"tools/*.py", "empty/**", "empty/*.sh", ')
        code, out = self.run_gate({"LICENSES/licence-map.toml": wider})
        self.assertEqual(code, 0, out)

    def test_own_text_that_is_not_utf8_fails(self):
        latin, wide = "# caf\u00e9\n".encode("latin-1"), "# SPDX\n".encode("utf-16-le")
        for rel, raw in (("tools/run.py", latin), ("tools/run.py", wide), ("tools/README.md", latin),
                         ("risk/data.json", latin), ("risk/note.txt", wide), ("risk/hook", latin),
                         ("setup.cfg", latin), ("COPYING", b"\xff\xfe" + wide), ("vendor/rule.md", latin)):
            with self.subTest(rel=rel, raw=raw):
                self.assert_finding({rel: raw}, f"=== {rel} ===", "not UTF-8")

    def test_binary_file_and_copied_program_that_are_not_utf8_pass(self):
        binary = {"risk/a.png": b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\xff", "risk/a.woff2": b"wOF2\0\1\0\0\xff",
                  "risk/a.pdf": b"%PDF-1.7\n%\xe2\xe3\n", "risk/blob": b"\xff\0\xfe",
                  "vendor/old.py": b"# caf\xe9\n", "risk/caf.txt": "caf\u00e9\n"}
        code, out = self.run_gate(binary)
        self.assertEqual(code, 0, out)
        self.assertIn(f"{len(FILES) + len(binary)} tracked file(s)", out)

    def test_symbolic_link_fails(self):
        self.assert_finding({}, "=== risk/link.md ===", "a symbolic link", links={"risk/link.md": "policy.md"})

    def test_map_that_cannot_be_used_refuses(self):
        rel = "LICENSES/licence-map.toml"
        self.assert_refused({rel: None}, "missing, or not a regular file")
        self.assert_refused({rel: "= broken"}, "not valid TOML")
        for old, new, text in (
            ("schema_version = 1", "schema_version = 2", "schema_version = 1"),
            ('spdx = "Apache-2.0"\n', 'spdx = "MIT"\n', "must be listed with spdx"),
            ('name = "Tools"', 'name = "Documents"', "used twice"),
            ('licence = "Apache-2.0"\norigin = "own"', 'licence = "MIT"\norigin = "own"', "not listed"),
            ('licence = "Apache-2.0"\norigin = "own"', 'licence = "owner terms"\norigin = "own"', "own work is under"),
            ('origin = "copied"', 'origin = "found"', "origin must be"),
            ('terms = "vendor/NOTICE"\n', "", "must name the file with its terms"),
            ('"vendor/**"', '"**"', "not a path form"),
            ('"vendor/**"', '"vendor/*"', "not a path form"),
            ('"vendor/**"', '"../vendor/**"', "not a path form"),
            ('"vendor/**"', '"risk/**"', "listed twice"),
            ('reason = "Titles', 'why = "Titles', "the fields must be"),
        ):
            with self.subTest(new=new):
                self.assertIn(old, SMALL_MAP)
                self.assert_refused({rel: SMALL_MAP.replace(old, new, 1)}, text)

    def test_tree_without_git_refuses(self):
        with patch.object(GATE, "require_own_git_dir", return_value="no repository"):
            code, out = self.run_gate()
        self.assertEqual(code, 2, out)
        self.assertIn("the tracked files cannot be checked", out)

    def test_named_paths_limit_the_check(self):
        changes = {"tools/new.sh": "x\n"}
        code, out = self.run_gate(changes, paths=["risk"])
        self.assertEqual(code, 0, out)
        self.assertIn("1 tracked file(s)", out)
        for path in ("tools", "tools/new.sh"):
            code, out = self.run_gate(changes, paths=[path])
            self.assertEqual(code, 1, out)
            self.assertIn("=== tools/new.sh ===", out)

    def test_last_entry_decides(self):
        parsed = ENGINE.parse_map(SMALL_MAP)
        self.assertEqual(ENGINE.area_of("tools/run.py", parsed)["name"], "Tools")
        self.assertEqual(ENGINE.area_of("tools/titles.py", parsed)["name"], "Lists")
        self.assertIsNone(ENGINE.area_of("tools/deep/run.py", parsed))
        self.assertIsNone(ENGINE.area_of("riskier/x.md", parsed))


class RealMapTests(unittest.TestCase):
    """The library's own map, and the texts that must agree with it."""

    @classmethod
    def setUpClass(cls):
        cls.map = GATE.load_map(ROOT)
        cls.tracked = GATE.tracked_files(ROOT)

    def licence(self, rel):
        area = ENGINE.area_of(rel, self.map)
        return (area["licence"], area["origin"]) if area else None

    def test_boundary(self):
        skill = ".claude/skills/corpus-management/"
        for rel, expected in {
            "risk/policy-risk-management.md": (DOCUMENTS, "own"),
            "executive/README.md": (DOCUMENTS, "own"),
            "NOTICE.md": (DOCUMENTS, "own"),
            ".claude/CLAUDE.md": (DOCUMENTS, "own"),
            skill + "SKILL.md": (DOCUMENTS, "own"),
            skill + "tools/README.md": (DOCUMENTS, "own"),
            skill + "data/taxonomy.yml": (DOCUMENTS, "own"),
            skill + "tools/alignment_citation_ids.json": (TOOL, "own"),
            skill + "tools/alignment_citation_reference.py": (TOOL, "own"),
            skill + "tools/ccm_aicm_reference.py": (TOOL, "own"),
            skill + "tools/cobit_iso31000_reference.py": (TOOL, "own"),
            skill + "tools/iso27001_reference.py": (TOOL, "own"),
            skill + "tools/iso_27001_reference.py": (TOOL, "own"),
            skill + "tools/lint-ssdf-control-ids.py": (TOOL, "own"),
            skill + "tools/nist_csf_reference.py": (TOOL, "own"),
            skill + "tools/tsc_reference.py": (TOOL, "own"),
            skill + "src/defaults/grc/language.toml": (TOOL, "own"),
            skill + "tests/test_linters.py": (TOOL, "own"),
            skill + "tests/test_web_draft.py": (TOOL, "own"),
            ".web/templates-draft/landing.html": (DOCUMENTS, "own"),
            ".web/static/home-cards.css": (DOCUMENTS, "own"),
            ".web/static/images/grclibrary-card.png": (DOCUMENTS, "own"),
            ".web/static/doc-body.css": (DOCUMENTS, "own"),
            ".web/build.py": (TOOL, "own"),
            ".web/md_render.py": (TOOL, "own"),
            ".web/tools/test_md_render.py": (TOOL, "own"),
            ".claude/hooks/block-bulk-git-add.py": (TOOL, "own"),
            ".claude/settings.json": (TOOL, "own"),
            skill + "tools/lint-license-consistency.py": (TOOL, "own"),
            skill + "tools/run_all_audits.sh": (TOOL, "own"),
            skill + "tools/git-hooks/pre-push": (TOOL, "own"),
            skill + "tests/test_licence_map.py": (TOOL, "own"),
            ".claude/rules/aiqt/00-project-integrity.md": (TOOL, "copied"),
            ".claude/skills/cleanlanguage/SKILL.md": (DOCUMENTS, "copied"),
            ".web/baseline/baseline.css": (TOOL, "copied"),
            ".web/site-card/build_card.js": (TOOL, "copied"),
            ".web/site-card/card-fonts/Inter-Bold.otf": ("OFL-1.1", "copied"),
            ".web/baseline/marks/orcid-id.svg": ("owner terms", "copied"),
        }.items():
            with self.subTest(rel=rel):
                self.assertEqual(self.licence(rel), expected)

    def test_no_own_document_or_page_is_under_the_tool_licence(self):
        own = [rel for rel in self.tracked if self.licence(rel) == (TOOL, "own")]
        self.assertTrue(own)
        self.assertEqual([rel for rel in own if Path(rel).suffix.lower() in ENGINE.DOCUMENT_SUFFIXES], [])

    def test_card_image_entry_names_the_terms_of_its_logo(self):
        area = ENGINE.area_of(".web/static/images/grclibrary-card.png", self.map)
        self.assertIn(".web/baseline/NOTICE.md", area["reason"])

    def test_every_vendored_pin_is_copied_work(self):
        # Files pinned to an upstream release are not the project's own work.
        pins = (ROOT / ".web/site-card/pin.toml").read_text(encoding="utf-8")
        pinned = re.findall(r'^"([^"]+)" = "[0-9a-f]{64}"$', pins, re.M)
        self.assertGreater(len(pinned), 30)
        for rel in pinned:
            with self.subTest(rel=rel):
                self.assertEqual(self.licence(rel)[1], "copied")

    def test_tool_licence_text_is_the_official_one(self):
        text = (ROOT / "LICENSES/Apache-2.0.txt").read_bytes()
        for rel in (".claude/aiqt/LICENSE", ".web/baseline/LICENSE"):
            self.assertEqual(text, (ROOT / rel).read_bytes(), rel)

    def test_root_texts_agree_with_the_map(self):
        for rel in ("NOTICE.md", "README.md", "CONTRIBUTING.md", "AUTHORS.md", "CITATION.cff"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(rel=rel):
                for needed in ("LICENSES/licence-map.toml", DOCUMENTS, TOOL):
                    self.assertIn(needed, text)
        for rel in ("NOTICE.md", "README.md", "CONTRIBUTING.md", "AUTHORS.md"):
            self.assertIn("LICENSES/Apache-2.0.txt", (ROOT / rel).read_text(encoding="utf-8"), rel)
        self.assertIn("\nlicense: CC-BY-SA-4.0\n", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))

    def test_public_text_labels_no_whole_library_licence_and_tells_no_history(self):
        whole = re.compile(
            r"(?:The library|This library|The repository content) is released under|"
            r"Original (?:GRC Library|repository) (?:material|content) is|GRC-original|"
            r"public CC BY-SA 4\.0 repository|library's own\s+text stays")
        history = re.compile(
            r"(?i)relicensed (?:to|from)|(?:formerly|previously|earlier|before) (?:under|licensed)|"
            r"(?:moved|changed|switched) (?:from|to) (?:CC BY-SA|Apache)|D-grc-|D-\d{3,}")
        for rel in ("NOTICE.md", "README.md", "CONTRIBUTING.md", "AUTHORS.md", "CITATION.cff", "SECURITY.md",
                    "LICENSES/licence-map.toml", ".claude/CLAUDE.md", ".web/templates-draft/license.html",
                    "governance/charter-governance-library.md", "privacy/template-dpia.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(rel=rel):
                self.assertIsNone(whole.search(text))
                self.assertIsNone(history.search(text))


class LinkGateTests(unittest.TestCase):
    """The external-link gate leaves out the pinned Apache-2.0 text and nothing else."""

    def test_only_the_pinned_text_is_left_out(self):
        gate = _load("licence_link_gate", "lint-external-link-domains.py")
        pinned = ROOT / "LICENSES/Apache-2.0.txt"
        self.assertNotIn("www.apache.org", gate.ALLOW_LIST)
        self.assertIn("www.apache.org", [host for _, host in gate.scan(pinned)])
        others = [ROOT / "LICENSES/other.txt", ROOT / "LICENSES/licence-map.toml",
                  ROOT / "nested/LICENSES/Apache-2.0.txt", ROOT / "Apache-2.0.txt"]
        scanned = []
        with patch.object(gate, "iter_targets", return_value=[pinned, *others]), \
                patch.object(gate, "scan", side_effect=lambda p: scanned.append(p) or []), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(gate.main(["gate"]), 0)
        self.assertEqual(scanned, others)


class ReadmeLicenceTests(unittest.TestCase):
    """Gate 1 reads the value of a domain README's License field, not only its presence."""

    def findings(self, value):
        engine = METADATA._engine()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            readme = root / "risk/README.md"
            readme.parent.mkdir()
            readme.write_text(f"# Risk\n\n**Document Title:** Risk\\\n**License:** {value}\n", encoding="utf-8")
            with patch.object(METADATA, "REPO_ROOT", root):
                found = METADATA.check_file(readme)
        self.assertTrue(engine)
        return [f for f in found if "License" in f]

    def test_value_is_checked(self):
        self.assertEqual(self.findings(DOCUMENTS), [])
        for value in (TOOL, "CC BY 4.0", ""):
            with self.subTest(value=value):
                self.assertEqual(len(self.findings(value)), 1)


if __name__ == "__main__":
    unittest.main()
