# EXPLICATION.md - Projet AthltyQ

## 1. Présentation générale du projet

AthltyQ est un projet de Sports Analytics appliqué au football. Son objectif est d'aider un staff sportif à suivre l'état de charge, de fatigue et de fragilité des joueurs à partir de données match par match, d'historiques de blessures et d'indicateurs dérivés.

Le projet a évolué vers **AthltyQ V3**. Cette version recentre l'architecture autour d'un module principal:

```text
AthltyQ V3 = Fatigue Engine principal
```

Le but n'est plus de présenter un ancien modèle supervisé de fatigue comme une vérité médicale. Le coeur du projet est désormais un **indice composite explicable**, le `AthltyQ_Fatigue_Index`, calculé à partir de quatre dimensions:

- charge;
- récupération;
- intensité;
- fragilité médicale.

Le projet comprend aussi:

- un **Injury Engine** secondaire, basé sur `Target_Injury_Next_30D`;
- un **dashboard de monitoring** pour suivre joueurs, équipes et ligues;
- un **Similarity Engine** existant dans `LM2/`, à refactoriser;
- des pistes futures de Machine Learning et Deep Learning, mais uniquement si des données temporelles et physiologiques fiables deviennent disponibles.

### Pourquoi AthltyQ est passé en V3

Les anciennes versions cherchaient à prédire la fatigue via des modèles supervisés. Le problème est que la cible fatigue n'était pas une vraie mesure physiologique. Sans RPE, HRV, sommeil, GPS complet ou données d'entraînement, il est risqué d'entraîner un modèle supervisé présenté comme prédictif.

AthltyQ V3 adopte donc une approche plus robuste et plus honnête:

- ne pas inventer une cible fatigue artificielle;
- construire un score composite lisible;
- documenter les limites scientifiques;
- isoler l'ancien legacy;
- servir le dashboard à partir d'exports V3 stables.

### Rôles des modules

| Module | Rôle actuel | Statut |
|---|---|---|
| Fatigue Engine V3 | Calculer `AthltyQ_Fatigue_Index` | Principal |
| Injury Engine V2 | Prédire `Target_Injury_Next_30D` | Secondaire |
| Dashboard | Monitoring joueurs, alertes, équipes, ligues | Actif |
| Similarity Engine | Comparaison de profils joueurs | À refactoriser |
| Deep Learning | Non opérationnel actuellement | Futur possible |

## 2. Objectif métier

Dans un club de football, la fatigue est un sujet central car elle influence:

- la performance immédiate;
- la récupération entre les matchs;
- la capacité à enchaîner les rencontres;
- le risque indirect de blessure;
- les décisions de rotation;
- la planification de l'entraînement.

AthltyQ V3 aide le staff à répondre à des questions simples:

- Quels joueurs accumulent le plus de fatigue?
- Quelles équipes ou ligues ont le plus d'alertes?
- Quels joueurs sont en vigilance, en haute fatigue ou en fatigue critique?
- Est-ce un problème de charge, de récupération, d'intensité ou de fragilité médicale?

Les blessures restent importantes, mais elles deviennent secondaires dans V3. La raison est simple: le moteur fatigue doit d'abord être fiable et explicable avant d'être utilisé comme variable d'entrée dans un modèle blessure.

Le dashboard aide le staff en transformant des fichiers complexes en vues opérationnelles:

- métriques globales;
- alertes red, orange, yellow;
- top joueurs fatigués;
- équipes à risque;
- résumé par ligue;
- filtres League, Team, Position et Search;
- résultat détaillé après clic sur `Analyze`.

## 3. Architecture globale

Le flux global d'AthltyQ V3 est le suivant:

```text
Scraping
  -> Nettoyage
  -> Dataset V2 Injury
  -> Fatigue Engine V3
  -> Exports Dashboard
  -> API V3
  -> Dashboard
```

Diagramme plus détaillé:

```text
DATA_PIPELINE/SCRAPPING/
  SofaScore + Transfermarkt
        |
        v
DATA_PIPELINE/NETTOYAGE/
  merged_dataset_clean.csv
        |
        v
DATA_PIPELINE/NETTOYAGE/data/dataset_v2_injury.csv
  Matchs + historique blessure + Target_Injury_Next_30D
        |
        v
fatigue_engine.pipeline
  Features fatigue + normalisation + scores
        |
        v
artifacts/datasets/dataset_fatigue_v3.csv
        |
        v
fatigue_engine.reporting.build_dashboard_exports
        |
        v
artifacts/dashboard/
  latest_players.csv
  alerts_red.csv
  alerts_orange.csv
  alerts_yellow.csv
  teams_summary.csv
  leagues_summary.csv
  top_teams_risk.csv
  dashboard_metrics.json
        |
        v
DASHBOARD/backend.py
  /api/v3/*
        |
        v
DASHBOARD/index.html
  Interface AthltyQ V3
```

