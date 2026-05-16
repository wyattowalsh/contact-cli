# Search Ranking

## Query types

- Name search.
- Email/phone lookup.
- Organization search.
- Tag/saved view search.
- Notes search.
- Relationship search.

## Default ranking signals

| Signal | Meaning |
|---|---|
| exact normalized email | strongest direct hit |
| exact phone | strongest direct hit |
| exact display name | strong hit |
| prefix name match | common CLI workflow |
| organization match | useful context |
| tag match | saved groups |
| recent interaction | tie breaker |
| source priority | user-configured preference |
| note hit | lower weight due noisy text |

## Command examples

```bash
ct search ada
ct search "ada example.com"
ct search "org:acme tag:investor"
ct search "phone:+12125550100"
```

## Result rendering

Human output:

```text
Ada Lovelace  ada@example.com  Analytical Engines Ltd  tags: research
```

JSON output includes ids and score details.

## Saved views

Saved views are named search filters:

```bash
ct view create investors --query "tag:investor OR org:vc"
ct view show investors
```
