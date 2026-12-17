"""Small CLI client for MapQuest Directions and ipapi.co."""
import os
import sys

import requests

MAPQUEST_URL = "https://www.mapquestapi.com/directions/v2/route"
IPAPI_URL = "https://ipapi.co/{}json/"
TIMEOUT = 10


class ApiError(Exception):
    """Raised when an API call fails for any reason."""


def _get_json(session, url, **kwargs):
    """GET a URL and return its JSON body, or raise ApiError."""
    try:
        response = session.get(url, timeout=TIMEOUT, **kwargs)
    except requests.RequestException as exc:
        raise ApiError(f"Network error contacting {url}: {type(exc).__name__}") from exc
    if response.status_code != 200:
        raise ApiError(f"HTTP {response.status_code} from {url}")
    try:
        return response.json()
    except ValueError as exc:
        raise ApiError(f"Invalid JSON from {url}") from exc


def get_route_info(origin, destination, unit="m", session=requests):
    """Return distance, time and fuel for a MapQuest route (unit m=miles, k=km)."""
    params = {"key": os.environ.get("MAPQUEST_KEY", ""),
              "from": origin, "to": destination, "unit": unit}
    data = _get_json(session, MAPQUEST_URL, params=params)
    status = (data.get("info") or {}).get("statuscode", 0)
    if "route" not in data or status != 0:
        messages = (data.get("info") or {}).get("messages") or []
        raise ApiError(f"MapQuest error {status}: {'; '.join(messages) or 'no route found'}")
    route = data["route"]
    return {"distance": route["distance"],
            "formattedTime": route["formattedTime"],
            "fuelUsed": route.get("fuelUsed"),
            "unit": unit}


def get_ip_location(ip="", session=requests):
    """Return location details for an IP address (empty = your own IP)."""
    data = _get_json(session, IPAPI_URL.format(f"{ip}/" if ip else ""))
    if data.get("error"):
        raise ApiError(f"ipapi.co error: {data.get('reason', 'unknown')}")
    keys = ("ip", "city", "region", "country_name", "latitude", "longitude", "org")
    return {key: data.get(key) for key in keys}


def main(argv):
    """Command line entry point. Returns the exit code."""
    usage = "usage: api_client.py route <from> <to> [--metric] | ip [address]"
    try:
        places = [a for a in argv[1:] if a != "--metric"]
        if argv and argv[0] == "route":
            if len(places) != 2:
                print(usage, file=sys.stderr)
                return 1
            metric = "--metric" in argv
            result = get_route_info(places[0], places[1], "k" if metric else "m")
            label = "km" if metric else "mi"
            print(f"Distance: {result['distance']} {label}")
            print(f"Time: {result['formattedTime']}")
        elif argv and argv[0] == "ip":
            for key, value in get_ip_location(argv[1] if len(argv) > 1 else "").items():
                print(f"{key}: {value}")
        else:
            print(usage, file=sys.stderr)
            return 1
    except ApiError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
