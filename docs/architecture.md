# Architecture

## Design goals

ProofMesh is evidence-native rather than answer-native. Generated text is never the primary record; claims, evidence links, document versions, dates, model versions, and audit outcomes are.

## Service boundaries

- **Web/BFF:** Next.js UI and HttpOnly token handling.
- **API:** authorization, tenant isolation, upload control, report APIs, reviewer actions.
- **Ingestion worker:** malware-scanned object retrieval, Docling parsing, chunk creation, embedding, vector and graph indexing.
- **Audit worker:** LangGraph state machine for planning, retrieval, contradiction hunting, verification, calibration, and persistence.
- **Reasoner:** vLLM-hosted Qwen3 30B model.
- **Model runtime:** locally hosted embeddings, rerankers, NLI, multimodal retrieval, and ASR.
- **PostgreSQL:** transactional system of record.
- **MinIO:** immutable file objects and page images.
- **Qdrant:** dense and multimodal indexes.
- **Neo4j:** claims, versions, evidence, and temporal relationships.
- **Redis/Celery:** durable background execution.

## Audit sequence

```mermaid
sequenceDiagram
  participant U as Analyst
  participant A as API
  participant W as Audit Worker
  participant R as Hybrid Retriever
  participant L as Local Qwen3
  participant V as NLI Verifier
  participant G as Evidence Graph

  U->>A: Create audit(question, decision date)
  A->>W: Queue audit
  W->>L: Build verification plan
  W->>R: Retrieve for question and subquestions
  R-->>W: Reranked temporal evidence
  W->>L: Draft report and atomic claims
  loop each claim
    W->>R: Search counter-evidence
    W->>V: Verify support/refutation
    W->>W: Check dates, diversity, calibration
    W->>G: Persist claim-evidence relationships
  end
  W->>A: Release or needs-review state
  A-->>U: Report and Evidence Passports
```

## Consistency model

PostgreSQL owns identifiers and transactional status. Qdrant and Neo4j are derived indexes. Ingestion marks a version `ready` only after database, vector, and graph writes complete. Failed jobs retain an explicit failure state and can be retried idempotently using immutable version IDs.