Le principe important est que le dashboard V3 ne recalcule pas les scores. Il lit des exports déjà construits.

## 4. Structure complète des dossiers

| Dossier | Rôle | Statut |
|---|---|---|
| `DATA_PIPELINE/` | Regroupe scraping, nettoyage et maintenance des données | Actif |
| `DATA_PIPELINE/SCRAPPING/` | Récupération de données SofaScore, Transfermarkt et autres sources | Actif avec sous-dossier legacy |
| `DATA_PIPELINE/SCRAPPING/_LEGACY_ARCHIVE_/` | Anciens scripts de scraping ou patching | Archive |
| `DATA_PIPELINE/NETTOYAGE/` | Construction de datasets propres et enrichis | Actif |
| `DATA_PIPELINE/NETTOYAGE/data/` | Datasets nettoyés comme `merged_dataset_clean.csv` et `dataset_v2_injury.csv` | Actif |
| `DATA_PIPELINE/NETTOYAGE/logic/` | Logique de construction dataset, target blessure, moteur physique | Actif |
| `DATA_PIPELINE/NETTOYAGE/scripts/` | Scripts d'exécution de nettoyage et dataset building | Actif |
| `DATA_PIPELINE/MAINTENANCE/` | Contrôle qualité, réconciliation et cross-checks | Utile |
| `fatigue_engine/` | Moteur principal V3 de fatigue | Actif |
| `fatigue_engine/features/` | Construction des features charge, recovery, intensity, medical | Actif |
| `fatigue_engine/normalization/` | Normalisation robuste des variables | Actif |
| `fatigue_engine/scoring/` | Calcul des scores et de l'indice final | Actif |
| `fatigue_engine/validation/` | Validation schema, leakage, temporalité et qualité | Actif |
| `fatigue_engine/reporting/` | Exports dashboard V3 | Actif |
| `DASHBOARD/` | Backend FastAPI et frontend HTML/JS | Actif |
| `DASHBOARD/static/` | Images et assets visuels du dashboard | Actif |
| `LM/` | Anciens modèles ML, Injury V2, fatigue legacy | Mixte: Injury utile, fatigue legacy |
| `LM/models/benchmark/` | Benchmarks anciens, dont Polynomial Regression legacy | Legacy |
| `LM/models/saved/` | Modèles Injury V2 sauvegardés | Utile |
| `LM2/` | Similarity Engine actuel | À refactoriser |
| `artifacts/` | Artefacts générés par V3 | Actif |
| `artifacts/datasets/` | `dataset_fatigue_v3.csv` | Actif |
| `artifacts/dashboard/` | Exports consommés par l'API V3 | Actif |
| `reports/` | Rapports d'audit et analyses ML | Utile pour documentation |
| `scratch/` | Zone temporaire | À nettoyer ou archiver |
| `opendata/` | Données externes ou expérimentales | À vérifier selon usage |
| `data/processed/` | Cache legacy `features_dataset.csv` | Legacy |
| `scripts/` | Non présent comme dossier racine dans l'état actuel | Non applicable |
| `tests/` | Non présent comme dossier racine dans l'état actuel | À créer |

## 5. Explication des fichiers importants

