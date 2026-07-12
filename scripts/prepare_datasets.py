from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

from datasets import load_dataset


def write_split(rows: list[dict[str, Any]], output: Path, validation_ratio: float = 0.1) -> None:
    random.Random(42).shuffle(rows)  # noqa: S311 - deterministic ML split
    boundary = max(1, int(len(rows) * (1 - validation_ratio)))
    output.mkdir(parents=True, exist_ok=True)
    for name, split in (("train", rows[:boundary]), ("validation", rows[boundary:])):
        (output / f"{name}.jsonl").write_text(
            "\n".join(json.dumps(item, ensure_ascii=False) for item in split) + "\n",
            encoding="utf-8",
        )


def prepare_verifier(output: Path) -> None:
    rows: list[dict[str, Any]] = []
    # The adapter expects normalized claim/evidence/label records. Dataset revisions should be
    # pinned in DVC for reproducibility when running this pipeline in an online environment.
    fever = load_dataset("fever", "v1.0", split="train", trust_remote_code=True)
    for item in fever:
        label = str(item.get("label", "NOT ENOUGH INFO")).lower()
        normalized = {"supports": "supported", "refutes": "refuted"}.get(label, "neutral")
        evidence = item.get("evidence_text") or item.get("evidence") or ""
        rows.append(
            {
                "claim": item["claim"],
                "evidence": str(evidence),
                "label": normalized,
                "source": "fever",
            }
        )
        if len(rows) >= 100000:
            break
    write_split(rows, output)


def prepare_reranker(output: Path) -> None:
    dataset = load_dataset("BeIR/msmarco", "corpus", split="corpus")
    rows = []
    for index, item in enumerate(dataset):
        text = f"{item.get('title', '')}\n{item.get('text', '')}".strip()
        rows.append({"query": text[:200], "document": text, "label": 1.0, "source": "msmarco"})
        if index >= 49999:
            break
    write_split(rows, output)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", choices=["verifier", "reranker"], required=True)
    args = parser.parse_args()
    output = Path("data/processed") / args.task
    if args.task == "verifier":
        prepare_verifier(output)
    else:
        prepare_reranker(output)


if __name__ == "__main__":
    main()
