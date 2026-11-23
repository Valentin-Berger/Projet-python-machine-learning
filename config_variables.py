"""
config_variables.py
-------------------
Source unique de vérité pour le modèle de prédiction de la CONSOMMATION :
quelle variable est la cible, quelles variables sont utilisées, lesquelles sont écartées, et POURQUOI.
Les scripts de nettoyage et d'entraînement importent ce fichier ; le tableau final alimente le rapport.

    python config_variables.py        # affiche le tableau des variables (format Markdown)
"""

# --------------------------------------------------------------------------
# CIBLE
# --------------------------------------------------------------------------
CIBLE = "conso_5_usages_par_m2_ef"   # kWh d'énergie finale par m2 et par an
CIBLE_TOTALE = "conso_5_usages_ef"   # kWh/an = CIBLE x surface (sert à vérifier / afficher dans l'appli)

# Variable qui définit les "familles" de logements d'un même immeuble : sert à découper
# train/test SANS mettre deux appartements du même immeuble des deux côtés (voir modèle).
GROUPE = "adresse_ban"

# --------------------------------------------------------------------------
# VARIABLES UTILISÉES PAR LE MODÈLE
# --------------------------------------------------------------------------
VARIABLES_NUMERIQUES = [
    "surface_habitable_logement",
    "hauteur_sous_plafond",
    "nombre_niveau_logement",
    "numero_etage_appartement",
]

VARIABLES_CATEGORIELLES = [
    "type_batiment",
    "periode_construction",
    "classe_inertie_batiment",
    "qualite_isolation_murs",
    "qualite_isolation_menuiseries",
    "qualite_isolation_plancher_bas",
    "qualite_isolation_plancher_haut_comble_perdu",
    "qualite_isolation_enveloppe",
    "type_energie_principale_chauffage",
    "type_installation_chauffage",
    "famille_emetteur",
    "type_energie_principale_ecs",
    "type_installation_ecs",
    "solaire_thermique",
    "nom_commune_ban",
]

VARIABLES_MODELE = VARIABLES_NUMERIQUES + VARIABLES_CATEGORIELLES

