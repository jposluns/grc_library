"""AICPA 2017 Trust Services Criteria (TSP Section 100) criterion-identifier reference.

A citation index of the criterion IDENTIFIERS only (no criterion text, no points of
focus): the AICPA text is copyrighted and held in the reference base for reference, not
redistributed. Imported by ``lint-matrix-control-codes.py`` (the central matrix's
"AICPA TSC 2017" column, gate 49) and ``verify-reference-modules.py`` (the parity aid).

Provenance: transcribed from the held copy
``frameworks/AICPA/AICPA-TSP-100-2017-Trust-Services-Criteria-with-revised-points-of-focus-2022--full-text.md``
in the reference base (2017 criteria with revised points of focus, 2022); each series
comment names the extract line where each criterion begins. The 2022 revision changed the
points of focus, not the criteria (its Notice to Readers and the held AICPA SOC 2 guide,
AAG-SOP22E, both say so), so the identifiers are those of the older version with the March
2020 updates, which the reference base keeps as a superseded edition. The privacy
group headings P1.0 to P8.0 name groups of criteria and are NOT criteria.

61 criteria: CC 33 (common criteria, common to all five categories), A 3
(Availability), C 2 (Confidentiality), PI 5 (Processing Integrity), P 18 (Privacy).
"""

from __future__ import annotations

TSC_EDITION = "2017"

TSC_CATEGORIES: dict[str, str] = {
    "CC": "Common criteria (common to all five categories)",
    "A": "Availability",
    "C": "Confidentiality",
    "PI": "Processing Integrity",
    "P": "Privacy",
}

TSC_CRITERIA: frozenset[str] = frozenset((
    "CC1.1", "CC1.2", "CC1.3", "CC1.4", "CC1.5",             # 576, 636, 684, 752, 816
    "CC2.1", "CC2.2", "CC2.3",                                # 878, 959, 1066
    "CC3.1", "CC3.2", "CC3.3", "CC3.4",                       # 1183, 1311, 1388, 1440
    "CC4.1", "CC4.2",                                         # 1500, 1566
    "CC5.1", "CC5.2", "CC5.3",                                # 1594, 1640, 1683
    "CC6.1", "CC6.2", "CC6.3", "CC6.4",                       # 1732, 1848, 1878, 1917
    "CC6.5", "CC6.6", "CC6.7", "CC6.8",                       # 1949, 1977, 2008, 2045
    "CC7.1", "CC7.2", "CC7.3", "CC7.4", "CC7.5",             # 2091, 2129, 2173, 2245, 2348
    "CC8.1",                                                  # 2399
    "CC9.1", "CC9.2",                                         # 2539, 2571
    "A1.1", "A1.2", "A1.3",                                   # 2688, 2716, 2797
    "C1.1", "C1.2",                                           # 2824, 2850
    "PI1.1", "PI1.2", "PI1.3", "PI1.4", "PI1.5",             # 2883, 2952, 2976, 3016, 3053
    "P1.1",                                                   # 3105
    "P2.1",                                                   # 3175
    "P3.1", "P3.2",                                           # 3235, 3276
    "P4.1", "P4.2", "P4.3",                                   # 3300, 3318, 3346
    "P5.1", "P5.2",                                           # 3376, 3425
    "P6.1", "P6.2", "P6.3", "P6.4", "P6.5", "P6.6", "P6.7",   # 3473, 3507, 3531, 3549, 3584, 3608, 3630
    "P7.1",                                                   # 3670
    "P8.1",                                                   # 3692
))

# Privacy group headings (3103, 3173, 3233, 3298, 3374, 3471, 3668, 3690): not criteria.
TSC_GROUP_HEADINGS: frozenset[str] = frozenset(f"P{n}.0" for n in range(1, 9))


def is_valid_tsc_criterion(tok: str) -> bool:
    """True iff ``tok`` is one of the 61 2017 Trust Services Criteria identifiers."""
    return tok in TSC_CRITERIA


def is_tsc_group_heading(tok: str) -> bool:
    """True iff ``tok`` is a privacy group heading (P1.0 to P8.0), which is not a criterion."""
    return tok in TSC_GROUP_HEADINGS
