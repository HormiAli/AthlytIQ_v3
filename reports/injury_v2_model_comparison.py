"""
Compare Injury V2 models on the exact same Dataset V2, temporal split,
current features, and Target_Injury_Next_30D.

Models:
  - Logistic Regression
  - Random Forest
  - Gradient Boosting
  - CatBoostClassifier

Outputs:
  reports/injury_v2_model_comparison/
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from catboost import CatBoostClassifier
from sklearn.calibration import calibration_curve
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
    precision_recall_curve,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from LM.models.injury_predictor import SAVE_DIR, TARGET, _preparer_features_injury, _split_temporel


DATA_PATH = ROOT / "DATA_PIPELINE" / "NETTOYAGE" / "data" / "dataset_v2_injury.csv"
OUT_DIR = ROOT / "reports" / "injury_v2_model_comparison"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BUSINESS_THRESHOLD = 0.60


def load_data():
    df = pd.read_csv(DATA_PATH, encoding="utf-8-sig", low_memory=False)
    df["Match_Date"] = pd.to_datetime(df["Match_Date"], errors="coerce")
    df = _preparer_features_injury(df)

    features = joblib.load(SAVE_DIR / "injury_features.joblib")
    clean = df[features + [TARGET, "Match_Date"]].replace([np.inf, -np.inf], np.nan).dropna(subset=[TARGET]).copy()
    clean[features] = clean[features].fillna(0)
    clean[TARGET] = clean[TARGET].astype(int)
    X_train, X_test, y_train, y_test = _split_temporel(clean, features, TARGET)
    return features, X_train, X_test, y_train, y_test


def build_models(y_train):
    pos = int(y_train.sum())
    neg = int(len(y_train) - pos)
    scale_pos_weight = neg / max(pos, 1)

    return {
        "Logistic Regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    LogisticRegression(
                        class_weight="balanced",
                        max_iter=2000,
                        solver="lbfgs",
                        random_state=42,
                    ),
                ),
            ]
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=8,
            min_samples_leaf=5,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=180,
            learning_rate=0.05,
            max_depth=4,
            random_state=42,
        ),
        "CatBoost": CatBoostClassifier(
            iterations=500,
            depth=6,
            learning_rate=0.04,
            loss_function="Logloss",
            eval_metric="AUC",
            random_seed=42,
            verbose=False,
            allow_writing_files=False,
            scale_pos_weight=scale_pos_weight,
        ),
    }


def predict_proba(model, X_test):
    return model.predict_proba(X_test)[:, 1]


def evaluate_model(name, model, X_test, y_test, proba):
    pred = (proba >= BUSINESS_THRESHOLD).astype(int)
    return {
        "model": name,
        "roc_auc": roc_auc_score(y_test, proba),
        "pr_auc": average_precision_score(y_test, proba),
        "brier_score": brier_score_loss(y_test, proba),
        "precision_at_0_60": precision_score(y_test, pred, zero_division=0),
        "recall_at_0_60": recall_score(y_test, pred, zero_division=0),
        "f1_at_0_60": f1_score(y_test, pred, zero_division=0),
        "balanced_accuracy_at_0_60": balanced_accuracy_score(y_test, pred),
        "predicted_positive_rate_at_0_60": float(pred.mean()),
    }


def expected_calibration_error(y_true, proba, n_bins=10):
    bins = np.linspace(0, 1, n_bins + 1)
    bin_ids = np.digitize(proba, bins[1:-1], right=True)
    ece = 0.0
    rows = []
    for i in range(n_bins):
        mask = bin_ids == i
        if not np.any(mask):
            continue
        avg_conf = float(np.mean(proba[mask]))
        avg_true = float(np.mean(y_true[mask]))
        weight = float(np.mean(mask))
        ece += weight * abs(avg_conf - avg_true)
        rows.append({"bin": i, "n": int(mask.sum()), "mean_pred": avg_conf, "event_rate": avg_true})
    return ece, pd.DataFrame(rows)


def plot_roc_pr(results, y_test):
    fig, ax = plt.subplots(figsize=(7, 5))
    for name, item in results.items():
        fpr, tpr, _ = roc_curve(y_test, item["proba"])
        ax.plot(fpr, tpr, label=f"{name} ({roc_auc_score(y_test, item['proba']):.3f})")
    ax.plot([0, 1], [0, 1], linestyle="--", color="gray")
    ax.set_title("Injury V2 ROC Comparison")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "roc_comparison.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 5))
    for name, item in results.items():
        precision, recall, _ = precision_recall_curve(y_test, item["proba"])
        ax.plot(recall, precision, label=f"{name} ({average_precision_score(y_test, item['proba']):.3f})")
    ax.set_title("Injury V2 Precision-Recall Comparison")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "precision_recall_comparison.png", dpi=180)
    plt.close(fig)


def plot_calibration(results, y_test):
    fig, ax = plt.subplots(figsize=(7, 5))
    rows = []
    for name, item in results.items():
        proba = item["proba"]
        prob_true, prob_pred = calibration_curve(y_test, proba, n_bins=10, strategy="quantile")
        ax.plot(prob_pred, prob_true, marker="o", label=name)
        ece, bins = expected_calibration_error(y_test.to_numpy(), proba)
        bins.insert(0, "model", name)
        rows.append({"model": name, "ece_10_bins": ece})
        bins.to_csv(OUT_DIR / f"calibration_bins_{safe_name(name)}.csv", index=False)

    ax.plot([0, 1], [0, 1], linestyle="--", color="gray", label="Perfect")
    ax.set_title("Injury V2 Calibration Comparison")
    ax.set_xlabel("Mean Predicted Probability")
    ax.set_ylabel("Observed Event Rate")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "calibration_comparison.png", dpi=180)
    plt.close(fig)
    return pd.DataFrame(rows)


def safe_name(name):
    return name.lower().replace(" ", "_").replace("-", "_")


def shap_top20(name, model, features, X_train, X_test):
    sample = X_test.sample(min(1500, len(X_test)), random_state=42)
    values = None

    try:
        if name == "Logistic Regression":
            scaler = model.named_steps["scaler"]
            lr = model.named_steps["model"]
            background = pd.DataFrame(
                scaler.transform(X_train.sample(min(1000, len(X_train)), random_state=42)),
                columns=features,
            )
            sample_t = pd.DataFrame(scaler.transform(sample), columns=features)
            explainer = shap.LinearExplainer(lr, background)
            values = explainer.shap_values(sample_t)
        else:
            explainer = shap.TreeExplainer(model)
            values = explainer.shap_values(sample)
            if isinstance(values, list):
                values = values[1]
            elif getattr(values, "ndim", 0) == 3:
                values = values[:, :, 1]
    except Exception:
        # Robust fallback: model native importances or coefficients.
        if name == "Logistic Regression":
            importance = np.abs(model.named_steps["model"].coef_[0])
        elif hasattr(model, "feature_importances_"):
            importance = np.asarray(model.feature_importances_)
        else:
            importance = np.zeros(len(features))
        top = (
            pd.DataFrame({"feature": features, "mean_abs_shap": importance, "method": "fallback_importance"})
            .sort_values("mean_abs_shap", ascending=False)
            .head(20)
            .reset_index(drop=True)
        )
        return top

    importance = np.abs(values).mean(axis=0)
    top = (
        pd.DataFrame({"feature": features, "mean_abs_shap": importance, "method": "shap"})
        .sort_values("mean_abs_shap", ascending=False)
        .head(20)
        .reset_index(drop=True)
    )
    return top


def plot_shap_bar(name, top):
    fig, ax = plt.subplots(figsize=(8, 7))
    plot_df = top.sort_values("mean_abs_shap")
    ax.barh(plot_df["feature"], plot_df["mean_abs_shap"])
    ax.set_title(f"Top 20 SHAP - {name}")
    ax.set_xlabel("Mean |SHAP value|")
    fig.tight_layout()
    fig.savefig(OUT_DIR / f"shap_top20_{safe_name(name)}.png", dpi=180)
    plt.close(fig)


def write_report(metrics, calibration, shap_tables):
    best = metrics.sort_values("pr_auc", ascending=False).iloc[0]
    baseline_gb = metrics.loc[metrics["model"].eq("Gradient Boosting")].iloc[0]
    cat = metrics.loc[metrics["model"].eq("CatBoost")].iloc[0]
    delta_pr = cat["pr_auc"] - baseline_gb["pr_auc"]
    delta_roc = cat["roc_auc"] - baseline_gb["roc_auc"]
    delta_brier = baseline_gb["brier_score"] - cat["brier_score"]

    lines = [
        "# Injury V2 Model Comparison",
        "",
        "Same Dataset V2, temporal split, features, and Target_Injury_Next_30D.",
        "",
        "## Metrics",
        "",
        metrics.to_markdown(index=False, floatfmt=".4f"),
        "",
        "## Calibration",
        "",
        calibration.to_markdown(index=False, floatfmt=".4f"),
        "",
        "## CatBoost Gain Versus Gradient Boosting",
        "",
        f"- Delta ROC-AUC: `{delta_roc:.4f}`",
        f"- Delta PR-AUC: `{delta_pr:.4f}`",
        f"- Delta Brier improvement: `{delta_brier:.4f}`",
        "",
        "A gain is treated as significant only if PR-AUC improves by at least 0.01 and Brier Score does not degrade.",
        "",
        f"Best model by PR-AUC: `{best['model']}` (`{best['pr_auc']:.4f}`).",
        "",
        "## Top 20 SHAP Features",
    ]
    for name, table in shap_tables.items():
        lines.extend(["", f"### {name}", "", table.to_markdown(index=False, floatfmt=".6f")])

    lines.extend(
        [
            "",
            "## Generated Figures",
            "",
            "- `roc_comparison.png`",
            "- `precision_recall_comparison.png`",
            "- `calibration_comparison.png`",
            "- `shap_top20_<model>.png`",
        ]
    )
    (OUT_DIR / "report.md").write_text("\n".join(lines), encoding="utf-8")

    summary = {
        "best_by_pr_auc": best.to_dict(),
        "catboost_vs_gradient_boosting": {
            "delta_roc_auc": float(delta_roc),
            "delta_pr_auc": float(delta_pr),
            "delta_brier_improvement": float(delta_brier),
            "significant_gain": bool(delta_pr >= 0.01 and delta_brier >= 0),
        },
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main():
    features, X_train, X_test, y_train, y_test = load_data()
    models = build_models(y_train)
    results = {}
    metric_rows = []

    for name, model in models.items():
        print(f"Training {name}...")
        model.fit(X_train, y_train)
        proba = predict_proba(model, X_test)
        results[name] = {"model": model, "proba": proba}
        metric_rows.append(evaluate_model(name, model, X_test, y_test, proba))
        joblib.dump(model, OUT_DIR / f"model_{safe_name(name)}.joblib")

    metrics = pd.DataFrame(metric_rows).sort_values("pr_auc", ascending=False).reset_index(drop=True)
    metrics.to_csv(OUT_DIR / "model_metrics.csv", index=False)

    plot_roc_pr(results, y_test)
    calibration = plot_calibration(results, y_test)
    calibration.to_csv(OUT_DIR / "calibration_summary.csv", index=False)

    shap_tables = {}
    for name, item in results.items():
        print(f"SHAP {name}...")
        top = shap_top20(name, item["model"], features, X_train, X_test)
        shap_tables[name] = top
        top.to_csv(OUT_DIR / f"shap_top20_{safe_name(name)}.csv", index=False)
        plot_shap_bar(name, top)

    write_report(metrics, calibration, shap_tables)
    print(f"Report written to: {OUT_DIR / 'report.md'}")
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()
