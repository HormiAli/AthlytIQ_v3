"""
Generate the complete evaluation report for Injury V2.

Outputs are written to reports/injury_v2_analysis/.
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
from sklearn.calibration import calibration_curve
from sklearn.metrics import (
    auc,
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

from LM.models.injury_predictor import (
    SAVE_DIR,
    TARGET,
    _preparer_features_injury,
    _split_temporel,
)


DATA_PATH = ROOT / "DATA_PIPELINE" / "NETTOYAGE" / "data" / "dataset_v2_injury.csv"
OUT_DIR = ROOT / "reports" / "injury_v2_analysis"
OUT_DIR.mkdir(parents=True, exist_ok=True)

THRESHOLDS = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80]


def load_eval_data():
    df = pd.read_csv(DATA_PATH, encoding="utf-8-sig", low_memory=False)
    df["Match_Date"] = pd.to_datetime(df["Match_Date"], errors="coerce")
    df = _preparer_features_injury(df)

    features = joblib.load(SAVE_DIR / "injury_features.joblib")
    keep = features + [TARGET, "Match_Date"]
    clean = df[keep].replace([np.inf, -np.inf], np.nan).dropna(subset=[TARGET]).copy()
    clean[features] = clean[features].fillna(0)
    clean[TARGET] = clean[TARGET].astype(int)

    X_train, X_test, y_train, y_test = _split_temporel(clean, features, TARGET)
    scaler = joblib.load(SAVE_DIR / "injury_scaler.joblib")
    gb = joblib.load(SAVE_DIR / "injury_model_gb.joblib")
    rf = joblib.load(SAVE_DIR / "injury_model_rf.joblib")

    X_test_scaled = scaler.transform(X_test)
    proba_gb = gb.predict_proba(X_test_scaled)[:, 1]
    proba_rf = rf.predict_proba(X_test_scaled)[:, 1]
    proba = proba_gb * 0.6 + proba_rf * 0.4

    return {
        "features": features,
        "clean": clean,
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "scaler": scaler,
        "gb": gb,
        "rf": rf,
        "proba": proba,
        "proba_gb": proba_gb,
        "proba_rf": proba_rf,
    }


def metrics_by_threshold(y_true, proba):
    rows = []
    matrices = {}
    reports = {}
    for threshold in THRESHOLDS:
        pred = (proba >= threshold).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
        rows.append(
            {
                "threshold": threshold,
                "tn": int(tn),
                "fp": int(fp),
                "fn": int(fn),
                "tp": int(tp),
                "precision": precision_score(y_true, pred, zero_division=0),
                "recall": recall_score(y_true, pred, zero_division=0),
                "f1": f1_score(y_true, pred, zero_division=0),
                "balanced_accuracy": balanced_accuracy_score(y_true, pred),
                "predicted_positive_rate": float(pred.mean()),
            }
        )
        matrices[f"{threshold:.2f}"] = [[int(tn), int(fp)], [int(fn), int(tp)]]
        reports[f"{threshold:.2f}"] = classification_report(y_true, pred, zero_division=0)
    return pd.DataFrame(rows), matrices, reports


def choose_thresholds(metrics: pd.DataFrame):
    best_f1 = metrics.loc[metrics["f1"].idxmax()]
    best_recall = metrics.loc[metrics["recall"].idxmax()]
    best_precision = metrics.loc[metrics["precision"].idxmax()]

    # Business risk: maximize recall while keeping precision non-zero and
    # predicted positive workload below roughly half the population.
    candidates = metrics[(metrics["predicted_positive_rate"] <= 0.50) & (metrics["precision"] > 0)]
    if candidates.empty:
        business = metrics.loc[metrics["balanced_accuracy"].idxmax()]
    else:
        candidates = candidates.assign(
            business_score=(
                candidates["recall"] * 0.55
                + candidates["precision"] * 0.20
                + candidates["balanced_accuracy"] * 0.25
            )
        )
        business = candidates.loc[candidates["business_score"].idxmax()]

    return {
        "best_f1": best_f1.to_dict(),
        "best_recall": best_recall.to_dict(),
        "best_precision": best_precision.to_dict(),
        "business_risk": business.to_dict(),
    }


def plot_confusion_matrix(matrix, title, path):
    arr = np.array(matrix)
    fig, ax = plt.subplots(figsize=(5, 4))
    im = ax.imshow(arr, cmap="Blues")
    ax.set_title(title)
    ax.set_xticks([0, 1], labels=["Pred 0", "Pred 1"])
    ax.set_yticks([0, 1], labels=["True 0", "True 1"])
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{arr[i, j]:,}", ha="center", va="center", color="black")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def plot_curves(y_true, proba):
    fpr, tpr, _ = roc_curve(y_true, proba)
    roc_auc = roc_auc_score(y_true, proba)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(fpr, tpr, label=f"ROC-AUC = {roc_auc:.3f}")
    ax.plot([0, 1], [0, 1], linestyle="--", color="gray")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title("Injury V2 ROC Curve")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "roc_curve.png", dpi=180)
    plt.close(fig)

    precision, recall, _ = precision_recall_curve(y_true, proba)
    pr_auc = average_precision_score(y_true, proba)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(recall, precision, label=f"PR-AUC = {pr_auc:.3f}")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_title("Injury V2 Precision-Recall Curve")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "precision_recall_curve.png", dpi=180)
    plt.close(fig)

    prob_true, prob_pred = calibration_curve(y_true, proba, n_bins=10, strategy="quantile")
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(prob_pred, prob_true, marker="o", label="Model")
    ax.plot([0, 1], [0, 1], linestyle="--", color="gray", label="Perfect calibration")
    ax.set_xlabel("Mean Predicted Probability")
    ax.set_ylabel("Observed Frequency")
    ax.set_title("Injury V2 Calibration Curve")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "calibration_curve.png", dpi=180)
    plt.close(fig)


def compute_shap_top20(bundle):
    features = bundle["features"]
    X_test = bundle["X_test"]
    scaler = bundle["scaler"]
    rf = bundle["rf"]

    sample_size = min(2000, len(X_test))
    X_sample = X_test.sample(sample_size, random_state=42)
    X_sample_scaled = pd.DataFrame(
        scaler.transform(X_sample),
        columns=features,
        index=X_sample.index,
    )

    explainer = shap.TreeExplainer(rf)
    shap_values = explainer.shap_values(X_sample_scaled)
    if isinstance(shap_values, list):
        values = shap_values[1]
    elif getattr(shap_values, "ndim", 0) == 3:
        values = shap_values[:, :, 1]
    else:
        values = shap_values

    importance = np.abs(values).mean(axis=0)
    top = (
        pd.DataFrame({"feature": features, "mean_abs_shap": importance})
        .sort_values("mean_abs_shap", ascending=False)
        .head(20)
        .reset_index(drop=True)
    )
    top.to_csv(OUT_DIR / "shap_top20.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 7))
    top_plot = top.sort_values("mean_abs_shap")
    ax.barh(top_plot["feature"], top_plot["mean_abs_shap"])
    ax.set_xlabel("Mean |SHAP value|")
    ax.set_title("Injury V2 Top 20 SHAP Features (Random Forest)")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "shap_top20.png", dpi=180)
    plt.close(fig)
    return top


def write_report(bundle, metrics, matrices, reports, choices, shap_top):
    y_test = bundle["y_test"]
    proba = bundle["proba"]
    global_metrics = {
        "roc_auc": roc_auc_score(y_test, proba),
        "pr_auc": average_precision_score(y_test, proba),
        "brier_score": brier_score_loss(y_test, proba),
        "test_rows": int(len(y_test)),
        "test_positives": int(y_test.sum()),
        "test_positive_rate": float(y_test.mean()),
    }
    with open(OUT_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump({"global_metrics": global_metrics, "threshold_choices": choices}, f, indent=2)

    default_threshold = 0.50
    default_report = reports[f"{default_threshold:.2f}"]
    default_matrix = matrices[f"{default_threshold:.2f}"]

    lines = []
    lines.append("# Injury V2 Evaluation Report\n")
    lines.append("## Global Test Metrics\n")
    for key, value in global_metrics.items():
        lines.append(f"- `{key}`: {value:.4f}" if isinstance(value, float) else f"- `{key}`: {value}")

    lines.append("\n## Metrics By Threshold\n")
    lines.append(metrics.to_markdown(index=False, floatfmt=".4f"))

    lines.append("\n## Confusion Matrix At 0.50\n")
    lines.append("Rows: true class `[0, 1]`; columns: predicted class `[0, 1]`.\n")
    lines.append(f"```text\n{np.array(default_matrix)}\n```")

    lines.append("\n## Classification Report At 0.50\n")
    lines.append(f"```text\n{default_report}\n```")

    lines.append("\n## Threshold Selection\n")
    for name, row in choices.items():
        lines.append(
            f"- `{name}`: threshold={row['threshold']:.2f}, "
            f"precision={row['precision']:.4f}, recall={row['recall']:.4f}, "
            f"f1={row['f1']:.4f}, balanced_accuracy={row['balanced_accuracy']:.4f}, "
            f"predicted_positive_rate={row['predicted_positive_rate']:.4f}"
        )

    lines.append("\n## Top 20 SHAP Features\n")
    lines.append(shap_top.to_markdown(index=False, floatfmt=".6f"))

    lines.append("\n## Generated Figures\n")
    lines.append("- `roc_curve.png`")
    lines.append("- `precision_recall_curve.png`")
    lines.append("- `calibration_curve.png`")
    lines.append("- `confusion_matrix_threshold_0.50.png`")
    lines.append("- `shap_top20.png`")

    (OUT_DIR / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    bundle = load_eval_data()
    y_test = bundle["y_test"]
    proba = bundle["proba"]

    metrics, matrices, reports = metrics_by_threshold(y_test, proba)
    metrics.to_csv(OUT_DIR / "metrics_by_threshold.csv", index=False)
    (OUT_DIR / "classification_report_threshold_0.50.txt").write_text(reports["0.50"], encoding="utf-8")

    for key, matrix in matrices.items():
        np.savetxt(OUT_DIR / f"confusion_matrix_threshold_{key}.csv", np.array(matrix), fmt="%d", delimiter=",")
    plot_confusion_matrix(matrices["0.50"], "Confusion Matrix - Threshold 0.50", OUT_DIR / "confusion_matrix_threshold_0.50.png")
    plot_curves(y_test, proba)

    choices = choose_thresholds(metrics)
    shap_top = compute_shap_top20(bundle)
    write_report(bundle, metrics, matrices, reports, choices, shap_top)

    print(f"Report written to: {OUT_DIR / 'report.md'}")
    print(metrics.to_string(index=False))
    print("\nThreshold choices:")
    for name, row in choices.items():
        print(name, row)
    print("\nTop 20 SHAP:")
    print(shap_top.to_string(index=False))


if __name__ == "__main__":
    main()
