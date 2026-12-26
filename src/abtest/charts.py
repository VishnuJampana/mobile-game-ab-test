"""Static README charts. Blue = control (gate_30), orange = treatment (gate_40), always.

The pair was validated for color-blind separation; orange is below 3:1 contrast on white,
so every orange mark also carries a direct value label."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import power, stats  # noqa: E402

BLUE = "#257de0"
ORANGE = "#f47230"
INK = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"
SURFACE = "#ffffff"


def _fig(size=(8, 4.8)):
    fig, ax = plt.subplots(figsize=size, dpi=160, facecolor=SURFACE)
    fig.subplots_adjust(left=0.10, right=0.95, top=0.80, bottom=0.14)
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    return fig, ax


def _title(fig, title: str, subtitle: str) -> None:
    fig.text(0.07, 0.95, title, fontsize=13, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.07, 0.895, subtitle, fontsize=9.5, color=MUTED, ha="left", va="top")


def _footer(fig, synthetic: bool) -> None:
    if synthetic:
        fig.text(0.07, 0.015, "SYNTHETIC SAMPLE DATA - for testing, not real findings",
                 fontsize=8, color=MUTED, ha="left", va="bottom")


def _pp(x: float) -> str:
    return f"{x * 100:+.2f} pp"


def retention_rates(res: dict, out: Path, synthetic: bool) -> Path:
    fig, ax = _fig()
    _title(fig, "Retention by gate placement", "Bars start at zero; whiskers are 95% confidence intervals")
    groups = [("Day 1", res["d1"]), ("Day 7", res["d7"])]
    width = 0.34
    top = 0.0
    for i, (label, r) in enumerate(groups):
        for j, (key, color, name) in enumerate((("control", BLUE, "gate_30"), ("treatment", ORANGE, "gate_40"))):
            rate = r[f"rate_{key}"] * 100
            low, high = (v * 100 for v in r[f"ci_{key}"])
            x = i + (j - 0.5) * width
            ax.bar(x, rate, width=width * 0.92, color=color, label=name if i == 0 else None)
            ax.errorbar(x, rate, yerr=[[rate - low], [high - rate]], color=INK, linewidth=1, capsize=3)
            ax.text(x, high + 0.8, f"{rate:.1f}%", ha="center", va="bottom", fontsize=9, color=INK)
            top = max(top, high)
    ax.set_xticks([0, 1])
    ax.set_xticklabels([g[0] for g in groups], fontsize=10, color=INK)
    ax.set_ylim(0, top * 1.18)
    ax.set_ylabel("Players retained (%)", color=MUTED, fontsize=9)
    ax.legend(frameon=False, loc="upper right", fontsize=9, labelcolor=INK)
    _footer(fig, synthetic)
    fig.savefig(out)
    plt.close(fig)
    return out


def difference_forest(res: dict, out: Path, synthetic: bool) -> Path:
    fig, ax = _fig((8, 3.9))
    fig.subplots_adjust(left=0.20, right=0.95, top=0.74, bottom=0.18)
    _title(fig, "Change in retention: gate_40 minus gate_30",
           "Percentage points with 95% intervals; below zero means gate_40 retains fewer players")
    rows = [("Day 7 (primary)", res["d7"]), ("Day 1 (secondary)", res["d1"])]
    lows = [r["ci_low"] * 100 for _, r in rows]
    highs = [r["ci_high"] * 100 for _, r in rows]
    span = max(max(highs), 0) - min(min(lows), 0)
    label_x = max(max(highs), 0) + 0.10 * span  # one aligned label column, clear of the zero line
    for i, (label, r) in enumerate(rows):
        y = len(rows) - 1 - i  # first row (primary metric) is drawn at the top
        d, lo, hi = r["diff"] * 100, r["ci_low"] * 100, r["ci_high"] * 100
        ax.plot([lo, hi], [y, y], color=BLUE, linewidth=2)
        ax.plot(d, y, "o", color=BLUE, markersize=8, markeredgecolor=SURFACE, markeredgewidth=1.5)
        ax.text(label_x, y, f"{d:+.2f} pp  [{lo:+.2f}, {hi:+.2f}]", va="center", fontsize=9, color=INK)
    ax.axvline(0, color=MUTED, linewidth=1, linestyle="--")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=10, color=INK)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlim(min(min(lows), 0) - 0.15 * span, max(max(highs), 0) + 0.95 * span)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel("Percentage points", color=MUTED, fontsize=9)
    _footer(fig, synthetic)
    fig.savefig(out)
    plt.close(fig)
    return out


def posterior(res: dict, counts: dict, out: Path, synthetic: bool) -> Path:
    diffs = stats.posterior_diff_draws(counts["x7_c"], counts["n_c"], counts["x7_t"], counts["n_t"]) * 100
    fig, ax = _fig()
    _title(fig, "How plausible is each size of 7-day retention difference?",
           "Distribution of gate_40 minus gate_30 (flat prior); dashed line = no difference")
    ax.hist(diffs, bins=70, color=BLUE, edgecolor=SURFACE, linewidth=0.4, density=True)
    ax.axvline(0, color=MUTED, linewidth=1, linestyle="--")
    prob = res["d7"]["prob_treatment_better"] * 100
    ax.text(0.03, 0.93, f"P(gate_40 is better) = {prob:.1f}%", transform=ax.transAxes, ha="left",
            va="top", fontsize=10, color=INK)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Difference in 7-day retention (percentage points)", color=MUTED, fontsize=9)
    _footer(fig, synthetic)
    fig.savefig(out)
    plt.close(fig)
    return out


def power_curve(res: dict, out: Path, synthetic: bool) -> Path:
    pw = res["power"]
    n_actual = pw["n_per_arm"]
    ns = np.linspace(max(2000, n_actual * 0.05), n_actual * 2.0, 60)
    mdes = [power.minimum_detectable_effect(pw["baseline_d7"], int(n)) * 100 for n in ns]
    fig, ax = _fig()
    _title(fig, "What size of effect could this test detect?",
           "Smallest 7-day retention change found with 80% power (alpha = 0.05) at each sample size")
    ax.plot(ns, mdes, color=BLUE, linewidth=2)
    ax.plot(n_actual, pw["mde_abs"] * 100, "o", color=BLUE, markersize=8, markeredgecolor=SURFACE, markeredgewidth=1.5)
    ax.annotate(f"This test: {n_actual:,} per arm\ndetects {pw['mde_abs'] * 100:.2f} pp or more",
                (n_actual, pw["mde_abs"] * 100), xytext=(-12, 28), textcoords="offset points",
                ha="right", fontsize=9, color=INK)
    observed = abs(res["d7"]["diff"]) * 100
    ax.axhline(observed, color=MUTED, linewidth=1, linestyle="--")
    ax.text(ns[-1], observed, f"observed difference (absolute): {observed:.2f} pp ", ha="right", va="bottom",
            fontsize=8.5, color=MUTED)
    ax.set_ylim(0, max(mdes) * 1.1)
    ax.set_xlabel("Players per arm", color=MUTED, fontsize=9)
    ax.set_ylabel("Minimum detectable effect (pp)", color=MUTED, fontsize=9)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _p: f"{v:,.0f}"))
    _footer(fig, synthetic)
    fig.savefig(out)
    plt.close(fig)
    return out


def make_all(res: dict, variant_summary: pd.DataFrame, charts_dir: Path, synthetic: bool) -> list[Path]:
    charts_dir.mkdir(parents=True, exist_ok=True)
    vs = variant_summary.set_index("version")
    counts = {
        "n_c": int(vs.loc["gate_30", "users"]), "n_t": int(vs.loc["gate_40", "users"]),
        "x7_c": int(vs.loc["gate_30", "d7_retained"]), "x7_t": int(vs.loc["gate_40", "d7_retained"]),
    }
    return [
        retention_rates(res, charts_dir / "01_retention_by_variant.png", synthetic),
        difference_forest(res, charts_dir / "02_retention_difference.png", synthetic),
        posterior(res, counts, charts_dir / "03_d7_difference_distribution.png", synthetic),
        power_curve(res, charts_dir / "04_power_curve.png", synthetic),
    ]
