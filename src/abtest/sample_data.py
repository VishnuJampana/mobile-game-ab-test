"""Generate SYNTHETIC data shaped like the Cookie Cats file, for tests and dry runs only.

The numbers are invented. Because the true effect is set by the caller, the generator is
also how the tests check that the statistics recover a known truth. Outputs made from it
go to outputs/_sample/ and every chart is labelled synthetic.

Usage:  python -m abtest.sample_data --users 20000
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def generate(n_users: int = 20_000, seed: int = 11, d1_rate: float = 0.44,
             d7_given_d1: tuple[float, float] = (0.36, 0.34), d7_given_not_d1: float = 0.05) -> pd.DataFrame:
    """Simulate a randomized 50/50 test. `d7_given_d1` is (control, treatment)."""
    rng = np.random.default_rng(seed)
    treated = rng.random(n_users) < 0.5
    d1 = rng.random(n_users) < d1_rate
    p7 = np.where(d1, np.where(treated, d7_given_d1[1], d7_given_d1[0]), d7_given_not_d1)
    d7 = rng.random(n_users) < p7
    # Rounds: heavy right tail; players who come back play more; some never play at all.
    mu = 2.4 + 1.0 * d1 + 1.2 * d7
    rounds = np.round(np.exp(rng.normal(mu, 1.0))).astype(int)
    rounds[(~d1) & (rng.random(n_users) < 0.08)] = 0
    rounds[0] = 50_000  # one invented extreme player, to exercise the outlier cap
    return pd.DataFrame({
        "userid": rng.permutation(n_users) + 1000,
        "version": np.where(treated, "gate_40", "gate_30"),
        "sum_gamerounds": rounds,
        "retention_1": np.where(d1, "True", "False"),
        "retention_7": np.where(d7, "True", "False"),
    })


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--users", type=int, default=20_000)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--out", type=Path, default=Path("data/raw/sample_synthetic.csv"))
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    generate(args.users, args.seed).to_csv(args.out, index=False)
    print(f"Wrote SYNTHETIC sample ({args.users} users) to {args.out} - for testing only.")


if __name__ == "__main__":
    main()
