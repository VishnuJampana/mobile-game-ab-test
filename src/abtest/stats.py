"""Statistical tests used in the analysis. Small, explicit and unit-tested.

Convention everywhere: "control" = gate_30 (the existing game), "treatment" = gate_40,
and every difference is treatment minus control. A negative difference means the
change made things worse.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import stats as sps


def srm_check(n_control: int, n_treatment: int, expected_control_share: float = 0.5) -> dict:
    """Sample ratio mismatch: did randomization split players as planned?

    A tiny p-value (convention: below 0.001) means the assignment or logging is broken
    and the whole experiment should not be trusted, whatever the metrics say.
    """
    total = n_control + n_treatment
    expected = [total * expected_control_share, total * (1 - expected_control_share)]
    chi2, p_value = sps.chisquare([n_control, n_treatment], expected)
    return {"chi2": float(chi2), "p_value": float(p_value), "ok": bool(p_value >= 0.001)}


def wilson_ci(successes: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Wilson score interval for one proportion (better than normal near 0 or 1)."""
    if n == 0:
        return (float("nan"), float("nan"))
    z = sps.norm.ppf(1 - alpha / 2)
    p = successes / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (center - half, center + half)


def two_proportion_test(x_c: int, n_c: int, x_t: int, n_t: int, alpha: float = 0.05) -> dict:
    """Two-sided two-proportion z-test.

    p-value uses the pooled standard error (valid under the null of no difference);
    the confidence interval uses the unpooled standard error (valid for the estimate).
    """
    p_c, p_t = x_c / n_c, x_t / n_t
    diff = p_t - p_c
    pooled = (x_c + x_t) / (n_c + n_t)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    z = diff / se_pooled if se_pooled > 0 else 0.0
    p_value = float(2 * sps.norm.sf(abs(z)))
    se = math.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    zcrit = sps.norm.ppf(1 - alpha / 2)
    return {
        "rate_control": p_c,
        "rate_treatment": p_t,
        "diff": diff,
        "rel_lift": diff / p_c if p_c > 0 else float("nan"),
        "z": float(z),
        "p_value": p_value,
        "ci_low": diff - zcrit * se,
        "ci_high": diff + zcrit * se,
    }


def prob_treatment_better(x_c: int, n_c: int, x_t: int, n_t: int, draws: int = 200_000, seed: int = 0) -> float:
    """Bayesian view: P(treatment rate > control rate) with flat Beta(1,1) priors."""
    rng = np.random.default_rng(seed)
    post_c = rng.beta(1 + x_c, 1 + n_c - x_c, draws)
    post_t = rng.beta(1 + x_t, 1 + n_t - x_t, draws)
    return float((post_t > post_c).mean())


def posterior_diff_draws(x_c: int, n_c: int, x_t: int, n_t: int, draws: int = 100_000, seed: int = 0) -> np.ndarray:
    """Draws of (treatment rate - control rate) from the flat-prior posteriors."""
    rng = np.random.default_rng(seed)
    return rng.beta(1 + x_t, 1 + n_t - x_t, draws) - rng.beta(1 + x_c, 1 + n_c - x_c, draws)


def bootstrap_mean_diff(control: np.ndarray, treatment: np.ndarray, n_boot: int = 2000, seed: int = 0,
                        alpha: float = 0.05) -> dict:
    """Bootstrap the difference in means (treatment - control): percentile CI and a two-sided p-value."""
    rng = np.random.default_rng(seed)
    control = np.asarray(control, dtype=float)
    treatment = np.asarray(treatment, dtype=float)
    diffs = np.empty(n_boot)
    for i in range(n_boot):
        diffs[i] = (treatment[rng.integers(0, len(treatment), len(treatment))].mean()
                    - control[rng.integers(0, len(control), len(control))].mean())
    low, high = np.quantile(diffs, [alpha / 2, 1 - alpha / 2])
    p_value = float(min(1.0, 2 * min((diffs <= 0).mean(), (diffs >= 0).mean())))
    return {
        "diff": float(treatment.mean() - control.mean()),
        "ci_low": float(low),
        "ci_high": float(high),
        "p_value": max(p_value, 1.0 / n_boot),  # a bootstrap cannot show p below 1/n_boot
    }


def mann_whitney(control: np.ndarray, treatment: np.ndarray) -> dict:
    """Rank-based comparison that is robust to the heavy right tail of rounds played."""
    result = sps.mannwhitneyu(treatment, control, alternative="two-sided")
    n_c, n_t = len(control), len(treatment)
    return {
        "p_value": float(result.pvalue),
        # P(a random treatment player has more rounds than a random control player), ties count half
        "prob_treatment_higher": float(result.statistic / (n_c * n_t)),
    }
