import unittest
from unittest import mock

from auditor import netconf_client

ENV = {"DEVICE_HOST": "192.0.2.1", "DEVICE_USERNAME": "u", "DEVICE_PASSWORD": "p"}


class NetconfClientTests(unittest.TestCase):
    def test_default_port_is_830(self):
        self.assertEqual(netconf_client.device_settings(ENV)["port"], 830)

    def test_missing_settings_are_reported(self):
        with self.assertRaises(ValueError):
            netconf_client.device_settings({})

    @mock.patch("auditor.netconf_client.manager.connect")
    def test_reads_only_the_running_datastore(self, connect):
        session = connect.return_value.__enter__.return_value
        session.get_config.return_value.xml = "<rpc-reply/>"
        result = netconf_client.get_running_config(netconf_client.device_settings(ENV))
        self.assertEqual(result, "<rpc-reply/>")
        self.assertEqual(session.get_config.call_args[1]["source"], "running")
        session.edit_config.assert_not_called()


if __name__ == "__main__":
    unittest.main()
