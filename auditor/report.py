"""Colored tables for the command line."""
from rich.console import Console
from rich.table import Table

from auditor.parser import ROOT

console = Console(width=110)


def show_config(data):
    """Display the audited part of the running-config."""
    device = data[ROOT]
    system = Table(title="Running-config: system settings")
    system.add_column("Setting", style="cyan")
    system.add_column("Value")
    for field in ("hostname", "domain-name", "banner-motd"):
        system.add_row(field, device.get(field, "-"))
    system.add_row("ntp-server", ", ".join(device.get("ntp-server", [])) or "-")
    console.print(system)

    interfaces = Table(title="Running-config: interfaces")
    for heading in ("Name", "Enabled", "IPv4 address", "Netmask", "Description"):
        interfaces.add_column(heading)
    for item in device.get("interface", []):
        interfaces.add_row(
            item["name"], "yes" if item["enabled"] else "[red]no[/red]",
            item.get("ipv4-address", "-"), item.get("netmask", "-"),
            item.get("description", "-"))
    console.print(interfaces)


def show_findings(findings):
    """Display the audit result."""
    if not findings:
        console.print("[bold green]COMPLIANT: no discrepancies found.[/bold green]")
        return
    table = Table(title="Audit result: {} discrepancies".format(len(findings)))
    for heading in ("Severity", "Item", "Expected", "Actual"):
        table.add_column(heading)
    for finding in findings:
        color = "red" if finding.severity == "CRITICAL" else "yellow"
        table.add_row("[{0}]{1}[/{0}]".format(color, finding.severity),
                      finding.item, finding.expected, finding.actual)
    console.print(table)
