from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import mlflow
import numpy as np
import yaml
from datasets import load_dataset
from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    EarlyStoppingCallback,
    Trainer,
    TrainingArguments,
    set_seed,
)

LABELS = {"refuted": 0, "neutral": 1, "supported": 2}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="training/verifier/config.yaml")
    return parser.parse_args()


def metrics(prediction: Any) -> dict[str, float]:
    predictions = np.argmax(prediction.predictions, axis=-1)
    labels = prediction.label_ids
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, predictions, average="macro", zero_division=0
    )
    return {
        "accuracy": accuracy_score(labels, predictions),
        "macro_precision": precision,
        "macro_recall": recall,
        "macro_f1": f1,
        "weighted_f1": f1_score(labels, predictions, average="weighted"),
    }


def main() -> None:
    config = yaml.safe_load(Path(parse_args().config).read_text(encoding="utf-8"))
    set_seed(config["seed"])
    mlflow.set_experiment(config["mlflow_experiment"])
    dataset = load_dataset(
        "json",
        data_files={"train": config["train_file"], "validation": config["validation_file"]},
    )
    tokenizer = AutoTokenizer.from_pretrained(config["base_model"])

    def tokenize(batch: dict[str, list[str]]) -> dict[str, Any]:
        encoded = tokenizer(
            batch["evidence"],
            batch["claim"],
            max_length=config["max_length"],
            truncation=True,
        )
        encoded["labels"] = [LABELS[label] for label in batch["label"]]
        return encoded

    tokenized = dataset.map(tokenize, batched=True, remove_columns=dataset["train"].column_names)
    model = AutoModelForSequenceClassification.from_pretrained(
        config["base_model"],
        num_labels=3,
        id2label={0: "contradiction", 1: "neutral", 2: "entailment"},
        label2id={"contradiction": 0, "neutral": 1, "entailment": 2},
    )
    arguments = TrainingArguments(
        output_dir=config["output_dir"],
        learning_rate=config["learning_rate"],
        per_device_train_batch_size=config["batch_size"],
        per_device_eval_batch_size=config["batch_size"],
        gradient_accumulation_steps=config["gradient_accumulation_steps"],
        num_train_epochs=config["epochs"],
        warmup_ratio=config["warmup_ratio"],
        weight_decay=config["weight_decay"],
        bf16=config["bf16"],
        eval_strategy="steps",
        save_strategy="steps",
        eval_steps=250,
        save_steps=250,
        logging_steps=25,
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        greater_is_better=True,
        report_to=["mlflow"],
        run_name="deberta-proofmesh-verifier",
        seed=config["seed"],
    )
    trainer = Trainer(
        model=model,
        args=arguments,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["validation"],
        processing_class=tokenizer,
        data_collator=DataCollatorWithPadding(tokenizer),
        compute_metrics=metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)],
    )
    trainer.train()
    result = trainer.evaluate()
    trainer.save_model(config["output_dir"])
    tokenizer.save_pretrained(config["output_dir"])
    mlflow.log_metrics(
        {key: float(value) for key, value in result.items() if isinstance(value, int | float)}
    )


if __name__ == "__main__":
    main()
