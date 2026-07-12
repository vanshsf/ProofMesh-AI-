# API Guide

Base path: `/api/v1`

## Authentication

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `GET /auth/me`

## Workspaces and documents

- `POST /workspaces`
- `GET /workspaces`
- `POST /documents/upload` using multipart form data
- `GET /documents/workspace/{workspace_id}`
- `GET /documents/{document_id}/versions`

## Auditing

- `POST /audits`
- `GET /audits?workspace_id=...`
- `GET /audits/{audit_id}`
- `GET /audits/{audit_id}/graph`
- `POST /audits/{audit_id}/release`
- `GET /audits/claims/{claim_id}/passport`
- `POST /audits/claims/{claim_id}/feedback`

## Search

`POST /search/hybrid` accepts a workspace, query, optional as-of date, and result count. Results include exact evidence chunk identifiers, document names, pages, scores, and bounding boxes where available.

OpenAPI documentation is served at `/docs`.
