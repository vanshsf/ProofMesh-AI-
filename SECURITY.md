# Security Policy

Created by Vansh Oberoi.

Report vulnerabilities privately to the repository owner. Do not place credentials, private documents, production database dumps, or model-access tokens in issues.

## Controls included

- tenant-scoped authorization checks;
- short-lived access tokens and rotating refresh-token records;
- Argon2 password hashing;
- upload size/type validation and ClamAV scanning;
- SHA-256 content addressing and immutable document versions;
- signed object-store access rather than public buckets;
- parameterized database queries;
- strict CORS and security headers;
- audit logs for authentication, uploads, model runs, and report release;
- configurable network isolation for model services;
- secret templates rather than committed secrets;
- dependency, container, and static security scans in CI.

See `docs/threat-model.md` for trust boundaries and residual risks.
