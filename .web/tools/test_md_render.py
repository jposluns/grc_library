"""Tests for .web/md_render.py (standard library unittest only).

Run from the repository root: python3 -B .web/tools/test_md_render.py -v

The page tests run this file too (FullDocumentTextTests.test_the_renderer_tests_pass in
.claude/skills/corpus-management/tests/test_web_draft.py), so their gate runs it.
"""

import html
import os
import re
import sys
import unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, ".web"))

import md_render  # noqa: E402
from md_render import (  # noqa: E402
    EMITTED_TAGS,
    LinkTarget,
    MarkdownError,
    origin_link,
    render_document,
    render_markdown,
)

SRC = "governance/example.md"
BLOB = "https://github.com/jposluns/grc_library/blob/main/"
EN = chr(0x2013)
EM = chr(0x2014)

SAMPLES = (
    "governance/policy-exception-and-risk-acceptance-management.md",
    "governance/template-quickstart.md",
)

# The build's draft refusal rules for dashes, style and script elements,
# style attributes and on* attributes (copied from build.py, not imported).
REFUSALS = (
    ("en dash", re.compile(EN)),
    ("em dash", re.compile(EM)),
    ("style element", re.compile(r"<style\b", re.I)),
    ("script element", re.compile(r"<script\b(?![^>]*\bsrc=)", re.I)),
    ("style attribute", re.compile(r"\sstyle\s*=", re.I)),
    ("on* attribute", re.compile(r"\son[a-z]+\s*=", re.I)),
)


def pages(path, fragment):
    """A resolver such as the build's: a Markdown file under two folders has
    a page and an origin, "gone.md" is refused, the rest is on GitHub."""
    part = f"#{fragment}" if fragment else ""
    if path.endswith("gone.md"):
        raise ValueError("no such file")
    if path.endswith(".md") and path.split("/")[0] in ("governance", "risk"):
        return LinkTarget("{{BASE}}/documents/" + path[:-3] + "/" + part,
                          False, BLOB + path, "The <title>")
    return LinkTarget(BLOB + path + part, True)


def md(text, **kw):
    kw.setdefault("source_rel", SRC)
    return render_markdown(text, **kw)


class _Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_startendtag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def tags_of(fragment):
    c = _Collector()
    c.feed(fragment)
    c.close()
    return c.tags


