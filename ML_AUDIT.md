# Audit Machine Learning — AthltyQ Sports Analytics

**Date** : 05/06/2026  
**Rôle** : Data Scientist Senior — Sports Analytics  
**Périmètre** : Chaîne ML complète (feature engineering → modèles → évaluation → production)

---

## Résumé Exécutif

| Catégorie | Nb Problèmes |
|-----------|:---:|
| 🔴 DATA LEAKAGE | 3 |
| 🔴 DATA QUALITY | 4 |
| 🟠 OVERFITTING | 3 |
| 🟠 FEATURES & CORRÉLATIONS | 4 |
| 🔵 MÉTHODOLOGIE & REPRODUCTIBILITÉ | 4 |
| **TOTAL** | **18** |

---

## 1. 🔴 DATA LEAKAGE (Fuite d'information du futur vers le passé)

### L1 — `Target_Fatigue` construite avec des features post-match (fuite massive)

- **Fichier** : `LM/models/feature_engineering.py` — fonction `creer_target_fatigue()` (lignes 448-511)
- **Gravité** : 🔴 **DATA LEAKAGE CRITIQUE**
- **Impact métier** : Le R² de 0.87 annoncé est **artificiellement gonflé**. Le modèle apprend à prédire la fatigue en utilisant des informations du match actuel, ce qui ne serait pas disponible en production.

**Analyse détaillée** :

```python
# Ligne 462 : Score d'effort basé sur Minutes_Played du match T
score_effort = (df['Minutes_Played'] / 90) * 35

# Ligne 488 : Drop réel (Rating_MA15 - Rating) — Rating est du match T
drop_reel = (df['Rating_MA15'] - df['Rating']).clip(0, 3)  # ← FUITE

# Ligne 493 : Fatigue réelle du match T mélangée dans la target
df['Fatigue_Reelle_Match_T'] = (score_effort + score_rendement_reel + ...)
# Ligne 503 : Target calquée sur cette fatigue réelle
df['Target_Fatigue'] = df.groupby('Nom')['Fatigue_Realisee'].shift(-1)
```

**Problème** : `Minutes_Played`, `Rating`, `Goals`, `Assists` du **match T** sont utilisés pour calculer `Target_Fatigue` du match T+1. En production, ces valeurs ne sont pas connues avant le match.

