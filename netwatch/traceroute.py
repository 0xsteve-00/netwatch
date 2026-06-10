"""Traceroute implementation using TCP."""

from __future__ import annotations

import asyncio
import socket
import struct
import time
from dataclasses import dataclass, field

from .utils import console, resolve_host, extract_hostname, reverse_dns


@dataclass
class TraceHop:
    """Single traceroute hop."""
    ttl: int
    ip: str = ""
    hostname: str = ""
    rtt_ms: float = 0.0
    timed_out: bool = False


@dataclass
class TracerouteResult:
    """Traceroute result."""
    host: str = ""
    ip: str = ""
    hops: list[TraceHop] = field(default_factory=list)
    reached: bool = False
    error: str = ""


async def _tcp_trace_hop(ip: str, port: int, ttl: int, timeout: float = 3.0) -> TraceHop:
    """Attempt a TCP connection to measure a hop. Uses the OS TTL via raw isn't portable,
    so we use a simulated approach."""
    hop = TraceHop(ttl=ttl)
    start = time.monotonic()
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, ttl)
        sock.setblocking(False)

        loop = asyncio.get_event_loop()
        try:
            await asyncio.wait_for(
                loop.sock_connect(sock, (ip, port)),
                timeout=timeout,
            )
            elapsed = (time.monotonic() - start) * 1000
            hop.ip = ip
            hop.hostname = reverse_dns(ip)
            hop.rtt_ms = round(elapsed, 2)
        except (ConnectionRefusedError, OSError) as e:
            elapsed = (time.monotonic() - start) * 1000
            # Connection refused still means we reached the host
            hop.ip = ip
            hop.hostname = reverse_dns(ip)
            hop.rtt_ms = round(elapsed, 2)
        except asyncio.TimeoutError:
            hop.timed_out = True
        finally:
            sock.close()
    except Exception:
        hop.timed_out = True

    return hop


async def traceroute(target: str, max_hops: int = 30) -> TracerouteResult:
    """Perform traceroute to target."""
    hostname = extract_hostname(target)
    ip = resolve_host(target)
    result = TracerouteResult(host=hostname, ip=ip)

    port = 443  # Use HTTPS port

    for ttl in range(1, max_hops + 1):
        hop = await _tcp_trace_hop(ip, port, ttl, timeout=3.0)
        result.hops.append(hop)

        if hop.ip == ip and not hop.timed_out:
            result.reached = True
            break

    return result


def print_traceroute(result: TracerouteResult) -> None:
    """Pretty print traceroute."""
    from rich.panel import Panel
    from rich.table import Table

    console.print()

    if result.error:
        console.print(Panel(
            f"[bold]Host:[/bold] {result.host} ({result.ip})\n[red]{result.error}[/red]",
            title="[bold red]🗺️ Traceroute[/bold red]",
            border_style="red",
        ))
        return

    status = "[green]Reached[/green]" if result.reached else "[yellow]Max hops reached[/yellow]"

    console.print(Panel(
        f"[bold]Target:[/bold] {result.host} ({result.ip})\n"
        f"[bold]Hops:[/bold] {len(result.hops)}  [bold]Status:[/bold] {status}",
        title="[bold cyan]🗺️ Traceroute[/bold cyan]",
        border_style="cyan",
    ))

    table = Table(show_header=True, header_style="bold", expand=True)
    table.add_column("Hop", width=4, justify="right")
    table.add_column("IP Address", width=16)
    table.add_column("Hostname", ratio=1)
    table.add_column("RTT", width=12, justify="right")

    for hop in result.hops:
        if hop.timed_out:
            table.add_row(
                str(hop.ttl),
                "[dim]*[/dim]",
                "[dim]Request timed out[/dim]",
                "[dim]*[/dim]",
            )
        else:
            color = "green" if hop.rtt_ms < 50 else ("yellow" if hop.rtt_ms < 150 else "red")
            table.add_row(
                str(hop.ttl),
                f"[bold]{hop.ip}[/bold]",
                hop.hostname or "[dim]—[/dim]",
                f"[{color}]{hop.rtt_ms:.2f}ms[/{color}]",
            )

    console.print(table)
    console.print()
