# Audit Dataset Fatigue V3

Source auditée: `artifacts/datasets/dataset_fatigue_v3.csv`

Rapport généré automatiquement sans modification du dataset ni du code.

## Résumé Exécutif

- Lignes: `34,230`
- Colonnes: `94`
- Doublons exacts: `0`
- Doublons clé `['Nom', 'Match_Date', 'Team', 'League']`: `0`
- Score final manquant: `4,750` lignes (`13.88%`)
- Colonnes interdites présentes: `aucune`
- Score final moyen: `46.63`
- Score final min/max: `21.69` / `62.08`

## Contrôle Des Colonnes Interdites

- `Medical_Risk_Score`: absente
- `Target_Fatigue`: absente
- `Target_Injury_Next_30D`: absente
- `Next_Injury_Date`: absente
- `Days_To_Next_Injury`: absente

## Valeurs Manquantes

### Colonnes Clés

| column                  |   missing |   missing_rate_% |
|:------------------------|----------:|-----------------:|
| AthltyQ_Fatigue_Index   |      4750 |            13.88 |
| Charge_Score            |      2282 |             6.67 |
| Recovery_Score          |      4564 |            13.33 |
| Intensity_Score         |      2468 |             7.21 |
| Medical_Fragility_Score |         0 |             0    |
| Days_Rest_Before_T1     |      2282 |             6.67 |
| Minutes_Rolling_5       |      2282 |             6.67 |
| High_Intensity_Load_5   |      2282 |             6.67 |

### Top 30 Colonnes Les Plus Manquantes

| column                        |   missing |   missing_rate |
|:------------------------------|----------:|---------------:|
| AthltyQ_Fatigue_Index         |      4750 |          13.88 |
| Recovery_Score                |      4564 |          13.33 |
| Distance_Per_Min_Rolling_5    |      2468 |           7.21 |
| Sprints_Per_90_Rolling_5      |      2468 |           7.21 |
| N_Sprints_Per_90_Rolling_5    |      2468 |           7.21 |
| N_Distance_Per_Min_Rolling_5  |      2468 |           7.21 |
| Intensity_Score               |      2468 |           7.21 |
| N_Minutes_Rolling_5           |      2282 |           6.67 |
| Days_Rest_Before_T1           |      2282 |           6.67 |
| N_Work_Rate_Rolling_5         |      2282 |           6.67 |
| Sprints_Rolling_5             |      2282 |           6.67 |
| High_Intensity_Load_5         |      2282 |           6.67 |
| N_Defensive_Actions_Rolling_5 |      2282 |           6.67 |
| Defensive_Actions_Rolling_5   |      2282 |           6.67 |
| Prev_Match_Date               |      2282 |           6.67 |
| Next_Match_Date               |      2282 |           6.67 |
| N_INV_Days_Rest_Before_T1     |      2282 |           6.67 |
| Minutes_Rolling_5             |      2282 |           6.67 |
| Distance_Rolling_5            |      2282 |           6.67 |
| Minutes_Rolling_10            |      2282 |           6.67 |
| Explosivity_Rolling_5         |      2282 |           6.67 |
| Days_Rest_Before_T            |      2282 |           6.67 |
| Work_Rate_Rolling_5           |      2282 |           6.67 |
| N_INV_Days_Rest_Before_T      |      2282 |           6.67 |
| N_Minutes_Rolling_10          |      2282 |           6.67 |
| Charge_Score                  |      2282 |           6.67 |
| N_Explosivity_Rolling_5       |      2282 |           6.67 |
| N_Distance_Rolling_5          |      2282 |           6.67 |
| N_High_Intensity_Load_5       |      2282 |           6.67 |
| Distance_Per_Min_Raw          |      1920 |           5.61 |

## Doublons

- Doublons exacts toutes colonnes: `0`
- Doublons sur clé disponible `['Nom', 'Match_Date', 'Team', 'League']`: `0`

## Scores Hors Intervalle [0,100]

| score                   |   missing |   below_0 |   above_100 |   outside_0_100 |
|:------------------------|----------:|----------:|------------:|----------------:|
| Charge_Score            |      2282 |         0 |           0 |               0 |
| Recovery_Score          |      4564 |         0 |           0 |               0 |
| Intensity_Score         |      2468 |         0 |           0 |               0 |
| Medical_Fragility_Score |         0 |         0 |           0 |               0 |
| AthltyQ_Fatigue_Index   |      4750 |         0 |           0 |               0 |

