"""Tests for lookup module."""

from netwatch.lookup import LookupResult


def test_lookup_result_defaults():
    r = LookupResult()
    assert r.query == ""
    assert r.ip == ""
    assert r.city == ""
    assert r.lat == 0.0


def test_lookup_result_with_data():
    r = LookupResult(
        query="8.8.8.8",
        ip="8.8.8.8",
        city="Ashburn",
        region="Virginia",
        country="United States",
        country_code="US",
        isp="Google LLC",
        org="Google Public DNS",
        timezone="America/New_York",
        lat=39.03,
        lon=-77.5,
    )
    assert r.country_code == "US"
    assert r.isp == "Google LLC"