| Fichier | Rôle | Entrée | Sortie | Statut |
|---|---|---|---|---|
| `fatigue_engine/config.py` | Définit les chemins et paramètres V3 | Constantes projet | Paths config | Actif |
| `fatigue_engine/pipeline.py` | Pipeline end-to-end Fatigue V3 | `dataset_v2_injury.csv` | `dataset_fatigue_v3.csv` | Actif |
| `fatigue_engine/features/load_features.py` | Features de charge | Dataset V2 | Variables de volume et charge | Actif |
| `fatigue_engine/features/recovery_features.py` | Features de récupération | Dates matchs, calendrier | Rest days, densité | Actif |
| `fatigue_engine/features/intensity_features.py` | Features d'intensité | Sprints, distance, actions | Variables d'intensité | Actif |
| `fatigue_engine/features/medical_features.py` | Features médicales | Historique blessure | Fragilité médicale | Actif |
| `fatigue_engine/features/feature_builder.py` | Assemble les features V3 | Dataset brut V2 | Dataset feature V3 | Actif |
| `fatigue_engine/features/position_mapping.py` | Mapping des postes joueurs | Sources joueurs/blessures | Position enrichie | Actif |
| `fatigue_engine/normalization/robust_scaler.py` | Normalisation robuste | Colonnes numériques | Variables normalisées | Actif |
| `fatigue_engine/normalization/normalization_pipeline.py` | Pipeline de normalisation | Features V3 | Features normalisées | Actif |
| `fatigue_engine/scoring/charge_score.py` | Calcule `Charge_Score` | Features charge | Score 0-100 | Actif |
| `fatigue_engine/scoring/recovery_score.py` | Calcule `Recovery_Score` | Features recovery | Score 0-100 | Actif |
| `fatigue_engine/scoring/intensity_score.py` | Calcule `Intensity_Score` | Features intensité | Score 0-100 | Actif |
| `fatigue_engine/scoring/medical_fragility_score.py` | Calcule `Medical_Fragility_Score` | Features médicales | Score 0-100 | Actif |
| `fatigue_engine/scoring/fatigue_index.py` | Calcule `AthltyQ_Fatigue_Index` et niveaux | 4 sous-scores | Index + level | Actif |
| `fatigue_engine/reporting/build_dashboard_exports.py` | Génère les exports dashboard | `dataset_fatigue_v3.csv` | CSV/JSON dashboard | Actif |
| `DASHBOARD/backend.py` | API FastAPI V3 et endpoints legacy isolés | Exports dashboard | JSON API | Actif |
| `DASHBOARD/index.html` | Interface dashboard | `/api/v3/*` | Vue utilisateur | Actif |
| `LM/models/injury_predictor.py` | Modèle Injury V2 | `dataset_v2_injury.csv` + blessures | Modèles injury sauvegardés | Secondaire |
| `LM2/similarity_engine.py` | Similarité joueurs | Features legacy | Candidats similaires | À refactoriser |
| `Makefile` | Commandes propres V3 | Terminal | Pipeline/dashboard/tests | Actif |
| `README_V3.md` | Guide court V3 | Documentation | Instructions V3 | Actif |
| `DOCUMENTATION_V3.md` | Documentation technique finale V3 | Architecture validée | Doc projet V3 | Actif |
| `DATA_PIPELINE/NETTOYAGE/logic/injury_target_builder.py` | Construction cible blessure | Dataset match + blessures | `Target_Injury_Next_30D` | Utile |
| `DATA_PIPELINE/NETTOYAGE/scripts/build_dataset_v2.py` | Génère dataset V2 injury | Données nettoyées | `dataset_v2_injury.csv` | Utile |
| `LM/models/fatigue_predictor.py` | Ancien predictor fatigue legacy | Anciennes features | Fatigue legacy | Archiver |
| `LM/models/feature_engineering.py` | Ancien feature engineering dashboard | `merged_dataset_clean.csv` | `features_dataset.csv` | Legacy |
| `run_all.sh` | Ancien lancement global | Shell | Pipeline legacy | Remplacé par Makefile |

## 6. Fatigue Engine V3

### Pourquoi un indice composite

AthltyQ V3 utilise un indice composite parce que la fatigue réelle n'est pas directement observée dans les données disponibles. Les données actuelles donnent des signaux indirects:

- minutes jouées;
- densité des matchs;
- intensité approximée;
- historique médical;
- récupération entre matchs.

Ces signaux sont utiles, mais ils ne remplacent pas une vraie cible physiologique.

### Pourquoi pas un modèle ML supervisé pour la fatigue

Un modèle supervisé nécessite une cible fiable. Pour la fatigue, une cible fiable pourrait être:

- RPE;
- HRV;
- sommeil;
- test neuromusculaire;
- charge GPS complète;
- score wellness;
- validation staff médical.

Le projet ne dispose pas encore de ces données. Les anciens modèles fatigue supervisés risquaient donc d'apprendre une cible artificielle ou circulaire. C'est pourquoi le Fatigue Engine V3 remplace ces modèles par un score explicable.

### Les quatre sous-scores

#### Charge_Score

Mesure l'accumulation de charge récente. Il reflète le volume de jeu et l'exposition aux minutes.

Exemples de variables liées:

- `Minutes_Rolling_5`;
- `Minutes_Rolling_10`;
- `Distance_Rolling_5`;
- `High_Intensity_Load_5`.

#### Recovery_Score

Mesure la pression de récupération liée au calendrier.

Exemples de variables liées:

- `Days_Rest_Before_T`;
- `Days_Rest_Before_T1`;
- `Matches_Last_14D`;
- dates de match précédent et suivant.

#### Intensity_Score

Mesure l'intensité récente des efforts.

Exemples:

- sprints;
- distance par minute;
- work rate;
- explosivité;
- actions défensives.

#### Medical_Fragility_Score

Mesure la fragilité médicale issue de l'historique de blessures.

Exemples:

- nombre de blessures carrière;
- nombre de blessures sur 12 mois;
- jours depuis dernière blessure;
- jours d'absence cumulés;
- blessures musculaires;
- récidives de même catégorie.

### Formule officielle

```text
AthltyQ_Fatigue_Index =
0.30 * Charge_Score
+ 0.30 * Recovery_Score
+ 0.25 * Intensity_Score
+ 0.15 * Medical_Fragility_Score
```