## Distribution Des Scores

| score                   |   count |   mean |    std |    min |     1% |     5% |    10% |    25% |    50% |    75% |    90% |    95% |    99% |    max |
|:------------------------|--------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| Charge_Score            |   31948 | 48.244 |  8.651 | 25.666 | 28.124 | 32.038 | 36.222 | 41.923 | 49.046 | 55.434 | 58.891 | 60.528 | 62.047 | 63.937 |
| Recovery_Score          |   29666 | 44.147 | 10.354 |  9.25  | 18.831 | 27     | 30.25  | 38.438 | 44.25  | 49.75  | 58.375 | 62     | 68.5   | 78.5   |
| Intensity_Score         |   31762 | 47.728 |  9.755 | 15.048 | 18.924 | 25.871 | 33.562 | 43.115 | 50.88  | 53.869 | 56.383 | 59.347 | 65.376 | 72.491 |
| Medical_Fragility_Score |   34230 | 46.642 |  9.671 | 31.09  | 31.914 | 35     | 35     | 36.393 | 45.805 | 52.942 | 60.237 | 64.629 | 71.554 | 82.097 |
| AthltyQ_Fatigue_Index   |   29480 | 46.634 |  5.378 | 21.688 | 32.298 | 36.642 | 39.191 | 43.398 | 47.252 | 50.4   | 52.935 | 54.488 | 57.227 | 62.078 |

## Alertes Dashboard

Seuils calculés par percentiles sur `AthltyQ_Fatigue_Index`:
- Yellow P75: `50.3996`
- Orange P90: `52.9348`
- Red P95: `54.4882`

| Fatigue_Level   |   count |   rate_% |
|:----------------|--------:|---------:|
| normal          |   26860 |    78.47 |
| orange          |    1474 |     4.31 |
| red             |    1474 |     4.31 |
| yellow          |    4422 |    12.92 |

## Biais Par Ligue

| League         |    n |   score_mean |   score_median |   score_p90 |   red_rate |   yellow_plus_rate |   charge_mean |   recovery_mean |   intensity_mean |   medical_mean |
|:---------------|-----:|-------------:|---------------:|------------:|-----------:|-------------------:|--------------:|----------------:|-----------------:|---------------:|
| Championship   | 3683 |        47.55 |          48.41 |       53.5  |       5.1  |              28.62 |         48.78 |           46.95 |            47.4  |          46.67 |
| LaLiga         | 4239 |        47.49 |          47.61 |       53.4  |       5.94 |              22.84 |         49.45 |           43.71 |            48.7  |          49.1  |
| Bundesliga     | 3810 |        47.27 |          47.86 |       53.58 |       5.93 |              26.54 |         48.64 |           45.75 |            47.71 |          46.99 |
| Eredivisie     | 3675 |        46.93 |          47.74 |       53.31 |       5.09 |              23.65 |         47.53 |           45.52 |            47.35 |          48.07 |
| Premier        | 4469 |        46.61 |          47.15 |       52.73 |       3.47 |              21.03 |         47.36 |           44.88 |            47.62 |          46.89 |
| ProLeague      | 2325 |        46.5  |          47.3  |       53.37 |       5.08 |              21.42 |         47.69 |           44.74 |            47.41 |          46.53 |
| Ligue 1        | 3962 |        46.28 |          47.07 |       52.63 |       3.86 |              19.71 |         48.49 |           42.91 |            47.44 |          46.58 |
| SerieA         | 4213 |        46.23 |          46.76 |       52.38 |       2.73 |              17.8  |         48.18 |           42.63 |            47.77 |          47.11 |
| SaudiProLeague | 3854 |        44.8  |          45.51 |       51.61 |       2.08 |              12.95 |         47.88 |           40.77 |            47.92 |          41.54 |

## Biais Par Équipe

Équipes avec au moins 100 lignes, triées par score moyen décroissant.

