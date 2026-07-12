from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from datasets import load_dataset
from sklearn.metrics import precision_recall_fscore_support
from transformers import (
    AutoModelForTokenClassification,
    AutoTokenizer,
    DataCollatorForTokenClassification,
    Trainer,
    TrainingArguments,
    set_seed,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="training/temporal/config.yaml")
    return parser.parse_args()


def main() -> None:
    config = yaml.safe_load(Path(parse_args().config).read_text(encoding="utf-8"))
    set_seed(config["seed"])
    labels = config["labels"]
    label2id = {label: index for index, label in enumerate(labels)}
    tokenizer = AutoTokenizer.from_pretrained(config["base_model"], use_fast=True)
    dataset = load_dataset(
        "json", data_files={"train": config["train_file"], "validation": config["validation_file"]}
    )

    def tokenize(batch: dict[str, list[Any]]) -> dict[str, Any]:
        encoded = tokenizer(
            batch["tokens"],
            is_split_into_words=True,
            truncation=True,
            max_length=config["max_length"],
        )
        aligned: list[list[int]] = []
        for index, tags in enumerate(batch["tags"]):
            word_ids = encoded.word_ids(batch_index=index)
            previous = None
            row: list[int] = []
            for word_id in word_ids:
                if word_id is None:
                    row.append(-100)
                elif word_id != previous:
                    row.append(label2id[tags[word_id]])
                else:
                    row.append(-100)
                previous = word_id
            aligned.append(row)
        encoded["labels"] = aligned
        return encoded

    tokenized = dataset.map(tokenize, batched=True, remove_columns=dataset["train"].column_names)
    model = AutoModelForTokenClassification.from_pretrained(
        config["base_model"],
        num_labels=len(labels),
        id2label=dict(enumerate(labels)),
        label2id=label2id,
    )

    def compute_metrics(prediction: Any) -> dict[str, float]:
        predicted = np.argmax(prediction.predictions, axis=-1)
        mask = prediction.label_ids != -100
        precision, recall, f1, _ = precision_recall_fscore_support(
            prediction.label_ids[mask], predicted[mask], average="macro", zero_division=0
        )
        return {"precision": precision, "recall": recall, "f1": f1}

    arguments = TrainingArguments(
        output_dir=config["output_dir"],
        learning_rate=config["learning_rate"],
        per_device_train_batch_size=config["batch_size"],
        per_device_eval_batch_size=config["batch_size"],
        gradient_accumulation_steps=config["gradient_accumulation_steps"],
        num_train_epochs=config["epochs"],
        bf16=config["bf16"],
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        report_to=["mlflow"],
        seed=config["seed"],
    )
    trainer = Trainer(
        model=model,
        args=arguments,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["validation"],
        processing_class=tokenizer,
        data_collator=DataCollatorForTokenClassification(tokenizer),
        compute_metrics=compute_metrics,
    )
    trainer.train()
    trainer.save_model(config["output_dir"])
    tokenizer.save_pretrained(config["output_dir"])


if __name__ == "__main__":
    main()
