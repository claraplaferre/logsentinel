> Historical snapshot — 7 December 2026 (PostgreSQL phase). Commands and status below are archival, not current deployment instructions. See the root README and implementation notes for subsequent changes.

# LogSentinel

LogSentinel is a personal Python-based security engineering project for analysing Linux SSH authentication logs, detecting suspicious activity through configurable rule-based detection, and monitoring application behaviour through an integrated observability infrastructure.

The project combines security log analysis, detection engineering, automated testing, DevSecOps practices, container security, Kubernetes orchestration, operational monitoring, and relational data management.

It provides a hands-on environment for exploring secure software development, infrastructure automation, software reliability, and reproducible application execution.

> **Status:** v0.1 — Functional prototype with two detection rules, a command-line interface, 96 locally passing tests with database integration enabled, PostgreSQL persistence, security-focused CI, hardened Docker containers, validated local Kubernetes execution, Prometheus metrics, Pushgateway integration, and an automatically provisioned Grafana dashboard.

---

## Technology Stack

| Area | Technologies |
| --- | --- |
| Programming | Python |
| Relational Database | PostgreSQL 17.12 |
| Database Access | Psycopg 3.3.9, SQL |
| Systems & Networking | Linux, SSH, IPv4, IPv6 |
| Automated Testing | pytest |
| Version Control | Git, GitHub |
| Continuous Integration | GitHub Actions |
| Static Application Security Testing | Bandit |
| Container Vulnerability Scanning | Trivy |
| Containerisation | Docker |
| Container Orchestration | Kubernetes |
| Container Runtime | containerd |
| Metrics Instrumentation | Prometheus Python Client |
| Batch Metrics Publication | Prometheus Pushgateway |
| Monitoring & Time-Series Storage | Prometheus |
| Metrics Query Language | PromQL |
| Data Visualisation | Grafana |
| Configuration Management | YAML, JSON, Kubernetes ConfigMaps |

---

## Current Features

### Security Analysis and Detection

- Parse SSH authentication logs containing successful and failed password attempts.
- Convert valid log entries into structured `SecurityEvent` objects.
- Validate and canonicalise IPv4 and IPv6 source addresses; reject scoped IPv6 addresses.
- Validate SSH service identifiers, process identifiers, usernames, and port numbers.
- Skip malformed or unsupported log entries.
- Group failed authentication attempts by source IP.
- Detect suspicious activity using configurable thresholds and sliding time windows.
- Generate alerts through two detection rules: **LS-001** and **LS-002**.
- Produce summary reports of authentication activity.
- Analyse log files through a command-line interface.

### Software Quality and DevSecOps

- Validate application behaviour through 96 locally passing tests, including database integration tests.
- Perform static application security testing with Bandit.
- Scan Docker images for known vulnerabilities using Trivy.
- Enforce an automated container vulnerability security gate in CI.
- Separate runtime and development dependencies.
- Validate dependency consistency.
- Execute automated tests and security scans through GitHub Actions.

### Containerisation and Kubernetes

- Execute the application in a Docker container.
- Run containers as a dedicated non-root user.
- Execute batch workloads on a local Kubernetes cluster.
- Configure Kubernetes CPU and memory requests and limits.
- Enforce restrictive container runtime security controls.
- Disable automatic Service Account token mounting.
- Externalise application configuration through Kubernetes ConfigMaps.
- Validate configuration failure and recovery.
- Perform manual runtime security validation.

### Monitoring and Observability

- Instrument the application using the Prometheus Python Client.
- Generate application-level security and operational metrics.
- Publish batch execution metrics through Prometheus Pushgateway.
- Collect metrics through Prometheus.
- Query and aggregate metrics using PromQL.
- Visualise security activity and application health through Grafana.
- Monitor processing duration and execution status.
- Track the time since the last successful execution.
- Monitor Prometheus and Pushgateway scrape availability.
- Preserve previous successful execution metrics during supported application failure scenarios.
- Validate monitoring infrastructure failure and recovery.
- Automatically provision Grafana dashboards and data sources.
- Integrate Kubernetes batch execution with the monitoring infrastructure.

---

### Relational Data Management

- Optionally persist execution records, security events, alerts and targeted accounts in PostgreSQL.
- Use parameterised SQL, atomic transactions and relational integrity constraints.
- Analyse historical execution data through SQL joins and aggregations.
- Separate administrator and application roles and use SCRAM-SHA-256 authentication.
- Validate database behaviour in a dedicated test database.

---

## Detection Rules

### LS-001 — Multi-Account Targeting

Detects failed SSH authentication attempts targeting multiple unique user accounts from the same source IP within a configurable time window.

This rule identifies activity consistent with potential password spraying behaviour.

**Default configuration:**

- Minimum unique users: **3**
- Time window: **60 seconds**

**Example:**

```text
10:00:00  203.0.113.42  admin  FAILED
10:00:10  203.0.113.42  root   FAILED
10:00:20  203.0.113.42  guest  FAILED
```

This activity meets the default LS-001 detection threshold.

### LS-002 — Repeated Failed Logins

Detects repeated failed SSH authentication attempts originating from the same source IP within a configurable time window.

This rule identifies activity consistent with potential brute-force authentication attempts.

**Default configuration:**

- Minimum failed attempts: **5**
- Time window: **60 seconds**

Unlike LS-001, this rule does not require attempts against multiple user accounts.

> **Note:** Both rules identify potentially suspicious behaviour. An alert does not, by itself, confirm an attack or system compromise.

---

## Application Architecture

```text
SSH Authentication Logs
          |
      Log Parser
          |
     SecurityEvent
          |
   Detection Engine (LS-001 / LS-002)
          |
   Events, Alerts and Summary Report
          |
          +----> CLI Output
          |
          +----> PostgreSQL (optional --database)
          |       runs / events / alerts / alert_users
          |
          +----> Metrics Registry
                    |
                 Pushgateway (optional)
                    |
                 Prometheus
                    |
                   Grafana
```

The application separates log parsing, event models, detection rules, configuration, reporting, metrics instrumentation, metrics publication, and CLI execution into individual Python modules.

This modular architecture supports maintainability, independent testing, separation of responsibilities, and future extensions.

Metrics publication and database persistence are independently enabled CLI options. The core detection engine can operate without either infrastructure. PostgreSQL stores individual records; Prometheus stores aggregate operational metrics.

---

## Project Structure

```text
logsentinel/
├── .github/
│   └── workflows/
│       └── tests.yml
├── database/
│   ├── Dockerfile
│   ├── schema.sql
│   ├── permissions.sql
│   └── queries.sql
├── data/
│   └── security.log
├── k8s/
│   ├── configmap.yaml
│   └── job.yaml
├── monitoring/
│   ├── grafana/
│   │   ├── dashboards/
│   │   │   └── logsentinel-dashboard.json
│   │   └── provisioning/
│   │       ├── dashboards/
│   │       │   └── logsentinel.yml
│   │       └── datasources/
│   │           └── prometheus.yml
│   └── prometheus/
│       └── prometheus.yml
├── src/
│   └── logsentinel/
│       ├── __init__.py
│       ├── config.py
│       ├── database.py
│       ├── detection.py
│       ├── main.py
│       ├── metrics.py
│       ├── models.py
│       ├── parser.py
│       ├── publisher.py
│       └── reporting.py
├── tests/
│   ├── test_cli.py
│   ├── test_config.py
│   ├── test_database.py
│   ├── test_database_integration.py
│   ├── test_detection.py
│   ├── test_metrics.py
│   ├── test_monitoring.py
│   ├── test_parser.py
│   └── test_publisher.py
├── .env.example
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

---

## Running LogSentinel

### Requirements

- Python 3.11 or a compatible newer version.
- pip and venv for the local development environment.
- Docker for containerised execution and monitoring infrastructure.
- Kubernetes and kubectl for local orchestration.
- Trivy for manual container vulnerability scanning.

Docker, Kubernetes, and the monitoring infrastructure are not required for standalone Python execution.

### Clone the Repository

```bash
git clone https://github.com/claraplaferre/logsentinel.git

cd logsentinel
```

### Local Execution

From the project root, create and activate a Python virtual environment:

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Install the runtime dependencies:

```bash
python -m pip install -r requirements.txt
```

For development, automated testing, and static security analysis, install:

```bash
python -m pip install -r requirements-dev.txt
```

Run LogSentinel using the included sample data:

```bash
python -m src.logsentinel.main --year 2026
```

Or specify an input log file:

```bash
python -m src.logsentinel.main \
  --input data/security.log \
  --year 2026
```

The `--year` argument is required because traditional SSH syslog timestamps do not include a year.

LogSentinel uses the supplied reference year to construct complete event timestamps and support reproducible analysis.

Display available CLI options:

```bash
python -m src.logsentinel.main --help
```

### Display Application Metrics

Metrics can be generated and displayed locally without deploying the monitoring infrastructure:

```bash
python -m src.logsentinel.main \
  --year 2026 \
  --show-metrics
```

This option displays the generated metrics in Prometheus exposition format.

### Publish Application Metrics

When Pushgateway is running, publish the generated metrics using:

```bash
python -m src.logsentinel.main \
  --year 2026 \
  --pushgateway http://localhost:9091
```

Both options can be combined:

```bash
python -m src.logsentinel.main \
  --year 2026 \
  --show-metrics \
  --pushgateway http://localhost:9091
```

Without the `--pushgateway` argument, the application does not attempt to publish metrics over the network.

---

### Persist Execution Results

After configuring PostgreSQL as described in the Relational Database Integration section, run:

```bash
(
  set -a
  source .env
  set +a
  python -m src.logsentinel.main --year 2026 --database
)
```

Without `--database`, no database connection is required.

---

## Example Output

Running LogSentinel with the included sample dataset produces:

```text
Detected alerts:

SecurityAlert(rule_id='LS-001', source_ip='203.0.113.42', ...)
SecurityAlert(rule_id='LS-002', source_ip='203.0.113.42', ...)

================================
       LOGSENTINEL v0.1
================================

Total events: 15
Failed logins: 13
Successful logins: 2

Targeted users:
  6 admin
  3 root
  2 guest
  1 backup
  1 developer

Top source IPs:
 10 203.0.113.42
  2 198.51.100.17
  1 192.0.2.55
