# License consistency

The library's own documents and its own tools have different licences, and one
file, the licence map (`LICENSES/licence-map.toml`), gives the licence of each
file. Two checks apply.

**The License field.** A document's `**License:**` metadata field carries exactly
the canonical license string for documents. The value is read after the
`**License:**` label on any physical line (the check is not fence-aware; it scans
raw lines), with a trailing CommonMark hard-break backslash stripped and
surrounding whitespace removed; a value that differs from the canonical string is
a finding. The canonical license string is fixed in the check implementation
(currently `CC BY-SA 4.0`); the set of file names this check skips is project
configuration and not part of this clause. A file with no `**License:**` field
contributes no findings to this check.

**The licence map.** Every tracked file has an entry in the map, and the last
entry that names a file decides. Each of these is a finding: a file that no entry
names; an own document or web page under the tool licence (currently
`Apache-2.0`); an own tool file under the document licence with no stated reason;
a `**License:**` field or an SPDX identifier line that differs from the map; a
document with a metadata block and no `**License:**` field; an own text file that
is not UTF-8; an entry for one exact file that is not tracked; a tracked symbolic
link; and a licence text that is not the official text. A folder entry that names
no file is not a finding. A missing, unreadable or malformed map stops the check
with an error.

When you add a file, check that the map gives it the right licence. Put a file
under the tool licence only when it is the project's own work. It may hold titles,
identifiers or single sentences of another publisher: the licence covers the
project's part, and the publisher's words stay the publisher's. Do not copy a full
paragraph of another publisher into it.
