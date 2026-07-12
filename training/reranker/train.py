from __future__ import annotations

import argparse
from pathlib import Path

import mlflow
import torch
import yaml
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
    set_seed,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="training/reranker/config.yaml")
    return parser.parse_args()


def main() -> None:
    config = yaml.safe_load(Path(parse_args().config).read_text(encoding="utf-8"))
    set_seed(config["seed"])
    mlflow.set_experiment(config["mlflow_experiment"])
    tokenizer = AutoTokenizer.from_pretrained(config["base_model"], padding_side="left")
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    dataset = load_dataset(
        "json",
        data_files={"train": config["train_file"], "validation": config["validation_file"]},
    )

    def format_example(example: dict[str, object]) -> dict[str, str]:
        label = "yes" if float(example["label"]) >= 0.5 else "no"
        text = (
            "<|im_start|>system\nJudge relevance. Answer only yes or no.<|im_end|>\n"
            f"<|im_start|>user\nQuery: {example['query']}\nDocument: {example['document']}"
            f"<|im_end|>\n<|im_start|>assistant\n{label}<|im_end|>"
        )
        return {"text": text}

    formatted = dataset.map(format_example)

    def tokenize(batch: dict[str, list[str]]) -> dict[str, list[list[int]]]:
        return tokenizer(batch["text"], truncation=True, max_length=config["max_length"])

    tokenized = formatted.map(
        tokenize, batched=True, remove_columns=formatted["train"].column_names
    )
    model = AutoModelForCausalLM.from_pretrained(
        config["base_model"], torch_dtype=torch.bfloat16, device_map="auto"
    )
    args = TrainingArguments(
        output_dir=config["output_dir"],
        learning_rate=config["learning_rate"],
        per_device_train_batch_size=config["batch_size"],
        per_device_eval_batch_size=config["batch_size"],
        gradient_accumulation_steps=config["gradient_accumulation_steps"],
        num_train_epochs=config["epochs"],
        bf16=config["bf16"],
        eval_strategy="steps",
        save_strategy="steps",
        logging_steps=10,
        eval_steps=100,
        save_steps=100,
        report_to=["mlflow"],
        seed=config["seed"],
    )
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["validation"],
        processing_class=tokenizer,
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )
    trainer.train()
    trainer.save_model(config["output_dir"])
    tokenizer.save_pretrained(config["output_dir"])


if __name__ == "__main__":
    main()
