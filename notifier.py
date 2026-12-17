"""Post the Jenkins build result to a Webex room.

Usage: python notifier.py SUCCESS|FAILURE
Env: WEBEX_TOKEN, WEBEX_ROOM, BUILD_NUMBER, GIT_BRANCH, BUILD_URL
Always exits 0 so a Webex problem never changes the build result.
"""
import os
import subprocess
import sys

import requests

WEBEX_URL = "https://webexapis.com/v1/messages"


def build_message(author, status, build_number, branch, build_url):
    if status == "SUCCESS":
        head = "✅ Build PASSED"
    else:
        head = "❌ Build FAILED"
    return (f"{head}: commit by **{author}** on `{branch}` "
            f"(build #{build_number}). {build_url}")


def send_webex_message(text, token, room_id, session=requests):
    if not token or not room_id:
        raise ValueError("token and room_id are required")
    resp = session.post(
        WEBEX_URL,
        headers={"Authorization": f"Bearer {token}"},
        json={"roomId": room_id, "markdown": text},
        timeout=10,
    )
    return resp.status_code


def get_commit_author():
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%an"],
                             capture_output=True, text=True, check=True, timeout=10)
        return out.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def main(argv, env=None, author=None):
    env = os.environ if env is None else env
    try:
        status = argv[0] if argv else "FAILURE"
        token, room = env.get("WEBEX_TOKEN", ""), env.get("WEBEX_ROOM", "")
        if not token or not room:
            print("notifier: WEBEX_TOKEN and WEBEX_ROOM must be set; skipping.",
                  file=sys.stderr)
            return 0
        if author is None:
            author = get_commit_author()
        text = build_message(author, status, env.get("BUILD_NUMBER", "?"),
                             env.get("GIT_BRANCH", "unknown"), env.get("BUILD_URL", ""))
        code = send_webex_message(text, token, room)
        if code >= 400:
            print(f"notifier: Webex returned HTTP {code}", file=sys.stderr)
    except (requests.RequestException, ValueError) as exc:
        print(f"notifier: could not send message: {exc}", file=sys.stderr)
    except Exception as exc:  # never let the notifier fail the build
        print(f"notifier: unexpected error: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