```

When metrics publication is enabled and succeeds, the application additionally reports:

```text
Metrics published to Pushgateway.
```

Both detection rules are triggered by the included sample dataset.

The same functional results have been validated through local Python execution, Docker, and Kubernetes.

---

## Dependency Management

Runtime and development dependencies are managed separately.

### Runtime Dependencies

File: `requirements.txt`

```text
prometheus-client==0.26.0
psycopg[binary]==3.3.9
```

The Prometheus Python Client provides the functionality required to generate, register, expose, and publish application metrics.

Psycopg 3 provides PostgreSQL connectivity and parameterised SQL execution.

### Development Dependencies

File: `requirements-dev.txt`

```text
-r requirements.txt
pytest==9.1.1
bandit==1.9.4
```

Development dependencies include the runtime requirements together with automated testing and static security analysis tools.

This separation prevents unnecessary development tools from being installed in the application runtime image.

### Dependency Consistency

Validate installed dependencies:

```bash
python -m pip check
```

Latest local validation on 2 December 2026:

```text
No broken requirements found.
```

Direct dependency versions are pinned. The project does not yet implement a complete dependency lockfile with hashes for all transitive dependencies.

---

## Automated Testing

LogSentinel uses **pytest** to validate parsing, detection, configuration, CLI behaviour, metrics instrumentation, and metrics publication.

Run the test suite:

```bash
python -m pytest -q
```

**Latest local test results (7 December 2026): 96 tests passing with database integration enabled.**

The full run completed in 10.80 seconds. Database integration requires a dedicated PostgreSQL test database; see the database testing section below.

The test suite covers:

### Database Testing

Database tests cover configuration, persistence and failure handling. Live integration tests complement isolated Python tests by exercising PostgreSQL itself. The test database is separate from the application database.

### Parser and Detection Testing

- SSH authentication log parsing.
- Invalid and malformed input handling.
- IPv4 and IPv6 validation.
- Username validation.
- SSH service and process identifier validation.
- Port number validation.
- Detection thresholds and sliding time windows.
- Detection rule behaviour.
- Configuration validation.

### CLI Testing

- Application execution.
- Input file handling.
- Explicit reference year handling.
- CLI argument validation.
- Optional metrics output.
- Metrics generation during application execution.

### Metrics Testing

- Event processing metrics.
- Successful and failed authentication metrics.
- Security alert metrics.
- Detection rule labels.
- Processing duration metrics.
- Empty dataset behaviour.
- Independent metrics registries.
- Successful and failed execution status.
- Last successful execution timestamps.

### Publisher and Monitoring Testing

- Metrics publication through Pushgateway.
- Successful metrics publication behaviour.
- Failure status publication.
- Network-related publication errors.
- Missing input file handling.
- Unexpected detection errors.
- Failure reporting behaviour.

External metrics publication is mocked in automated tests where appropriate, allowing the test suite to run without requiring a live monitoring infrastructure.

Live Docker, Kubernetes, Prometheus, Pushgateway, and Grafana integration scenarios are validated separately through manual integration testing.

Automated testing supports regression prevention and incremental application development.

---

## DevSecOps and Continuous Integration

LogSentinel integrates automated functional testing and security analysis into its development workflow using GitHub Actions.

The CI pipeline runs on:

- Every push.
- Every pull request.

### CI Pipeline Architecture

```text
          Git Push / Pull Request
                     |
                     v
               GitHub Actions
                     |
                     v
          Install Dev Dependencies
                     |
                     v
              Automated Tests
                  (pytest)
                     |
                     v
          Static Security Analysis
                  (Bandit)
                     |
                     v
             Docker Image Build
                     |
                     v
         Container Vulnerability Report
                  (Trivy)
                     |
                     v
           Vulnerability Security Gate
                  (Trivy)
                     |
              +------+------+
              |             |
              v             v
          CI Success     CI Failure
```

The workflow uses:

- Ubuntu (`ubuntu-latest`).
- Python 3.11.
- Version-pinned direct Python dependencies.
- pytest for automated testing.
- Bandit for static application security testing.
- Docker for container image builds.
- Trivy for container vulnerability scanning.

**Workflow:** `.github/workflows/tests.yml`

### Static Application Security Testing (SAST)

Bandit is integrated into the CI pipeline to identify common security issues in Python source code.

Run the scan locally:

```bash
python -m bandit -r src/
```

Latest local validation on 7 December 2026:

| Validation | Result |
| --- | ---: |
| Lines of code scanned | 598 |
| LOW findings | 0 |
| MEDIUM findings | 0 |
| HIGH findings | 0 |
| Skipped lines | 0 |
| Skipped files | 0 |

```text
No issues identified.
```

The CI workflow fails if Bandit reports security issues under its configured scanning policy.

A successful static analysis scan does not guarantee that the application is free of security vulnerabilities.

### Container Vulnerability Scanning

Trivy analyses Docker images for known vulnerabilities in operating system packages and supported language dependencies.

Run a local vulnerability scan:

```bash
trivy image --scanners vuln logsentinel:dev
```

Focus on high and critical severity findings:

```bash
trivy image --scanners vuln \
  --severity HIGH,CRITICAL \
  logsentinel:dev
```

### Automated Security Gate

The CI pipeline implements two complementary Trivy scanning stages:

1. **Vulnerability reporting:** Reports all detected HIGH and CRITICAL vulnerability findings, including those without an available fix.

2. **Security enforcement:** Fails the CI workflow when fixable HIGH or CRITICAL vulnerability findings are detected.

The security enforcement policy can be reproduced locally:

```bash
trivy image --scanners vuln \
  --severity HIGH,CRITICAL \
  --ignore-unfixed \
  --exit-code 1 \
  logsentinel:dev
```

This approach maintains visibility of unresolved vulnerabilities while enforcing remediation of high-severity findings for which fixes are available.

A successful security gate does not imply that the image is free of vulnerabilities.

The automated security gate applies to the LogSentinel application image. External monitoring images are assessed separately.

---

## Docker

LogSentinel can be executed inside a Docker container, providing a consistent and isolated application environment.

The Docker image uses **Python 3.14-slim** and includes the application source code, runtime dependencies, and sample dataset.

### Build the Image

```bash
docker build --pull -t logsentinel:dev .
```

### Run the Container

```bash
docker run --rm logsentinel:dev \
  python -m src.logsentinel.main --year 2026
```

### Display Metrics from Docker

```bash
docker run --rm logsentinel:dev \
  python -m src.logsentinel.main \
  --year 2026 \
  --show-metrics
```

### Container Security and Hardening

The Docker image has been reviewed and hardened based on vulnerability findings identified through Trivy.

Implemented measures include:

- Using a slim Python base image.
- Updating the base image during builds.
- Upgrading affected `libzstd1`, `libssl3t64`, `openssl` and `openssl-provider-legacy` operating system packages.
- Installing only the required Python runtime dependencies.
- Removing pip from the final runtime filesystem after dependency installation.
- Removing temporary APT package lists.
- Avoiding pip package caching during installation.
- Creating a dedicated non-root runtime user and group.
- Using fixed UID and GID values for consistent Docker and Kubernetes execution.
- Rebuilding and rescanning the image after remediation.
- Validating application functionality after security-related changes.

The removal of pip reduces the software present in the final runtime filesystem. Files removed in later Docker layers may still exist in earlier distributed image layers.

### Non-root Container Execution

The container runs as a dedicated `logsentinel` user instead of root.

| Parameter | Value |
| --- | --- |
| Username | logsentinel |
| Group | logsentinel |
| UID | 10001 |
| GID | 10001 |
| Login shell | /usr/sbin/nologin |

The Dockerfile explicitly defines the runtime identity:

```dockerfile
USER 10001:10001
```

Validate the container identity:

```bash
docker run --rm logsentinel:dev id
```

Observed result:

```text
uid=10001(logsentinel) gid=10001(logsentinel) groups=10001(logsentinel)
```

Application source files remain owned by root, while the runtime user has sufficient permissions to read and execute the application.

A negative write-permission test was performed:

```bash
docker run --rm logsentinel:dev \
  touch /app/src/security_test.txt
```

The operation was rejected with a `Permission denied` error.

The application continued to produce the expected detection results after switching to non-root execution.

This implementation follows the principle of least privilege and reduces unnecessary runtime permissions.

### Vulnerability Remediation Results

The following results were obtained during local Trivy scans on 27 November 2026.

| Vulnerability findings | Before hardening | After hardening |
| --- | ---: | ---: |
| HIGH | 59 | 53 |
| CRITICAL | 0 | 0 |
| Fixable HIGH/CRITICAL | 6 | 0 |

**Result:** 100% reduction in detected fixable HIGH and CRITICAL vulnerability findings at the time of scanning.

The remaining HIGH severity findings did not have an available fix according to the scanner at the time of assessment.

A subsequent scan on 28 November 2026, following the implementation of non-root execution, also reported zero fixable HIGH or CRITICAL vulnerability findings.

### Monitoring Integration Security Validation

After introducing the Prometheus Python Client and monitoring functionality, the LogSentinel image was rebuilt and rescanned on 2 December 2026.

| Validation | Result |
| --- | ---: |
| Fixable HIGH findings | 0 |
| Fixable CRITICAL findings | 0 |
| Functional execution | Passed |
| Metrics generation | Passed |
| Kubernetes execution | Passed |

The introduction of monitoring dependencies did not introduce detected fixable HIGH or CRITICAL vulnerabilities under the scanning policy used at the time.

These figures represent package-level vulnerability findings, not necessarily unique CVEs.

Results may change as base images, packages, and vulnerability databases evolve.

---

### Database Integration Image Assessment

On 5 December 2026, six fixable HIGH findings associated with OpenSSL packages were remediated. A scan of `logsentinel:db-test` on 7 December reported zero fixable HIGH or CRITICAL findings in scanned OS and Python packages. This is a scoped result, not a guarantee of vulnerability absence. The scanned image predates the final source changes and must be rebuilt for final CI validation.

---

## Kubernetes

LogSentinel supports containerised batch execution on a local Kubernetes cluster.

The application is deployed as a **Kubernetes Job** rather than a Deployment because it processes a finite log dataset, generates security alerts and summary reports, optionally publishes metrics, and terminates after execution.

### Validated Environment

- Docker Desktop.
- Local kind-based Kubernetes cluster.
- Kubernetes v1.36.1.
- Single control-plane node.
- containerd container runtime.
- kubectl.

### Kubernetes Architecture

```text
                 Docker Image
                 logsentinel:dev
                        |
                        v
                Kubernetes Cluster
                        |
                        v
                 Kubernetes Job
                 logsentinel-job
                        |
                        v
                       Pod <--------- ConfigMap
                        |             REFERENCE_YEAR
                        |             PUSHGATEWAY_URL
                        v
               LogSentinel Container
                        |
                        v
              Log Analysis and Detection
                        |
              +---------+---------+
              |                   |
              v                   v
        Alerts and Report    Metrics Publication
              |                   |
              |                   v
              |              Pushgateway
              |                   |
              +---------+---------+
                        |
                        v
                  Job Completed
