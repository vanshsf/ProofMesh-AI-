from __future__ import annotations

import itertools
from collections.abc import Iterable
from math import log2

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    f1_score,
    precision_score,
    recall_score,
)


def recall_at_k(relevant: set[str], ranked: list[str], k: int) -> float:
    if not relevant:
        return 1.0
    return len(relevant.intersection(ranked[:k])) / len(relevant)


def reciprocal_rank(relevant: set[str], ranked: list[str]) -> float:
    for index, item in enumerate(ranked, start=1):
        if item in relevant:
            return 1.0 / index
    return 0.0


def ndcg_at_k(relevant: set[str], ranked: list[str], k: int) -> float:
    dcg = sum((1.0 / log2(index + 2)) for index, item in enumerate(ranked[:k]) if item in relevant)
    ideal = sum(1.0 / log2(index + 2) for index in range(min(k, len(relevant))))
    return dcg / ideal if ideal else 1.0


def classification_metrics(labels: list[str], predictions: list[str]) -> dict[str, float]:
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "macro_f1": float(f1_score(labels, predictions, average="macro", zero_division=0)),
        "macro_precision": float(
            precision_score(labels, predictions, average="macro", zero_division=0)
        ),
        "macro_recall": float(recall_score(labels, predictions, average="macro", zero_division=0)),
    }


def expected_calibration_error(
    labels: Iterable[int], probabilities: Iterable[float], bins: int = 15
) -> float:
    y = np.asarray(list(labels), dtype=np.int64)
    p = np.asarray(list(probabilities), dtype=np.float64)
    edges = np.linspace(0.0, 1.0, bins + 1)
    error = 0.0
    for lower, upper in itertools.pairwise(edges):
        mask = (p > lower) & (p <= upper)
        if not mask.any():
            continue
        error += float(mask.mean()) * abs(float(y[mask].mean()) - float(p[mask].mean()))
    return error


def calibration_metrics(
    labels: list[int], probabilities: list[float], bins: int = 15
) -> dict[str, float]:
    return {
        "ece": expected_calibration_error(labels, probabilities, bins),
        "brier": float(brier_score_loss(labels, probabilities)),
    }
