"""Tests for connections module."""

from netwatch.connections import ConnectionInfo, ConnectionsResult, KNOWN_PORTS


def test_known_ports_has_common():
    assert 80 in KNOWN_PORTS
    assert 443 in KNOWN_PORTS
    assert 22 in KNOWN_PORTS
    assert KNOWN_PORTS[80] == "HTTP"
    assert KNOWN_PORTS[443] == "HTTPS"


def test_connection_info_defaults():
    c = ConnectionInfo(
        protocol="TCP",
        local_addr="127.0.0.1",
        local_port=8080,
        remote_addr="93.184.216.34",
        remote_port=443,
        status="ESTABLISHED",
        pid=1234,
        process_name="python",
    )
    assert c.protocol == "TCP"
    assert c.status == "ESTABLISHED"
    assert c.service == ""


def test_connections_result_counts():
    result = ConnectionsResult(
        total=3,
        established=2,
        listening=1,
    )
    assert result.total == 3
    assert result.established == 2
    assert result.listening == 1