```

**Manifests:**

- `k8s/job.yaml`
- `k8s/configmap.yaml`

The Kubernetes configuration defines:

- A Kubernetes Job using the `batch/v1` API.
- The LogSentinel container image.
- A local image availability policy.
- The application execution command.
- Reference year and Pushgateway URL supplied through a ConfigMap.
- CPU and memory requests and limits.
- A restrictive container security context.
- Disabled automatic Service Account token mounting.
- No automatic retries after Job failure.
- A container restart policy of `Never`.

### Build the Container Image

```bash
docker build --pull -t logsentinel:dev .
```

### Verify Cluster Availability

```bash
kubectl config current-context

kubectl get nodes
```

Ensure that kubectl is connected to the intended local development cluster and that the node is in the `Ready` state.

### Local Image Availability

The Kubernetes manifest uses:

```yaml
imagePullPolicy: Never
```

This policy requires the container image to be available in the Kubernetes node's local image storage.

During initial deployment, the Kubernetes Pod reported `ErrImageNeverPull` because the image was available in Docker but not in the node's containerd image store.

The issue was resolved by importing the existing Docker image directly into the Kubernetes node.

For the validated Docker Desktop kind-based environment, enable the visibility of Kubernetes system containers and identify the node container:

```bash
docker ps -a
```

Import the image into the node's containerd image store:

```bash
docker save logsentinel:dev | \
  docker exec -i desktop-control-plane \
  ctr -n k8s.io images import -
```

The node container name may differ depending on the local Kubernetes configuration.

Repeat the image import after rebuilding LogSentinel to ensure that Kubernetes executes the updated image.

This procedure is specific to the validated local environment. Other Kubernetes environments may require a different image-loading mechanism or an accessible container registry.

### Execute the Kubernetes Job

The current Job manifest enables metrics publication. Ensure that the monitoring infrastructure described in the following sections is running before creating the Job.

Apply the configuration before creating the Job:

```bash
kubectl apply -f k8s/configmap.yaml

kubectl apply -f k8s/job.yaml
```

Check the Job and Pod status:

```bash
kubectl get jobs

kubectl get pods
```

Wait for successful Job completion:

```bash
kubectl wait --for=condition=complete \
  job/logsentinel-job --timeout=120s
```

Retrieve the application output:

```bash
kubectl logs job/logsentinel-job
```

To execute the batch workload again, recreate the Job:

```bash
kubectl delete job logsentinel-job

kubectl apply -f k8s/job.yaml
```

Deleting the Job also removes its associated Pod and locally accessible Pod logs. Preserve any required diagnostic output before deletion.

### Kubernetes Execution Results

The local Kubernetes execution was successfully validated with the following results:

| Validation | Result |
| --- | --- |
| Job status | Complete |
| Pod status | Completed |
| Container restarts | 0 |
| Total events | 15 |
| Failed logins | 13 |
| Successful logins | 2 |
| Security alerts | 2 |
| Detection rules triggered | LS-001 and LS-002 |
| Metrics publication | Successful |
| Grafana visualisation | Validated |

The functional results matched the output obtained through standalone Python and Docker execution.

### Kubernetes Resource Management

CPU and memory requests and limits are explicitly defined in the Job manifest.

```yaml
resources:
  requests:
    cpu: "100m"
    memory: "64Mi"
  limits:
    cpu: "250m"
    memory: "128Mi"
```

| Resource | Request | Limit |
| --- | --- | --- |
| CPU | 100m | 250m |
| Memory | 64Mi | 128Mi |

Resource requests inform Kubernetes scheduling decisions.

CPU limits constrain CPU consumption through throttling, while memory limits can result in out-of-memory termination if exceeded.

The configured Pod was observed with the **Burstable** Quality of Service (QoS) class.

Successful application execution was validated after introducing these resource controls.

These values represent initial development settings and have not yet been optimised through workload profiling or load testing.

### Kubernetes Security Hardening

The Kubernetes Job implements a restrictive container security context to reduce unnecessary runtime privileges and limit the container attack surface.

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 10001
  runAsGroup: 10001
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  capabilities:
    drop:
      - ALL
  seccompProfile:
    type: RuntimeDefault
```

| Security control | Purpose |
| --- | --- |
| runAsNonRoot | Prevent execution as the root user |
| runAsUser | Enforce the dedicated runtime UID |
| runAsGroup | Enforce the dedicated runtime GID |
| allowPrivilegeEscalation | Prevent acquisition of new privileges through program execution |
| readOnlyRootFilesystem | Prevent modifications to the container root filesystem |
| capabilities.drop | Remove Linux capabilities |
| seccompProfile | Apply the container runtime's default system call filtering profile |

These controls implement the principles of least privilege and defence in depth.

The application does not require write access to its root filesystem because it reads log data, produces results through standard output, and publishes metrics over the network.

Explicitly mounted writable volumes are not automatically made read-only by this setting.

### Service Account Token Hardening

The Pod specification disables automatic Service Account token mounting:

```yaml
automountServiceAccountToken: false
```

LogSentinel does not require Kubernetes API access to analyse authentication logs or publish application metrics.

Disabling automatic token mounting removes an unnecessary source of credentials from the container.

The Pod specification was inspected to confirm that the setting was applied and that the automatically projected `kube-api-access` volume was no longer present.

This measure does not disable network connectivity to the Kubernetes API or prevent authentication through separately supplied credentials.

### Configuration Management with ConfigMaps

Application configuration is separated from the Kubernetes Job through a ConfigMap.

**Manifest:** `k8s/configmap.yaml`

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: logsentinel-config
data:
  REFERENCE_YEAR: "2026"
  PUSHGATEWAY_URL: "http://host.docker.internal:9091"
```

The Job retrieves these values through environment variables:

```yaml
args:
  - "--year"
  - "$(REFERENCE_YEAR)"
  - "--pushgateway"
  - "$(PUSHGATEWAY_URL)"

env:
  - name: REFERENCE_YEAR
    valueFrom:
      configMapKeyRef:
        name: logsentinel-config
        key: REFERENCE_YEAR

  - name: PUSHGATEWAY_URL
    valueFrom:
      configMapKeyRef:
        name: logsentinel-config
        key: PUSHGATEWAY_URL
```

Kubernetes expands the environment variables into the existing CLI arguments.

```text
              Kubernetes ConfigMap
                        |
                        v
                configMapKeyRef
                        |
                        v
            Container Environment Variables
                        |
                        v
                   CLI Arguments
                        |
                        v
                    LogSentinel
```

This approach provides:

- Separation between application code and deployment configuration.
- Reusability of the same container image.
- Configuration changes without rebuilding the Docker image.
- Compatibility with the existing Python CLI.
- Improved deployment maintainability.
- Configurable monitoring infrastructure endpoints.

Changes to ConfigMap-backed environment variables require a new container execution. For LogSentinel, this is achieved by recreating the Job.

ConfigMaps are intended for non-sensitive configuration and should not be used to store passwords or authentication credentials.

### Configuration Validation and Recovery

Configuration behaviour was manually validated on 29 November 2026 through positive, negative, and recovery tests.

| Test | REFERENCE_YEAR | Observed result |
| --- | --- | --- |
| Positive configuration test | 2026 | Job completed successfully |
| Negative configuration test | invalid | Job failed and rejected the invalid argument |
| Configuration recovery test | 2026 | Job completed successfully and restored expected results |

These tests demonstrated external configuration injection, fail-fast input validation, and configuration recovery.

The original negative test used a non-integer reference year and produced an argparse validation error.

A further monitoring-aware configuration failure test was performed on 2 December 2026 using an out-of-range integer reference year.

The monitoring-aware failure and recovery procedure is documented in the End-to-End Validation section.

### Runtime Security Validation

On 29 November 2026, runtime security controls were manually validated using a temporary Kubernetes diagnostic Pod.

The diagnostic Pod used:

- The same LogSentinel container image.
- The same CPU and memory requests and limits.
- The same container security context.
- The same Service Account token mounting restriction.

The application command was temporarily replaced with a `sleep` process in the diagnostic Pod to allow runtime inspection through `kubectl exec`.

#### Validation Results

| Security control | Observed evidence | Result |
| --- | --- | --- |
| Non-root execution | UID 10001 | Passed |
| Group identity | GID 10001 | Passed |
| Linux capabilities | All capability sets equal to zero | Passed |
| Privilege escalation restriction | NoNewPrivs: 1 | Passed |
| Seccomp filtering | Seccomp: 2 | Passed |
| Read-only root filesystem | Write operation rejected | Passed |
| Service Account token mounting | Standard credential directory absent | Passed |

**Result: 7 out of 7 planned runtime security checks passed.**

#### Runtime Identity

The `id` command returned:

```text
uid=10001(logsentinel) gid=10001(logsentinel) groups=10001(logsentinel)
```

#### Linux Capabilities

The capability sets were inspected through `/proc/1/status`.

Observed results:

```text
CapInh: 0000000000000000
CapPrm: 0000000000000000
CapEff: 0000000000000000
CapBnd: 0000000000000000
CapAmb: 0000000000000000
```

All capability sets were empty.

#### Privilege Escalation Restriction

The kernel process status returned:

```text
NoNewPrivs: 1
```

This confirmed that the process was subject to the Linux no-new-privileges restriction.

#### Seccomp Filtering

The kernel process status returned:

```text
Seccomp:         2
Seccomp_filters: 1
```

This confirmed that Seccomp filtering was active.

#### Read-only Root Filesystem

A write operation was attempted inside the container:

```bash
touch /tmp/security_test.txt
```

Observed result:

```text
touch: cannot touch '/tmp/security_test.txt':
Read-only file system
```

The operation was rejected because the filesystem was mounted in read-only mode, rather than simply because of insufficient user permissions.

#### Service Account Token Absence

The standard Kubernetes Service Account credential directory was inspected:

```bash
ls -la /var/run/secrets/kubernetes.io/serviceaccount
```

Observed result:

```text
No such file or directory
```

This confirmed that the standard Service Account credential mount was absent.

#### Validation Scope

The temporary diagnostic Pod was removed after completing the tests.

These checks validate the runtime restrictions of an equivalent diagnostic container in the local Kubernetes environment. They do not directly inspect the already terminated LogSentinel application process.

Following the monitoring integration, the deployed Job specification was inspected again to confirm that the previously implemented security controls remained configured.

The validation demonstrates the effective application of the tested security controls but does not constitute a comprehensive security audit or production security certification.

---

## Monitoring and Observability

LogSentinel integrates an observability infrastructure based on Prometheus, Pushgateway, and Grafana.

The monitoring system provides visibility into both security detection results and application execution behaviour.

### Monitoring Architecture

```text
+--------------------------------------------------+
|          Kubernetes — Docker Desktop             |
|                                                  |
|               LogSentinel Job                    |
|                      |                           |
|              Python Metrics Client               |
|                      |                           |
+----------------------|---------------------------+
                       |
                       | HTTP metrics publication
                       | host.docker.internal:9091
                       v
