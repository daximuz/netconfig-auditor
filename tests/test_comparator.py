import unittest

from auditor import comparator
from tests.helpers import load


class ComparatorTests(unittest.TestCase):
    def test_same_config_has_no_findings(self):
        self.assertEqual(
            comparator.compare(load("compliant.xml"), load("compliant.xml")), [])

    def test_drift_is_detected(self):
        findings = comparator.compare(load("compliant.xml"), load("drifted.xml"))
        self.assertEqual({f.item for f in findings},
                         {"hostname", "Loopback0 enabled", "interface Loopback99"})

    def test_shutdown_interface_is_critical(self):
        findings = comparator.compare(load("compliant.xml"), load("drifted.xml"))
        severity = {f.item: f.severity for f in findings}
        self.assertEqual(severity["Loopback0 enabled"], comparator.CRITICAL)
        self.assertEqual(severity["hostname"], comparator.WARNING)

    def test_removed_interface_is_detected(self):
        findings = comparator.compare(load("drifted.xml"), load("compliant.xml"))
        self.assertIn("interface Loopback99", [f.item for f in findings])


if __name__ == "__main__":
    unittest.main()
