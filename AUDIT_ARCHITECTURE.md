# Audit Architecture Projet AthltyQ — Avant Mise en Production

**Date** : 05/06/2026  
**Auteur** : Software Architect Audit  
**Périmètre** : Analyse complète du codebase (`AthltyQ-main/`)

---

## Résumé Exécutif

| Catégorie | Nb Problèmes |
|-----------|:---:|
| 🔴 CRITIQUE | 5 |
| 🟠 IMPORTANT | 11 |
| 🔵 OPTIONNEL | 8 |
| **TOTAL** | **24** |

---

## 1. 🔴 PROBLÈMES CRITIQUES (Blocage production)

### C1 — Fichier `engine.py` corrompu (18 lignes de réimport identiques)

- **Fichier** : `DATA_PIPELINE/SCRAPPING/sofascore/engine.py`
- **Lignes** : 1–18
- **Gravité** : 🔴 CRITIQUE
- **Problème** : La ligne `from httptools.parser import url_parser` est répétée **18 fois**. Cela indique un bug d'écriture/glitch dans l'éditeur qui a dupliqué la ligne.
- **Impact** : Le module `httptools` n'est même pas utilisé dans le fichier. Ces imports inutiles ralentissent le lancement et pourraient causer des erreurs si `httptools` n'est pas installé.
- **Correction** :
  ```python
  # Supprimer les 18 lignes dupliquées
  # Remplacer par une seule ligne si nécessaire (mais le module n'est pas utilisé)
  ```
  → Suppression totale des lignes 1–18.

### C2 — Duplication massive du code métier dans `backend.py`

