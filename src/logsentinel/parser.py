from datetime import datetime
from ipaddress import ip_address
from pathlib import Path

from .models import SecurityEvent


def parse_line(
    line: str,
    reference_year: int,
) -> SecurityEvent | None:
    parts = line.split()

    if len(parts) < 14:
        return None

    if not parts[4].startswith("sshd[") or not parts[4].endswith("]:"):
        return None

    pid = parts[4][5:-2]

    if not pid.isascii() or not pid.isdigit():
        return None

    if int(pid) <= 0:
        return None

    timestamp = " ".join(parts[0:3])

    try:
        timestamp = datetime.strptime(
            f"{reference_year} {timestamp}",
            "%Y %b %d %H:%M:%S",
        )
    except ValueError:
        return None

    if "Failed password" in line:
        success = False
    elif "Accepted password" in line:
        success = True
    else:
        return None

    try:
        password_index = parts.index("password")
        from_index = parts.index("from", password_index + 1)

        if parts[from_index - 2] == "for":
            username = parts[from_index - 1]

        elif parts[from_index - 4:from_index - 1] == ["for", "invalid", "user"]:
            username = parts[from_index - 1]

        else:
            return None

        source_ip = parts[from_index + 1]

        if parts[from_index + 2] != "port":
            return None

        port = int(parts[from_index + 3])

        if not 1 <= port <= 65535:
            return None

    except (ValueError, IndexError):
        return None    
    try:
        parsed_ip = ip_address(source_ip)

        if getattr(parsed_ip, "scope_id", None) is not None:
            return None

        source_ip = str(parsed_ip)

    except ValueError:
        return None

    return SecurityEvent(
        timestamp=timestamp,
        username=username,
        source_ip=source_ip,
        success=success,
    )


def load_events(
    path: Path,
    reference_year: int,
) -> list[SecurityEvent]:

    events = []

    for line in path.read_text().splitlines():
        event = parse_line(line, reference_year=reference_year)

        if event is not None:
            events.append(event)

    return events
