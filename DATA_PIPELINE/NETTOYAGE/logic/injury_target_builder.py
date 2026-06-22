"""
AthlytIQ - Injury Dataset V2 builder.

Builds the official injury target:
Target_Injury_Next_30D

Grain: one row = one player-match at Match_Date.
All medical features are computed strictly with injuries known before T.
The target is computed from Transfermarkt injuries starting in (T, T + 30d].
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
MATCH_DATA_PATH = ROOT / "DATA_PIPELINE" / "NETTOYAGE" / "data" / "merged_dataset_clean.csv"
INJURY_HISTORY_PATH = ROOT / "DATA_PIPELINE" / "SCRAPPING" / "data" / "raw" / "transfermarkt" / "injury_history.csv"
DATASET_V2_PATH = ROOT / "DATA_PIPELINE" / "NETTOYAGE" / "data" / "dataset_v2_injury.csv"

TARGET_COL = "Target_Injury_Next_30D"
HORIZON_DAYS = 30
LOOKBACK_DAYS = 365

EXCLUDED_INJURY_TYPES = {"NONE", "REST", "FITNESS", "N/A", "", "NAN"}
EXCLUDED_TARGET_CATEGORIES = {"NONE", "MALADIE"}

MEDICAL_FEATURES = [
    "Injury_History_Available",
    "Ambiguous_Player_Name",
    "Injury_Count_Career_Before_T",
    "Injury_Count_12M_Before_T",
    "Days_Since_Last_Injury",
    "Total_Injury_Days_12M",
    "Muscle_Injury_Count_12M",
    "Recurring_Same_Category_12M",
    "Last_Injury_Category",
    "Last_Injury_Duration_Days",
]

TARGET_AUDIT_COLUMNS = [
    TARGET_COL,
    "Next_Injury_Date",
    "Next_Injury_Type",
    "Next_Injury_Category",
    "Next_Injury_Duration_Days",
    "Days_To_Next_Injury",
]


@dataclass(frozen=True)
class DatasetV2Report:
    rows: int
    players: int
    target_positive_rows: int
    target_positive_rate: float
    players_with_injury_history: int
    players_without_injury_history: int
    ambiguous_player_names: int
    valid_injury_rows: int
    excluded_injury_rows: int

    def as_dict(self) -> dict:
        return {
            "rows": self.rows,
            "players": self.players,
            "target_positive_rows": self.target_positive_rows,
            "target_positive_rate": self.target_positive_rate,
            "players_with_injury_history": self.players_with_injury_history,
            "players_without_injury_history": self.players_without_injury_history,
            "ambiguous_player_names": self.ambiguous_player_names,
            "valid_injury_rows": self.valid_injury_rows,
            "excluded_injury_rows": self.excluded_injury_rows,
        }


def normalize_player_name(name: object) -> str:
    """Stable name key for current data, without fuzzy matching."""
    if pd.isna(name):
        return ""
    return " ".join(str(name).strip().split()).casefold()


def load_match_dataset(path: Path = MATCH_DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    if "Nom" not in df.columns or "Match_Date" not in df.columns:
        raise ValueError("Match dataset must contain 'Nom' and 'Match_Date'.")

    df = df.copy()
    df["Match_Date"] = pd.to_datetime(df["Match_Date"], errors="coerce")
    df = df.dropna(subset=["Nom", "Match_Date"])
    df["_player_key"] = df["Nom"].map(normalize_player_name)
    return df


def load_injury_history(path: Path = INJURY_HISTORY_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    required = {"Nom", "Injury_Type", "Date_From", "Date_To", "Duration_Days", "Cause_Category"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Injury history missing required columns: {missing}")
    return df


def _effective_return_date(df: pd.DataFrame) -> pd.Series:
    duration = pd.to_numeric(df["Duration_Days"], errors="coerce").fillna(0).clip(lower=0)
    estimated = df["Date_From"] + pd.to_timedelta(duration, unit="D")
    return df["Date_To"].fillna(estimated).fillna(df["Date_From"])


def clean_injury_history(injury_df: pd.DataFrame) -> pd.DataFrame:
    """Parse, type, and keep target-eligible physical injury events."""
    df = injury_df.copy()
    df["Nom"] = df["Nom"].astype(str).str.strip()
    df["_player_key"] = df["Nom"].map(normalize_player_name)
    df["Injury_Type"] = df["Injury_Type"].fillna("").astype(str).str.strip()
    df["Cause_Category"] = df["Cause_Category"].fillna("AUTRE").astype(str).str.strip().str.upper()
    df["Date_From"] = pd.to_datetime(df["Date_From"], errors="coerce")
    df["Date_To"] = pd.to_datetime(df["Date_To"], errors="coerce")
    df["Duration_Days"] = pd.to_numeric(df["Duration_Days"], errors="coerce").fillna(0).clip(lower=0)
    df["Return_Date_Effective"] = _effective_return_date(df)

    type_upper = df["Injury_Type"].str.upper()
    mask_valid_type = ~type_upper.isin(EXCLUDED_INJURY_TYPES)
    mask_valid_category = ~df["Cause_Category"].isin(EXCLUDED_TARGET_CATEGORIES)
    mask_valid_date = df["Date_From"].notna()

    df["Is_Target_Eligible_Injury"] = mask_valid_type & mask_valid_category & mask_valid_date
    return df[df["Is_Target_Eligible_Injury"]].sort_values(["_player_key", "Date_From"]).reset_index(drop=True)


def detect_ambiguous_players(match_df: pd.DataFrame) -> pd.Series:
    """Flags names appearing with more than one team in the match dataset."""
    if "Team" not in match_df.columns:
        return pd.Series(False, index=match_df.index)
    team_counts = match_df.groupby("_player_key")["Team"].nunique(dropna=True)
    ambiguous_keys = set(team_counts[team_counts > 1].index)
    return match_df["_player_key"].isin(ambiguous_keys)


def build_injury_index(injury_df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    return {
        key: group.sort_values("Date_From").reset_index(drop=True)
        for key, group in injury_df.groupby("_player_key", dropna=False)
    }


def _recent_window(injuries: pd.DataFrame, match_date: pd.Timestamp, days: int = LOOKBACK_DAYS) -> pd.DataFrame:
    start = match_date - pd.Timedelta(days=days)
    return injuries[(injuries["Date_From"] < match_date) & (injuries["Date_From"] >= start)]


def _past_injuries(injuries: pd.DataFrame, match_date: pd.Timestamp) -> pd.DataFrame:
    return injuries[injuries["Date_From"] < match_date]


def _future_injuries(injuries: pd.DataFrame, match_date: pd.Timestamp, horizon_days: int) -> pd.DataFrame:
    end_date = match_date + pd.Timedelta(days=horizon_days)
    return injuries[(injuries["Date_From"] > match_date) & (injuries["Date_From"] <= end_date)]


def _days_since_last_injury(past: pd.DataFrame, match_date: pd.Timestamp) -> int:
    if past.empty:
        return 9999
    last_return = past["Return_Date_Effective"].dropna().max()
    if pd.isna(last_return):
        last_return = past["Date_From"].max()
    return max(int((match_date - last_return).days), 0)


def _recurring_same_category_12m(recent: pd.DataFrame) -> int:
    if recent.empty:
        return 0
    counts = recent["Cause_Category"].value_counts()
    return int((counts >= 2).any())


def _empty_medical_features(history_available: bool, ambiguous: bool) -> dict:
    return {
        "Injury_History_Available": int(history_available),
        "Ambiguous_Player_Name": int(ambiguous),
        "Injury_Count_Career_Before_T": 0,
        "Injury_Count_12M_Before_T": 0,
        "Days_Since_Last_Injury": 9999,
        "Total_Injury_Days_12M": 0,
        "Muscle_Injury_Count_12M": 0,
        "Recurring_Same_Category_12M": 0,
        "Last_Injury_Category": "NONE",
        "Last_Injury_Duration_Days": 0,
    }


def _target_empty() -> dict:
    return {
        TARGET_COL: 0,
        "Next_Injury_Date": pd.NaT,
        "Next_Injury_Type": "",
        "Next_Injury_Category": "",
        "Next_Injury_Duration_Days": 0,
        "Days_To_Next_Injury": np.nan,
    }


def _medical_features_for_match(
    injuries: pd.DataFrame,
    match_date: pd.Timestamp,
    history_available: bool,
    ambiguous: bool,
) -> dict:
    features = _empty_medical_features(history_available, ambiguous)
    if injuries.empty:
        return features

    past = _past_injuries(injuries, match_date)
    recent = _recent_window(injuries, match_date)
    features["Injury_Count_Career_Before_T"] = int(len(past))
    features["Injury_Count_12M_Before_T"] = int(len(recent))
    features["Days_Since_Last_Injury"] = _days_since_last_injury(past, match_date)
    features["Total_Injury_Days_12M"] = int(recent["Duration_Days"].sum()) if not recent.empty else 0
    features["Muscle_Injury_Count_12M"] = int((recent["Cause_Category"] == "MUSCULAIRE").sum())
    features["Recurring_Same_Category_12M"] = _recurring_same_category_12m(recent)

    if not past.empty:
        last = past.sort_values(["Date_From", "Return_Date_Effective"]).iloc[-1]
        features["Last_Injury_Category"] = str(last.get("Cause_Category", "AUTRE"))
        features["Last_Injury_Duration_Days"] = int(last.get("Duration_Days", 0))

    return features


def _target_for_match(injuries: pd.DataFrame, match_date: pd.Timestamp, horizon_days: int) -> dict:
    target = _target_empty()
    if injuries.empty:
        return target

    future = _future_injuries(injuries, match_date, horizon_days)
    if future.empty:
        return target

    first = future.sort_values("Date_From").iloc[0]
    days_to_injury = int((first["Date_From"] - match_date).days)
    target.update(
        {
            TARGET_COL: 1,
            "Next_Injury_Date": first["Date_From"],
            "Next_Injury_Type": str(first.get("Injury_Type", "")),
            "Next_Injury_Category": str(first.get("Cause_Category", "")),
            "Next_Injury_Duration_Days": int(first.get("Duration_Days", 0)),
            "Days_To_Next_Injury": days_to_injury,
        }
    )
    return target


def generate_target_injury_next_30d(
    match_df: pd.DataFrame,
    injury_df: pd.DataFrame,
    horizon_days: int = HORIZON_DAYS,
) -> pd.DataFrame:
    """Generate medical features and Target_Injury_Next_30D."""
    matches = match_df.copy()
    if "_player_key" not in matches.columns:
        matches["_player_key"] = matches["Nom"].map(normalize_player_name)
    matches["Match_Date"] = pd.to_datetime(matches["Match_Date"], errors="coerce")
    matches = matches.dropna(subset=["Match_Date"]).copy()

    injuries_clean = clean_injury_history(injury_df)
    injury_index = build_injury_index(injuries_clean)
    ambiguous = detect_ambiguous_players(matches)
    history_keys = set(injury_index.keys())

    generated_rows: List[dict] = []
    for idx, row in matches.iterrows():
        player_key = row["_player_key"]
        match_date = row["Match_Date"]
        player_injuries = injury_index.get(player_key, pd.DataFrame())
        history_available = player_key in history_keys
        is_ambiguous = bool(ambiguous.loc[idx])

        generated = {}
        generated.update(
            _medical_features_for_match(
                injuries=player_injuries,
                match_date=match_date,
                history_available=history_available,
                ambiguous=is_ambiguous,
            )
        )
        generated.update(_target_for_match(player_injuries, match_date, horizon_days))
        generated_rows.append(generated)

    generated_df = pd.DataFrame(generated_rows, index=matches.index)
    output = pd.concat([matches, generated_df], axis=1)
    output = output.drop(columns=["_player_key"], errors="ignore")
    return output


def validate_dataset_v2(df: pd.DataFrame, injury_df: Optional[pd.DataFrame] = None) -> DatasetV2Report:
    rows = int(len(df))
    players = int(df["Nom"].nunique()) if "Nom" in df.columns else 0
    positives = int(df[TARGET_COL].sum()) if TARGET_COL in df.columns else 0
    rate = float(positives / rows) if rows else 0.0
    with_history = int(df.groupby("Nom")["Injury_History_Available"].max().sum()) if "Injury_History_Available" in df.columns else 0
    without_history = max(players - with_history, 0)
    ambiguous_names = int(df.groupby("Nom")["Ambiguous_Player_Name"].max().sum()) if "Ambiguous_Player_Name" in df.columns else 0

    valid_injury_rows = 0
    excluded_injury_rows = 0
    if injury_df is not None:
        valid_injury_rows = int(len(clean_injury_history(injury_df)))
        excluded_injury_rows = int(len(injury_df) - valid_injury_rows)

    return DatasetV2Report(
        rows=rows,
        players=players,
        target_positive_rows=positives,
        target_positive_rate=rate,
        players_with_injury_history=with_history,
        players_without_injury_history=without_history,
        ambiguous_player_names=ambiguous_names,
        valid_injury_rows=valid_injury_rows,
        excluded_injury_rows=excluded_injury_rows,
    )


def build_dataset_v2(
    match_path: Path = MATCH_DATA_PATH,
    injury_path: Path = INJURY_HISTORY_PATH,
    output_path: Path = DATASET_V2_PATH,
    horizon_days: int = HORIZON_DAYS,
) -> tuple[pd.DataFrame, DatasetV2Report]:
    matches = load_match_dataset(match_path)
    injuries = load_injury_history(injury_path)
    dataset_v2 = generate_target_injury_next_30d(matches, injuries, horizon_days=horizon_days)
    report = validate_dataset_v2(dataset_v2, injuries)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    dataset_v2.to_csv(output_path, index=False, encoding="utf-8-sig")
    return dataset_v2, report


def print_report(report: DatasetV2Report, output_path: Path = DATASET_V2_PATH) -> None:
    print("\nDataset V2 injury generated")
    print(f"  Output: {output_path}")
    print(f"  Rows: {report.rows:,}")
    print(f"  Players: {report.players:,}")
    print(f"  Target positives: {report.target_positive_rows:,} ({report.target_positive_rate:.2%})")
    print(f"  Players with injury history: {report.players_with_injury_history:,}")
    print(f"  Players without injury history: {report.players_without_injury_history:,}")
    print(f"  Ambiguous player names: {report.ambiguous_player_names:,}")
    print(f"  Valid injury rows: {report.valid_injury_rows:,}")
    print(f"  Excluded injury rows: {report.excluded_injury_rows:,}")