Cette formule donne plus de poids à la charge et à la récupération, tout en intégrant l'intensité et la fragilité médicale.

### Niveaux d'alerte

| Niveau | Interprétation |
|---|---|
| `normal` | Niveau standard, pas d'alerte prioritaire |
| `yellow` | Vigilance, joueur dans le haut de la distribution |
| `orange` | Fatigue élevée, revue staff recommandée |
| `red` | Fatigue critique, priorité monitoring |

### Pourquoi P75 / P90 / P95

Les seuils sont basés sur percentiles:

```text
P75 = yellow
P90 = orange
P95 = red
```

Cette approche est préférable à des seuils fixes car le score est compressé et dépend de la distribution du dataset. Dans l'audit V3, les scores restent dans une plage relativement étroite, donc des seuils fixes comme 80/100 seraient inutilisables.

## 7. Données utilisées

### `merged_dataset_clean.csv`

Chemin:

```text
DATA_PIPELINE/NETTOYAGE/data/merged_dataset_clean.csv
```

Rôle: dataset match nettoyé, avant enrichissement injury V2.

Shape observée:

```text
34230 lignes, 28 colonnes
```

Colonnes principales:

- `Nom`;
- `Match_Date`;
- `Home_Team`;
- `Away_Team`;
- `Rating`;
- `Minutes_Played`;
- `distanceRun`;
- `sprints`;
- `Goals`;
- `Assists`;
- `Age`;
- `Player_Name`;
- `Team`;
- `League`.

Utilisation: base nettoyée pour construire les datasets enrichis.

### `dataset_v2_injury.csv`

Chemin:

```text
DATA_PIPELINE/NETTOYAGE/data/dataset_v2_injury.csv
```

Rôle: dataset enrichi avec historique blessure et cible injury V2.

Shape observée:

```text
34230 lignes, 44 colonnes
```

Colonnes principales:

- colonnes match de `merged_dataset_clean.csv`;
- `Injury_History_Available`;
- `Ambiguous_Player_Name`;
- `Injury_Count_Career_Before_T`;
- `Injury_Count_12M_Before_T`;
- `Days_Since_Last_Injury`;
- `Total_Injury_Days_12M`;
- `Muscle_Injury_Count_12M`;
- `Target_Injury_Next_30D`.

Utilisation:

- entrée du Fatigue Engine V3;
- entrée du modèle Injury V2.

### `injury_history.csv`

Chemin:

```text
DATA_PIPELINE/SCRAPPING/data/raw/transfermarkt/injury_history.csv
```

Rôle: historique de blessures issu de Transfermarkt.

Shape observée:

```text
34690 lignes, 11 colonnes
```

Colonnes principales:

- `Nom`;
- `Team`;
- `Transfermarkt_ID`;
- `Season`;
- `Injury_Type`;
- `Date_From`;
- `Date_To`;
- `Duration_Days`;
- `Cause_Category`;
- `Age`;
- `Position`.

Utilisation:

- construction de `Target_Injury_Next_30D`;
- features médicales;
- mapping de positions;
- fragilité médicale V3.

### `dataset_fatigue_v3.csv`

Chemin:

```text
artifacts/datasets/dataset_fatigue_v3.csv
```

Rôle: dataset final V3 avec features fatigue, scores et index.

Shape observée:

```text
34230 lignes, 96 colonnes
```

Colonnes importantes:

- `Charge_Score`;
- `Recovery_Score`;
- `Intensity_Score`;
- `Medical_Fragility_Score`;
- `AthltyQ_Fatigue_Index`;
- `Fatigue_Level`;
- `Primary_Fatigue_Driver`.

Généré par:

```bash
make fatigue
```

### `artifacts/dashboard/*.csv`

Rôle: fichiers optimisés pour l'API et le dashboard.

Fichiers principaux:

- `latest_players.csv`;
- `alerts_red.csv`;
- `alerts_orange.csv`;
- `alerts_yellow.csv`;
- `teams_summary.csv`;
- `leagues_summary.csv`;
- `top_teams_risk.csv`;
- `top20_fatigue.csv`;
- `top20_medical_fragility.csv`.

Générés par:

```bash
make dashboard-exports
```

### `dashboard_metrics.json`

Chemin:

```text
artifacts/dashboard/dashboard_metrics.json
```

Rôle: métriques globales du dashboard.

Valeurs observées:

```text
source_rows: 34230
total_players: 2282
teams: 163
leagues: 9
reliable_teams_count: 160
unreliable_teams_count: 3
alerts.red: 97
alerts.orange: 115
alerts.yellow: 425
alerts.normal: 1645
global_average_fatigue_score: 46.852
```

## 8. Pipeline complet d'exécution

### `make fatigue`

Commande:

```bash
make fatigue
```

Ce qui se passe:

1. Lance `.venv/bin/python -m fatigue_engine.pipeline`.
2. Charge `DATA_PIPELINE/NETTOYAGE/data/dataset_v2_injury.csv`.
3. Valide le schéma d'entrée.
4. Construit les features fatigue.
5. Vérifie l'ordre temporel.
6. Normalise les variables.
7. Calcule les sous-scores.
8. Calcule `AthltyQ_Fatigue_Index`.
9. Supprime les colonnes de leakage.
10. Exporte `artifacts/datasets/dataset_fatigue_v3.csv`.

### `make dashboard-exports`

Commande:

```bash
make dashboard-exports
```

Ce qui se passe:

1. Lance `.venv/bin/python -m fatigue_engine.reporting.build_dashboard_exports`.
2. Charge `artifacts/datasets/dataset_fatigue_v3.csv`.
3. Garde la dernière observation exploitable par joueur.
4. Génère les fichiers d'alertes.
5. Génère les résumés équipes et ligues.
6. Génère `top_teams_risk.csv`.
7. Génère `dashboard_metrics.json`.

### `make dashboard`

Commande:

```bash
make dashboard
```

Ce qui se passe:

1. Lance FastAPI via `uvicorn`.
2. Force `ENABLE_LEGACY_DASHBOARD=false`.
3. Sert `DASHBOARD/index.html`.
4. Sert les endpoints `/api/v3/*`.
5. Ne charge pas les anciens modèles legacy.
6. Ne régénère pas `data/processed/features_dataset.csv`.

### `make test-v3`

Commande:

```bash
make test-v3
```

Ce qui se passe:

1. Compile `fatigue_engine`.
2. Compile `DASHBOARD/backend.py`.
3. Lance un serveur temporaire sur un port de test.
4. Teste tous les endpoints `/api/v3/*`.
5. Vérifie que `/api/player-data` retourne `503` quand legacy est désactivé.
6. Vérifie l'absence de warning legacy critique.

## 9. API V3

Tous les endpoints V3 lisent les fichiers dans:

```text
artifacts/dashboard/
```

Ils ne lancent pas le feature engineering legacy.

### `/api/v3/metrics`

Rôle: métriques globales.

Source:

```text
artifacts/dashboard/dashboard_metrics.json
```

Exemple simplifié:

```json
{
  "total_players": 2282,
  "teams": 163,
  "leagues": 9,
  "alerts": {
    "red": 97,
    "orange": 115,
    "yellow": 425,
    "normal": 1645
  },
  "global_average_fatigue_score": 46.852
}
```

### `/api/v3/players/latest`

Rôle: dernière observation exploitable par joueur.

Source:

```text
artifacts/dashboard/latest_players.csv
```

Exemple:

```json
{
  "count": 2282,
  "players": [
    {
      "Player_Name": "Ousmane Dembélé",
      "Team": "Paris Saint Germain",
      "League": "Ligue 1",
      "Position": "CF",
      "AthltyQ_Fatigue_Index": 62.933,
      "Fatigue_Level": "red"
    }
  ]
}
```

### `/api/v3/alerts/red`

Rôle: joueurs en alerte critique.

Source:

```text
artifacts/dashboard/alerts_red.csv
```

Exemple:

```json
{
  "count": 97,
  "alerts": [
    {
      "Player_Name": "Ousmane Dembélé",
      "Fatigue_Level": "red"
    }
  ]
}
```

### `/api/v3/alerts/orange`

Rôle: joueurs en fatigue élevée.

Source:

```text
artifacts/dashboard/alerts_orange.csv
```

Exemple:

```json
{
  "count": 115,
  "alerts": []
}
```

### `/api/v3/alerts/yellow`

Rôle: joueurs en vigilance.

Source:

```text
artifacts/dashboard/alerts_yellow.csv
```

Exemple:

```json
{
  "count": 425,
  "alerts": []
}
```

### `/api/v3/teams/summary`

Rôle: statistiques par équipe.

Source:

```text
artifacts/dashboard/teams_summary.csv
```

Exemple:

```json
{
  "count": 163,
  "teams": [
    {
      "Team": "Arsenal",
      "players_count": 15,
      "avg_fatigue_score": 49.8,
      "alert_rate": 46.67,
      "reliable_summary": true
    }
  ]
}
```

### `/api/v3/leagues/summary`

Rôle: statistiques par ligue.

Source:

```text
artifacts/dashboard/leagues_summary.csv
```

Exemple:

```json
{
  "count": 9,
  "leagues": [
    {
      "League": "Premier",
      "players_count": 297,
      "alert_rate": 20.0
    }
  ]
}
```

### `/api/v3/teams/risk`

Rôle: top équipes à risque, uniquement fiables.

Source:

```text
artifacts/dashboard/top_teams_risk.csv
```

Exemple:

```json
{
  "count": 160,
  "teams": [
    {
      "Team": "Rc Strasbourg",
      "players_count": 13,
      "alert_rate": 84.62,
      "reliable_summary": true
    }
  ]
}
```

## 10. Dashboard

### Rôle de `DASHBOARD/backend.py`

`DASHBOARD/backend.py` est le serveur FastAPI du projet.

Il fait deux choses:

1. servir le frontend `DASHBOARD/index.html`;
2. exposer les endpoints `/api/v3/*`.

Le backend V3 lit uniquement:

```text
artifacts/dashboard/
```

Le legacy est désactivé par défaut via:

```text
ENABLE_LEGACY_DASHBOARD=false
```

### Rôle de `DASHBOARD/index.html`

`DASHBOARD/index.html` contient l'interface utilisateur:

- page d'accueil;
- filtres;
- section Fatigue Engine V3;
- cartes métriques;
- tableaux d'alertes;
- table de résultats Analyze;
- anciennes sections conservées si possible.

### Lecture des exports V3

Au chargement, le frontend appelle:

```text
/api/v3/metrics
/api/v3/players/latest
/api/v3/alerts/red
/api/v3/alerts/orange
/api/v3/alerts/yellow
/api/v3/teams/risk
/api/v3/leagues/summary
```

Les joueurs de `/api/v3/players/latest` sont normalisés en objets frontend avec:

- `name`;
- `team`;
- `league`;
- `position`;
- `fatigue_score`;
- `injury_risk_level`.

### Fonctionnement des filtres

Les dropdowns sont alimentés depuis les joueurs V3:

- League: ligues détectées;
- Team: équipes filtrées selon la ligue;
- Position: positions disponibles;
- Search: recherche joueur ou équipe.

Le bouton `Analyze`:

1. lit les filtres;
2. filtre `allPlayersData`;
3. trie les résultats par `AthltyQ_Fatigue_Index` décroissant;
4. affiche les 20 meilleurs joueurs;
5. n'appelle aucun endpoint legacy.

Colonnes affichées:

- Player_Name;
- Team;
- League;
- Position;
- AthltyQ_Fatigue_Index;
- Fatigue_Level;
- Primary_Fatigue_Driver;
- Charge_Score;
- Recovery_Score;
- Intensity_Score;
- Medical_Fragility_Score.

Si aucun résultat n'existe:

```text
Aucun joueur trouvé pour ces filtres.
```

## 11. Machine Learning

### Anciens modèles fatigue legacy

Les anciens modèles fatigue sont considérés comme legacy. Ils sont dans `LM/models/`, notamment:

- `fatigue_predictor.py`;
- `feature_engineering.py`;
- anciens benchmarks dans `LM/models/benchmark/`.

Ils ne doivent pas être utilisés comme moteur principal V3.

### Pourquoi ils sont archivés

Le problème principal est la cible `Target_Fatigue`. Elle n'était pas une vraie cible physiologique. Les audits ont aussi montré des risques de data leakage, notamment lorsque certaines colonnes futures ou construites à partir de scores cibles entraient dans l'entraînement.

Un modèle peut avoir de bonnes métriques tout en apprenant une cible artificielle. Dans ce cas, il n'est pas fiable pour un staff sportif.

### Pourquoi V3 remplace les anciens modèles fatigue

Le Fatigue Engine V3:

- ne prétend pas apprendre une vérité physiologique absente;
- fournit une formule explicable;
- permet un audit dimension par dimension;
- évite de charger les anciens modèles au démarrage;
- sert le dashboard via exports stables.

### Injury V2

Le modèle blessure V2 est conservé comme module secondaire.

Fichier:

```text
LM/models/injury_predictor.py
```

Cible:

```text
Target_Injury_Next_30D
```

Source de la cible:

```text
DATA_PIPELINE/SCRAPPING/data/raw/transfermarkt/injury_history.csv
```

La cible est basée sur des blessures réelles Transfermarkt, pas sur `Medical_Risk_Score`.

Modèles utilisés ou comparés:

- Random Forest;
- Gradient Boosting;
- Logistic Regression;
- CatBoost dans les rapports de comparaison;
- autres modèles selon les expériences sauvegardées.

Artefacts utiles:

```text
LM/models/saved/injury_model_rf.joblib
LM/models/saved/injury_model_gb.joblib
LM/models/saved/injury_scaler.joblib
LM/models/saved/injury_features.joblib
```

Rapports disponibles:

```text
reports/injury_v2_analysis/
reports/injury_v2_model_comparison/
reports/injury_v2_fp_analysis/
reports/injury_v2_fp_temporal_audit/
```

Rôle actuel:

```text
Module secondaire, à intégrer plus tard avec les features Fatigue V3.
```

## 12. Deep Learning

Aucun vrai modèle Deep Learning opérationnel n'est actuellement utilisé dans AthltyQ.

