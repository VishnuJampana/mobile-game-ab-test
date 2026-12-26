# Mobile Game A/B Test: Should the First Gate Move from Level 30 to Level 40?

A pre-registered analysis of a real mobile-game experiment (Cookie Cats). Players were randomly shown the first "gate" (a forced wait or a purchase) at level 30 or at level 40. The question: **does moving the gate later improve player retention?**

**Answer: No. Keep the gate at level 30.** Moving it to level 40 lowered 7-day retention by 0.82 percentage points (95% CI: -1.33 to -0.31, p = 0.002). Rounds played did not change.

The full decision memo is generated at [`outputs/readout.md`](outputs/readout.md).

## Headline results

| Metric | gate_30 (control) | gate_40 (treatment) | Difference (95% CI) | p-value | Role |
|---|---|---|---|---|---|
| 7-day retention | 19.02% | 18.20% | -0.82 pp [-1.33, -0.31] | 0.002 | Primary |
| 1-day retention | 44.82% | 44.23% | -0.59 pp [-1.33, +0.15] | 0.074 | Secondary |
| Avg rounds (capped) | 51.0 | 50.9 | -0.10 [-1.44, +1.38] | 0.885 | Guardrail |

- Relative drop in 7-day retention: **-4.3%**.
- Bayesian probability that gate_40 is truly better on 7-day retention: **0.1%**.
- Power: with 44,700 players per arm, the test could reliably detect a 0.74 pp change (80% power). The observed -0.82 pp is just above that line.

![Retention by variant](outputs/charts/01_retention_by_variant.png)

![Change in retention](outputs/charts/02_retention_difference.png)

## What makes this more than a notebook

Cookie Cats is a widely used practice dataset, so many people have run a t-test on it. This repo is different in method:

1. **Pre-registered decision rule** written before the analysis ([`docs/experiment_design.md`](docs/experiment_design.md)): one primary metric, two secondary metrics, a multiple-comparison correction, and a ship/no-ship rule.
2. **Sample ratio mismatch (SRM) check** before trusting any result.
3. **Power and minimum detectable effect**, so a "no difference" result can be interpreted honestly.
4. **Statistics that are tested**: an A/A simulation confirms the false-positive rate is about 5%, and a power simulation confirms the power formula.
5. **SQL for the business questions**, Python only for the statistics.
6. **A decision memo** written for a product manager, not just a notebook.

## Data quality finding worth flagging

The SRM check gives p = 0.009: 44,700 players in gate_30 vs 45,489 in gate_40. That is a mild imbalance (a 50/50 split would normally land closer). It does not cross the common alarm threshold of p < 0.001, so the analysis proceeds, but a real analyst would ask the engineering team how players were assigned and logged. This is stated in the memo instead of hidden.

## How the project is organized

```
raw CSV -> clean (pandas) -> SQLite (schema + SQL queries) -> stats (Python) -> charts + memo
```

```
sql/00_schema.sql            table definition with constraints
sql/queries/q0-q4            overview, variant summary, engagement buckets, funnel, data quality
src/abtest/clean.py          validation, de-duplication, outlier cap
src/abtest/stats.py          SRM, z-test, Wilson CI, Bayesian, bootstrap, Mann-Whitney
src/abtest/power.py          required sample size, minimum detectable effect, achieved power
src/abtest/analysis.py       pre-registered decision rule
src/abtest/charts.py         four charts
src/abtest/readout.py        auto-written decision memo
tests/                       21 tests, including A/A and power simulations
docs/                        experiment design, memo template, interview prep, data dictionary
```

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make data      # downloads the public CSV into data/raw/
make run       # runs the whole pipeline on the real data
make test      # 21 tests
make sample    # runs on synthetic data to preview the outputs (never commit these)
```

Without `make`: `PYTHONPATH=src python3 -m abtest` (needs `data/raw/cookie_cats.csv`).

Outputs land in `outputs/`: `readout.md`, `stats_results.json`, `charts/*.png`, `tables/*.csv`. Synthetic runs go to `outputs/_sample/`, are git-ignored, and carry a watermark.

## Method notes

- **Metrics.** The primary metric is 7-day retention (alpha 0.05). Secondary metrics are 1-day retention and rounds played (alpha 0.025 each, Bonferroni).
- **Tests.** Two-proportion z-test (pooled SE for the p-value, unpooled SE for the interval), Wilson intervals for each arm, Bayesian Beta(1,1) posterior for the probability of improvement, bootstrap and Mann-Whitney for the skewed rounds metric.
- **Outliers.** One player logged 49,854 rounds. Rounds are capped at the pooled 99.9th percentile (1,073 rounds; 91 players) for the rounds metric only. Retention uses every player.
- **Engagement buckets** (`q2`) are descriptive only. Rounds are measured after the player sees the gate, so splitting by rounds conditions on an outcome.

## Limitations

- No revenue or purchase data. A gate often exists to drive purchases, so a retention loss could be worth it. This test cannot say.
- Only 1-day and 7-day retention. Longer-term effects are unknown.
- Retention flags are binary, with no timestamps.
- One game, one period. The result may not transfer.
- 3,994 players (4.4%) installed but never played; 87 of them are flagged as retained on day 1, which is worth a logging question.

## Data

Public Cookie Cats dataset: 90,189 players with `userid`, `version`, `sum_gamerounds`, `retention_1`, `retention_7`. `make data` downloads a copy from GitHub. The raw CSV is not committed to this repo.

## Skills shown

SQL (schema design, window functions, CTEs), Python (pandas, scipy), experiment design, hypothesis testing, power analysis, data validation, automated testing, and written communication of a decision.
