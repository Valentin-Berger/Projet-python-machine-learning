"""
modele_consommation.py
----------------------
Entraîne et compare des modèles de régression pour prédire la consommation (kWh/m2/an)
à partir de dpe_conso_clean.csv (produit par nettoyage_conso.py).

    python modele_consommation.py                # données complètes
    python modele_consommation.py --rapide       # 80 000 lignes, pour tester vite

Sorties :
    models/modele_consommation.joblib   pipeline complet (prétraitement + modèle), ré-entraîné sur toutes les données
    resultats_modeles.txt               tableau de scores + importance des variables (pour le rapport)
"""

import argparse
import os
import time

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from config_variables import (CIBLE, GROUPE, VARIABLES_CATEGORIELLES,
                              VARIABLES_MODELE, VARIABLES_NUMERIQUES)

SURFACE = "surface_habitable_logement"
GRAINE = 42

parser = argparse.ArgumentParser()
parser.add_argument("fichier", nargs="?", default="dpe_conso_clean.csv")
parser.add_argument("--rapide", action="store_true", help="échantillon de 80 000 lignes")
args = parser.parse_args()

sortie = []


def noter(texte=""):
    print(texte)
    sortie.append(str(texte))


# --------------------------------------------------------------------------
# 1. DONNÉES
# --------------------------------------------------------------------------
df = pd.read_csv(args.fichier, low_memory=False)
if args.rapide:
    df = df.sample(80_000, random_state=GRAINE)
# Une ligne sans adresse forme son propre groupe (sinon elles seraient toutes regroupées ensemble).
groupes = df[GROUPE].fillna(df["numero_dpe"])
X, y = df[VARIABLES_MODELE], df[CIBLE]
noter(f"Données : {len(df)} lignes, {len(VARIABLES_MODELE)} variables, {groupes.nunique()} adresses distinctes")

# --------------------------------------------------------------------------
# 2. DÉCOUPAGE TRAIN / TEST PAR ADRESSE
# --------------------------------------------------------------------------
# Un immeuble entier va soit en train, soit en test : jamais les deux.
decoupe = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=GRAINE)
idx_train, idx_test = next(decoupe.split(X, y, groupes))
X_train, X_test = X.iloc[idx_train], X.iloc[idx_test]
y_train, y_test = y.iloc[idx_train], y.iloc[idx_test]
noter(f"Train : {len(X_train)} lignes | Test : {len(X_test)} lignes (adresses jamais vues à l'entraînement)")


# --------------------------------------------------------------------------
# 3. PRÉTRAITEMENT (calculé sur le TRAIN seulement, car dans le Pipeline)
# --------------------------------------------------------------------------
def prétraitement(avec_echelle):
    etapes_num = [("imputation_mediane", SimpleImputer(strategy="median"))]
    if avec_echelle:                       # nécessaire pour Ridge, inutile pour les arbres
        etapes_num.append(("echelle", StandardScaler()))
    numerique = Pipeline(etapes_num)
    categoriel = Pipeline([
        ("imputation_inconnu", SimpleImputer(strategy="constant", fill_value="inconnu")),
        # modalités vues sur < 0,5 % des lignes regroupées en "autre" ; inconnues en production -> "autre"
        ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=0.005,
                                 sparse_output=False)),
    ])
    return ColumnTransformer([("num", numerique, VARIABLES_NUMERIQUES),
                              ("cat", categoriel, VARIABLES_CATEGORIELLES)])


def construire(nom):
    if nom == "Baseline (médiane)":
        return Pipeline([("prep", prétraitement(False)), ("modele", DummyRegressor(strategy="median"))])
    if nom == "Ridge":
        return Pipeline([("prep", prétraitement(True)), ("modele", Ridge(alpha=1.0))])
    if nom == "RandomForest":
        return Pipeline([("prep", prétraitement(False)),
                         ("modele", RandomForestRegressor(n_estimators=100, min_samples_leaf=5,
                                                          max_samples=0.3, n_jobs=-1,
                                                          random_state=GRAINE))])
    if nom == "HistGradientBoosting":
        return Pipeline([("prep", prétraitement(False)),
                         ("modele", HistGradientBoostingRegressor(
            # réglages retenus après comparaison (amelioration.py, essai 2b)
            max_iter=800, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=50,
            l2_regularization=1.0, random_state=GRAINE))])