L'inventaire local ne montre pas de fichier exploitable de type:

- `.pt`;
- `.pth`;
- `.h5`;
- `.keras`.

Il ne faut donc pas présenter le projet comme ayant un module Deep Learning actif.

### Pourquoi ne pas forcer le Deep Learning maintenant

Le Deep Learning est utile quand on dispose de données riches et séquentielles. Ici, les données sont surtout tabulaires et reconstruites match par match.

Forcer un modèle Deep Learning maintenant pourrait créer:

- plus de complexité;
- moins d'explicabilité;
- risque de surapprentissage;
- fausse impression de robustesse scientifique.

### Conditions nécessaires pour un futur module DL

Il faudrait obtenir:

- vraies séquences temporelles joueur par joueur;
- données GPS;
- HRV;
- sommeil;
- RPE;
- wellness score;
- données d'entraînement;
- données médicales validées;
- labels fiables.

### Pistes futures

Modèles possibles plus tard:

- LSTM;
- GRU;
- Temporal Transformer;
- TabTransformer;
- FT-Transformer.

Ces modèles ne doivent venir qu'après construction d'un vrai dataset temporel fiable.

## 13. Similarity Engine

Le Similarity Engine actuel se trouve dans:

```text
LM2/similarity_engine.py
```

Il sert à trouver des joueurs similaires à partir de variables de performance, de poste et de risque médical.

### Problème actuel

Le moteur utilise encore des variables legacy:

- `Fatigue_IA`;
- `Medical_Risk_Score`.

Ces variables ne correspondent plus à l'architecture V3.

### Pourquoi il doit être refactorisé

Le Similarity Engine doit devenir un module indépendant, branché sur des features propres et documentées.

Les anciennes variables doivent être remplacées par:

- `AthltyQ_Fatigue_Index`;
- `Charge_Score`;
- `Recovery_Score`;
- `Intensity_Score`;
- `Medical_Fragility_Score`;
- `Injury_Risk_30D` ou sortie du module Injury V2 si disponible.

Le refactor devra aussi séparer:

- similarité performance;
- similarité physique;
- disponibilité/fatigue;
- profil médical.

## 14. Fichiers legacy / inutilisés / à archiver

| Fichier/Dossier | Problème | Décision |
|---|---|---|
| `LM/models/fatigue_predictor.py` | Ancien modèle fatigue basé sur une cible non validée | Archiver |
| `LM/models/feature_engineering.py` | Ancien feature engineering dashboard, peut régénérer `features_dataset.csv` | Garder seulement pour legacy |
| `LM/models/benchmark/` | Benchmarks anciens, Polynomial Regression legacy mentionné dans warnings | Archiver |
| `LM/models/benchmark/generate_visuals.py` | Visualisations benchmark anciennes | Archiver |
| `LM/models/benchmark/setup_data.py` | Setup benchmark legacy | Archiver |
| `LM/models/test.py` | Script de test ML ancien peu intégré | Vérifier puis archiver |
| `LM/models/train.py` | Script d'entraînement ancien | Garder si lié Injury, sinon refactoriser |
| `data/processed/features_dataset.csv` | Cache legacy généré par ancien dashboard | Ne pas utiliser en V3 |
| `run_all.sh` | Ancien lancement global remplacé par `Makefile` | Garder temporairement, archiver ensuite |
| `DATA_PIPELINE/SCRAPPING/_LEGACY_ARCHIVE_/` | Anciens scripts scraping et patching | Garder en archive |
| `scratch/` | Zone temporaire non documentée | Nettoyer ou archiver |
| `DASHBOARD/fetch_icon.js` | Outil ponctuel d'asset/icon | Optionnel |
| `DASHBOARD/fetch_svg.py` | Outil ponctuel SVG | Optionnel |
| `DASHBOARD/get_human.py` | Script utilitaire dashboard non central | Vérifier usage |
| `DASHBOARD/get_iconify.py` | Script utilitaire icon | Optionnel |
| `DASHBOARD/get_svg.py` | Script utilitaire SVG | Optionnel |
| `DASHBOARD/get_wikimedia_svg.py` | Script utilitaire SVG | Optionnel |
| `DASHBOARD/remove_bg.py` | Outil assets | Optionnel |
| `DASHBOARD/remove_bg_player.py` | Outil assets | Optionnel |
| `DASHBOARD/scrub_bg.py` | Outil assets | Optionnel |
| `reports/injury_v2_*` | Rapports expérimentaux utiles mais non nécessaires au runtime | Garder comme documentation |
| `reports/fatigue_v3_audit/report.md` | Audit V3 utile | Garder |
| `opendata/` | Usage non confirmé dans V3 | Vérifier |

## 15. Commandes utiles

### `make install`

Installe les dépendances dans `.venv`.

