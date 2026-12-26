"""End-to-end: CSV -> clean -> SQLite -> SQL tables -> statistics -> charts + decision memo."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from . import analysis, charts, clean, load, readout, sample_data

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data" / "raw" / "cookie_cats.csv"
SAMPLE_INPUT = ROOT / "data" / "raw" / "sample_synthetic.csv"
DATA_URL = "https://raw.githubusercontent.com/robguilarr/ab_testing_cookie_cats/main/datasets/cookie_cats.csv"


def run(input_csv: Path, root: Path = ROOT) -> dict:
    synthetic = input_csv.name.startswith("sample_synthetic")
    tag = "_sample" if synthetic else ""
    out_dir = root / "outputs" / "_sample" if synthetic else root / "outputs"
    db_path = root / "data" / "processed" / f"ab{tag}.sqlite"

    print(f"[1/5] Reading {input_csv.name} ...")
    raw = pd.read_csv(input_csv, dtype=str)

    print("[2/5] Cleaning ...")
    df, report = clean.clean(raw)
    print(f"      kept {report['rows_out']:,} of {report['rows_in']:,} rows")

    print("[3/5] Loading SQLite and running SQL ...")
    load.build_database(df, db_path, root / "sql" / "00_schema.sql")
    tables = load.run_queries(db_path, root / "sql" / "queries", out_dir / "tables")

    print("[4/5] Running the pre-registered statistical analysis ...")
    results = analysis.analyze(tables["q1_variant_summary"], df)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "stats_results.json").write_text(
        json.dumps(results, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)) + "\n")

    print("[5/5] Writing charts and decision memo ...")
    charts.make_all(results, tables["q1_variant_summary"], out_dir / "charts", synthetic)
    readout.write_readout(results, report, out_dir / "readout.md", input_csv.name, synthetic)

    print(f"Done. Results are in {out_dir.relative_to(root)}/")
    print(f"Verdict: {results['verdict']}")
    if synthetic:
        print("NOTE: this was SYNTHETIC test data. Run on the real download for real findings.")
    return {"results": results, "tables": tables, "report": report}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cookie Cats A/B test analysis")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="path to cookie_cats.csv")
    parser.add_argument("--sample", action="store_true", help="generate and use SYNTHETIC test data")
    args = parser.parse_args(argv)

    if args.sample:
        if not SAMPLE_INPUT.exists():
            SAMPLE_INPUT.parent.mkdir(parents=True, exist_ok=True)
            sample_data.generate().to_csv(SAMPLE_INPUT, index=False)
        args.input = SAMPLE_INPUT

    if not args.input.exists():
        print(f"Input file not found: {args.input}\n"
              f"Download it with:  make data\n"
              f"  (or: curl -L -o data/raw/cookie_cats.csv {DATA_URL})", file=sys.stderr)
        return 2
    run(args.input)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
