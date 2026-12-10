"""Integration tests: parser, YANG validator, comparator and CLI together."""
import contextlib
import io
import unittest
from unittest import mock

import audit
from tests.helpers import SAMPLES

ENV = {"WEBEX_BOT_TOKEN": "TOKEN", "WEBEX_ROOM_ID": "ROOM"}


def run(sample, *extra):
    args = ["--offline", str(SAMPLES / sample),
            "--baseline", str(SAMPLES / "baseline.sample.json")] + list(extra)
    with contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()):
        return audit.main(args)


@mock.patch.dict("os.environ", ENV)
@mock.patch("audit.load_dotenv")
@mock.patch("audit.webex.send_message", return_value=200)
class AuditFlowTests(unittest.TestCase):
    def test_compliant_device_sends_no_alert(self, send, _env):
        self.assertEqual(run("compliant.xml"), 0)
        send.assert_not_called()

    def test_drifted_device_sends_one_alert(self, send, _env):
        self.assertEqual(run("drifted.xml"), 1)
        send.assert_called_once()
        self.assertIn("Loopback99", send.call_args[0][2])

    def test_missing_file_returns_error_code(self, send, _env):
        self.assertEqual(run("does-not-exist.xml"), 2)
        send.assert_not_called()


if __name__ == "__main__":
    unittest.main()
