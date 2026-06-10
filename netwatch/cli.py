"""CLI entry point for netwatch."""

from __future__ import annotations

import asyncio

import click
from rich.console import Console

from . import __version__

console = Console()


def _run(coro):
    """Run async coroutine."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    return loop.run_until_complete(coro)


@click.group()
@click.version_option(version=__version__, prog_name="netwatch")
def main() -> None:
    """🛡️ netwatch — Network Monitoring & Traffic Analyzer CLI.

    Monitor connections, ping hosts, sweep subnets, trace routes,
    check bandwidth, and look up IP geolocation.
    """
    pass


# ── connections ──────────────────────────────────────────────────────────

@main.command()
@click.option("--status", "-s", default=None,
              type=click.Choice(["ESTABLISHED", "LISTEN", "TIME_WAIT", "CLOSE_WAIT"],
                                case_sensitive=False),
              help="Filter by connection status.")
def connections(status: str | None) -> None:
    """📡 Show active network connections.

    Example: netwatch connections
             netwatch connections -s ESTABLISHED
    """
    from .connections import get_connections, print_connections
    print_connections(get_connections(filter_status=status))


# ── ping ─────────────────────────────────────────────────────────────────

@main.command()
@click.argument("target")
@click.option("--count", "-c", default=10, help="Number of pings.")
def ping(target: str, count: int) -> None:
    """🏓 Enhanced ping with statistics & visual chart.

    Example: netwatch ping google.com
             netwatch ping 8.8.8.8 -c 20
    """
    from .ping import ping_host, print_ping
    print_ping(_run(ping_host(target, count=count)))


# ── sweep ────────────────────────────────────────────────────────────────

@main.command()
@click.argument("subnet")
def sweep(subnet: str) -> None:
    """🔍 Ping sweep — discover live hosts on a subnet.

    Example: netwatch sweep 192.168.1.0/24
    """
    from .sweep import sweep_subnet, print_sweep
    print_sweep(_run(sweep_subnet(subnet)))


# ── traceroute ───────────────────────────────────────────────────────────

@main.command()
@click.argument("target")
@click.option("--max-hops", "-m", default=30, help="Maximum number of hops.")
def traceroute(target: str, max_hops: int) -> None:
    """🗺️ Traceroute — trace packet path to a host.

    Example: netwatch traceroute google.com
    """
    from .traceroute import traceroute as do_traceroute, print_traceroute
    print_traceroute(_run(do_traceroute(target, max_hops=max_hops)))


# ── interfaces ───────────────────────────────────────────────────────────

@main.command()
def interfaces() -> None:
    """🖧 List network interfaces with details.

    Example: netwatch interfaces
    """
    from .interfaces import get_interfaces, print_interfaces
    print_interfaces(get_interfaces())


# ── bandwidth ────────────────────────────────────────────────────────────

@main.command()
@click.option("--duration", "-d", default=10, help="Monitor duration in seconds.")
@click.option("--interval", "-i", default=1.0, help="Sample interval in seconds.")
def bandwidth(duration: int, interval: float) -> None:
    """📊 Monitor real-time bandwidth usage.

    Example: netwatch bandwidth
             netwatch bandwidth -d 30 -i 2
    """
    from .bandwidth import monitor_bandwidth, print_bandwidth
    console.print(f"[dim]Monitoring bandwidth for {duration}s...[/dim]")
    print_bandwidth(monitor_bandwidth(duration=duration, interval=interval))


# ── lookup ───────────────────────────────────────────────────────────────

@main.command()
@click.argument("target")
def lookup(target: str) -> None:
    """🌍 IP/Domain geolocation & info lookup.

    Example: netwatch lookup 8.8.8.8
             netwatch lookup google.com
    """
    from .lookup import lookup_ip, print_lookup
    print_lookup(_run(lookup_ip(target)))


if __name__ == "__main__":
    main()
