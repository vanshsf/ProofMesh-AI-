from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--predictions", required=True, help="CSV with label and support_probability"
    )
    parser.add_argument("--output", default="artifacts/calibration/verifier_scores.json")
    args = parser.parse_args()
    frame = pd.read_csv(args.predictions)
    labels = frame["label"].astype(int).to_numpy()
    probabilities = frame["support_probability"].astype(float).to_numpy()
    nonconformity = np.where(labels == 1, 1.0 - probabilities, probabilities)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(
            {
                "method": "split_conformal",
                "count": len(nonconformity),
                "nonconformity_scores": nonconformity.tolist(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {len(nonconformity)} calibration scores to {output}")


if __name__ == "__main__":
    main()
