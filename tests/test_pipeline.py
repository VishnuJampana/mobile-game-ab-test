"""End-to-end checks: the pipeline runs, and its verdict follows the evidence."""
import json
import shutil
from pathlib import Path

import pytest

from abtest import pipeline, sample_data

ROOT = Path(__file__).resolve().parents[1]


def run_in_tmp(tmp_path_factory, df):
    root = tmp_path_factory.mktemp("proj")
    shutil.copytree(ROOT / "sql", root / "sql")
    (root / "data" / "raw").mkdir(parents=True)
    csv = root / "data" / "raw" / "sample_synthetic.csv"
    df.to_csv(csv, index=False)
    out = pipeline.run(csv, root=root)
    out["root"] = root
    return out


@pytest.fixture(scope="module")
def real_effect(tmp_path_factory):
    # Big, obvious harm: gate_40 retains far fewer returners.
    return run_in_tmp(tmp_path_factory, sample_data.generate(60_000, seed=3, d7_given_d1=(0.40, 0.30)))


@pytest.fixture(scope="module")
def no_effect(tmp_path_factory):
    return run_in_tmp(tmp_path_factory, sample_data.generate(8_000, seed=5, d7_given_d1=(0.36, 0.36)))


def test_outputs_exist_and_are_labelled_synthetic(real_effect):
    out = real_effect["root"] / "outputs" / "_sample"
    assert len(list((out / "charts").glob("*.png"))) == 4
    memo = (out / "readout.md").read_text()
    assert "SYNTHETIC" in memo and "Recommendation" in memo
    assert json.loads((out / "stats_results.json").read_text())["verdict_code"]


def test_all_sql_tables_have_rows(real_effect):
    for name, table in real_effect["tables"].items():
        assert len(table) > 0, name


def test_clear_harm_leads_to_keep_control(real_effect):
    res = real_effect["results"]
    assert res["d7"]["diff"] < 0 and res["d7"]["significant"]
    assert res["verdict_code"] == "keep_control"
    assert res["srm"]["ok"]


def test_no_true_effect_is_inconclusive(no_effect):
    res = no_effect["results"]
    assert res["verdict_code"] == "inconclusive"
    assert res["power"]["mde_abs"] > 0


def test_variant_counts_add_up(real_effect):
    q1 = real_effect["tables"]["q1_variant_summary"]
    assert q1["users"].sum() == real_effect["report"]["rows_out"]
    assert q1["pct_of_users"].sum() == pytest.approx(100, abs=0.05)
