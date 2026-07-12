from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any

import yaml

from evaluation.metrics import (
    calibration_metrics,
    classification_metrics,
    ndcg_at_k,
    recall_at_k,
    reciprocal_rank,
)


def read_jsonl(path: str) -> list[dict[str, Any]]:
    file = Path(path)
    if not file.exists():
        return []
    return [
        json.loads(line) for line in file.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def evaluate_retrieval(rows: list[dict[str, Any]], k_values: list[int]) -> dict[str, float]:
    if not rows:
        return {"status": "missing_predictions"}  # type: ignore[dict-item]
    metrics: dict[str, float] = {}
    for k in k_values:
        metrics[f"recall@{k}"] = mean(
            recall_at_k(set(row["relevant_ids"]), row["ranked_ids"], k) for row in rows
        )
        metrics[f"ndcg@{k}"] = mean(
            ndcg_at_k(set(row["relevant_ids"]), row["ranked_ids"], k) for row in rows
        )
    metrics["mrr"] = mean(
        reciprocal_rank(set(row["relevant_ids"]), row["ranked_ids"]) for row in rows
    )
    return metrics


def evaluate_verifier(rows: list[dict[str, Any]], bins: int) -> dict[str, float]:
    if not rows:
        return {"status": "missing_predictions"}  # type: ignore[dict-item]
    labels = [row["label"] for row in rows]
    predictions = [row["prediction"] for row in rows]
    result = classification_metrics(labels, predictions)
    binary_labels = [1 if label == "supported" else 0 for label in labels]
    probabilities = [float(row["support_probability"]) for row in rows]
    result.update(calibration_metrics(binary_labels, probabilities, bins))
    return result


def evaluate_e2e(rows: list[dict[str, Any]], required_coverage: float) -> dict[str, float]:
    if not rows:
        return {"status": "missing_predictions"}  # type: ignore[dict-item]
    citation_precision = mean(float(row["citation_precision"]) for row in rows)
    material_coverage = mean(float(row["material_claim_coverage"]) for row in rows)
    unsupported_rate = mean(float(row["unsupported_claim_rate"]) for row in rows)
    release_accuracy = mean(
        bool(row["release_allowed"]) == bool(row["should_release"]) for row in rows
    )
    return {
        "citation_precision": citation_precision,
        "material_claim_coverage": material_coverage,
        "unsupported_claim_rate": unsupported_rate,
        "release_decision_accuracy": release_accuracy,
        "coverage_gate_passed": float(material_coverage >= required_coverage),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="evaluation/config.yaml")
    args = parser.parse_args()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    retrieval = read_jsonl(config["retrieval_results"])
    verifier = read_jsonl(config["verification_results"])
    temporal = read_jsonl(config["temporal_results"])
    e2e = read_jsonl(config["e2e_results"])
    output = {
        "retrieval": evaluate_retrieval(retrieval, config["k_values"]),
        "verification": evaluate_verifier(verifier, config["calibration_bins"]),
        "temporal": classification_metrics(
            [row["label"] for row in temporal], [row["prediction"] for row in temporal]
        )
        if temporal
        else {"status": "missing_predictions"},
        "end_to_end": evaluate_e2e(e2e, config["required_coverage"]),
    }
    path = Path(config["output"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(output, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
