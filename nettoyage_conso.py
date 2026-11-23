"""
nettoyage_conso.py
------------------
Nettoyage RÉPÉTABLE de dpe_conso_full.csv (Rhône) avant la modélisation.

Principe d'ingénieur ML : ici on ne fait QUE des règles déterministes, valables quelles que soient
les données (filtres de plausibilité, regroupements de libellés, valeurs « non applicable »).
Tout ce qui se CALCULE sur les données (médiane, valeur la plus fréquente...) est fait plus tard,
DANS le pipeline d'entraînement, sur la partie train uniquement. Sinon le modèle « voit » le test
et les scores sont trop beaux (fuite de données).

Utilisation :
    python nettoyage_conso.py                       # lit dpe_conso_full.csv
    python nettoyage_conso.py echantillon_dpe_conso.csv

Sorties :
    dpe_conso_clean.csv        : données propres, prêtes pour l'entraînement
    journal_nettoyage.txt      : combien de lignes retirées à chaque étape et pourquoi
"""

import sys

import numpy as np
import pandas as pd

from config_variables import CIBLE, CIBLE_TOTALE, VARIABLES_MODELE

FICHIER_ENTREE = sys.argv[1] if len(sys.argv) > 1 else "dpe_conso_full.csv"
FICHIER_SORTIE = "dpe_conso_clean.csv"
FICHIER_JOURNAL = "journal_nettoyage.txt"

SURFACE = "surface_habitable_logement"
journal = []


def noter(texte=""):
    print(texte)
    journal.append(str(texte))


def filtrer(df, masque_a_garder, raison):
    """Garde les lignes où masque_a_garder est vrai et note combien ont été retirées."""
    avant = len(df)
    df = df[masque_a_garder].copy()
    retirees = avant - len(df)
    noter(f"- {raison:<62s} retirées : {retirees:>8d} ({retirees / TOTAL_INITIAL:6.2%} du total) | reste {len(df)}")
    return df


# --------------------------------------------------------------------------
# 0. LECTURE
# --------------------------------------------------------------------------
df = pd.read_csv(FICHIER_ENTREE, low_memory=False)
TOTAL_INITIAL = len(df)
noter(f"NETTOYAGE de {FICHIER_ENTREE} : {TOTAL_INITIAL} lignes, {df.shape[1]} colonnes\n")
noter("ÉTAPE 1 - Filtres sur le périmètre et la plausibilité")

# --------------------------------------------------------------------------
# 1. PÉRIMÈTRE : on garde ce que l'application sait estimer (un logement, méthode 3CL)
# --------------------------------------------------------------------------
# Un DPE "immeuble" donne la consommation de TOUT l'immeuble (jusqu'à 700 000 kWh) et n'a pas de surface
# de logement : ce n'est pas un logement.
df = filtrer(df, df["type_batiment"].isin(["maison", "appartement"]),
             "Immeubles entiers (conso de tout le bâtiment)")

# Méthode RT2012 : autre mode de calcul que les autres DPE (9 lignes seulement).
df = filtrer(df, ~df["methode_application_dpe"].str.contains("RT2012", na=False),
             "DPE issus d'une étude RT2012 (autre méthode de calcul)")

# --------------------------------------------------------------------------
# 2. VALEURS MANQUANTES SUR LA CIBLE ET LA SURFACE : on ne peut pas inventer la cible
# --------------------------------------------------------------------------
df = filtrer(df, df[CIBLE].notna() & df[CIBLE_TOTALE].notna(), "Cible (consommation) manquante")
df = filtrer(df, df[SURFACE].notna(), "Surface manquante")

# --------------------------------------------------------------------------
# 3. PLAUSIBILITÉ : seuils fondés sur la physique du bâtiment et vérifiés par l'audit
# --------------------------------------------------------------------------
# Surface : un appartement < 9 m2 ou > 250 m2, une maison < 15 m2 ou > 400 m2, sont presque toujours
# des erreurs de saisie (l'audit montre des surfaces jusqu'à 3 330 m2).
est_maison = df["type_batiment"] == "maison"
surface_ok = np.where(est_maison, df[SURFACE].between(15, 400), df[SURFACE].between(9, 250))
df = filtrer(df, surface_ok, "Surface invraisemblable (appart. 9-250 m2, maison 15-400 m2)")

# Consommation au m2 : < 15 kWh/m2/an est physiquement irréaliste ; > 600 correspond à des erreurs
# (l'audit montre jusqu'à 3,8 millions de kWh/m2/an).
df = filtrer(df, df[CIBLE].between(15, 600), "Consommation/m2 hors de [15 ; 600] kWh/m2/an")

# Cohérence interne : consommation totale = consommation/m2 x surface (tolérance 10 %).
ecart = (df[CIBLE] * df[SURFACE] - df[CIBLE_TOTALE]).abs() / df[CIBLE_TOTALE]
df = filtrer(df, ecart <= 0.10, "Incohérence conso totale vs conso/m2 x surface (> 10 %)")

noter(f"\nÉTAPE 1 terminée : {len(df)} lignes conservées sur {TOTAL_INITIAL} ({len(df) / TOTAL_INITIAL:.1%})")

# --------------------------------------------------------------------------
# 4. VALEURS ABERRANTES QUI NE JUSTIFIENT PAS DE SUPPRIMER LA LIGNE -> mises à vide
# --------------------------------------------------------------------------
noter("\nÉTAPE 2 - Valeurs mises à vide (la ligne est gardée)")
hauteur_aberrante = ~df["hauteur_sous_plafond"].between(2.0, 4.0) & df["hauteur_sous_plafond"].notna()
noter(f"- hauteur_sous_plafond hors [2 ; 4] m mise à vide : {int(hauteur_aberrante.sum())} valeurs "
      f"(max observé : {df['hauteur_sous_plafond'].max():.0f} m). Sera remplacée par la MÉDIANE dans le pipeline.")
