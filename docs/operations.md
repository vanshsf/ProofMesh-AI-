# Operations Runbook

## Health checks

- API: `/api/v1/health`
- model runtime: `:8090/health`
- vLLM: `/v1/models`
- Prometheus: `:9090/-/healthy`
- Grafana: `:3001/api/health`

## Failed ingestion

Inspect the document-version failure reason and worker logs. Fix the parser, object, or model dependency; then requeue the immutable version ID. Do not create a new version unless the source bytes changed.

## Failed audit

Check reasoner health, retrieval collection dimensions, verifier labels, and Neo4j availability. Requeue the same audit only after preserving the failure log and model manifest.

## Model update

Register a new model version, run the full evaluation suite, fit a new calibration artifact, compare ablations, then deploy behind a versioned endpoint. Never silently replace a model used by released audits.

## Incident response

Disable external ingress, rotate credentials, preserve audit logs, identify affected workspace IDs, restore from known-good backups, and document model/index versions involved.
