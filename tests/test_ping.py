"""Tests for ping module."""

from netwatch.ping import PingResult


def test_ping_result_defaults():
    r = PingResult()
    assert r.host == ""
    assert r.packets_sent == 0
    assert r.times_ms == []


def test_ping_result_stats():
    r = PingResult(
        host="example.com",
        ip="93.184.216.34",
        packets_sent=5,
        packets_received=5,
        times_ms=[10.5, 12.3, 11.0, 15.2, 9.8],
        min_ms=9.8,
        avg_ms=11.76,
        max_ms=15.2,
        jitter_ms=2.0,
    )
    assert r.packet_loss == 0.0
    assert r.min_ms == 9.8
    assert len(r.times_ms) == 5


def test_ping_result_with_loss():
    r = PingResult(
        packets_sent=10,
        packets_received=8,
        packet_loss=20.0,
    )
    assert r.packet_loss == 20.0
