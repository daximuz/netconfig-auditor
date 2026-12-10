"""Find differences between the standard (baseline) and the live device."""
from collections import namedtuple

from auditor.parser import ROOT

Finding = namedtuple("Finding", "severity item expected actual")

CRITICAL = "CRITICAL"
WARNING = "WARNING"
MISSING = "(not configured)"

SYSTEM_FIELDS = (
    ("hostname", WARNING),
    ("domain-name", WARNING),
    ("banner-motd", WARNING),
    ("ntp-server", WARNING),
)
INTERFACE_FIELDS = (
    ("enabled", CRITICAL),
    ("ipv4-address", CRITICAL),
    ("netmask", CRITICAL),
    ("description", WARNING),
)


def _show(value):
    if value is None:
        return MISSING
    if isinstance(value, list):
        return ", ".join(sorted(value))
    return str(value)


def compare(baseline, actual):
    """Return a list of Finding objects. An empty list means compliant."""
    expected_device, live_device = baseline[ROOT], actual[ROOT]
    findings = []

    for field, severity in SYSTEM_FIELDS:
        expected = expected_device.get(field)
        live = live_device.get(field)
        if _show(expected) != _show(live):
            findings.append(Finding(severity, field, _show(expected), _show(live)))

    expected_ifaces = {i["name"]: i for i in expected_device.get("interface", [])}
    live_ifaces = {i["name"]: i for i in live_device.get("interface", [])}

    for name, expected in expected_ifaces.items():
        live = live_ifaces.get(name)
        if live is None:
            findings.append(Finding(CRITICAL, "interface " + name, "present", MISSING))
            continue
        for field, severity in INTERFACE_FIELDS:
            if _show(expected.get(field)) != _show(live.get(field)):
                findings.append(Finding(
                    severity, "{} {}".format(name, field),
                    _show(expected.get(field)), _show(live.get(field))))

    for name in live_ifaces:
        if name not in expected_ifaces:
            findings.append(Finding(
                CRITICAL, "interface " + name, MISSING, "unexpected interface"))
    return findings
