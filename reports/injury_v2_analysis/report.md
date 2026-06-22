# Injury V2 Evaluation Report

## Global Test Metrics

- `roc_auc`: 0.7321
- `pr_auc`: 0.1654
- `brier_score`: 0.2507
- `test_rows`: 24901
- `test_positives`: 1830
- `test_positive_rate`: 0.0735

## Metrics By Threshold

|   threshold |         tn |         fp |        fn |        tp |   precision |   recall |     f1 |   balanced_accuracy |   predicted_positive_rate |
|------------:|-----------:|-----------:|----------:|----------:|------------:|---------:|-------:|--------------------:|--------------------------:|
|      0.1000 |  5742.0000 | 17329.0000 |    0.0000 | 1830.0000 |      0.0955 |   1.0000 | 0.1744 |              0.6244 |                    0.7694 |
|      0.2000 |  5921.0000 | 17150.0000 |    3.0000 | 1827.0000 |      0.0963 |   0.9984 | 0.1756 |              0.6275 |                    0.7621 |
|      0.3000 |  6554.0000 | 16517.0000 |   22.0000 | 1808.0000 |      0.0987 |   0.9880 | 0.1794 |              0.6360 |                    0.7359 |
|      0.4000 |  8423.0000 | 14648.0000 |  123.0000 | 1707.0000 |      0.1044 |   0.9328 | 0.1877 |              0.6489 |                    0.6568 |
|      0.5000 | 11725.0000 | 11346.0000 |  314.0000 | 1516.0000 |      0.1179 |   0.8284 | 0.2064 |              0.6683 |                    0.5165 |
|      0.6000 | 15224.0000 |  7847.0000 |  641.0000 | 1189.0000 |      0.1316 |   0.6497 | 0.2188 |              0.6548 |                    0.3629 |
|      0.7000 | 19188.0000 |  3883.0000 | 1070.0000 |  760.0000 |      0.1637 |   0.4153 | 0.2348 |              0.6235 |                    0.1865 |
|      0.8000 | 22288.0000 |   783.0000 | 1608.0000 |  222.0000 |      0.2209 |   0.1213 | 0.1566 |              0.5437 |                    0.0404 |

## Confusion Matrix At 0.50

Rows: true class `[0, 1]`; columns: predicted class `[0, 1]`.

```text
[[11725 11346]
 [  314  1516]]
```

## Classification Report At 0.50

```text
              precision    recall  f1-score   support

           0       0.97      0.51      0.67     23071
           1       0.12      0.83      0.21      1830

    accuracy                           0.53     24901
   macro avg       0.55      0.67      0.44     24901
weighted avg       0.91      0.53      0.63     24901

```

## Threshold Selection

- `best_f1`: threshold=0.70, precision=0.1637, recall=0.4153, f1=0.2348, balanced_accuracy=0.6235, predicted_positive_rate=0.1865
- `best_recall`: threshold=0.10, precision=0.0955, recall=1.0000, f1=0.1744, balanced_accuracy=0.6244, predicted_positive_rate=0.7694
- `best_precision`: threshold=0.80, precision=0.2209, recall=0.1213, f1=0.1566, balanced_accuracy=0.5437, predicted_positive_rate=0.0404
- `business_risk`: threshold=0.60, precision=0.1316, recall=0.6497, f1=0.2188, balanced_accuracy=0.6548, predicted_positive_rate=0.3629

## Top 20 SHAP Features

| feature                      |   mean_abs_shap |
|:-----------------------------|----------------:|
| Injury_History_Available     |        0.068301 |
| Days_Since_Last_Injury       |        0.054117 |
| Match_Density                |        0.042676 |
| Injury_Count_Career_Before_T |        0.037988 |
| Total_Injury_Days_12M        |        0.029235 |
| Last_Injury_Duration_Days    |        0.027642 |
| Injury_Count_12M_Before_T    |        0.016346 |
| Muscle_Injury_Count_12M      |        0.014897 |
| Fatigue_Score                |        0.009876 |
| Days_Since_Last              |        0.008907 |
| Days_Rest                    |        0.008833 |
| ACWR                         |        0.007298 |
| Age_Risk_Factor              |        0.006058 |
| Recurring_Same_Category_12M  |        0.004930 |
| Congestion_Risk              |        0.001931 |
| Fatigue_Index                |        0.000233 |
| Ambiguous_Player_Name        |        0.000065 |
| Form_Score                   |        0.000000 |
| Trauma_Index                 |        0.000000 |

## Generated Figures

- `roc_curve.png`
- `precision_recall_curve.png`
- `calibration_curve.png`
- `confusion_matrix_threshold_0.50.png`
- `shap_top20.png`