| Team                |   n |   score_mean |   score_median |   score_p90 |   red_rate |   yellow_plus_rate |   charge_mean |   recovery_mean |   intensity_mean |   medical_mean |
|:--------------------|----:|-------------:|---------------:|------------:|-----------:|-------------------:|--------------:|----------------:|-----------------:|---------------:|
| Real Madrid         | 195 |        51.85 |          52.06 |       56.55 |      25.13 |              55.38 |         50.48 |           52    |            48.37 |          60.77 |
| Barcelona           | 270 |        51.61 |          51.82 |       57.33 |      26.3  |              54.44 |         48.62 |           51.96 |            47.94 |          63.11 |
| Sc Freiburg         | 210 |        50.84 |          51.54 |       56.86 |      22.38 |              49.05 |         48.77 |           57.79 |            49.06 |          43.59 |
| Bayer 04 Leverkusen | 210 |        50.64 |          51.21 |       56.6  |      18.1  |              46.19 |         48.39 |           53.63 |            50.36 |          49    |
| Real Betis          | 135 |        50.47 |          50.64 |       55.89 |      14.07 |              45.93 |         50.65 |           47.66 |            50.14 |          56.4  |
| Az Alkmaar          | 195 |        50.42 |          50.44 |       57.32 |      22.05 |              44.1  |         47.11 |           57.03 |            46.04 |          50.41 |
| Fc Bayern Munchen   | 180 |        50.28 |          50.82 |       55.95 |      18.33 |              45.56 |         47.57 |           57.8  |            46.79 |          46.91 |
| 1 Fsv Mainz 05      | 225 |        49.61 |          50.38 |       55.7  |      14.22 |              43.11 |         49.36 |           50.55 |            50.36 |          47.5  |
| KRC Genk            | 165 |        49.42 |          49.75 |       54.96 |      11.52 |              38.79 |         47.88 |           53.28 |            47.8  |          48.18 |
| Rc Strasbourg       | 195 |        49.29 |          50.09 |       54.88 |      10.77 |              41.54 |         50.82 |           48.74 |            49.29 |          47.64 |
| Paris Saint Germain | 204 |        49.2  |          49.45 |       55.07 |      12.25 |              35.78 |         47.54 |           51.27 |            46.41 |          52.05 |
| Middlesbrough       | 240 |        49.04 |          50.58 |       54.78 |      10.83 |              44.58 |         50.52 |           48.22 |            49.1  |          47.74 |
| Vfb Stuttgart       | 180 |        49.01 |          49.49 |       54.68 |      11.11 |              39.44 |         48.09 |           52.75 |            48.47 |          44.66 |
| Feyenoord           | 255 |        49    |          49.7  |       55.46 |      12.55 |              34.9  |         47.84 |           48.21 |            46.93 |          56.66 |
| Leicester City      | 210 |        48.95 |          49.54 |       54.06 |       6.19 |              35.24 |         50.45 |           48.35 |            48.11 |          48.1  |
| Arsenal             | 225 |        48.95 |          49.18 |       54.16 |       6.22 |              35.11 |         47.53 |           50.01 |            49.5  |          48.41 |
| Atletico Madrid     | 300 |        48.95 |          48.84 |       54.46 |       8.33 |              32    |         47.99 |           51.22 |            47.74 |          47.98 |
| Olympique Lyonnais  | 240 |        48.95 |          49.35 |       55.53 |      11.67 |              35.42 |         50    |           47.3  |            49.52 |          49.14 |
| Club Brugge KV      | 195 |        48.86 |          49.58 |       54.2  |       7.18 |              36.92 |         47.84 |           50.51 |            49.25 |          48.09 |
| Blackburn Rovers    | 240 |        48.82 |          48.94 |       55.07 |      10.42 |              32.5  |         50.3  |           46.59 |            49.95 |          48.56 |
| Derby County        | 270 |        48.52 |          49.28 |       54.45 |       8.52 |              35.93 |         48.87 |           46.76 |            47.2  |          54.5  |
| Celta Vigo          | 210 |        48.4  |          48.53 |       53.96 |       7.62 |              29.52 |         48.86 |           49.87 |            48.7  |          44.43 |
| Crystal Palace      | 225 |        48.32 |          48.93 |       52.77 |       1.78 |              32.44 |         49.28 |           48.47 |            49.48 |          44.54 |
| Fiorentina          | 240 |        48.28 |          48.71 |       54.19 |       6.25 |              30    |         49.35 |           48.54 |            47.66 |          46.48 |
| Atalanta            | 195 |        48.27 |          49.48 |       54.03 |       5.13 |              33.85 |         47.31 |           49.99 |            48.47 |          47.01 |
| Bologna             | 180 |        48.27 |          47.93 |       54.61 |       9.44 |              27.22 |         47.29 |           52.37 |            46.92 |          44.31 |
| Liverpool           | 225 |        48.14 |          48.31 |       54.18 |       7.56 |              28.89 |         45.84 |           51.18 |            46.56 |          49.37 |
| Juventus            | 210 |        48.07 |          49.04 |       53.03 |       4.29 |              34.29 |         49.18 |           44.25 |            48.84 |          52.04 |
| Roma                | 232 |        48.04 |          48.14 |       54.73 |       9.48 |              31.03 |         48.59 |           47.24 |            48.49 |          48.01 |
| Ajax                | 165 |        48.01 |          48.97 |       54.63 |       9.7  |              30.91 |         45.37 |           47.1  |            46.82 |          57.45 |

