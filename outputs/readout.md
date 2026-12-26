# Decision memo: moving the first gate from level 30 to level 40 (cookie_cats.csv)

**Recommendation: Do not ship the gate_40 change. Keep the gate at level 30.**

**Verdict from the pre-registered rule:** KEEP gate_30: gate_40 lowers 7-day retention.

## Results

| Metric | gate_30 (control) | gate_40 (treatment) | Difference (95% CI) | p-value | Role |
|--------|------------------|---------------------|---------------------|---------|------|
| 7-day retention | 19.02% | 18.20% | -0.82 pp [-1.33 pp, -0.31 pp] | 0.002 | Primary |
| 1-day retention | 44.82% | 44.23% | -0.59 pp [-1.33 pp, +0.15 pp] | 0.074 | Secondary |
| Avg rounds (capped) | 51.0 | 50.9 | -0.10 [-1.44, +1.38] | 0.885 | Guardrail |

- Relative change in 7-day retention: -4.3%.
- Probability gate_40 is truly better on 7-day retention (Bayesian, flat prior): 0.1%.
- 1-day retention is judged at alpha = 0.025 and rounds at alpha = 0.025 (Bonferroni correction for two secondary metrics); the primary metric uses alpha = 0.05.
- Rounds: median 17 vs 16; Mann-Whitney p = 0.050; a random gate_40 player has more rounds than a random gate_30 player 49.6% of the time (ties count half). Not significant at the corrected alpha of 0.025.
- Guardrail on rounds played: passed.

## Is the experiment trustworthy?

- **Sample ratio check:** 44,700 vs 45,489 players; chi-square p = 0.009 (mild imbalance: passes the conventional 0.001 alarm threshold but is worth flagging; check how players were assigned and logged before leaning hard on the result).
- **Cleaning:** 90,189 rows in, 90,189 kept (0 duplicate ids removed).
- **Outliers:** max rounds in one player is 49,854. Rounds are capped at 1,073 (pooled 99.9th percentile) for the rounds comparison only; 91 players capped. Retention uses everyone.
- **Players who never played:** 3,994 installed but played 0 rounds.

## Could this test have found a small effect?

With 44,700 players per arm and a 19.02% baseline, the test had 80% power to detect a 0.74 percentage-point change in 7-day retention (3.9% relative). Detecting 0.5 pp would need about 97,682 players per arm; 1 pp about 24,660.

## What this analysis cannot tell us

- Revenue: no purchase or ad data, and a gate may be designed to drive purchases.
- Long-term retention beyond day 7, or whether early effects fade or grow.
- Why players behave differently. The data shows that, not why.
- Whether the result holds for other game versions, countries or seasons.

