# Dedupe Training

## When to add ML

Add `dedupe` or Splink only after deterministic and RapidFuzz-based review workflows are stable.

## Training data

Use human-reviewed merge decisions:

- Positive labels: confirmed merges.
- Negative labels: rejected candidates.
- Deferred labels: ignored for training.

## Privacy

Training happens locally by default. Do not send contacts to hosted ML or enrichment APIs.

## Model versioning

Store:

- Model backend.
- Version.
- Feature config.
- Training decision ids.
- Created_at.
- Evaluation summary.

## Evaluation

Track:

- Precision on reviewed candidates.
- Recall estimate from sampled unreviewed records.
- False positive examples.
- False negative examples.
- Bias toward common surnames or large organizations.

## CLI

```bash
ct dedupe train --backend dedupe
ct dedupe train --backend splink
ct dedupe evaluate
ct dedupe model show
```

These are P2 commands.
