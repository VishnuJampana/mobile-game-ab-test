# Data dictionary

## Raw file: `data/raw/cookie_cats.csv` (90,189 rows)

| Column | Type | Meaning |
|---|---|---|
| `userid` | integer | Unique player id |
| `version` | text | `gate_30` (control) or `gate_40` (treatment): level at which the first gate appeared |
| `sum_gamerounds` | integer | Rounds played during the first 14 days after install |
| `retention_1` | boolean | Player came back 1 day after install |
| `retention_7` | boolean | Player came back 7 days after install |

## Database table: `ab_users`

| Column | Notes |
|---|---|
| `userid` | Primary key |
| `version` | Constrained to `gate_30` / `gate_40` |
| `sum_gamerounds` | Non-negative; raw value |
| `rounds_capped` | `sum_gamerounds` capped at the pooled 99.9th percentile (1,073). Used only for the rounds metric |
| `retention_1`, `retention_7` | Stored as 0/1 |

## Cleaning rules (all counted in the run report)

Rows are dropped if the id is missing, the id is duplicated, the version is not one of the two expected values, the round count is negative or missing, or a retention flag cannot be read as true/false. On the real file, no rows were dropped.

## Known quirks

- 3,994 players (4.4%) have 0 rounds.
- 87 players have 0 rounds but are flagged as retained on day 1.
- 3,599 players are retained on day 7 without being retained on day 1 (legitimate: they skipped a day).
- Maximum rounds is 49,854, far above the 99.9th percentile of 1,073.
