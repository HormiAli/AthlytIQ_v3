# AthltyQ V3 - Documentation Technique Finale

## 1. Vision Du Projet

AthltyQ V3 est une plateforme de sports analytics orientée football professionnel. La nouvelle version recentre le projet autour d'un objectif principal: la détection, le suivi et l'aide à l'interprétation de la fatigue des joueurs.

La vision V3 repose sur quatre briques fonctionnelles:

- **Fatigue Engine**: module principal d'AthltyQ V3. Il calcule un indice composite explicable, `AthltyQ_Fatigue_Index`, à partir de dimensions sportives, calendaires, intensité et fragilité médicale.
- **Injury Engine**: module secondaire. Le risque de blessure reste utile, mais il n'est plus le coeur de la plateforme tant que les cibles blessure et fatigue ne sont pas entièrement validées cliniquement.
- **Dashboard Monitoring**: interface de pilotage opérationnel permettant de suivre les joueurs, équipes, ligues et alertes fatigue.
- **Similarity Engine**: module futur ou à refactoriser. Il pourra être conservé comme brique de scouting, mais doit être isolé de la logique fatigue V3 et modernisé.

AthltyQ V3 n'est donc plus un simple modèle prédictif isolé. C'est une architecture de monitoring explicable, construite pour être auditée, maintenue et améliorée progressivement.

## 2. Pourquoi Le Projet A Changé D'Approche

Les versions précédentes reposaient sur des modèles supervisés de fatigue et de blessure. Les audits ont montré plusieurs limites importantes.

### 2.1 Limites Des Anciens Modèles Fatigue

Les anciens modèles supervisés de fatigue étaient fragiles car la cible utilisée ne représentait pas une vraie mesure physiologique de fatigue. Une cible supervisée fiable nécessiterait idéalement des données comme:

- RPE joueur ou staff;
- HRV;
- qualité et durée du sommeil;
- données GPS complètes;
- charge externe réelle;
- marqueurs neuromusculaires;
- tests de récupération;
- disponibilité médicale validée.

En l'absence de ces données, entraîner un modèle supervisé de fatigue risquait de produire un score statistiquement séduisant mais scientifiquement faible.

### 2.2 Absence De Cible Physiologique Directe

La fatigue n'est pas directement observable dans les données actuellement disponibles. Les datasets du projet contiennent des proxys utiles, mais pas une vérité terrain clinique.

Utiliser une cible artificielle aurait créé un risque majeur:

- apprendre une règle construite par le développeur plutôt qu'un phénomène réel;
- surestimer les performances du modèle;
- produire un dashboard trompeur;
- mélanger fatigue, performance, blessure et charge sans validation scientifique.

### 2.3 Choix D'Un Indice Composite Explicable

AthltyQ V3 adopte donc une approche par indice composite. Cette approche est plus adaptée au niveau actuel des données car elle:

- reste explicable métier;
- sépare les dimensions de fatigue;
- évite de prétendre prédire une vérité physiologique absente;
- permet un audit score par score;
- peut être calibrée par ligue, poste ou équipe;
- prépare une future transition vers du Machine Learning supervisé si de vraies cibles deviennent disponibles.

Le `AthltyQ_Fatigue_Index` est donc un indicateur de monitoring, pas une mesure médicale directe.

## 3. Architecture V3

L'architecture V3 isole le nouveau moteur fatigue du legacy afin d'éviter les recalculs non maîtrisés, les chargements de modèles anciens et les effets de bord au démarrage du dashboard.

### 3.1 Structure Principale

```text
fatigue_engine/
├── config.py
├── pipeline.py
├── features/
├── normalization/
├── scoring/
├── validation/
└── reporting/

artifacts/
├── datasets/
│   └── dataset_fatigue_v3.csv
└── dashboard/
    ├── latest_players.csv
    ├── alerts_red.csv
    ├── alerts_orange.csv
    ├── alerts_yellow.csv
    ├── teams_summary.csv
    ├── leagues_summary.csv
    ├── top_teams_risk.csv
    ├── top20_fatigue.csv
    ├── top20_medical_fragility.csv
    └── dashboard_metrics.json

DASHBOARD/
├── backend.py
└── index.html

Makefile
README_V3.md
DOCUMENTATION_V3.md
```

### 3.2 Responsabilités

`fatigue_engine/` contient la logique métier V3:

- construction des features fatigue;
- normalisation;
- scoring;
- validation;
- export dataset et dashboard.

`artifacts/dashboard/` contient les fichiers prêts à être servis au dashboard. Le backend V3 ne recalcule pas les scores à la volée.

`DASHBOARD/backend.py` expose les endpoints `/api/v3/*` et lit uniquement les exports dashboard pour la V3.

`Makefile` standardise les commandes d'exploitation du projet.

