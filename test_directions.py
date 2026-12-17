"""Tests for directions.py. The MapQuest API is mocked."""
import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import MagicMock, patch

import directions
from api_client import ApiError


def fake_response(payload, status=200):
    response = MagicMock()
    response.status_code = status
    response.json.return_value = payload
    return response


def two_leg_route():
    return {"route": {"legs": [
        {"maneuvers": [{"narrative": "Head north"}, {"narrative": "Turn left"}]},
        {"maneuvers": [{"narrative": "Arrive"}]},
    ]}}


class GetDirectionsTests(unittest.TestCase):
    @patch("requests.get")
    def test_returns_narratives_in_order(self, mock_get):
        mock_get.return_value = fake_response(two_leg_route())
        self.assertEqual(directions.get_directions("A", "B"),
                         ["Head north", "Turn left", "Arrive"])

    @patch.dict(os.environ, {"MAPQUEST_KEY": "abc"})
    @patch("requests.get")
    def test_sends_key_from_env(self, mock_get):
        mock_get.return_value = fake_response(two_leg_route())
        directions.get_directions("A", "B")
        kwargs = mock_get.call_args.kwargs
        self.assertEqual(kwargs["params"]["key"], "abc")
        self.assertEqual(kwargs["timeout"], 10)

    @patch("requests.get")
    def test_missing_legs_raises(self, mock_get):
        mock_get.return_value = fake_response({"route": {}})
        with self.assertRaises(ApiError):
            directions.get_directions("A", "B")

    @patch("requests.get")
    def test_bad_statuscode_raises(self, mock_get):
        mock_get.return_value = fake_response(
            {"info": {"statuscode": 402}, "route": {}})
        with self.assertRaises(ApiError):
            directions.get_directions("A", "B")


class MainTests(unittest.TestCase):
    @patch("directions.get_directions", return_value=["A", "B"])
    def test_main_prints_numbered_steps(self, _mock):
        out = io.StringIO()
        with redirect_stdout(out):
            code = directions.main(["X", "Y"])
        self.assertEqual(code, 0)
        self.assertIn("Directions: X -> Y", out.getvalue())
        self.assertIn("1. A", out.getvalue())
        self.assertIn("2. B", out.getvalue())

    @patch("directions.get_directions", side_effect=ApiError("boom"))
    def test_main_api_error_returns_1(self, _mock):
        err = io.StringIO()
        with redirect_stderr(err):
            code = directions.main(["X", "Y"])
        self.assertEqual(code, 1)
        self.assertIn("Error: boom", err.getvalue())

    def test_main_wrong_arg_count_returns_1(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(directions.main(["only-one"]), 1)
        self.assertIn("usage", err.getvalue())


if __name__ == "__main__":
    unittest.main()