- **Correction** : 
  - `Target_Fatigue` doit être basée uniquement sur les **features disponibles AVANT le match**.
  - La "vérité terrain" devrait venir de données externes (blessures réelles, charge d'entraînement, GPS).
  - Séparer strictement les features pré-match (shift(-1)) de la cible.

### L2 — `Medical_Risk_Score` utilisé comme feature alors qu'il contient la cible

- **Fichier** : `LM/models/injury_predictor.py` — ligne 58-63
- **Gravité** : 🔴 **DATA LEAKAGE**
- **Impact métier** : Le `Medical_Risk_Score` est calculé à partir de `Fatigue_IA`, `Trauma_Index`, `ACWR` qui sont eux-mêmes des **outputs des modèles**. L'utiliser comme feature pour prédire `Target_Injury_Occurred` crée une **circularité** parfaite.

```python
FATIGUE_FEATURES = [
    'ACWR', 'Fatigue_Index', 'Congestion_Risk', 'Trauma_Index',
    'Medical_Risk_Score',  # ← CALCULÉ À PARTIR DES SORTIES MODÈLES
    ...
]
```

Et ligne 142 :
```python
df[target] = (df['Medical_Risk_Score'] > 0.55).astype(int)
# La cible est DIRECTEMENT dérivée d'une feature !
```

- **Correction** : Supprimer `Medical_Risk_Score` des features d'entrée. La cible `Target_Injury_Occurred` doit venir de l'**historique réel des blessures** (Transfermarkt) et non du score composite.

### L3 — `Form_Score_Lag1` créé après `Form_Score` dans le même pipeline

- **Fichier** : `LM/models/feature_engineering.py` — ligne 597
- **Gravité** : 🔴 **DATA LEAKAGE**
- **Impact métier** : `Form_Score_Lag1 = df.groupby('Nom')['Form_Score'].shift(1)` est censé être la forme du match précédent. Mais `Form_Score` utilise `Rating`, `Goals`, `Assists` du match T (ligne 437), et le lag est appliqué **après** le calcul. Si le calcul de `Form_Score` utilise des données du même match, le lag n'est plus "propre".

```python
df['Form_Score'] = (
    poids_df['rating'] * df.get('Sub_Rating', 0.5) +  # ← Sub_Rating = rating du match T
    ...
) * 100
```

- **Correction** : Vérifier que `Sub_Rating` et `Sub_*` sont bien des colonnes pré-match. Si non, les calculer à partir des **moyennes glissantes** (MA15) et non des valeurs du match courant.

---

## 2. 🔴 QUALITÉ DES DONNÉES & VARIABLES SYNTHÉTIQUES

### Q1 — Imputation physique heuristique non validée

- **Fichier** : `DATA_PIPELINE/NETTOYAGE/logic/physical_engine.py`
- **Gravité** : 🔴 **CRITIQUE**
- **Impact métier** : 60-80% des valeurs de `distanceRun` et `sprints` sont **générées par des formules linéaires** non validées scientifiquement.

```python
df.loc[mask, 'distanceRun'] = (Minutes_Played * 108) + (aerial_won * 22.0)
# Un joueur qui joue 90 min → distanceRun = 9720m (9.7 km) en moyenne
# Mais un défenseur central peut courir 10.5 km, un attaquant 9 km
# La formule ignore complètement le poste
```

Ces valeurs synthétiques sont ensuite utilisées comme **features dans les modèles ML**, ce qui signifie que le R² de 0.87 pourrait être un artefact de cette imputation.

- **Correction** :
  - Ajouter le flag `distanceRun_estimated` / `sprints_estimated` dans le dataset
  - Exclure ces colonnes des modèles de production ou les marquer avec une confiance réduite
  - Étalonner les formules par **poste** (un défenseur ≠ un attaquant en distance)
  - Idéalement : utiliser des données GPS réelles ou un modèle d'imputation supervisé avec validation

### Q2 — 212 features pour 26 472 lignes (ratio 1:125)

- **Fichier** : `LM/models/benchmark/data_meta.json`
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** : Avec 212 features et 26K lignes, le ratio est correct (125 échantillons par feature). MAIS beaucoup de ces features sont **redondantes** (rolling windows de mêmes colonnes à différentes tailles).

**Analyse** : Pour chaque colonne de base, le feature engineering crée :
- `{col}_MA3`, `{col}_MA5`, `{col}_MA10`, `{col}_MA15` (4 features)
- `{col}_STD3`, `{col}_STD5`, `{col}_STD10`, `{col}_STD15` (4 features)
- `{col}_Trend` (1 feature)

Soit 9 features dérivées par colonne de base. Pour ~20 colonnes de base, ça donne ~180 features dérivées.

- **Correction** : 
  - Utiliser une **sélection de features** (RFECV, Lasso, SHAP-based)
  - Réduire le nombre de fenêtres : garder MA3, MA10, MA15 (supprimer MA5 qui est redondant avec MA3/MA10)
  - Utiliser PCA ou Autoencoder pour compresser les features redondantes

### Q3 — `Target_Injury_Occurred` est une variable créée artificiellement (pas de vérité terrain réelle)

- **Fichier** : `LM/models/injury_predictor.py`, ligne 142
- **Gravité** : 🔴 **CRITIQUE**
- **Impact métier** : La variable cible pour la prédiction de blessure n'existe pas dans les données réelles. Elle est **créée par seuillage** :

```python
df[target] = (df['Medical_Risk_Score'] > 0.55).astype(int)
```

Le modèle entraîné sur cette cible apprend donc à **reproduire son propre score médical**. C'est un **cercle vicieux** qui n'a aucune valeur prédictive réelle.

- **Correction** :
  - Utiliser les blessures **réelles** de Transfermarkt (`Current_Injury`, `Injury_Type`)
  - Si les données sont insuffisantes, utiliser un modèle de **régression** (prédire le score de risque) plutôt qu'une classification binaire artificielle
  - Ajouter une **période de validation** où on vérifie si les prédictions correspondent aux blessures futures réelles

### Q4 — Valeurs manquantes imputées à 0 systématiquement

- **Fichiers** : Multiples (`fatigue_predictor.py:61`, `train_lgbm.py:63`, `setup_data.py:75`, `engine.py:168`)
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** : Imputer à 0 des features manquantes (ex: `Expected_Goals`, `Pass_Accuracy`) introduit un **biais systématique** : un joueur avec des données manquantes aura les mêmes features qu'un joueur qui a vraiment 0 tirs.

- **Correction** :
  - Imputer par la **médiane du joueur** (meilleur que la médiane globale)
  - Imputer par la **moyenne du poste** (un défenseur ≠ un attaquant pour les Expected Goals)
  - Ajouter un flag `{col}_was_missing` pour que le modèle puisse apprendre quand une valeur a été estimée

---

## 3. 🟠 OVERFITTING & ÉVALUATION

### O1 — R² Train (0.95+) vs R² Test (0.87) : écart de 0.08

- **Fichier** : `LM/models/benchmark/LightGBM/metrics.json` (à vérifier)
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** : Écart de 8% entre train et test. Si on ajoute les problèmes de data leakage (L1, L2, L3), le **vrai R² en production est probablement < 0.60**.

**Analyse de l'overfitting potentiel** :

1. **Early stopping** présent (train_lgbm.py:195) — ✅ bonne pratique
2. **CV 5-fold** — ✅ bonne pratique
3. **Split par joueur** (pas par match) — ✅ excellente pratique
4. **MAIS** : 212 features = beaucoup de bruit. Les features redondantes (MA3, MA5, MA10, MA15 fortement corrélées) augmentent le risque d'overfitting.

- **Correction** :
  - Réduire le nombre de features (voir Q2)
  - Augmenter la régularisation L1/L2 (LightGBM)
  - Vérifier que l'overfitting mesuré persiste après correction des data leakages

### O2 — Modèles de benchmark (Polynomial Regression) inadaptés à 212 features

- **Fichier** : `LM/models/benchmark/Polynomial_Regression/train_poly.py`
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** : La régression polynomiale avec degré 2 sur 212 features génère **~22 500 termes d'interaction**. C'est mathématiquement instable et impossible à interpréter. Le modèle est soit en underfitting sévère (si régularisé) soit en overfitting total (si non régularisé).

- **Correction** : Remplacer par **ElasticNet** ou **Ridge** (régression linéaire régularisée) qui sont plus adaptés aux données à haute dimension.

### O3 — `AnomalyDetector` contamination adaptative instable

- **Fichier** : `LM/models/anomaly_detector.py`, ligne 83
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** : La contamination est calculée comme `min(0.1, max(0.02, form_std / 200))`. Si `form_std = 15` (normal), contamination = 7.5%. Si `form_std = 5` (tous les joueurs similaires), contamination = 2.5%. Ce mécanisme est **instable** et dépend de la variance de l'échantillon.

- **Correction** : Fixer la contamination à une valeur unique (0.05 = 5%) et la valider sur un jeu de validation. Ou utiliser un **seuil absolu** sur le score de décision.

---

## 4. 🟠 FEATURES & CORRÉLATIONS SUSPECTES

### F1 — `Possession_Security` dépend de `Pass_Accuracy` et `Rating` en fallback

- **Fichier** : `LM/models/feature_engineering.py`, lignes 149-151
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** : Quand `Possession_Lost` n'existe pas (ce qui est fréquent), `Possession_Security` est calculée comme :

```python
df['Possession_Security'] = (df['Pass_Accuracy'] * 0.85) + (df.get('Rating', 7) * 1.2)
```

Cette formule crée une **corrélation artificielle** entre `Possession_Security`, `Pass_Accuracy` et `Rating`. Les modèles vont capter cette redondance.

- **Correction** : 
  - Soit supprimer `Possession_Security` si les données sources sont trop souvent manquantes
  - Soit l'imputer par la **médiane du joueur** (pas par Rating)

### F2 — `Goal_Efficiency` et `Assist_Efficiency` identiques à `Goals` et `Assists`

- **Fichier** : `LM/models/feature_engineering.py`, lignes 127-129
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** :

```python
df['Goal_Efficiency'] = df['Goals']       # = Goals
df['Assist_Efficiency'] = df['Assists']    # = Assists
```

Ces colonnes sont des **copies exactes**. Aucune "efficacité" n'est calculée. Cela crée une **collinéarité parfaite** qui fausse l'importance des features et les coefficients (pour la régression polynomiale).

- **Correction** : 
  - Soit calculer `Goals/Shots_On_Target` comme vraie efficacité
  - Soit supprimer ces colonnes redondantes

### F3 — `Shots_Accuracy` et `Pass_Accuracy` corrélées à `Total_Shots`/`Total_Passes`

- **Fichier** : `LM/models/feature_engineering.py`, lignes 118-138
- **Gravité** : 🟡 **MOYEN**
- **Impact métier** : `Shots_Accuracy = Shots_On_Target / Total_Shots`. Un joueur avec 1 tir cadré sur 1 tir = 100%. Un joueur avec 5 tirs cadrés sur 10 = 50%. Les joueurs avec peu de tirs ont des métriques extrêmes. Le modèle peut apprendre à confondre "peu de tirs" avec "efficacité parfaite".

- **Correction** : Ajouter un **seuil minimum** (min_samples=3) ou utiliser un **Bayesian Average** pour les faibles échantillons.

### F4 — `Week_*` et `Month_*` features : potentiel de fuite calendaire

- **Fichier** : Non visible dans les fichiers analysés, mais 212 features suggèrent des features temporelles complexes.
- **Gravité** : 🟡 **MOYEN**
- **Impact métier** : Si des features `Week_1` ... `Week_52` ou `Month_1` ... `Month_12` sont incluses (via `Season_Momentum`), elles peuvent créer un **déséquilibre temporel** : les données de test (joueurs aléatoires) peuvent avoir des distributions de mois différentes du train.

- **Correction** : Vérifier que le split par joueur préserve la distribution temporelle. Sinon, ajouter un split temporel (80% premières dates, 20% dernières dates).

---

## 5. DÉSÉQUILIBRE DES CLASSES

### C1 — `Target_Injury_Occurred` : déséquilibre probable

- **Fichier** : `LM/models/injury_predictor.py`
- **Gravité** : 🟡 **MOYEN**
- **Impact métier** : La cible artificielle `(Medical_Risk_Score > 0.55)` crée un **déséquilibre contrôlé** (environ 15-20% de positifs selon la distribution du Medical_Risk_Score). Mais les blessures réelles sont bien plus rares (< 5% des matchs).

- **Correction** :
  - Utiliser les blessures **réelles** (pas le seuillage artificiel)
  - Appliquer **SMOTE** ou **class_weight='balanced'** pour gérer le vrai déséquilibre
  - Utiliser la **précision/rappel** comme métrique (pas l'accuracy)

---

## 6. MÉTHODOLOGIE & REPRODUCTIBILITÉ

### R1 — `random_state=42` partout mais pas de seed numpy globale

- **Fichiers** : Tous les fichiers de modèles
- **Gravité** : 🔵 **OPTIONNEL**
- **Détail** : Chaque modèle utilise `random_state=42` individuellement, mais il n'y a pas de `np.random.seed(42)` global. Si les modèles sont exécutés dans un ordre différent, les résultats peuvent varier.

- **Correction** : Ajouter en début de `train.py` :
  ```python
  import random
  random.seed(42)
  np.random.seed(42)
  ```

### R2 — Pas de versioning des données ni des modèles

- **Fichiers** : Tous
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** : Impossible de reproduire exactement un résultat passé. Si les données sont mises à jour (scraping), les prédictions changent sans traçabilité.

- **Correction** :
  - Ajouter un hash du dataset dans les métadonnées (`data_hash`)
  - Versionner les modèles avec **MLflow** ou **DVC**
  - Sauvegarder la config complète du pipeline dans les `metrics.json`

### R3 — Pas de séparation train/validation/test (seulement train/test)

- **Fichier** : `LM/models/benchmark/LightGBM/train_lgbm.py`
- **Gravité** : 🟠 **IMPORTANT**
- **Impact métier** : L'early stopping utilise 15% du train comme validation (ligne 183), mais le **test set** (20% des joueurs) sert à la fois pour l'évaluation finale ET pour guider l'arrêt de l'entraînement. Cela fausse la mesure finale.

- **Correction** :
  - Split : **60% train / 15% validation / 25% test**
  - L'early stopping se fait sur la validation
  - Le test n'est utilisé **qu'une seule fois** pour le rapport final

### R4 — Les modèles de benchmark (`train_rf.py`, `train_poly.py`) ne sont pas audités ici

- **Gravité** : 🔵 **OPTIONNEL**
- **Détail** : Seul `train_lgbm.py` a été audité en détail. Les fichiers `train_rf.py` et `train_poly.py` existent mais n'ont pas été analysés dans cet audit.

- **Correction** : Audit complet des 3 fichiers de benchmark.

---

## 7. TABLEAU RÉCAPITULATIF

| ID | Problème | Fichier | Niveau | Effort | Impact R² |
|:--:|:---------|:--------|:------:|:------:|:---------:|
| L1 | Target_Fatigue utilise des features post-match (fuite) | `feature_engineering.py:462-493` | 🔴 | 4h | **-0.20 à -0.30** |
| L2 | Medical_Risk_Score utilisé dans ses propres features | `injury_predictor.py:58-142` | 🔴 | 2h | Modèle invalide |
| L3 | Form_Score_Lag1 contaminé par le match courant | `feature_engineering.py:597` | 🔴 | 1h | -0.05 à -0.10 |
| Q1 | distanceRun/sprints générés par heuristiques non validées | `physical_engine.py:44-53` | 🔴 | 4h | -0.10 à -0.20 |
| Q2 | 212 features redondantes (rolling windows) | `benchmark/data_meta.json` | 🟠 | 2h | -0.02 à -0.05 |
| Q3 | Target_Injury_Occurred = seuillage artificiel | `injury_predictor.py:142` | 🔴 | 3h | Modèle invalide |
| Q4 | NaN imputés à 0 systématiquement | Multiples | 🟠 | 1h | -0.02 à -0.05 |
| O1 | Overfitting R² Train vs Test = 0.08 | `train_lgbm.py:222-227` | 🟠 | 2h | -0.03 à -0.08 |
| O2 | Polynomial Regression = 22K termes pour 212 features | `benchmark/Polynomial_Regression/` | 🟠 | 1h | Modèle instable |
| O3 | Contamination adaptative instable (AnomalyDetector) | `anomaly_detector.py:83` | 🟠 | 30min | Faible |
| F1 | Possession_Security = copie de Pass_Accuracy + Rating | `feature_engineering.py:149-151` | 🟠 | 30min | -0.01 |
| F2 | Goal_Efficiency = Goals (copie exacte) | `feature_engineering.py:127-129` | 🟠 | 15min | Collinéarité |
| F3 | Shots_Accuracy biaisée pour faibles échantillons | `feature_engineering.py:118-121` | 🟡 | 30min | -0.01 |
| F4 | Features temporelles potentiellement déséquilibrées | Multiples | 🟡 | 1h | -0.01 |
| C1 | Target_Injury_Occurred déséquilibrée | `injury_predictor.py` | 🟡 | 1h | Modèle invalide |
| R1 | Pas de seed numpy globale | Multiples | 🔵 | 5min | Faible |
| R2 | Pas de versioning données/modèles | Général | 🟠 | 4h | Reproductibilité |
| R3 | Pas de split validation (early stopping sur test) | `train_lgbm.py:183` | 🟠 | 1h | -0.02 |

---

## 8. IMPACT SUR LES MÉTRIQUES ANNONCÉES

### R² de 0.87 (LightGBM) — Estimation du vrai R² en production

| Facteur | Impact estimé sur R² |
|:--------|:-------------------:|
| R² annoncé (benchmark) | **0.87** |
| Data leakage L1 (features post-match) | -0.20 à -0.30 |
| Data leakage L2 (Medical_Risk_Score circulaire) | -0.05 à -0.10 |
| Data leakage L3 (Form_Score_Lag1) | -0.05 à -0.10 |
| Imputation heuristique Q1 (distanceRun/sprints) | -0.10 à -0.20 |
| **R² réaliste estimé** | **0.30 à 0.50** |

**Conclusion** : Le vrai pouvoir prédictif du modèle est probablement entre **0.30 et 0.50 R²**, ce qui reste significatif pour un problème de prédiction de fatigue sportive, mais bien inférieur au 0.87 annoncé.

---

## 9. RECOMMANDATIONS PRIORITAIRES (ROADMAP)

### Phase 1 — Blocage (avant toute mise en production, 1-2 semaines)

| # | Action | Fichiers |
|:-:|:-------|:---------|
| 1 | **Corriger le data leakage L1** : refaire `creer_target_fatigue()` sans utiliser Rating, Minutes_Played, Goals, Assists du match T | `feature_engineering.py` |
| 2 | **Corriger L2** : Supprimer `Medical_Risk_Score` des features. Utiliser les blessures réelles Transfermarkt comme cible | `injury_predictor.py` |
| 3 | **Corriger Q1** : Marquer `distanceRun` et `sprints` comme estimées, ne pas les utiliser dans les modèles de prod | `physical_engine.py` |
| 4 | **Corriger Q3** : Remplacer la cible artificielle par les blessures réelles ou passer en régression | `injury_predictor.py` |

### Phase 2 — Optimisation (2-3 semaines)

| # | Action | Fichiers |
|:-:|:-------|:---------|
| 5 | Réduire les features de 212 à ~60 (garder MA3, MA10, supprimer MA5, MA15 redondants) | `feature_engineering.py` |
| 6 | Imputer NaN par médiane joueur + flag was_missing | Multiples |
| 7 | Split 60/15/25 (train/validation/test) avec le test utilisé 1 seule fois | `setup_data.py` |
| 8 | Ajouter early stopping sur validation set (pas sur train) | `train_lgbm.py` |

### Phase 3 — Monitoring & Reproductibilité (1-2 semaines)

| # | Action |
|:-:|:-------|
| 9 | Versionner les données avec hash + DVC/MLflow |
| 10 | Ajouter des tests unitaires pour chaque étape du pipeline (pytest) |
| 11 | Ajouter une CI avec entraînement nightly et monitoring des métriques |
| 12 | Mettre en place un dashboard de suivi des performances des modèles en production |

---

## 10. MÉTRIQUES CLÉS DU DATASET ML

| Métrique | Valeur | Commentaire |
|:---------|:------:|:------------|
| Lignes totales | 26 472 | Correct pour du ML |
| Features | 212 | Trop élevé (beaucoup de redondance) |
| Joueurs uniques | 2 282 | Bonne diversité |
| Target_Fatigue moyenne | 42.27 / 100 | Distribution centrée, OK |
| Target_Fatigue std | 18.47 | Bonne variance |
| Target_Fatigue min | 7.78 | Pas de valeurs aberrantes |
| Target_Fatigue max | 100.0 | Plafonné artificiellement |
| Ratio train/test | 80/20 (joueurs) | ✅ Excellente pratique |
| Cross-validation | 5-fold ✅ | Bonne pratique |
| Early stopping | Oui ✅ | Bonne pratique |
| SHAP values | Oui ✅ | Bonne pratique |
| **Vraies blessures réelles** | **Non ❌** | Cible artificielle |
| **Données GPS réelles** | **Non ❌** | Imputation heuristique |
| **Tests unitaires** | **Non ❌** | Aucune couverture |
| **Versioning des runs** | **Non ❌** | Pas de MLflow/DVC |

---

## 11. NOTE MÉTHODOLOGIQUE

L'audit révèle que AthltyQ a mis en place une **architecture ML solide** : split joueur (✅), early stopping (✅), CV 5-fold (✅), SHAP (✅). Les problèmes identifiés concernent principalement :

1. **La cible** : construite artificiellement plutôt que basée sur des données terrain réelles
2. **Les features synthétiques** : les données physiques (distance, sprints) sont estimées par des formules heuristiques
3. **La circularité** : certaines features sont des outputs de modèles utilisés comme inputs

Ces problèmes sont **corrigeables** et ne remettent pas en cause la validité de l'approche. Un R² réaliste de **0.30-0.50** reste un résultat solide pour la prédiction de fatigue sportive, comparable aux benchmarks académiques sur ce type de données.

La priorité absolue est de :
1. **Valider la cible** avec des données externes (blessures réelles, charges GPS)
2. **Corriger les leakages** pour avoir une mesure fiable du vrai R²
3. **Documenter les limites** des données synthétiques dans les rapports

---

*Rapport généré le 05/06/2026 — Audit de la chaîne ML par Data Scientist Senior.*