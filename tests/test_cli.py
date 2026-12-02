import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "src.logsentinel.main", *args, "--year", "2026",],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_help():
    result = run_cli("--help")

    assert result.returncode == 0
    assert "--input" in result.stdout


def test_valid_file():
    result = run_cli("--input", "data/security.log")

    assert result.returncode == 0
    assert "Detected alerts:" in result.stdout


def test_missing_file():
    result = run_cli("--input", "data/does_not_exist.log")

    assert result.returncode == 2
    assert "Log file not found" in result.stderr


def test_directory_instead_of_file():
    result = run_cli("--input", "data/")

    assert result.returncode == 2
    assert "Path is not a file" in result.stderr

def test_cli_rejects_invalid_year():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.logsentinel.main",
            "--year",
            "99999",
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "--year must be between 1 and 9999" in result.stderr

def test_cli_accepts_custom_year(tmp_path):
    log_file = tmp_path / "auth.log"

    log_file.write_text(
        "Sep 08 18:00:00 server sshd[1234]: "
        "Failed password for root from 192.168.1.10 port 22 ssh2\n"
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.logsentinel.main",
            "--input",
            str(log_file),
            "--year",
            "2026",
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "Detected alerts:" in result.stdout

def test_cli_requires_year():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.logsentinel.main",
            "--input",
            "data/security.log",
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "the following arguments are required: --year" in result.stderr

def test_cli_hides_metrics_by_default():
    result = run_cli("--input", "data/security.log")

    assert result.returncode == 0
    assert "Detected alerts:" in result.stdout
    assert "Prometheus metrics:" not in result.stdout
    assert "logsentinel_events_processed" not in result.stdout


def test_cli_shows_metrics():
    result = run_cli(
        "--input", "data/security.log",
        "--show-metrics",
    )

    assert result.returncode == 0
    assert "Prometheus metrics:" in result.stdout
    assert "logsentinel_events_processed 15.0" in result.stdout
    assert "logsentinel_failed_logins 13.0" in result.stdout
    assert "logsentinel_successful_logins 2.0" in result.stdout
    assert "logsentinel_alerts_generated 2.0" in result.stdout
    assert 'logsentinel_alerts_by_rule{rule_id="LS-001"} 1.0' in result.stdout
    assert 'logsentinel_alerts_by_rule{rule_id="LS-002"} 1.0' in result.stdout


def test_cli_processing_duration():
    result = run_cli(
        "--input", "data/security.log",
        "--show-metrics",
    )

    assert result.returncode == 0

    duration_lines = [
        line for line in result.stdout.splitlines()
        if line.startswith(
            "logsentinel_processing_duration_seconds "
        )
    ]

    assert len(duration_lines) == 1

    duration = float(duration_lines[0].split()[1])

    assert 0 <= duration < float("inf")