class Constructs(unittest.TestCase):
    def test_headings(self):
        out = md("# Title\n\n### Sub *part* ###\n")
        self.assertIn('<h1 id="title">Title</h1>', out)
        self.assertIn('<h3 id="sub-part">Sub <em>part</em></h3>', out)
        out = md("# Title\n###### Six\n", heading_offset=1)
        self.assertIn('<h2 id="title">', out)
        self.assertIn('<h6 id="six">', out)

    def test_paragraphs(self):
        out = md("one\ntwo\n\nthree\n")
        self.assertEqual(out, "<p>one\ntwo</p>\n<p>three</p>\n")

    def test_hard_breaks(self):
        out = md("one  \ntwo\\\nthree\n")
        self.assertEqual(out, "<p>one<br>\ntwo<br>\nthree</p>\n")

    def test_emphasis(self):
        out = md("*a* _b_ **c** __d__ ***e*** snake_case_name\n")
        self.assertIn("<em>a</em>", out)
        self.assertIn("<em>b</em>", out)
        self.assertIn("<strong>c</strong>", out)
        self.assertIn("<strong>d</strong>", out)
        self.assertIn("<em><strong>e</strong></em>", out)
        self.assertIn("snake_case_name", out)

    def test_code_spans(self):
        out = md("use `a < b` and `` x`y `` here\n")
        self.assertIn("<code>a &lt; b</code>", out)
        self.assertIn("<code>x`y</code>", out)

    def test_list_tight(self):
        out = md("- a\n- b\n")
        self.assertEqual(out, "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n")

    def test_list_loose(self):
        out = md("- a\n\n- b\n")
        self.assertEqual(out, "<ul>\n<li><p>a</p>\n</li>\n<li><p>b</p>\n</li>\n</ul>\n")

    def test_list_nested(self):
        out = md("- a\n  - b\n  - c\n- d\n")
        self.assertIn("<li>a\n<ul>\n<li>b</li>\n<li>c</li>\n</ul>\n</li>", out)
        self.assertIn("<li>d</li>", out)

    def test_list_ordered_start(self):
        out = md("3. three\n4. four\n")
        self.assertTrue(out.startswith('<ol start="3">\n<li>three</li>'))
        self.assertEqual(md("1. one\n").splitlines()[0], "<ol>")

    def test_blockquotes(self):
        out = md("> quoted\n> more\n")
        self.assertEqual(out, "<blockquote>\n<p>quoted\nmore</p>\n</blockquote>\n")

    def test_rule(self):
        self.assertEqual(md("a\n\n---\n\nb\n"), "<p>a</p>\n<hr>\n<p>b</p>\n")

    def test_fences(self):
        out = md("```python\nx = '<a>'\n```\n")
        self.assertEqual(
            out, '<pre><code class="language-python">x = &#x27;&lt;a&gt;&#x27;\n</code></pre>\n'
        )

    def test_tables(self):
        out = md("| A | B | C | D |\n|:--|:-:|--:|---|\n| 1 | 2 | 3 | 4 |\n")
        self.assertIn('<th scope="col" class="align-left">A</th>', out)
        self.assertIn('<th scope="col" class="align-center">B</th>', out)
        self.assertIn('<th scope="col" class="align-right">C</th>', out)
        self.assertIn('<th scope="col">D</th>', out)
        self.assertIn('<td class="align-right">3</td>', out)
        self.assertNotIn("style", out)
        self.assertIn('<div class="tablewrap">', out)

    def test_external_links(self):
        out = md("[site](https://aiqt.ai/a?b=1)\n")
        self.assertIn(
            '<a href="https://aiqt.ai/a?b=1" target="_blank" '
            'rel="noopener noreferrer">site<span class="vh"> (opens in a new tab)</span></a>',
            out,
        )

    def test_a_link_to_a_page_has_a_second_link_to_its_origin(self):
        out = md("[x](other.md#a), y\n", resolve_link=pages)
        self.assertEqual(
            out,
            '<p><a href="{{BASE}}/documents/governance/other/#a">x</a> '
            f'<a class="origin" href="{BLOB}governance/other.md" '
            'target="_blank" rel="noopener noreferrer">(origin document)'
            '<span class="vh">: The &lt;title&gt;, on GitHub (opens in a new '
            "tab)</span></a>, y</p>\n")
        self.assertIn(origin_link(BLOB + "governance/other.md",
                                  "The <title>"), out)

    def test_a_link_without_a_page_is_one_link(self):
        out = md("[x](../data/a.csv)\n", resolve_link=pages)
        self.assertEqual([a["href"] for t, a in tags_of(out) if t == "a"],
                         [BLOB + "data/a.csv"])
        self.assertNotIn("origin", out)

    def test_bare_address_is_a_link(self):
        out = md("See https://aiqt.ai/a_b(c)/d. And (http://iso.org/y).\n")
        links = [a["href"] for t, a in tags_of(out) if t == "a"]
        self.assertEqual(links, ["https://aiqt.ai/a_b(c)/d",
                                 "http://iso.org/y"])
        self.assertIn("</a>. And (<a", out)
        self.assertTrue(out.endswith("</a>).</p>\n"))
        self.assertNotIn("<a", md("`https://aiqt.ai`\n"))
        self.assertNotIn("<a", md("xhttps://aiqt.ai\n"))
        self.assertEqual(md("[https://w3.org](https://ietf.org)\n").count("<a"), 1)

    def test_slash_in_link_text_is_a_break_point(self):
        out = md("[a/b//c](https://aiqt.ai) a/b\n")
        self.assertIn(">a/<wbr>b//<wbr>c<", out)
        self.assertTrue(out.endswith("a/b</p>\n"))

    def test_document_result(self):
        text = "# T\n\nx\n\n## A & B\n\n[y](#a--b) [z](p.md#q)\n"
        got = render_document(text, source_rel=SRC, resolve_link=pages,
                              skip_lines=4)
        self.assertNotIn("<p>x", got.html)
        self.assertEqual(tuple(got.headings[0]), (2, "a--b", "A & B", 5))
        self.assertEqual(got.fragments, ((SRC, "a--b", 7),
                                         ("governance/p.md", "q", 7)))


