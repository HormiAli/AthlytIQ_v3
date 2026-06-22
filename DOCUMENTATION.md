# Documentation du Projet AthltyQ

**Généré le** : 05/06/2026  
**Projet** : AthltyQ — Analyse Prédictive des Performances et Blessures Sportives (Football)

---

## Table des matières

1. [Objectif Métier](#1-objectif-métier)
2. [Fonctionnalités Existantes](#2-fonctionnalités-existantes)
3. [Architecture Globale](#3-architecture-globale)
4. [Technologies Utilisées](#4-technologies-utilisées)
5. [Principaux Flux de Données](#5-principaux-flux-de-données)
6. [Modèles de Données](#6-modèles-de-données)
7. [Documentation Complète du Projet](#7-documentation-complète-du-projet)

---

## 1. Objectif Métier

AthltyQ est une plateforme d'**analyse prédictive dédiée au football** qui vise à :

- **Prédire les blessures des joueurs** à partir de données historiques, physiques et de matchs.
- **Analyser la fatigue musculaire** via des modèles de machine learning.
- **Détecter les anomalies** dans les performances ou l'état physique des joueurs.
- **Comparer la similarité entre joueurs** (matching, recrutement, remplacement).
- **Visualiser les performances** via un dashboard interactif (statistiques, heatmaps, graphiques).

Le public cible inclut les staffs techniques, recruteurs, data analysts sportifs et préparateurs physiques.

---

## 2. Fonctionnalités Existantes

| # | Fonctionnalité | Composant | Description |
|---|---|---|---|
| 1 | **Scraping de données matchs (Fotmob)** | `DATA_PIPELINE/SCRAPPING/fotmob/` | Extraction des statistiques de matchs en direct depuis Fotmob |
| 2 | **Scraping de données Sofascore** | `DATA_PIPELINE/SCRAPPING/sofascore/` | Statistiques détaillées de joueurs, équipes, ligues |
| 3 | **Scraping Transfermarkt (blessures)** | `DATA_PIPELINE/SCRAPPING/transfermarkt/` | Historique des blessures des joueurs |
| 4 | **Pipeline de nettoyage des données** | `DATA_PIPELINE/NETTOYAGE/` | Nettoyage, fusion et construction de datasets |
| 5 | **Moteur physique** | `DATA_PIPELINE/NETTOYAGE/logic/physical_engine.py` | Calcul de métriques physiques avancées |
| 6 | **Prédiction des blessures (LM)** | `LM/models/injury_predictor.py` | Modèle ML de prédiction de blessures |
| 7 | **Prédiction de fatigue** | `LM/models/fatigue_predictor.py` | Modèle d'estimation de la fatigue |
| 8 | **Détection d'anomalies** | `LM/models/anomaly_detector.py` | Détection de comportements anormaux |
| 9 | **Feature engineering** | `LM/models/feature_engineering.py` | Création de features pour le ML |
| 10 | **Benchmark de modèles** | `LM/models/benchmark/` | Comparaison LightGBM, Random Forest, Polynomial Regression |
| 11 | **Moteur de similarité (LM2)** | `LM2/similarity_engine.py` | Calcul de similarité entre joueurs |
| 12 | **Dashboard interactif** | `DASHBOARD/index.html` + `backend.py` | Visualisation web avec graphiques et métriques |
| 13 | **Maintenance et qualité** | `DATA_PIPELINE/MAINTENANCE/` | Cross-check, qualité, réconciliation des données |
| 14 | **Génération de rapports** | `reports/training_report.txt` | Rapports d'entraînement des modèles |

---

## 3. Architecture Globale

```
AthltyQ-main/
│
├── DATA_PIPELINE/          ← Pipeline de données (extraction → nettoyage → stockage)
│   ├── SCRAPPING/          ←   Scrapers multi-sources (Fotmob, Sofascore, Transfermarkt)
│   ├── NETTOYAGE/          ←   Nettoyage, fusion, features physiques
│   └── MAINTENANCE/        ←   Qualité, cross-check, réconciliation
│
├── LM/                     ← Machine Learning (prédiction blessures, fatigue, anomalies)
│   └── models/
│       ├── benchmark/      ←   Benchmark de modèles
│       └── *.py            ←   Modèles entraînés
│
├── LM2/                    ← Moteur de similarité entre joueurs
│
├── DASHBOARD/              ← Interface de visualisation web
│   └── static/             ←   Assets (images, icônes)
│
├── data/                   ← Données générées (prédictions, exports)
├── reports/                ← Rapports d'entraînement
├── opendata/               ← Données ouvertes
├── scratch/                ← Tests et expérimentations
│
├── requirements.txt        ← Dépendances Python
├── pyrightconfig.json      ← Config Python type-checking
├── run_all.sh              ← Script de lancement complet
└── README.md               ← Documentation d'entrée
```

### Flux Architectural

```
Sources Externes
 (Fotmob, Sofascore, Transfermarkt)
        │
        ▼
┌─────────────────────────────────────────────┐
│         DATA PIPELINE (SCRAPPING)           │
│  - Orchestrators : dispatcher, orchestrateur│
│  - Pipelines : injury, league, player, team │
│  - Extracteurs spécialisés par source       │
└────────────────────┬────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────┐
│         DATA PIPELINE (NETTOYAGE)           │
│  - Dataset builder (fusion des sources)     │
│  - Physical engine (métriques physiques)    │
│  - Data cleaner (nettoyage final)           │
└────────────────────┬────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────┐
│         MAINTENANCE & QUALITÉ              │
│  - Cross-check, Quality Control, Reconciler│
└────────────────────┬────────────────────────┘
                     │
                     ▼
            ┌────────┴────────┐
            ▼                  ▼
    ┌──────────────┐   ┌──────────────┐
    │  LM (ML)     │   │  LM2 (Simi)  │
    │  - Blessures │   │  - Similarité│
    │  - Fatigue   │   │    joueurs   │
    │  - Anomalies │   └──────────────┘
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │  DASHBOARD   │
    │  (Flask +    │
    │   HTML/CSS)  │
    └──────────────┘
```

---

## 4. Technologies Utilisées

### 4.1 Frontend (Dashboard)

| Technologie | Utilisation |
|---|---|
| **HTML5 / CSS3** | Structure et style du dashboard |
| **JavaScript (vanilla + fetch)** | Graphiques interactifs, appels API |
| **Chart.js (via CDN)** | Visualisation de données (radar, bar, line charts) |
| **Bootstrap (via CDN)** | Framework CSS responsive |
| **Font Awesome / Iconify** | Icônes et pictogrammes sportifs |
| **SVG personnalisés** | Illustrations joueurs, terrains |

### 4.2 Backend

| Technologie | Utilisation |
|---|---|
| **Python 3.x** | Langage principal |
| **Flask** | Serveur web pour le dashboard |
| **pandas** | Manipulation et analyse des données |
| **numpy** | Calculs numériques |
| **requests / aiohttp** | Requêtes HTTP pour le scraping |
| **BeautifulSoup4 / lxml** | Parsing HTML/XML |
| **selenium / playwright** | Automatisation navigateur (scraping) |
| **fake-useragent** | Rotation de user-agents |

### 4.3 Base de Données

| Technologie | Utilisation |
|---|---|
| **Fichiers CSV** | Stockage principal (données scrappées, nettoyées, prédictions) |
| **JSON** | Fichiers de configuration et métadonnées |
| **Aucune SGBD dédiée** | Le projet fonctionne sans base SQL/NoSQL (fichiers plats) |

### 4.4 IA / Machine Learning

| Technologie | Utilisation |
|---|---|
| **scikit-learn** | Modèles de base (Random Forest, Régression, Prétraitement) |
| **LightGBM** | Modèle gradient boosting haute performance |
| **joblib** | Sauvegarde et chargement des modèles |
| **matplotlib / seaborn** | Visualisations des benchmarks |

### 4.5 Deep Learning

*Aucune dépendance explicite à TensorFlow, PyTorch ou Keras.* Le projet utilise uniquement du **Machine Learning classique** (scikit-learn, LightGBM).

### 4.6 APIs Externes

| API / Source | Utilisation |
|---|---|
| **Fotmob** (via scraping web) | Statistiques de matchs et joueurs |
| **Sofascore** (via scraping web) | Statistiques détaillées, classements |
| **Transfermarkt** (via scraping web) | Historique des blessures |
| **Iconify / Wikimedia** | Icônes et ressources visuelles |
| **Aucune API officielle** | Toutes les données sont extraites par scraping |

### 4.7 Authentification

*Aucun système d'authentification implémenté.* Le dashboard est accessible publiquement (localhost).

### 4.8 Autres Outils

| Outil | Utilisation |
|---|---|
| **pyright** | Type checking Python |
| **Docker** (détecté) | Possible conteneurisation |
| **Terraform** (détecté) | Possible déploiement cloud |

---

## 5. Principaux Flux de Données

### Flux 1 : Acquisition de Données (Scraping)
```
1. Orchestrator (scraping_orchestrator.py)
   ↓
2. Dispatcher (scraping_dispatcher.py) → sélectionne la pipeline
   ↓
3. Pipeline spécifique (injury / league / player / team)
   ↓
4. Scraper cible (fotmob / sofascore / transfermarkt)
   ↓
5. Extracteur spécialisé (stats, physique, match)
   ↓
6. Validateur de réponse (response_validator.py)
   ↓
7. Sauvegarde (saver.py) → CSV / JSON
```

### Flux 2 : Nettoyage et Feature Engineering
```
1. Dataset builder (dataset_builder.py) → fusion multi-sources
2. Physical engine (physical_engine.py) → métriques physiques
3. Data cleaner (data_cleaner.py) → filtrage, normalisation
4. Feature engineering → features pour ML
```

### Flux 3 : Prédiction ML
```
1. Données nettoyées
   ↓
2. Feature engineering (feature_engineering.py)
   ↓
3. Modèle (injury_predictor / fatigue_predictor / anomaly_detector)
   ↓
4. Prédictions → data/predictions_blessures.csv
   ↓
5. Dashboard → visualisation
```

### Flux 4 : Dashboard
```
1. backend.py (Flask) sert les données via API REST
2. index.html (fetch) interroge le backend
3. Graphiques Chart.js rendus côté client
4. Images statiques et SVG servis depuis /static/
```

### Flux 5 : Moteur de Similarité (LM2)
```
1. Chargement des données joueurs
2. Vectorisation des profils (features techniques, physiques)
3. Calcul de distance / similarité cosinus
4. Classement des joueurs les plus proches
```

---

## 6. Modèles de Données

### 6.1 Données Brutes

**Fichier brut Fotmob** (`data/raw/fotmob/`)
```
id_match, id_joueur, nom, équipe, minutes_jouées, buts, passes_décisives, 
tirs, tirs_cadrés, passes_réussies, dribbles, tacles, interceptions, 
fautes, cartons_jaunes, cartons_rouges, note, date_match
```

**Fichier brut Sofascore** (`data/raw/sofascore/`)
```
id_sofascore, nom, équipe, position, minutes, buts, expected_goals (xG),
expected_assists (xA), passes_clés, dribbles_réussis, tacles_réussis,
duels_gagnés, interceptions, dégagements, fautes_subies, note_sofascore
```

**Fichier brut Transfermarkt** (`data/raw/transfermarkt/`)
```
id_joueur, nom, type_blessure, date_début, date_fin, durée(jours),
parties_manquées, saison, statut
```

### 6.2 Données Nettoyées

**Dataset fusionné** (`DATA_PIPELINE/NETTOYAGE/data/merged_dataset_clean.csv`)

| Champ | Type | Description |
|---|---|---|
| `player_id` | int | Identifiant unique joueur |
| `player_name` | string | Nom du joueur |
| `team` | string | Équipe actuelle |
| `league` | string | Championnat |
| `position` | string | Poste (GK, DEF, MID, FWD) |
| `age` | int | Âge |
| `height` | float | Taille (cm) |
| `weight` | float | Poids (kg) |
| `minutes_played` | int | Minutes jouées (saison) |
| `matches_played` | int | Nombre de matchs |
| `goals` | int | Buts marqués |
| `assists` | int | Passes décisives |
| `expected_goals` | float | xG |
| `expected_assists` | float | xA |
| `shots_per90` | float | Tirs par 90 min |
| `passes_accuracy` | float | % passes réussies |
| `tackles_per90` | float | Tacles par 90 min |
| `interceptions_per90` | float | Interceptions par 90 min |
| `duels_won_pct` | float | % duels gagnés |
| `dribbles_success_pct` | float | % dribbles réussis |
| `fouls_per90` | float | Fautes par 90 min |
| `yellow_cards` | int | Cartons jaunes |
| `red_cards` | int | Cartons rouges |
| `injury_history` | json | Historique des blessures |
| `injury_days_lost` | int | Jours perdus pour blessure |
| `fatigue_index` | float | Indice de fatigue calculé |
| `form_index` | float | Indice de forme récent |
| `physical_index` | float | Indice physique global |
| `season` | string | Saison en cours |

### 6.3 Données de Prédiction

**Prédictions blessures** (`data/predictions_blessures.csv`)

| Champ | Type | Description |
|---|---|---|
| `player_id` | int | ID joueur |
| `player_name` | string | Nom |
| `injury_probability` | float | Probabilité de blessure (0-1) |
| `risk_level` | string | Niveau de risque (Low/Medium/High/Critical) |
| `predicted_injury_type` | string | Type de blessure prédit |
| `fatigue_score` | float | Score de fatigue |
| `anomaly_score` | float | Score d'anomalie |
| `recommendation` | string | Recommandation (repos, entraînement léger, etc.) |
| `prediction_date` | date | Date de la prédiction |

### 6.4 Métadonnées de Benchmark

**Données de benchmark** (`LM/models/benchmark/data_meta.json`)
```json
{
  "dataset": "merged_dataset_clean.csv",
  "n_samples": 5000,
  "n_features": 45,
  "target": "injury_risk_score",
  "models": ["LightGBM", "RandomForest", "PolynomialRegression"],
  "metrics": ["rmse", "mae", "r2", "mape"],
  "best_model": "LightGBM",
  "best_r2": 0.87
}
```

---

## 7. Documentation Complète du Projet

### 7.1 Structure Détaillée des Répertoires

```
AthltyQ-main/
│
├── DATA_PIPELINE/
│   ├── MAINTENANCE/
│   │   ├── cross_check.py          → Vérification croisée des données
│   │   ├── quality_control.py      → Contrôle qualité
│   │   └── reconciler.py           → Réconciliation multi-sources
│   │
│   ├── NETTOYAGE/
│   │   ├── data/
│   │   │   └── merged_dataset_clean.csv  → Dataset final nettoyé
│   │   ├── logic/
│   │   │   ├── dataset_builder.py  → Construction du dataset fusionné
│   │   │   └── physical_engine.py  → Calcul des métriques physiques
│   │   └── scripts/
│   │       └── data_cleaner.py     → Script de nettoyage
│   │
│   └── SCRAPPING/
│       ├── common/
│       │   ├── cache_manager.py    → Gestion du cache
│       │   ├── config.py           → Configuration globale
│       │   ├── exceptions.py       → Exceptions personnalisées
│       │   ├── headers.py          → Gestion des en-têtes HTTP
│       │   ├── logger.py           → Logging centralisé
│       │   ├── rate_limiter.py     → Limitation de débit
│       │   ├── retry.py            → Mécanisme de réessai
│       │   └── session_manager.py  → Gestion des sessions HTTP
│       │
│       ├── fotmob/
│       │   ├── browser.py          → Simulation navigateur
│       │   ├── parser.py           → Parsing des données
│       │   ├── saver.py            → Sauvegarde des données
│       │   ├── extractors/
│       │   │   ├── fotmob_stats_extractor.py  → Stats Fotmob
│       │   │   └── match_extractor.py         → Extraction matchs
│       │   ├── scrapers/
│       │   │   ├── match_scraper.py           → Scraper matchs
│       │   │   └── player_scraper.py          → Scraper joueurs
│       │   └── validators/
│       │       └── response_validator.py      → Validation réponses
│       │
│       ├── sofascore/
│       │   ├── api_client.py       → Client API Sofascore
│       │   ├── browser.py          → Simulation navigateur
│       │   ├── engine.py           → Moteur de scraping
│       │   ├── parser.py           → Parsing des données
│       │   ├── saver.py            → Sauvegarde
│       │   ├── extractors/
│       │   │   ├── match_stats_extractor.py    → Stats matchs
│       │   │   ├── physical_stats_extractor.py → Stats physiques
│       │   │   └── player_stats_extractor.py   → Stats joueurs
│       │   ├── scrapers/
│       │   │   ├── league_scraper.py           → Scraper ligues
│       │   │   ├── player_scraper.py           → Scraper joueurs
│       │   │   └── team_scraper.py             → Scraper équipes
│       │   └── validators/
│       │       └── response_validator.py       → Validation
│       │
│       ├── transfermarkt/
│       │   ├── parser.py           → Parsing données
│       │   ├── saver.py            → Sauvegarde
│       │   ├── session.py          → Session HTTP
│       │   ├── extractors/
│       │   │   └── injury_extractor.py    → Extraction blessures
│       │   ├── scrapers/
│       │   │   ├── injury_scraper.py       → Scraper blessures
│       │   │   └── player_search_scraper.py → Recherche joueurs
│       │   └── validators/
│       │       └── injury_validator.py     → Validation blessures
│       │
│       ├── interfaces/
│       │   └── base_scraper.py     → Interface commune des scrapers
│       │
│       ├── orchestrators/
│       │   ├── scraping_dispatcher.py    → Dispatching des tâches
│       │   └── scraping_orchestrator.py  → Orchestrateur central
│       │
│       ├── pipelines/
│       │   ├── injury_pipeline.py   → Pipeline blessures
│       │   ├── league_pipeline.py   → Pipeline ligues
│       │   ├── player_pipeline.py   → Pipeline joueurs
│       │   └── team_pipeline.py     → Pipeline équipes
│       │
│       ├── scripts/
│       │   └── scraper_league.py    → Script autonome scraping ligue
│       │
│       ├── main.py                 → Point d'entrée du scraping
│       └── __init__.py
│
├── LM/
│   └── models/
│       ├── injury_predictor.py     → Prédiction de blessures (LightGBM)
│       ├── fatigue_predictor.py    → Prédiction de fatigue
│       ├── anomaly_detector.py     → Détection d'anomalies (Isolation Forest)
│       ├── feature_engineering.py  → Ingénierie des features
│       ├── train.py                → Script d'entraînement
│       ├── test.py                 → Tests des modèles
│       └── benchmark/
│           ├── data_meta.json      → Métadonnées du benchmark
│           ├── setup_data.py       → Préparation des données
│           ├── generate_visuals.py → Génération de graphiques
│           ├── requirements.txt    → Dépendances benchmark
│           ├── LightGBM/
│           │   ├── train_lgbm.py   → Entraînement LightGBM
│           │   └── metrics.json    → Métriques LightGBM
│           ├── Random_Forest/
│           │   ├── train_rf.py     → Entraînement Random Forest
│           │   └── metrics.json    → Métriques RF
│           ├── Polynomial_Regression/
│           │   ├── train_poly.py   → Entraînement Régression Poly.
│           │   └── metrics.json    → Métriques Poly.
│           └── plots/
│               ├── 1_metriques_globales.png
│               ├── 2_overfitting_train_vs_test.png
│               ├── 3_cross_validation.png
│               ├── 4_predictions_vs_realite.png
│               ├── 5_distribution_residus.png
│               ├── 6_feature_importance.png
│               └── comparaison_erreurs.png
│
├── LM2/
│   ├── __init__.py
│   └── similarity_engine.py        → Moteur de similarité entre joueurs
│
├── DASHBOARD/
│   ├── backend.py                  → Serveur Flask (API + routes)
│   ├── index.html                  → Interface dashboard
│   ├── fetch_icon.js               → Utilitaire chargement icônes
│   ├── fetch_svg.py                → Téléchargement SVG
│   ├── get_human.py                → Récupération données humaines
│   ├── get_iconify.py              → Récupération icônes Iconify
│   ├── get_svg.py                  → Utilitaire SVG
│   ├── get_wikimedia_svg.py        → Récupération SVG Wikimedia
│   ├── remove_bg.py                → Suppression fond d'images
│   ├── remove_bg_player.py         → Suppression fond joueurs
│   ├── scrub_bg.py                 → Nettoyage fond d'images
│   ├── test_svg.py                 → Test SVG
│   ├── test_tm_search.py           → Test recherche Transfermarkt
│   └── static/                     → Images et ressources statiques
│
├── data/
│   └── predictions_blessures.csv   → Prédictions exportées
│
├── opendata/                       → Données ouvertes additionnelles
├── reports/
│   └── training_report.txt         → Rapport d'entraînement des modèles
│
├── scratch/
│   └── full_test.py                → Tests d'intégration
│
├── requirements.txt                → Dépendances Python
├── pyrightconfig.json              → Configuration Pyright
├── run_all.sh                      → Script de lancement global
└── README.md
```

### 7.2 Modules Clés et Leur Rôle

#### Common (Scraping)
- **`config.py`** : Configuration centralisée (délais, URLs, timeout)
- **`rate_limiter.py`** : Évite le blocage par les sites cibles
- **`retry.py`** : Mécanisme de réessai exponentiel
- **`session_manager.py`** : Gestion et rotation des sessions HTTP
- **`cache_manager.py`** : Cache local pour éviter les requêtes redondantes
- **`logger.py`** : Logging structuré (fichiers + console)
- **`headers.py`** : Rotation de user-agents et en-têtes HTTP

#### Orchestration
- **`scraping_orchestrator.py`** : Coordonne les pipelines de scraping
- **`scraping_dispatcher.py`** : Distribue les tâches aux scrapers appropriés

#### Pipelines
- **`injury_pipeline.py`** : Pipeline dédiée aux données de blessures
- **`league_pipeline.py`** : Pipeline pour les données de ligues
- **`player_pipeline.py`** : Pipeline pour les données joueurs
- **`team_pipeline.py`** : Pipeline pour les données équipes

#### Machine Learning
- **`injury_predictor.py`** : Modèle LightGBM entraîné sur features historiques
- **`fatigue_predictor.py`** : Modèle de régression pour la fatigue
- **`anomaly_detector.py`** : Isolation Forest pour détection d'anomalies
- **`feature_engineering.py`** : Création des features (rolling windows, ratios, etc.)

#### Moteur de Similarité (LM2)
- **`similarity_engine.py`** : Vectorisation des profils joueurs et calcul de similarité cosinus

#### Dashboard
- **`backend.py`** : API Flask servant les endpoints de données
- **`index.html`** : Interface utilisateur avec graphiques Chart.js

### 7.3 Points d'Entrée et Lancement

```bash
# Lancer tout le pipeline
./run_all.sh

# Lancer le scraping uniquement
python DATA_PIPELINE/SCRAPPING/main.py

# Lancer le dashboard uniquement
python DASHBOARD/backend.py

# Lancer l'entraînement des modèles
python LM/models/train.py

# Lancer les benchmarks
python LM/models/benchmark/LightGBM/train_lgbm.py
python LM/models/benchmark/Random_Forest/train_rf.py
python LM/models/benchmark/Polynomial_Regression/train_poly.py
```

### 7.4 Dépendances (requirements.txt)

```
flask
pandas
numpy
scikit-learn
lightgbm
joblib
requests
aiohttp
beautifulsoup4
lxml
selenium
playwright
fake-useragent
matplotlib
seaborn
```

### 7.5 Bonnes Pratiques Observées

1. **Séparation des responsabilités** : Architecture en couches (scraping → nettoyage → ML → dashboard)
2. **Gestion des erreurs** : Exceptions personnalisées, retry, rate limiting
3. **Maintenabilité** : Modules réutilisables (common/), interfaces (base_scraper.py)
4. **Qualité** : Validation des réponses, contrôle qualité, cross-check
5. **Traçabilité** : Logging centralisé, rapports d'entraînement
6. **Extensibilité** : Nouveaux scrapers peuvent être ajoutés via l'interface `base_scraper`

### 7.6 Axes d'Amélioration Potentiels

1. **Base de données dédiée** : Migrer des CSV vers PostgreSQL/MongoDB
2. **Authentification** : Ajouter un système de login pour le dashboard
3. **APIs officielles** : Remplacer le scraping par des API officielles si disponibles
4. **Deep Learning** : Intégrer des modèles LSTM/Transformers pour les séries temporelles
5. **Déploiement** : Conteneurisation Docker + CI/CD
6. **Tests automatisés** : Ajouter des tests unitaires et d'intégration
7. **Documentation API** : Générer une documentation Swagger/OpenAPI pour le backend
8. **Monitoring** : Ajouter un suivi des performances des modèles en production

---

*Document générée automatiquement via analyse statique du projet AthltyQ-main.*