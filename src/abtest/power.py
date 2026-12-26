"""Power and sample-size calculations for a two-sided two-proportion test.

Power analysis answers the question that is easy to forget: if there really were an
effect, how small could this test have found? A "no significant difference" result
only means something when you know that.
"""
from __future__ import annotations

import math

from scipy import stats as sps
from scipy.optimize import brentq


def required_n_per_arm(p_base: float, abs_effect: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Players needed in EACH arm to detect an absolute change `abs_effect` from `p_base`."""
    p1, p2 = p_base, p_base + abs_effect
    z_a = sps.norm.ppf(1 - alpha / 2)
    z_b = sps.norm.ppf(power)
    p_bar = (p1 + p2) / 2
    numerator = (z_a * math.sqrt(2 * p_bar * (1 - p_bar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(numerator / abs_effect**2)


def minimum_detectable_effect(p_base: float, n_per_arm: int, alpha: float = 0.05, power: float = 0.8) -> float:
    """Smallest absolute increase detectable with `n_per_arm` players per arm."""
    upper = min(0.5, 1 - p_base - 1e-6)
    return float(brentq(lambda e: required_n_per_arm(p_base, e, alpha, power) - n_per_arm, 1e-6, upper))


def achieved_power(p_base: float, abs_effect: float, n_per_arm: int, alpha: float = 0.05) -> float:
    """Probability of a significant result if the true effect is `abs_effect` (normal approximation)."""
    p1, p2 = p_base, p_base + abs_effect
    se = math.sqrt(p1 * (1 - p1) / n_per_arm + p2 * (1 - p2) / n_per_arm)
    z_a = sps.norm.ppf(1 - alpha / 2)
    return float(sps.norm.cdf(abs(abs_effect) / se - z_a))
