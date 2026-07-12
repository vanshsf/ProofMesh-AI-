# ProofMesh AI System Card

Created by **Vansh Oberoi**.

## Intended use

ProofMesh is designed for traceable document intelligence, procurement analysis, policy comparison, research synthesis, and other professional evidence-auditing workflows.

## Safety design

1. The generator receives retrieved evidence rather than unrestricted source access.
2. Generated prose is decomposed into atomic claims.
3. A separate verifier scores support and contradiction.
4. An adversarial retrieval pass searches for counter-evidence.
5. Evidence validity is evaluated at the requested date.
6. Conformal calibration provides an abstention mechanism.
7. Material unsupported claims block automatic release.
8. Every model run records model and source-version metadata.

## Prohibited deployment assumptions

The system must not be treated as a substitute for qualified professional judgment. Operators are responsible for data rights, privacy, model licenses, security hardening, evaluation, and domain-specific compliance.

## Data handling

Documents remain within the operator-controlled infrastructure. Paid AI APIs are not configured. Object storage is private, links are time-limited, tenant checks are mandatory, and logs avoid recording full document text.
