"""Stage 3 contract: match an SBOM against advisories with semantic version ranges."""

import pytest

from guard import in_range, parse_purl, parse_version, scan, summary


def test_versions_sort_like_semver():
    ordered = [
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-alpha.beta",
        "1.0.0-beta",
        "1.0.0-beta.2",
        "1.0.0-beta.11",
        "1.0.0-rc.1",
        "1.0.0",
        "1.0.1",
        "1.10.0",
        "2.0.0",
    ]
    assert sorted(ordered, key=parse_version) == ordered
    assert parse_version("v1.2.3") == parse_version("1.2.3+build.5")
    with pytest.raises(ValueError):
        parse_version("1.2")


@pytest.mark.parametrize(
    ("version", "spec", "expected"),
    [
        ("1.2.6", ">=1.2.0,<1.2.7", True),
        ("1.2.7", ">=1.2.0,<1.2.7", False),
        ("1.1.9", ">=1.2.0,<1.2.7", False),
        ("1.2.7-rc.1", "<1.2.7", True),
        ("0.9.0", "<1.0.0 || >=2.0.0,<2.3.1", True),
        ("2.3.0", "<1.0.0 || >=2.0.0,<2.3.1", True),
        ("1.5.0", "<1.0.0 || >=2.0.0,<2.3.1", False),
        ("3.0.0", "==3.0.0", True),
        ("3.0.0", "<=2.9.9", False),
        ("3.0.1", ">3.0.0", True),
    ],
)
def test_ranges(version, spec, expected):
    assert in_range(version, spec) is expected


def test_purls():
    assert parse_purl("pkg:npm/lodash@4.17.20") == ("npm", "lodash", "4.17.20")
    assert parse_purl("pkg:npm/%40babel/core@7.24.0") == (
        "npm",
        "@babel/core",
        "7.24.0",
    )
    assert parse_purl("pkg:pypi/Django@4.2.1?arch=any") == ("pypi", "Django", "4.2.1")
    with pytest.raises(ValueError):
        parse_purl("npm/lodash@1.0.0")


SBOM = {
    "components": [
        {"purl": "pkg:npm/lodash@4.17.20"},
        {"purl": "pkg:npm/%40babel/core@7.24.0"},
        {"purl": "pkg:pypi/Pillow_SIMD@9.0.0"},
        {"purl": "pkg:pypi/requests@2.32.3"},
        {"purl": "pkg:npm/minimist@1.2.5"},
    ]
}
ADVISORIES = [
    {
        "id": "GHSA-1",
        "ecosystem": "npm",
        "package": "lodash",
        "affected": "<4.17.21",
        "fixed": "4.17.21",
        "severity": "high",
    },
    {
        "id": "GHSA-2",
        "ecosystem": "npm",
        "package": "minimist",
        "affected": "<1.2.6",
        "fixed": "1.2.6",
        "severity": "critical",
    },
    {
        "id": "PYSEC-3",
        "ecosystem": "pypi",
        "package": "pillow-simd",
        "affected": ">=9.0.0,<9.0.1",
        "fixed": "9.0.1",
        "severity": "medium",
    },
    {
        "id": "PYSEC-4",
        "ecosystem": "pypi",
        "package": "requests",
        "affected": "<2.32.0",
        "fixed": "2.32.0",
        "severity": "medium",
    },
    {
        "id": "GHSA-5",
        "ecosystem": "pypi",
        "package": "lodash",
        "affected": "<9.0.0",
        "severity": "low",
    },
    {
        "id": "GHSA-6",
        "ecosystem": "npm",
        "package": "lodash",
        "affected": ">=4.0.0,<4.17.30",
        "severity": "high",
    },
]


def test_scan_finds_and_orders_the_vulnerable_components():
    findings = scan(SBOM, ADVISORIES)
    assert [(f["component"], f["advisory"]) for f in findings] == [
        ("minimist", "GHSA-2"),
        ("lodash", "GHSA-1"),
        ("lodash", "GHSA-6"),
        ("Pillow_SIMD", "PYSEC-3"),
    ]
    assert findings[0] == {
        "component": "minimist",
        "version": "1.2.5",
        "advisory": "GHSA-2",
        "severity": "critical",
        "fixed": "1.2.6",
    }
    assert findings[2]["fixed"] is None


def test_summary_counts_every_severity():
    assert summary(scan(SBOM, ADVISORIES)) == {
        "critical": 1,
        "high": 2,
        "medium": 1,
        "low": 0,
    }
    assert summary([]) == {"critical": 0, "high": 0, "medium": 0, "low": 0}
