# Model Training

## Verifier

The verifier uses three labels: supported, refuted, and neutral/insufficient. Build a mixed-domain dataset from open factuality corpora, hard negatives retrieved from the target corpus, temporal counterexamples, table-derived claims, and reviewer corrections.

Run:

```bash
python scripts/prepare_datasets.py --task verifier
python training/verifier/train.py --config training/verifier/config.yaml
```

## Reranker

Generate positive query-document pairs and hard negatives from the embedding index. Fine-tune the Qwen3 reranker with explicit yes/no relevance targets. Evaluate by query group rather than random pair splits to prevent leakage.

## Temporal NER

Annotate publication, revision, effective-from, and effective-until spans. Use document-level splits so versions of the same contract do not cross train and validation sets.

## Calibration

Calibration data must be held out from model training and hyperparameter selection. Fit nonconformity scores with `training/calibration/fit_conformal.py`, version the resulting artifact, and monitor empirical coverage after deployment.

## Active learning

Reviewer corrections remain excluded from training until approved and de-identified. Prioritize samples with high entropy, disagreement between generator and verifier, low source diversity, or recurring contradiction patterns.