def scores(modele, X_t, y_t):
    pred = modele.predict(X_t)
    total_vrai = y_t * X_t[SURFACE]
    total_pred = pred * X_t[SURFACE].fillna(X_t[SURFACE].median())
    return {"MAE (kWh/m2)": mean_absolute_error(y_t, pred),
            "RMSE (kWh/m2)": root_mean_squared_error(y_t, pred),
            "R2": r2_score(y_t, pred),
            "MAE total (kWh/an)": mean_absolute_error(total_vrai, total_pred)}


# --------------------------------------------------------------------------
# 4. COMPARAISON DES MODÈLES
# --------------------------------------------------------------------------
noter("\nRÉSULTATS SUR LE JEU DE TEST (adresses jamais vues)")
resultats, modeles = {}, {}
for nom in ["Baseline (médiane)", "Ridge", "RandomForest", "HistGradientBoosting"]:
    debut = time.time()
    modele = construire(nom).fit(X_train, y_train)
    resultats[nom] = scores(modele, X_test, y_test)
    modeles[nom] = modele
    print(f"  {nom} entraîné en {time.time() - debut:.0f} s")
tableau = pd.DataFrame(resultats).T.round(2)
noter(tableau.to_string())

meilleur = tableau["RMSE (kWh/m2)"].idxmin()
noter(f"\nMeilleur modèle (RMSE le plus bas) : {meilleur}")

# --------------------------------------------------------------------------
# 5. PREUVE DE LA FUITE ENTRE VOISINS : même modèle avec un découpage ALÉATOIRE
# --------------------------------------------------------------------------
Xa_tr, Xa_te, ya_tr, ya_te = train_test_split(X, y, test_size=0.2, random_state=GRAINE)
alea = construire(meilleur).fit(Xa_tr, ya_tr)
s_alea = scores(alea, Xa_te, ya_te)
noter(f"\nContrôle : {meilleur} avec découpage ALÉATOIRE -> RMSE {s_alea['RMSE (kWh/m2)']:.1f}, "
      f"R2 {s_alea['R2']:.3f}")
noter(f"           avec découpage PAR ADRESSE (honnête) -> RMSE {resultats[meilleur]['RMSE (kWh/m2)']:.1f}, "
      f"R2 {resultats[meilleur]['R2']:.3f}")
noter("           L'écart mesure combien un découpage aléatoire gonflerait artificiellement le score.")

# --------------------------------------------------------------------------
# 6. IMPORTANCE DES VARIABLES (permutation sur le test : indépendante du type de modèle)
# --------------------------------------------------------------------------
echantillon = X_test.sample(min(5000, len(X_test)), random_state=GRAINE)
imp = permutation_importance(modeles[meilleur], echantillon, y_test.loc[echantillon.index],
                             scoring="neg_root_mean_squared_error", n_repeats=3,
                             random_state=GRAINE, n_jobs=-1)
importance = pd.Series(imp.importances_mean, index=VARIABLES_MODELE).sort_values(ascending=False)
noter("\nIMPORTANCE DES VARIABLES (hausse de l'erreur RMSE en kWh/m2 quand on mélange la variable)")
noter(importance.round(2).to_string())

# --------------------------------------------------------------------------
# 7. SAUVEGARDE : le meilleur modèle est ré-entraîné sur TOUTES les données
# --------------------------------------------------------------------------
final = construire(meilleur).fit(X, y)
os.makedirs("models", exist_ok=True)
joblib.dump(final, "models/modele_consommation.joblib")
noter("\nModèle sauvegardé : models/modele_consommation.joblib")

# Petit fichier d'options pour l'application : listes de choix des formulaires, bornes, erreur typique.
# Évite de charger le gros CSV (147 Mo) au démarrage de l'appli déployée.
options = {
    "categories": {c: sorted(df[c].dropna().astype(str).unique().tolist()) for c in VARIABLES_CATEGORIELLES},
    "numeriques": {c: {"min": float(df[c].quantile(0.01)), "max": float(df[c].quantile(0.99)),
                       "mediane": float(df[c].median())} for c in VARIABLES_NUMERIQUES},
    "mae_m2": float(resultats[meilleur]["MAE (kWh/m2)"]),
    "r2": float(resultats[meilleur]["R2"]),
    "mediane_m2_par_type": df.groupby("type_batiment")[CIBLE].median().round(0).to_dict(),
    "modele": meilleur,
}
with open("models/options_consommation.json", "w", encoding="utf-8") as f:
    json.dump(options, f, ensure_ascii=False, indent=1)
noter("Options de l'application : models/options_consommation.json")
noter(f"Variables attendues en entrée : {VARIABLES_MODELE}")

with open("resultats_modeles.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(sortie))