```bash
make install
```

### `make fatigue`

Construit le dataset fatigue V3.

```bash
make fatigue
```

### `make dashboard-exports`

Génère les exports pour le dashboard.

```bash
make dashboard-exports
```

### `make dashboard`

Lance le dashboard V3 sans legacy.

```bash
make dashboard
```

URL par défaut:

```text
http://127.0.0.1:8081/
```

### `make dashboard-legacy`

Lance le dashboard avec legacy activé.

```bash
make dashboard-legacy
```

À utiliser seulement pour audit ou compatibilité.

### `make test-v3`

Teste compilation et endpoints V3.

```bash
make test-v3
```

### `make clean-cache`

Nettoie les caches Python.

```bash
make clean-cache
```

## 16. Limites actuelles

### Indice composite

Le `AthltyQ_Fatigue_Index` est un indicateur composite. Il n'est pas une mesure médicale directe.

### Données physiologiques absentes

Le projet ne contient pas encore:

- RPE;
- HRV réelle;
- sommeil;
- GPS complet;
- données d'entraînement;
- wellness score.

### Dépendance aux sources

Le score dépend des données SofaScore et Transfermarkt. Des erreurs de nom, poste, date ou blessure peuvent influencer les résultats.

### Joueurs sans position

Le mapping position a été fortement amélioré, mais il reste environ 236 joueurs sans position fiable selon l'état documenté du projet. Cela limite la normalisation par poste.

### Score compressé

Les scores V3 sont dans une plage relativement compressée. Les seuils fixes ne sont donc pas adaptés. Les percentiles P75/P90/P95 sont préférés.

### Calibration future

Les seuils devront être recalibrés si:

- nouvelles ligues ajoutées;
- nouvelles sources intégrées;
- données physiologiques disponibles;
- changement de saison;
- changement de distribution.

### Injury V2 secondaire

Injury V2 reste utile mais ne doit pas dominer le projet V3. Il devra être réintégré proprement avec les features fatigue.

## 17. Roadmap future

Priorités recommandées:

1. Stabiliser définitivement le bouton `Analyze` et les filtres V3.
2. Refactoriser `LM2/similarity_engine.py`.
3. Intégrer `AthltyQ_Fatigue_Index` dans Injury V2.
4. Ajouter des tests `pytest`.
5. Ajouter Docker pour standardiser l'environnement.
6. Ajouter PostgreSQL pour historiser les scores.
7. Ajouter MLflow pour tracker les expériences ML.
8. Ajouter DVC pour versionner datasets et artefacts.
9. Préparer un futur module Deep Learning.
10. Intégrer des données physiologiques si disponibles.

### Roadmap technique possible

```text
Phase 1 - Stabilisation
  Tests V3 + docs + dashboard final

Phase 2 - Refactor
  Similarity Engine + Injury Engine propre

Phase 3 - MLOps
  MLflow + DVC + Docker

Phase 4 - Data infrastructure
  PostgreSQL + historisation

Phase 5 - Science avancée
  Données physiologiques + modèles temporels
```

## 18. Résumé final

### Ce qui fonctionne aujourd'hui

AthltyQ V3 dispose maintenant:

- d'un Fatigue Engine explicable;
- d'un dataset `dataset_fatigue_v3.csv`;
- d'exports dashboard;
- d'une API V3 propre;
- d'un dashboard branché sur les exports V3;
- de commandes Make propres;
- d'un legacy isolé;
- d'un module Injury V2 secondaire;
- d'une documentation technique V3.

### Ce qui est prêt

Le projet est prêt pour une démonstration orientée:

- architecture data;
- feature engineering;
- monitoring fatigue;
- audit ML;
- dashboard opérationnel;
- approche scientifique prudente.

### Ce qui reste à améliorer

Les améliorations principales sont:

- ajouter tests automatisés;
- refactoriser Similarity Engine;
- mieux intégrer Injury V2;
- améliorer positions et qualité des données;
- ajouter Docker et MLOps;
- obtenir des données physiologiques réelles.

### Comment présenter le projet à un jury ou recruteur

La bonne présentation est:

```text
AthltyQ V3 est une plateforme de monitoring de fatigue pour joueurs de football.
Elle combine données match, calendrier, intensité et historique médical pour produire
un indice composite explicable. Le dashboard permet d'identifier les joueurs, équipes
et ligues les plus exposés. Les anciens modèles fatigue ont été écartés car leur cible
n'était pas scientifiquement valide. Le modèle blessure reste un module secondaire
basé sur une cible réelle Transfermarkt à 30 jours.
```

Point fort du projet:

- il ne cache pas ses limites;
- il distingue science, produit et legacy;
- il propose une architecture réaliste;
- il est prêt pour évoluer vers du ML/DL plus avancé quand les bonnes données seront disponibles.