df.loc[hauteur_aberrante, "hauteur_sous_plafond"] = np.nan

# --------------------------------------------------------------------------
# 5. MANQUANTS "STRUCTURELS" : l'absence a un SENS, on le code au lieu de l'inventer
# --------------------------------------------------------------------------
noter("\nÉTAPE 3 - Manquants dont l'absence a un sens")
for col in ["type_installation_chauffage", "type_installation_ecs"]:
    maisons_vides = int((df[col].isna() & (df["type_batiment"] == "maison")).sum())
    autres_vides = int((df[col].isna() & (df["type_batiment"] != "maison")).sum())
    noter(f"- {col} : vide pour {maisons_vides} maisons (-> « individuel ») ; "
          f"vide pour {autres_vides} appartements (laissé au pipeline)")
    df.loc[df[col].isna() & (df["type_batiment"] == "maison"), col] = "individuel"

col = "qualite_isolation_plancher_haut_comble_perdu"
noter(f"- {col} : {int(df[col].isna().sum())} vides = pas de comble perdu -> « non applicable »")
df[col] = df[col].fillna("non applicable")

# --------------------------------------------------------------------------
# 6. REGROUPEMENTS DE MODALITÉS : moins de libellés, plus lisibles dans l'appli
# --------------------------------------------------------------------------
noter("\nÉTAPE 4 - Regroupement des modalités")


def famille_emetteur(libelle):
    if pd.isna(libelle):
        return np.nan                      # laissé vide : traité par le pipeline ("inconnu")
    t = libelle.lower()
    if "poêle" in t:
        return "poêle"
    if "convecteur" in t:
        return "convecteur électrique"
    if "panneau rayonnant" in t or "plafond rayonnant" in t:
        return "panneau rayonnant électrique"
    if "radiateur électrique" in t:
        return "radiateur électrique"
    if "soufflage" in t:
        return "air soufflé (PAC air/air)"
    if "plancher chauffant" in t or "plafond chauffant" in t:
        return "plancher/plafond chauffant"
    if "radiateur" in t:
        return "radiateur eau chaude"
    return "autre"


def regrouper_energie(libelle):
    if pd.isna(libelle):
        return np.nan
    if libelle.startswith("Électricité"):
        return "Électricité"               # inclut l'électricité d'origine renouvelable du bâtiment
    if libelle.startswith("Bois"):
        return "Bois"
    if libelle in ("GPL", "Propane", "Butane"):
        return "Gaz liquéfié (GPL/propane/butane)"
    if libelle in ("Gaz naturel", "Réseau de Chauffage urbain", "Fioul domestique", "Non affecté"):
        return libelle
    return "Autre"                         # charbon, etc. (quelques dizaines de logements)


df["famille_emetteur"] = df["type_emetteur_installation_chauffage_n1"].map(famille_emetteur)
noter(f"- type_emetteur_installation_chauffage_n1 : {df['type_emetteur_installation_chauffage_n1'].nunique()} "
      f"libellés -> {df['famille_emetteur'].nunique()} familles")

for col in ["type_energie_principale_chauffage", "type_energie_principale_ecs"]:
    avant = df[col].nunique()
    df[col] = df[col].map(regrouper_energie)
    noter(f"- {col} : {avant} -> {df[col].nunique()} modalités")

solaire = ["ECS solaire seule sup 5 ans", "ECS solaire seule inf 5 ans",
           "Chauffage solaire (seul ou combiné)", "Chauffage + ECS solaire"]
df["solaire_thermique"] = np.where(df["type_installation_solaire_n1"].isin(solaire), "oui", "non")
noter(f"- solaire_thermique : {(df['solaire_thermique'] == 'oui').mean():.1%} de logements avec solaire thermique")

# --------------------------------------------------------------------------
# 7. DIAGNOSTICS (rien n'est modifié) + SAUVEGARDE
# --------------------------------------------------------------------------
noter("\nDIAGNOSTICS pour la suite")
noter(f"- Adresses ayant plusieurs DPE : {(df['adresse_ban'].value_counts() > 1).mean():.1%} "
      f"-> découpage train/test PAR ADRESSE obligatoire (sinon fuite entre appartements du même immeuble)")
noter("- Valeurs manquantes restantes dans les variables du modèle (à traiter dans le pipeline, train seul) :")
manquants = df[VARIABLES_MODELE].isna().mean().mul(100).round(2)
manquants = manquants[manquants > 0].sort_values(ascending=False)
noter("  " + (manquants.to_string().replace("\n", "\n  ") if len(manquants) else "aucune"))
noter(f"- Cible {CIBLE} : médiane {df[CIBLE].median():.0f}, moyenne {df[CIBLE].mean():.0f}, "
      f"min {df[CIBLE].min():.0f}, max {df[CIBLE].max():.0f} kWh/m2/an")

colonnes_sortie = (["numero_dpe", "adresse_ban", "nom_commune_ban", "code_postal_ban", "code_insee_ban",
                    "coordonnee_cartographique_x_ban", "coordonnee_cartographique_y_ban",
                    "etiquette_dpe", CIBLE, CIBLE_TOTALE] + VARIABLES_MODELE)
colonnes_sortie = list(dict.fromkeys(colonnes_sortie))   # sans doublon
df[colonnes_sortie].to_csv(FICHIER_SORTIE, index=False)
noter(f"\nFichier créé : {FICHIER_SORTIE} ({len(df)} lignes, {len(colonnes_sortie)} colonnes)")

with open(FICHIER_JOURNAL, "w", encoding="utf-8") as f:
    f.write("\n".join(journal))
print(f"Journal : {FICHIER_JOURNAL}")