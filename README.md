# Automated Network Configuration Auditor

A Python tool that reads a Cisco IOS XE router's running-config with **NETCONF**,
checks it against a standard **YANG** data model, and alerts Level 1 Support
Engineers in **Webex** when the router no longer matches the standard.

IT26210 (DEVASC) capstone project.

## How it works

1. `get-config` pulls the running-config over NETCONF (SSH, port 830).
2. The XML reply is converted to the structure of `yang/l1-audit-baseline.yang`.
3. Both the baseline and the live data are validated against that model.
4. Differences are listed as CRITICAL or WARNING.
5. If any exist, a message is posted to a Webex space over HTTPS.

The tool only reads from the router. It never changes the configuration.

## Requirements

- Python 3.8 or newer
- Cisco IOS XE device with `netconf-yang` enabled (tested design target: CSR1000v)
- A Webex bot token, with the bot added to a space

## Setup

```bash
git clone <this repository URL>
cd <repository folder>
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env      # then edit .env
```

## Usage

| Command | What it does |
|---|---|
| `python audit.py --list-rooms` | Show Webex room IDs for the bot |
| `python audit.py --init-baseline` | Save the current device settings as the standard |
| `python audit.py` | Audit the device and alert on discrepancies |
| `python audit.py --show-full` | Also print and save the complete running-config |
| `python audit.py --no-alert` | Audit without sending to Webex |
| `python audit.py --offline samples/drifted.xml --baseline samples/baseline.sample.json --no-alert` | Try it without a router |

Exit codes: `0` compliant, `1` discrepancies found, `2` error.

## What is audited

Hostname, domain name, MOTD banner, NTP servers, and for every interface:
enabled state, IPv4 address, netmask and description. Missing and unexpected
interfaces are also reported.

## Testing and CI

```bash
python -m unittest discover -s tests -t . -v
```

The `Jenkinsfile` validates the YANG model, runs the unit and integration tests and runs an
offline audit each time a new commit is found on GitHub.

## Project layout

```
audit.py                  command-line entry point
auditor/netconf_client.py NETCONF connection
auditor/parser.py         XML to YANG-shaped data
auditor/validator.py      YANG validation
auditor/comparator.py     difference detection
auditor/webex.py          Webex REST API
auditor/report.py         colored tables
yang/                     YANG data model
baseline/                 your device's standard configuration
samples/                  saved replies used by tests
tests/                    unit and integration tests
```

## Security notes

Credentials are read from `.env`, which Git ignores. SSH host key checking is
off by default for lab use; set `NETCONF_HOSTKEY_VERIFY=true` for real networks.

CHANGE CHANGECHANGE CHANGECHANGE CHANGECHANGE CHANGE

## Team
- Members: 
 Ralph Geralde (Scrum Leader, NETCONF and YANG)
 John Sancho (Webex API, Recorder)
 Jasper Enierga (QA and CI/CD)
