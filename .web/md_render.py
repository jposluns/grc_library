"""Safe, standard-library-only Markdown to HTML renderer for corpus documents.

``render_document(text, *, source_rel, ...)`` returns a ``Rendered``: the HTML
fragment, its headings and the links it makes to a part of a document;
``render_markdown`` returns the fragment alone. The
supported construct set is deliberately closed: ATX headings, paragraphs,
hard breaks, emphasis, strong, inline code, unordered and ordered lists
(nested, loose or tight), blockquotes, horizontal rules, fenced code, pipe
tables, inline links, bare ``http://`` and ``https://`` addresses (linked, as
GitHub links them) and HTML character references (``&dagger;``, decoded, as
GitHub decodes them). Every other construct (images, reference-style
links, footnotes, setext headings, indented or tab-indented code,
angle-bracket autolinks,
strikethrough, link titles and so on) raises ``MarkdownError`` naming the
construct and the source line, so nothing is dropped silently.

Where a relative link leads is the caller's decision: ``resolve_link`` gets
the repository path and the fragment and returns a ``LinkTarget``. A target
with an ``origin`` address gets a second, separate link after it,
``(origin document)`` (``origin_link``).

Raw HTML in the source is passed through only for the closed
``RAW_HTML_ALLOWLIST`` (attribute-free tags the corpus census found outside
code: the void ``<br>`` alone); every other character of source text is
HTML-escaped, including any other tag, any tag with an attribute, link
text, code and attributes, and a literal brace is escaped to
``&#123;`` or ``&#125;`` so no ``{{NAME}}`` placeholder pattern can be
authored from the source. An HTML comment (``<!-- ... -->``, on one line or
several) outside code spans and code blocks is an author's note, not
content: it is dropped from the output (neither escaped nor rendered), and a
line holding only comments leaves no empty paragraph. A comment dropped
between a space and a space leaves one space, not two, and a list item or a
blockquote whose only content is comments is omitted (a list left with no
item is omitted with it). Inside a code span or
a fenced code block its text is code and is escaped like any other code.
A comment that is never closed raises ``MarkdownError`` (construct
``unterminated HTML comment``), as an unterminated fenced code block does,
so no text after it is dropped silently. The renderer emits no
style attribute, no on* attribute, no script or style element and no en dash
or em dash. Output is deterministic for a given input.
"""

import html
import posixpath
import re
import unicodedata
from html.entities import html5 as _HTML5_REFERENCES
from typing import NamedTuple

__all__ = [
    "MarkdownError", "render_document", "render_markdown", "Rendered",
    "Heading", "LinkTarget", "origin_link", "RESERVED_IDS", "EMITTED_TAGS",
    "RAW_HTML_ALLOWLIST",
]


class LinkTarget(NamedTuple):
    """Where one relative link leads. ``external`` opens it in a new tab.
    An internal ``href`` may start with the build's ``{{BASE}}`` placeholder.
    ``origin`` is the address of the same document on GitHub, for the second
    link, and ``name`` the document's title; both are empty for one link."""
    href: str
    external: bool
    origin: str = ""
    name: str = ""


class Heading(NamedTuple):
    level: int
    id: str
    text: str  # plain text, not escaped
    line: int


class Rendered(NamedTuple):
    html: str
    headings: tuple
    fragments: tuple  # (repository path, fragment, source line) per link


# Written as code points so this source holds no literal dash character.
_EN_DASH = chr(0x2013)
_EM_DASH = chr(0x2014)

# Ids the site shell already uses. A heading id is the one GitHub gives the
# heading, so a link to it holds in both places; a heading that would need
# one of these ids is refused, never renamed.
RESERVED_IDS = frozenset({"main-content", "copy-status"})

# Every element name this renderer can emit.
EMITTED_TAGS = frozenset({
    "a", "blockquote", "br", "code", "div", "em", "h1", "h2", "h3", "h4",
    "h5", "h6", "hr", "li", "ol", "p", "pre", "span", "strong", "table",
    "tbody", "td", "th", "thead", "tr", "ul", "wbr",
})

# The raw HTML tags rendered as real HTML: a closed allowlist taken from a
# census of every raw tag outside code across the taxonomy documents. The
# census found one real tag, the void ``<br>`` (19 uses, written exactly
# ``<br>``); every other raw tag there is placeholder text such as
# ``<name>`` or ``<A / B / both>`` and stays escaped, as does any tag
# carrying an attribute and any closing form (an HTML comment is dropped,
# not escaped: see ``_COMMENT_OPEN``). Each entry
# is a void element written with no attribute (``<br>``, ``<br/>`` or
# ``<br />``, lower case), so nothing pairs or nests, and the emitted tag
# is always the bare ``<name>``.
RAW_HTML_ALLOWLIST = frozenset({"br"})
_RAW_HTML_TAG = re.compile(r"<([a-z][a-z0-9]*)(?: ?/)?>")

# An HTML comment opens with ``<!--`` and closes at the first ``-->`` after
# the ``<!`` (so ``<!-->`` and ``<!--->`` are complete, empty comments, as
# in CommonMark). Outside code it is dropped from the output.
_COMMENT_OPEN = "<!--"
_COMMENT_CLOSE = "-->"

