"""Write outputs/readout.md: the decision memo, with every number computed from the data."""
from __future__ import annotations

from pathlib import Path


def _pp(x: float) -> str:
    return f"{x * 100:+.2f} pp"


def _pct(x: float) -> str:
    return f"{x * 100:.2f}%"


def _p(p: float) -> str:
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def _srm_wording(p: float) -> str:
    if p >= 0.05:
        return "split is consistent with 50/50 randomization"
    if p >= 0.001:
        return ("mild imbalance: passes the conventional 0.001 alarm threshold but is worth flagging; "
                "check how players were assigned and logged before leaning hard on the result")
    return "SPLIT IS OFF - the assignment or logging is broken, do not trust this test"


RECOMMENDATION = {
    "keep_control": "Do not ship the gate_40 change. Keep the gate at level 30.",
    "ship": "Ship the gate_40 change.",
    "hold": "Do not ship yet. Investigate why players play fewer rounds before deciding.",
    "inconclusive": ("The test cannot distinguish the two gates. Keep gate_30; if the change still matters "
                     "for revenue, run a larger test sized to the effect that would be worth the change."),
}


def build_readout(res: dict, report: dict, source_name: str, synthetic: bool) -> str:
    d1, d7, rd, pw, srm = res["d1"], res["d7"], res["rounds"], res["power"], res["srm"]
    n = res["n"]
    lines: list[str] = []
    if synthetic:
        lines += ["> **SYNTHETIC SAMPLE DATA.** Numbers are invented to test the pipeline. Do not publish.", ""]
    lines += [
        f"# Decision memo: moving the first gate from level 30 to level 40 ({source_name})", "",
        f"**Recommendation: {RECOMMENDATION[res['verdict_code']]}**", "",
        f"**Verdict from the pre-registered rule:** {res['verdict']}", "",
        "## Results", "",
        "| Metric | gate_30 (control) | gate_40 (treatment) | Difference (95% CI) | p-value | Role |",
        "|--------|------------------|---------------------|---------------------|---------|------|",
        f"| 7-day retention | {_pct(d7['rate_control'])} | {_pct(d7['rate_treatment'])} | "
        f"{_pp(d7['diff'])} [{_pp(d7['ci_low'])}, {_pp(d7['ci_high'])}] | {_p(d7['p_value'])} | Primary |",
        f"| 1-day retention | {_pct(d1['rate_control'])} | {_pct(d1['rate_treatment'])} | "
        f"{_pp(d1['diff'])} [{_pp(d1['ci_low'])}, {_pp(d1['ci_high'])}] | {_p(d1['p_value'])} | Secondary |",
        f"| Avg rounds (capped) | {rd['mean_control']:.1f} | {rd['mean_treatment']:.1f} | "
        f"{rd['diff']:+.2f} [{rd['ci_low']:+.2f}, {rd['ci_high']:+.2f}] | {_p(rd['p_value'])} | Guardrail |",
        "",
        f"- Relative change in 7-day retention: {d7['rel_lift'] * 100:+.1f}%.",
        f"- Probability gate_40 is truly better on 7-day retention (Bayesian, flat prior): "
        f"{d7['prob_treatment_better'] * 100:.1f}%.",
        f"- 1-day retention is judged at alpha = {d1['alpha']} and rounds at alpha = {rd['alpha']} "
        "(Bonferroni correction for two secondary metrics); the primary metric uses alpha = 0.05.",
        f"- Rounds: median {rd['median_control']:.0f} vs {rd['median_treatment']:.0f}; Mann-Whitney p = "
        f"{_p(rd['mann_whitney_p'])}; a random gate_40 player has more rounds than a random gate_30 player "
        f"{rd['prob_treatment_higher'] * 100:.1f}% of the time (ties count half). "
        f"{'Significant' if rd['mann_whitney_p'] < rd['alpha'] else 'Not significant'} at the corrected alpha of {rd['alpha']}.",
        f"- Guardrail on rounds played: {'passed' if rd['guardrail_ok'] else 'FAILED'}.", "",
        "## Is the experiment trustworthy?", "",
        f"- **Sample ratio check:** {n['gate_30']:,} vs {n['gate_40']:,} players; chi-square p = {_p(srm['p_value'])} "
        f"({_srm_wording(srm['p_value'])}).",
        f"- **Cleaning:** {report['rows_in']:,} rows in, {report['rows_out']:,} kept "
        f"({report['dropped_duplicates']:,} duplicate ids removed).",
        f"- **Outliers:** max rounds in one player is {report['max_rounds_raw']:,}. Rounds are capped at "
        f"{report['rounds_cap']:,} (pooled 99.9th percentile) for the rounds comparison only; "
        f"{report['players_capped']:,} players capped. Retention uses everyone.",
        f"- **Players who never played:** {report['zero_round_players']:,} installed but played 0 rounds.", "",
        "## Could this test have found a small effect?", "",
        f"With {pw['n_per_arm']:,} players per arm and a {_pct(pw['baseline_d7'])} baseline, the test had 80% power to "
        f"detect a {pw['mde_abs'] * 100:.2f} percentage-point change in 7-day retention "
        f"({pw['mde_rel'] * 100:.1f}% relative). Detecting 0.5 pp would need about {pw['n_required_half_pp']:,} "
        f"players per arm; 1 pp about {pw['n_required_one_pp']:,}.", "",
        "## What this analysis cannot tell us", "",
        "- Revenue: no purchase or ad data, and a gate may be designed to drive purchases.",
        "- Long-term retention beyond day 7, or whether early effects fade or grow.",
        "- Why players behave differently. The data shows that, not why.",
        "- Whether the result holds for other game versions, countries or seasons.", "",
    ]
    return "\n".join(lines)


def write_readout(res: dict, report: dict, out_path: Path, source_name: str, synthetic: bool) -> str:
    text = build_readout(res, report, source_name, synthetic)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text + "\n")
    return text