+--------------------------------------------------+
|          Docker Monitoring Network               |
|                                                  |
|                 Pushgateway                      |
|                      |                           |
|                      | Metrics scraped           |
|                      | every 15 seconds          |
|                      v                           |
|                  Prometheus                      |
|                      |                           |
|                      | PromQL                    |
|                      v                           |
|                    Grafana                       |
|                                                  |
+--------------------------------------------------+
```

The arrows represent the direction of metrics data flow.

Prometheus initiates scrape requests to Pushgateway, while Grafana queries Prometheus to retrieve metrics.

### Architectural Decision: Pushgateway for Batch Workloads

Prometheus normally collects metrics by periodically scraping HTTP endpoints exposed by running applications.

LogSentinel is a short-lived batch application rather than a continuously running service.

A Kubernetes Job may terminate before Prometheus has an opportunity to scrape an application endpoint.

Pushgateway addresses this limitation by providing an intermediate endpoint where batch applications can publish their metrics before terminating.

The resulting workflow is:

1. LogSentinel processes a finite dataset.
2. The application generates security alerts and operational metrics.
3. Metrics are published to Pushgateway.
4. The Kubernetes Job terminates.
5. Prometheus continues scraping the metrics exposed by Pushgateway.
6. Grafana queries Prometheus and visualises the collected metrics.

Pushgateway is used for service-level batch metrics, not as a general-purpose event database.

### Metrics Design

The application generates metrics using the Prometheus Python Client.

**Module:** `src/logsentinel/metrics.py`

The implementation uses an independent `CollectorRegistry` to isolate application-specific metrics from unrelated default process metrics.

All current application metrics use the Gauge metric type because they represent the results or status of the latest batch execution rather than continuously increasing cumulative counters.

### Application Metrics

| Metric | Type | Description |
| --- | --- | --- |
| logsentinel_events_processed | Gauge | Events processed during the last successful execution |
| logsentinel_failed_logins | Gauge | Failed authentication attempts |
| logsentinel_successful_logins | Gauge | Successful authentication attempts |
| logsentinel_alerts_generated | Gauge | Total security alerts generated |
| logsentinel_alerts_by_rule | Gauge | Security alerts grouped by detection rule |
| logsentinel_processing_duration_seconds | Gauge | Application processing duration in seconds |
| logsentinel_last_run_success | Gauge | Latest reported execution status |
| logsentinel_last_success_timestamp_seconds | Gauge | Unix timestamp of the last successful execution |

The application exposes eight metric names and nine time series for the current two-rule configuration.

The additional time series is generated by the detection rule label.

### Metric Labels

The alert metric uses a bounded detection rule label:

```text
logsentinel_alerts_by_rule{rule_id="LS-001"}
logsentinel_alerts_by_rule{rule_id="LS-002"}
```

Metrics are published under a stable Pushgateway grouping key:

```text
job="logsentinel"
```

Usernames, source IP addresses, Pod identifiers, and individual event identifiers are not used as metric labels.

This design reduces unnecessary metric cardinality and avoids exposing individual authentication records through the monitoring system.

### Example Metrics

The included sample dataset generates:

```text
logsentinel_events_processed 15
logsentinel_failed_logins 13
logsentinel_successful_logins 2
logsentinel_alerts_generated 2

logsentinel_alerts_by_rule{rule_id="LS-001"} 1
logsentinel_alerts_by_rule{rule_id="LS-002"} 1

logsentinel_last_run_success 1
```

Processing duration and last successful execution timestamp are generated dynamically.

### Execution Timing

Application processing duration is measured using Python's monotonic performance timer:

```python
time.perf_counter()
```

The measured duration includes log loading, detection, and report generation.

It does not represent the complete Kubernetes Job duration and excludes container startup, scheduling, database persistence, and metrics publication.

Successful execution timestamps are generated using:

```python
time.time()
```

This timestamp allows Prometheus to calculate the elapsed time since the last successful application execution.

---

## Pushgateway Integration

Pushgateway receives metrics generated by the batch application.

**Module:** `src/logsentinel/publisher.py`

The publisher uses the Prometheus Python Client to communicate with Pushgateway.

### Successful Execution

Successful executions publish the complete application metrics registry using:

```python
push_to_gateway()
```

The publication uses a stable grouping key and a five-second request timeout.

A successful publication replaces the metrics associated with the existing LogSentinel grouping key.

This prevents the creation of separate metric groups for every short-lived Kubernetes Pod.

### Failed Execution

Supported application failure scenarios publish an execution failure status using:

```python
pushadd_to_gateway()
```

The failure registry contains:

```text
logsentinel_last_run_success 0
```

This updates the execution status without replacing the other metrics from the last successful execution.

The following values remain available while Pushgateway retains the existing metric group:

- Previously processed event count.
- Previous successful and failed login counts.
- Previously generated alerts.
- Previous successful processing duration.
- Last successful execution timestamp.

This approach distinguishes the latest reported execution status from the results of the last successful analysis.

### Publication Failure Handling

If the application successfully processes the dataset but encounters a supported network-related metrics publication error, it reports the error and exits with a non-zero status.

The application does not automatically classify a successful analysis as a failed analysis solely because metrics publication failed.

If Pushgateway is unavailable, the application cannot reliably update the remote execution status.

The monitoring infrastructure therefore also exposes scrape availability and metric freshness information.

### Metric Lifecycle

Pushgateway retains published metrics after the originating application terminates.

The current Pushgateway deployment stores metrics in memory and does not configure persistent storage.

Consequently:

- Metrics remain available after normal LogSentinel Job completion.
- Metrics may become stale when no new execution occurs.
- Metrics are lost when the Pushgateway process is restarted.
- LogSentinel must publish a new set of metrics after a Pushgateway restart.

Pushgateway does not automatically expire the LogSentinel metric group.

The group should be explicitly removed when the monitored batch service is permanently decommissioned.

---

## Prometheus

Prometheus collects and stores metrics exposed by Pushgateway.

It also monitors its own scrape endpoint.

**Configuration:** `monitoring/prometheus/prometheus.yml`

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: "pushgateway"
    honor_labels: true
    static_configs:
      - targets: ["logsentinel-pushgateway:9091"]
```

### Scrape Configuration

| Parameter | Value |
| --- | --- |
| Scrape interval | 15 seconds |
| Evaluation interval | 15 seconds |
| Prometheus target | localhost:9090 |
| Pushgateway target | logsentinel-pushgateway:9091 |
| Pushgateway honor_labels | true |

The `honor_labels` configuration preserves the job labels supplied by Pushgateway, allowing application metrics to retain:

```text
job="logsentinel"
```

### Time-Series Storage

Prometheus uses a dedicated Docker volume:

```text
logsentinel-prometheus-data
```

The configured storage settings are:

| Parameter | Value |
| --- | --- |
| Storage path | /prometheus |
| Time-based retention | 7 days |
| Size-based retention | 500 MB |

The retention size is a storage management setting rather than a strict filesystem quota.

The persistent volume configuration has been inspected and validated. A dedicated historical data persistence test across container replacement has not yet been performed.

### Prometheus Health Validation

Check the Prometheus health endpoint:

```bash
curl -f http://localhost:9090/-/healthy
```

Check readiness:

```bash
curl -f http://localhost:9090/-/ready
```

Inspect configured scrape targets:

```text
http://localhost:9090/targets
```

Both Prometheus and Pushgateway scrape targets were observed in the UP state during successful integration testing.

---

## PromQL Queries

PromQL is used to retrieve, aggregate, and analyse application metrics.

The following queries have been validated against the local Prometheus instance.

### Total Processed Events

```promql
logsentinel_events_processed{job="logsentinel"}
```

Expected sample result:

```text
15
```

### Failed Authentication Attempts

```promql
logsentinel_failed_logins{job="logsentinel"}
```

Expected sample result:

```text
13
```

### Successful Authentication Attempts

```promql
logsentinel_successful_logins{job="logsentinel"}
```

Expected sample result:

```text
2
```

### Failed Authentication Rate

```promql
100 * (
  logsentinel_failed_logins{job="logsentinel"}
  /
  clamp_min(
    logsentinel_events_processed{job="logsentinel"},
    1
  )
)
```

Expected sample result:

```text
86.67%
```

The `clamp_min()` function prevents division by zero for an existing empty-batch metric.

An empty batch is represented as a zero-percent failed authentication rate by convention.

Absent metrics remain a separate condition and should not be interpreted as a zero-percent failure rate.

### Total Security Alerts

```promql
logsentinel_alerts_generated{job="logsentinel"}
```

Expected sample result:

```text
2
```

### Alerts by Detection Rule

```promql
logsentinel_alerts_by_rule{job="logsentinel"}
```

Expected sample result:

```text
LS-001: 1
LS-002: 1
```

### Aggregate Alerts by Job

```promql
sum by (job) (
  logsentinel_alerts_by_rule{job="logsentinel"}
)
```

Expected sample result:

```text
2
```

### Processing Duration

```promql
logsentinel_processing_duration_seconds{job="logsentinel"}
```

The result represents the measured processing duration of the last successful batch execution.

### Last Execution Status

```promql
logsentinel_last_run_success{job="logsentinel"}
```

| Value | Meaning |
| --- | --- |
| 1 | Successful execution reported |
| 0 | Failed execution reported |
| Absent | No current execution status available |

### Time Since Last Successful Execution

```promql
time() -
logsentinel_last_success_timestamp_seconds{job="logsentinel"}
```

The result represents the elapsed time in seconds since the last successful application execution.

This metric helps distinguish recent execution results from potentially stale metrics.

### Prometheus Availability

```promql
up{job="prometheus"}
```

### Pushgateway Availability

```promql
up{job="pushgateway"}
```

| Value | Meaning |
| --- | --- |
| 1 | Scrape successful |
| 0 | Scrape failed |

These metrics represent scrape availability from the perspective of Prometheus.

Prometheus self-monitoring is not an independent external availability check.

### Time-Series Interpretation

LogSentinel publishes the results of individual batch executions as Gauges.

Prometheus repeatedly scrapes these values between application executions.

A constant value of 15 processed events over multiple scrape intervals does not indicate that 15 new events were processed during every interval.

The current metrics should not be interpreted as cumulative event counters or used directly to calculate event throughput.

---

## Grafana

Grafana provides a visual interface for analysing LogSentinel security metrics, operational metrics, and monitoring infrastructure health.

