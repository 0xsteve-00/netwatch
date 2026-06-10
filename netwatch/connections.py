"""Active network connections monitor."""

from __future__ import annotations

import socket
from dataclasses import dataclass, field

import psutil

from .utils import console


# Well-known port services
KNOWN_PORTS = {
    20: "FTP-DATA", 21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS",
    445: "SMB", 993: "IMAPS", 995: "POP3S", 3306: "MySQL",
    3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 6379: "Redis",
    8080: "HTTP-Alt", 8443: "HTTPS-Alt", 27017: "MongoDB",
}


@dataclass
class ConnectionInfo:
    """Single connection info."""
    protocol: str
    local_addr: str
    local_port: int
    remote_addr: str
    remote_port: int
    status: str
    pid: int | None
    process_name: str
    service: str = ""


@dataclass
class ConnectionsResult:
    """Active connections result."""
    connections: list[ConnectionInfo] = field(default_factory=list)
    total: int = 0
    established: int = 0
    listening: int = 0
    error: str = ""


def get_connections(filter_status: str | None = None) -> ConnectionsResult:
    """Get active network connections."""
    result = ConnectionsResult()

    try:
        conns = psutil.net_connections(kind="inet")
    except (psutil.AccessDenied, PermissionError):
        # Try without process info
        try:
            conns = psutil.net_connections(kind="inet")
        except Exception as e:
            result.error = f"Cannot access connections: {e}"
            return result
    except Exception as e:
        result.error = str(e)
        return result

    for conn in conns:
        local_addr = conn.laddr.ip if conn.laddr else ""
        local_port = conn.laddr.port if conn.laddr else 0
        remote_addr = conn.raddr.ip if conn.raddr else ""
        remote_port = conn.raddr.port if conn.raddr else 0
        status = conn.status if conn.status else "NONE"

        if filter_status and status.upper() != filter_status.upper():
            continue

        # Get process name
        proc_name = ""
        if conn.pid:
            try:
                proc_name = psutil.Process(conn.pid).name()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                proc_name = "?"

        # Identify service
        service = KNOWN_PORTS.get(remote_port, KNOWN_PORTS.get(local_port, ""))

        info = ConnectionInfo(
            protocol="TCP" if conn.type == socket.SOCK_STREAM else "UDP",
            local_addr=local_addr,
            local_port=local_port,
            remote_addr=remote_addr,
            remote_port=remote_port,
            status=status,
            pid=conn.pid,
            process_name=proc_name,
            service=service,
        )
        result.connections.append(info)

    result.total = len(result.connections)
    result.established = sum(1 for c in result.connections if c.status == "ESTABLISHED")
    result.listening = sum(1 for c in result.connections if c.status == "LISTEN")

    # Sort: ESTABLISHED first, then LISTEN, then others
    status_order = {"ESTABLISHED": 0, "LISTEN": 1}
    result.connections.sort(key=lambda c: (status_order.get(c.status, 2), c.remote_addr))

    return result


def print_connections(result: ConnectionsResult) -> None:
    """Pretty print connections."""
    from rich.panel import Panel
    from rich.table import Table

    console.print()

    if result.error:
        console.print(Panel(
            f"[red]{result.error}[/red]",
            title="[bold red]📡 Network Connections[/bold red]",
            border_style="red",
        ))
        return

    console.print(Panel(
        f"[bold]Total:[/bold] {result.total}  "
        f"[bold]Established:[/bold] [green]{result.established}[/green]  "
        f"[bold]Listening:[/bold] [cyan]{result.listening}[/cyan]",
        title="[bold green]📡 Active Connections[/bold green]",
        border_style="green",
    ))

    if not result.connections:
        console.print("[dim]No connections found.[/dim]")
        console.print()
        return

    table = Table(show_header=True, header_style="bold", expand=True)
    table.add_column("Proto", width=5)
    table.add_column("Local Address", ratio=1)
    table.add_column("Remote Address", ratio=1)
    table.add_column("Status", width=13)
    table.add_column("Service", width=10)
    table.add_column("Process", width=15)

    for c in result.connections[:50]:
        local = f"{c.local_addr}:{c.local_port}"
        remote = f"{c.remote_addr}:{c.remote_port}" if c.remote_addr else "[dim]—[/dim]"

        status_colors = {
            "ESTABLISHED": "green",
            "LISTEN": "cyan",
            "TIME_WAIT": "yellow",
            "CLOSE_WAIT": "red",
            "SYN_SENT": "yellow",
        }
        sc = status_colors.get(c.status, "dim")

        table.add_row(
            c.protocol,
            local,
            remote,
            f"[{sc}]{c.status}[/{sc}]",
            c.service or "[dim]—[/dim]",
            c.process_name or "[dim]—[/dim]",
        )

    if result.total > 50:
        console.print(f"[dim]Showing 50 of {result.total} connections.[/dim]")

    console.print(table)
    console.print()
