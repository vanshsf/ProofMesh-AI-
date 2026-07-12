# Evaluation

A production release requires component and end-to-end evaluation.

## Retrieval

Report Recall@1/5/10, MRR, and nDCG. Separate plain text, tables, charts, scans, cross-document questions, and temporal questions.

## Verification

Report macro F1 and per-class precision/recall. A high overall score can conceal poor refutation detection, so the refuted class is a release gate.

## Calibration

Report expected calibration error, Brier score, and empirical conformal coverage at each configured target.

## End to end

Measure citation precision, material-claim coverage, unsupported-claim rate, decision-release accuracy, latency, and reviewer acceptance. Run ablations for text-only versus multimodal retrieval, vector-only versus graph-assisted retrieval, temporal checks, counter-search, and calibrated versus raw confidence.

Metrics are written to `artifacts/evaluation/metrics.json` and tracked by DVC/MLflow.
