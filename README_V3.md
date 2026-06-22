# AthltyQ V3

AthltyQ V3 recentre le projet sur le Fatigue Engine. Le dashboard lit des exports statiques produits par le pipeline V3 et ne recalcule plus les anciens scores legacy au chargement.

## Architecture V3

Flux principal:

```text
DATA_PIPELINE/NETTOYAGE/data/dataset_v2_injury.csv
  -> fatigue_engine.pipeline
  -> artifacts/datasets/dataset_fatigue_v3.csv
  -> fatigue_engine.reporting.build_dashboard_exports
  -> artifacts/dashboard/*
  -> DASHBOARD/backend.py endpoints /api/v3/*
  -> DASHBOARD/index.html section AthltyQ V3
```

Modules principaux:

- `fatigue_engine/features/`: features de charge, récupération, intensité et fragilité médicale.
- `fatigue_engine/normalization/`: normalisation robuste des variables de fatigue.
- `fatigue_engine/scoring/`: calcul des sous-scores et de `AthltyQ_Fatigue_Index`.
- `fatigue_engine/validation/`: contrôles de schéma, temporalité, leakage et bornes.
- `fatigue_engine/reporting/`: exports prêts pour le dashboard.
- `DASHBOARD/backend.py`: API FastAPI V3 et isolation du legacy.

## Commandes

Installer ou mettre à jour les dépendances:

```bash
make install
```

Construire le dataset Fatigue V3:

```bash
make fatigue
```

Construire les exports dashboard:

```bash
make dashboard-exports
```

Lancer le dashboard V3 sans legacy:

```bash
make dashboard
```

Lancer le dashboard avec endpoints legacy activés:

```bash
make dashboard-legacy
```

Tester la compilation et les endpoints V3:

```bash
make test-v3
```

Nettoyer les caches Python:

```bash
make clean-cache
```

## Endpoints V3

Le dashboard V3 consomme uniquement les fichiers de `artifacts/dashboard/`.

- `GET /api/v3/metrics`
- `GET /api/v3/players/latest`
- `GET /api/v3/alerts/red`
- `GET /api/v3/alerts/orange`
- `GET /api/v3/alerts/yellow`
- `GET /api/v3/teams/summary`
- `GET /api/v3/leagues/summary`
- `GET /api/v3/teams/risk`

## Fichiers générés

Dataset principal:

- `artifacts/datasets/dataset_fatigue_v3.csv`

Exports dashboard:

- `artifacts/dashboard/latest_players.csv`
- `artifacts/dashboard/alerts_red.csv`
- `artifacts/dashboard/alerts_orange.csv`
- `artifacts/dashboard/alerts_yellow.csv`
- `artifacts/dashboard/teams_summary.csv`
- `artifacts/dashboard/leagues_summary.csv`
- `artifacts/dashboard/top_teams_risk.csv`
- `artifacts/dashboard/top20_fatigue.csv`
- `artifacts/dashboard/top20_medical_fragility.csv`
- `artifacts/dashboard/dashboard_metrics.json`

## V3 vs Legacy

V3:

- objectif principal: monitoring fatigue via `AthltyQ_Fatigue_Index`;
- données servies depuis des exports statiques;
- aucun chargement de modèles legacy au démarrage;
- aucun feature engineering legacy au chargement de la page;
- endpoints `/api/v3/*` isolés et rapides.

Legacy:

- anciens endpoints de fatigue médicale, similarité et prédiction future;
- dépend de `FatiguePredictor`, `run_feature_engineering` et `SimilarityEngine`;
- peut régénérer `data/processed/features_dataset.csv`;
- désactivé par défaut.

Pour activer explicitement le legacy:

```bash
ENABLE_LEGACY_DASHBOARD=true .venv/bin/uvicorn DASHBOARD.backend:app --host 127.0.0.1 --port 8081
```

Ou:

```bash
make dashboard-legacy
```
