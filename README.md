# LogSentinel

**Security log analysis · Observability · Reliability engineering**

LogSentinel is a Python-based engineering project that analyses Linux SSH authentication logs, detects suspicious login patterns and makes batch execution and service behaviour observable through metrics, alerts and traces.

Built as a hands-on engineering lab, it combines modular software development, relational data management, secure container execution and operational failure testing.

> Status: functional local prototype, validated incrementally. Not a production-ready SIEM or highly available platform.

[![Application CI](https://github.com/claraplaferre/logsentinel/actions/workflows/tests.yml/badge.svg)](https://github.com/claraplaferre/logsentinel/actions/workflows/tests.yml)
[![Monitoring CI](https://github.com/claraplaferre/logsentinel/actions/workflows/monitoring.yml/badge.svg)](https://github.com/claraplaferre/logsentinel/actions/workflows/monitoring.yml)

## Architecture

```mermaid
flowchart TD
    Logs[SSH authentication logs] --> Batch[Python parser and detection engine]
    Batch --> CLI[CLI report]
    Batch -->|Optional transactional persistence| DB[(PostgreSQL)]
    Batch -->|Optional batch metrics| PG[Pushgateway]
    PG -->|Scraped metrics| Prom[Prometheus]
    Prom --> Graf[Grafana]
    Prom -->|Operational alerts| AM[Alertmanager]
    API[FastAPI read-only service] -->|SELECT| DB
    Client[API client] --> API
    API -->|OpenTelemetry traces| Jaeger[Jaeger]
    Ansible[Ansible playbook] -.->|Deployment| AM
```

The batch application runs independently of the optional infrastructure. Docker provides containerised execution; a local Kubernetes Job has been validated for batch processing and metrics publication. The database, API and monitoring services run separately from that Job.

## Engineering highlights

| Area | Implementation |
| --- | --- |
| Detection | SSH parsing, IPv4/IPv6 validation, sliding-window rules |
| Data integrity | PostgreSQL, parameterised SQL, atomic transactions, constraints and indexes |
| API | Eight GET endpoints, validated filters and pagination, read-only database role |
| Metrics | Eight metric names, bounded labels, Pushgateway, PromQL, provisioned 12-panel Grafana dashboard |
| Tracing | OpenTelemetry instrumentation of FastAPI and Psycopg, Jaeger, selected HTTP query attribute redaction |
| Reliability | Five operational alert rules, inhibition, runbooks and controlled failure/recovery experiments |
| Infrastructure | Docker, local Kubernetes Jobs, scoped Ansible automation for Alertmanager |
| Software quality | pytest, Bandit, Trivy and GitHub Actions |

## Quick start

Only Python and pip are required for standalone execution. Docker, PostgreSQL and monitoring services are optional. Python 3.14 was used locally; CI uses Python 3.11.

```bash
git clone https://github.com/claraplaferre/logsentinel.git
cd logsentinel
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.logsentinel.main --input data/security.log --year 2026
```

Traditional SSH syslog timestamps omit the year, so an explicit reference year is required.

### Sample results

| Measure | Result |
| --- | ---: |
| Authentication events | 15 |
| Failed logins | 13 |
| Successful logins | 2 |
| Failed login rate | 86.67% |
| Detection alerts | 2 |

Both rules trigger for the sample address `203.0.113.42`. These are synthetic sample results, not production traffic or a performance benchmark.

### Detection rules

| Rule | Default threshold | Purpose |
| --- | --- | --- |
| LS-001 | At least 3 distinct usernames from one IP in 60 seconds | Potential password spraying |
| LS-002 | At least 5 failed attempts from one IP in 60 seconds | Potential brute force |

Alerts indicate suspicious patterns, not confirmed compromise. Rules may match overlapping events. Thresholds are configurable in Python code.

### Docker execution

```bash
docker build --pull -t logsentinel:dev .
docker run --rm logsentinel:dev python -m src.logsentinel.main --year 2026
```

To inspect available options or generate metrics without running a monitoring stack:

```bash
python -m src.logsentinel.main --help
python -m src.logsentinel.main --year 2026 --show-metrics
```

## Observability and reliability

### Metrics and dashboards

Short-lived Jobs can finish before Prometheus scrapes them. Pushgateway retains their latest published metrics after completion. Gauges represent batch snapshots rather than cumulative event counters; usernames and IP addresses are excluded from metric labels.

The [provisioned Grafana dashboard](monitoring/grafana/) covers security activity, execution status, processing duration, freshness and scrape availability.

With Pushgateway already running:

```bash
python -m src.logsentinel.main --year 2026 --pushgateway http://127.0.0.1:9091
```

### Alerting and incident response

Prometheus evaluates [five alerting rules](monitoring/prometheus/rules/logsentinel-alerts.yml): execution failure, stale execution, Pushgateway unavailability, missing metrics and high failed-login rate.

Alertmanager inhibits the missing-metrics alert when Pushgateway unavailability is active, reducing redundant symptoms during a dependency outage. The configured receiver is local; external notification delivery is not implemented.

The [operational runbook](monitoring/runbooks/operational-reliability.md) documents diagnostic queries, recovery procedures and proposed service-level objectives. These objectives are design targets, not measured SLA compliance.

### Tracing

Optional OpenTelemetry instrumentation exports FastAPI and PostgreSQL client spans to Jaeger. Controlled database outages were used to inspect failed requests and recovery. Selected HTTP query attributes are sanitised, and SQL parameter capture is disabled. This is not a comprehensive sensitive-data filtering guarantee.

## Data and API

PostgreSQL stores execution records, individual events, alerts and targeted accounts across four related tables. The writer role has SELECT and INSERT permissions; the API uses a separate SELECT-only role.

The [database directory](database/) contains schema, permission and analytical SQL scripts. The [API implementation](src/logsentinel/api/) provides read-only access to runs, events, alerts and statistics, with separate liveness and database readiness checks.

Once the database and API credentials have been configured, the API can be started locally:

```bash
(
  set -a
  source .env.api
  set +a
  python -m uvicorn src.logsentinel.api.main:app --host 127.0.0.1 --port 8000
)
```

Interactive API documentation: `http://127.0.0.1:8000/docs`.

## Validation and security

Latest local application validation: **10 December 2026**.

| Check | Result |
| --- | --- |
| Default pytest suite | 138 passed, 21 skipped (opt-in integration tests) |
| Bandit | 0 findings across 1,099 scanned lines |
| Dependency consistency | No broken requirements |
| Prometheus configuration and rules | Valid; 5 rules, 17 alert assertions |
| Alertmanager configuration | Valid |

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m bandit -r src/
python -m pip check
```

Live database and API integration tests require a dedicated test database and are exercised separately in CI. The application CI also builds the Docker image and enforces a Trivy gate for fixable HIGH/CRITICAL findings. External service images have separately documented residual vulnerabilities.

### Controlled failure experiments

| Scenario | Observed behaviour |
| --- | --- |
| Invalid batch configuration | Job failed; previous successful metrics retained |
| Pushgateway outage | Scrape failure and missing metrics detected; redundant alert inhibited |
| Pushgateway recovery | Metrics republished; missing-metrics alert resolved |
| PostgreSQL outage | API liveness remained available; readiness/data requests failed and recovered |
| Jaeger outage | Sampled API data requests remained available |
| Alertmanager deployment | Ansible deployment and idempotence validation recorded in commit `b161823` |

Container controls include non-root execution, restrictive Kubernetes security contexts, dropped capabilities, read-only root filesystems and disabled automatic Service Account token mounting where configured.

## Observability in Action

### Security and Operational Monitoring

![LogSentinel Grafana Dashboard](docs/images/grafana-dashboard.png)

*Grafana dashboard displaying security events, detection results,
execution status and processing metrics from a controlled test workload.*

### Distributed Tracing

![LogSentinel Jaeger Traces](docs/images/jaeger-traces.png)

*OpenTelemetry traces visualised in Jaeger, showing API request
latency, span counts and errors during controlled reliability tests.*

Additional operational evidence:
- [Prometheus alert evaluation](docs/images/prometheus-alerting.png)
- [Alertmanager alert grouping](docs/images/alertmanager.png)

## Repository guide

| Path | Purpose |
| --- | --- |
| [`src/logsentinel/`](src/logsentinel/) | Application, detection, persistence and API |
| [`tests/`](tests/) | Automated tests |
| [`database/`](database/) | Schema, permissions, SQL and database image |
| [`k8s/`](k8s/) | Local batch Job and ConfigMap |
| [`monitoring/`](monitoring/) | Dashboards, alert rules, tracing image and runbooks |
| [`automation/ansible/`](automation/ansible/) | Alertmanager deployment playbook and dependencies |
| [`.github/workflows/`](.github/workflows/) | Continuous integration |
| [`docs/implementation-notes.md`](docs/implementation-notes.md) | Later implementation and operational notes |
| [`docs/engineering-history.md`](docs/engineering-history.md) | Historical engineering record through PostgreSQL integration |

## Scope and limitations

- File-based SSH ingestion and two heuristic rules; no continuous ingestion or ML detection.
- Local, single-node Kubernetes validation; the complete current stack has not been validated from a clean environment.
- No production API authentication, TLS, high availability or automated disaster recovery.
- Pushgateway metrics are in memory; recovery requires republishing. Prometheus retention is seven days, shorter than the proposed 30-day SLO window.
- External images retain known vulnerabilities. Passing scoped security checks does not establish production readiness.
- CI is not continuous deployment; Ansible automation covers Alertmanager rather than the entire stack.

## Author

Clara Pla Ferré — personal engineering project exploring security, observability and reliable infrastructure.

[GitHub](https://github.com/claraplaferre)
