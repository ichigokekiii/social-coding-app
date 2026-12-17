import io
import unittest
from contextlib import redirect_stderr
from unittest.mock import MagicMock, patch

import requests

import notifier


class MessageTests(unittest.TestCase):
    def test_success_message_names_author_and_passed(self):
        m = notifier.build_message("Luis", "SUCCESS", "7", "origin/main", "http://j/7/")
        for s in ("Luis", "PASSED", "#7", "origin/main", "http://j/7/", "✅"):
            self.assertIn(s, m)

    def test_failure_message_says_failed(self):
        m = notifier.build_message("Luis", "FAILURE", "8", "main", "http://j/8/")
        self.assertIn("FAILED", m)
        self.assertIn("❌", m)
        self.assertIn("#8", m)


class SendTests(unittest.TestCase):
    def test_send_posts_to_webex(self):
        session = MagicMock()
        session.post.return_value.status_code = 200
        code = notifier.send_webex_message("hi", "tok", "room1", session=session)
        self.assertEqual(code, 200)
        args, kwargs = session.post.call_args
        self.assertEqual(args[0], "https://webexapis.com/v1/messages")
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer tok")
        self.assertEqual(kwargs["json"], {"roomId": "room1", "markdown": "hi"})
        self.assertEqual(kwargs["timeout"], 10)

    def test_send_rejects_missing_token(self):
        with self.assertRaises(ValueError):
            notifier.send_webex_message("hi", "", "room1")


class MainTests(unittest.TestCase):
    def test_main_without_env_returns_0(self):
        err = io.StringIO()
        with redirect_stderr(err):
            rc = notifier.main(["SUCCESS"], env={}, author="Luis")
        self.assertEqual(rc, 0)
        self.assertIn("WEBEX_TOKEN", err.getvalue())

    def test_main_survives_network_error(self):
        env = {"WEBEX_TOKEN": "t", "WEBEX_ROOM": "r"}
        with patch("notifier.requests.post", side_effect=requests.ConnectionError("down")):
            with redirect_stderr(io.StringIO()):
                self.assertEqual(notifier.main(["FAILURE"], env=env, author="Luis"), 0)

    def test_main_survives_unexpected_error(self):
        env = {"WEBEX_TOKEN": "t", "WEBEX_ROOM": "r"}
        with patch("notifier.requests.post", side_effect=RuntimeError("boom")):
            with redirect_stderr(io.StringIO()):
                self.assertEqual(notifier.main(["FAILURE"], env=env, author="Luis"), 0)

    def test_main_announces_given_author(self):
        env = {"WEBEX_TOKEN": "t", "WEBEX_ROOM": "r", "BUILD_NUMBER": "3"}
        with patch("notifier.requests.post") as post:
            post.return_value.status_code = 200
            self.assertEqual(notifier.main(["SUCCESS"], env=env, author="Luis"), 0)
        self.assertIn("Luis", post.call_args.kwargs["json"]["markdown"])


if __name__ == "__main__":
    unittest.main()
