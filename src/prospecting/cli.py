"""Command-line entry point for the demo pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .accounts import aggregate_accounts
from .config import load_default_configs, load_json
from .io_utils import read_csv, write_csv
from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Score and qualify a Clay prospect export.")
    parser.add_argument("--input", required=True, help="Path to a CSV exported from Clay.")
    parser.add_argument("--output-dir", default="output", help="Directory for output CSV files.")
    parser.add_argument("--icp-config", default="configs/icp.json", help="ICP configuration JSON.")
    parser.add_argument("--scoring-config", default="configs/scoring.json", help="Scoring configuration JSON.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    icp = load_json(args.icp_config)
    scoring_config = load_json(args.scoring_config)
    input_records = read_csv(args.input)
    scored_records, duplicate_count = run_pipeline(input_records, icp, scoring_config)
    outbound_ready = [row for row in scored_records if row["outbound_eligible"]]
    scored_accounts = aggregate_accounts(scored_records)

    output_dir = Path(args.output_dir)
    write_csv(output_dir / "scored_prospects.csv", scored_records)
    write_csv(output_dir / "scored_accounts.csv", scored_accounts)
    write_csv(output_dir / "outbound_ready.csv", outbound_ready)

    summary = {
        "input_rows": len(input_records),
        "unique_contacts": len(scored_records),
        "duplicates_removed": duplicate_count,
        "unique_accounts": len(scored_accounts),
        "outbound_ready": len(outbound_ready),
        "held_for_review_or_exclusion": len(scored_records) - len(outbound_ready),
        "outputs": [
            str(output_dir / "scored_prospects.csv"),
            str(output_dir / "scored_accounts.csv"),
            str(output_dir / "outbound_ready.csv"),
        ],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