class FailureModes(unittest.TestCase):
    def assertRefused(self, text, construct_part, line=None):
        with self.assertRaises(MarkdownError) as cm:
            md(text)
        self.assertIn(construct_part, cm.exception.construct)
        self.assertEqual(cm.exception.source_rel, SRC)
        if line is not None:
            self.assertEqual(cm.exception.line, line)
        return cm.exception

    def test_setext(self):
        self.assertRefused("Title\n=====\n", "setext", 2)

    def test_image(self):
        self.assertRefused("see ![alt](a.png)\n", "image", 1)

    def test_reference_link(self):
        self.assertRefused("[a][b]\n", "reference-style link", 1)
        self.assertRefused("x\n\n[b]: https://aiqt.ai\n", "link reference definition", 3)

    def test_footnote(self):
        self.assertRefused("text[^1]\n", "footnote reference", 1)
        self.assertRefused("[^1]: note\n", "footnote definition", 1)

    def test_tab_indent(self):
        self.assertRefused("\tcode\n", "tab-indented", 1)

    def test_javascript_scheme(self):
        self.assertRefused("[x](javascript:alert(1))\n", "link scheme 'javascript'", 1)

    def test_data_scheme(self):
        self.assertRefused("[x](data:text/html,hi)\n", "link scheme 'data'", 1)

    def test_refused_by_the_resolver(self):
        with self.assertRaises(MarkdownError) as cm:
            md("a\n\n[x](gone.md)\n", resolve_link=pages)
        self.assertEqual((cm.exception.construct, cm.exception.line),
                         ("link target", 3))

    def test_other_constructs(self):
        for text, construct in (
                ("<https://aiqt.ai>\n", "angle-bracket autolink"),
                ("~~x~~\n", "strikethrough"),
                ("[x](//aiqt.ai)\n", "protocol-relative"),
                ("[x](/a)\n", "root-relative"),
                ('[x](a.md "t")\n', "link title"),
                ("a\x07b\n", "control character")):
            self.assertRefused(text, construct, 1)

    def test_repository_escape(self):
        self.assertRefused("[x](../../etc/passwd)\n", "climbs out", 1)

    def test_column_mismatch(self):
        self.assertRefused("| a | b |\n|---|---|\n| 1 | 2 | 3 |\n", "column count mismatch", 3)

    def test_dash_lists_every_line(self):
        text = "ok\nan " + EN + " here\nfine\nand " + EM + " there\n"
        err = self.assertRefused(text, "dash", 2)
        self.assertEqual(err.construct, "dash")
        self.assertIn(f"{SRC}:2", str(err))
        self.assertIn(f"{SRC}:4", str(err))
        self.assertNotIn(f"{SRC}:3,", str(err))

    def test_dash_never_substituted(self):
        with self.assertRaises(MarkdownError):
            md("a " + EM + " b\n")


class HeadingIds(unittest.TestCase):
    def test_stable_across_runs(self):
        text = "# Alpha\n## Alpha\n## Beta *x*\n### Alpha\n"
        a = md(text)
        b = md(text)
        self.assertEqual(a, b)
        ids = re.findall(r'id="([^"]+)"', a)
        self.assertEqual(ids, ["alpha", "alpha-1", "beta-x", "alpha-2"])

    def test_reserved_id_is_refused(self):
        for text in ("# Main content\n", "## Copy status\n"):
            with self.assertRaises(MarkdownError) as cm:
                md(text)
            self.assertIn("heading id", cm.exception.construct)

    def test_ids_are_those_of_github(self):
        ids = re.findall(r'id="([^"]+)"', md(
            "# A & B, c_d (e)\n## 1.2 `x-y`\n## \u00c9t\u00e9\n"
            "## [k](https://aiqt.ai)\n"))
        self.assertEqual(ids, ["a--b-c_d-e", "12-x-y", "\u00e9t\u00e9", "k"])