## Biais Par Âge

| Age_Band_Audit   |     n |   score_mean |   score_median |   score_p90 |   red_rate |   yellow_plus_rate |   charge_mean |   recovery_mean |   intensity_mean |   medical_mean |
|:-----------------|------:|-------------:|---------------:|------------:|-----------:|-------------------:|--------------:|----------------:|-----------------:|---------------:|
| 27-30            | 10043 |        46.98 |          47.52 |       53.2  |       4.94 |              23.37 |         48.87 |           43.95 |            48.05 |          47.47 |
| 24-26            |  9113 |        46.91 |          47.63 |       52.97 |       4.2  |              22.75 |         48.54 |           44.47 |            48.11 |          46.55 |
| 31-34            |  4641 |        46.72 |          47.28 |       53.03 |       4.72 |              21.48 |         48.64 |           43.42 |            47.77 |          48.03 |
| nan              |   141 |        46.57 |          46.68 |       52.4  |       4.26 |              16.31 |         47.92 |           46.66 |            45.31 |          45.41 |
| 21-23            |  7419 |        46.2  |          46.91 |       52.57 |       3.61 |              19.38 |         47.51 |           44.59 |            47.28 |          45.31 |
| 35+              |   930 |        46.14 |          46.53 |       52.63 |       4.09 |              18.06 |         47.94 |           42.42 |            47.05 |          48.24 |
| <=20             |  1943 |        45.23 |          45.75 |       52.2  |       3.29 |              16.68 |         45.65 |           44.37 |            46.41 |          43.83 |

## Biais Par Poste

| Position   |     n |   score_mean |   score_median |   score_p90 |   red_rate |   yellow_plus_rate |   charge_mean |   recovery_mean |   intensity_mean |   medical_mean |
|:-----------|------:|-------------:|---------------:|------------:|-----------:|-------------------:|--------------:|----------------:|-----------------:|---------------:|
| Unknown    | 34230 |        46.63 |          47.25 |       52.93 |       4.31 |              21.53 |         48.24 |           44.15 |            47.73 |          46.64 |

## Top 20 Joueurs - AthltyQ_Fatigue_Index

Une seule ligne conservée par joueur: observation avec le score maximal.

