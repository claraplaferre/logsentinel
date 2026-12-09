
# LogSentinel — Operational Reliability Runbook

## 1. Purpose

This runbook defines operational reliability objectives, alerting policies,
incident response procedures and recovery validation for the LogSentinel
monitoring infrastructure.

The objective is to establish a structured approach to operational
reliability based on Site Reliability Engineering (SRE) principles.

---

## 2. Service Level Indicators and Objectives

The following objectives are proposed engineering targets for a local
development environment. They do not represent measured production
guarantees.

| SLI | Proposed SLO | Evaluation window |
| --- | --- | --- |
| Pushgateway scrape availability | >= 99.9% | 30 days |
| Successful execution freshness | Last successful execution within 24 hours | Continuous |
| Monitoring target availability | >= 99.9% per target | 30 days |
| Infrastructure incident recovery time | <= 5 minutes | Per incident |

### 2.1. Availability measurement

Pushgateway scrape availability:

```promql
avg_over_time(up{job="pushgateway"}[30d]) * 100
```

Monitoring target availability:

```promql
avg_over_time(up[30d]) * 100
```

Successful execution freshness, expressed in seconds:

```promql
time() - logsentinel_last_success_timestamp_seconds{job="logsentinel"}
```

### 2.2. Error budget

A 99.9% availability objective corresponds to a theoretical error
budget of 43.2 minutes over a 30-day period.

| Parameter | Value |
| --- | --- |
| Evaluation period | 30 days |
| Availability objective | 99.9% |
| Error budget | 0.1% |
| Equivalent downtime budget | 43.2 minutes |

Scrape availability is a proxy for monitoring endpoint availability,
not a complete measurement of application availability.

Missing samples and insufficient historical coverage must be considered
when interpreting these indicators.

### 2.3. Service Level Agreement

No contractual Service Level Agreement (SLA) is defined because
LogSentinel is a personal engineering project rather than a commercial
service.

---

## 3. Alerting Policies

LogSentinel implements five Prometheus alerting rules to detect
operational failures and security-related conditions.

| Alert | Severity | Operational purpose |
| --- | --- | --- |
| LogSentinelExecutionFailed | Critical | Detect unsuccessful batch executions |
| LogSentinelStaleExecution | Warning | Detect outdated successful executions |
| PushgatewayUnavailable | Critical | Detect monitoring infrastructure failures |
| LogSentinelMetricsMissing | Warning | Detect missing execution telemetry |
| LogSentinelHighFailedLoginRate | Warning | Detect suspicious authentication activity |

The high failed login rate alert is a security signal rather than
a service availability indicator.

---

## 4. Incident Response Procedures

### 4.1. LogSentinelExecutionFailed

**Description:** The latest LogSentinel batch execution failed.

**Response procedure:**

1. Inspect the batch execution output and exit code.
2. Validate input files and execution parameters.
3. Identify and correct the underlying failure.
4. Execute the workload again.
5. Confirm that the execution status metric returns to 1.
6. Verify alert resolution in Prometheus and Alertmanager.

**Recovery validation:**

```promql
logsentinel_last_run_success{job="logsentinel"}
```

Expected value: `1`.

### 4.2. PushgatewayUnavailable

**Description:** Prometheus cannot scrape the Pushgateway endpoint.

**Response procedure:**

1. Inspect the container status and logs.
2. Identify the infrastructure failure.
3. Restore the Pushgateway service.
4. Verify endpoint readiness and Prometheus scrape availability.
5. Republish LogSentinel metrics.
6. Confirm that infrastructure alerts resolve.

**Diagnostic commands:**

```bash
docker ps -a

docker logs --tail 50 logsentinel-pushgateway
```

**Recovery commands:**

```bash
docker start logsentinel-pushgateway

curl -fsS http://127.0.0.1:9091/-/ready
```

**Recovery validation:**

```promql
up{job="pushgateway"}
```

Expected value: `1`.

