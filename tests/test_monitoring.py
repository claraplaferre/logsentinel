import sys
from unittest.mock import patch
from urllib.error import URLError

import pytest

from src.logsentinel.main import main


def test_cli_handles_pushgateway_failure(capsys):
    with patch.object(
        sys,
        "argv",
        [
            "logsentinel",
            "--year", "2026",
            "--input", "data/security.log",
            "--pushgateway", "http://localhost:9091",
        ],
    ):
        with patch(
            "src.logsentinel.main.publish_metrics",
            side_effect=URLError("Connection refused"),
        ):
            with pytest.raises(SystemExit) as exc:
                main()

    assert exc.value.code == 1

    captured = capsys.readouterr()

    assert "Error publishing metrics to Pushgateway" in captured.err
    assert "Connection refused" in captured.err
    assert "Metrics published to Pushgateway." not in captured.out
    assert "Total events: 15" in captured.out

def test_cli_publishes_failed_execution_status(capsys):
    gateway = "http://localhost:9091"

    with patch.object(
        sys,
        "argv",
        [
            "logsentinel",
            "--year", "2026",
            "--input", "data/nonexistent.log",
            "--pushgateway", gateway,
        ],
    ):
        with patch(
            "src.logsentinel.main.publish_failure_metrics"
        ) as mock_failure:
            with patch(
                "src.logsentinel.main.publish_metrics"
            ) as mock_success:
                with pytest.raises(SystemExit) as exc:
                    main()

    assert exc.value.code == 2

    mock_failure.assert_called_once()
    mock_success.assert_not_called()

    registry, published_gateway = mock_failure.call_args.args

    assert published_gateway == gateway

    assert registry.get_sample_value(
        "logsentinel_last_run_success"
    ) == 0.0

    assert registry.get_sample_value(
        "logsentinel_last_success_timestamp_seconds"
    ) is None

    assert registry.get_sample_value(
        "logsentinel_events_processed"
    ) is None

    captured = capsys.readouterr()
    assert "Log file not found" in captured.err

def test_cli_handles_failure_status_publication_error(capsys):
    with patch.object(
        sys,
        "argv",
        [
            "logsentinel",
            "--year", "2026",
            "--input", "data/nonexistent.log",
            "--pushgateway", "http://localhost:9091",
        ],
    ):
        with patch(
            "src.logsentinel.main.publish_failure_metrics",
            side_effect=URLError("Connection refused"),
        ) as mock_failure:
            with pytest.raises(SystemExit) as exc:
                main()

    assert exc.value.code == 2

    mock_failure.assert_called_once()

    captured = capsys.readouterr()

    assert "Error publishing failure status to Pushgateway" in captured.err
    assert "Connection refused" in captured.err
    assert "Log file not found" in captured.err

def test_cli_reports_unexpected_analysis_failure():
    gateway = "http://localhost:9091"

    with patch.object(
        sys,
        "argv",
        [
            "logsentinel",
            "--year", "2026",
            "--input", "data/security.log",
            "--pushgateway", gateway,
        ],
    ):
        with patch(
            "src.logsentinel.main.detect_multi_account_targeting",
            side_effect=RuntimeError("Unexpected detection failure"),
        ):
            with patch(
                "src.logsentinel.main.publish_failure_metrics"
            ) as mock_failure:
                with patch(
                    "src.logsentinel.main.publish_metrics"
                ) as mock_success:
                    with pytest.raises(
                        RuntimeError,
                        match="Unexpected detection failure",
                    ):
                        main()

    mock_failure.assert_called_once()
    mock_success.assert_not_called()

    registry, published_gateway = mock_failure.call_args.args

    assert published_gateway == gateway

    assert registry.get_sample_value(
        "logsentinel_last_run_success"
    ) == 0.0

    assert registry.get_sample_value(
        "logsentinel_last_success_timestamp_seconds"
    ) is None
