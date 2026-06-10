"""Bandwidth monitor — real-time network usage."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import psutil

from .utils import console, format_bytes


@dataclass
class BandwidthSnapshot:
    """Single bandwidth measurement."""
    timestamp: float
    bytes_sent: int
    bytes_recv: int
    speed_up: float = 0.0  # bytes/s
    speed_down: float = 0.0  # bytes/s


@dataclass
class BandwidthResult:
    """Bandwidth monitoring result."""
    snapshots: list[BandwidthSnapshot] = field(default_factory=list)
    total_sent: int = 0
    total_recv: int = 0
    avg_up: float = 0.0
    avg_down: float = 0.0
    peak_up: float = 0.0
    peak_down: float = 0.0
    duration: float = 0.0
    error: str = ""


def monitor_bandwidth(duration: int = 10, interval: float = 1.0) -> BandwidthResult:
    """Monitor bandwidth for a given duration."""
    result = BandwidthResult()

    try:
        start_io = psutil.net_io_counters()
        start_time = time.time()
        prev_sent = start_io.bytes_sent
        prev_recv = start_io.bytes_recv

        for _ in range(int(duration / interval)):
            time.sleep(interval)
            current = psutil.net_io_counters()
            now = time.time()

            sent_diff = current.bytes_sent - prev_sent
            recv_diff = current.bytes_recv - prev_recv

            speed_up = sent_diff / interval
            speed_down = recv_diff / interval

            snapshot = BandwidthSnapshot(
                timestamp=now,
                bytes_sent=current.bytes_sent,
                bytes_recv=current.bytes_recv,
                speed_up=speed_up,
                speed_down=speed_down,
            )
            result.snapshots.append(snapshot)

            prev_sent = current.bytes_sent
            prev_recv = current.bytes_recv

        end_io = psutil.net_io_counters()
        result.total_sent = end_io.bytes_sent - start_io.bytes_sent
        result.total_recv = end_io.bytes_recv - start_io.bytes_recv
        result.duration = time.time() - start_time

        if result.snapshots:
            result.avg_up = sum(s.speed_up for s in result.snapshots) / len(result.snapshots)
            result.avg_down = sum(s.speed_down for s in result.snapshots) / len(result.snapshots)
            result.peak_up = max(s.speed_up for s in result.snapshots)
            result.peak_down = max(s.speed_down for s in result.snapshots)

    except Exception as e:
        result.error = str(e)

    return result


def print_bandwidth(result: BandwidthResult) -> None:
    """Pretty print bandwidth results."""
    from rich.panel import Panel
    from rich.table import Table

    console.print()

    if result.error:
        console.print(Panel(
            f"[red]{result.error}[/red]",
            title="[bold red]📊 Bandwidth Monitor[/bold red]",
            border_style="red",
        ))
        return

    console.print(Panel(
        f"[bold]Duration:[/bold] {result.duration:.1f}s\n"
        f"[bold]Total Upload:[/bold]   [cyan]{format_bytes(result.total_sent)}[/cyan]\n"
        f"[bold]Total Download:[/bold] [green]{format_bytes(result.total_recv)}[/green]",
        title="[bold magenta]📊 Bandwidth Monitor[/bold magenta]",
        border_style="magenta",
    ))

    # Stats table
    table = Table(show_header=True, header_style="bold", expand=True)
    table.add_column("Metric", style="bold")
    table.add_column("Upload ↑", justify="right", style="cyan")
    table.add_column("Download ↓", justify="right", style="green")

    table.add_row(
        "Average Speed",
        f"{format_bytes(result.avg_up)}/s",
        f"{format_bytes(result.avg_down)}/s",
    )
    table.add_row(
        "Peak Speed",
        f"{format_bytes(result.peak_up)}/s",
        f"{format_bytes(result.peak_down)}/s",
    )
    table.add_row(
        "Total",
        format_bytes(result.total_sent),
        format_bytes(result.total_recv),
    )

    console.print(table)

    # Mini chart
    if result.snapshots:
        console.print("\n[bold]Timeline:[/bold]")
        max_val = max(max(s.speed_down, s.speed_up) for s in result.snapshots) or 1

        for i, s in enumerate(result.snapshots):
            bar_down = int((s.speed_down / max_val) * 30) or 0
            bar_up = int((s.speed_up / max_val) * 30) or 0
            console.print(
                f"  [dim]{i+1:3d}s[/dim] "
                f"[green]↓{'█' * bar_down}[/green] {format_bytes(s.speed_down)}/s  "
                f"[cyan]↑{'█' * bar_up}[/cyan] {format_bytes(s.speed_up)}/s"
            )

    console.print()