_NEW_TAB = '<span class="vh"> (opens in a new tab)</span>'
_ORIGIN_RE = re.compile(r' <a class="origin" .*?</a>', re.S)
_DEFAULT_BLOB = "https://github.com/jposluns/grc_library/blob/main/"


class MarkdownError(ValueError):
    """An unsupported or malformed construct. ``line`` is one-based (0 when
    the problem is not tied to a source line); ``construct`` names it."""

    def __init__(self, construct, line, source_rel="", detail=""):
        self.construct = construct
        self.line = line
        self.source_rel = source_rel
        self.detail = detail
        msg = f"{source_rel}:{line}: unsupported Markdown construct: {construct}"
        if detail:
            msg += f" ({detail})"
        super().__init__(msg)


def _esc(text):
    return (
        html.escape(text, quote=True)
        .replace("{", "&#123;")
        .replace("}", "&#125;")
    )


_BASE = "{{BASE}}"


def _esc_href(target):
    """The escaped address. Only a target that the caller resolved keeps its
    leading placeholder; braces from a source are escaped like any others."""
    if not target.external and target.href.startswith(_BASE):
        return _BASE + _esc(target.href[len(_BASE):])
    return _esc(target.href)


def _esc_link_text(text):
    """Escaped link text with a break point after each slash (after the pair
    in "//"), so a path or an address can wrap in a narrow column."""
    return re.sub("/(?!/)", "/<wbr>", _esc(text))


def origin_link(url, name):
    """The second link after a link to a document's page: the same document
    on GitHub. The hidden text says which document, so the link's name makes
    sense alone in a screen reader's list of links."""
    return (
        f' <a class="origin" href="{_esc(url)}" target="_blank" '
        'rel="noopener noreferrer">(origin document)<span class="vh">: '
        f"{_esc(name)}, on GitHub (opens in a new tab)</span></a>"
    )


_ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ ]+(.*?))?[ ]*$")
_ATX_CLOSE = re.compile(r"(?:^|[ ]+)#+$")
_HR = re.compile(r"^ {0,3}(?:(?:\*[ ]*){3,}|(?:-[ ]*){3,}|(?:_[ ]*){3,})$")
_SETEXT = re.compile(r"^ {0,3}(?:=+|-+)[ ]*$")
_FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})[ ]*(.*?)[ ]*$")
_LANG = re.compile(r"^[A-Za-z0-9_+.#-]+$")
_QUOTE = re.compile(r"^ {0,3}>(.*)$")
_ITEM = re.compile(r"^( {0,3})([-+*]|[0-9]{1,9}[.)])( +|$)(.*)$")
_DELIM_ROW = re.compile(
    r"^ {0,3}\|?[ ]*:?-+:?[ ]*(?:\|[ ]*:?-+:?[ ]*)*\|?[ ]*$"
)
_LINK_DEF = re.compile(r"^ {0,3}\[[^\]]+\]:")
_FOOTNOTE_DEF = re.compile(r"^ {0,3}\[\^[^\]]+\]:")
_AUTOLINK = re.compile(
    r"<(?:[A-Za-z][A-Za-z0-9+.-]{1,31}:[^<>\s]*|[^<>\s@]+@[^<>\s@]+\.[^<>\s@]+)>"
)
_FOOTNOTE_REF = re.compile(r"\[\^[^\]\s]+\]")
_SCHEME = re.compile(r"^([A-Za-z][A-Za-z0-9+.-]*):")
_EXTERNAL = re.compile(r"^(?:https?://[^\s<>\"'`\\]+|mailto:[^\s<>\"'`\\]+)$", re.I)
_REL_PATH = re.compile(r"^[A-Za-z0-9._~/%+@,=-]*$")
_FRAGMENT = re.compile(r"^[A-Za-z0-9._~%+-]*$")
_PCT_DOT = re.compile(r"%2[eE]")
_TAG = re.compile(r"<[^>]*>")
# A bare address (GitHub's extended autolink): to the next space, "<" or the
# end; _bare_url_end then takes trailing punctuation off it.
_BARE_URL = re.compile(r"https?://[A-Za-z0-9][^\s<\x00]*")
_REFERENCE = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]*);")
_VH_SPAN = re.compile(r'<span class="vh">.*?</span>')


def _is_ws(ch):
    return ch.isspace() or ch == "\x00"


def _is_punct(ch):
    return unicodedata.category(ch)[0] in ("P", "S")


# A run of characters that no inline rule below looks at.
_PLAIN_RUN = re.compile(
    r"(?:[^\\`!<&h\[~*_\x00-\x08\x0b-\x1f\x7f]|h(?!ttps?://))+")


def _bare_url_end(url):
    """``url`` without what belongs to the sentence around it, by GitHub's
    rule: trailing punctuation, and a closing parenthesis that no opening
    one inside the address matches."""
    while url:
        if url[-1] in "?!.,:;*_~'\"":
            url = url[:-1]
        elif url[-1] == ")" and url.count(")") > url.count("("):
            url = url[:-1]
        else:
            break
    return url


