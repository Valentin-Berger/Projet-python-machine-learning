"""
amelioration.py
---------------
Compare plusieurs idées d'amélioration du modèle de consommation, TOUTES évaluées avec le même
découpage par adresse que modele_consommation.py. Rien n'est sauvegardé : c'est une expérience.

    python amelioration.py                 # 200 000 lignes (quelques minutes)
    python amelioration.py --tout          # toutes les lignes (plus long)

Sortie : tableau des scores + resultats_amelioration.txt
"""

import argparse
import time

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from config_variables import (CIBLE, GROUPE, VARIABLES_CATEGORIELLES, VARIABLES_NUMERIQUES)

parser = argparse.ArgumentParser()
parser.add_argument("fichier", nargs="?", default="dpe_conso_clean.csv")
parser.add_argument("--tout", action="store_true")
args = parser.parse_args()

df = pd.read_csv(args.fichier, low_memory=False)
if not args.tout:
    # on échantillonne des ADRESSES entières pour garder les immeubles complets
    adresses = df[GROUPE].fillna(df["numero_dpe"]).drop_duplicates().sample(frac=1, random_state=0)
    garder = set(adresses.iloc[: int(len(adresses) * 200_000 / len(df))])
    df = df[df[GROUPE].fillna(df["numero_dpe"]).isin(garder)]
groupes = df[GROUPE].fillna(df["numero_dpe"])
y = df[CIBLE]
idx_tr, idx_te = next(GroupShuffleSplit(1, test_size=0.2, random_state=42).split(df, y, groupes))
print(f"{len(df)} lignes | train {len(idx_tr)} | test {len(idx_te)}")


def pipeline(num, cat, **params_hgb):
    prep = ColumnTransformer([
        ("num", SimpleImputer(strategy="median"), num),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="inconnu")),
                          ("oh", OneHotEncoder(handle_unknown="infrequent_if_exist",
                                               min_frequency=0.005, sparse_output=False))]), cat)])
    parametres = dict(max_iter=300, learning_rate=0.1, max_leaf_nodes=63, random_state=42)
    parametres.update(params_hgb)
    return Pipeline([("prep", prep), ("modele", HistGradientBoostingRegressor(**parametres))])


def evaluer(nom, modele, num, cat, log=False):
    debut = time.time()
    if log:
        modele = TransformedTargetRegressor(modele, func=np.log1p, inverse_func=np.expm1)
    X = df[num + cat]
    modele.fit(X.iloc[idx_tr], y.iloc[idx_tr])
    pred = modele.predict(X.iloc[idx_te])
    vrai = y.iloc[idx_te]
    r = {"MAE": mean_absolute_error(vrai, pred), "RMSE": root_mean_squared_error(vrai, pred),
         "R2": r2_score(vrai, pred), "temps (s)": time.time() - debut}
    print(f"  {nom:<58s} R2 {r['R2']:.3f}  RMSE {r['RMSE']:.1f}  MAE {r['MAE']:.1f}")
    return r


NUM, CAT = VARIABLES_NUMERIQUES, VARIABLES_CATEGORIELLES
resultats = {}
print("\nEXPÉRIENCES")
resultats["0. Référence (modèle actuel)"] = evaluer("0. Référence (modèle actuel)", pipeline(NUM, CAT), NUM, CAT)
resultats["1. Cible en logarithme"] = evaluer("1. Cible en logarithme", pipeline(NUM, CAT), NUM, CAT, log=True)

reglages = {"2a. Plus d'itérations, pas plus petit": dict(max_iter=800, learning_rate=0.05),
            "2b. + feuilles plus petites + régularisation": dict(max_iter=800, learning_rate=0.05,
                                                                 max_leaf_nodes=31, min_samples_leaf=50,
                                                                 l2_regularization=1.0),
            "2c. Arbres plus profonds": dict(max_iter=600, learning_rate=0.05, max_leaf_nodes=127,
                                             min_samples_leaf=30, l2_regularization=1.0)}
for nom, p in reglages.items():
    resultats[nom] = evaluer(nom, pipeline(NUM, CAT, **p), NUM, CAT)

resultats["3. + commune (connue de l'utilisateur)"] = evaluer(
    "3. + commune (connue de l'utilisateur)", pipeline(NUM, CAT + ["code_insee_ban"]), NUM, CAT + ["code_insee_ban"])
COORD = ["coordonnee_cartographique_x_ban", "coordonnee_cartographique_y_ban"]
resultats["4. + coordonnées (position exacte)"] = evaluer(
    "4. + coordonnées (position exacte)", pipeline(NUM + COORD, CAT), NUM + COORD, CAT)
resultats["X. + étiquette DPE (TRICHE, pour la démonstration)"] = evaluer(
    "X. + étiquette DPE (TRICHE, pour la démonstration)", pipeline(NUM, CAT + ["etiquette_dpe"]), NUM, CAT + ["etiquette_dpe"])

tableau = pd.DataFrame(resultats).T.round(3)
print("\n" + tableau.to_string())
with open("resultats_amelioration.txt", "w", encoding="utf-8") as f:
    f.write(tableau.to_string())