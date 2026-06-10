"""Enhanced ping with statistics."""

from __future__ import annotations

import asyncio
import struct
import time
from dataclasses import dataclass, field

from .utils import console, resolve_host, extract_hostname


@dataclass
class PingResult:
    """Ping result."""
    host: str = ""
    ip: str = ""
    packets_sent: int = 0
    packets_received: int = 0
    packet_loss: float = 0.0
    times_ms: list[float] = field(default_factory=list)
    min_ms: float = 0.0
    avg_ms: float = 0.0
    max_ms: float = 0.0
    jitter_ms: float = 0.0
    error: str = ""


async def _tcp_ping(ip: str, port: int = 80, timeout: float = 3.0) -> float | None:
    """TCP ping — measures connection time to a port."""
    start = time.monotonic()
    try:
        _, writer = await asyncio.wait_for(
            asyncio.open_connection(ip, port),
            timeout=timeout,
        )
        elapsed = (time.monotonic() - start) * 1000
        writer.close()
        await writer.wait_closed()
        return elapsed
    except Exception:
        return None


async def ping_host(target: str, count: int = 10) -> PingResult:
    """Ping a host using TCP ping."""
    hostname = extract_hostname(target)
    ip = resolve_host(target)
    result = PingResult(host=hostname, ip=ip, packets_sent=count)

    # Try port 443 first (HTTPS), then 80 (HTTP)
    ports = [443, 80]

    for port in ports:
        test = await _tcp_ping(ip, port, timeout=3.0)
        if test is not None:
            # Use this port
            for i in range(count):
                t = await _tcp_ping(ip, port, timeout=5.0)
                if t is not None:
                    result.times_ms.append(round(t, 2))
                if i < count - 1:
                    await asyncio.sleep(0.3)
            break
    else:
        result.error = "Host unreachable on ports 443 and 80"
        return result

    result.packets_received = len(result.times_ms)
    if result.packets_sent > 0:
        result.packet_loss = ((result.packets_sent - result.packets_received) / result.packets_sent) * 100

    if result.times_ms:
        result.min_ms = min(result.times_ms)
        result.max_ms = max(result.times_ms)
        result.avg_ms = sum(result.times_ms) / len(result.times_ms)

        # Jitter = average deviation
        if len(result.times_ms) > 1:
            diffs = [abs(result.times_ms[i] - result.times_ms[i - 1])
                     for i in range(1, len(result.times_ms))]
            result.jitter_ms = sum(diffs) / len(diffs)

    return result


def print_ping(result: PingResult) -> None:
    """Pretty print ping results."""
    from rich.panel import Panel
    from rich.table import Table

    console.print()

    if result.error:
        console.print(Panel(
            f"[bold]Host:[/bold] {result.host} ({result.ip})\n"
            f"[red]{result.error}[/red]",
            title="[bold red]🏓 Ping[/bold red]",
            border_style="red",
        ))
        return

    loss_color = "green" if result.packet_loss == 0 else ("yellow" if result.packet_loss < 20 else "red")

    console.print(Panel(
        f"[bold]Host:[/bold] {result.host} ({result.ip})\n"
        f"[bold]Sent:[/bold] {result.packets_sent}  "
        f"[bold]Received:[/bold] {result.packets_received}  "
        f"[bold]Loss:[/bold] [{loss_color}]{result.packet_loss:.1f}%[/{loss_color}]",
        title="[bold cyan]🏓 Ping Results[/bold cyan]",
        border_style="cyan",
    ))

    # Stats table
    stats = Table(show_header=True, header_style="bold", expand=True)
    stats.add_column("Metric", style="bold")
    stats.add_column("Value", justify="right")

    stats.add_row("Min", f"[green]{result.min_ms:.2f} ms[/green]")
    stats.add_row("Avg", f"[cyan]{result.avg_ms:.2f} ms[/cyan]")
    stats.add_row("Max", f"[yellow]{result.max_ms:.2f} ms[/yellow]")
    stats.add_row("Jitter", f"[magenta]{result.jitter_ms:.2f} ms[/magenta]")

    console.print(stats)

    # Individual pings
    if result.times_ms:
        console.print("\n[bold]Round-trip times:[/bold]")
        bars = ""
        for i, t in enumerate(result.times_ms):
            bar_len = min(int(t / 2), 50) or 1
            color = "green" if t < result.avg_ms else ("yellow" if t < result.max_ms * 0.8 else "red")
            bars += f"  [{color}]#{i+1:2d}  {'█' * bar_len} {t:.2f}ms[/{color}]\n"
        console.print(bars)

    console.print()
