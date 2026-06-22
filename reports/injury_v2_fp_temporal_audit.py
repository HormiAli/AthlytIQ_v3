"""
Audit whether top Injury V2 false positives are truly false or early signals.

Inputs:
  - reports/injury_v2_fp_analysis/top_5000_false_positives.csv
  - DATA_PIPELINE/SCRAPPING/data/raw/transfermarkt/injury_history.csv

Outputs:
  - reports/injury_v2_fp_temporal_audit/
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from DATA_PIPELINE.NETTOYAGE.logic.injury_target_builder import clean_injury_history, normalize_player_name


FP_PATH = ROOT / "reports" / "injury_v2_fp_analysis" / "top_5000_false_positives.csv"
INJURY_PATH = ROOT / "DATA_PIPELINE" / "SCRAPPING" / "data" / "raw" / "transfermarkt" / "injury_history.csv"
OUT_DIR = ROOT / "reports" / "injury_v2_fp_temporal_audit"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def season_end(match_date: pd.Timestamp) -> pd.Timestamp:
    """European football season end: June 30 after the match date."""
    if match_date.month <= 6:
        return pd.Timestamp(year=match_date.year, month=6, day=30)
    return pd.Timestamp(year=match_date.year + 1, month=6, day=30)


def load_inputs():
    fp = pd.read_csv(FP_PATH, encoding="utf-8-sig", low_memory=False)
    fp["Match_Date"] = pd.to_datetime(fp["Match_Date"], errors="coerce")
    fp["_player_key"] = fp["Nom"].map(normalize_player_name)

    injuries_raw = pd.read_csv(INJURY_PATH, encoding="utf-8-sig", low_memory=False)
    injuries = clean_injury_history(injuries_raw)
    injury_index = {
        key: group.sort_values("Date_From").reset_index(drop=True)
        for key, group in injuries.groupby("_player_key", dropna=False)
    }
    return fp, injury_index


def first_future_injury(player_injuries: pd.DataFrame, match_date: pd.Timestamp, horizon_end: pd.Timestamp):
    if player_injuries.empty or pd.isna(match_date):
        return None
    future = player_injuries[
        (player_injuries["Date_From"] > match_date)
        & (player_injuries["Date_From"] <= horizon_end)
    ].sort_values("Date_From")
    if future.empty:
        return None
    return future.iloc[0]


def audit():
    fp, injury_index = load_inputs()
    rows = []
    for _, row in fp.iterrows():
        match_date = row["Match_Date"]
        injuries = injury_index.get(row["_player_key"], pd.DataFrame())

        end_60 = match_date + pd.Timedelta(days=60)
        end_90 = match_date + pd.Timedelta(days=90)
        end_season = season_end(match_date)

        inj_60 = first_future_injury(injuries, match_date, end_60)
        inj_90 = first_future_injury(injuries, match_date, end_90)
        inj_season = first_future_injury(injuries, match_date, end_season)

        first_any = inj_season if inj_season is not None else inj_90 if inj_90 is not None else inj_60
        rows.append(
            {
                "_row_id": row.get("_row_id", np.nan),
                "Nom": row["Nom"],
                "Match_Date": match_date,
                "League": row.get("League", ""),
                "Team": row.get("Team", ""),
                "injury_probability": row.get("injury_probability", np.nan),
                "FP_At_30D": 1,
                "Became_TP_60D": int(inj_60 is not None),
                "Became_TP_90D": int(inj_90 is not None),
                "Became_TP_Season": int(inj_season is not None),
                "Season_End": end_season,
                "First_Future_Injury_Date": first_any["Date_From"] if first_any is not None else pd.NaT,
                "First_Future_Injury_Type": first_any["Injury_Type"] if first_any is not None else "",
                "First_Future_Injury_Category": first_any["Cause_Category"] if first_any is not None else "",
                "Days_To_First_Future_Injury": int((first_any["Date_From"] - match_date).days) if first_any is not None else np.nan,
            }
        )

    audited = pd.DataFrame(rows)
    return fp, audited


def summarize(audited: pd.DataFrame) -> pd.DataFrame:
    total = len(audited)
    fp_30 = int(audited["FP_At_30D"].sum())
    tp_60 = int(audited["Became_TP_60D"].sum())
    tp_90 = int(audited["Became_TP_90D"].sum())
    tp_season = int(audited["Became_TP_Season"].sum())
    still_false_season = int(total - tp_season)
    rows = [
        {"metric": "FP@30D", "count": fp_30, "share_of_top_5000_fp": fp_30 / total},
        {"metric": "FP devenus TP@60D", "count": tp_60, "share_of_top_5000_fp": tp_60 / total},
        {"metric": "FP devenus TP@90D", "count": tp_90, "share_of_top_5000_fp": tp_90 / total},
        {"metric": "FP devenus TP saison", "count": tp_season, "share_of_top_5000_fp": tp_season / total},
        {"metric": "Restent FP fin saison", "count": still_false_season, "share_of_top_5000_fp": still_false_season / total},
    ]
    return pd.DataFrame(rows)


def distribution_by_horizon(audited: pd.DataFrame) -> pd.DataFrame:
    converted = audited[audited["Became_TP_Season"].eq(1)].copy()
    bins = [30, 60, 90, 120, 180, 365]
    labels = ["31-60d", "61-90d", "91-120d", "121-180d", "181-365d"]
    converted["delay_bucket"] = pd.cut(
        converted["Days_To_First_Future_Injury"],
        bins=bins,
        labels=labels,
        right=True,
        include_lowest=False,
    )
    return (
        converted["delay_bucket"]
        .value_counts(dropna=False)
        .rename_axis("delay_bucket")
        .reset_index(name="count")
    )


def write_report(summary: pd.DataFrame, audited: pd.DataFrame, delay_dist: pd.DataFrame):
    season_examples = audited[audited["Became_TP_Season"].eq(1)].sort_values(
        ["Days_To_First_Future_Injury", "injury_probability"]
    )
    lines = [
        "# Injury V2 FP Temporal Audit",
        "",
        "Question: are the 5,000 highest-probability FP@30D truly false, or early warnings?",
        "",
        "Definition: FP@30D rows have `Target_Injury_Next_30D = 0`; we then check eligible Transfermarkt injuries after Match_Date within 60 days, 90 days, and until season end.",
        "",
        "Season end rule: June 30 after the match date.",
        "",
        "## Summary",
        "",
        summary.to_markdown(index=False, floatfmt=".3f"),
        "",
        "## Delay Distribution Among Season Conversions",
        "",
        delay_dist.to_markdown(index=False),
        "",
        "## Earliest Conversion Examples",
        "",
        season_examples[
            [
                "Nom",
                "Match_Date",
                "League",
                "injury_probability",
                "First_Future_Injury_Date",
                "Days_To_First_Future_Injury",
                "First_Future_Injury_Type",
                "First_Future_Injury_Category",
            ]
        ]
        .head(25)
        .to_markdown(index=False, floatfmt=".3f"),
    ]
    (OUT_DIR / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    _, audited = audit()
    summary = summarize(audited)
    delay_dist = distribution_by_horizon(audited)
    audited.to_csv(OUT_DIR / "top_5000_fp_temporal_audit.csv", index=False)
    summary.to_csv(OUT_DIR / "summary.csv", index=False)
    delay_dist.to_csv(OUT_DIR / "delay_distribution.csv", index=False)
    write_report(summary, audited, delay_dist)
    print(f"Report written to {OUT_DIR / 'report.md'}")
    print(summary.to_string(index=False))
    print(delay_dist.to_string(index=False))


if __name__ == "__main__":
    main()
