"""Input validation for locations and IP addresses (runs before any API call)."""
import ipaddress
import sys


def validate_locations(origin, destination):
    """Strip both places; reject empty or identical ones."""
    origin, destination = origin.strip(), destination.strip()
    if not origin:
        raise ValueError("Origin is required")
    if not destination:
        raise ValueError("Destination is required")
    if origin.lower() == destination.lower():
        raise ValueError("Origin and destination must be different")
    return origin, destination


def validate_ip(address):
    """Return a normalized IPv4/IPv6 string; empty means your own IP."""
    if address == "":
        return ""
    try:
        return str(ipaddress.ip_address(address.strip()))
    except ValueError:
        raise ValueError(f"Not a valid IPv4 or IPv6 address: {address}") from None


def main(argv):
    """Command line entry point. Returns the exit code."""
    usage = 'usage: validators.py route "<from>" "<to>" | ip "<addr>"'
    try:
        if len(argv) == 3 and argv[0] == "route":
            origin, destination = validate_locations(argv[1], argv[2])
            print(f"OK: {origin} -> {destination}")
        elif len(argv) == 2 and argv[0] == "ip":
            print(f"OK: {validate_ip(argv[1])}")
        else:
            print(usage, file=sys.stderr)
            return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
