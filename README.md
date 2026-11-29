
# LogSentinel

LogSentinel is a personal Python-based security engineering project for analysing Linux SSH authentication logs and detecting suspicious activity through configurable, rule-based detection.

The project combines security log analysis, detection engineering, automated testing, DevSecOps practices, container security, and Kubernetes orchestration.

It provides a hands-on environment for exploring secure software development, infrastructure automation, and reproducible application execution.

> **Status:** v0.1 — Functional prototype with two detection rules, a command-line interface, 40 automated tests, security-focused CI, Docker support, and validated local Kubernetes execution with resource controls, runtime hardening, and external configuration.

## Technology Stack

| Area | Technologies |
| --- | --- |
| Programming | Python |
| Systems & Networking | Linux, SSH, IPv4, IPv6 |
| Automated Testing | pytest |
| Version Control | Git, GitHub |
| Continuous Integration | GitHub Actions |
| Static Application Security Testing | Bandit |
| Container Vulnerability Scanning | Trivy |
| Containerisation | Docker |
| Container Orchestration | Kubernetes |
| Container Runtime | containerd |

## Current Features

- Parse SSH authentication logs containing successful and failed password attempts.
- Convert valid log entries into structured `SecurityEvent` objects.
- Validate IPv4 and IPv6 source addresses.
- Validate SSH service identifiers, process identifiers, usernames, and port numbers.
- Skip malformed or unsupported log entries.
- Group failed authentication attempts by source IP.
- Detect suspicious activity using configurable thresholds and sliding time windows.
- Generate alerts through two detection rules: **LS-001** and **LS-002**.
- Produce summary reports of authentication activity.
- Analyse log files through a command-line interface (CLI).
- Validate application behaviour through 40 automated tests.
- Perform static application security testing with Bandit.
- Scan Docker images for known vulnerabilities using Trivy.
- Enforce an automated container vulnerability security gate in CI.
- Execute the application in a Docker container.
- Execute and validate batch workloads on a local Kubernetes cluster.
- Run containers as a dedicated non-root user.
- Configure Kubernetes CPU and memory requests and limits.
- Enforce container runtime security restrictions.
- Disable automatic Service Account token mounting.
- Externalise application configuration through Kubernetes ConfigMaps.
- Validate configuration failure and recovery.
- Perform manual runtime security validation.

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

## Application Architecture

```text
SSH Authentication Logs
          |
          v
      Log Parser
          |
          v
    SecurityEvent
          |
          +------------------+
          |                  |
          v                  v
   Detection Engine      Reporting
      /       \              |
     v         v             v
  LS-001     LS-002     Summary Report
     \         /
      v       v
    SecurityAlert
          |
          v
      CLI Output
```

The application separates log parsing, event models, detection rules, configuration, reporting, and CLI execution into individual Python modules.

This modular architecture supports maintainability, independent testing, and future extensions.

## Project Structure

```text
logsentinel/
├── .github/
│   └── workflows/
│       └── tests.yml
├── data/
│   └── security.log
├── k8s/
│   ├── configmap.yaml
│   └── job.yaml
├── src/
│   └── logsentinel/
│       ├── __init__.py
│       ├── config.py
│       ├── detection.py
│       ├── main.py
│       ├── models.py
│       ├── parser.py
│       └── reporting.py
├── tests/
│   ├── test_cli.py
│   ├── test_config.py
│   ├── test_detection.py
│   └── test_parser.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements-dev.txt
└── README.md
```

## Running LogSentinel

### Requirements

- Python 3.11 or a compatible newer version.
- pip and venv for the local development environment.
- Docker for containerised execution (optional).
- Kubernetes and kubectl for local orchestration (optional).
- Trivy for manual container vulnerability scanning (optional).

### Local Execution

From the project root, create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run LogSentinel using the included sample data:

```bash
python -m src.logsentinel.main --year 2026
```

Or specify an input log file:

```bash
python -m src.logsentinel.main --input data/security.log --year 2026
```

The `--year` argument is required because traditional SSH syslog timestamps do not include a year. LogSentinel uses the supplied reference year to construct complete event timestamps and support reproducible analysis.

Display available CLI options:

```bash
python -m src.logsentinel.main --help
```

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

Both detection rules are triggered by the included sample dataset.