def _lead(line):
    """Count leading spaces of a line."""
    return len(line) - len(line.lstrip(" "))


class _Renderer:
    def __init__(self, source_rel, heading_offset, resolve_link):
        self.source_rel = source_rel
        self.heading_offset = heading_offset
        self.resolve_link = resolve_link
        self.used_ids = set()
        self.headings = []
        self.fragments = []
        # Comments dropped so far (block and inline); a container whose
        # parse drops one and yields no node held only comments.
        self.comments_dropped = 0

    def err(self, construct, line, detail=""):
        return MarkdownError(construct, line, self.source_rel, detail)

    # ----- block level -------------------------------------------------

    def check_tab(self, num, line):
        stripped = line.lstrip(" \t")
        if "\t" in line[: len(line) - len(stripped)]:
            raise self.err("tab-indented line (tab-indented code or tab indentation)", num)

    def starts_block(self, line):
        """True when ``line`` would interrupt a paragraph."""
        if not line.strip():
            return True
        if _lead(line) >= 4:
            return False
        if line.lstrip(" ").startswith(_COMMENT_OPEN):
            # A comment at the start of a line ends the paragraph (as an
            # HTML block does in CommonMark); parse_blocks then drops it.
            return True
        if _ATX.match(line) or _HR.match(line) or _FENCE.match(line):
            if _FENCE.match(line):
                m = _FENCE.match(line)
                if m.group(2)[0] == "`" and "`" in m.group(3):
                    return False
            return True
        if _QUOTE.match(line):
            return True
        m = _ITEM.match(line)
        if m and m.group(4).strip():
            marker = m.group(2)
            if marker[-1] in ".)":
                return int(marker[:-1]) == 1
            return True
        return False

    def parse_blocks(self, lines):
        """Parse ``lines`` (a list of (lineno, text)) into nodes. Returns
        ``(nodes, blank_between)``: nodes are (kind, html) pairs and
        blank_between says a blank line separated two blocks here."""
        nodes = []
        blank_between = False
        pending_blank = False
        i = 0
        n = len(lines)
        while i < n:
            num, line = lines[i]
            if not line.strip():
                pending_blank = True
                i += 1
                continue
            if _lead(line) < 4 and line.lstrip(" ").startswith(_COMMENT_OPEN):
                # Checked before the blank-line bookkeeping, so a dropped
                # comment never makes a list loose by itself.
                lines, i = self.drop_comment_lines(lines, i)
                n = len(lines)
                continue
            prior = (blank_between, pending_blank)
            if pending_blank and nodes:
                blank_between = True
            pending_blank = False
            self.check_tab(num, line)
            if _lead(line) >= 4:
                raise self.err("indented code block", num)
            fence = _FENCE.match(line)
            if fence and not (fence.group(2)[0] == "`" and "`" in fence.group(3)):
                node, i = self.parse_fence(lines, i, fence)
                nodes.append(node)
                continue
            atx = _ATX.match(line)
            if atx:
                nodes.append(self.parse_heading(num, atx))
                i += 1
                continue
            if _HR.match(line):
                nodes.append(("hr", "<hr>"))
                i += 1
                continue
            if _QUOTE.match(line) or _ITEM.match(line):
                if _QUOTE.match(line):
                    node, i = self.parse_quote(lines, i)
                else:
                    node, i = self.parse_list(lines, i)
                if node is None:
                    # A container holding only comments is omitted and,
                    # like a dropped comment line, leaves the blank-line
                    # bookkeeping as it was.
                    blank_between, pending_blank = prior
                else:
                    nodes.append(node)
                continue
            if _FOOTNOTE_DEF.match(line):
                raise self.err("footnote definition", num)
            if _LINK_DEF.match(line):
                raise self.err("link reference definition", num)
            if (
                "|" in line
                and i + 1 < n
                and "|" in lines[i + 1][1]
                and _DELIM_ROW.match(lines[i + 1][1])
            ):
                node, i = self.parse_table(lines, i)
                nodes.append(node)
                continue
            node, i = self.parse_paragraph(lines, i)
            nodes.append(node)
        return nodes, blank_between

    def drop_comment_lines(self, lines, i):
        """Drop the HTML comment that opens line ``i`` (after up to 3
        spaces) and may run over later lines. Returns ``(lines, i)``: when
        text follows the closing ``-->`` on its line, that text (leading
        spaces removed) replaces the comment's lines and is parsed as the
        next block; otherwise ``i`` points past the comment's last line, so
        a line holding only a comment leaves no node at all."""
        num, line = lines[i]
        pos = line.index(_COMMENT_OPEN) + 2
        j = i
        while j < len(lines):
            end = lines[j][1].find(_COMMENT_CLOSE, pos)
            if end >= 0:
                break
            j += 1
            pos = 0
        else:
            raise self.err("unterminated HTML comment", num)
        self.comments_dropped += 1
        rest = lines[j][1][end + len(_COMMENT_CLOSE):].lstrip(" ")
        if rest.strip():
            return lines[:i] + [(lines[j][0], rest)] + lines[j + 1:], i
        return lines, j + 1

    def parse_heading(self, num, m):
        level = len(m.group(1))
        content = m.group(2) or ""
        content = _ATX_CLOSE.sub("", content).strip()
        if not content:
            raise self.err("empty heading", num)
        inner = self.inline(content, num)
        if not inner.strip():
            # A heading that held only a comment.
            raise self.err("empty heading", num)
        level = min(6, level + self.heading_offset)
        plain = html.unescape(
            _TAG.sub("", _VH_SPAN.sub("", _ORIGIN_RE.sub("", inner)))).strip()
        hid = self.heading_id(plain, num)
        self.headings.append(Heading(level, hid, plain, num))
        return ("h", f'<h{level} id="{_esc(hid)}">{inner}</h{level}>')

    def heading_id(self, plain, num):
        """The id GitHub gives the heading: lower case, only letters, digits,
        hyphens and underscores kept, each space a hyphen (two spaces left
        by a dropped "&" give two), a repeated id numbered from 1."""
        slug = "".join(
            ch for ch in plain.lower() if ch.isalnum() or ch in "-_ "
        ).replace(" ", "-") or "section"
        if slug in RESERVED_IDS:
            raise self.err("heading id the page itself uses", num, slug)
        candidate = slug
        k = 0
        while candidate in self.used_ids:
            k += 1
            candidate = f"{slug}-{k}"
        self.used_ids.add(candidate)
        return candidate

    def parse_fence(self, lines, i, m):
        num = lines[i][0]
        indent = len(m.group(1))
        marker = m.group(2)
        # A multi-word info string keeps its first word as the language; the
        # rest (attributes or a label) is not rendered.
        info = m.group(3).split()[0] if m.group(3).strip() else ""
        if info and not _LANG.match(info):
            raise self.err("fenced code info string beyond a language name", num, info[:40])
        close = re.compile(
            r"^ {0,3}" + re.escape(marker[0]) + "{" + str(len(marker)) + r",}[ ]*$"
        )
        body = []
        j = i + 1
        while j < len(lines):
            text = lines[j][1]
            if close.match(text):
                break
            strip = min(indent, _lead(text))
            body.append(text[strip:])
            j += 1
        else:
            raise self.err("unterminated fenced code block", num)
        cls = f' class="language-{_esc(info)}"' if info else ""
        code = "".join(_esc(b) + "\n" for b in body)
        return ("pre", f"<pre><code{cls}>{code}</code></pre>"), j + 1

    def parse_quote(self, lines, i):
        inner = []
        n = len(lines)
        in_fence = False
        while i < n:
            num, text = lines[i]
            m = _QUOTE.match(text)
            if not m:
                if (
                    text.strip()
                    and inner
                    and inner[-1][1].strip()
                    and not in_fence
                    and _lead(text) < 4
                    and not self.starts_block(text)
                    and not _ITEM.match(text)
                ):
                    # CommonMark lazy continuation of the quoted paragraph.
                    inner.append((num, text.lstrip(" ")))
                    i += 1
                    continue
                break
            self.check_tab(num, text)
            rest = m.group(1)
            if rest.startswith(" "):
                rest = rest[1:]
            in_fence = self._fence_toggle(in_fence, rest)
            inner.append((num, rest))
            i += 1
        dropped = self.comments_dropped
        nodes, _ = self.parse_blocks(inner)
        if not nodes and self.comments_dropped > dropped:
            # Only comments: the blockquote is omitted (a bare ">" with no
            # comment still renders an empty blockquote).
            return None, i
        body = "\n".join(self.render_node(k, h) for k, h in nodes)
        return ("bq", f"<blockquote>\n{body}\n</blockquote>"), i

    @staticmethod
    def _fence_toggle(in_fence, text):
        """Approximate fence tracking for container line collection."""
        m = _FENCE.match(text)
        if m and not (m.group(2)[0] == "`" and "`" in m.group(3)):
            if not in_fence:
                return True
            return bool(m.group(3))
        return in_fence

    @staticmethod
    def _list_kind(marker):
        if marker[-1] in ".)":
            return ("ol", marker[-1])
        return ("ul", marker)

    def parse_list(self, lines, i):
        n = len(lines)
        first = _ITEM.match(lines[i][1])
        kind = self._list_kind(first.group(2))
        start = int(first.group(2)[:-1]) if kind[0] == "ol" else 1
        items = []  # (nodes, kept): kept is False for a comments-only item
        gaps = []  # a blank line between this item and the next one
        loose = False
        while i < n:
            num, line = lines[i]
            m = _ITEM.match(line)
            if not m or _HR.match(line) or self._list_kind(m.group(2)) != kind:
                break
            self.check_tab(num, line)
            indent = len(m.group(1))
            marker = m.group(2)
            spaces = m.group(3)
            rest = m.group(4)
            if not rest.strip():
                content_indent = indent + len(marker) + 1
                first_text = ""
            elif len(spaces) > 4:
                content_indent = indent + len(marker) + 1
                first_text = spaces[1:] + rest
            else:
                content_indent = indent + len(marker) + len(spaces)
                first_text = rest
            body = [(num, first_text)]
            prev_blank = not first_text.strip()
            in_fence = self._fence_toggle(False, first_text)
            j = i + 1
            while j < n:
                bnum, btext = lines[j]
                if not btext.strip():
                    body.append((bnum, ""))
                    prev_blank = True
                    j += 1
                    continue
                self.check_tab(bnum, btext)
                if _lead(btext) >= content_indent:
                    rel = btext[content_indent:]
                    in_fence = self._fence_toggle(in_fence, rel)
                    body.append((bnum, rel))
                    prev_blank = False
                    j += 1
                    continue
                if in_fence or prev_blank or _ITEM.match(btext) or self.starts_block(btext):
                    break
                # CommonMark lazy continuation: the line continues the
                # paragraph left open in this item (as GitHub renders it).
                body.append((bnum, btext.lstrip(" ")))
                j += 1
            # Trailing blank lines belong between items, not to this item.
            k = len(body)
            while k > 1 and not body[k - 1][1].strip():
                k -= 1
            trailing = len(body) - k
            body = body[:k]
            dropped = self.comments_dropped
            nodes, blank_between = self.parse_blocks(body)
            if blank_between:
                loose = True
            items.append((nodes, bool(nodes) or self.comments_dropped == dropped))
            gap = False
            i = j
            if i < n and trailing:
                nm = _ITEM.match(lines[i][1])
                if nm and not _HR.match(lines[i][1]) and self._list_kind(nm.group(2)) == kind:
                    gap = True
            gaps.append(gap)
        # Step back over trailing blank lines so the caller sees them.
        while i > 0 and i <= n and not lines[i - 1][1].strip():
            i -= 1
        # A comments-only item is omitted, so a blank line between items
        # makes the list loose only when it lies between two kept items
        # (a dropped comment never makes a list loose by itself).
        kept = [k3 for k3, (_, keep) in enumerate(items) if keep]
        if not kept:
            return None, i
        if any(gaps[kept[0]:kept[-1]]):
            loose = True
        out = []
        for nodes, keep in items:
            if not keep:
                continue
            parts = []
            for k2, h in nodes:
                if k2 == "p" and not loose:
                    parts.append(h)
                else:
                    parts.append(self.render_node(k2, h))
            if not parts:
                out.append("<li></li>")
            elif len(parts) == 1 and not loose and nodes[0][0] == "p":
                out.append(f"<li>{parts[0]}</li>")
            else:
                out.append("<li>" + "\n".join(parts) + "\n</li>")
        tag = kind[0]
        attr = f' start="{start}"' if tag == "ol" and start != 1 else ""
        return ("list", f"<{tag}{attr}>\n" + "\n".join(out) + f"\n</{tag}>"), i

    def split_row(self, num, text):
        s = text.strip()
        if s.startswith("|"):
            s = s[1:]
        if s.endswith("|") and not s.endswith("\\|"):
            s = s[:-1]
        cells = []
        cur = []
        k = 0
        while k < len(s):
            ch = s[k]
            if ch == "\\" and k + 1 < len(s):
                if s[k + 1] == "|":
                    cur.append("|")
                else:
                    cur.append(s[k : k + 2])
                k += 2
                continue
            if ch == "|":
                cells.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
            k += 1
        cells.append("".join(cur).strip())
        return cells

    def parse_table(self, lines, i):
        num, head = lines[i]
        dnum, delim = lines[i + 1]
        headers = self.split_row(num, head)
        aligns = []
        for cell in self.split_row(dnum, delim):
            c = cell.strip()
            if c.startswith(":") and c.endswith(":"):
                aligns.append("center")
            elif c.endswith(":"):
                aligns.append("right")
            elif c.startswith(":"):
                aligns.append("left")
            else:
                aligns.append(None)
        if len(aligns) != len(headers):
            raise self.err(
                "table column count mismatch", dnum,
                f"header has {len(headers)} cells, delimiter row has {len(aligns)}",
            )
        rows = []
        j = i + 2
        n = len(lines)
        while j < n and lines[j][1].strip():
            rnum, rtext = lines[j]
            if "|" not in rtext:
                raise self.err("table row without a pipe (missing blank line after table)", rnum)
            self.check_tab(rnum, rtext)
            cells = self.split_row(rnum, rtext)
            if len(cells) != len(headers):
                raise self.err(
                    "table column count mismatch", rnum,
                    f"header has {len(headers)} cells, row has {len(cells)}",
                )
            rows.append((rnum, cells))
            j += 1

        def cls(a):
            return f' class="align-{a}"' if a else ""

        out = ['<div class="tablewrap">', "<table>", "<thead>", "<tr>"]
        for cell, a in zip(headers, aligns):
            out.append(f'<th scope="col"{cls(a)}>{self.inline(cell, num)}</th>')
        out += ["</tr>", "</thead>"]
        if rows:
            out.append("<tbody>")
            for rnum, cells in rows:
                out.append("<tr>")
                for cell, a in zip(cells, aligns):
                    out.append(f"<td{cls(a)}>{self.inline(cell, rnum)}</td>")
                out.append("</tr>")
            out.append("</tbody>")
        out += ["</table>", "</div>"]
        return ("table", "\n".join(out)), j

    def parse_paragraph(self, lines, i):
        start_num = lines[i][0]
        para = [lines[i][1]]
        j = i + 1
        n = len(lines)
        while j < n:
            num, text = lines[j]
            if not text.strip():
                break
            if _SETEXT.match(text):
                raise self.err("setext heading", num)
            if "|" in text and j + 1 < n and _DELIM_ROW.match(lines[j + 1][1]) and "|" in lines[j + 1][1]:
                raise self.err("table not preceded by a blank line", num)
            if self.starts_block(text):
                break
            if _FOOTNOTE_DEF.match(text):
                raise self.err("footnote definition", num)
            self.check_tab(num, text)
            para.append(text)
            j += 1
        parts = []
        last = len(para) - 1
        for k, text in enumerate(para):
            text = text.lstrip(" ")
            if k == last:
                parts.append(text.rstrip(" "))
                continue
            stripped = text.rstrip(" ")
            backslashes = len(stripped) - len(stripped.rstrip("\\"))
            if len(text) - len(stripped) >= 2:
                parts.append(stripped + "\x00")
            elif backslashes % 2 == 1:
                parts.append(stripped[:-1] + "\x00")
            else:
                parts.append(stripped)
        return ("p", self.inline("\n".join(parts), start_num)), j

    def render_node(self, kind, body):
        if kind == "p":
            return f"<p>{body}</p>"
        return body

    # ----- inline level ------------------------------------------------

    def match_bracket(self, s, i):
        depth = 0
        k = i
        n = len(s)
        while k < n:
            ch = s[k]
            if ch == "\\":
                k += 2
                continue
            if ch == "`":
                e = k
                while e < n and s[e] == "`":
                    e += 1
                run = e - k
                m = e
                found = -1
                while m < n:
                    if s[m] == "`":
                        q = m
                        while q < n and s[q] == "`":
                            q += 1
                        if q - m == run:
                            found = q
                            break
                        m = q
                    else:
                        m += 1
                k = found if found >= 0 else e
                continue
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    return k
            k += 1
        return None

    def link_href(self, dest, line):
        if dest.startswith("#"):
            frag = dest[1:]
            if not frag or not _FRAGMENT.match(frag):
                raise self.err("link fragment with unsupported characters", line, dest[:60])
            self.fragments.append((self.source_rel, frag, line))
            return LinkTarget(dest, False)
        if dest.startswith("//"):
            raise self.err("protocol-relative link", line, dest[:60])
        scheme = _SCHEME.match(dest)
        if scheme:
            name = scheme.group(1).lower()
            if name not in ("http", "https", "mailto"):
                raise self.err(f"link scheme {name!r}", line)
            if not _EXTERNAL.match(dest):
                raise self.err("external link with unsupported characters", line, dest[:60])
            return LinkTarget(dest, True)
        if dest.startswith("/"):
            raise self.err("root-relative link", line, dest[:60])
        path, sep, frag = dest.partition("#")
        if sep and (not frag or not _FRAGMENT.match(frag)):
            raise self.err("link fragment with unsupported characters", line, dest[:60])
        if not path or not _REL_PATH.match(path) or ":" in path:
            raise self.err("relative link with unsupported characters", line, dest[:60])
        # A percent-encoded dot (%2e or %2E) is decoded before normalization,
        # so an encoded dot segment such as %2e%2e/ is judged by the same
        # climbing rule as ../ below.
        path = _PCT_DOT.sub(".", path)
        joined = posixpath.join(posixpath.dirname(self.source_rel), path)
        norm = posixpath.normpath(joined)
        if norm == "." and path.endswith("/"):
            norm = ""
        if norm == ".." or norm.startswith("../") or norm.startswith("/") or norm == ".":
            raise self.err("relative link that climbs out of the repository", line, dest[:60])
        if sep:
            self.fragments.append((norm, frag, line))
        try:
            return self.resolve_link(norm, frag)
        except ValueError as exc:
            raise self.err("link target", line, str(exc)) from exc

    def inline(self, s, line0, in_link=False):
        tokens = []
        buf = []
        n = len(s)
        i = 0

        esc = _esc_link_text if in_link else _esc

        def here(pos):
            return line0 + s.count("\n", 0, pos)

        def flush():
            if buf:
                tokens.append("".join(buf))
                buf.clear()

        while i < n:
            run = _PLAIN_RUN.match(s, i)
            if run:
                buf.append(esc(run.group(0)))
                i = run.end()
                continue
            c = s[i]
            if c in "\x01\x02\x03\x04\x05\x06\x07\x08\x0b\x0c\x0e\x0f\r\x7f":
                raise self.err("control character", here(i))
            if c == "\\":
                if i + 1 < n and s[i + 1] < "\x80" and _is_punct(s[i + 1]):
                    buf.append(_esc(s[i + 1]))
                    i += 2
                else:
                    buf.append("\\")
                    i += 1
                continue
            if c == "\x00":
                buf.append("<br>")
                i += 1
                continue
            if c == "`":
                e = i
                while e < n and s[e] == "`":
                    e += 1
                run = e - i
                k = e
                close = -1
                while k < n:
                    if s[k] == "`":
                        q = k
                        while q < n and s[q] == "`":
                            q += 1
                        if q - k == run:
                            close = k
                            break
                        k = q
                    else:
                        k += 1
                if close < 0:
                    buf.append("`" * run)
                    i = e
                    continue
                code = s[e:close].replace("\x00", " ").replace("\n", " ")
                if len(code) >= 2 and code[0] == " " and code[-1] == " " and code.strip(" "):
                    code = code[1:-1]
                buf.append("<code>" + esc(code) + "</code>")
                i = close + run
                continue
            if c == "!" and s.startswith("![", i):
                raise self.err("image", here(i))
            if c == "<":
                if s.startswith(_COMMENT_OPEN, i):
                    # A comment in running text (code spans were consumed
                    # above, so this one is outside code): dropped.
                    end = s.find(_COMMENT_CLOSE, i + 2)
                    if end < 0:
                        raise self.err("unterminated HTML comment", here(i))
                    self.comments_dropped += 1
                    i = end + len(_COMMENT_CLOSE)
                    if buf and buf[-1].endswith(" ") and s.startswith(" ", i):
                        # A space on each side: one space stays, not two.
                        i += 1
                    continue
                raw = _RAW_HTML_TAG.match(s, i)
                if raw and raw.group(1) in RAW_HTML_ALLOWLIST:
                    buf.append(f"<{raw.group(1)}>")
                    i = raw.end()
                    continue
                if _AUTOLINK.match(s, i):
                    raise self.err("angle-bracket autolink", here(i))
                buf.append("&lt;")
                i += 1
                continue
            if c == "&":
                ref = _REFERENCE.match(s, i)
                if ref and (ref.group(0)[1] == "#"
                            or ref.group(0)[1:] in _HTML5_REFERENCES):
                    char = html.unescape(ref.group(0))
                    if _EN_DASH in char or _EM_DASH in char:
                        raise self.err("dash", here(i), ref.group(0))
                    buf.append(_esc(char))
                    i = ref.end()
                    continue
            if c == "h" and not in_link and not (i and s[i - 1].isalnum()):
                found = _BARE_URL.match(s, i)
                url = _bare_url_end(found.group(0)) if found else ""
                if url and _EXTERNAL.match(url):
                    flush()
                    tokens.append(
                        f'<a href="{_esc(url)}" target="_blank" '
                        f'rel="noopener noreferrer">{_esc_link_text(url)}'
                        f"{_NEW_TAB}</a>")
                    i += len(url)
                    continue
            if c == "[":
                if _FOOTNOTE_REF.match(s, i):
                    raise self.err("footnote reference", here(i))
                close = self.match_bracket(s, i)
                if close is not None and close + 1 < n and s[close + 1] == "(":
                    if in_link:
                        raise self.err("nested link", here(i))
                    node, end = self.parse_link(s, i, close, here)
                    flush()
                    tokens.append(node)
                    i = end
                    continue
                if close is not None and close + 1 < n and s[close + 1] == "[":
                    raise self.err("reference-style link", here(i))
                buf.append("[")
                i += 1
                continue
            if c == "~" and s.startswith("~~", i):
                raise self.err("strikethrough", here(i))
            if c in "*_":
                e = i
                while e < n and s[e] == c:
                    e += 1
                prev = s[i - 1] if i > 0 else " "
                nxt = s[e] if e < n else " "
                left = not _is_ws(nxt) and (
                    not _is_punct(nxt) or _is_ws(prev) or _is_punct(prev)
                )
                right = not _is_ws(prev) and (
                    not _is_punct(prev) or _is_ws(nxt) or _is_punct(nxt)
                )
                if c == "*":
                    can_open, can_close = left, right
                else:
                    can_open = left and (not right or _is_punct(prev))
                    can_close = right and (not left or _is_punct(nxt))
                flush()
                tokens.append({
                    "ch": c, "n": e - i, "orig": e - i, "o": can_open,
                    "c": can_close, "open": [], "close": [],
                })
                i = e
                continue
            buf.append(_esc(c))
            i += 1
        flush()
        self.process_emphasis(tokens)
        out = []
        for t in tokens:
            if isinstance(t, str):
                out.append(t)
            else:
                out.append("".join(t["close"]) + t["ch"] * t["n"] + "".join(reversed(t["open"])))
        return "".join(out)

    def parse_link(self, s, i, close, here):
        n = len(s)
        j = close + 2
        while j < n and s[j] in " \n":
            j += 1
        if j < n and s[j] == "<":
            raise self.err("angle-bracket link destination", here(i))
        start = j
        depth = 0
        while j < n:
            ch = s[j]
            if ch == "\\":
                raise self.err("backslash in link destination", here(i))
            if ch in " \n\x00":
                break
            if ch == "(":
                depth += 1
            elif ch == ")":
                if depth == 0:
                    break
                depth -= 1
            j += 1
        dest = s[start:j]
        while j < n and s[j] in " \n":
            j += 1
        if j < n and s[j] in "\"'(":
            raise self.err("link title", here(i))
        if j >= n or s[j] != ")":
            raise self.err("malformed inline link", here(i))
        if not dest:
            raise self.err("empty link destination", here(i))
        text = s[i + 1 : close]
        if not text.strip():
            raise self.err("empty link text", here(i))
        target = self.link_href(dest, here(i))
        href = _esc_href(target)
        inner = self.inline(text, here(i + 1), in_link=True)
        if target.external:
            node = (
                f'<a href="{href}" target="_blank" rel="noopener noreferrer">'
                f"{inner}{_NEW_TAB}</a>"
            )
        else:
            node = f'<a href="{href}">{inner}</a>'
        if target.origin:
            node += origin_link(target.origin, target.name)
        return node, j + 1

    @staticmethod
    def process_emphasis(tokens):
        stack = [k for k, t in enumerate(tokens) if isinstance(t, dict)]
        k = 0
        while k < len(stack):
            cl = tokens[stack[k]]
            if not cl["c"] or cl["n"] == 0:
                k += 1
                continue
            found = None
            for m in range(k - 1, -1, -1):
                op = tokens[stack[m]]
                if op["ch"] != cl["ch"] or not op["o"] or op["n"] == 0:
                    continue
                if (op["o"] and op["c"]) or (cl["o"] and cl["c"]):
                    if (op["orig"] + cl["orig"]) % 3 == 0 and not (
                        op["orig"] % 3 == 0 and cl["orig"] % 3 == 0
                    ):
                        continue
                found = m
                break
            if found is None:
                k += 1
                continue
            op = tokens[stack[found]]
            use = 2 if op["n"] >= 2 and cl["n"] >= 2 else 1
            tag = "strong" if use == 2 else "em"
            op["n"] -= use
            cl["n"] -= use
            op["open"].append(f"<{tag}>")
            cl["close"].append(f"</{tag}>")
            del stack[found + 1 : k]
            k = found + 1
            if op["n"] == 0:
                del stack[found]
                k -= 1
            if cl["n"] == 0:
                del stack[k]


