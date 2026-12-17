"""Tests for validators.py (no network, no mocks)."""
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

import validators


class ValidateLocationsTests(unittest.TestCase):
    def test_strips_spaces(self):
        self.assertEqual(validators.validate_locations("  Manila ", " Makati"),
                         ("Manila", "Makati"))

    def test_empty_origin_rejected(self):
        with self.assertRaisesRegex(ValueError, "Origin is required"):
            validators.validate_locations("", "Makati")

    def test_empty_destination_rejected(self):
        with self.assertRaisesRegex(ValueError, "Destination is required"):
            validators.validate_locations("Manila", "   ")

    def test_same_place_rejected(self):
        with self.assertRaisesRegex(ValueError, "must be different"):
            validators.validate_locations("Manila", "manila")


class ValidateIpTests(unittest.TestCase):
    def test_ipv4_ok(self):
        self.assertEqual(validators.validate_ip("8.8.8.8"), "8.8.8.8")

    def test_ipv6_ok(self):
        self.assertEqual(validators.validate_ip("2001:4860:4860::8888"),
                         "2001:4860:4860::8888")

    def test_blank_ip_means_own(self):
        self.assertEqual(validators.validate_ip(""), "")

    def test_bad_ip_rejected(self):
        with self.assertRaises(ValueError):
            validators.validate_ip("999.1.1.1")


class MainTests(unittest.TestCase):
    def test_main_returns_1_on_bad_input(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = validators.main(["ip", "999.1.1.1"])
        self.assertEqual(code, 1)
        self.assertIn("Error:", err.getvalue())

    def test_main_ok(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = validators.main(["route", " Manila", "Makati "])
        self.assertEqual(code, 0)
        self.assertIn("OK:", out.getvalue())

    def test_main_usage(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(validators.main([]), 1)


if __name__ == "__main__":
    unittest.main()
