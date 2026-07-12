# ProofMesh AI

**A self-hosted, time-aware multimodal evidence graph for calibrated decision auditing.**

Created by **Vansh Oberoi**.

ProofMesh ingests PDFs, images, tables, webpages, and meeting audio; builds a versioned evidence graph; retrieves text and visual evidence; decomposes generated answers into atomic claims; searches for supporting and contradicting evidence; checks temporal validity; and produces a cited decision report with calibrated confidence.

> ProofMesh does not call paid AI APIs. All inference runs on models you host locally.

## Production model stack

| Capability | Default self-hosted model |
|---|---|
| Reasoning and report generation | `Qwen/Qwen3-30B-A3B-Instruct-2507` via vLLM |
| Text embeddings | `Qwen/Qwen3-Embedding-8B` |
| Text reranking | `Qwen/Qwen3-Reranker-8B` |
| Multimodal embeddings | `Qwen/Qwen3-VL-Embedding-8B` |
| Claim verification | fine-tuned DeBERTa-v3-large NLI checkpoint |
| Speech recognition | `openai/whisper-large-v3-turbo` hosted locally |
| Document understanding | Docling + Qwen3-VL |

The repository contains the complete application, model runtime, ingestion and audit workers, training pipelines, evaluation suite, infrastructure, observability, security controls, CI, and deployment manifests. Model weights are downloaded from their original open-source repositories at deployment time and are not redistributed here.

## Architecture

```mermaid
flowchart LR
    U[Next.js Web] --> A[FastAPI API]
    A --> P[(PostgreSQL)]
    A --> R[(Redis)]
    A --> S[(MinIO)]
    A --> Q[(Qdrant)]
    A --> N[(Neo4j)]
    A --> W[Celery Workers]
    W --> D[Docling Parser]
    W --> M[Model Runtime]
    W --> L[vLLM Qwen3 30B]
    M --> E[Qwen3 Embedding 8B]
    M --> RR[Qwen3 Reranker 8B]
    M --> V[Qwen3-VL Retrieval 8B]
    M --> C[DeBERTa Verifier]
    W --> G[Temporal Evidence Graph]
    G --> A
    A --> O[Prometheus / Grafana / OpenTelemetry]
```

## What is implemented

- JWT authentication and tenant-scoped workspaces
- Multipart document upload, SHA-256 deduplication, object storage, malware-scan hook, and version tracking
- Docling extraction of text, layout, tables, and page images
- Local Whisper transcription pipeline
- Dense, sparse, and multimodal retrieval with reciprocal-rank fusion
- Qwen3 8B reranking
- Neo4j temporal evidence graph
- LangGraph audit workflow with planner, retrieval, contradiction hunter, verifier, temporal auditor, calibrator, and report composer
- Claim-level Evidence Passports with exact source locations
- Split-conformal calibration and abstention
- Human feedback and active-learning queues
- MLflow experiment tracking and DVC-compatible datasets
- Prometheus metrics, OpenTelemetry traces, Grafana provisioning, structured logs, health/readiness probes
- Docker Compose, GPU deployment, Kubernetes manifests, Helm chart, Nginx gateway, CI and security scanning
- Unit, API, integration, and evaluation tests

## Hardware

This is intentionally not a toy configuration.

**Recommended production node**

- Linux with NVIDIA Container Toolkit
- 1× 80 GB GPU or 2× 48 GB GPUs for the reasoner
- A second 24–48 GB GPU for embedding/reranking services, or schedule them separately
- 128 GB system RAM
- 500 GB+ NVMe storage for model cache and document indexes

The model services can be distributed across machines by changing their URLs in `.env`. FP8 weights may reduce memory use where supported. CI uses deterministic mock providers only to test application logic; production refuses mock providers unless `ENVIRONMENT=test`.

## Start the infrastructure

```bash
cp .env.example .env
make bootstrap
make up-infra
```

Download model weights to the Hugging Face cache:

```bash
make models
```

Start the GPU model stack and application:

```bash
make up-gpu
```

Open:

- Web: `http://localhost:3000`
- API docs: `http://localhost:8080/docs`
- Grafana: `http://localhost:3001`
- MLflow: `http://localhost:5000`

## First user

```bash
make create-admin EMAIL=vansh@example.com PASSWORD='replace-with-a-long-password'
```

## Run a full audit

```bash
python scripts/seed_demo.py
python scripts/run_demo_audit.py \
  --question "Which vendor best satisfies data residency, uptime, and three-year total cost?" \
  --as-of 2026-01-15
```

## Development commands

```bash
make lint
make test
make test-integration
make evaluate
make train-verifier
make train-reranker
make train-temporal
```

## Repository map

```text
apps/api              FastAPI application and Celery audit workers
apps/model_runtime    Local embedding, reranking, NLI, visual, and ASR service
apps/web              Next.js dashboard
training              Fine-tuning and calibration pipelines
evaluation            Retrieval, verification, temporal, calibration, and E2E metrics
infra                  Docker, Kubernetes, Helm, Nginx, Prometheus, and Grafana
scripts                Administration, model download, demo, and maintenance tools
demo                   Synthetic vendor-selection evidence pack
docs                   Architecture, deployment, API, security, ML, and operations docs
```

## Quality gates

An answer is not released when any of these conditions is true:

- a material claim has no cited evidence;
- evidence was not valid at the requested decision date;
- contradiction probability exceeds the configured threshold;
- calibrated coverage is below the requested reliability target;
- the evidence comes from too few independent sources;
- the model runtime or source revision cannot be reproduced.

## Authorship

Product concept, architecture, and repository implementation: **Vansh Oberoi**.

See [AUTHORS.md](AUTHORS.md), [SYSTEM_CARD.md](SYSTEM_CARD.md), and [docs/architecture.md](docs/architecture.md).
