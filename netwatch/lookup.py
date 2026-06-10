"""IP/Domain geolocation and info lookup."""

from __future__ import annotations

from dataclasses import dataclass

import httpx

from .utils import console, resolve_host, extract_hostname


@dataclass
class LookupResult:
    """IP lookup result."""
    query: str = ""
    ip: str = ""
    hostname: str = ""
    city: str = ""
    region: str = ""
    country: str = ""
    country_code: str = ""
    isp: str = ""
    org: str = ""
    as_number: str = ""
    timezone: str = ""
    lat: float = 0.0
    lon: float = 0.0
    error: str = ""


async def lookup_ip(target: str) -> LookupResult:
    """Look up geolocation and info for an IP/domain."""
    hostname = extract_hostname(target)
    ip = resolve_host(target)
    result = LookupResult(query=hostname, ip=ip)

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"http://ip-api.com/json/{ip}?fields=66846719")
            data = resp.json()
    except Exception as e:
        result.error = str(e)
        return result

    if data.get("status") == "fail":
        result.error = data.get("message", "Lookup failed")
        return result

    result.city = data.get("city", "")
    result.region = data.get("regionName", "")
    result.country = data.get("country", "")
    result.country_code = data.get("countryCode", "")
    result.isp = data.get("isp", "")
    result.org = data.get("org", "")
    result.as_number = data.get("as", "")
    result.timezone = data.get("timezone", "")
    result.lat = data.get("lat", 0.0)
    result.lon = data.get("lon", 0.0)
    result.hostname = data.get("reverse", "")

    return result


def print_lookup(result: LookupResult) -> None:
    """Pretty print lookup result."""
    from rich.panel import Panel
    from rich.table import Table

    console.print()

    if result.error:
        console.print(Panel(
            f"[bold]Query:[/bold] {result.query}\n"
            f"[bold]IP:[/bold] {result.ip}\n"
            f"[red]{result.error}[/red]",
            title="[bold red]🌍 IP Lookup[/bold red]",
            border_style="red",
        ))
        return

    flag = f":flag_{result.country_code.lower()}:" if result.country_code else "🌍"

    console.print(Panel(
        f"[bold]Query:[/bold] {result.query}\n"
        f"[bold]IP:[/bold] [cyan]{result.ip}[/cyan]\n"
        f"[bold]Hostname:[/bold] {result.hostname or '[dim]—[/dim]'}",
        title=f"[bold green]🌍 IP Lookup[/bold green]",
        border_style="green",
    ))

    table = Table(show_header=False, expand=True, show_edge=False, pad_edge=False)
    table.add_column("Key", style="bold", width=12)
    table.add_column("Value")

    table.add_row("Location", f"{result.city}, {result.region}")
    table.add_row("Country", f"{result.country} ({result.country_code})")
    table.add_row("Coords", f"{result.lat}, {result.lon}")
    table.add_row("Timezone", result.timezone)
    table.add_row("ISP", result.isp)
    table.add_row("Org", result.org or "[dim]—[/dim]")
    table.add_row("AS", result.as_number)

    console.print(table)
    console.print()
