# Experiment design (written before looking at results)

## Question

Does moving the first gate from level 30 (control) to level 40 (treatment) improve player retention?

## Hypotheses

- H0: 7-day retention is the same in both groups.
- H1: 7-day retention differs between groups (two-sided).

A two-sided test is used because a later gate could plausibly help (less annoyance) or hurt (less urgency, more boredom).

## Metrics

| Metric | Role | Alpha | Why |
|---|---|---|---|
| 7-day retention (retained on day 7, 0/1) | Primary | 0.05 | Best proxy for long-term engagement available in the data |
| 1-day retention | Secondary | 0.025 | Early signal; cheap to move but noisy as a predictor of value |
| Average rounds played (capped) | Guardrail | 0.025 | Detects a drop in engagement depth |

Alpha for the two secondary metrics is split with a Bonferroni correction (0.05 / 2).

## Decision rule

1. Run data-quality checks. If sample ratio mismatch gives p < 0.001, stop: the assignment is broken.
2. If 7-day retention is significantly **worse** in treatment: **keep control**.
3. If 7-day retention is significantly **better** and the rounds guardrail is OK: **ship treatment**.
4. If 7-day retention is significantly better but the guardrail fails: **hold**, investigate.
5. Otherwise: **inconclusive**. State the minimum detectable effect so the reader knows what was ruled out.

## Sample size and power

Power is reported after the fact because the sample was fixed by the dataset. The memo gives the minimum detectable effect at 80% power, and the players per arm needed for a 0.5 pp and a 1 pp change.

## What would change the decision

- Revenue data showing the later gate lost less money than the retention loss costs.
- Evidence the assignment mechanism was biased (SRM p < 0.001).
- Longer-term retention that reverses the day-7 result.

## Out of scope

Revenue, long-term retention, segment-level effects (country, device), and causal claims about why players leave.