| Nom                    | Player_Name            | Team                   | League     | Position   |   Age | Match_Date   | Fatigue_Level   | Primary_Fatigue_Driver   |   Charge_Score |   Recovery_Score |   Intensity_Score |   Medical_Fragility_Score |   AthltyQ_Fatigue_Index |
|:-----------------------|:-----------------------|:-----------------------|:-----------|:-----------|------:|:-------------|:----------------|:-------------------------|---------------:|-----------------:|------------------:|--------------------------:|------------------------:|
| Exequiel Palacios      | Exequiel Palacios      | Bayer 04 Leverkusen    | Bundesliga | Unknown    |    27 | 2026-03-14   | red             | Medical                  |          45.39 |            68.5  |             69.34 |                     70.52 |                   62.08 |
| Edmond Tapsoba         | Edmond Tapsoba         | Bayer 04 Leverkusen    | Bundesliga | Unknown    |    27 | 2026-03-11   | red             | Recovery                 |          59.61 |            73.75 |             54.32 |                     55.61 |                   61.93 |
| Jules Koundé           | Jules Koundé           | Barcelona              | LaLiga     | Unknown    |    27 | 2026-04-11   | red             | Medical                  |          53.19 |            63.44 |             63.05 |                     73.9  |                   61.84 |
| João Cancelo           | João Cancelo           | Barcelona              | LaLiga     | Unknown    |    31 | 2026-04-11   | red             | Recovery                 |          56.42 |            69.44 |             51.95 |                     69.28 |                   61.14 |
| Miguel Rodríguez       | Miguel Rodríguez       | Fc Utrecht             | Eredivisie | Unknown    |    23 | 2026-01-29   | red             | Recovery                 |          54.19 |            73.25 |             63.19 |                     46.43 |                   60.99 |
| Aleix García           | Aleix García           | Bayer 04 Leverkusen    | Bundesliga | Unknown    |    28 | 2026-03-14   | red             | Recovery                 |          55.99 |            71.5  |             68.17 |                     37.78 |                   60.96 |
| Troy Parrott           | Troy Parrott           | Az Alkmaar             | Eredivisie | Unknown    |    24 | 2026-04-16   | red             | Recovery                 |          52.07 |            73.25 |             56.04 |                     61.78 |                   60.87 |
| Sem Steijn             | Sem Steijn             | Feyenoord              | Eredivisie | Unknown    |    24 | 2026-01-22   | red             | Recovery                 |          48.24 |            68    |             63.91 |                     66.69 |                   60.85 |
| Sven Mijnans           | Sven Mijnans           | Az Alkmaar             | Eredivisie | Unknown    |    26 | 2026-04-16   | red             | Recovery                 |          58.68 |            73.25 |             51.77 |                     55.43 |                   60.84 |
| Leo Sauer              | Leo Sauer              | Feyenoord              | Eredivisie | Unknown    |    20 | 2026-01-29   | red             | Recovery                 |          53.29 |            73.25 |             55.39 |                     59.4  |                   60.72 |
| Chukwubuikem Ikwuemesi | Chukwubuikem Ikwuemesi | Oud-Heverlee Leuven    | ProLeague  | Unknown    |    24 | 2026-04-18   | red             | Intensity                |          50.85 |            63    |             69.71 |                     60.59 |                   60.67 |
| Raphinha               | Raphinha               | Barcelona              | LaLiga     | Unknown    |    29 | 2026-03-15   | red             | Medical                  |          56.78 |            62.69 |             57.39 |                     69.87 |                   60.67 |
| Lamine Yamal           | Lamine Yamal           | Barcelona              | LaLiga     | Unknown    |    18 | 2026-03-15   | red             | Medical                  |          58.8  |            62.69 |             56.95 |                     66.1  |                   60.6  |
| Daan Heymans           | Daan Heymans           | KRC Genk               | ProLeague  | Unknown    |    26 | 2026-03-19   | red             | Recovery                 |          57.24 |            70.25 |             54.22 |                     58.55 |                   60.58 |
| Niklas Vesterlund      | Niklas Vesterlund      | Fc Utrecht             | Eredivisie | Unknown    |    26 | 2026-02-11   | red             | Recovery                 |          51.88 |            72    |             58.41 |                     57.37 |                   60.37 |
| Iker Muñoz             | Iker Muñoz             | Sevilla                | LaLiga     | Unknown    |   nan | 2026-04-11   | red             | Recovery                 |          55.87 |            66.81 |             65.7  |                     47.43 |                   60.34 |
| Emre Can               | Emre Can               | Borussia Dortmund      | Bundesliga | Unknown    |    32 | 2026-01-17   | red             | Medical                  |          49.63 |            62.5  |             64.22 |                     70.99 |                   60.34 |
| Abdessamad Ezzalzouli  | Abdessamad Ezzalzouli  | Real Betis             | LaLiga     | Unknown    |    24 | 2026-04-21   | red             | Medical                  |          53.19 |            62.69 |             63.24 |                     64.03 |                   60.18 |
| Alex Baena             | Alex Baena             | Atletico Madrid        | LaLiga     | Unknown    |    24 | 2026-05-02   | red             | Recovery                 |          49.29 |            69.44 |             57.78 |                     67.37 |                   60.17 |
| Nayef Aguerd           | Nayef Aguerd           | Olympique De Marseille | Ligue 1    | Unknown    |    30 | 2026-01-31   | red             | Recovery                 |          61.09 |            63.44 |             54.64 |                     60.57 |                   60.11 |

## Top 20 Joueurs - Recovery_Score

Une seule ligne conservée par joueur: observation avec le score maximal.