### Dashboard

**Dashboard name:**

```text
LogSentinel — Security & Observability
```

The dashboard contains 12 panels covering three main observability areas:

- Security monitoring.
- Application execution monitoring.
- Monitoring infrastructure health.

### Dashboard Panels

| Panel | Visualisation | Purpose |
| --- | --- | --- |
| Total Events Processed | Stat | Display processed events |
| Failed Login Attempts | Stat | Display failed authentication attempts |
| Successful Login Attempts | Stat | Display successful authentication attempts |
| Failed Login Rate | Gauge | Display the proportion of failed logins |
| Total Security Alerts | Stat | Display generated security alerts |
| Alerts by Detection Rule | Bar gauge | Compare detection rule results |
| Events Over Time | Time series | Visualise sampled batch event counts |
| Last Execution Status | Stat | Display reported success or failure |
| Processing Duration | Stat | Display batch processing duration |
| Time Since Last Successful Run | Stat | Monitor execution freshness |
| Prometheus Availability | Stat | Display Prometheus scrape availability |
| Pushgateway Availability | Stat | Display Pushgateway scrape availability |

### Expected Dashboard Results

Using the included sample dataset:

| Metric | Expected result |
| --- | --- |
| Total events | 15 |
| Failed logins | 13 |
| Successful logins | 2 |
| Failed login rate | 86.7% |
| Security alerts | 2 |
| LS-001 alerts | 1 |
| LS-002 alerts | 1 |
| Last execution status | SUCCESS |
| Processing duration | Dynamic |
| Time since last successful run | Dynamic |
| Prometheus availability | UP |
| Pushgateway availability | UP |

The failed login rate is a descriptive metric rather than a calibrated security risk score.

Processing duration measurements have not been used to establish performance benchmarks.

### Dashboard Provisioning

Grafana is configured through version-controlled provisioning files rather than requiring manual dashboard creation.

```text
monitoring/grafana/
├── dashboards/
│   └── logsentinel-dashboard.json
└── provisioning/
    ├── dashboards/
    │   └── logsentinel.yml
    └── datasources/
        └── prometheus.yml
```

### Prometheus Data Source Provisioning

File:

```text
monitoring/grafana/provisioning/datasources/prometheus.yml
```

```yaml
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    uid: logsentinel-prometheus
    access: proxy
    url: http://logsentinel-prometheus:9090
    isDefault: true
    editable: false
    jsonData:
      timeInterval: "15s"
```

The data source uses a stable UID to ensure that the provisioned dashboard can reference the correct Prometheus instance.

### Dashboard Provider Configuration

File:

```text
monitoring/grafana/provisioning/dashboards/logsentinel.yml
```

```yaml
apiVersion: 1

providers:
  - name: logsentinel
    orgId: 1
    folder: LogSentinel
    type: file
    disableDeletion: true
    updateIntervalSeconds: 30
    allowUiUpdates: false
    options:
      path: /var/lib/grafana/dashboards
```

### Dashboard Configuration

File:

```text
monitoring/grafana/dashboards/logsentinel-dashboard.json
```

The dashboard is stored using Grafana's V2 Resource JSON format.

Environment-specific metadata was removed and data source references were normalised to use the stable Prometheus data source UID.

### Provisioning Validation

A separate Grafana container was deployed with a newly created data volume to validate automatic provisioning.

The following results were observed:

- Grafana started successfully.
- The Grafana health endpoint returned HTTP 200.
- The Prometheus data source was provisioned automatically.
- The LogSentinel dashboard was provisioned automatically.
- All 12 dashboard panels were available.
- Security metrics were displayed correctly.
- Operational metrics were displayed correctly.
- Monitoring infrastructure scrape status was displayed correctly.

The original manually configured Grafana container was stopped and retained as a local backup.

The provisioned Grafana instance became the primary monitoring interface.

This validation demonstrates reproducible Grafana configuration using the existing Prometheus and Pushgateway infrastructure.

A complete clean deployment of the entire monitoring stack has not yet been independently validated.

---

## Reproducible Monitoring Deployment

The monitoring infrastructure is deployed using Docker containers connected to a dedicated Docker network.

All monitoring images are pinned by SHA-256 digest to identify the exact image artifacts used during validation.

### Validated Monitoring Components

| Component | Version | Host port |
| --- | --- | --- |
| Pushgateway | 1.11.5 | 9091 |
| Prometheus | 3.16.0 | 9090 |
| Grafana | 13.3.2 | 3001 |

The following commands describe a fresh local deployment from the project root.

If containers or volumes with the same names already exist, inspect the existing resources before recreating them.

### Step 1 — Create the Docker Network

```bash
docker network create logsentinel-monitoring
```

This network allows the monitoring containers to communicate using Docker container names.

### Step 2 — Deploy Pushgateway

```bash
docker run -d \
  --name logsentinel-pushgateway \
  --network logsentinel-monitoring \
  -p 127.0.0.1:9091:9091 \
  prom/pushgateway@sha256:7332ee96119c0b927a3e64971189d884718939b6102c3e9e047bc11e83715d6f
```

Validate Pushgateway availability:

```bash
curl -f http://localhost:9091/-/healthy
```

Pushgateway is accessible at:

```text
http://localhost:9091
```

### Step 3 — Create the Prometheus Volume

```bash
docker volume create logsentinel-prometheus-data
```

### Step 4 — Deploy Prometheus

```bash
docker run -d \
  --name logsentinel-prometheus \
  --network logsentinel-monitoring \
  -p 127.0.0.1:9090:9090 \
  -v "$PWD/monitoring/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro" \
  -v logsentinel-prometheus-data:/prometheus \
  prom/prometheus@sha256:e04987641b57704f408e31f6373ba4138ecf27cb4a165d24aabb6c38fddd0f06 \
  --config.file=/etc/prometheus/prometheus.yml \
  --storage.tsdb.path=/prometheus \
  --storage.tsdb.retention.time=7d \
  --storage.tsdb.retention.size=500MB
```

Validate Prometheus configuration:

```bash
docker exec logsentinel-prometheus \
  promtool check config /etc/prometheus/prometheus.yml
```

Validate Prometheus readiness:

```bash
curl -f http://localhost:9090/-/ready
```

Prometheus is accessible at:

```text
http://localhost:9090
```

### Step 5 — Create the Grafana Volume

```bash
docker volume create logsentinel-grafana-test-data
```

The volume and container names retain the original provisioning validation naming convention.

### Step 6 — Deploy Grafana

```bash
docker run -d \
  --name logsentinel-grafana-test \
  --network logsentinel-monitoring \
  -p 127.0.0.1:3001:3000 \
  -v logsentinel-grafana-test-data:/var/lib/grafana \
  -v "$PWD/monitoring/grafana/provisioning:/etc/grafana/provisioning:ro" \
  -v "$PWD/monitoring/grafana/dashboards:/var/lib/grafana/dashboards:ro" \
  grafana/grafana@sha256:81556409ba48b2b922e0adb69a2511337d8ba7578f11962eefa6149a2d815101
```

Grafana may require additional startup time during its initial database migrations.

Validate Grafana health:

```bash
curl -f http://localhost:3001/api/health
```

Grafana is accessible at:

```text
http://localhost:3001
```

Complete the initial administrator login and change the default administrator password immediately.

Do not store Grafana passwords, access tokens, or other credentials in the repository.

The dashboard is automatically available in the `LogSentinel` folder.

### Step 7 — Verify the Monitoring Containers

```bash
docker ps --format \
  "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

Expected monitoring services:

```text
logsentinel-pushgateway
logsentinel-prometheus
logsentinel-grafana-test
```

Verify Docker network membership:

```bash
docker network inspect logsentinel-monitoring \
  --format '{{range .Containers}}{{.Name}}{{"\n"}}{{end}}'
```

All three monitoring containers should belong to the same Docker network.

### Step 8 — Publish Sample Metrics

From the activated Python virtual environment:

```bash
python -m src.logsentinel.main \
  --year 2026 \
  --pushgateway http://localhost:9091
```

Wait for at least one Prometheus scrape interval.

Open the Prometheus query interface:

```text
http://localhost:9090
```

Execute:

```promql
logsentinel_events_processed{job="logsentinel"}
```

Expected result:

```text
15
```

Open Grafana and verify that the provisioned dashboard displays the expected sample metrics.

### Storage and Configuration Mounts

| Component | Storage or configuration | Access |
| --- | --- | --- |
| Pushgateway | In-memory metrics | No persistent volume |
| Prometheus | /prometheus | Read-write volume |
| Prometheus | /etc/prometheus/prometheus.yml | Read-only configuration |
| Grafana | /var/lib/grafana | Read-write volume |
| Grafana | /etc/grafana/provisioning | Read-only configuration |
| Grafana | /var/lib/grafana/dashboards | Read-only dashboard files |

This design separates persistent application data from version-controlled configuration.

Read-only configuration mounts prevent the containers from modifying the corresponding mounted files.

### Local Network Exposure

All monitoring services are published on the host loopback interface:

```text
127.0.0.1
```

| Service | Local endpoint |
| --- | --- |
| Pushgateway | http://localhost:9091 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3001 |

This reduces direct external exposure compared with publishing the ports on all host interfaces.

The Docker monitoring network is not configured as an internal-only network.

Loopback port bindings do not provide complete network isolation, authentication, or protection against other local processes and containers.

---

## Kubernetes Monitoring Integration

The monitoring infrastructure runs in Docker containers outside the local Kubernetes cluster.

LogSentinel runs inside Kubernetes as a batch Job.

### Cross-Environment Connectivity

The Kubernetes Job uses:

```text
http://host.docker.internal:9091
```

This endpoint allows the application to reach the Pushgateway service exposed through Docker Desktop.

Connectivity was validated from a temporary Kubernetes Pod before integrating the monitoring configuration into the production-like local Job manifest.

The temporary connectivity test used Python's standard HTTP client to access the Pushgateway health endpoint.

Observed response:

```text
OK
```

The diagnostic Pod was removed after completing the connectivity test.

This networking approach is specific to the validated Docker Desktop environment.

Other Kubernetes environments may require an internal Kubernetes Service, a different gateway address, or a separately configured monitoring endpoint.

### Execute the Monitoring-Enabled Job

Ensure that Pushgateway, Prometheus, and Grafana are running.

Build the current application image:

```bash
docker build -t logsentinel:dev .
```

Import the image into the Kubernetes node:

```bash
docker save logsentinel:dev | \
  docker exec -i desktop-control-plane \
  ctr -n k8s.io images import -