### 4.3. LogSentinelMetricsMissing

**Description:** Prometheus has no execution status metrics
for LogSentinel.

**Response procedure:**

1. Verify Pushgateway availability.
2. Inspect the latest LogSentinel execution.
3. Validate metric publication.
4. Republish metrics if necessary.
5. Confirm that the missing metrics alert resolves.

**Recovery commands:**

```bash
python -m src.logsentinel.main \
  --input data/security.log \
  --year 2026 \
  --pushgateway http://127.0.0.1:9091
```

**Recovery validation:**

```promql
absent(logsentinel_last_run_success{job="logsentinel"})
```

Expected result: empty vector.

### 4.4. LogSentinelStaleExecution

**Description:** No successful execution has been recorded
within the expected freshness threshold.

**Response procedure:**

1. Inspect the timestamp of the last successful execution.
2. Investigate workload scheduling or execution failures.
3. Restore successful execution.
4. Confirm that the freshness indicator returns within the
   expected threshold.

**Recovery validation:**

```promql
time() - logsentinel_last_success_timestamp_seconds{job="logsentinel"}
```

Expected value: less than 86400 seconds.

### 4.5. LogSentinelHighFailedLoginRate

**Description:** More than 80% of processed events are failed
login attempts.

**Response procedure:**

1. Inspect the failed authentication ratio.
2. Investigate source IP addresses and targeted accounts.
3. Correlate findings with LogSentinel detection rules.
4. Determine whether the activity is expected or suspicious.
5. Escalate confirmed security incidents according to the
   applicable response policy.

**Diagnostic query:**

```promql
logsentinel_failed_logins{job="logsentinel"}
/
logsentinel_events_processed{job="logsentinel"}
```

The alert should resolve when the failed authentication ratio
returns to or below the configured threshold, or when the
dataset contains no processed events.

Missing telemetry must be investigated separately.

---

## 5. Alert Inhibition

When `PushgatewayUnavailable` is active, Alertmanager inhibits
`LogSentinelMetricsMissing`.

This prevents redundant notifications for a dependent symptom
while its underlying infrastructure failure remains active.

The inhibition is automatically removed when the infrastructure
alert resolves.

### 5.1. Incident lifecycle

```mermaid
flowchart TD
    A[Normal operation] --> B[Pushgateway failure]
    B --> C[Critical infrastructure alert]
    C --> D[Missing metrics alert inhibited]
    D --> E[Pushgateway recovery]
    E --> F[Infrastructure alert resolved]
    F --> G[Missing metrics alert active]
    G --> H[Metrics republished]
    H --> I[Operational recovery]
```

### 5.2. Validated alert states

| Scenario | Infrastructure alert | Missing metrics alert |
| --- | --- | --- |
| Normal operation | Inactive | Inactive |
| Pushgateway failure | Active | Suppressed |
| Pushgateway recovery | Resolved | Active |
| Metrics restoration | Inactive | Resolved |

---

## 6. Automated Testing and Validation

Prometheus alerting rules are validated using `promtool`.

The automated test suite contains eight scenarios and seventeen
assertions covering alert activation, resolution and boundary
conditions.

### 6.1. Test coverage

| Test scenario | Assertions | Result |
| --- | --- | --- |
| Failed execution and recovery | 3 | Passed |
| Stale execution | 2 | Passed |
| Pushgateway failure and recovery | 3 | Passed |
| Missing metrics | 2 | Passed |
| Metrics restoration | 2 | Passed |
| High failed login rate and recovery | 3 | Passed |
| Empty dataset | 1 | Passed |
| Exact threshold boundary | 1 | Passed |
| **Total** | **17** | **Passed** |

### 6.2. Runtime validation

The following behaviours have been validated:

