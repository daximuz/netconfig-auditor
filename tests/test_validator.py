import unittest

from auditor import validator
from auditor.parser import ROOT
from tests.helpers import load


class YangValidationTests(unittest.TestCase):
    def test_valid_data_passes(self):
        self.assertTrue(validator.validate(load("compliant.xml")))

    def test_bad_ip_address_is_rejected(self):
        data = load("compliant.xml")
        data[ROOT]["interface"][1]["ipv4-address"] = "999.1.1.1"
        with self.assertRaises(validator.ModelError):
            validator.validate(data)

    def test_missing_hostname_is_rejected(self):
        data = load("compliant.xml")
        del data[ROOT]["hostname"]
        with self.assertRaises(validator.ModelError):
            validator.validate(data)

    def test_unknown_leaf_is_rejected(self):
        data = load("compliant.xml")
        data[ROOT]["colour"] = "blue"
        with self.assertRaises(validator.ModelError):
            validator.validate(data)


if __name__ == "__main__":
    unittest.main()
