# AthlytIQ — Sports Analytics & Machine Learning

AthlytIQ explore l'utilisation des données pour suivre la fatigue et les facteurs de risque liés à la charge d'entraînement dans le football. Il s'agit d'un projet expérimental de data science, et non d'un outil de diagnostic médical.

## Projet

- Collecte, nettoyage et structuration des données de joueurs.
- Construction de caractéristiques de charge, récupération, intensité et fragilité.
- Calcul d'un indice de fatigue et contrôles de qualité des données.
- API FastAPI et dashboard de visualisation pour explorer les indicateurs par joueur, équipe et championnat.

La V3 s'appuie sur des exports préparés par le pipeline, avec une séparation des anciens modèles et du moteur de fatigue actuel.

## Démarrage

```bash
make install
make fatigue
make dashboard-exports
make dashboard
```

Dashboard : http://127.0.0.1:8081

`make test-v3` vérifie la compilation et les endpoints de la V3.

## Architecture

- `DATA_PIPELINE/` : préparation des données.
- `fatigue_engine/` : features, normalisation, scoring, validation et exports.
- `DASHBOARD/` : backend et interface.
- `artifacts/` : résultats générés.

Pour plus de détails, voir [README V3](README_V3.md) et [documentation V3](DOCUMENTATION_V3.md).
