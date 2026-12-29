# Markdown link resolution

Every internal markdown link target resolves to an existing path inside the
repository, whether the link is plain, carries a title or writes its target in angle
brackets, and so does the target of a reference definition (`[label]: target`) that
stands alone on its line, without a list marker before it. A definition in an indented
code block is a sample: four or more columns of indent, counted from the text of the open
list item or after a block quote mark; where the end of the list is in doubt, the
definition is checked. A definition target without angle brackets
counts only when it names a path: it opens with `/`, `./` or `../`, ends with a slash
or has a file extension, so `[TODO]: pending` is prose. In an inline code span, a link
is still read when it has no title and no space in its target; the other forms are
samples there. A link whose target is external (an `http:`, `https:`, `mailto:`,
`tel:`, or `ftp:` URL, or a pure `#`-fragment) is not checked. For an internal
target, a trailing `#anchor` fragment is stripped, the remainder is resolved
relative to the directory containing the source file, and the resolved path must
both exist and lie inside the repository root. A link inside a fenced code block
is illustrative content, not a live reference, so it is skipped (the shared
fence-aware scan toggles state on each fence line). A target that resolves outside
the repository, or to a path that does not exist, is a broken link and is flagged.
