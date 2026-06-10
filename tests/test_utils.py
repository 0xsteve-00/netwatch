"""Tests for netwatch utilities."""

from netwatch.utils import (
    extract_hostname,
    format_bytes,
    format_duration,
)


def test_extract_hostname_url():
    assert extract_hostname("https://example.com/path") == "example.com"


def test_extract_hostname_plain():
    assert extract_hostname("example.com") == "example.com"


def test_extract_hostname_with_port():
    assert extract_hostname("example.com:8080/path") == "example.com"


def test_format_bytes_small():
    assert format_bytes(512) == "512.0 B"


def test_format_bytes_kb():
    assert format_bytes(1024) == "1.0 KB"


def test_format_bytes_mb():
    assert format_bytes(1024 * 1024) == "1.0 MB"


def test_format_bytes_gb():
    assert format_bytes(1024 ** 3) == "1.0 GB"


def test_format_duration_ms():
    assert format_duration(0.5) == "500.0ms"


def test_format_duration_seconds():
    assert format_duration(5.5) == "5.5s"


def test_format_duration_minutes():
    assert format_duration(125) == "2m 5s"


def test_format_duration_hours():
    assert format_duration(3665) == "1h 1m"
