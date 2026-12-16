
import pytest

from scanner.validator import (
    validate_link,
    normalize_link,
    process_extracted_links,
)


@pytest.mark.parametrize("url", [
    "https://example.com",
    "http://example.com",
    "https://github.com/gitsananya",
    "https://example.com:8080/jobs",
    "https://example.com/search?q=python",
    "https://example.com#about",
])
def test_valid_http_links(url):
    valid, category, reason = validate_link(url)

    assert valid is True
    assert category == "http"


@pytest.mark.parametrize("url", [
    "",
    None,
    123,
    "example.com",
    "https://",
    "https://example.com:abc",
    "https://example.com:99999",
    "javascript:alert(1)",
    "ftp://example.com",
    "https://exa mple.com",
    "https://example.com/a b",
    "https://.com",
    "https://example..com",
    "https://user:password@example.com",
])
def test_invalid_links(url):
    valid, category, reason = validate_link(url)

    assert valid is False
    assert category == "invalid"
    assert reason


def test_valid_mailto():
    valid, category, _ = validate_link(
        "mailto:user@example.com"
    )

    assert valid is True
    assert category == "mail"


@pytest.mark.parametrize("url", [
    "mailto:",
    "mailto:user",
    "mailto:@example.com",
    "mailto:user@",
    "mailto:user@exa mple.com",
    "mailto:a@b@example.com",
])
def test_invalid_mailto(url):
    valid, category, _ = validate_link(url)

    assert valid is False
    assert category == "invalid"


@pytest.mark.parametrize("original, expected", [
    (
        "HTTPS://EXAMPLE.COM",
        "https://example.com",
    ),
    (
        "https://example.com:443/jobs",
        "https://example.com/jobs",
    ),
    (
        "http://example.com:80",
        "http://example.com",
    ),
    (
        "https://example.com:8080/jobs",
        "https://example.com:8080/jobs",
    ),
    (
        "https://example.com/jobs#details",
        "https://example.com/jobs",
    ),
    (
        "https://example.com/Jobs?q=Python",
        "https://example.com/Jobs?q=Python",
    ),
    (
        "https://example.com:0",
        "https://example.com:0",
    ),
])
def test_normalization(original, expected):
    assert normalize_link(original) == expected


def test_deduplication():
    records = [
        {
            "page": 1,
            "text": "GitHub",
            "url": "https://github.com/user",
        },
        {
            "page": 2,
            "text": "Profile",
            "url": "HTTPS://GITHUB.COM:443/user#about",
        },
    ]

    result = process_extracted_links(records)

    assert len(result["http_targets"]) == 1

    occurrences = result["http_targets"][
        "https://github.com/user"
    ]

    assert len(occurrences) == 2
    assert occurrences[0]["page"] == 1
    assert occurrences[1]["page"] == 2


def test_mixed_records():
    records = [
        {
            "page": 1,
            "text": "Portfolio",
            "url": "https://example.com",
        },
        {
            "page": 1,
            "text": "Email",
            "url": "mailto:user@example.com",
        },
        {
            "page": 2,
            "text": "Broken",
            "url": "https://",
        },
    ]

    result = process_extracted_links(records)

    assert len(result["http_targets"]) == 1
    assert len(result["non_http"]) == 1
    assert len(result["invalid"]) == 1
    assert "reason" in result["invalid"][0]


def test_empty_records():
    assert process_extracted_links([]) == {
        "http_targets": {},
        "non_http": [],
        "invalid": [],
    }


@pytest.mark.parametrize("url", [
    "https://@example.com",
    "https://:@example.com",
    "https://example.com/a\tb",
    "https://example.com/a\nb",
    "   ",
    "mailto:user@example..com",
    "mailto:user@.com",
])
def test_additional_invalid_links(url):
    valid, category, reason = validate_link(url)

    assert valid is False
    assert category == "invalid"
    assert reason


@pytest.mark.parametrize("url", [
    "https://example.com",
    "https://example.com:443/jobs",
    "HTTPS://EXAMPLE.COM:8080/Jobs#about",
    "https://example.com/search?q=Python",
])
def test_normalization_idempotence(url):
    normalized = normalize_link(url)

    assert normalize_link(normalized) == normalized


def test_encoded_whitespace():
    valid, category, _ = validate_link(
        "https://example.com/a%20b"
    )

    assert valid is True
    assert category == "http"


def test_distinct_query_parameters():
    records = [
        {"page": 1, "url": "https://example.com?id=1"},
        {"page": 2, "url": "https://example.com?id=2"},
    ]

    result = process_extracted_links(records)

    assert len(result["http_targets"]) == 2