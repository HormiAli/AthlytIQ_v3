# Injury V2 FP Temporal Audit

Question: are the 5,000 highest-probability FP@30D truly false, or early warnings?

Definition: FP@30D rows have `Target_Injury_Next_30D = 0`; we then check eligible Transfermarkt injuries after Match_Date within 60 days, 90 days, and until season end.

Season end rule: June 30 after the match date.

## Summary

| metric                |   count |   share_of_top_5000_fp |
|:----------------------|--------:|-----------------------:|
| FP@30D                |    5000 |                  1.000 |
| FP devenus TP@60D     |     332 |                  0.066 |
| FP devenus TP@90D     |     375 |                  0.075 |
| FP devenus TP saison  |     375 |                  0.075 |
| Restent FP fin saison |    4625 |                  0.925 |

## Delay Distribution Among Season Conversions

| delay_bucket   |   count |
|:---------------|--------:|
| 31-60d         |     332 |
| 61-90d         |      43 |
| 91-120d        |       0 |
| 121-180d       |       0 |
| 181-365d       |       0 |

## Earliest Conversion Examples

| Nom                   | Match_Date          | League     |   injury_probability | First_Future_Injury_Date   |   Days_To_First_Future_Injury | First_Future_Injury_Type   | First_Future_Injury_Category   |
|:----------------------|:--------------------|:-----------|---------------------:|:---------------------------|------------------------------:|:---------------------------|:-------------------------------|
| Karim Adeyemi         | 2026-03-14 00:00:00 | Bundesliga |                0.687 | 2026-04-14 00:00:00        |                        31.000 | muscular problems          | MUSCULAIRE                     |
| Denso Kasius          | 2026-03-04 00:00:00 | Eredivisie |                0.695 | 2026-04-04 00:00:00        |                        31.000 | unknown injury             | AUTRE                          |
| Wout Weghorst         | 2026-03-31 00:00:00 | Eredivisie |                0.702 | 2026-05-01 00:00:00        |                        31.000 | Ill                        | AUTRE                          |
| Ramy Bensebaini       | 2026-03-27 00:00:00 | Bundesliga |                0.726 | 2026-04-27 00:00:00        |                        31.000 | Ankle injury               | AUTRE                          |
| Mathias Pereira Lage  | 2026-03-22 00:00:00 | Bundesliga |                0.735 | 2026-04-22 00:00:00        |                        31.000 | Cruciate ligament tear     | LIGAMENT                       |
| Emile Smith Rowe      | 2026-02-11 00:00:00 | Premier    |                0.772 | 2026-03-14 00:00:00        |                        31.000 | Knock                      | AUTRE                          |
| Hugo Ekitiké          | 2026-03-15 00:00:00 | Premier    |                0.783 | 2026-04-15 00:00:00        |                        31.000 | Achilles tendon rupture    | TENDON                         |
| Joe Gomez             | 2026-03-15 00:00:00 | Premier    |                0.865 | 2026-04-15 00:00:00        |                        31.000 | muscular problems          | MUSCULAIRE                     |
| Fabiano Parisi        | 2026-02-19 00:00:00 | SerieA     |                0.682 | 2026-03-23 00:00:00        |                        32.000 | Foot bruise                | AUTRE                          |
| Daniel Ballard        | 2026-02-11 00:00:00 | Premier    |                0.693 | 2026-03-15 00:00:00        |                        32.000 | Hamstring injury           | MUSCULAIRE                     |
| Estêvão               | 2026-03-17 00:00:00 | Premier    |                0.711 | 2026-04-18 00:00:00        |                        32.000 | Hamstring injury           | MUSCULAIRE                     |
| Mateo Biondic         | 2026-03-22 00:00:00 | ProLeague  |                0.726 | 2026-04-23 00:00:00        |                        32.000 | Arm injury                 | AUTRE                          |
| Raphael Onyedika      | 2026-04-06 00:00:00 | ProLeague  |                0.728 | 2026-05-08 00:00:00        |                        32.000 | minor knock                | AUTRE                          |
| Hakan Çalhanoğlu      | 2026-03-26 00:00:00 | SerieA     |                0.738 | 2026-04-27 00:00:00        |                        32.000 | Calf muscle tear           | MUSCULAIRE                     |
| Josué Homawoo         | 2026-04-11 00:00:00 | ProLeague  |                0.741 | 2026-05-13 00:00:00        |                        32.000 | Achilles tendon rupture    | TENDON                         |
| Konstantinos Karetsas | 2026-03-19 00:00:00 | ProLeague  |                0.761 | 2026-04-20 00:00:00        |                        32.000 | Ill                        | AUTRE                          |
| Roberto Piccoli       | 2026-03-22 00:00:00 | SerieA     |                0.765 | 2026-04-23 00:00:00        |                        32.000 | unknown injury             | AUTRE                          |
| Daniel Maldini        | 2026-03-09 00:00:00 | SerieA     |                0.766 | 2026-04-10 00:00:00        |                        32.000 | Patellar tendon irritation | TENDON                         |
| Serge Gnabry          | 2026-03-10 00:00:00 | Bundesliga |                0.798 | 2026-04-11 00:00:00        |                        32.000 | Knee problems              | GENOU                          |
| Dávid Hancko          | 2026-03-07 00:00:00 | LaLiga     |                0.813 | 2026-04-08 00:00:00        |                        32.000 | Ankle injury               | AUTRE                          |
| Lamine Yamal          | 2026-03-22 00:00:00 | LaLiga     |                0.826 | 2026-04-23 00:00:00        |                        32.000 | Hamstring injury           | MUSCULAIRE                     |
| Federico Bernardeschi | 2026-03-19 00:00:00 | SerieA     |                0.835 | 2026-04-20 00:00:00        |                        32.000 | Muscle injury              | MUSCULAIRE                     |
| Kamiel Van de Perre   | 2026-02-14 00:00:00 | ProLeague  |                0.846 | 2026-03-18 00:00:00        |                        32.000 | minor knock                | AUTRE                          |
| Callum Hudson Odoi    | 2026-03-15 00:00:00 | Premier    |                0.865 | 2026-04-16 00:00:00        |                        32.000 | Leg injury                 | AUTRE                          |
| Joe Rodon             | 2026-03-03 00:00:00 | Premier    |                0.684 | 2026-04-05 00:00:00        |                        33.000 | Ankle injury               | AUTRE                          |