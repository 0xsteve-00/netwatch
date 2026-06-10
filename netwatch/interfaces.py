"""Network interfaces information."""

from __future__ import annotations

import socket
from dataclasses import dataclass, field

import psutil

from .utils import console


@dataclass
class InterfaceInfo:
    """Network interface info."""
    name: str
    ipv4: str = ""
    netmask: str = ""
    ipv6: str = ""
    mac: str = ""
    is_up: bool = False
    speed_mbps: int = 0
    mtu: int = 0
    bytes_sent: int = 0
    bytes_recv: int = 0


@dataclass
class InterfacesResult:
    """Network interfaces result."""
    interfaces: list[InterfaceInfo] = field(default_factory=list)
    error: str = ""


def get_interfaces() -> InterfacesResult:
    """Get all network interfaces with their info."""
    result = InterfacesResult()

    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        io = psutil.net_io_counters(pernic=True)
    except Exception as e:
        result.error = str(e)
        return result

    for name, addr_list in addrs.items():
        iface = InterfaceInfo(name=name)

        for addr in addr_list:
            if addr.family == socket.AF_INET:
                iface.ipv4 = addr.address
                iface.netmask = addr.netmask or ""
            elif addr.family == socket.AF_INET6:
                iface.ipv6 = addr.address
            elif addr.family == psutil.AF_LINK:
                iface.mac = addr.address

        if name in stats:
            iface.is_up = stats[name].isup
            iface.speed_mbps = stats[name].speed
            iface.mtu = stats[name].mtu

        if name in io:
            iface.bytes_sent = io[name].bytes_sent
            iface.bytes_recv = io[name].bytes_recv

        result.interfaces.append(iface)

    # Sort: up interfaces first, then by name
    result.interfaces.sort(key=lambda i: (not i.is_up, i.name))

    return result


def print_interfaces(result: InterfacesResult) -> None:
    """Pretty print interfaces."""
    from rich.panel import Panel
    from rich.table import Table

    from .utils import format_bytes

    console.print()

    if result.error:
        console.print(Panel(
            f"[red]{result.error}[/red]",
            title="[bold red]🖧 Network Interfaces[/bold red]",
            border_style="red",
        ))
        return

    console.print(Panel(
        f"[bold]Total interfaces:[/bold] {len(result.interfaces)}  "
        f"[bold]Up:[/bold] [green]{sum(1 for i in result.interfaces if i.is_up)}[/green]  "
        f"[bold]Down:[/bold] [red]{sum(1 for i in result.interfaces if not i.is_up)}[/red]",
        title="[bold blue]🖧 Network Interfaces[/bold blue]",
        border_style="blue",
    ))

    for iface in result.interfaces:
        status = "[green]● UP[/green]" if iface.is_up else "[red]● DOWN[/red]"
        speed = f"{iface.speed_mbps} Mbps" if iface.speed_mbps else "[dim]—[/dim]"

        info = f"{status}  [bold]{iface.name}[/bold]\n"
        if iface.ipv4:
            info += f"  [bold]IPv4:[/bold] [cyan]{iface.ipv4}[/cyan]"
            if iface.netmask:
                info += f" / {iface.netmask}"
            info += "\n"
        if iface.ipv6:
            info += f"  [bold]IPv6:[/bold] [dim]{iface.ipv6}[/dim]\n"
        if iface.mac and iface.mac != "00:00:00:00:00:00":
            info += f"  [bold]MAC:[/bold]  {iface.mac}\n"
        info += f"  [bold]Speed:[/bold] {speed}  [bold]MTU:[/bold] {iface.mtu}\n"
        info += (f"  [bold]TX:[/bold] {format_bytes(iface.bytes_sent)}  "
                 f"[bold]RX:[/bold] {format_bytes(iface.bytes_recv)}")

        console.print(info)
        console.print()
