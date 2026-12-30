# Secret content

Content does not carry a high-confidence secret. The check scans for structured
secret patterns (cloud access keys, provider tokens, PEM private-key blocks, and
realistic JWTs), each pattern requiring enough structural detail to avoid matching
documentation prose; a finding shows at most the first twelve characters of the match
and never more than half of it, so the check output never echoes a full value. Every
line is read, inside a fenced code block or not, so an example in a code block needs a
value that matches no pattern. At most one finding is reported per line. The check
covers every tracked file, whatever its ending or folder, and a directory an adopter
exempts from other checks is still read. Where the git index holds other content than
the working copy, or the working copy is missing, the staged content is read too; so is
the index a commit hook is given. A file that cannot be read, a text file that is not
valid UTF-8, and a file over 100 MiB (the bound on the time one file can take) fail the
check and are named; a binary file, known by a NUL byte or by its PDF, gzip, bzip2 or
Zstandard header, is read as bytes and as UTF-16. The secret-pattern vocabulary is
fixed in the check implementation; the endings that must be text and the exempt-file
set (files that document the secret formats by design, including the check's own
source) are project configuration. Content matching no pattern contributes no
findings.
