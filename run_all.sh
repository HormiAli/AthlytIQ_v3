#!/bin/bash

# Configuration du chemin Python pour éviter les erreurs de module
export PYTHONPATH=$PYTHONPATH:.

# ==========================================================
# 🚀 ATHLYTIQ ENTERPRISE - PIPELINE COMPLET (v2.0)
# ==========================================================

echo "----------------------------------------------------------"
echo " 🏁 DÉMARRAGE DU PIPELINE AUTOMATISÉ"
echo "----------------------------------------------------------"

# 1. SCRAPPING SOFASCORE (Auto-détection des manques)
echo "[1/10] Mise à jour des données SofaScore (Bypass Cloudflare activé)..."
.venv/bin/python DATA_PIPELINE/SCRAPPING/main.py --mode auto

# 2. SCRAPPING TRANSFERMARKT (Blessures)
echo "[2/10] Mise à jour des données Transfermarkt..."
.venv/bin/python DATA_PIPELINE/SCRAPPING/main.py --source 2

# 3. NETTOYAGE ET CONSOLIDATION
echo "[3/10] Nettoyage et fusion des données (Master Dataset)..."
.venv/bin/python DATA_PIPELINE/NETTOYAGE/scripts/data_cleaner.py

# 4. RÉCONCILIATION ET AUDIT DE SANTÉ
echo "[4/10] Audit de santé du dataset..."
.venv/bin/python DATA_PIPELINE/MAINTENANCE/reconciler.py

# 5. DATASET V2 BLESSURES (Target réelle Transfermarkt)
echo "[5/10] Génération du Dataset V2 blessures (Target_Injury_Next_30D)..."
.venv/bin/python DATA_PIPELINE/NETTOYAGE/scripts/build_dataset_v2.py

# 6. FEATURE ENGINEERING (Indicateurs IA)
echo "[6/10] Génération des indicateurs de fatigue et risques..."
.venv/bin/python LM/models/feature_engineering.py

# 7. MODÈLE BLESSURE V2
echo "[7/10] Entraînement du modèle blessure V2..."
.venv/bin/python LM/models/injury_predictor.py > reports/training_injury_v2.txt 2>&1

# 8. PRÉPARATION DU BENCHMARK IA (Player-wise split 80/20)
echo "[8/10] Définition de la règle Train/Test stricte..."
.venv/bin/python LM/models/benchmark/setup_data.py

# 9. ENTRAÎNEMENT DES 3 MODÈLES (Ordre optimisé : RF en dernier car plus lent)
echo "[9/10] Entraînement des algorithmes fatigue (Poly, LGBM, RF)..."
.venv/bin/python LM/models/benchmark/Polynomial_Regression/train_poly.py > reports/training_poly.txt 2>&1
.venv/bin/python LM/models/benchmark/LightGBM/train_lgbm.py > reports/training_lgbm.txt 2>&1
.venv/bin/python LM/models/benchmark/Random_Forest/train_rf.py > reports/training_rf.txt 2>&1

# 10. TEST DE PERFORMANCE ET COMPARAISON (Sur les 20% isolés)
echo "[10/10] Évaluation stricte et génération des graphiques comparatifs..."
.venv/bin/python LM/models/benchmark/generate_visuals.py

echo "----------------------------------------------------------"
echo " ✅ PIPELINE ET BENCHMARK TERMINÉS AVEC SUCCÈS !"
echo " 📈 Les graphiques d'analyse sont dans LM/models/benchmark/plots/"
echo " 🖥️  Le Dashboard est maintenant à jour et prêt à l'emploi avec les 3 IA."
echo "----------------------------------------------------------"