The same functional results have been validated through local Python execution, Docker, and Kubernetes.

## Automated Testing

LogSentinel uses **pytest** to validate parsing, detection, configuration, and CLI behaviour.

Run the test suite:

```bash
python -m pytest -q
```

**Current test results: 40 tests passing.**

The test suite covers:

- SSH authentication log parsing.
- Invalid and malformed input handling.
- IPv4 and IPv6 validation.
- Username validation.
- SSH service and process identifier validation.
- Port number validation.
- Detection thresholds and sliding time windows.
- Configuration validation.
- CLI execution and input handling.
- Explicit reference year handling and CLI argument validation.

Automated testing supports regression prevention and incremental application development.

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
- Version-pinned Python development dependencies.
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

The initial Bandit scan completed with no reported security findings.

The CI workflow fails if Bandit reports security issues under its configured scanning policy.

### Container Vulnerability Scanning

Trivy analyses the Docker image for known vulnerabilities in operating system packages and supported language dependencies.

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

## Docker

LogSentinel can be executed inside a Docker container, providing a consistent and isolated application environment.

The Docker image uses **Python 3.14-slim** and includes the application source code and sample dataset.

### Build the Image

```bash
docker build --pull -t logsentinel:dev .
```

### Run the Container

```bash
docker run --rm logsentinel:dev \
  python -m src.logsentinel.main --year 2026
```

### Container Security and Hardening

The Docker image has been reviewed and hardened based on vulnerability findings identified through Trivy.

Implemented measures include:

- Using a slim Python base image.
- Updating the base image during builds.
- Upgrading the affected `libzstd1` operating system package.
- Removing pip from the final runtime filesystem because LogSentinel does not require external Python runtime dependencies.
- Removing temporary APT package lists.
- Creating a dedicated non-root runtime user and group.
- Using fixed UID and GID values for consistent Docker and Kubernetes execution.
- Rebuilding and rescanning the image after remediation.
- Validating application functionality after security-related changes.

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

These figures represent package-level vulnerability findings, not necessarily unique CVEs. Results may change as base images, packages, and vulnerability databases evolve.

## Kubernetes

LogSentinel supports containerised batch execution on a local Kubernetes cluster.

The application is deployed as a **Kubernetes Job** rather than a Deployment because it processes a finite log dataset, generates security alerts and summary reports, and terminates after execution.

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
                v
       LogSentinel Container
                |
                v
     Log Analysis and Detection
                |
                v
       Alerts and CLI Report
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
- The reference year argument supplied through a ConfigMap.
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

This procedure is specific to the validated local environment. Other Kubernetes environments may require a different image-loading mechanism or an accessible container registry.

### Execute the Kubernetes Job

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

The results matched the output obtained through Docker execution.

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

The application does not require write access to its root filesystem because it reads log data and produces its results through standard output.

Explicitly mounted writable volumes are not automatically made read-only by this setting.

### Service Account Token Hardening

The Pod specification disables automatic Service Account token mounting:

```yaml
automountServiceAccountToken: false
```

LogSentinel does not require Kubernetes API access to analyse authentication logs.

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
```

The Job retrieves the reference year through an environment variable:

```yaml
args: ["--year", "$(REFERENCE_YEAR)"]

env:
  - name: REFERENCE_YEAR
    valueFrom:
      configMapKeyRef:
        name: logsentinel-config
        key: REFERENCE_YEAR
```

Kubernetes expands the environment variable into the existing CLI argument.

```text
       Kubernetes ConfigMap
       REFERENCE_YEAR: 2026
                 |
                 v
         configMapKeyRef
                 |
                 v
     Container Environment Variable
       REFERENCE_YEAR=2026
                 |
                 v
          CLI Argument
           --year 2026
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

Changes to ConfigMap-backed environment variables require a new container execution. For LogSentinel, this is achieved by recreating the Job.

ConfigMaps are intended for non-sensitive configuration and should not be used to store passwords or authentication credentials.

### Configuration Validation and Recovery

Configuration behaviour was manually validated on 29 November 2026 through positive, negative, and recovery tests.

| Test | REFERENCE_YEAR | Observed result |
| --- | --- | --- |
| Positive configuration test | 2026 | Job completed successfully |
| Negative configuration test | invalid | Job failed and rejected the invalid argument |
| Configuration recovery test | 2026 | Job completed successfully and restored expected results |