class LinkMapping(unittest.TestCase):
    def href(self, dest, source_rel="governance/sub/doc.md"):
        out = md(f"[x]({dest})\n", source_rel=source_rel, resolve_link=pages)
        return re.search(r'href="([^"]*)"', out).group(1)

    def test_sibling(self):
        self.assertEqual(self.href("peer.md"), "{{BASE}}/documents/governance/sub/peer/")

    def test_parent(self):
        self.assertEqual(self.href("../../risk/r.md"), "{{BASE}}/documents/risk/r/")

    def test_root_file(self):
        self.assertEqual(self.href("../../README.md"), BLOB + "README.md")

    def test_non_domain_directory(self):
        self.assertEqual(self.href("../../executive/brief.md"), BLOB + "executive/brief.md")
        self.assertEqual(self.href("../../.working/n.md"), BLOB + ".working/n.md")
        self.assertEqual(self.href("../../.web/x.md"), BLOB + ".web/x.md")

    def test_non_md_file(self):
        self.assertEqual(self.href("data.csv"), BLOB + "governance/sub/data.csv")

    def test_escape(self):
        with self.assertRaises(MarkdownError) as cm:
            self.href("../../../x.md")
        self.assertIn("climbs out", cm.exception.construct)

    def test_fragment(self):
        self.assertEqual(self.href("peer.md#scope"), "{{BASE}}/documents/governance/sub/peer/#scope")
        self.assertEqual(self.href("#local"), "#local")
        self.assertEqual(self.href("../../README.md#top"), BLOB + "README.md#top")

    def test_default_is_github(self):
        self.assertIn(f'href="{BLOB}governance/peer.md#a"',
                      md("[x](peer.md#a)\n"))


class Escaping(unittest.TestCase):
    def test_script(self):
        out = md("<script>alert(1)</script>\n")
        self.assertNotIn("<script", out)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", out)
        self.assertEqual([t for t, _ in tags_of(out)], ["p"])

    def test_img_onerror(self):
        out = md('<img src=x onerror="alert(1)">\n')
        self.assertNotIn("<img", out)
        self.assertEqual([t for t, _ in tags_of(out)], ["p"])
        for _, attrs in tags_of(out):
            self.assertFalse(any(k.startswith("on") for k in attrs))

    def test_entity_forms(self):
        out = md("&dagger; &#8224; &CK; &amp;lt; &lt;b&gt; a&b\n")
        self.assertEqual(out, "<p>\u2020 \u2020 &amp;CK; &amp;lt; "
                              "&lt;b&gt; a&amp;b</p>\n")
        for ref in ("&ndash;", "&mdash;", "&#8212;", "&#x2013;"):
            with self.assertRaises(MarkdownError) as cm:
                md(ref + "\n")
            self.assertEqual(cm.exception.construct, "dash")

    def test_brace_placeholder(self):
        out = md("{{BASE}}\n")
        self.assertNotIn("{{", out)
        self.assertIn("&#123;&#123;BASE&#125;&#125;", out)
        # Only the address that the resolver gave keeps the placeholder.
        out = md("[{{BASE}}](https://aiqt.ai/{{BASE}}) [x](p.md)\n",
                 resolve_link=pages)
        self.assertEqual(out.count("{{"), 1)
        self.assertIn('href="{{BASE}}/documents/governance/p/"', out)

    def test_link_text_escaped(self):
        out = md("[<b>bold</b>](https://aiqt.ai)\n")
        self.assertIn("&lt;b&gt;bold&lt;/<wbr>b&gt;", out)