- Prometheus configuration validation.
- Alertmanager configuration validation.
- Successful metric publication.
- End-to-end alert delivery to Alertmanager.
- Infrastructure failure detection.
- Alert inhibition.
- Automatic removal of alert inhibition.
- Pushgateway recovery.
- Metrics restoration.
- Missing metrics alert resolution.
- Pending-to-firing alert state transition.

The failed batch execution and stale execution rules have been
validated through automated rule tests. Their runtime validation
is not included in the recorded evidence for this step.

### 6.3. Execute automated tests

```bash
docker run --rm \
  --entrypoint /bin/promtool \
  -v "$PWD/monitoring/prometheus:/etc/prometheus:ro" \
  prom/prometheus@sha256:e04987641b57704f408e31f6373ba4138ecf27cb4a165d24aabb6c38fddd0f06 \
  test rules /etc/prometheus/tests/alert-rules-test.yml
```

Expected result:

```text
SUCCESS
```

Expected exit code: `0`.

---

## 7. Security Assessment

### 7.1. Container hardening

Alertmanager 0.35.1 is deployed with the following security controls:

- Non-root execution using UID and GID 65534.
- Read-only root filesystem.
- All Linux capabilities removed.
- Privilege escalation restrictions.
- CPU and memory resource limits.
- Localhost-only published port.
- Read-only configuration mount.
- Persistent storage volume.
- Container image pinned by digest.

### 7.2. Vulnerability assessment

Trivy identified the following vulnerability in the Alertmanager
container image:

| Parameter | Result |
| --- | --- |
| CVE | CVE-2026-78661 |
| Dependency | golang.org/x/net |
| Installed version | v0.61.0 |
| Fixed version | v0.62.0 |
| Severity | HIGH |
| Affected binaries | alertmanager, amtool |
| Unique vulnerabilities | 1 |
| Total HIGH findings | 2 |
| CRITICAL findings | 0 |
| Security gate exit code | 1 |

The vulnerability affects a dependency embedded in compiled Go
binaries and cannot be resolved through operating system package
updates alone.

The vulnerability remains unresolved in the deployed image.

The deployment is restricted to a local laboratory environment
and is not approved for production use.

### 7.3. Remediation strategy

- Monitor upstream Alertmanager security releases.
- Identify an image containing the corrected dependency.
- Perform a new vulnerability assessment.
- Validate configuration compatibility.
- Execute automated alerting rule tests.
- Repeat runtime integration and recovery validation.

---

## 8. Operational Limitations

The current implementation has the following limitations:

- TLS and authentication are not implemented.
- High availability is not implemented.
- External notification delivery is not implemented.
- The Alertmanager image contains an unresolved HIGH vulnerability.
- The proposed SLOs have not been validated over a complete
  30-day observation window.
- Incident recovery targets have not been formally benchmarked.
- Scrape availability does not represent complete application
  availability.
- Pushgateway metrics are not persisted across container restarts
  in the current deployment.
- No contractual SLA is defined.

The local receiver validates alert routing but does not deliver
notifications to external incident management systems.

---

## 9. Operational Interfaces

| Component | Local endpoint |
| --- | --- |
| Prometheus | http://127.0.0.1:9090 |
| Prometheus Alerts | http://127.0.0.1:9090/alerts |
| Pushgateway | http://127.0.0.1:9091 |
| Alertmanager | http://127.0.0.1:9093 |
| Grafana | http://127.0.0.1:3001 |
| Jaeger | http://127.0.0.1:16686 |

---

## 10. Conclusion

The LogSentinel monitoring infrastructure integrates metrics
collection, visualisation, distributed tracing and automated
alert management.

The implementation demonstrates practical Site Reliability
Engineering principles through:

- Service level indicators and objectives.
- PromQL-based alerting policies.
- Infrastructure failure detection.
- Root-cause-oriented alert inhibition.
- Controlled failure injection.
- Operational recovery validation.
- Automated alerting rule testing.
- Security risk assessment.
- Structured incident response procedures.

This establishes a foundation for further infrastructure automation,
operational reliability improvements and GitOps integration.
