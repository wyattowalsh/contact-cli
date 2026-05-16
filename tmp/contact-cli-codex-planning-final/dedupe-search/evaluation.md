# Dedupe Evaluation

## Metrics

- Precision of auto-merge decisions.
- Recall of review candidates.
- False-positive rate by score band.
- Review acceptance rate.
- Merge undo rate.

## Test data

- Synthetic fixtures with known duplicates.
- Imported vCard fixtures.
- Provider raw fixtures.
- Edge cases: shared family email, company switchboard phone, twins, changed names, nicknames.

## Gate

No fuzzy auto-merge until measured precision is high enough and undo is tested.