def _github_link(path, fragment):
    """The default ``resolve_link``: every relative link to GitHub."""
    return LinkTarget(
        _DEFAULT_BLOB + path + (f"#{fragment}" if fragment else ""), True)


def render_markdown(text, **options):
    """The HTML fragment of ``render_document``."""
    return render_document(text, **options).html


def render_document(text, *, source_rel, resolve_link=_github_link,
                    heading_offset=0, skip_lines=0):
    """Render corpus Markdown ``text`` to a ``Rendered``.

    ``source_rel`` is the repository-relative POSIX path of the source file
    (relative links resolve against its directory). ``resolve_link(path,
    fragment)`` returns the LinkTarget of a relative link and raises
    ValueError for a target it does not accept. ``heading_offset`` shifts
    every heading level (capped at 6). ``skip_lines`` leaves out that many
    lines at the start (the title and the metadata block, which the page
    shows itself); line numbers in errors still count from the top of the
    file. Raises MarkdownError for any unsupported or
    malformed construct, and one MarkdownError (construct ``dash``) listing
    every line that holds an en or em dash."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    if not isinstance(heading_offset, int) or not 0 <= heading_offset <= 5:
        raise ValueError("heading_offset must be an int from 0 to 5")
    norm = posixpath.normpath(source_rel) if source_rel else ""
    if (
        not source_rel
        or norm != source_rel
        or source_rel.startswith("/")
        or norm == ".."
        or norm.startswith("../")
    ):
        raise MarkdownError("source_rel is not a normalized repository-relative path", 0, str(source_rel))
    renderer = _Renderer(source_rel, heading_offset, resolve_link)
    text = text.replace("\r\n", "\n")
    if text.startswith("\ufeff"):
        text = text[1:]
    raw_lines = text.split("\n")
    if raw_lines and raw_lines[-1] == "":
        raw_lines.pop()
    # A source en or em dash is never rewritten: every offending line is
    # collected first and reported in one error, so an author fixes them all
    # in one pass.
    dash_lines = [
        num for num, line in enumerate(raw_lines, 1)
        if _EN_DASH in line or _EM_DASH in line
    ]
    if dash_lines:
        listing = ", ".join(f"{source_rel}:{num}" for num in dash_lines)
        raise MarkdownError(
            "dash", dash_lines[0], source_rel,
            f"en dash or em dash character on {len(dash_lines)} line(s): {listing}",
        )
    lines = []
    for num, line in enumerate(raw_lines, 1):
        if "\x00" in line or "\r" in line:
            raise MarkdownError("NUL or bare carriage return", num, source_rel)
        lines.append((num, line))
    nodes, _ = renderer.parse_blocks(lines[skip_lines:])
    body = "\n".join(renderer.render_node(k, h) for k, h in nodes)
    return Rendered(body + "\n" if body else "", tuple(renderer.headings),
                    tuple(renderer.fragments))
