"""Convert the NETCONF XML reply into the structure of our YANG model."""
import xmltodict

ROOT = "l1-audit-baseline:device"


def _strip_prefix(path, key, value):
    """Drop XML namespace prefixes and attributes so lookups stay simple."""
    if key.startswith("@"):
        return None
    return key.split(":")[-1], value


def _as_list(item):
    """xmltodict returns a dict for one element and a list for several."""
    if item is None:
        return []
    return item if isinstance(item, list) else [item]


def _find_all(node, wanted):
    """Collect every value stored under the tag `wanted`, at any depth."""
    found = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key == wanted:
                found.extend(_as_list(value))
            else:
                found.extend(_find_all(value, wanted))
    elif isinstance(node, list):
        for item in node:
            found.extend(_find_all(item, wanted))
    return found


def _parse_interface(raw):
    interface = {
        "name": raw["name"],
        "enabled": raw.get("enabled", "true") == "true",
    }
    if raw.get("description"):
        interface["description"] = raw["description"]
    addresses = _as_list((raw.get("ipv4") or {}).get("address"))
    if addresses:
        interface["ipv4-address"] = addresses[0].get("ip")
        if addresses[0].get("netmask"):
            interface["netmask"] = addresses[0]["netmask"]
    return interface


def parse_config(xml_text):
    """Return {"l1-audit-baseline:device": {...}} from an <rpc-reply>."""
    document = xmltodict.parse(xml_text, postprocessor=_strip_prefix)
    data = (document.get("rpc-reply") or {}).get("data")
    if not data:
        raise ValueError("The reply has no <data> section; nothing to audit.")

    native = data.get("native") or {}
    device = {}
    if native.get("hostname"):
        device["hostname"] = native["hostname"]

    domain = ((native.get("ip") or {}).get("domain") or {}).get("name")
    if domain:
        device["domain-name"] = domain

    motd = (native.get("banner") or {}).get("motd")
    if isinstance(motd, dict):
        motd = motd.get("banner")
    if motd:
        device["banner-motd"] = motd

    servers = sorted(set(_find_all(native.get("ntp"), "ip-address")))
    if servers:
        device["ntp-server"] = servers

    interfaces = _as_list((data.get("interfaces") or {}).get("interface"))
    device["interface"] = [_parse_interface(item) for item in interfaces]
    return {ROOT: device}
