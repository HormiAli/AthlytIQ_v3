# Injury V2 Model Comparison

Same Dataset V2, temporal split, features, and Target_Injury_Next_30D.

## Metrics

| model               |   roc_auc |   pr_auc |   brier_score |   precision_at_0_60 |   recall_at_0_60 |   f1_at_0_60 |   balanced_accuracy_at_0_60 |   predicted_positive_rate_at_0_60 |
|:--------------------|----------:|---------:|--------------:|--------------------:|-----------------:|-------------:|----------------------------:|----------------------------------:|
| Gradient Boosting   |    0.7280 |   0.1602 |        0.1211 |              0.2052 |           0.1546 |       0.1764 |                      0.5536 |                            0.0554 |
| CatBoost            |    0.7406 |   0.1585 |        0.2287 |              0.1384 |           0.5891 |       0.2242 |                      0.6491 |                            0.3127 |
| Random Forest       |    0.7244 |   0.1580 |        0.2507 |              0.1296 |           0.6475 |       0.2160 |                      0.6513 |                            0.3671 |
| Logistic Regression |    0.7110 |   0.1299 |        0.2483 |              0.1351 |           0.5383 |       0.2160 |                      0.6325 |                            0.2928 |

## Calibration

| model               |   ece_10_bins |
|:--------------------|--------------:|
| Logistic Regression |        0.3679 |
| Random Forest       |        0.3762 |
| Gradient Boosting   |        0.1890 |
| CatBoost            |        0.3328 |

## CatBoost Gain Versus Gradient Boosting

- Delta ROC-AUC: `0.0126`
- Delta PR-AUC: `-0.0017`
- Delta Brier improvement: `-0.1076`

A gain is treated as significant only if PR-AUC improves by at least 0.01 and Brier Score does not degrade.

Best model by PR-AUC: `Gradient Boosting` (`0.1602`).

## Top 20 SHAP Features

### Logistic Regression

| feature                      |   mean_abs_shap | method   |
|:-----------------------------|----------------:|:---------|
| Injury_History_Available     |        2.388720 | shap     |
| Injury_Count_12M_Before_T    |        0.230784 | shap     |
| Fatigue_Score                |        0.202393 | shap     |
| Days_Since_Last_Injury       |        0.183963 | shap     |
| Injury_Count_Career_Before_T |        0.176578 | shap     |
| Muscle_Injury_Count_12M      |        0.127248 | shap     |
| Age_Risk_Factor              |        0.070988 | shap     |
| ACWR                         |        0.067728 | shap     |
| Recurring_Same_Category_12M  |        0.056208 | shap     |
| Total_Injury_Days_12M        |        0.054717 | shap     |
| Last_Injury_Duration_Days    |        0.041377 | shap     |
| Congestion_Risk              |        0.018474 | shap     |
| Fatigue_Index                |        0.016886 | shap     |
| Days_Since_Last              |        0.013903 | shap     |
| Days_Rest                    |        0.013903 | shap     |
| Match_Density                |        0.009305 | shap     |
| Ambiguous_Player_Name        |        0.000654 | shap     |
| Form_Score                   |        0.000000 | shap     |
| Trauma_Index                 |        0.000000 | shap     |

### Random Forest

| feature                      |   mean_abs_shap | method   |
|:-----------------------------|----------------:|:---------|
| Injury_History_Available     |        0.069987 | shap     |
| Days_Since_Last_Injury       |        0.052154 | shap     |
| Match_Density                |        0.041742 | shap     |
| Injury_Count_Career_Before_T |        0.038368 | shap     |
| Total_Injury_Days_12M        |        0.028709 | shap     |
| Last_Injury_Duration_Days    |        0.025008 | shap     |
| Injury_Count_12M_Before_T    |        0.017353 | shap     |
| Muscle_Injury_Count_12M      |        0.014501 | shap     |
| Fatigue_Score                |        0.010566 | shap     |
| Days_Rest                    |        0.010065 | shap     |
| Days_Since_Last              |        0.008317 | shap     |
| ACWR                         |        0.006635 | shap     |
| Age_Risk_Factor              |        0.004913 | shap     |
| Recurring_Same_Category_12M  |        0.004418 | shap     |
| Congestion_Risk              |        0.002103 | shap     |
| Fatigue_Index                |        0.000174 | shap     |
| Ambiguous_Player_Name        |        0.000037 | shap     |
| Form_Score                   |        0.000000 | shap     |
| Trauma_Index                 |        0.000000 | shap     |

### Gradient Boosting

| feature                      |   mean_abs_shap | method   |
|:-----------------------------|----------------:|:---------|
| Injury_History_Available     |        0.950801 | shap     |
| Days_Since_Last_Injury       |        0.357008 | shap     |
| Match_Density                |        0.308284 | shap     |
| Injury_Count_Career_Before_T |        0.231086 | shap     |
| Last_Injury_Duration_Days    |        0.139417 | shap     |
| ACWR                         |        0.111844 | shap     |
| Total_Injury_Days_12M        |        0.110393 | shap     |
| Fatigue_Score                |        0.085451 | shap     |
| Muscle_Injury_Count_12M      |        0.063222 | shap     |
| Injury_Count_12M_Before_T    |        0.044041 | shap     |
| Age_Risk_Factor              |        0.031006 | shap     |
| Days_Since_Last              |        0.029853 | shap     |
| Days_Rest                    |        0.022894 | shap     |
| Recurring_Same_Category_12M  |        0.003618 | shap     |
| Ambiguous_Player_Name        |        0.001206 | shap     |
| Fatigue_Index                |        0.000037 | shap     |
| Congestion_Risk              |        0.000017 | shap     |
| Form_Score                   |        0.000000 | shap     |
| Trauma_Index                 |        0.000000 | shap     |

### CatBoost

| feature                      |   mean_abs_shap | method   |
|:-----------------------------|----------------:|:---------|
| Injury_History_Available     |        0.803032 | shap     |
| Injury_Count_Career_Before_T |        0.430791 | shap     |
| Days_Since_Last_Injury       |        0.407691 | shap     |
| Match_Density                |        0.314865 | shap     |
| Last_Injury_Duration_Days    |        0.220323 | shap     |
| Total_Injury_Days_12M        |        0.166632 | shap     |
| Injury_Count_12M_Before_T    |        0.135869 | shap     |
| ACWR                         |        0.118731 | shap     |
| Fatigue_Score                |        0.113596 | shap     |
| Muscle_Injury_Count_12M      |        0.111218 | shap     |
| Age_Risk_Factor              |        0.070308 | shap     |
| Days_Rest                    |        0.049371 | shap     |
| Days_Since_Last              |        0.047625 | shap     |
| Recurring_Same_Category_12M  |        0.021897 | shap     |
| Fatigue_Index                |        0.003399 | shap     |
| Ambiguous_Player_Name        |        0.003100 | shap     |
| Congestion_Risk              |        0.001623 | shap     |
| Form_Score                   |        0.000000 | shap     |
| Trauma_Index                 |        0.000000 | shap     |

## Generated Figures

- `roc_comparison.png`
- `precision_recall_comparison.png`
- `calibration_comparison.png`
- `shap_top20_<model>.png`