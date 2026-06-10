"""Tests for bandwidth module."""

from netwatch.bandwidth import BandwidthSnapshot, BandwidthResult


def test_snapshot_defaults():
    s = BandwidthSnapshot(
        timestamp=1000.0,
        bytes_sent=1024,
        bytes_recv=2048,
    )
    assert s.speed_up == 0.0
    assert s.speed_down == 0.0


def test_bandwidth_result_defaults():
    r = BandwidthResult()
    assert r.total_sent == 0
    assert r.total_recv == 0
    assert r.snapshots == []
    assert r.peak_up == 0.0
    assert r.peak_down == 0.0
