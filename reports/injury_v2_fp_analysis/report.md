# Injury V2 False Positive Analysis

Scope: temporal test set. False positives are the 5,000 highest-probability rows with `Target_Injury_Next_30D = 0`.

## Population

- Test rows: `24,901`
- True positives compared: `1,830`
- Top false positives compared: `5,000`
- FP probability range: `0.6717` to `0.8998`
- TP probability range: `0.1835` to `0.9081`

## Numeric Differences

| feature                      |   false_positive_mean |   true_positive_mean |   delta_fp_minus_tp |   false_positive_median |   true_positive_median |
|:-----------------------------|----------------------:|---------------------:|--------------------:|------------------------:|-----------------------:|
| Days_Since_Last_Injury       |               136.509 |              589.004 |            -452.495 |                  76.000 |                 99.000 |
| Total_Injury_Days_12M        |                40.663 |               36.303 |               4.361 |                  32.000 |                 22.000 |
| Last_Injury_Duration_Days    |                23.584 |               27.095 |              -3.511 |                  15.000 |                 14.000 |
| Fatigue_Score                |                42.071 |               40.119 |               1.952 |                  38.500 |                 38.500 |
| Match_Density                |                 6.423 |                7.472 |              -1.049 |                   5.333 |                  6.667 |
| Days_Rest                    |                 6.407 |                7.380 |              -0.973 |                   5.000 |                  6.000 |
| Days_Since_Last              |                 6.407 |                7.380 |              -0.973 |                   5.000 |                  6.000 |
| Injury_Count_Career_Before_T |                 8.487 |                7.913 |               0.575 |                   9.000 |                  8.000 |
| Injury_Count_12M_Before_T    |                 1.983 |                1.652 |               0.330 |                   2.000 |                  1.000 |
| Age                          |                26.287 |               26.472 |              -0.185 |                  26.000 |                 26.000 |
| Muscle_Injury_Count_12M      |                 0.968 |                0.792 |               0.176 |                   1.000 |                  0.000 |
| injury_probability           |                 0.745 |                0.643 |               0.102 |                   0.737 |                  0.665 |
| Recurring_Same_Category_12M  |                 0.408 |                0.334 |               0.074 |                   0.000 |                  0.000 |
| Congestion_Risk              |                 1.091 |                1.048 |               0.043 |                   1.000 |                  1.000 |
| ACWR                         |                 0.981 |                0.976 |               0.005 |                   1.012 |                  1.005 |
| Fatigue_Index                |                 1.000 |                0.998 |               0.002 |                   1.000 |                  1.000 |
| Injury_History_Available     |                 1.000 |                1.000 |               0.000 |                   1.000 |                  1.000 |

## League Distribution - Top False Positives

| group              | League         |   count |   share |
|:-------------------|:---------------|--------:|--------:|
| top_false_positive | Premier        |    1242 |   0.248 |
| top_false_positive | Bundesliga     |     800 |   0.160 |
| top_false_positive | SerieA         |     777 |   0.155 |
| top_false_positive | LaLiga         |     674 |   0.135 |
| top_false_positive | Ligue 1        |     576 |   0.115 |
| top_false_positive | ProLeague      |     304 |   0.061 |
| top_false_positive | Championship   |     260 |   0.052 |
| top_false_positive | Eredivisie     |     218 |   0.044 |
| top_false_positive | SaudiProLeague |     149 |   0.030 |

## League Distribution - True Positives

| group         | League         |   count |   share |
|:--------------|:---------------|--------:|--------:|
| true_positive | SerieA         |     419 |   0.229 |
| true_positive | Premier        |     353 |   0.193 |
| true_positive | Bundesliga     |     321 |   0.175 |
| true_positive | Ligue 1        |     234 |   0.128 |
| true_positive | Eredivisie     |     152 |   0.083 |
| true_positive | ProLeague      |     133 |   0.073 |
| true_positive | LaLiga         |     118 |   0.064 |
| true_positive | Championship   |      67 |   0.037 |
| true_positive | SaudiProLeague |      33 |   0.018 |

## Position Distribution - Top False Positives

| group              | Position_TM   |   count |   share |
|:-------------------|:--------------|--------:|--------:|
| top_false_positive | CB            |    1006 |   0.201 |
| top_false_positive | CF            |     751 |   0.150 |
| top_false_positive | CM            |     710 |   0.142 |
| top_false_positive | RW            |     438 |   0.088 |
| top_false_positive | LB            |     431 |   0.086 |
| top_false_positive | AM            |     401 |   0.080 |
| top_false_positive | RB            |     384 |   0.077 |
| top_false_positive | LW            |     380 |   0.076 |
| top_false_positive | DM            |     365 |   0.073 |
| top_false_positive | RM            |      57 |   0.011 |
| top_false_positive | LM            |      36 |   0.007 |
| top_false_positive | SS            |      33 |   0.007 |
| top_false_positive | GK            |       8 |   0.002 |

## Position Distribution - True Positives

| group         | Position_TM   |   count |   share |
|:--------------|:--------------|--------:|--------:|
| true_positive | CB            |     353 |   0.193 |
| true_positive | CF            |     254 |   0.139 |
| true_positive | CM            |     242 |   0.132 |
| true_positive | DM            |     174 |   0.095 |
| true_positive | RW            |     164 |   0.090 |
| true_positive | RB            |     163 |   0.089 |
| true_positive | LW            |     159 |   0.087 |
| true_positive | AM            |     140 |   0.077 |
| true_positive | LB            |     131 |   0.072 |
| true_positive | SS            |      24 |   0.013 |
| true_positive | LM            |      14 |   0.008 |
| true_positive | RM            |      12 |   0.007 |

## Main Findings

- `Days_Since_Last_Injury` is lower in top false positives (136.509) than true positives (589.004).
- `Total_Injury_Days_12M` is higher in top false positives (40.663) than true positives (36.303).
- `Last_Injury_Duration_Days` is lower in top false positives (23.584) than true positives (27.095).
- `Fatigue_Score` is higher in top false positives (42.071) than true positives (40.119).
- `Match_Density` is lower in top false positives (6.423) than true positives (7.472).
- `Days_Rest` is lower in top false positives (6.407) than true positives (7.380).
- `Days_Since_Last` is lower in top false positives (6.407) than true positives (7.380).
- `Injury_Count_Career_Before_T` is higher in top false positives (8.487) than true positives (7.913).
- `Injury_Count_12M_Before_T` is higher in top false positives (1.983) than true positives (1.652).
- `Age` is lower in top false positives (26.287) than true positives (26.472).