| Nom              | Player_Name      | Team                      | League     | Position   |   Age | Match_Date   | Fatigue_Level   | Primary_Fatigue_Driver   |   Charge_Score |   Recovery_Score |   Intensity_Score |   Medical_Fragility_Score |   AthltyQ_Fatigue_Index |
|:-----------------|:-----------------|:--------------------------|:-----------|:-----------|------:|:-------------|:----------------|:-------------------------|---------------:|-----------------:|------------------:|--------------------------:|------------------------:|
| Sven Simons      | Sven Simons      | Fortuna Sittard           | Eredivisie | Unknown    |    22 | 2026-01-30   | red             | Recovery                 |          44.77 |            78.5  |             53.3  |                     35    |                   55.55 |
| Peer Koopmeiners | Peer Koopmeiners | Az Alkmaar                | Eredivisie | Unknown    |    26 | 2026-03-04   | red             | Recovery                 |          57.35 |            77.25 |             53.01 |                     42.97 |                   60.08 |
| Ruud Nijstad     | Ruud Nijstad     | Fc Twente                 | Eredivisie | Unknown    |    18 | 2026-02-06   | yellow          | Recovery                 |          42.06 |            76.75 |             47.13 |                     35    |                   52.68 |
| Gjivai Zechiël   | Gjivai Zechiël   | Fc Utrecht                | Eredivisie | Unknown    |    21 | 2026-02-11   | red             | Recovery                 |          48.77 |            76.5  |             52.73 |                     55.5  |                   59.09 |
| Givairo Read     | Givairo Read     | Feyenoord                 | Eredivisie | Unknown    |    19 | 2025-10-02   | red             | Recovery                 |          43.52 |            75.5  |             44.18 |                     52.18 |                   54.58 |
| Jason van Duiven | Jason van Duiven | Lommel SK                 | ProLeague  | Unknown    |    21 | 2026-01-24   | red             | Recovery                 |          44.92 |            75.5  |             51.52 |                     45    |                   55.76 |
| Kéres Masangu    | Kéres Masangu    | Patro Eisden Maasmechelen | ProLeague  | Unknown    |    26 | 2025-12-18   | red             | Recovery                 |          48.18 |            75.5  |             54.31 |                     44.72 |                   57.39 |
| Vitinha          | Vitinha          | Genoa                     | SerieA     | Unknown    |    26 | 2026-04-12   | red             | Recovery                 |          52.18 |            75.25 |             54.4  |                     43.36 |                   58.33 |
| Artem Stepanov   | Artem Stepanov   | Fc Utrecht                | Eredivisie | Unknown    |    18 | 2026-02-11   | normal          | Recovery                 |          43.09 |            75    |             25.55 |                     35    |                   47.06 |
| Cher Ndour       | Cher Ndour       | Fiorentina                | SerieA     | Unknown    |    21 | 2026-03-19   | red             | Recovery                 |          52.91 |            74.5  |             50.12 |                     34.33 |                   55.9  |
| Ro-Zangelo Daal  | Ro-Zangelo Daal  | Az Alkmaar                | Eredivisie | Unknown    |    21 | 2026-03-04   | normal          | Recovery                 |          30.26 |            74.25 |             46.09 |                     35    |                   48.12 |
| Davy Klaassen    | Davy Klaassen    | Ajax                      | Eredivisie | Unknown    |    33 | 2026-01-17   | orange          | Recovery                 |          43.97 |            74.25 |             46.89 |                     42.76 |                   53.6  |
| Mees De Wit      | Mees De Wit      | Az Alkmaar                | Eredivisie | Unknown    |    28 | 2026-03-04   | normal          | Recovery                 |          41.75 |            74.25 |             22.68 |                     47.09 |                   47.53 |
| Youri Regeer     | Youri Regeer     | Ajax                      | Eredivisie | Unknown    |    22 | 2026-01-17   | red             | Recovery                 |          44.62 |            74.25 |             48.67 |                     65.61 |                   57.67 |
| Thomas Beelen    | Thomas Beelen    | Feyenoord                 | Eredivisie | Unknown    |    24 | 2025-02-15   | red             | Recovery                 |          47.42 |            74.25 |             51.21 |                     55.88 |                   57.69 |
| Victor Edvardsen | Victor Edvardsen | Go Ahead Eagles           | Eredivisie | Unknown    |    30 | 2026-02-08   | orange          | Recovery                 |          45.57 |            74.25 |             51.16 |                     35    |                   53.99 |
| Dries Wouters    | Dries Wouters    | Lommel SK                 | ProLeague  | Unknown    |    29 | 2026-01-26   | red             | Recovery                 |          44.92 |            73.75 |             52.16 |                     41.26 |                   54.83 |
| Edmond Tapsoba   | Edmond Tapsoba   | Bayer 04 Leverkusen       | Bundesliga | Unknown    |    27 | 2026-03-11   | red             | Recovery                 |          59.61 |            73.75 |             54.32 |                     55.61 |                   61.93 |
| Lucas Schoofs    | Lucas Schoofs    | Lommel SK                 | ProLeague  | Unknown    |    29 | 2026-01-30   | red             | Recovery                 |          44.81 |            73.75 |             53.09 |                     41.1  |                   55.01 |
| Maksim Paskotsi  | Maksim Paskotsi  | KAA Gent                  | ProLeague  | Unknown    |    23 | 2025-11-08   | red             | Recovery                 |          42.56 |            73.75 |             51.59 |                     50.37 |                   55.35 |

