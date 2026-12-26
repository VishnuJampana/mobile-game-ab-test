import math

import numpy as np
import pytest

from abtest import power, stats


def test_two_proportion_test_matches_hand_calculation():
    r = stats.two_proportion_test(190, 1000, 230, 1000)
    pooled = 420 / 2000
    se = math.sqrt(pooled * (1 - pooled) * (2 / 1000))
    z = 0.04 / se
    assert r["diff"] == pytest.approx(0.04)
    assert r["z"] == pytest.approx(z)
    assert r["p_value"] == pytest.approx(math.erfc(abs(z) / math.sqrt(2)))
    assert r["rel_lift"] == pytest.approx(0.04 / 0.19)


def test_confidence_interval_is_centered_on_the_difference():
    r = stats.two_proportion_test(190, 1000, 230, 1000)
    assert r["ci_low"] < r["diff"] < r["ci_high"]
    assert r["diff"] - r["ci_low"] == pytest.approx(r["ci_high"] - r["diff"])


def test_identical_groups_give_p_value_of_one():
    r = stats.two_proportion_test(200, 1000, 200, 1000)
    assert r["diff"] == 0 and r["p_value"] == pytest.approx(1.0)


def test_srm_flags_a_broken_split_but_not_a_fair_one():
    assert stats.srm_check(5020, 4980)["ok"]
    assert not stats.srm_check(5500, 4500)["ok"]


def test_wilson_interval_contains_estimate_and_stays_in_bounds():
    low, high = stats.wilson_ci(3, 50)
    assert 0 <= low < 3 / 50 < high <= 1
    assert stats.wilson_ci(0, 50)[0] == pytest.approx(0, abs=1e-12)


def test_prob_treatment_better_is_half_for_identical_data():
    assert stats.prob_treatment_better(900, 5000, 900, 5000, seed=3) == pytest.approx(0.5, abs=0.01)


def test_bootstrap_detects_a_shift_and_not_a_null():
    rng = np.random.default_rng(5)
    a = rng.normal(0, 1, 2000)
    shifted = stats.bootstrap_mean_diff(a, rng.normal(0.5, 1, 2000), n_boot=1000, seed=1)
    assert shifted["p_value"] < 0.01 and shifted["ci_low"] < 0.5 < shifted["ci_high"]
    null = stats.bootstrap_mean_diff(a, rng.normal(0, 1, 2000), n_boot=1000, seed=1)
    assert null["p_value"] > 0.05


def test_mann_whitney_direction():
    rng = np.random.default_rng(2)
    low, high = rng.exponential(10, 1500), rng.exponential(14, 1500)
    r = stats.mann_whitney(low, high)
    assert r["p_value"] < 0.001 and r["prob_treatment_higher"] > 0.5


def test_required_sample_size_matches_textbook_value():
    # Detecting 10% -> 11% at alpha 0.05, power 0.8 needs roughly 14,700 per arm.
    assert 14_000 <= power.required_n_per_arm(0.10, 0.01) <= 15_500


def test_mde_is_the_inverse_of_required_n():
    n = power.required_n_per_arm(0.19, 0.008)
    assert power.minimum_detectable_effect(0.19, n) == pytest.approx(0.008, rel=0.02)


def test_aa_simulation_false_positive_rate_is_about_alpha():
    """If both arms are identical, ~5% of tests should still come out 'significant'."""
    rng = np.random.default_rng(42)
    n, p, sims = 2000, 0.2, 1500
    a, b = rng.binomial(n, p, sims), rng.binomial(n, p, sims)
    hits = sum(stats.two_proportion_test(int(x), n, int(y), n)["p_value"] < 0.05 for x, y in zip(a, b))
    assert 0.03 <= hits / sims <= 0.07


def test_simulated_power_matches_the_formula():
    rng = np.random.default_rng(7)
    n, p, effect, sims = 1500, 0.20, 0.03, 2000
    a, b = rng.binomial(n, p, sims), rng.binomial(n, p + effect, sims)
    empirical = np.mean([stats.two_proportion_test(int(x), n, int(y), n)["p_value"] < 0.05 for x, y in zip(a, b)])
    assert empirical == pytest.approx(power.achieved_power(p, effect, n), abs=0.04)