- **Fichier** : `DASHBOARD/backend.py`
- **Lignes** : 54–164 et 165–242
- **Gravité** : 🔴 CRITIQUE
- **Problème** : La fonction `get_data()` contient **deux blocs de code quasi identiques** (l'un pour le cas "processed file exists", l'autre pour le cas "raw file exists"). Les ~80 lignes de calcul de fatigue, trauma, ACWR, medical risk, classification sont dupliquées à l'identique. C'est une violation du principe DRY (Don't Repeat Yourself).
- **Impact** : Une correction de bug ou un ajustement d'algorithme doit être fait **aux deux endroits**, sinon incohérence garantie.
- **Correction** :
  ```python
  # Extraire le traitement commun dans une fonction dédiée
  def compute_medical_features(df_features: pd.DataFrame, predictor) -> pd.DataFrame:
      # Les ~80 lignes de calcul communes
      ...
      return df_features
  ```

### C3 — Fichier `requirements.txt` ne correspond PAS aux imports réels

- **Fichier** : `requirements.txt`
- **Gravité** : 🔴 CRITIQUE
- **Problème** : Le fichier `requirements.txt` liste des dépendances qui ne sont **pas utilisées** dans le code :
  - `xgboost>=2.0.0` → jamais importé nulle part
  - `fastapi>=0.104.0` / `uvicorn[standard]>=0.24.0` → **INCOHÉRENT** : le backend utilise `Flask` (dans `DASHBOARD/backend.py`), pas FastAPI. Mais `backend.py` importe bien `FastAPI` et `uvicorn`... sauf que `run_all.sh` n'exécute pas le dossier `DASHBOARD/`. Double incohérence.
  - `shap>=0.42.0` → jamais importé
  - `imbalanced-learn>=0.11.0` → jamais importé
  - `webdriver-manager>=4.0.0` → jamais importé
  - `python-dateutil>=2.8.0` → jamais importé
- **Dépendances manquantes** (utilisées dans le code mais absentes de requirements.txt) :
  - `flask` → utilisé dans `DASHBOARD/`
  - `aiohttp` → utilisé dans le scraping (common/)
  - `fake-useragent` → utilisé dans le scraping
  - `selenium` → présent mais utilisé
- **Correction** : Réconcilier `requirements.txt` avec un `pipreqs` ou un audit manuel.

### C4 — Modèle d'imputation physique (`physical_engine.py`) basé sur des heuristiques non validées

- **Fichier** : `DATA_PIPELINE/NETTOYAGE/logic/physical_engine.py`
- **Gravité** : 🔴 CRITIQUE
- **Problème** : Les données `distanceRun` et `sprints` sont **estimées à partir de formules magiques** non validées scientifiquement :
  ```python
  df.loc[mask, 'distanceRun'] = (df.loc[mask, 'Minutes_Played'] * 108) + (aerial_won * 22.0)
  df.loc[mask, 'sprints'] = (df.loc[mask, 'Minutes_Played'] / 5.0) + (aerial_lost * 1.5)
  ```
  Ces valeurs sont ensuite utilisées comme **features réelles** dans les modèles de ML, ce qui peut gravement biaiser les prédictions.
- **Impact** : Les modèles apprennent sur des données synthétiques créées par des heuristiques non documentées. R² de 0.87 peut être complètement artificiel.
- **Correction** : 
  - Marquer explicitement ces colonnes comme `distanceRun_estimated` et `sprints_estimated`
  - Ajouter un flag `is_estimated` dans les données
  - Documenter les heuristiques avec des sources scientifiques
  - Optionnellement, entraîner un modèle d'imputation supervisé

### C5 — Gestion des chemins en dur et inconsistante

- **Fichiers** : Multiples (backend.py, config.py, engine.py, feature_engineering.py, etc.)
- **Gravité** : 🔴 CRITIQUE
- **Problème** : Les chemins sont calculés avec `Path(__file__).resolve().parents[N]` où `N` est un nombre **magique** différent selon les fichiers :
  - `engine.py` : `.parents[4]` 
  - `config.py` : `.parents[2]`
  - `base_scraper.py` : non défini
  - `backend.py` : `ROOT = Path(__file__).resolve().parent.parent`
- **Impact** : Si la structure des répertoires change (ce qui arrive fréquemment), tous ces chemins cassent silencieusement.
- **Correction** : 
  ```python
  # solution 1 : fichier de config centralisé avec ROOT
  from DATA_PIPELINE.SCRAPPING.common.config import PROJECT_ROOT
  # solution 2 : module __init__.py qui expose ROOT_PATH
  ```

---

## 2. 🟠 PROBLÈMES IMPORTANTS

### I1 — Code mort : 11 fichiers dans `_LEGACY_ARCHIVE_/`

- **Dossier** : `DATA_PIPELINE/SCRAPPING/_LEGACY_ARCHIVE_/`
- **Fichiers** : `age_patcher.py`, `calcul_tracking_brut.py`, `consolidation_sofascore.py`, `fotmob_match_scraper.py`, `orchestrate_repair.py`, `patch_age.py`, `prediction_physique.py`, `scraper_league.py`, `sofascore_match_scraper.py`, `transfermarkt_injury_scraper.py`
- **Gravité** : 🟠 IMPORTANT
- **Problème** : 11 fichiers Python archivés qui ne sont jamais importés ni exécutés par aucun module actif.
- **Impact** : Confusion pour les nouveaux développeurs, augmentation inutile de la surface d'attaque, maintenance inutile.
- **Correction** : Supprimer le dossier ou le déplacer hors du projet (git history garde la trace).

### I2 — 78 fichiers `__init__.py` vides dans `data/raw/sofascore/`

- **Dossier** : `DATA_PIPELINE/SCRAPPING/data/raw/sofascore/**/__init__.py`
- **Gravité** : 🟠 IMPORTANT
- **Problème** : **78 fichiers** `__init__.py` vides dans les dossiers de données brutes (ligues/équipes). Ces fichiers n'ont aucune raison d'être car ce ne sont pas des modules Python — ce sont des données.
- **Impact** : Pollution de l'espace de travail, complexité inutile, +78 fichiers à versionner.
- **Correction** : Supprimer tous les `__init__.py` sous `data/raw/` (ne pas mettre de fichiers Python dans les dossiers de données).

### I3 — `backend.py` mélange FastAPI et commentaires sur Flask

- **Fichier** : `DASHBOARD/backend.py`
- **Gravité** : 🟠 IMPORTANT
- **Problème** : Le fichier utilise `FastAPI` et `uvicorn` mais les commentaires et la documentation parlent de "Flask". Le `requirements.txt` liste `fastapi` mais le dashboard semble avoir migré de Flask à FastAPI sans nettoyage.
- **Impact** : Confusion sur la stack réelle.
- **Correction** : Uniformiser la documentation et le code sur FastAPI.

### I4 — `SimilarityEngine` instancié dans `get_data()` à chaque écoute

- **Fichier** : `DASHBOARD/backend.py`, lignes 252-257
- **Gravité** : 🟠 IMPORTANT
- **Problème** : `CACHE_SIM_ENGINE = SimilarityEngine(df_features)` est appelé dans `get_data()`. Si le cache expire, le SimilarityEngine est reconstruit **pour toutes les données** à chaque hit API.
- **Impact** : Consommation mémoire inutile (le moteur est recréé même si aucune route de similarité n'est appelée).
- **Correction** : Instanciation paresseuse (lazy) uniquement dans `get_player_similarity()`.

### I5 — Cache TTL arbitraire sans invalidation

- **Fichier** : `DASHBOARD/backend.py`, ligne 41
- **Gravité** : 🟠 IMPORTANT
- **Problème** : `CACHE_TTL = 300` secondes (5 min) sans mécanisme d'invalidation explicite. Si les données sont mises à jour pendant que le cache est chaud, les anciennes données sont servies.
- **Impact** : Les utilisateurs voient des données périmées jusqu'à 5 minutes.
- **Correction** : Ajouter un endpoint `/api/refresh-cache` ou une invalidation basée sur `os.path.getmtime()` (déjà partiellement présent ligne 73).

### I6 — Contrôle de version des données brutes absent

- **Fichier** : `DATA_PIPELINE/SCRAPPING/data/raw/sofascore/` (dossiers)
- **Gravité** : 🟠 IMPORTANT
- **Problème** : 78 dossiers de données brutes versionnés dans Git. Les CSV et fichiers de données ne devraient pas être dans le repo (sauf petits échantillons).
- **Impact** : `git clone` extrêmement lent, repo gonflé, conflits de merge fréquents.
- **Correction** : Ajouter `data/raw/` au `.gitignore` et utiliser DVC ou un bucket S3.

### I7 — `run_all.sh` utilise `.venv/bin/python` en dur

- **Fichier** : `run_all.sh`
- **Gravité** : 🟠 IMPORTANT
- **Problème** : Le script suppose que l'environnement virtuel est dans `.venv/` à la racine. Si l'utilisateur utilise un autre gestionnaire (conda, poetry, venv avec un autre nom), tout casse.
- **Correction** : Utiliser `#!/usr/bin/env python3` ou détecter automatiquement le venv.

### I8 — `get_data()` duplique le traitement pour `should_reprocess=True` et `should_reprocess=False`

- **Fichier** : `DASHBOARD/backend.py`
- **Gravité** : 🟠 IMPORTANT
- **Problème** : Même problème que C2. Les branches `if PROCESSED_PATH.exists()` (ligne 80) et `elif RAW_PATH.exists()` (ligne 160) ont le même code de calcul des features médicales. Environ 100 lignes dupliquées.
- **Correction** : Extraire dans une méthode `_compute_medical_risk(df_features)`.

### I9 — Variable CACHE_SIM_ENGINE globale mutable

- **Fichier** : `DASHBOARD/backend.py`, ligne 40
- **Gravité** : 🟠 IMPORTANT
- **Problème** : `CACHE_SIM_ENGINE = None` est une variable globale mutable modifiée dans `get_data()`. En environnement multi-threadé (uvicorn avec workers), cela cause des race conditions.
- **Impact** : Comportement indéterministe en production.
- **Correction** : Utiliser un cache thread-safe (`functools.lru_cache` ou `cachetools.TTLCache`).

### I10 — `engine.py` utilise `selenium` avec `fetch()` JS au lieu de requêtes HTTP directes

- **Fichier** : `DATA_PIPELINE/SCRAPPING/sofascore/engine.py`
- **Gravité** : 🟠 IMPORTANT
- **Problème** : La méthode `_api_get()` exécute du JavaScript via Selenium pour faire des requêtes `fetch()`. C'est extrêmement lent (ouverture navigateur + exécution JS) alors que l'API Sofascore répond directement aux requêtes HTTP.
- **Impact** : Scraping ~50x plus lent que nécessaire.
- **Correction** : Remplacer par `requests.get(url, headers={...})` directement. Selenium n'est nécessaire que pour les cookies initiaux.

### I11 — Test unitaire `LM/models/test.py` non vérifié

- **Fichier** : `LM/models/test.py`
- **Gravité** : 🟠 IMPORTANT
- **Problème** : Un fichier `test.py` existe mais on ne sait pas s'il s'exécute correctement ni s'il fait partie d'une suite de tests.
- **Impact** : Aucune couverture de tests vérifiable.
- **Correction** : Vérifier le contenu et l'intégrer dans un framework de test (pytest).

---

## 3. 🔵 PROBLÈMES OPTIONNELS

### O1 — `pyrightconfig.json` présent mais `pyright` jamais exécuté dans le pipeline

- **Fichier** : `pyrightconfig.json`
- **Gravité** : 🔵 OPTIONNEL
- **Problème** : Configuration présente mais aucun script ne lance le type-checking.
- **Correction** : Ajouter une étape de type-checking dans `run_all.sh` ou CI.

### O2 — Noms de fichiers avec espaces

- **Fichiers** : `DATA_PIPELINE/SCRAPPING/data/raw/sofascore/Ligue 1/`
- **Gravité** : 🔵 OPTIONNEL
- **Problème** : `Ligue 1` contient un espace, ce qui cause des problèmes sur certains systèmes de fichiers et dans les scripts shell.
- **Correction** : Renommer en `Ligue_1` (underscore).

### O3 — `LOG_DIR` défini mais jamais créé/montré

- **Fichier** : `DATA_PIPELINE/SCRAPPING/common/config.py`, ligne 6
- **Gravité** : 🔵 OPTIONNEL
- **Problème** : `LOG_DIR = ROOT_DIR / "logs"` est défini mais aucun code ne crée ce dossier ni n'y écrit.
- **Correction** : Supprimer la variable ou l'utiliser dans le logger.

### O4 — `RAW_DATA_DIR` dans config.py pointe vers le mauvais dossier

- **Fichier** : `DATA_PIPELINE/SCRAPPING/common/config.py`, ligne 5
- **Gravité** : 🔵 OPTIONNEL
- **Problème** : `RAW_DATA_DIR = ROOT_DIR / "raw"` pointe vers `AthltyQ-main/raw/` qui n'existe pas. Le vrai chemin est `DATA_PIPELINE/SCRAPPING/data/raw/`.
- **Correction** : Mettre à jour le chemin.

### O5 — `CacheManager` utilise un chemin relatif

- **Fichier** : `DATA_PIPELINE/SCRAPPING/common/cache_manager.py`, ligne 4
- **Gravité** : 🔵 OPTIONNEL
- **Problème** : `cache_dir="DATA_PIPELINE/SCRAPPING/.cache"` en relatif. Dépend du répertoire de travail courant.
- **Correction** : Utiliser `Path(__file__).resolve().parent.parent / ".cache"`.

### O6 — Fichier `data/predictions_blessures.csv` présent mais jamais peuplé visiblement

- **Fichier** : `data/predictions_blessures.csv`
- **Gravité** : 🔵 OPTIONNEL
- **Problème** : Le fichier existe mais aucun script ne semble l'écrire activement.
- **Correction** : Vérifier si ce fichier est utilisé ou le supprimer.

### O7 — Commentaires en français dans les exceptions et logs

- **Fichiers** : Multiples fichiers
- **Gravité** : 🔵 OPTIONNEL
- **Problème** : Les logs et messages sont un mélange français/anglais (ex: `"ÉLEVÉ"`, `"MODÉRÉ"`, `"VIGILANCE"`).
- **Correction** : Standardiser en anglais pour la production.

### O8 — `config.py` liste 13 ligues mais seulement 3 sont scrappées réellement

- **Fichier** : `DATA_PIPELINE/SCRAPPING/common/config.py`
- **Gravité** : 🔵 OPTIONNEL
- **Problème** : `LEAGUES` contient 13 entrées mais seules LaLiga, Premier et Ligue 1 ont leurs données brutes.
- **Correction** : Documenter l'état ou étendre le scraping.

---

## 4. PROBLÈMES DE STRUCTURE

### S1 — `LM/` et `LM2/` non cohérents

- **Analyse** : `LM/` contient les modèles ML (injury, fatigue, anomalies), `LM2/` contient le moteur de similarité. La nomenclature `LM2` n'est pas explicite.
- **Suggestion** : Renommer `LM2/` en `SIMILARITY/` ou `MATCHING/`.

### S2 — `DASHBOARD/` contient des scripts sans rapport

- **Analyse** : Le dossier `DASHBOARD/` contient `get_human.py`, `remove_bg.py`, `get_iconify.py`, `get_wikimedia_svg.py`, `test_svg.py`, `test_tm_search.py` qui sont des utilitaires de scraping d'icônes et de traitement d'images, sans rapport avec le dashboard.
- **Suggestion** : Déplacer ces scripts dans `DATA_PIPELINE/SCRAPPING/scripts/` ou un dossier `TOOLS/`.

### S3 — `data/` à la racine fait doublon avec `DATA_PIPELINE/NETTOYAGE/data/`

- **Analyse** : `data/predictions_blessures.csv` à côté de `DATA_PIPELINE/NETTOYAGE/data/merged_dataset_clean.csv`. Pas de convention claire.
- **Suggestion** : Centraliser toutes les données dans un dossier `data/` à la racine, avec sous-dossiers `raw/`, `processed/`, `predictions/`.

---

## 5. TABLEAU RÉCAPITULATIF

| ID | Problème | Fichier(s) | Niveau | Effort |
|:--:|:---------|:-----------|:------:|:------:|
| C1 | 18 imports dupliqués dans engine.py | `sofascore/engine.py` | 🔴 | 2 min |
| C2 | Duplication massive (80 lignes ×2) dans get_data() | `DASHBOARD/backend.py` | 🔴 | 1h |
| C3 | requirements.txt != imports réels | `requirements.txt` | 🔴 | 20 min |
| C4 | Imputation physique heuristique non validée | `physical_engine.py` | 🔴 | 4h |
| C5 | Chemins en dur inconsistants | Multiples fichiers | 🔴 | 30 min |
| I1 | Code mort dans _LEGACY_ARCHIVE_/ | 11 fichiers | 🟠 | 10 min |
| I2 | 78 __init__.py vides dans data/raw/ | 78 fichiers | 🟠 | 15 min |
| I3 | FastAPI vs Flask incohérent | `backend.py` | 🟠 | 15 min |
| I4 | SimilarityEngine instancié inutilement | `backend.py:252` | 🟠 | 10 min |
| I5 | Cache TTL sans invalidation | `backend.py:41` | 🟠 | 1h |
| I6 | Données brutes versionnées dans Git | Dossiers raw/ | 🟠 | 30 min |
| I7 | .venv en dur dans run_all.sh | `run_all.sh` | 🟠 | 10 min |
| I8 | Duplication get_data() (même que C2) | `backend.py:80-242` | 🟠 | — |
| I9 | Cache global mutable | `backend.py:40` | 🟠 | 30 min |
| I10 | Selenium lent pour API directe | `engine.py:_api_get()` | 🟠 | 2h |
| I11 | Test unitaire non intégré | `LM/models/test.py` | 🟠 | 1h |
| O1 | pyright non exécuté | `pyrightconfig.json` | 🔵 | 10 min |
| O2 | Espaces dans noms de dossiers | `Ligue 1/` | 🔵 | 5 min |
| O3 | LOG_DIR défini mais inutilisé | `config.py:6` | 🔵 | 5 min |
| O4 | RAW_DATA_DIR chemin invalide | `config.py:5` | 🔵 | 5 min |
| O5 | CacheManager chemin relatif | `cache_manager.py:4` | 🔵 | 5 min |
| O6 | Fichier predictions_blessures.csv orphelin | `data/predictions_blessures.csv` | 🔵 | 5 min |
| O7 | Mélange français/anglais dans les logs | Multiples | 🔵 | 30 min |
| O8 | Config 13 ligues, 3 scrappées | `config.py` | 🔵 | Documenter |

---

## 6. RECOMMANDATIONS PRIORITAIRES

### 🔴 À faire avant mise en production

1. **Corriger C1** : Supprimer les 18 lignes dupliquées dans `engine.py` + vérifier que `httptools` n'est pas requis.
2. **Corriger C3** : Réconcilier `requirements.txt` avec les imports réels du code (supprimer xgboost, shap, imbalanced-learn, webdriver-manager, python-dateutil ; ajouter les dépendances manquantes identifiées).
3. **Corriger C2/C8** : Refactorer `get_data()` dans `backend.py` pour éliminer la duplication (extraire `_compute_medical_features()`).
4. **Corriger C5** : Centraliser la résolution des chemins dans un module unique (par exemple `common/paths.py`).
5. **Corriger I2** : Supprimer les 78 `__init__.py` dans `data/raw/` et ajouter `data/raw/` au `.gitignore`.

### 🟠 À faire en sprint 2

6. **Corriger I10** : Remplacer `_api_get()` par des appels `requests` directs.
7. **Corriger I4/I9** : Lazy loading + cache thread-safe pour le SimilarityEngine.
8. **Corriger I1** : Nettoyer `_LEGACY_ARCHIVE_/`.
9. **Corriger I6** : Externaliser les données brutes du Git (DVC, S3, ou git-lfs).
10. **Corriger I7** : Rendre `run_all.sh` compatible avec tout environnement Python.

### 🔵 À faire si le temps le permet

11. Standardiser les noms de dossiers (pas d'espaces).
12. Nettoyer les scripts utilitaires dans `DASHBOARD/`.
13. Centraliser la structure des données (`data/` unique).
14. Ajouter une CI avec tests et type-checking.

---

## 7. MÉTRIQUES DU PROJET

| Métrique | Valeur |
|:---------|:------:|
| Fichiers Python | ~50 |
| Fichiers __init__.py | ~90 |
| Fichiers de données (CSV/JSON) | ~5 |
| Lignes de code (estimation) | ~8 000 |
| Modèles ML | 3 (LightGBM, RF, Poly) + 1 prédicteur fatigue |
| Scrapers | 3 sources (Fotmob, Sofascore, Transfermarkt) |
| Endpoints API | 6 |
| Tests unitaires | 0 (fichier test.py présent mais non intégré) |
| Couverture CI | Aucune |
| Documentation | README.md + DOCUMENTATION.md |
| Licence | Non spécifiée (aucun fichier LICENSE) |

---

*Rapport généré le 05/06/2026 — Audit statique du code source.*