## Top 20 Joueurs - Medical_Fragility_Score

Une seule ligne conservée par joueur: observation avec le score maximal.

| Nom                    | Player_Name            | Team             | League         | Position   |   Age | Match_Date   | Fatigue_Level   | Primary_Fatigue_Driver   |   Charge_Score |   Recovery_Score |   Intensity_Score |   Medical_Fragility_Score |   AthltyQ_Fatigue_Index |
|:-----------------------|:-----------------------|:-----------------|:---------------|:-----------|------:|:-------------|:----------------|:-------------------------|---------------:|-----------------:|------------------:|--------------------------:|------------------------:|
| Cristiano Ronaldo      | Cristiano Ronaldo      | Al-Nassr         | SaudiProLeague | Unknown    |    41 | 2026-04-03   | normal          | Medical                  |          51.89 |            22.81 |             46.43 |                     82.1  |                   46.33 |
| Ruben Vargas           | Ruben Vargas           | Sevilla          | LaLiga         | Unknown    |    27 | 2026-03-15   | yellow          | Medical                  |          52    |            26.75 |             63.06 |                     78.3  |                   51.13 |
| Nico Williams          | Nico Williams          | Athletic Club    | LaLiga         | Unknown    |    23 | 2026-04-05   | normal          | Medical                  |          48.25 |            25.44 |             50.55 |                     78.02 |                   46.45 |
| Trent Alexander-Arnold | Trent Alexander-Arnold | Real Madrid      | LaLiga         | Unknown    |    27 | 2026-02-21   | normal          | Charge                   |         nan    |           nan    |            nan    |                     77.81 |                  nan    |
| Giovani Lo Celso       | Giovani Lo Celso       | Real Betis       | LaLiga         | Unknown    |    30 | 2025-12-06   | normal          | Charge                   |         nan    |           nan    |            nan    |                     77.74 |                  nan    |
| Casper Nielsen         | Casper Nielsen         | Standard Liège   | ProLeague      | Unknown    |    32 | 2026-03-08   | normal          | Medical                  |          53.36 |            26.75 |             51.8  |                     77.2  |                   48.56 |
| César Azpilicueta      | César Azpilicueta      | Sevilla          | LaLiga         | Unknown    |    36 | 2026-02-08   | yellow          | Medical                  |          54.48 |            26.75 |             65.85 |                     76.56 |                   52.31 |
| Jeremie Frimpong       | Jeremie Frimpong       | Liverpool        | Premier        | Unknown    |    25 | 2026-02-28   | normal          | Charge                   |         nan    |           nan    |            nan    |                     76.51 |                  nan    |
| Raphinha               | Raphinha               | Barcelona        | LaLiga         | Unknown    |    29 | 2026-05-02   | normal          | Medical                  |          58.35 |            24.12 |             50.91 |                     76.29 |                   48.91 |
| Jonas Wind             | Jonas Wind             | Vfl Wolfsburg    | Bundesliga     | Unknown    |    27 | 2026-03-14   | normal          | Medical                  |          33.56 |            26.75 |             35.97 |                     75.79 |                   38.46 |
| Adam Forshaw           | Adam Forshaw           | Blackburn Rovers | Championship   | Unknown    |    34 | 2026-02-03   | normal          | Charge                   |         nan    |           nan    |            nan    |                     75.46 |                  nan    |
| Sem Steijn             | Sem Steijn             | Feyenoord        | Eredivisie     | Unknown    |    24 | 2026-05-10   | normal          | Medical                  |          45.65 |           nan    |             57.74 |                     75.13 |                  nan    |
| Ben Davies             | Ben Davies             | Oxford United    | Championship   | Unknown    |    30 | 2026-02-03   | red             | Medical                  |          57.87 |            47.81 |             56.87 |                     74.73 |                   57.13 |
| Yussuf Poulsen         | Yussuf Poulsen         | Hamburger Sv     | Bundesliga     | Unknown    |    31 | 2026-02-14   | normal          | Medical                  |          42.71 |            28.06 |             49.86 |                     74.71 |                   44.9  |
| Charles De Ketelaere   | Charles De Ketelaere   | Atalanta         | SerieA         | Unknown    |    25 | 2026-03-14   | normal          | Medical                  |          44.45 |            30.25 |             57.04 |                     74.61 |                   47.86 |
| Gyrano Kerk            | Gyrano Kerk            | Royal Antwerp FC | ProLeague      | Unknown    |    30 | 2026-02-12   | yellow          | Medical                  |          44.95 |            43.75 |             52.4  |                     74.56 |                   50.89 |
| Ayoze Pérez            | Ayoze Pérez            | Villarreal       | LaLiga         | Unknown    |    32 | 2026-01-10   | normal          | Charge                   |         nan    |           nan    |            nan    |                     74.4  |                  nan    |
| Givairo Read           | Givairo Read           | Feyenoord        | Eredivisie     | Unknown    |    19 | 2026-04-25   | normal          | Medical                  |          56.74 |            28    |             52.83 |                     74.23 |                   49.76 |
| Gerard Moreno          | Gerard Moreno          | Villarreal       | LaLiga         | Unknown    |    34 | 2026-01-17   | normal          | Charge                   |         nan    |           nan    |            nan    |                     74.17 |                  nan    |
| Oihan Sancet           | Oihan Sancet           | Athletic Club    | LaLiga         | Unknown    |    26 | 2026-02-15   | normal          | Medical                  |          42.15 |            29.06 |             47.05 |                     74.09 |                   44.24 |