```

Apply the configuration:

```bash
kubectl apply -f k8s/configmap.yaml
```

If an earlier Job exists, remove it before creating a new execution:

```bash
kubectl delete job logsentinel-job --ignore-not-found
```

Create the Job:

```bash
kubectl apply -f k8s/job.yaml
```

Wait for completion:

```bash
kubectl wait --for=condition=complete \
  job/logsentinel-job --timeout=120s
```

Inspect the application output:

```bash
kubectl logs job/logsentinel-job
```

Expected final output:

```text
Metrics published to Pushgateway.
```

Wait for Prometheus to scrape the updated metrics and verify the results in Grafana.

### Kubernetes Security Preservation

Following monitoring integration, the deployed Job specification was inspected to verify that the previously implemented security controls remained configured.

```bash
kubectl get job logsentinel-job \
  -o jsonpath='{.spec.template.spec.containers[0].securityContext}'
```

Verify Service Account token configuration:

```bash
kubectl get job logsentinel-job \
  -o jsonpath='{.spec.template.spec.automountServiceAccountToken}'
```

The following controls remained configured:

- Non-root execution.
- UID 10001.
- GID 10001.
- Disabled privilege escalation.
- Read-only root filesystem.
- All Linux capabilities dropped.
- RuntimeDefault Seccomp profile.
- Disabled automatic Service Account token mounting.

The monitoring functionality operates without requiring additional Kubernetes API permissions or write access to the application root filesystem.

---

## End-to-End Validation

The complete monitoring workflow was manually validated through successful execution, controlled failure, and recovery scenarios.

### Validation Scope

```text
LogSentinel
    |
    v
Kubernetes Job
    |
    v
Pushgateway
    |
    v
Prometheus
    |
    v
Grafana
```

The validation included application functionality, metrics publication, monitoring infrastructure behaviour, and preservation of the Kubernetes security configuration.

### Scenario 1 — Successful Application Execution

LogSentinel was executed with the included sample dataset.

Observed results:

| Validation | Result |
| --- | --- |
| Application execution | Successful |
| Processed events | 15 |
| Failed logins | 13 |
| Successful logins | 2 |
| Security alerts | 2 |
| Metrics publication | Successful |
| Grafana execution status | SUCCESS |
| Prometheus scrape availability | UP |
| Pushgateway scrape availability | UP |

### Scenario 2 — Controlled CLI Failure

A nonexistent input file was supplied to the application:

```bash
python -m src.logsentinel.main \
  --input data/nonexistent.log \
  --year 2026 \
  --pushgateway http://localhost:9091
```

Observed behaviour:

- The invalid input was rejected.
- The application exited with a non-zero status.
- The failure status was published to Pushgateway.
- Grafana displayed FAILED.
- Previous successful event and alert metrics remained available.
- The previous successful processing duration remained available.
- The last successful execution timestamp was preserved.
- Monitoring infrastructure scrape targets remained UP.

### Scenario 3 — CLI Recovery

The application was executed again with the valid sample dataset.

Observed behaviour:

- Application execution succeeded.
- Full metrics were published.
- Grafana returned to SUCCESS.
- Processing duration was updated.
- The last successful execution timestamp was updated.
- The expected security detection results were restored.

### Scenario 4 — Monitoring Infrastructure Failure

Pushgateway was temporarily stopped:

```bash
docker stop logsentinel-pushgateway
```

After the following Prometheus scrape intervals, the dashboard showed:

- Prometheus scrape availability remained UP.
- Pushgateway scrape availability changed to DOWN.
- Current application metrics became unavailable.
- Previously collected historical Prometheus samples remained visible.

The absence of current application metrics was distinguishable from a successful zero-event execution.

The execution status panel displayed No data, although its colour presentation requires further refinement to avoid a potentially misleading green appearance.

### Scenario 5 — Monitoring Infrastructure Recovery

Pushgateway was restarted:

```bash
docker start logsentinel-pushgateway
```

Because the current Pushgateway deployment stores metrics in memory, the application was executed again to republish the metrics:

```bash
python -m src.logsentinel.main \
  --year 2026 \
  --pushgateway http://localhost:9091
```

Observed behaviour:

- Pushgateway scrape availability returned to UP.
- Application metrics became available again.
- Grafana displayed the expected security metrics.
- Execution status returned to SUCCESS.

This recovery procedure was performed manually.

### Scenario 6 — Kubernetes Monitoring Failure

On 2 December 2026, a controlled failure was introduced by temporarily modifying the active ConfigMap.

The repository manifest was not modified.

```bash
kubectl patch configmap logsentinel-config \
  --type merge \
  -p '{"data":{"REFERENCE_YEAR":"0"}}'
```

Verify the modified value:

```bash
kubectl get configmap logsentinel-config \
  -o jsonpath='{.data.REFERENCE_YEAR}'
```

Expected result:

```text
0
```

Recreate the Job:

```bash
kubectl delete job logsentinel-job

kubectl apply -f k8s/job.yaml
```

Wait for the expected failure:

```bash
kubectl wait --for=condition=failed \
  job/logsentinel-job --timeout=120s
```

Inspect the Job and Pod:

```bash
kubectl get jobs

kubectl get pods

kubectl logs job/logsentinel-job
```

Observed application error:

```text
--year must be between 1 and 9999
```

Observed results:

| Validation | Result |
| --- | --- |
| Reference year | 0 |
| Job status | Failed |
| Job completions | 0/1 |
| Pod status | Error |
| Container restarts | 0 |
| Application exit code | 2 |
| Grafana execution status | FAILED |
| Previous successful metrics | Preserved |
| Last successful timestamp | Preserved |
| Prometheus scrape availability | UP |
| Pushgateway scrape availability | UP |

This demonstrated that an application configuration failure could be observed through the monitoring infrastructure without losing the previous successful analysis results.

### Scenario 7 — Kubernetes Monitoring Recovery

Restore the valid configuration:

```bash
kubectl apply -f k8s/configmap.yaml
```

Verify the restored value:

```bash
kubectl get configmap logsentinel-config \
  -o jsonpath='{.data.REFERENCE_YEAR}'
```

Expected result:

```text
2026
```

If the live ConfigMap still contains the temporary invalid value, restore it explicitly:

```bash
kubectl patch configmap logsentinel-config \
  --type merge \
  -p '{"data":{"REFERENCE_YEAR":"2026"}}'
```

Recreate the Job:

```bash
kubectl delete job logsentinel-job

kubectl apply -f k8s/job.yaml
```

Wait for successful completion:

```bash
kubectl wait --for=condition=complete \
  job/logsentinel-job --timeout=120s
```

Retrieve the application output:

```bash
kubectl logs job/logsentinel-job
```

Observed results:

| Validation | Result |
| --- | --- |
| Reference year | 2026 |
| Job status | Complete |
| Job completions | 1/1 |
| Pod status | Completed |
| Container restarts | 0 |
| Job duration | 14 seconds |
| Total processed events | 15 |
| Failed logins | 13 |
| Successful logins | 2 |
| Security alerts | 2 |
| Metrics publication | Successful |
| Grafana execution status | SUCCESS |

The recovery was completed without modifying the Python application, rebuilding the container image, or changing the Job manifest.

The recorded Job duration represents a single execution and is not a performance benchmark.

### Validated Application Lifecycle

```text
        SUCCESS
           |
           v
   Controlled Failure
           |
           v
         FAILED
           |
           v
   Configuration Restored
           |
           v
        SUCCESS