Le legacy est isolé. Les anciens endpoints peuvent rester disponibles, mais ils sont désactivés par défaut et ne doivent plus être déclenchés au lancement normal d'AthltyQ V3.

## 4. Fatigue Engine

Le Fatigue Engine calcule un indice final sur 100 à partir de quatre sous-scores.

### 4.1 Charge_Score

Le `Charge_Score` mesure l'accumulation de charge récente. Il s'appuie sur des variables telles que les minutes jouées, les moyennes glissantes et la charge récente.

Objectif métier:

- détecter les joueurs fortement sollicités;
- identifier les accumulations de minutes;
- repérer les profils exposés à une surcharge de volume.

### 4.2 Recovery_Score

Le `Recovery_Score` mesure la contrainte liée à la récupération et au calendrier.

Il utilise notamment:

- jours de repos avant le match;
- jours de repos avant le prochain match;
- densité récente du calendrier;
- enchaînement des matchs.

Objectif métier:

- signaler les joueurs avec faible récupération;
- anticiper les situations de calendrier défavorable;
- aider à la rotation avant les séquences denses.

### 4.3 Intensity_Score

Le `Intensity_Score` mesure l'exposition à l'intensité récente.

Il peut utiliser:

- intensité par minute;
- sprints;
- distance par minute;
- actions défensives ou haute intensité;
- indicateurs roulants sur les derniers matchs.

Objectif métier:

- distinguer une forte charge passive d'une forte charge intense;
- repérer les joueurs exposés à des efforts répétés;
- contextualiser la fatigue au-delà du simple nombre de minutes.

### 4.4 Medical_Fragility_Score

Le `Medical_Fragility_Score` mesure la fragilité médicale historique.

Il s'appuie sur l'historique de blessures disponible, notamment:

- nombre de blessures passées;
- blessures récentes;
- jours depuis dernière blessure;
- jours d'absence cumulés;
- blessures musculaires;
- récidives par catégorie.

Objectif métier:

- contextualiser la fatigue selon l'historique individuel;
- identifier les profils médicalement sensibles;
- renforcer la prudence sur les joueurs à antécédents récents.

### 4.5 AthltyQ_Fatigue_Index

Le `AthltyQ_Fatigue_Index` agrège les quatre dimensions précédentes dans un score final sur 100.

Il est conçu comme un indicateur de monitoring explicable. Il ne doit pas être interprété comme une mesure physiologique directe.

## 5. Formule Officielle

La formule officielle validée pour AthltyQ V3 est:

```text
AthltyQ_Fatigue_Index =
0.30 * Charge_Score
+ 0.30 * Recovery_Score
+ 0.25 * Intensity_Score
+ 0.15 * Medical_Fragility_Score
```

Justification des pondérations:

- **Charge 30%**: la charge de jeu récente est un facteur central de fatigue.
- **Recovery 30%**: la récupération est aussi importante que la charge brute.
- **Intensity 25%**: l'intensité permet de distinguer les minutes réellement coûteuses.
- **Medical Fragility 15%**: l'historique médical module le niveau d'alerte sans dominer le score.

Cette pondération donne un poids majeur aux facteurs sportifs et calendaires, tout en conservant une correction médicale individualisée.

## 6. Interprétation Métier

Les niveaux d'alerte du dashboard sont basés sur des percentiles calculés sur la distribution du `AthltyQ_Fatigue_Index`.

```text
P75 = yellow
P90 = orange
P95 = red
```

### normal

Niveau standard. Le joueur n'appartient pas aux segments les plus exposés de la distribution actuelle.

Interprétation:

- charge et récupération globalement acceptables;
- pas d'alerte prioritaire;
- suivi standard.

### yellow

Vigilance. Le joueur dépasse le P75 de la distribution.

Interprétation:

- fatigue supérieure à la majorité du groupe;
- joueur à surveiller;
- rotation ou adaptation possible selon contexte.

### orange

High fatigue. Le joueur dépasse le P90.

Interprétation:

- fatigue élevée;
- risque opérationnel accru;
- recommandation de revue staff;
- attention particulière au prochain match ou entraînement.

### red

Critical fatigue. Le joueur dépasse le P95.

Interprétation:

- exposition parmi les plus fortes du dataset;
- priorité de monitoring;
- décision staff recommandée;
- possible réduction de charge ou rotation.

Les seuils percentiles sont préférés aux seuils fixes car le score V3 reste compressé et dépend de la distribution des données disponibles.

## 7. Pipeline Complet

Le pipeline AthltyQ V3 suit une logique batch claire.

```text
DATA_PIPELINE/NETTOYAGE/data/dataset_v2_injury.csv
    -> fatigue_engine.pipeline
    -> artifacts/datasets/dataset_fatigue_v3.csv
    -> fatigue_engine.reporting.build_dashboard_exports
    -> artifacts/dashboard/
    -> API /api/v3/*
    -> dashboard monitoring
```

