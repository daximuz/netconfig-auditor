#!/usr/bin/env python3
"""Command-line entry point of the Network Configuration Auditor.

Exit codes: 0 = compliant, 1 = discrepancies found, 2 = error.
"""
import argparse
import json
import os
import sys
from pathlib import Path
from xml.parsers.expat import ExpatError

import requests
from dotenv import load_dotenv
from ncclient import NCClientError

from auditor import comparator, netconf_client, parser, report, validator, webex

ROOT_DIR = Path(__file__).resolve().parent


def parse_args(argv=None):
    cli = argparse.ArgumentParser(description="NETCONF running-config auditor")
    cli.add_argument("--baseline", default=str(ROOT_DIR / "baseline" / "baseline.json"),
                     help="standard configuration file (JSON)")
    cli.add_argument("--offline", metavar="XML",
                     help="audit a saved NETCONF reply instead of a live device")
    cli.add_argument("--init-baseline", action="store_true",
                     help="save the current device settings as the standard")
    cli.add_argument("--show-full", action="store_true",
                     help="print the complete running-config and save it to output/")
    cli.add_argument("--no-alert", action="store_true", help="do not send to Webex")
    cli.add_argument("--list-rooms", action="store_true",
                     help="list Webex rooms that the bot belongs to")
    return cli.parse_args(argv)


def run(args):
    token = os.environ.get("WEBEX_BOT_TOKEN")
    room_id = os.environ.get("WEBEX_ROOM_ID")

    if args.list_rooms:
        if not token:
            raise ValueError("Set WEBEX_BOT_TOKEN in .env first.")
        for room in webex.list_rooms(token):
            print("{}\n    {}".format(room["title"], room["id"]))
        return 0

    # 1. Pull the running-config
    if args.offline:
        host = "offline file"
        xml_text = Path(args.offline).read_text(encoding="utf-8")
    else:
        settings = netconf_client.device_settings()
        host = settings["host"]
        print("Connecting to {}:{} with NETCONF...".format(host, settings["port"]))
        if args.show_full:
            full = netconf_client.pretty_xml(
                netconf_client.get_running_config(settings, config_filter=None))
            print(full)
            output = ROOT_DIR / "output"
            output.mkdir(exist_ok=True)
            (output / "running-config.xml").write_text(full, encoding="utf-8")
        xml_text = netconf_client.get_running_config(settings)

    # 2. Parse it and check it against the YANG model
    actual = parser.parse_config(xml_text)
    validator.validate(actual)
    report.show_config(actual)

    baseline_path = Path(args.baseline)
    if args.init_baseline:
        baseline_path.parent.mkdir(parents=True, exist_ok=True)
        baseline_path.write_text(json.dumps(actual, indent=2) + "\n", encoding="utf-8")
        print("Baseline saved to {}".format(baseline_path))
        return 0

    if not baseline_path.exists():
        raise ValueError("No baseline yet. Run: python audit.py --init-baseline")
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    validator.validate(baseline)
    print("YANG validation passed for the baseline and the running-config.")

    # 3. Compare
    findings = comparator.compare(baseline, actual)
    report.show_findings(findings)
    if not findings:
        return 0

    # 4. Alert Level 1 Support
    if args.no_alert:
        print("Webex alert skipped (--no-alert).")
    elif not (token and room_id):
        print("Webex alert NOT sent: set WEBEX_BOT_TOKEN and WEBEX_ROOM_ID in .env.")
        return 2
    else:
        hostname = actual[parser.ROOT].get("hostname", "unknown")
        status = webex.send_message(
            token, room_id, webex.build_alert(hostname, host, findings))
        print("Webex alert sent to Level 1 Support (HTTP {}).".format(status))
    return 1


def main(argv=None):
    load_dotenv(ROOT_DIR / ".env")
    try:
        return run(parse_args(argv))
    except NCClientError as error:  # login, SSH, timeout or NETCONF RPC
        return _fail("NETCONF", error)
    except requests.RequestException as error:  # Webex REST API
        return _fail("Webex", error)
    except ExpatError as error:  # reply or sample is not valid XML
        return _fail("XML", error)
    except (OSError, ValueError) as error:  # files, network, settings, YANG
        return _fail("Input", error)


def _fail(area, error):
    """Show one clear line instead of a traceback."""
    print("{} ERROR ({}): {}".format(area, type(error).__name__, error),
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
