"""Send alerts to Level 1 Support Engineers through the Webex REST API."""
import time

import requests

API = "https://webexapis.com/v1"
MAX_LINES = 20  # keeps the message under the Webex size limit


def build_alert(hostname, host, findings):
    """Create the Markdown text of the alert."""
    critical = sum(1 for f in findings if f.severity == "CRITICAL")
    lines = [
        "## 🚨 Configuration discrepancy detected",
        "**Device:** {} ({})".format(hostname, host),
        "**Findings:** {} total, {} critical".format(len(findings), critical),
        "",
    ]
    for finding in findings[:MAX_LINES]:
        lines.append("- **{}** `{}` — expected `{}`, found `{}`".format(
            finding.severity, finding.item, finding.expected, finding.actual))
    if len(findings) > MAX_LINES:
        lines.append("- ...and {} more".format(len(findings) - MAX_LINES))
    lines.extend(["", "L1 Support: please verify the change and restore the standard."])
    return "\n".join(lines)


def _headers(token):
    return {"Authorization": "Bearer " + token}


def send_message(token, room_id, markdown):
    """POST a message to a Webex room and return the HTTP status code.

    If Webex answers 429 (rate limit), wait as instructed and retry once.
    Any other HTTP error raises an exception.
    """
    for attempt in (1, 2):
        response = requests.post(
            API + "/messages",
            headers=_headers(token),
            json={"roomId": room_id, "markdown": markdown},
            timeout=15,
        )
        if response.status_code == 429 and attempt == 1:
            time.sleep(int(response.headers.get("Retry-After", 5)))
            continue
        break
    response.raise_for_status()
    return response.status_code


def list_rooms(token):
    """GET the rooms the bot belongs to (used to find WEBEX_ROOM_ID)."""
    response = requests.get(API + "/rooms", headers=_headers(token), timeout=15)
    response.raise_for_status()
    return response.json().get("items", [])
