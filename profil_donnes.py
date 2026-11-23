"""
profil_donnees.py
-----------------
Audit du fichier complet dpe_conso_full.csv (Rhône, 69) AVANT toute modélisation.

Produit 2 petits fichiers faciles à envoyer :
  - profil_dpe_conso.txt        : rapport d'audit (taille, valeurs manquantes, anomalies, modalités...)
  - echantillon_dpe_conso.csv   : 20 000 lignes tirées au hasard (graine fixe) pour vérifier ensemble

Utilisation (dossier du projet, environnement virtuel activé) :
    python profil_donnees.py
    python profil_donnees.py autre_fichier.csv      # pour un autre fichier
"""

import sys

import pandas as pd

FICHIER = sys.argv[1] if len(sys.argv) > 1 else "dpe_conso_full.csv"
TAILLE_ECHANTILLON = 20_000
GRAINE = 42

CIBLE_M2 = "conso_5_usages_par_m2_ef"
CIBLE_TOTAL = "conso_5_usages_ef"
SURFACE = "surface_habitable_logement"

sortie = []


def ecrire(texte=""):
    print(texte)
    sortie.append(str(texte))


def titre(texte):
    ecrire("\n" + "=" * 70 + f"\n{texte}\n" + "=" * 70)


df = pd.read_csv(FICHIER, low_memory=False)

# --------------------------------------------------------------------------
titre("1. TAILLE ET IDENTIFIANTS")
ecrire(f"Lignes : {len(df)} | Colonnes : {df.shape[1]}")
ecrire(f"numero_dpe en double : {df['numero_dpe'].duplicated().sum()}")
ecrire(f"Lignes entièrement identiques : {df.duplicated().sum()}")
ecrire(f"Département (2 premiers chiffres du code postal) : "
       f"{df['code_postal_ban'].astype(str).str[:2].value_counts().head(5).to_dict()}")
ecrire(f"Codes postaux : {df['code_postal_ban'].nunique()} | Communes : {df['nom_commune_ban'].nunique()}")
ecrire(f"Dates d'établissement : {df['date_etablissement_dpe'].min()} -> {df['date_etablissement_dpe'].max()}")

# --------------------------------------------------------------------------
titre("2. VALEURS RENSEIGNEES PAR COLONNE (%)")
ecrire((df.notna().mean() * 100).round(1).sort_values().to_string())

# --------------------------------------------------------------------------
titre("3. TYPES DE BATIMENT ET METHODES DE DPE")
ecrire(df["type_batiment"].value_counts(dropna=False).to_string())
ecrire("")
ecrire(df["methode_application_dpe"].value_counts(dropna=False).to_string())
ecrire("")
ecrire(df["modele_dpe"].value_counts(dropna=False).to_string())

# --------------------------------------------------------------------------
titre("4. CIBLES (tous bâtiments, puis hors immeubles)")
cols = [CIBLE_TOTAL, CIBLE_M2, SURFACE]
ecrire(df[cols].describe(percentiles=[.01, .05, .5, .95, .99]).round(1).to_string())
hors = df[df["type_batiment"] != "immeuble"]
ecrire(f"\nHors immeubles ({len(hors)} lignes) :")
ecrire(hors[cols].describe(percentiles=[.01, .05, .5, .95, .99]).round(1).to_string())

# --------------------------------------------------------------------------
titre("5. ANOMALIES (hors immeubles)")
ecrire(f"Surface manquante           : {hors[SURFACE].isna().sum()}")
ecrire(f"Surface < 9 m2              : {(hors[SURFACE] < 9).sum()}")
ecrire(f"Surface > 300 m2            : {(hors[SURFACE] > 300).sum()}")
ecrire(f"Conso <= 0                  : {(hors[CIBLE_TOTAL] <= 0).sum()}")
ecrire(f"Conso/m2 < 15               : {(hors[CIBLE_M2] < 15).sum()}")
ecrire(f"Conso/m2 > 600              : {(hors[CIBLE_M2] > 600).sum()}")
ecrire(f"Hauteur sous plafond <2 ou >4 : "
       f"{((hors['hauteur_sous_plafond'] < 2) | (hors['hauteur_sous_plafond'] > 4)).sum()}")
ecart = ((hors[CIBLE_M2] * hors[SURFACE] - hors[CIBLE_TOTAL]).abs() / hors[CIBLE_TOTAL])
ecrire(f"Incohérence conso_ef vs conso/m2 x surface (>10%) : {(ecart > 0.10).sum()}")

# --------------------------------------------------------------------------
titre("6. MODALITES DES VARIABLES CATEGORIELLES (hors immeubles)")
for col in hors.select_dtypes(include="object").columns:
    if col in ("numero_dpe", "adresse_ban", "date_etablissement_dpe", "nom_commune_ban", "code_postal_ban"):
        continue
    ecrire(f"\n--- {col} ({hors[col].nunique()} modalités, {hors[col].isna().sum()} manquants)")
    ecrire(hors[col].value_counts(dropna=False).head(12).to_string())

# --------------------------------------------------------------------------
titre("7. CONSOMMATION MEDIANE PAR ETIQUETTE DPE (hors immeubles)")
ecrire(hors.groupby("etiquette_dpe")[[CIBLE_TOTAL, CIBLE_M2]].agg(["median", "count"]).round(0).to_string())

# --------------------------------------------------------------------------
titre("8. VARIABLES NUMERIQUES : CORRELATION AVEC LA CIBLE (hors immeubles)")
num = hors.select_dtypes(include="number").drop(columns=["code_postal_ban", "code_insee_ban"], errors="ignore")
ecrire(num.corr()[CIBLE_M2].drop(CIBLE_M2).round(2).sort_values().to_string())

# --------------------------------------------------------------------------
with open("profil_dpe_conso.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(sortie))

n = min(TAILLE_ECHANTILLON, len(df))
df.sample(n=n, random_state=GRAINE).to_csv("echantillon_dpe_conso.csv", index=False)

print("\n" + "-" * 70)
print("Fichiers créés (à m'envoyer) :")
print("  - profil_dpe_conso.txt")
print(f"  - echantillon_dpe_conso.csv ({n} lignes au hasard)")