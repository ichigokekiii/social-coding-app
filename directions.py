"""Turn-by-turn directions from the MapQuest Directions API."""
import os
import sys

import requests

from api_client import MAPQUEST_URL, ApiError, _get_json


def get_directions(origin, destination, unit="m", session=requests):
    """Return the list of maneuver narratives for a route, in order."""
    params = {"key": os.environ.get("MAPQUEST_KEY", ""),
              "from": origin, "to": destination, "unit": unit}
    data = _get_json(session, MAPQUEST_URL, params=params)
    info = data.get("info") or {}
    status = info.get("statuscode", 0)
    if status != 0:
        messages = info.get("messages") or []
        raise ApiError(f"MapQuest error {status}: {'; '.join(messages) or 'no route found'}")
    legs = (data.get("route") or {}).get("legs")
    steps = [m["narrative"] for leg in legs or []
             for m in leg.get("maneuvers") or [] if "narrative" in m]
    if not steps:
        raise ApiError("No directions found")
    return steps


def main(argv):
    """Command line entry point. Returns the exit code."""
    if len(argv) != 2:
        print('usage: python directions.py "<from>" "<to>"', file=sys.stderr)
        return 1
    try:
        steps = get_directions(argv[0], argv[1])
    except (ApiError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Directions: {argv[0]} -> {argv[1]}")
    for number, narrative in enumerate(steps, 1):
        print(f"{number}. {narrative}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
