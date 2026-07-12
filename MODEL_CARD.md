# ProofMesh Model Card

**Primary author:** Vansh Oberoi  
**Version:** 1.0.0

## System purpose

ProofMesh assists analysts in auditing evidence behind document-based decisions. It is not an autonomous legal, medical, financial, safety, or regulatory decision maker.

## Components

- Qwen3 30B MoE reasoner for planning, claim decomposition, and report composition
- Qwen3 8B text embedding and reranking models
- Qwen3-VL 8B embedding and reranking models for pages, screenshots, tables, and charts
- DeBERTa-v3-large NLI model, with a repository pipeline for domain fine-tuning
- Whisper large-v3-turbo for locally hosted speech recognition
- deterministic temporal rules plus a trainable temporal NER model
- split-conformal confidence calibration

## Inputs

Enterprise documents, page images, audio, metadata, decision questions, and requested decision dates.

## Outputs

Decision summaries, recommendations, atomic claims, verdicts, citations, contradiction scores, temporal validity, source-diversity scores, and confidence intervals.

## Known limitations

- NLI models can misclassify numerical, tabular, and highly technical evidence.
- OCR and layout extraction errors can propagate into retrieval.
- A confidence interval is conditional on calibration data and does not guarantee truth.
- Source diversity does not guarantee source independence.
- Model weights may encode biases from their original training data.
- The system cannot identify evidence that was never provided or indexed.

## Required human oversight

Reports blocked by quality gates require a reviewer. Even released reports must be treated as decision support, with human accountability retained.
