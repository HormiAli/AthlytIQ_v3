"""
Build the AthlytIQ injury Dataset V2.

Inputs:
  - DATA_PIPELINE/NETTOYAGE/data/merged_dataset_clean.csv
  - DATA_PIPELINE/SCRAPPING/data/raw/transfermarkt/injury_history.csv

Output:
  - DATA_PIPELINE/NETTOYAGE/data/dataset_v2_injury.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from DATA_PIPELINE.NETTOYAGE.logic.injury_target_builder import (  # noqa: E402
    DATASET_V2_PATH,
    HORIZON_DAYS,
    INJURY_HISTORY_PATH,
    MATCH_DATA_PATH,
    build_dataset_v2,
    print_report,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build Dataset V2 with Target_Injury_Next_30D.")
    parser.add_argument("--matches", type=Path, default=MATCH_DATA_PATH, help="Path to merged_dataset_clean.csv")
    parser.add_argument("--injuries", type=Path, default=INJURY_HISTORY_PATH, help="Path to injury_history.csv")
    parser.add_argument("--output", type=Path, default=DATASET_V2_PATH, help="Output CSV path")
    parser.add_argument("--horizon-days", type=int, default=HORIZON_DAYS, help="Future injury horizon in days")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    _, report = build_dataset_v2(
        match_path=args.matches,
        injury_path=args.injuries,
        output_path=args.output,
        horizon_days=args.horizon_days,
    )
    print_report(report, output_path=args.output)


if __name__ == "__main__":
    main()
