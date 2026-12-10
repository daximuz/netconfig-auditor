import unittest

from auditor import parser
from auditor.parser import ROOT
from tests.helpers import load


class ParserTests(unittest.TestCase):
    def test_reads_system_settings(self):
        device = load("compliant.xml")[ROOT]
        self.assertEqual(device["hostname"], "CSR1kv")
        self.assertEqual(device["domain-name"], "example.netacad.com")
        self.assertEqual(device["ntp-server"], ["192.168.56.1"])

    def test_reads_interfaces(self):
        interfaces = load("compliant.xml")[ROOT]["interface"]
        self.assertEqual([i["name"] for i in interfaces],
                         ["GigabitEthernet1", "Loopback0"])
        self.assertEqual(interfaces[1]["ipv4-address"], "10.0.0.1")
        self.assertTrue(interfaces[1]["enabled"])

    def test_rejects_empty_reply(self):
        with self.assertRaises(ValueError):
            parser.parse_config(
                '<rpc-reply xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">'
                "<data/></rpc-reply>")


if __name__ == "__main__":
    unittest.main()