### 7.1 Entrée

```text
DATA_PIPELINE/NETTOYAGE/data/dataset_v2_injury.csv
```

Ce fichier sert d'entrée principale pour construire les features de fatigue.

### 7.2 Dataset V3

```text
artifacts/datasets/dataset_fatigue_v3.csv
```

Ce dataset contient les features V3, les sous-scores et le `AthltyQ_Fatigue_Index`.

### 7.3 Exports Dashboard

```text
artifacts/dashboard/
```

Ces exports sont optimisés pour l'API et l'interface. Ils évitent de recalculer les scores dans le dashboard.

### 7.4 API V3

Les endpoints `/api/v3/*` lisent uniquement les fichiers de `artifacts/dashboard/`.

### 7.5 Dashboard

Le dashboard affiche:

- métriques globales;
- alertes fatigue;
- joueurs les plus exposés;
- équipes à risque;
- résumés par ligue.

## 8. Endpoints V3

Les endpoints V3 sont:

```text
GET /api/v3/metrics
GET /api/v3/players/latest
GET /api/v3/alerts/red
GET /api/v3/alerts/orange
GET /api/v3/alerts/yellow
GET /api/v3/teams/summary
GET /api/v3/leagues/summary
GET /api/v3/teams/risk
```

### /api/v3/metrics

Retourne les indicateurs globaux:

- nombre de joueurs;
- nombre d'équipes;
- nombre de ligues;
- nombre d'alertes red, orange, yellow;
- score fatigue moyen global;
- nombre d'équipes et ligues fiables.

### /api/v3/players/latest

Retourne la dernière observation exploitable de chaque joueur.

### /api/v3/alerts/red

Retourne les joueurs en alerte critique.

### /api/v3/alerts/orange

Retourne les joueurs en fatigue élevée.

### /api/v3/alerts/yellow

Retourne les joueurs en vigilance.

### /api/v3/teams/summary

Retourne les agrégats par équipe:

- nombre de joueurs;
- nombre de scores valides;
- score moyen;
- taux d'alerte;
- fiabilité du résumé.

### /api/v3/leagues/summary

Retourne les agrégats par ligue.

### /api/v3/teams/risk

Retourne uniquement les équipes fiables, triées par taux d'alerte puis score de fatigue moyen.

## 9. Commandes Make

AthltyQ V3 se lance sans `run_all.sh`. Les commandes officielles sont centralisées dans le `Makefile`.

### make install

Installe les dépendances dans `.venv` si possible.

```bash
make install
```

### make fatigue

Construit le dataset Fatigue V3.

```bash
make fatigue
```

Équivalent:

```bash
.venv/bin/python -m fatigue_engine.pipeline
```

### make dashboard-exports

Génère les fichiers dashboard dans `artifacts/dashboard/`.

```bash
make dashboard-exports
```

Équivalent:

```bash
.venv/bin/python -m fatigue_engine.reporting.build_dashboard_exports
```

### make dashboard

Lance le dashboard V3 sans legacy.

```bash
make dashboard
```

Équivalent:

```bash
ENABLE_LEGACY_DASHBOARD=false .venv/bin/uvicorn DASHBOARD.backend:app --host 127.0.0.1 --port 8081
```

### make dashboard-legacy

Lance le dashboard avec legacy activé explicitement.

```bash
make dashboard-legacy
```

Équivalent:

```bash
ENABLE_LEGACY_DASHBOARD=true .venv/bin/uvicorn DASHBOARD.backend:app --host 127.0.0.1 --port 8081
```

### make test-v3

Compile les modules V3, lance un serveur temporaire et teste les endpoints V3.

```bash
make test-v3
```

### make clean-cache

Nettoie les caches Python.

```bash
make clean-cache
```

## 10. Modèles ML

AthltyQ V3 distingue clairement le moteur fatigue explicable des anciens modèles ML.

### 10.1 Anciens Modèles Fatigue

Les anciens modèles fatigue supervisés doivent être considérés comme archivés. Ils ne doivent plus être utilisés comme source principale du dashboard V3.

Raison:

- cible fatigue insuffisamment validée;
- risque de data leakage ou d'apprentissage d'une règle artificielle;
- absence de vraie vérité terrain physiologique.

### 10.2 Injury V2

Le modèle Injury V2 est conservé comme module secondaire. Il peut être utile pour analyser la relation entre fatigue, fragilité médicale et blessures futures.

À terme, le `AthltyQ_Fatigue_Index` pourra devenir une feature d'entrée du modèle blessure.

### 10.3 Deep Learning

Aucun vrai modèle Deep Learning robuste n'est actuellement entraîné pour AthltyQ V3.