class SampleDocuments(unittest.TestCase):
    def render_sample(self, rel):
        with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
            text = fh.read()
        return render_markdown(text, source_rel=rel, heading_offset=1)

    def check(self, rel):
        out = self.render_sample(rel)
        self.assertTrue(out)
        tags = tags_of(out)
        names = {t for t, _ in tags}
        self.assertTrue(names <= EMITTED_TAGS, sorted(names - EMITTED_TAGS))
        self.assertNotIn("h1", names)
        for tag, attrs in tags:
            if tag == "th":
                self.assertIn("scope", attrs)
            for key in attrs:
                self.assertFalse(key == "style" or key.startswith("on"), (tag, key))
        decoded = html.unescape(out)
        for what, pattern in REFUSALS:
            self.assertIsNone(pattern.search(decoded), f"{rel}: {what}")
        for tag, attrs in tags:
            if tag != "a":
                continue
            href = attrs.get("href", "")
            if attrs.get("target") == "_blank" or href.startswith("#"):
                continue
            self.assertTrue(
                href.startswith("{{BASE}}/documents/") or href.startswith(BLOB), href
            )
        self.assertEqual(out, self.render_sample(rel))

    def test_policy_exception_document(self):
        self.check(SAMPLES[0])

    def test_template_quickstart_document(self):
        self.check(SAMPLES[1])


class FenceInfoString(unittest.TestCase):
    def test_multi_word_info_uses_first_word(self):
        out = md("```json citation-publishers\n{}\n```\n")
        self.assertEqual(
            out, '<pre><code class="language-json">&#123;&#125;\n</code></pre>\n'
        )

    def test_multi_word_info_extra_words_not_rendered(self):
        out = md('```python title="x <b>"\npass\n```\n')
        self.assertIn('<code class="language-python">', out)
        self.assertNotIn("title", out)
        self.assertNotIn("<b>", out)

    def test_bad_first_word_still_refused(self):
        with self.assertRaises(MarkdownError) as cm:
            md('```"x" y\npass\n```\n')
        self.assertIn("info string", cm.exception.construct)

    def test_corpus_document_with_multi_word_info_renders(self):
        rel = "governance/specification-citation-verification.md"
        with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
            out = render_markdown(fh.read(), source_rel=rel, heading_offset=1)
        self.assertIn('<code class="language-json">', out)


class RawHtmlAllowlist(unittest.TestCase):
    def test_allowlist_is_closed(self):
        self.assertEqual(md_render.RAW_HTML_ALLOWLIST, frozenset({"br"}))
        self.assertTrue(md_render.RAW_HTML_ALLOWLIST <= EMITTED_TAGS)

    def test_br_forms_render(self):
        for form in ("<br>", "<br/>", "<br />"):
            out = md(f"a{form}b\n")
            self.assertEqual(out, "<p>a<br>b</p>\n", form)

    def test_br_in_table_cell(self):
        out = md("| A |\n|---|\n| x<br>y |\n")
        self.assertIn("<td>x<br>y</td>", out)

    def test_br_in_code_stays_escaped(self):
        self.assertIn("<code>&lt;br&gt;</code>", md("`<br>`\n"))
        self.assertIn("&lt;br&gt;", md("```\n<br>\n```\n"))

    def test_not_allowlisted_or_attribute_forms_stay_escaped(self):
        for src, escaped in (
            ("<br class=x>", "&lt;br class=x&gt;"),
            ('<br onclick="x">', "&lt;br onclick=&quot;x&quot;&gt;"),
            ("<BR>", "&lt;BR&gt;"),
            ("</br>", "&lt;/br&gt;"),
            ("<sup>2</sup>", "&lt;sup&gt;2&lt;/sup&gt;"),
            ("<details>", "&lt;details&gt;"),
            ('<a id="x">', "&lt;a id=&quot;x&quot;&gt;"),
            ("<name>", "&lt;name&gt;"),
            ("<style>", "&lt;style&gt;"),
        ):
            out = md(src + "\n")
            self.assertIn(escaped, out, src)
            self.assertEqual([t for t, _ in tags_of(out)], ["p"], src)

    def test_census_document_br_renders(self):
        rel = "privacy/annex-privacy-jurisdiction-index.md"
        with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
            out = render_markdown(fh.read(), source_rel=rel, heading_offset=1)
        self.assertIn("<br>", out)
        self.assertNotIn("&lt;br&gt;", out)
        for tag, attrs in tags_of(out):
            if tag == "br":
                self.assertEqual(attrs, {})


