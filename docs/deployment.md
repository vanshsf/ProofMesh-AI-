# Deployment

## GPU topology

A serious production deployment should separate model workloads:

- node A: Qwen3 30B reasoner served by vLLM;
- node B: Qwen3 text embedding and reranking;
- node C: Qwen3-VL retrieval and Whisper;
- node D: application and data services, or managed equivalents inside the operator's private environment.

Change `LOCAL_LLM_BASE_URL` and `MODEL_RUNTIME_URL` to route across nodes. No public AI endpoint is required.

## Docker Compose

1. Copy `.env.example` to `.env` and replace every placeholder.
2. Install Docker Engine, Compose, NVIDIA drivers, and NVIDIA Container Toolkit.
3. Run `make up-infra`.
4. Run `make models` or allow model containers to download weights at first start.
5. Run `make up-gpu`.
6. Create an administrator with `make create-admin`.

## Kubernetes

The `infra/k8s` manifests provide a namespace, configuration, application deployments, services, persistent-claim templates, and network policy. Production operators should use an external secret controller, GPU node labels, PodDisruptionBudgets, backups, TLS ingress, and dedicated database operators.

The Helm chart supports image overrides, replica counts, resources, ingress, and external service endpoints.

## Backups

Back up PostgreSQL, MinIO, Neo4j, Qdrant snapshots, MLflow artifacts, and the exact configuration/model manifests. A report cannot be reproduced from a database backup alone.
