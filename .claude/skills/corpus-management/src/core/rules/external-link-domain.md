# External-link domain

Every external `http(s)` URL in content points to a host on the project's
allow-list of trusted publisher domains. A host matches if it is on the allow-list
or is a subdomain of an allow-listed parent domain; a URL whose host is neither is
flagged, because an unexpected external domain in openly-published content is a
supply-chain vector for adopters. The scheme matches in any letter case. In a URL
with a user part before an `@`, the host is the part after it, and a user part that
itself opens like a host is checked too. Lines inside fenced code blocks are skipped. The
URL-matching regex and the host-matching logic are fixed in the check
implementation; the publisher allow-list, the scanned-suffix set, and the
exempt-file set are project configuration. Content with no external URL, or only
allow-listed URLs, contributes no findings.