class HtmlComments(unittest.TestCase):
    """An HTML comment outside code is dropped (not escaped, not rendered);
    inside a code span or a code block its text is unchanged code."""

    def assertNoComment(self, out):
        self.assertNotIn("&lt;!--", out)
        self.assertNotIn("<!--", out)
        self.assertNotIn("--&gt;", out)

    def test_single_line_comment_only(self):
        self.assertEqual(md("<!-- note -->\n"), "")
        self.assertEqual(md("   <!-- note -->\n"), "")
        self.assertEqual(md("<!-->\n"), "")
        self.assertEqual(md("<!--->\n"), "")
        self.assertEqual(md("<!-- a --> <!-- b -->\n"), "")

    def test_multi_line_comment(self):
        src = "Before.\n\n<!-- one\ntwo\n\nthree -->\n\nAfter.\n"
        self.assertEqual(md(src), "<p>Before.</p>\n<p>After.</p>\n")
        src = "<!--\n# Not a heading\n- not a list\n```\n-->\nText.\n"
        self.assertEqual(md(src), "<p>Text.</p>\n")

    def test_inline_in_paragraph(self):
        self.assertEqual(md("a <!-- x --> b\n"), "<p>a b</p>\n")
        self.assertEqual(md("a<!-- x -->b\n"), "<p>ab</p>\n")
        out = md("one <!-- spans\ntwo lines --> three\n")
        self.assertEqual(out, "<p>one three</p>\n")
        out = md("*em <!-- x --> text*\n")
        self.assertEqual(out, "<p><em>em text</em></p>\n")
        out = md("| A |\n|---|\n| x <!-- c --> y |\n")
        self.assertIn("<td>x y</td>", out)
        self.assertNoComment(out)

    def test_space_on_each_side_leaves_one_space(self):
        # A comment dropped between a space and a space leaves one space
        # wherever inline comments are dropped.
        self.assertEqual(md("a <!-- x --> b\n"), "<p>a b</p>\n")
        self.assertEqual(md("- a <!-- x --> b\n"), "<ul>\n<li>a b</li>\n</ul>\n")
        out = md("| A |\n|---|\n| x <!-- c --> y |\n")
        self.assertIn("<td>x y</td>", out)
        self.assertNotIn("x  y", out)
        self.assertEqual(md("*em <!-- x --> text*\n"),
                         "<p><em>em text</em></p>\n")
        self.assertEqual(md("one <!-- spans\ntwo lines --> three\n"),
                         "<p>one three</p>\n")
        self.assertEqual(md("a <!-- x --> <!-- y --> b\n"), "<p>a b</p>\n")
        self.assertEqual(md("> q <!-- c --> r\n"),
                         "<blockquote>\n<p>q r</p>\n</blockquote>\n")

    def test_other_whitespace_around_a_comment_unchanged(self):
        # Only a space on each side is folded: no space, a space on one
        # side alone, or a comment at the end of a line keep their output.
        self.assertEqual(md("a<!-- x -->b\n"), "<p>ab</p>\n")
        self.assertEqual(md("Body<!-- x --> text.\n"), "<p>Body text.</p>\n")
        self.assertEqual(md("Body <!-- x -->text.\n"), "<p>Body text.</p>\n")
        self.assertEqual(md("a <!-- x -->\nb\n"), "<p>a \nb</p>\n")
        self.assertEqual(md("a <!-- x -->\n"), "<p>a </p>\n")
        self.assertEqual(md("# Title <!-- c -->\n"),
                         '<h1 id="title">Title </h1>\n')

    def test_text_after_close_is_kept(self):
        self.assertEqual(md("<!-- x --> tail\n"), "<p>tail</p>\n")
        self.assertEqual(md("<!-- x\ny --> tail\n"), "<p>tail</p>\n")

    def test_between_blocks(self):
        src = "# Head\n<!-- c -->\nPara.\n\n<!-- c2 -->\n\n- item\n"
        out = md(src)
        self.assertEqual(
            out,
            '<h1 id="head">Head</h1>\n<p>Para.</p>\n<ul>\n<li>item</li>\n</ul>\n',
        )
        # A comment line ends the paragraph above it, leaving no empty one.
        self.assertEqual(md("para\n<!-- c -->\n"), "<p>para</p>\n")
        self.assertNotIn("<p></p>", md("para\n<!-- c -->\nnext\n"))

    def test_in_containers(self):
        self.assertEqual(
            md("- a\n\n  <!-- c -->\n- b\n"),
            "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n",
        )
        self.assertEqual(md("- <!-- c -->\n"), "")
        out = md("> q\n>\n> <!-- c -->\n")
        self.assertEqual(out, "<blockquote>\n<p>q</p>\n</blockquote>\n")

    def test_comments_only_container_omitted(self):
        self.assertEqual(md("- <!-- c -->\n- b\n"), "<ul>\n<li>b</li>\n</ul>\n")
        self.assertEqual(md("- <!-- c -->\n"), "")
        self.assertEqual(md("- <!-- a --> <!-- b -->\n"), "")
        self.assertEqual(md("> <!-- c -->\n"), "")
        self.assertEqual(md("> <!-- only -->\n"), "")
        self.assertEqual(md("para\n\n> <!-- c -->\n\nnext\n"),
                         "<p>para</p>\n<p>next</p>\n")
        # A multi-line comment as an item's only content.
        self.assertEqual(md("- <!-- one\n  two -->\n- b\n"),
                         "<ul>\n<li>b</li>\n</ul>\n")
        # Nested containers holding only comments go with their parent.
        self.assertEqual(md("> > <!-- c -->\n"), "")
        self.assertEqual(md("- - <!-- c -->\n"), "")
        self.assertEqual(md("- a\n\n  > <!-- c -->\n- b\n"),
                         "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n")
        out = md("- <!-- c -->\n- b\n")
        self.assertNotIn("<li></li>", out)
        self.assertNoComment(out)

    def test_container_with_text_and_comment_kept(self):
        self.assertEqual(md("> q\n> <!-- c -->\n"),
                         "<blockquote>\n<p>q</p>\n</blockquote>\n")
        self.assertEqual(md("> <!-- c -->\n> q\n"),
                         "<blockquote>\n<p>q</p>\n</blockquote>\n")
        self.assertEqual(md("- a <!-- c -->\n"), "<ul>\n<li>a </li>\n</ul>\n")

    def test_empty_container_without_comment_unchanged(self):
        # A bare ">" or an empty item with no comment is out of scope and
        # keeps its output.
        self.assertEqual(md(">\n"), "<blockquote>\n\n</blockquote>\n")
        self.assertEqual(md("-\n"), "<ul>\n<li></li>\n</ul>\n")
        self.assertEqual(md("- a\n-\n"), "<ul>\n<li>a</li>\n<li></li>\n</ul>\n")

    def test_omitted_item_never_makes_a_list_loose(self):
        # A blank line next to an omitted item counts only when it lies
        # between two kept items.
        self.assertEqual(md("- <!-- c -->\n\n- a\n- b\n"),
                         "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n")
        self.assertEqual(md("- a\n- b\n- <!-- c -->\n\n"),
                         "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n")
        self.assertEqual(md("- a\n- b\n\n- <!-- c -->\n"),
                         "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n")
        self.assertEqual(md("- a\n\n  > <!-- c -->\n- b\n"),
                         "<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n")
        # A blank line between two kept items still makes the list loose.
        self.assertEqual(
            md("- a\n\n- <!-- c -->\n- b\n"),
            "<ul>\n<li><p>a</p>\n</li>\n<li><p>b</p>\n</li>\n</ul>\n")

    def test_heading_with_comment(self):
        self.assertEqual(md("# Title <!-- c -->\n"), '<h1 id="title">Title </h1>\n')
        with self.assertRaises(MarkdownError) as cm:
            md("# <!-- c -->\n")
        self.assertEqual(cm.exception.construct, "empty heading")

    def test_unterminated_comment_refused(self):
        # The module's treatment of an unclosed block construct (an
        # unterminated fenced code block): MarkdownError naming the
        # construct and the opening line, so nothing after it is dropped.
        for src, line in (
            ("<!-- never closed\n", 1),
            ("Text.\n\n<!-- open\nmore\n", 3),
            ("a <!-- open\n", 1),
            ("x\ny <!-- open\n", 2),
            ("Para <!-- open\n\n--> later\n", 1),
            ("| A |\n|---|\n| x <!-- c |\n", 3),
        ):
            with self.assertRaises(MarkdownError, msg=src) as cm:
                md(src)
            self.assertEqual(cm.exception.construct, "unterminated HTML comment", src)
            self.assertEqual(cm.exception.line, line, src)

    def test_code_span_unchanged(self):
        out = md("Write `<!-- c -->` here.\n")
        self.assertEqual(out, "<p>Write <code>&lt;!-- c --&gt;</code> here.</p>\n")
        out = md("Open with `<!--` and close with `-->`.\n")
        self.assertIn("<code>&lt;!--</code>", out)
        self.assertIn("<code>--&gt;</code>", out)

    def test_fenced_code_unchanged(self):
        out = md("```\n<!-- c -->\n<!-- open\n```\n")
        self.assertEqual(
            out, "<pre><code>&lt;!-- c --&gt;\n&lt;!-- open\n</code></pre>\n")
        out = md("~~~html\n<!--\nmulti\n-->\n~~~\n")
        self.assertIn("&lt;!--\nmulti\n--&gt;\n", out)
        out = md("- item\n\n  ```\n  <!-- c -->\n  ```\n")
        self.assertIn("<pre><code>&lt;!-- c --&gt;\n</code></pre>", out)

    def test_indented_code_unchanged(self):
        # Indented code is outside the supported set: a comment there is
        # not dropped; the line raises the same refusal as any indented
        # code line.
        with self.assertRaises(MarkdownError) as cm:
            md("Para.\n\n    <!-- c -->\n")
        self.assertEqual(cm.exception.construct, "indented code block")


