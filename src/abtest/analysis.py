"""The pre-registered analysis, in one place (see docs/experiment_design.md).

Hypothesis: moving the first gate from level 30 to level 40 changes 7-day retention.
Primary metric : 7-day retention, two-sided test at alpha = 0.05.
Secondary      : 1-day retention (descriptive) and rounds played (guardrail), each at
                 alpha = 0.025 (Bonferroni across the two secondary metrics).
Decision rule  : ship gate_40 only if it significantly IMPROVES 7-day retention and the
                 rounds guardrail does not fail; otherwise keep gate_30.
"""
from __future__ import annotations

import pandas as pd

from . import power, stats

ALPHA_PRIMARY = 0.05
ALPHA_SECONDARY = 0.025
CONTROL, TREATMENT = "gate_30", "gate_40"


def decide(d7: dict, rounds: dict) -> tuple[str, str]:
    """Apply the decision rule. Returns (code, one-sentence verdict)."""
    if d7["p_value"] < ALPHA_PRIMARY and d7["diff"] < 0:
        return "keep_control", "KEEP gate_30: gate_40 lowers 7-day retention."
    if d7["p_value"] < ALPHA_PRIMARY and d7["diff"] > 0:
        if rounds["guardrail_ok"]:
            return "ship", "SHIP gate_40: it raises 7-day retention and the rounds guardrail holds."
        return "hold", "HOLD: gate_40 raises 7-day retention but fails the rounds guardrail."
    return "inconclusive", ("INCONCLUSIVE: no detectable 7-day retention difference. "
                            "Keep gate_30 unless other evidence (e.g. revenue) justifies the change.")


def analyze(variant_summary: pd.DataFrame, df: pd.DataFrame, seed: int = 42, n_boot: int = 2000) -> dict:
    vs = variant_summary.set_index("version")
    c, t = vs.loc[CONTROL], vs.loc[TREATMENT]
    n_c, n_t = int(c["users"]), int(t["users"])
    x1_c, x1_t = int(c["d1_retained"]), int(t["d1_retained"])
    x7_c, x7_t = int(c["d7_retained"]), int(t["d7_retained"])

    srm = stats.srm_check(n_c, n_t)

    d7 = stats.two_proportion_test(x7_c, n_c, x7_t, n_t, alpha=ALPHA_PRIMARY)
    d7["alpha"] = ALPHA_PRIMARY
    d7["significant"] = bool(d7["p_value"] < ALPHA_PRIMARY)
    d7["prob_treatment_better"] = stats.prob_treatment_better(x7_c, n_c, x7_t, n_t, seed=seed)
    d7["ci_control"] = stats.wilson_ci(x7_c, n_c)
    d7["ci_treatment"] = stats.wilson_ci(x7_t, n_t)

    d1 = stats.two_proportion_test(x1_c, n_c, x1_t, n_t, alpha=ALPHA_SECONDARY)
    d1["alpha"] = ALPHA_SECONDARY
    d1["significant"] = bool(d1["p_value"] < ALPHA_SECONDARY)
    d1["ci_control"] = stats.wilson_ci(x1_c, n_c)
    d1["ci_treatment"] = stats.wilson_ci(x1_t, n_t)

    capped_c = df.loc[df["version"] == CONTROL, "rounds_capped"].to_numpy()
    capped_t = df.loc[df["version"] == TREATMENT, "rounds_capped"].to_numpy()
    raw_c = df.loc[df["version"] == CONTROL, "sum_gamerounds"].to_numpy()
    raw_t = df.loc[df["version"] == TREATMENT, "sum_gamerounds"].to_numpy()
    boot = stats.bootstrap_mean_diff(capped_c, capped_t, n_boot=n_boot, seed=seed, alpha=ALPHA_SECONDARY)
    mw = stats.mann_whitney(raw_c, raw_t)
    rounds = {
        "mean_control": float(capped_c.mean()),
        "mean_treatment": float(capped_t.mean()),
        "median_control": float(pd.Series(raw_c).median()),
        "median_treatment": float(pd.Series(raw_t).median()),
        "diff": boot["diff"],
        "ci_low": boot["ci_low"],
        "ci_high": boot["ci_high"],
        "p_value": boot["p_value"],
        "mann_whitney_p": mw["p_value"],
        "prob_treatment_higher": mw["prob_treatment_higher"],
        "alpha": ALPHA_SECONDARY,
        # Guardrail fails only if treatment players play significantly FEWER rounds.
        "guardrail_ok": not (boot["diff"] < 0 and boot["p_value"] < ALPHA_SECONDARY),
    }

    p_base = x7_c / n_c
    n_arm = min(n_c, n_t)
    mde = power.minimum_detectable_effect(p_base, n_arm, alpha=ALPHA_PRIMARY)
    pw = {
        "baseline_d7": p_base,
        "n_per_arm": n_arm,
        "mde_abs": mde,
        "mde_rel": mde / p_base if p_base else float("nan"),
        "n_required_half_pp": power.required_n_per_arm(p_base, 0.005, ALPHA_PRIMARY),
        "n_required_one_pp": power.required_n_per_arm(p_base, 0.01, ALPHA_PRIMARY),
    }

    code, verdict = decide(d7, rounds)
    return {
        "n": {CONTROL: n_c, TREATMENT: n_t},
        "srm": srm,
        "d1": d1,
        "d7": d7,
        "rounds": rounds,
        "power": pw,
        "verdict_code": code,
        "verdict": verdict,
    }
