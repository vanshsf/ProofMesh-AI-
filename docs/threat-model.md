# Threat Model

## Assets

Private documents, authentication tokens, object-store credentials, model weights, evidence indexes, audit histories, and reviewer feedback.

## Principal threats

- cross-tenant data access;
- malicious uploads and parser exploits;
- prompt injection embedded in documents;
- poisoned or superseded evidence;
- forged citations;
- model-service exposure;
- secrets in logs or repositories;
- denial of service through oversized documents or expensive audits;
- supply-chain compromise in model or package downloads.

## Controls

Tenant ownership is checked on every workspace-scoped endpoint. Uploads are size/type limited and scanned. Documents are treated as untrusted evidence, not instructions. Generated claims are independently verified. Object buckets are private. Model services remain on the internal network. Images and packages are pinned and scanned in CI. Audit logs record security-relevant actions without full source text.

## Residual risk

No architecture removes the need for legal data rights, private-network configuration, TLS, backup testing, vulnerability response, model-license review, and human oversight.
