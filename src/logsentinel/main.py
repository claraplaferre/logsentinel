import argparse
import psycopg

from .database import (
    DatabaseConfig,
    DatabaseConfigurationError,
    persist_run,
)
import time
import sys
from pathlib import Path

from prometheus_client import generate_latest

from .detection import (
    detect_multi_account_targeting,
    detect_repeated_failures,
)
from .metrics import build_metrics, build_status_metrics
from .parser import load_events
from .reporting import build_report
from .publisher import (
    publish_metrics,
    publish_failure_metrics,
)

def report_execution_failure(gateway: str | None) -> None:
    if not gateway:
        return

    registry = build_status_metrics(success=False)

    try:
        publish_failure_metrics(registry, gateway)
    except OSError as exc:
        print(
            f"Error publishing failure status to Pushgateway: {exc}",
            file=sys.stderr,
        )

def main() -> None:
    parser = argparse.ArgumentParser(
        description="LogSentinel - Security Log Analysis Tool"
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/security.log"),
        help="Path to the security log file",
    )
    parser.add_argument(
        "--year",
        type=int,
        required=True,
        help="Reference year for SSH log timestamps (required)",
    )
    parser.add_argument(
        "--show-metrics",
        action="store_true",
        help="Display Prometheus metrics in the terminal",
    )
    parser.add_argument(
        "--pushgateway",
        type=str,
        default=None,
        help="Pushgateway endpoint for publishing Prometheus metrics",
    )
    parser.add_argument(
        "--database",
        action="store_true",
        help="Persist execution results in PostgreSQL",
    )
    args = parser.parse_args()

    if not 1 <= args.year <= 9999:
        report_execution_failure(args.pushgateway)
        parser.error("--year must be between 1 and 9999")

    log_path = args.input

    if not log_path.exists():
        report_execution_failure(args.pushgateway)
        parser.error(f"Log file not found: {log_path}")

    if not log_path.is_file():
        report_execution_failure(args.pushgateway)
        parser.error(f"Path is not a file: {log_path}")

    start_time = time.perf_counter()

    try:
        events = load_events(log_path, reference_year=args.year)
    except OSError as exc:
        report_execution_failure(args.pushgateway)
        parser.error(f"Cannot read log file '{log_path}': {exc}")

    try:
        alerts = [
            *detect_multi_account_targeting(events),
            *detect_repeated_failures(events),
        ]

        print("\nDetected alerts:")
        for alert in alerts:
            print(alert)

        build_report(events)

    except Exception:
        report_execution_failure(args.pushgateway)
        raise
    duration_seconds = time.perf_counter() - start_time
    if args.database:
        try:
            config = DatabaseConfig.from_env()

            run_id = persist_run(
                config,
                events,
                alerts,
                duration_seconds,
            )

        except DatabaseConfigurationError as exc:
            print(
                f"Database configuration error: {exc}",
                file=sys.stderr,
            )
            report_execution_failure(args.pushgateway)
            raise SystemExit(1) from None

        except psycopg.Error:
            print(
                "Database persistence failed.",
                file=sys.stderr,
            )
            report_execution_failure(args.pushgateway)
            raise SystemExit(1) from None

        print(
            f"\nExecution stored in PostgreSQL "
            f"(run_id={run_id})."
        )
    registry = build_metrics(
        events,
        alerts,
        duration_seconds,
    )


    build_status_metrics(
        success=True,
        success_timestamp=time.time(),
        registry=registry,
    )

    if args.show_metrics:
        print("\nPrometheus metrics:")
        print(generate_latest(registry).decode("utf-8"))

    if args.pushgateway:
        try:
            publish_metrics(registry, args.pushgateway)
        except OSError as exc:
            print(
                f"\nError publishing metrics to Pushgateway: {exc}",
                file=sys.stderr,
            )
            raise SystemExit(1) from None

        print("\nMetrics published to Pushgateway.")

if __name__ == "__main__":
    main()
