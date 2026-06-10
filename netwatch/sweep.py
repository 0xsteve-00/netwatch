"""Ping sweep — discover live hosts on a subnet."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from ipaddress import IPv4Network, IPv4Address

from .utils import console, reverse_dns


@dataclass
class HostInfo:
    """Discovered host info."""
    ip: str
    hostname: str = ""
    latency_ms: float = 0.0


@dataclass
class SweepResult:
    """Ping sweep result."""
    subnet: str = ""
    total_scanned: int = 0
    hosts_found: list[HostInfo] = field(default_factory=list)
    error: str = ""


async def _check_host(ip: str, port: int = 80, timeout: float = 1.5) -> tuple[str, float] | None:
    """Check if a host is alive via TCP connect."""
    import time
    start = time.monotonic()
    try:
        _, writer = await asyncio.wait_for(
            asyncio.open_connection(ip, port),
            timeout=timeout,
        )
        elapsed = (time.monotonic() - start) * 1000
        writer.close()
        await writer.wait_closed()
        return (ip, elapsed)
    except Exception:
        # Try 443
        start = time.monotonic()
        try:
            _, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, 443),
                timeout=timeout,
            )
            elapsed = (time.monotonic() - start) * 1000
            writer.close()
            await writer.wait_closed()
            return (ip, elapsed)
        except Exception:
            return None


async def sweep_subnet(subnet: str) -> SweepResult:
    """Sweep a subnet for live hosts."""
    result = SweepResult(subnet=subnet)

    try:
        network = IPv4Network(subnet, strict=False)
    except ValueError as e:
        result.error = f"Invalid subnet: {e}"
        return result

    # Limit to /24 max
    hosts = list(network.hosts())
    if len(hosts) > 256:
        hosts = hosts[:256]
        result.error = "Subnet too large, scanning first 256 hosts only."

    result.total_scanned = len(hosts)

    # Scan concurrently with semaphore
    sem = asyncio.Semaphore(100)

    async def limited_check(ip: str):
        async with sem:
            return await _check_host(ip)

    tasks = [limited_check(str(ip)) for ip in hosts]
    results = await asyncio.gather(*tasks)

    for r in results:
        if r:
            ip, latency = r
            hostname = reverse_dns(ip)
            result.hosts_found.append(HostInfo(
                ip=ip,
                hostname=hostname,
                latency_ms=round(latency, 2),
            ))

    # Sort by IP
    result.hosts_found.sort(key=lambda h: list(map(int, h.ip.split("."))))

    return result


def print_sweep(result: SweepResult) -> None:
    """Pretty print sweep results."""
    from rich.panel import Panel
    from rich.table import Table

    console.print()

    if result.error and not result.hosts_found:
        console.print(Panel(
            f"[bold]Subnet:[/bold] {result.subnet}\n[red]{result.error}[/red]",
            title="[bold red]📡 Ping Sweep[/bold red]",
            border_style="red",
        ))
        return

    console.print(Panel(
        f"[bold]Subnet:[/bold] {result.subnet}\n"
        f"[bold]Scanned:[/bold] {result.total_scanned} hosts\n"
        f"[bold]Found:[/bold] [green]{len(result.hosts_found)}[/green] alive",
        title="[bold green]📡 Ping Sweep[/bold green]",
        border_style="green",
    ))

    if result.error:
        console.print(f"[yellow]⚠ {result.error}[/yellow]")

    if not result.hosts_found:
        console.print("[dim]No live hosts found.[/dim]")
        console.print()
        return

    table = Table(show_header=True, header_style="bold", expand=True)
    table.add_column("#", width=4, justify="right", style="dim")
    table.add_column("IP Address", style="bold cyan", width=16)
    table.add_column("Hostname", ratio=1)
    table.add_column("Latency", width=12, justify="right")

    for i, h in enumerate(result.hosts_found, 1):
        table.add_row(
            str(i),
            h.ip,
            h.hostname or "[dim]—[/dim]",
            f"[green]{h.latency_ms:.2f}ms[/green]",
        )

    console.print(table)
    console.print()
