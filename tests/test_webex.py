import unittest
from unittest import mock

from auditor import webex
from auditor.comparator import Finding


class WebexTests(unittest.TestCase):
    def test_alert_text_names_device_and_item(self):
        text = webex.build_alert(
            "R1", "10.0.0.1", [Finding("CRITICAL", "Loopback0 enabled", "True", "False")])
        self.assertIn("R1", text)
        self.assertIn("Loopback0 enabled", text)
        self.assertIn("1 critical", text)

    def test_long_alert_is_shortened(self):
        findings = [Finding("WARNING", "item%d" % n, "a", "b") for n in range(30)]
        self.assertIn("and 10 more", webex.build_alert("R1", "h", findings))

    @mock.patch("auditor.webex.time.sleep")
    @mock.patch("auditor.webex.requests.post")
    def test_rate_limit_is_retried_once(self, post, sleep):
        limited = mock.Mock(status_code=429, headers={"Retry-After": "2"})
        accepted = mock.Mock(status_code=200)
        post.side_effect = [limited, accepted]
        self.assertEqual(webex.send_message("TOKEN", "ROOM", "hello"), 200)
        sleep.assert_called_once_with(2)

    @mock.patch("auditor.webex.requests.post")
    def test_send_message_posts_over_https(self, post):
        webex.send_message("TOKEN", "ROOM", "hello")
        url = post.call_args[0][0]
        options = post.call_args[1]
        self.assertEqual(url, "https://webexapis.com/v1/messages")
        self.assertEqual(options["headers"]["Authorization"], "Bearer TOKEN")
        self.assertEqual(options["json"], {"roomId": "ROOM", "markdown": "hello"})
        post.return_value.raise_for_status.assert_called_once()


if __name__ == "__main__":
    unittest.main()