# --------------------------------------------------------------------------
# JUSTIFICATIONS  (variable -> (statut, raison))
# --------------------------------------------------------------------------
JUSTIFICATIONS = {
    # ---- cible
    "conso_5_usages_par_m2_ef": ("CIBLE",
        "Consommation en kWh/m2/an. Préférée au total (kWh/an) : le total dépend surtout de la surface "
        "(longue traîne) ; au m2 on prédit l'effet de l'isolation et du chauffage. Total = cible x surface."),
    "conso_5_usages_ef": ("ÉCARTÉE (cible dérivée)",
        "Égale à la cible x la surface : l'utiliser en entrée serait donner la réponse au modèle (fuite de données)."),
    # ---- utilisées
    "surface_habitable_logement": ("UTILISÉE", "Premier déterminant de la consommation totale ; connue de tout occupant."),
    "hauteur_sous_plafond": ("UTILISÉE",
        "Volume à chauffer. Valeurs absurdes (jusqu'à 280 m) mises à vide puis remplacées par la MÉDIANE."),
    "nombre_niveau_logement": ("UTILISÉE", "Maison à étages = plus de surface en contact avec l'extérieur."),
    "numero_etage_appartement": ("UTILISÉE", "Un appartement du dernier étage ou du rez-de-chaussée perd plus de chaleur."),
    "type_batiment": ("UTILISÉE", "Maison ou appartement : surfaces de déperdition très différentes."),
    "periode_construction": ("UTILISÉE", "Remplace annee_construction (100 % renseignée) ; reflète la réglementation thermique."),
    "classe_inertie_batiment": ("UTILISÉE", "Capacité du bâtiment à stocker la chaleur."),
    "qualite_isolation_murs": ("UTILISÉE", "Murs = poste de déperdition majeur."),
    "qualite_isolation_menuiseries": ("UTILISÉE", "Fenêtres et portes = poste de déperdition majeur."),
    "qualite_isolation_plancher_bas": ("UTILISÉE", "Déperdition vers le sol ou la cave."),
    "qualite_isolation_plancher_haut_comble_perdu": ("UTILISÉE",
        "Manquante pour ~45 % des logements car NON APPLICABLE (pas de comble perdu) : "
        "on crée la modalité « non applicable » au lieu d'inventer une valeur."),
    "qualite_isolation_enveloppe": ("UTILISÉE", "Qualité globale de l'enveloppe ; connue d'après le DPE existant."),
    "type_energie_principale_chauffage": ("UTILISÉE",
        "Gaz, électricité, réseau de chaleur... : rendements et usages très différents. Modalités rares regroupées."),
    "type_installation_chauffage": ("UTILISÉE", "Individuel / collectif / mixte. Vide pour les maisons -> « individuel »."),
    "famille_emetteur": ("UTILISÉE",
        "Remplace type_emetteur_installation_chauffage_n1 (47 libellés longs) par 8 familles lisibles dans l'appli."),
    "type_energie_principale_ecs": ("UTILISÉE", "Énergie de l'eau chaude sanitaire (poste important de la conso)."),
    "type_installation_ecs": ("UTILISÉE", "Individuelle / collective. Vide pour les maisons -> « individuel »."),
    "solaire_thermique": ("UTILISÉE",
        "Résumé oui/non de type_installation_solaire_n1 (94 % « Non affecté »). Peu fréquent mais réduit la conso."),
    # ---- écartées
    "etiquette_dpe": ("ÉCARTÉE (fuite)",
        "Calculée à partir de la consommation : corrélation de 0,84 avec la cible. Gardée seulement pour les graphiques."),
    "type_energie_n1": ("ÉCARTÉE (doublon)", "Identique à type_energie_principale_chauffage dans 98 % des cas."),
    "zone_climatique": ("ÉCARTÉE (sans variance)", "H1c pour 99,4 % des logements du Rhône : n'apporte aucune information."),
    "classe_altitude": ("ÉCARTÉE (marginale)", "97 % < 400 m ; inconnue de l'utilisateur. Piste d'enrichissement (v2)."),
    "annee_construction": ("ÉCARTÉE (trop de vides)", "Renseignée à 55 % ; periode_construction la remplace à 100 %."),
    "type_generateur_chauffage_principal": ("ÉCARTÉE (trop de vides)",
        "70 % de valeurs manquantes et 129 modalités : inexploitable et inconnue de l'utilisateur."),
    "type_emetteur_installation_chauffage_n1": ("ÉCARTÉE (remplacée)", "Regroupée en famille_emetteur."),
    "type_installation_solaire_n1": ("ÉCARTÉE (remplacée)", "Résumée en solaire_thermique."),
    "logement_traversant": ("ÉCARTÉE (manquant structurel)",
        "Vide à 98 % pour les appartements « générés à partir du DPE immeuble » (30 % des lignes) : non aléatoire ; effet faible."),
    "isolation_toiture": ("ÉCARTÉE (manquant structurel)", "Même problème que logement_traversant."),
    "presence_brasseur_air": ("ÉCARTÉE (manquant structurel)", "Même problème ; lié au confort d'été, pas au chauffage."),
    "protection_solaire_exterieure": ("ÉCARTÉE (manquant structurel)", "Même problème ; lié au confort d'été."),
    # ---- non-variables
    "numero_dpe": ("IDENTIFIANT", "Clé du DPE ; aucune valeur prédictive."),
    "adresse_ban": ("GROUPE", "Sert à découper train/test par immeuble (évite la fuite entre appartements voisins)."),
    "nom_commune_ban": ("UTILISÉE",
        "Connue de l'utilisateur. Gain mesuré : +0,3 point de R2 (essai 3 de amelioration.py). "
        "Les communes rares (< 0,5 % des logements) sont regroupées automatiquement."),
    "code_postal_ban": ("CARTE / ANALYSE", "Idem."),
    "code_insee_ban": ("CARTE / ANALYSE", "Clé de jointure pour enrichir avec des données INSEE/météo (v2)."),
    "coordonnee_cartographique_x_ban": ("CARTE", "Pour la cartographie ; inconnue de l'utilisateur."),
    "coordonnee_cartographique_y_ban": ("CARTE", "Idem."),
    "methode_application_dpe": ("FILTRE", "Sert à retirer les DPE hors méthode 3CL (RT2012)."),
    "modele_dpe": ("FILTRE", "Constante (méthode 3CL 2021)."),
    "date_etablissement_dpe": ("ANALYSE", "Date du diagnostic : pas une propriété du logement."),
}


def tableau_markdown():
    lignes = ["| Variable | Statut | Raison |", "|---|---|---|"]
    for variable, (statut, raison) in JUSTIFICATIONS.items():
        lignes.append(f"| `{variable}` | {statut} | {raison} |")
    return "\n".join(lignes)


if __name__ == "__main__":
    print(tableau_markdown())