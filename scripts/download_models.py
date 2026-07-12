from __future__ import annotations

import os
from pathlib import Path

from huggingface_hub import snapshot_download

MODELS = [
    "Qwen/Qwen3-30B-A3B-Instruct-2507",
    "Qwen/Qwen3-Embedding-8B",
    "Qwen/Qwen3-Reranker-8B",
    "Qwen/Qwen3-VL-Embedding-8B",
    "MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli",
    "openai/whisper-large-v3-turbo",
]


def main() -> None:
    cache = Path(os.environ.get("HF_HOME", "models/huggingface"))
    cache.mkdir(parents=True, exist_ok=True)
    token = os.environ.get("HUGGING_FACE_HUB_TOKEN")
    for model in MODELS:
        print(f"Downloading {model}")
        snapshot_download(repo_id=model, cache_dir=cache, token=token, resume_download=True)
    print(f"All model snapshots are present in {cache.resolve()}")


if __name__ == "__main__":
    main()
