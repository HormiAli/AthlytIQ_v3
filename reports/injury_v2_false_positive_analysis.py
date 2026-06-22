"""
Analyze the 5,000 highest-probability false positives for Injury V2.

Compares them against true positives on:
  - age
  - position
  - league
  - injury history
  - recent load
  - match density
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import joblib
import numpy as np
import pandas as pd

from LM.models.injury_predictor import SAVE_DIR, TARGET, _preparer_features_injury


DATA_PATH = ROOT / "DATA_PIPELINE" / "NETTOYAGE" / "data" / "dataset_v2_injury.csv"
INJURY_PATH = ROOT / "DATA_PIPELINE" / "SCRAPPING" / "data" / "raw" / "transfermarkt" / "injury_history.csv"
OUT_DIR = ROOT / "reports" / "injury_v2_fp_analysis"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def normalize_name(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().split()).casefold()


def load_position_map():
    injuries = pd.read_csv(INJURY_PATH, encoding="utf-8-sig", low_memory=False)
    injuries["_player_key"] = injuries["Nom"].map(normalize_name)
    injuries["Position"] = injuries["Position"].replace("", np.nan)
    pos = (
        injuries.dropna(subset=["Position"])
        .groupby("_player_key")["Position"]
        .agg(lambda s: s.mode().iloc[0] if not s.mode().empty else s.iloc[-1])
    )
    return pos.to_dict()


def build_scored_test_set():
    raw = pd.read_csv(DATA_PATH, encoding="utf-8-sig", low_memory=False)
    raw["Match_Date"] = pd.to_datetime(raw["Match_Date"], errors="coerce")
    raw["_row_id"] = np.arange(len(raw))

    df = _preparer_features_injury(raw)
    features = joblib.load(SAVE_DIR / "injury_features.joblib")
    keep = [
        "_row_id",
        "Nom",
        "Match_Date",
        "Age",
        "Team",
        "League",
        TARGET,
    ] + features
    keep = [c for c in keep if c in df.columns]
    clean = df[keep].replace([np.inf, -np.inf], np.nan).dropna(subset=[TARGET]).copy()
    clean[features] = clean[features].fillna(0)
    clean[TARGET] = clean[TARGET].astype(int)

    data = clean.sort_values("Match_Date").reset_index(drop=True)
    unique_dates = data["Match_Date"].dropna().sort_values().unique()
    cutoff = unique_dates[int(len(unique_dates) * 0.8)]
    test = data[data["Match_Date"] >= cutoff].copy()

    scaler = joblib.load(SAVE_DIR / "injury_scaler.joblib")
    gb = joblib.load(SAVE_DIR / "injury_model_gb.joblib")
    rf = joblib.load(SAVE_DIR / "injury_model_rf.joblib")
    X = test[features]
    X_scaled = scaler.transform(X)
    test["injury_probability"] = (
        gb.predict_proba(X_scaled)[:, 1] * 0.6
        + rf.predict_proba(X_scaled)[:, 1] * 0.4
    )

    pos_map = load_position_map()
    test["_player_key"] = test["Nom"].map(normalize_name)
    test["Position_TM"] = test["_player_key"].map(pos_map).fillna("UNKNOWN")
    return test, features, cutoff


def summarize_numeric(df, group_name, cols):
    rows = []
    for col in cols:
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        rows.append(
            {
                "group": group_name,
                "feature": col,
                "count": int(series.count()),
                "mean": float(series.mean()) if len(series) else np.nan,
                "median": float(series.median()) if len(series) else np.nan,
                "p25": float(series.quantile(0.25)) if len(series) else np.nan,
                "p75": float(series.quantile(0.75)) if len(series) else np.nan,
                "std": float(series.std()) if len(series) > 1 else 0.0,
            }
        )
    return pd.DataFrame(rows)


def distribution(df, col, group_name, top_n=20):
    if col not in df.columns:
        return pd.DataFrame()
    out = (
        df[col]
        .fillna("UNKNOWN")
        .astype(str)
        .value_counts(normalize=False)
        .rename_axis(col)
        .reset_index(name="count")
    )
    out["share"] = out["count"] / max(len(df), 1)
    out.insert(0, "group", group_name)
    return out.head(top_n)


def compare_numeric(fp, tp, cols):
    rows = []
    for col in cols:
        if col not in fp.columns or col not in tp.columns:
            continue
        fp_s = pd.to_numeric(fp[col], errors="coerce").dropna()
        tp_s = pd.to_numeric(tp[col], errors="coerce").dropna()
        rows.append(
            {
                "feature": col,
                "false_positive_mean": float(fp_s.mean()) if len(fp_s) else np.nan,
                "true_positive_mean": float(tp_s.mean()) if len(tp_s) else np.nan,
                "delta_fp_minus_tp": float(fp_s.mean() - tp_s.mean()) if len(fp_s) and len(tp_s) else np.nan,
                "false_positive_median": float(fp_s.median()) if len(fp_s) else np.nan,
                "true_positive_median": float(tp_s.median()) if len(tp_s) else np.nan,
            }
        )
    return pd.DataFrame(rows).sort_values("delta_fp_minus_tp", key=lambda s: s.abs(), ascending=False)


def write_report(test, top_fp, tp, numeric_compare, league_dist, position_dist):
    lines = []
    lines.append("# Injury V2 False Positive Analysis\n")
    lines.append("Scope: temporal test set. False positives are the 5,000 highest-probability rows with `Target_Injury_Next_30D = 0`.\n")
    lines.append("## Population\n")
    lines.append(f"- Test rows: `{len(test):,}`")
    lines.append(f"- True positives compared: `{len(tp):,}`")
    lines.append(f"- Top false positives compared: `{len(top_fp):,}`")
    lines.append(f"- FP probability range: `{top_fp['injury_probability'].min():.4f}` to `{top_fp['injury_probability'].max():.4f}`")
    lines.append(f"- TP probability range: `{tp['injury_probability'].min():.4f}` to `{tp['injury_probability'].max():.4f}`")

    lines.append("\n## Numeric Differences\n")
    lines.append(numeric_compare.to_markdown(index=False, floatfmt=".3f"))

    lines.append("\n## League Distribution - Top False Positives\n")
    lines.append(league_dist[league_dist["group"].eq("top_false_positive")].head(15).to_markdown(index=False, floatfmt=".3f"))
    lines.append("\n## League Distribution - True Positives\n")
    lines.append(league_dist[league_dist["group"].eq("true_positive")].head(15).to_markdown(index=False, floatfmt=".3f"))

    lines.append("\n## Position Distribution - Top False Positives\n")
    lines.append(position_dist[position_dist["group"].eq("top_false_positive")].head(15).to_markdown(index=False, floatfmt=".3f"))
    lines.append("\n## Position Distribution - True Positives\n")
    lines.append(position_dist[position_dist["group"].eq("true_positive")].head(15).to_markdown(index=False, floatfmt=".3f"))

    lines.append("\n## Main Findings\n")
    for _, row in numeric_compare.head(10).iterrows():
        direction = "higher" if row["delta_fp_minus_tp"] > 0 else "lower"
        lines.append(
            f"- `{row['feature']}` is {direction} in top false positives "
            f"({row['false_positive_mean']:.3f}) than true positives ({row['true_positive_mean']:.3f})."
        )

    (OUT_DIR / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    test, features, cutoff = build_scored_test_set()
    false_pool = test[test[TARGET].eq(0)].copy()
    top_fp = false_pool.sort_values("injury_probability", ascending=False).head(5000).copy()
    tp = test[test[TARGET].eq(1)].copy()

    numeric_cols = [
        "Age",
        "injury_probability",
        "Injury_History_Available",
        "Injury_Count_Career_Before_T",
        "Injury_Count_12M_Before_T",
        "Days_Since_Last_Injury",
        "Total_Injury_Days_12M",
        "Muscle_Injury_Count_12M",
        "Recurring_Same_Category_12M",
        "Last_Injury_Duration_Days",
        "Fatigue_Score",
        "ACWR",
        "Fatigue_Index",
        "Days_Since_Last",
        "Days_Rest",
        "Match_Density",
        "Congestion_Risk",
    ]

    summaries = pd.concat(
        [
            summarize_numeric(top_fp, "top_false_positive", numeric_cols),
            summarize_numeric(tp, "true_positive", numeric_cols),
        ],
        ignore_index=True,
    )
    numeric_compare = compare_numeric(top_fp, tp, numeric_cols)
    league_dist = pd.concat(
        [
            distribution(top_fp, "League", "top_false_positive"),
            distribution(tp, "League", "true_positive"),
        ],
        ignore_index=True,
    )
    position_dist = pd.concat(
        [
            distribution(top_fp, "Position_TM", "top_false_positive"),
            distribution(tp, "Position_TM", "true_positive"),
        ],
        ignore_index=True,
    )

    top_fp.to_csv(OUT_DIR / "top_5000_false_positives.csv", index=False)
    tp.to_csv(OUT_DIR / "true_positives.csv", index=False)
    summaries.to_csv(OUT_DIR / "group_numeric_summary.csv", index=False)
    numeric_compare.to_csv(OUT_DIR / "numeric_differences.csv", index=False)
    league_dist.to_csv(OUT_DIR / "league_distribution.csv", index=False)
    position_dist.to_csv(OUT_DIR / "position_distribution.csv", index=False)
    write_report(test, top_fp, tp, numeric_compare, league_dist, position_dist)

    print(f"Report written to {OUT_DIR / 'report.md'}")
    print("Cutoff date:", cutoff)
    print("Top FP:", len(top_fp), "TP:", len(tp), "Test:", len(test))
    print(numeric_compare.to_string(index=False))


if __name__ == "__main__":
    main()