Le Deep Learning pourra être envisagé plus tard si le projet dispose de vraies séquences temporelles:

- séries match par match fiables;
- données GPS;
- données physiologiques;
- données d'entraînement;
- disponibilité médicale;
- labels validés par staff ou capteurs.

Sans ces données, un modèle Deep Learning serait plus complexe mais pas nécessairement plus scientifique.

## 11. Limites Actuelles

AthltyQ V3 est exploitable comme moteur de monitoring, mais plusieurs limites doivent rester explicites.

### 11.1 Indice Composite

Le `AthltyQ_Fatigue_Index` est un indice composite. Il ne mesure pas directement la fatigue physiologique.

Il estime une exposition au risque de fatigue à partir de proxys disponibles.

### 11.2 Données Physiologiques Absentes

Le projet ne dispose pas encore de données complètes telles que:

- RPE;
- HRV;
- sommeil;
- GPS complet;
- charge d'entraînement;
- données neuromusculaires.

Ces absences limitent la capacité du système à valider scientifiquement une fatigue réelle.

### 11.3 Positions Incomplètes

Après mapping, 236 joueurs restent encore sans position fiable.

Cela limite:

- la normalisation par poste;
- l'interprétation des scores;
- la comparaison entre profils physiques différents.

### 11.4 Dépendance À La Qualité Des Sources

Le score dépend fortement de la qualité des données Transfermarkt, SofaScore et des datasets nettoyés.

Les erreurs possibles incluent:

- noms de joueurs incohérents;
- homonymes;
- dates manquantes;
- blessures ouvertes;
- postes absents;
- valeurs sportives approximatives ou incomplètes.

### 11.5 Calibration

Les seuils `yellow`, `orange` et `red` sont basés sur des percentiles. Ils sont adaptés à la distribution actuelle, mais devront être recalibrés si:

- le périmètre de ligues change;
- le nombre de joueurs augmente fortement;
- les sources de données évoluent;
- de vraies données physiologiques sont intégrées.

## 12. Prochaines Évolutions

Les prochaines étapes recommandées sont:

### 12.1 Refactor Similarity Engine

Isoler complètement le Similarity Engine du legacy dashboard et le transformer en module indépendant.

Objectifs:

- API propre;
- dépendances claires;
- scoring explicable;
- compatibilité avec les données V3.

### 12.2 Intégrer Fatigue Index Dans Injury V2

Utiliser `AthltyQ_Fatigue_Index` et ses sous-scores comme features dans le modèle de blessure.

Objectif:

- tester si la fatigue composite améliore la prédiction des blessures futures;
- analyser les interactions entre charge, récupération et fragilité médicale.

### 12.3 Améliorer Les Positions

Renforcer le mapping des postes via:

- Transfermarkt;
- SofaScore;
- sources club;
- référentiels joueurs;
- règles de résolution des homonymes.

Objectif:

- passer à une couverture proche de 100%;
- permettre une normalisation par poste;
- améliorer la comparaison entre profils.

### 12.4 Ajouter Des Tests Pytest

Créer une suite de tests automatisés:

- tests unitaires sur les features;
- tests sur les bornes des scores;
- tests anti-leakage;
- tests endpoints V3;
- tests de non-régression sur les exports dashboard.

### 12.5 Ajouter Docker

Créer une image Docker pour standardiser:

- environnement Python;
- lancement dashboard;
- pipeline V3;
- tests;
- reproductibilité.

### 12.6 Ajouter PostgreSQL

À moyen terme, remplacer ou compléter les exports CSV par une base PostgreSQL.

Objectifs:

- historiser les scores;
- servir le dashboard plus efficacement;
- faciliter les filtres;
- préparer une architecture production.

### 12.7 Intégrer De Vraies Données Physiologiques

L'évolution la plus importante serait l'intégration de données physiologiques réelles:

- RPE;
- HRV;
- sommeil;
- GPS;
- charge d'entraînement;
- wellness questionnaires.

Avec ces données, AthltyQ pourrait évoluer vers:

- un modèle supervisé de fatigue;
- une calibration individualisée;
- une validation scientifique plus forte;
- des alertes plus proches de la réalité terrain.

## 13. Conclusion

AthltyQ V3 marque une transition importante: le projet passe d'une logique de modèles supervisés fragiles à une architecture explicable de monitoring fatigue.

Le coeur du système est désormais le `AthltyQ_Fatigue_Index`, un indice composite construit à partir de la charge, de la récupération, de l'intensité et de la fragilité médicale.

Cette approche est plus honnête scientifiquement, plus robuste opérationnellement et plus adaptée aux données actuellement disponibles. Elle prépare aussi le terrain pour de futures évolutions Machine Learning, à condition d'intégrer des cibles et données physiologiques réellement exploitables.
