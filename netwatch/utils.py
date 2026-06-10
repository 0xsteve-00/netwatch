"""Shared utilities for netwatch."""

from __future__ import annotations

import socket
from urllib.parse import urlparse

from rich.console import Console

console = Console()


def resolve_host(target: str) -> str:
    """Resolve a hostname/URL to an IP address."""
    # Strip scheme if present
    if "://" in target:
        target = urlparse(target).hostname or target

    # Remove trailing slashes/paths
    target = target.split("/")[0].strip()

    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        return target


def extract_hostname(target: str) -> str:
    """Extract hostname from URL or return as-is."""
    if "://" in target:
        return urlparse(target).hostname or target
    host = target.split("/")[0].strip()
    # Remove port if present
    if ":" in host:
        host = host.split(":")[0]
    return host


def reverse_dns(ip: str) -> str:
    """Reverse DNS lookup for an IP."""
    try:
        hostname, _, _ = socket.gethostbyaddr(ip)
        return hostname
    except (socket.herror, socket.gaierror, OSError):
        return ""


def format_bytes(b: int | float) -> str:
    """Format bytes to human readable string."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if abs(b) < 1024:
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} PB"


def format_duration(seconds: float) -> str:
    """Format seconds to human readable duration."""
    if seconds < 1:
        return f"{seconds * 1000:.1f}ms"
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds // 60)
    secs = seconds % 60
    if minutes < 60:
        return f"{minutes}m {secs:.0f}s"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours}h {mins}m"