class PercentEncodedDots(unittest.TestCase):
    def href(self, dest, source_rel="governance/sub/doc.md"):
        out = md(f"[x]({dest})\n", source_rel=source_rel, resolve_link=pages)
        return re.search(r'href="([^"]*)"', out).group(1)

    def test_encoded_dot_segments_decoded(self):
        self.assertEqual(self.href("%2e%2e/%2E%2E/risk/r.md"),
                         "{{BASE}}/documents/risk/r/")
        self.assertEqual(self.href("%2e/peer.md"),
                         "{{BASE}}/documents/governance/sub/peer/")
        self.assertEqual(self.href(".%2e/.%2E/README.md"), BLOB + "README.md")

    def test_encoded_escape_refused(self):
        for dest in ("%2e%2e/%2e%2e/%2e%2e/x.md", "%2E%2E/%2E%2E/../etc/passwd",
                     ".%2e/.%2E/%2e./x.md"):
            with self.assertRaises(MarkdownError) as cm:
                self.href(dest)
            self.assertIn("climbs out", cm.exception.construct, dest)


class ModuleSource(unittest.TestCase):
    def test_no_literal_dash_or_bom_in_module(self):
        with open(md_render.__file__, encoding="utf-8") as fh:
            src = fh.read()
        for ch in (EN, EM, chr(0xFEFF)):
            self.assertFalse(ch in src, f"literal U+{ord(ch):04X} in module source")


if __name__ == "__main__":
    unittest.main()