#### Negative Configuration Test

The active ConfigMap was temporarily modified without changing the repository manifest:

```bash
kubectl patch configmap logsentinel-config \
  --type merge \
  -p '{"data":{"REFERENCE_YEAR":"invalid"}}'
```

The Job was recreated using the same container image and Job manifest.

```bash
kubectl delete job logsentinel-job
kubectl apply -f k8s/job.yaml

kubectl wait --for=condition=failed \
  job/logsentinel-job --timeout=120s
```

Observed application error:

```text
python -m src.logsentinel.main: error:
argument --year: invalid int value: 'invalid'
```

The Pod entered the `Error` state with zero container restarts.

This demonstrated that the application received the external configuration and rejected the invalid parameter before processing the dataset.

#### Configuration Recovery Test

The original configuration was restored from the repository manifest:

```bash
kubectl apply -f k8s/configmap.yaml

kubectl delete job logsentinel-job
kubectl apply -f k8s/job.yaml

kubectl wait --for=condition=complete \
  job/logsentinel-job --timeout=120s

kubectl logs job/logsentinel-job
```

The application successfully recovered and produced the original functional results:

- 15 processed events.
- 13 failed logins.
- 2 successful logins.
- 2 security alerts.

All three configuration tests were completed without modifying the Python application, rebuilding the container image, or changing the Job manifest.

These tests demonstrate external configuration injection, fail-fast input validation, and configuration recovery.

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

The original LogSentinel Job remained successfully completed, with zero container restarts and the expected application output.

These checks validate the runtime restrictions of an equivalent diagnostic container in the local Kubernetes environment. They do not directly inspect the already terminated LogSentinel application process.

The validation demonstrates the effective application of the tested security controls but does not constitute a comprehensive security audit or production security certification.

### Cleanup

Remove the Kubernetes Job and its associated Pod:

```bash
kubectl delete -f k8s/job.yaml
```

Remove the ConfigMap:

```bash
kubectl delete -f k8s/configmap.yaml
```

To execute the Job again, ensure the required image is available in the node and reapply the ConfigMap and Job manifests in that order.

## Current Limitations

LogSentinel is an early-stage engineering project with several known limitations:

- SSH log parsing supports a limited set of password authentication formats.
- SSH syslog timestamps require an explicit reference year through the `--year` CLI argument.
- Log files spanning December and January are not yet handled with automatic year rollover detection.
- Unsupported and malformed log entries are skipped rather than stored for further inspection.
- Detection thresholds are configurable in Python code but are not yet exposed through external configuration files or CLI arguments.
- External Kubernetes configuration currently covers the reference year only.
- Alerts are printed locally rather than exported as structured records.
- Log ingestion is file-based rather than continuous or real-time.
- Kubernetes execution has been validated in a local, single-node development environment only.
- Kubernetes resource settings have not yet been optimised through load testing.
- Kubernetes configuration and runtime security tests are performed manually and are not yet integrated into CI.
- The CI pipeline implements automated testing and security scanning, but not continuous delivery or automated deployment.
- The security gate does not block vulnerability findings for which no fix is available.
- Dynamic application security testing (DAST) is not currently implemented.
- Operational metrics and monitoring dashboards are not yet implemented.
- The project is not a production-ready or distributed monitoring system.

## Roadmap

Planned improvements include:

1. Further SSH log parsing and timestamp handling improvements.
2. External configuration for detection rules.
3. Additional authentication detection rules.
4. Structured alert output and operational metrics.
5. Further Kubernetes security validation, automated policy checks, and resource profiling.
6. Prometheus and Grafana integration for observability.
7. Infrastructure as Code and deployment automation.
8. Improved Linux log ingestion.
9. Statistical and machine learning-based anomaly detection.
10. Further packaging and distributed execution capabilities.

## Engineering Focus

LogSentinel is an evolving security engineering project used to explore:

- Linux systems and authentication logs.
- Security monitoring and detection engineering.
- Modular Python software development.
- Automated testing and regression prevention.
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
- Observability and operational monitoring.
- Statistical approaches to anomaly detection.

The project follows an incremental development approach, combining practical implementation, automated validation, security assessment, and technical documentation.
