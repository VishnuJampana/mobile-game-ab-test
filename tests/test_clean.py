import pandas as pd
import pytest

from abtest.clean import clean


def raw_frame(n: int = 1000) -> pd.DataFrame:
    df = pd.DataFrame({
        "userid": range(1, n + 1),
        "version": ["gate_30", "gate_40"] * (n // 2),
        "sum_gamerounds": [10] * n,
        "retention_1": ["True", "False"] * (n // 2),
        "retention_7": ["False"] * n,
    })
    return df.astype(str)


def test_clean_keeps_good_rows_and_converts_flags():
    df, report = clean(raw_frame())
    assert report["rows_in"] == report["rows_out"] == 1000
    assert set(df["retention_1"]) == {0, 1}
    assert df["retention_7"].sum() == 0


def test_bad_rows_are_removed_and_counted():
    raw = raw_frame(10)
    raw.loc[0, "userid"] = raw.loc[1, "userid"]        # duplicate id
    raw.loc[2, "version"] = "gate_99"                  # unknown variant
    raw.loc[3, "sum_gamerounds"] = "-4"                # impossible rounds
    raw.loc[4, "retention_7"] = "maybe"                # unreadable flag
    raw.loc[5, "userid"] = "not-a-number"              # unusable id
    df, report = clean(raw)
    assert report["dropped_duplicates"] == 1
    assert report["dropped_bad_version"] == 1
    assert report["dropped_bad_rounds"] == 1
    assert report["dropped_bad_retention"] == 1
    assert report["dropped_missing_id"] == 1
    assert report["rows_out"] == len(df) == 5


def test_extreme_player_is_capped_but_kept():
    raw = raw_frame(1000)
    raw.loc[7, "sum_gamerounds"] = "5000"
    df, report = clean(raw)
    assert df["sum_gamerounds"].max() == 5000          # raw value preserved
    assert df["rounds_capped"].max() < 100             # capped copy used for the rounds metric
    assert report["players_capped"] == 1 and len(df) == 1000


def test_missing_columns_raise():
    with pytest.raises(ValueError, match="missing expected columns"):
        clean(pd.DataFrame({"userid": [1]}))
