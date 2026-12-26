"""Cleaning rules for the Cookie Cats A/B test file.

Columns: userid, version (gate_30 / gate_40), sum_gamerounds, retention_1, retention_7.
Every removal is counted in the returned report so nothing disappears silently.
"""
from __future__ import annotations

import pandas as pd

REQUIRED = ["userid", "version", "sum_gamerounds", "retention_1", "retention_7"]
VERSIONS = ("gate_30", "gate_40")
BOOL_MAP = {"true": 1, "false": 0, "1": 1, "0": 0, "t": 1, "f": 0, "yes": 1, "no": 0}
CAP_QUANTILE = 0.999  # pre-registered: cap rounds at the pooled 99.9th percentile
OUTPUT_COLUMNS = ["userid", "version", "sum_gamerounds", "rounds_capped", "retention_1", "retention_7"]


def to_flag(series: pd.Series) -> pd.Series:
    """Map True/False-like values to 1/0; anything unrecognized becomes NaN."""
    return series.astype(str).str.strip().str.lower().map(BOOL_MAP)


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = raw.rename(columns=lambda c: str(c).strip().lower()).copy()
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Input file is missing expected columns: {missing}")
    report: dict[str, int | float] = {"rows_in": len(df)}

    # 1. Unique, valid player ids (a player must be in exactly one variant).
    df["userid"] = pd.to_numeric(df["userid"], errors="coerce")
    before = len(df)
    df = df[df["userid"].notna()]
    report["dropped_missing_id"] = before - len(df)
    before = len(df)
    df = df.drop_duplicates(subset="userid", keep="first")
    report["dropped_duplicates"] = before - len(df)
    df["userid"] = df["userid"].astype("int64")

    # 2. Variant must be one of the two arms.
    df["version"] = df["version"].astype(str).str.strip().str.lower()
    before = len(df)
    df = df[df["version"].isin(VERSIONS)]
    report["dropped_bad_version"] = before - len(df)

    # 3. Rounds must be a non-negative whole number.
    df["sum_gamerounds"] = pd.to_numeric(df["sum_gamerounds"], errors="coerce")
    before = len(df)
    df = df[df["sum_gamerounds"].notna() & (df["sum_gamerounds"] >= 0)]
    report["dropped_bad_rounds"] = before - len(df)
    df["sum_gamerounds"] = df["sum_gamerounds"].astype("int64")

    # 4. Retention flags must be recognizable booleans.
    for col in ("retention_1", "retention_7"):
        df[col] = to_flag(df[col])
    before = len(df)
    df = df[df["retention_1"].notna() & df["retention_7"].notna()]
    report["dropped_bad_retention"] = before - len(df)
    df[["retention_1", "retention_7"]] = df[["retention_1", "retention_7"]].astype("int64")

    # 5. Outliers: keep every player for retention (the headline metric), but cap the
    #    rounds metric at the pooled 99.9th percentile so one extreme player cannot
    #    drive a comparison of means. The cap is computed on both arms together so it
    #    cannot favor either variant.
    cap = int(df["sum_gamerounds"].quantile(CAP_QUANTILE)) if len(df) else 0
    df["rounds_capped"] = df["sum_gamerounds"].clip(upper=cap)
    report["rounds_cap"] = cap
    report["players_capped"] = int((df["sum_gamerounds"] > cap).sum())
    report["max_rounds_raw"] = int(df["sum_gamerounds"].max()) if len(df) else 0
    report["zero_round_players"] = int((df["sum_gamerounds"] == 0).sum())

    df = df[OUTPUT_COLUMNS].reset_index(drop=True)
    report["rows_out"] = len(df)
    return df, report
