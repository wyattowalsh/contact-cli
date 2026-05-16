# Graph Analytics

## Graph model

Nodes:

- People.
- Organizations.
- Events.
- Tags or saved views.

Edges:

- Works at.
- Introduced by.
- Knows.
- Family.
- Investor/customer/vendor.
- Interacted with.

## Commands

```bash
ct graph ada --depth 2
ct graph shortest ada bob
ct graph org acme
ct followups --stale 45d
```

## Early implementation

Use direct SQL queries first. Add NetworkX only when graph algorithms need it.

## Privacy

Relationship inference must be explicit and explainable. Do not infer sensitive relationships silently.