## Diagnostic Des Biais

- Écart moyen inter-ligues observé: 2.75 points sur les ligues présentes.
- SaudiProLeague sous-score médical probable: Medical_Fragility moyen 41.54 vs global 46.64.
- Couverture poste exploitable faible: 100.00% des lignes ont Position=Unknown.
- Taux de score final manquant élevé: 13.88%, surtout lié aux premières lignes sans historique ou dates de prochain match.
- Score final compressé: maximum 62.08; les seuils fixes 80/100 seraient inutilisables, les percentiles sont donc nécessaires.

## Corrections Nécessaires

1. Ajouter une vraie source de poste ou mapper les postes depuis Transfermarkt/injury_history avant normalisation; actuellement `Position` vaut essentiellement `Unknown`.
2. Gérer explicitement les lignes sans historique suffisant: conserver le score partiel avec un `Data_Quality_Flag`, ou exclure les premiers matchs joueur des exports dashboard.
3. Optimiser le calcul de `Matches_Last_7D/14D/30D` si le volume augmente, car la version actuelle est correcte mais coûteuse.
4. Conserver les seuils percentiles P75/P90/P95 pour le dashboard; ne pas revenir à des seuils fixes 60/80 sans recalibration.
5. Évaluer un ajustement de normalisation par poste dès que `Position` est fiable; sans cela, la normalisation est surtout par ligue/global.
6. Produire des exports dashboard séparés (`latest_players`, `team_summary`, `alerts`) au lieu de consommer directement le dataset complet.

## Verdict

Le dataset V3 est exploitable pour un premier dashboard Fatigue Engine: les colonnes interdites ne sont pas présentes, les scores restent dans `[0,100]`, et les alertes percentiles produisent une segmentation cohérente. Les deux limites majeures sont le taux de score final manquant sur les lignes sans contexte temporel complet et l’absence de poste fiable, qui limite la normalisation par profil sportif. Le score reste aussi compressé, ce qui confirme que les seuils dashboard doivent rester basés sur percentiles.