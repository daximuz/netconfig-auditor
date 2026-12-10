"""NETCONF access to the network device (read-only)."""
import os
from xml.dom import minidom

from ncclient import manager

# Subtree filter: only ask the router for the sections that we audit.
AUDIT_FILTER = """
<filter>
  <native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
    <hostname/>
    <ip><domain/></ip>
    <banner/>
    <ntp/>
  </native>
  <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
</filter>
"""

REQUIRED_SETTINGS = ("DEVICE_HOST", "DEVICE_USERNAME", "DEVICE_PASSWORD")


def device_settings(env=None):
    """Read connection settings from environment variables."""
    env = os.environ if env is None else env
    missing = [name for name in REQUIRED_SETTINGS if not env.get(name)]
    if missing:
        raise ValueError("Missing settings in .env: " + ", ".join(missing))
    return {
        "host": env["DEVICE_HOST"],
        "port": int(env.get("DEVICE_PORT") or 830),
        "username": env["DEVICE_USERNAME"],
        "password": env["DEVICE_PASSWORD"],
        "hostkey_verify": env.get("NETCONF_HOSTKEY_VERIFY", "false").lower() == "true",
    }


def get_running_config(settings, config_filter=AUDIT_FILTER):
    """Return the running-config as an XML string using NETCONF <get-config>.

    Pass config_filter=None to pull the complete running-config.
    """
    with manager.connect(look_for_keys=False, allow_agent=False,
                         timeout=60, **settings) as session:
        if config_filter is None:
            reply = session.get_config(source="running")
        else:
            reply = session.get_config(source="running", filter=config_filter)
        return reply.xml


def pretty_xml(xml_text):
    """Indent XML so that humans can read it."""
    return minidom.parseString(xml_text.encode("utf-8")).toprettyxml(indent="  ")
