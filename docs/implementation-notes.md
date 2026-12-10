# Implementation notes — December 2026

These notes supplement the historical engineering record. They describe the incrementally validated local environment, not a fully tested clean-install guide.

## REST API

FastAPI exposes `/health`, `/ready`, `/api/v1/runs`, `/api/v1/runs/{run_id}`, `/api/v1/events`, `/api/v1/alerts`, `/api/v1/alerts/{alert_id}` and `/api/v1/statistics`. Statistics requires a run ID. List endpoints support bounded pagination and applicable filters. Database errors return generic HTTP 503 responses. The API uses a separate read-only database role (`logsentinel_api`) and `database/api_permissions.sql`.

For an existing database, create the API login as administrator with no superuser, database creation, role creation, replication or bypass-RLS privileges. Set its password interactively using psql `\password`, grant CONNECT on the intended database and USAGE on public, then apply `database/api_permissions.sql` to that database. Use a private `.env.api` with DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD and DB_CONNECT_TIMEOUT; never commit credentials. Start the API using the root README command. Integration tests require the separate `logsentinel_test` database; consult the CI workflow and `database/api_test_seed.sql` for setup.

## Tracing

Set `LOGSENTINEL_TRACING_ENABLED=true` and `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://127.0.0.1:4318/v1/traces` before starting the local API with a running Jaeger collector. The Jaeger image build is in `monitoring/jaeger/Dockerfile`. The local UI was exposed on port 16686. FastAPI and Psycopg instrumentation produced request and database spans; health/readiness endpoints are excluded. Selected HTTP URL attributes have query data removed or redacted. SQL parameter capture is disabled. Existing traces and other logging channels are not automatically sanitised. No multi-service propagation, durable trace retention or production exporter security is claimed.

## Monitoring changes since the historical snapshot

Prometheus now loads the entire `monitoring/prometheus/` directory at `/etc/prometheus:ro`, not just the configuration file. This is required for the alert rule and test files. The historical single-file mount command is obsolete. The local Prometheus container uses its existing named volume, seven-day retention and 500 MB retention size setting. Never start the old backup container concurrently against the same volume.

Alertmanager is connected to the monitoring network and exposed on loopback port 9093. Its local receiver has no external notification integration. See `monitoring/runbooks/operational-reliability.md` for rule behaviour, incident response, SLO targets and residual risk. Pushgateway restart requires a fresh metrics publication.

### Rule validation in a restricted environment

The running Prometheus container has a read-only root filesystem. `promtool test rules` needs writable temporary storage; use a disposable container instead of weakening the service:

```bash
docker run --rm --network none --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=128m \
  --cap-drop ALL --security-opt no-new-privileges:true \
  --entrypoint /bin/promtool \
  -v "$PWD/monitoring/prometheus:/etc/prometheus:ro" \
  prom/prometheus@sha256:e04987641b57704f408e31f6373ba4138ecf27cb4a165d24aabb6c38fddd0f06 \
  test rules /etc/prometheus/tests/alert-rules-test.yml
```

This command returned SUCCESS on 10 December 2026. Configuration checks for Prometheus and Alertmanager also passed.

## Alertmanager automation

Use a separate Python environment for Ansible. From the repository root, with Docker running:

```bash
python3 -m venv "$HOME/.venvs/logsentinel-ansible"
source "$HOME/.venvs/logsentinel-ansible/bin/activate"
python -m pip install -r automation/ansible/requirements.txt
export SSL_CERT_FILE="$(python -m certifi)"
export REQUESTS_CA_BUNDLE="$SSL_CERT_FILE"
ansible-galaxy collection install -r automation/ansible/requirements.yml
export DOCKER_HOST="$(docker context inspect --format '{{.Endpoints.docker.Host}}')"
ansible-playbook -i automation/ansible/inventory/localhost.yml \
  automation/ansible/playbooks/deploy-alertmanager.yml --syntax-check
ansible-playbook -i automation/ansible/inventory/localhost.yml \
  automation/ansible/playbooks/deploy-alertmanager.yml --check --diff
```

Inspect the proposed changes before applying the playbook without `--check --diff`. Do not delete existing volumes or recreate shared networks blindly. Commit `b161823` records the scoped deployment and idempotence validation. This is not full-stack provisioning or a claim that arbitrary configuration changes automatically reload Alertmanager.

## Validation boundaries

The latest default Python suite returned 138 passed and 21 skipped. The skipped tests are opt-in database/API integration tests; do not describe the default run as 159 passing tests. Bandit reported no findings across 1,099 lines, and pip check reported no broken requirements. The application image security gate and monitoring validation are separate CI workflows. Check current Actions results before publishing a release.

The historical document records earlier image scans and Kubernetes experiments. Those results are time- and image-specific. The later Jaeger and Alertmanager assessments also retained fixable HIGH findings in embedded Go dependencies. PostgreSQL retains documented residual findings, including a CRITICAL finding in gosu. Local loopback exposure and hardening do not establish non-exploitability. Reassess images before any wider deployment.

The project intentionally stops at this local engineering scope. A frontend, notebook analysis, GitOps deployment, backup/restore and production hardening are not implemented milestones.