```

### Final Validation Summary

| Validation area | Result |
| --- | --- |
| Successful end-to-end execution | Passed |
| Deployed security configuration | Passed |
| Controlled failure handling | Passed |
| Recovery validation | Passed |
| Static security analysis | Passed |
| Dependency consistency | Passed |
| Repository structure inspection | Passed |

These scenarios validate the tested application and monitoring lifecycle in the local development environment.

Recovery is manual, and the tests do not demonstrate automatic recovery, high availability, or comprehensive fault tolerance.

---

## Monitoring Infrastructure Security Assessment

The external monitoring images were assessed separately using Trivy.

The assessment focused on fixable HIGH and CRITICAL vulnerability findings.

### Pushgateway Vulnerability Assessment

An initial assessment of Pushgateway v1.11.1 identified:

| Severity | Fixable findings |
| --- | ---: |
| HIGH | 48 |
| CRITICAL | 1 |
| Total | 49 |

An updated Pushgateway image was assessed and selected.

| Severity | Initial image | Updated image |
| --- | ---: | ---: |
| HIGH | 48 | 2 |
| CRITICAL | 1 | 0 |
| Total | 49 | 2 |

The updated image reduced detected fixable HIGH and CRITICAL findings by approximately 95.9%.

The remaining HIGH findings were associated with Go networking dependencies.

### External Monitoring Image Assessment

The following results were obtained during the local monitoring infrastructure assessment between 29 November and 2 December 2026.

| Component | Fixable HIGH | Fixable CRITICAL |
| --- | ---: | ---: |
| Pushgateway | 2 | 0 |
| Prometheus | 2 | 0 |
| Grafana | 18 | 0 |
| LogSentinel | 0 | 0 |

The findings represent package-level vulnerability occurrences rather than necessarily unique CVEs.

The assessment used Trivy v0.76.2.

### Risk Treatment

The monitoring images were retained for controlled local development and integration testing.

The following measures were implemented:

- Pinning monitoring images by digest.
- Binding published monitoring ports to the host loopback interface.
- Using a dedicated Docker monitoring network.
- Mounting configuration files in read-only mode.
- Separating persistent data from version-controlled configuration.
- Using Grafana authentication.
- Avoiding credentials in committed provisioning files.
- Maintaining the existing LogSentinel application security gate.
- Documenting residual vulnerability findings.

A preliminary keyword-based inspection of the monitoring configuration files found no matches for common credential and secret-related patterns.

This inspection does not replace dedicated secret scanning.

### Security Assessment Limitations

The external monitoring images still contained known fixable HIGH severity findings at the time of assessment.

The local risk treatment does not constitute production approval or demonstrate that the vulnerabilities cannot be exploited.

Prometheus and Pushgateway do not currently use TLS or authentication in this local deployment.

The monitoring network does not enforce comprehensive network isolation.

Image digest pinning ensures image identity but does not guarantee image security or automatically apply future security updates.

The external monitoring images should be reassessed and updated before any production deployment.

---

## Relational Database Integration

PostgreSQL provides persistent, structured storage for the results of individual LogSentinel batch executions. It complements rather than replaces Prometheus and Grafana.

### Architecture and Data Model

The Python database module (`src/logsentinel/database.py`) uses Psycopg 3 and direct parameterised SQL instead of an ORM. Database schema, permissions and analytical queries are maintained separately in the `database/` directory.

```mermaid
erDiagram
    RUNS ||--o{ EVENTS : contains
    RUNS ||--o{ ALERTS : generates
    ALERTS ||--o{ ALERT_USERS : targets
    RUNS {
        bigint run_id PK
        timestamptz executed_at
        text status
        double duration_seconds
    }
    EVENTS {
        bigint event_id PK
        bigint run_id FK
        timestamp timestamp
        text username
        inet source_ip
        boolean success
    }
    ALERTS {
        bigint alert_id PK
        bigint run_id FK
        text rule_id
        inet source_ip
        integer failed_attempts
    }
    ALERT_USERS {
        bigint alert_id PK,FK
        text username PK
    }
```

| Table | Responsibility |
| --- | --- |
| `runs` | Execution identity, timestamp, status and processing duration |
| `events` | Parsed authentication records belonging to a run |
| `alerts` | Detection results belonging to a run |
| `alert_users` | Individual targeted usernames associated with an alert |

The composite primary key of `alert_users` prevents duplicate usernames within an alert. The unique constraint on `(run_id, rule_id, source_ip)` prevents duplicate alerts for the same rule and address within one execution. The same address may trigger different rules or appear in different executions.

### Integrity Constraints and Indexes

- Identity-generated primary keys for runs, events and alerts.
- Foreign keys with cascading deletion from runs to events and alerts, and from alerts to targeted usernames.
- NOT NULL constraints on required fields.
- CHECK constraints for valid run status, finite non-negative duration, non-empty trimmed usernames and rule identifiers, positive alert counts and host-only IPv4/IPv6 addresses.
- PostgreSQL `INET` storage for source addresses; the parser canonicalises equivalent address representations and rejects scoped IPv6 addresses.
- Execution timestamps use `TIMESTAMPTZ`; parsed log timestamps use `TIMESTAMP WITHOUT TIME ZONE` because the source format does not provide timezone information.

Eight explicit B-tree indexes support filtering by execution time, run identifier, event timestamp, source address, username and detection rule. Together with five constraint-backed indexes, the schema contains thirteen indexes. Composite indexes also support lookups on their leading columns.

The database does not independently verify detection thresholds, alert-to-event count consistency or the presence of at least one targeted account per alert. These remain application responsibilities.

### Local PostgreSQL Deployment

Validated environment: PostgreSQL 17.12 on Debian Bookworm, Docker, a dedicated bridge network and a named persistent volume. The following instructions are intended for a fresh local installation. Inspect existing resources before running them; do not overwrite existing credentials or remove an existing data volume.

Build the database image from the digest-pinned base and package upgrades defined in `database/Dockerfile`:

```bash
docker build -t logsentinel-postgres:17.12 -f database/Dockerfile database/
docker network create logsentinel-database
docker volume create logsentinel-postgres-data
```

Generate local administrator credentials without printing the password:

```bash
(umask 077; set -C; {
  printf 'POSTGRES_DB=logsentinel\n'
  printf 'POSTGRES_USER=logsentinel_admin\n'
  printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 32)"
  printf 'POSTGRES_INITDB_ARGS=--auth-local=scram-sha-256 --auth-host=scram-sha-256\n'
} > .env.postgres)
```

```bash
docker run -d \
  --name logsentinel-postgres \
  --network logsentinel-database \
  --env-file .env.postgres \
  -p 127.0.0.1:5432:5432 \
  -v logsentinel-postgres-data:/var/lib/postgresql/data \
  --health-cmd='pg_isready -U logsentinel_admin -d logsentinel' \
  --health-interval=10s --health-timeout=5s \
  --health-retries=5 --health-start-period=30s \
  logsentinel-postgres:17.12
```

Check `docker ps` and `docker logs logsentinel-postgres` before proceeding. Initialization arguments only apply to an empty data directory. Existing installations require separate authentication configuration and verification. The fresh SCRAM initialization procedure has not yet been independently rerun from an empty volume.

### Application Credentials and Permissions

Create a private application environment file using the public template as a reference. The following command generates the validated configuration with a random password and refuses to overwrite an existing file:

```bash
(umask 077; set -C; {
  printf 'DB_HOST=127.0.0.1\nDB_PORT=5432\nDB_NAME=logsentinel\nDB_USER=logsentinel_app\n'
  printf 'DB_PASSWORD=%s\n' "$(openssl rand -hex 32)"
  printf 'DB_CONNECT_TIMEOUT=5\n'
} > .env)
```

Connect as administrator:

```bash
docker exec -it logsentinel-postgres sh -c 'PGPASSWORD="$POSTGRES_PASSWORD" psql -U logsentinel_admin -d logsentinel -v ON_ERROR_STOP=1'
```

In psql, create the application role and set its password using `\password`. Enter the password from the private `.env` file when prompted; do not include it in SQL scripts or shell history.

```sql
CREATE ROLE logsentinel_app WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
\password logsentinel_app
REVOKE ALL ON DATABASE logsentinel FROM PUBLIC;
GRANT CONNECT ON DATABASE logsentinel TO logsentinel_app;
GRANT USAGE ON SCHEMA public TO logsentinel_app;
\q
```

Apply the schema and permissions in order:

```bash
for file in schema.sql permissions.sql; do
  docker exec -i logsentinel-postgres \
    sh -c 'PGPASSWORD="$POSTGRES_PASSWORD" psql -U logsentinel_admin -d logsentinel -v ON_ERROR_STOP=1' \
    < "database/$file" || break
done
```

These scripts initialise a new schema; they are not migration scripts and should not be reapplied blindly to an existing database.

| Configuration variable | Local value or purpose |
| --- | --- |
| DB_HOST | 127.0.0.1 |
| DB_PORT | 5432 |
| DB_NAME | logsentinel |
| DB_USER | logsentinel_app |
| DB_PASSWORD | Private application credential |
| DB_CONNECT_TIMEOUT | 5 seconds |

The application role has CONNECT, schema USAGE, and SELECT and INSERT on the four application tables. UPDATE, DELETE, TRUNCATE and schema creation are not granted. Administrative operations remain separate. This is an append-oriented permission model, not an immutable audit log.

The existing local instance was hardened by replacing trust authentication with SCRAM-SHA-256 and verifying password authentication. Incorrect credentials were rejected. Private environment files are excluded from Git and Docker build contexts; `.env.example` contains no password. Environment variables remain accessible to sufficiently privileged local processes. TLS is not configured.

### Python Persistence and Transaction Management

```text
Parse logs -> Detect alerts -> Generate report -> Measure processing duration
                                                       |
                                                --database enabled?
                                                       |
                                               PostgreSQL transaction
                                                       |
                                  Insert run -> events -> alerts -> alert_users
                                                       |
                                                Commit or rollback
                                                       |
                                               Optional metrics publication
```

Psycopg parameter binding separates SQL statements from data values. Connection and cursor context managers support resource cleanup and transaction management. A successful persistence operation commits the related records together; a failed operation rolls back the transaction rather than retaining a partial batch.

The CLI reports database persistence failure and exits with status 1 when the tested database failure occurs. Database commits and metrics publication are separate operations; a later metrics publication failure cannot undo an already committed database transaction.

### SQL Analytics and Investigation

The version-controlled `database/queries.sql` contains execution summaries, failed authentication counts by source address, targeted account rankings, alert summaries by detection rule, incident investigation joins and an execution-plan inspection.

Run the queries with the application role:

```bash
(
  set -a
  source .env
  set +a
  docker exec -i -e PGPASSWORD="$DB_PASSWORD" logsentinel-postgres \
    psql -h 127.0.0.1 -U logsentinel_app -d logsentinel \
    -v ON_ERROR_STOP=1 -P pager=off < database/queries.sql
)
```

Observed results for sample run 11 on 7 December 2026:

| Measure | Result |
| --- | ---: |
| Stored runs | 1 |
| Stored events | 15 |
| Failed logins | 13 |
| Successful logins | 2 |
| Failed login rate | 86.67% |
| Stored alerts | 2 |
| Alert-user associations | 10 |

| Source IP | Failed attempts | Distinct targeted users |
| --- | ---: | ---: |
| 203.0.113.42 | 10 | 5 |
| 198.51.100.17 | 2 | 1 |
| 192.0.2.55 | 1 | 1 |

Both LS-001 and LS-002 generated an alert for `203.0.113.42`, each containing five failed attempts and five targeted accounts. These alerts can refer to overlapping events; summing their counts does not establish a unique event count. Run identifiers are generated dynamically and may contain gaps after rollback.

`EXPLAIN ANALYZE` showed a Bitmap Index Scan on `idx_events_source_ip` followed by a Bitmap Heap Scan and a run identifier filter. The observed execution time was 1.134 ms for ten matching records. This demonstrates index usage for the tested query, not a general performance benchmark. The current event-based summary omits runs with no events.

### Database Testing and Validation

Local validation included schema creation, representative NOT NULL, CHECK, foreign key and uniqueness violations, transaction rollback, role permissions, successful persistence and controlled database failure. A temporary persistence record survived container replacement using the same named volume.

A dedicated `logsentinel_test` database is used for live integration testing. Never run destructive test cleanup against the application database.

To initialise a new test database on the local server:

```bash
docker exec logsentinel-postgres sh -c 'PGPASSWORD="$POSTGRES_PASSWORD" createdb -U logsentinel_admin logsentinel_test'
for file in schema.sql permissions.sql; do
  docker exec -i logsentinel-postgres \
    sh -c 'PGPASSWORD="$POSTGRES_PASSWORD" psql -U logsentinel_admin -d logsentinel_test -v ON_ERROR_STOP=1' \
    < "database/$file" || break
done
docker exec -i logsentinel-postgres \
  sh -c 'PGPASSWORD="$POSTGRES_PASSWORD" psql -U logsentinel_admin -d logsentinel_test -v ON_ERROR_STOP=1' <<'SQL'
REVOKE ALL ON DATABASE logsentinel_test FROM PUBLIC;
GRANT CONNECT ON DATABASE logsentinel_test TO logsentinel_app;
GRANT USAGE ON SCHEMA public TO logsentinel_app;
SQL
```

Run the integration-enabled suite:

```bash
(
  set -a
  source .env
  set +a
  export DB_NAME=logsentinel_test
  export RUN_DB_INTEGRATION=1
  python -m pytest -q
)
```

Latest observed full local result before final test-environment adjustments: **96 passed in 10.80s**. Bandit reported zero issues across 598 scanned lines with no skipped lines or files, and `pip check` reported no broken requirements. The test database was subsequently cleaned independently of the application database. The updated GitHub Actions database integration configuration still requires remote validation.

### Database Image Security Assessment

The official PostgreSQL 17 Bookworm, Trixie and Alpine variants were compared using Trivy. Bookworm was selected for local compatibility and its lower observed count of fixable HIGH/CRITICAL findings in that assessment. Finding counts alone do not establish comparative security.

| Fixable findings (5 December 2026 assessment) | Base Bookworm | Patched image |
| --- | ---: | ---: |
| Debian packages | 7 | 0 |
| Go dependencies in gosu | 26 | 26 |
| Total | 33 | 26 |

The database Dockerfile upgrades affected PAM, zstd and zlib packages. The remaining gosu findings comprise 25 HIGH and one CRITICAL finding. A full scan of the patched image also reported 94 Debian HIGH/CRITICAL findings without available fixes according to the scanner, for 120 total findings across the assessed components. These are package-level findings, not unique CVE counts.

The residual findings are documented rather than suppressed. The database is retained for controlled local development with loopback port binding, a dedicated network, password authentication and least-privilege access. These controls do not establish non-exploitability or production readiness. Reassessment and remediation are required before production deployment. The existing application image security gate is not weakened.

### Database Operational Management

```bash
docker stop logsentinel-postgres
docker start logsentinel-postgres
```

The named volume retains database files across container replacement. It is not a backup. Do not remove the volume unless the stored data is intentionally being discarded. Backup and restore testing, automated migrations, TLS, production secrets management and database-enabled Kubernetes execution remain future work.


---

## Operational Management

### Stop the Monitoring Infrastructure

```bash
docker stop logsentinel-grafana-test

docker stop logsentinel-prometheus

docker stop logsentinel-pushgateway
```

Stopping the containers preserves the configured Docker volumes.

### Restart the Monitoring Infrastructure

```bash
docker start logsentinel-pushgateway

docker start logsentinel-prometheus

docker start logsentinel-grafana-test
```

Verify container status:

```bash
docker ps
```

Verify service health:

```bash
curl -f http://localhost:9091/-/healthy

curl -f http://localhost:9090/-/ready

curl -f http://localhost:3001/api/health
```

Because Pushgateway does not currently use persistent storage, execute LogSentinel again after restarting it.

### Remove the Kubernetes Workload

Remove the Job and its associated Pod:

```bash
kubectl delete -f k8s/job.yaml
```

Remove the ConfigMap:

```bash
kubectl delete -f k8s/configmap.yaml
```

To execute the Job again, ensure that the required image is available in the node and that the monitoring infrastructure is running.

Reapply the ConfigMap and Job manifests in that order.

### Remove the LogSentinel Metric Group

When permanently decommissioning the monitored batch application, its Pushgateway metric group can be explicitly removed:

```bash
curl -X DELETE \
  http://localhost:9091/metrics/job/logsentinel
```

This removes the current metric group from Pushgateway.

Previously collected Prometheus samples remain subject to the configured retention policy.

### Remove Monitoring Containers

If the monitoring containers are no longer required:

```bash
docker stop \
  logsentinel-grafana-test \
  logsentinel-prometheus \
  logsentinel-pushgateway
```

```bash
docker rm \
  logsentinel-grafana-test \
  logsentinel-prometheus \
  logsentinel-pushgateway
```

The named volumes are intentionally retained.

They should only be deleted when their stored data is no longer required.

The original manually configured Grafana backup container and its volume are not affected by these commands.

---

## Current Limitations

LogSentinel is an early-stage engineering project with several known limitations.

### Log Parsing and Detection

- SSH log parsing supports a limited set of password authentication formats.
- SSH syslog timestamps require an explicit reference year through the `--year` CLI argument.
- Log files spanning December and January are not yet handled with automatic year rollover detection.
- Unsupported and malformed log entries are skipped rather than stored for further inspection.
- Detection thresholds are configurable in Python code but are not yet exposed through external configuration files or CLI arguments.
- Detection rules identify suspicious patterns but do not independently confirm attacks.
- Log ingestion is file-based rather than continuous or real-time.

### Data Management

- Persistence is opt-in and currently validated through local Python execution.
- Reprocessing the same input creates a new run rather than deduplicating across runs.
- Failed executions are not guaranteed to have persistent run records.
- Database migrations, backup and restore, retention policies, TLS and connection pooling are not implemented.
- PostgreSQL and Pushgateway do not share a distributed transaction.
- Kubernetes database connectivity has not yet been validated.
- The application does not yet expose a REST API.
- There is no dedicated investigation interface for individual security events.
- Prometheus stores aggregated metrics rather than individual authentication records.

### Kubernetes and Infrastructure

- Kubernetes execution has been validated in a local, single-node development environment only.
- Kubernetes resource settings have not yet been optimised through load testing.
- Kubernetes configuration and runtime security tests are performed manually and are not yet integrated into CI.
- Kubernetes-to-Pushgateway connectivity depends on the validated Docker Desktop networking configuration.
- The monitoring infrastructure is deployed outside Kubernetes.
- The complete monitoring stack has not yet been independently validated through a fresh installation from an empty environment.
- PostgreSQL volume persistence was validated across container replacement; dedicated monitoring-volume persistence tests remain pending.
- Deployment automation is not yet implemented through Docker Compose or a dedicated Infrastructure as Code framework.

### Monitoring and Observability

- Application metrics represent the latest successful batch rather than cumulative processing totals.
- Pushgateway metrics do not automatically expire.
- Pushgateway currently stores metrics in memory.
- Pushgateway restarts require metrics to be republished.
- Recovery procedures are manual.
- Concurrent batch executions using the same grouping key are not explicitly coordinated.
- Not every possible application failure is guaranteed to publish a failure status.
- Abrupt process termination and some unexpected exceptions may leave the previous reported execution status unchanged.
- Monitoring publication error handling does not cover every possible malformed endpoint or protocol failure.
- The execution status panel requires improved No data colour handling.
- Prometheus self-monitoring is not an independent external availability check.
- Alertmanager and automated notification policies are not yet implemented.
- Centralised log aggregation and distributed tracing are not yet implemented.
- Performance benchmarks and service-level objectives have not yet been established.

### Security and Software Delivery

- The CI pipeline implements automated testing and security scanning, but not continuous delivery or automated deployment.
- The application security gate does not block vulnerability findings for which no fix is available.
- External monitoring and PostgreSQL images are not covered by the application image security gate.
- PostgreSQL has documented residual vulnerability findings and is restricted to local development.
- External monitoring images contain documented residual vulnerability findings.
- Prometheus and Pushgateway do not currently use TLS or authentication.
- Comprehensive network isolation and network policies are not yet implemented.
- Dedicated automated secret scanning is not yet implemented.
- Dynamic application security testing (DAST) is not currently implemented.
- Dependency pinning does not yet include a complete hash-verified lockfile.
- The project is not a production-ready, highly available, or distributed monitoring system.

---

## Roadmap

### Next Development Phase — Data Management and Application Services

The next development phase focuses on extending LogSentinel from a batch security analysis application into a more complete security data processing and investigation platform.

```text
                    SSH Authentication Logs
                              |
                              v
                         LogSentinel
                              |
                   +----------+----------+
                   |                     |
                   v                     v
            Operational Metrics    Security Events
                   |               and Alerts
                   |                     |
                   v                     v
              Pushgateway           PostgreSQL
                   |                     |
                   v              +------+------+
               Prometheus         |             |
                   |              v             v
                   v           FastAPI       Jupyter
                Grafana           |
                                  v
                           Web Interface
```

The proposed architecture separates operational monitoring from persistent security event storage.

Prometheus and Grafana will continue to provide aggregated metrics and operational observability.

PostgreSQL now provides structured storage for individual security events, alerts, and application execution records.

### Step 12 — Relational Database Integration

Implemented and locally validated: PostgreSQL deployment, relational schema, constraints, indexes, Psycopg persistence, SQL analysis, transaction handling, least-privilege access and database tests. Remote CI validation of this phase remains pending.

### Step 13 — REST API Development

Planned technology:

- FastAPI.

Planned objectives:

- Expose structured security data through REST endpoints.
- Implement request and response validation.
- Retrieve application execution records.
- Retrieve and filter security events.
- Retrieve and filter generated alerts.
- Introduce API documentation.
- Implement API integration tests.

### Step 14 — Security Investigation Interface

Planned technologies:

- HTML.
- CSS.
- JavaScript.

Planned objectives:

- Develop a lightweight web interface.
- Retrieve structured security data from the REST API.
- Display individual security events.
- Display generated alerts.
- Implement basic filtering and investigation functionality.
- Complement the existing Grafana monitoring dashboard.

### Step 15 — Exploratory Data Analysis

Planned technologies:

- Jupyter Notebook.
- pandas.
- Python data visualisation libraries.

Planned objectives:

- Retrieve security data from PostgreSQL.
- Perform exploratory data analysis.
- Analyse authentication patterns.
- Analyse failed login distributions.
- Investigate detection rule results.
- Explore temporal and statistical characteristics of authentication activity.
- Document reproducible analytical workflows.

### Longer-Term Improvements

- Further SSH log parsing and timestamp handling improvements.
- External configuration for detection rules.
- Additional authentication detection rules.
- Improved Linux log ingestion.
- Structured logging and centralised log aggregation.
- Automated monitoring notifications.
- Further Kubernetes security validation and automated policy checks.
- Resource profiling and performance testing.
- Infrastructure as Code and deployment automation.
- Continuous delivery and automated deployment.
- Improved monitoring infrastructure security.
- Statistical and machine learning-based anomaly detection.
- Further packaging and distributed execution capabilities.

Steps 13–15 and longer-term improvements represent planned functionality. Step 12 is implemented locally, pending final remote CI validation.

---

## Engineering Focus

LogSentinel is an evolving security engineering project used to explore:

- Linux systems and authentication logs.
- Security monitoring and detection engineering.
- Modular Python software development.
- Automated testing and regression prevention.
- Dependency management.
- Continuous integration and development automation.
- Shift-left security and DevSecOps practices.
- Static application security testing.
- Container vulnerability assessment and remediation.
- Docker containerisation and Kubernetes orchestration.
- Least-privilege container execution.
- Kubernetes resource management.
- Container runtime security hardening.
- Configuration management and failure recovery.
- Infrastructure troubleshooting and software reliability.
- Application metrics instrumentation.
- Batch workload observability.
- Prometheus monitoring and PromQL.
- Grafana dashboard development.
- Configuration as Code.
- Reproducible infrastructure configuration.
- Relational data modelling and SQL analytics.
- PostgreSQL administration and least-privilege database access.
- Transactional Python database integration.
- Statistical approaches to anomaly detection.

The project follows an incremental development approach, combining practical implementation, automated validation, security assessment, architectural decisions, and technical documentation.

Its objective is to develop a practical understanding of the complete software engineering lifecycle, from application development and testing to secure deployment, operational monitoring, and future data-driven security analysis.
