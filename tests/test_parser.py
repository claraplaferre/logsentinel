from src.logsentinel.parser import parse_line, load_events

def test_parse_line_accepts_valid_ipv6():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 2001:db8::42 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is not None
    assert event.source_ip == "2001:db8::42"
    assert event.username == "root"
    assert event.success is False

def test_parse_line_rejects_invalid_ipv4():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 999.999.999.999 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_rejects_invalid_timestamp():
    line = (
        "Sep 08 25:99:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_accepts_invalid_user_format():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for invalid user admin "
        "from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is not None
    assert event.username == "admin"
    assert event.source_ip == "192.168.1.10"
    assert event.success is False

def test_load_events_empty_file(tmp_path):
    log_file = tmp_path / "empty.log"
    log_file.write_text("")

    events = load_events(log_file, reference_year=2026)

    assert events == []


def test_load_events_skips_malformed_lines(tmp_path):
    log_file = tmp_path / "mixed.log"

    log_file.write_text(
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2\n"
        "THIS IS NOT A VALID LOG\n"
        "Sep 08 18:00:05 server sshd[1234]: "
        "Failed password for admin from 192.168.1.10 port 22 ssh2\n"
    )

    events = load_events(log_file, reference_year=2026)

    assert len(events) == 2
    assert events[0].username == "root"
    assert events[1].username == "admin"

def test_parse_line_assigns_reference_year():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is not None
    assert event.timestamp.year == 2026

def test_parse_line_accepts_custom_reference_year():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is not None
    assert event.timestamp.year == 2026

def test_load_events_accepts_custom_reference_year(tmp_path):
    log_file = tmp_path / "auth.log"

    log_file.write_text(
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2\n"
    )

    events = load_events(log_file, reference_year=2026)

    assert len(events) == 1
    assert events[0].timestamp.year == 2026

def test_parse_line_rejects_unexpected_username_tokens():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root extra from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_handles_from_in_hostname():
    line = (
        "Sep 08 18:00:00 from sshd[1234]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is not None
    assert event.username == "root"
    assert event.source_ip == "192.168.1.10"

def test_parse_line_rejects_missing_for_keyword():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password root from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_rejects_missing_port():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_rejects_missing_port_keyword():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 extra data ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_rejects_invalid_port():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port ABC ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_rejects_out_of_range_port():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port 70000 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_rejects_negative_port():
    line = (
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port -22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_rejects_non_sshd_service():
    line = (
        "Sep 08 18:00:00 server other-service[1234]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_rejects_invalid_sshd_pid():
    line = (
        "Sep 08 18:00:00 server sshd[ABC]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None

def test_parse_line_normalizes_ipv6():
    line = (
        "Sep 08 18:03:45 server sshd[1210]: "
        "Failed password for admin from "
        "2001:0db8:0000:0000:0000:0000:0000:0001 "
        "port 44211 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is not None
    assert event.source_ip == "2001:db8::1"


def test_parse_line_preserves_ipv4():
    line = (
        "Sep 08 18:03:45 server sshd[1210]: "
        "Failed password for admin from "
        "203.0.113.42 port 44211 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is not None
    assert event.source_ip == "203.0.113.42"


def test_parse_line_rejects_scoped_ipv6():
    line = (
        "Sep 08 18:03:45 server sshd[1210]: "
        "Failed password for admin from "
        "fe80::1%eth0 port 44211 ssh2"
    )

    event = parse_line(line, reference_year=2026)

    assert event is None
