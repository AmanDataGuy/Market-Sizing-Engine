from rapidfuzz import fuzz

from resolve import normalize

KNOWN_VARIANTS = [
    ("ABC & Co.", "ABC & Company"),
    ("SoFi Technologies Inc", "SoFi Technologies"),
    ("LendingClub Corp", "LendingClub Corporation"),
    ("OneMain Holdings Inc", "OneMain Holdings"),
]

DISTINCT_PAIRS = [
    ("SoFi Technologies Inc", "Upstart Holdings Inc"),
    ("LendingClub Corp", "Affirm Holdings Inc"),
]


def test_known_variants_resolve():
    for a, b in KNOWN_VARIANTS:
        score = fuzz.token_sort_ratio(normalize(a), normalize(b))
        assert score >= 85, f"{a!r} vs {b!r} scored {score}, expected a match"


def test_distinct_companies_do_not_match():
    for a, b in DISTINCT_PAIRS:
        score = fuzz.token_sort_ratio(normalize(a), normalize(b))
        assert score < 85, f"{a!r} vs {b!r} scored {score}, expected no match"


def test_normalize_strips_suffixes():
    assert normalize("ABC Inc.") == normalize("ABC")
    assert normalize("XYZ Corp") == normalize("XYZ Corporation")
