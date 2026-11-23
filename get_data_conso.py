"""
get_data_conso.py
-----------------
Télécharge les DPE "logements existants" de l'ADEME pour le département du Rhône (69)
avec les colonnes utiles pour PRÉDIRE LA CONSOMMATION (et non l'étiquette DPE).

Utilisation (dans le dossier du projet, environnement virtuel activé) :
    python get_data_conso.py --test    # petit test : 2 pages (2000 lignes) -> dpe_conso_test.csv
    python get_data_conso.py           # téléchargement complet           -> dpe_conso_full.csv

Le script suit les liens "next" renvoyés par l'API (comme get_data.py de l'équipe) :
il n'est donc pas bloqué par la limite page x size <= 10 000.
Les lignes sont écrites au fur et à mesure dans le CSV : si le téléchargement s'arrête,
les lignes déjà reçues restent dans le fichier (un nouveau lancement repart de zéro).
"""

import argparse
import os
import sys
import time

import pandas as pd
import requests

# --------------------------------------------------------------------------
# 1. PARAMÈTRES
# --------------------------------------------------------------------------
URL = "https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/lines"
CODE_DEPARTEMENT = "69"          # Rhône, comme dans get_data.py de l'équipe
TAILLE_PAGE = 1000               # lignes par page
FICHIER_COMPLET = "dpe_conso_full.csv"
FICHIER_TEST = "dpe_conso_test.csv"
PAGES_TEST = 2

# Colonnes demandées à l'API (sur ~188 disponibles). Le groupe "CIBLES" contient
# ce que l'on veut prédire ; "CONTRÔLE" sert à filtrer / décrire, pas à entraîner.
VARIABLES = [
    # Identifiants / localisation (pour la carte et la jointure éventuelle avec d'autres données)
    "numero_dpe", "code_postal_ban", "code_insee_ban", "nom_commune_ban", "adresse_ban",
    "coordonnee_cartographique_x_ban", "coordonnee_cartographique_y_ban",
    # CIBLES : consommation en énergie finale (kWh/an et kWh/m2/an)
    "conso_5_usages_ef", "conso_5_usages_par_m2_ef",
    # Étiquette : gardée pour l'analyse (conso selon l'étiquette), PAS pour entraîner
    "etiquette_dpe",
    # Description du logement
    "type_batiment", "periode_construction", "annee_construction",
    "surface_habitable_logement", "hauteur_sous_plafond",
    "nombre_niveau_logement", "numero_etage_appartement",
    "logement_traversant", "classe_inertie_batiment",
    # Climat
    "zone_climatique", "classe_altitude",
    # Isolation
    "qualite_isolation_murs", "qualite_isolation_menuiseries",
    "qualite_isolation_plancher_bas", "qualite_isolation_plancher_haut_comble_perdu",
    "qualite_isolation_enveloppe", "isolation_toiture",
    # Chauffage et eau chaude sanitaire
    "type_energie_n1", "type_energie_principale_chauffage",
    "type_generateur_chauffage_principal", "type_installation_chauffage",
    "type_emetteur_installation_chauffage_n1",
    "type_energie_principale_ecs", "type_installation_ecs",
    # Autres équipements
    "type_installation_solaire_n1", "presence_brasseur_air", "protection_solaire_exterieure",
    # CONTRÔLE de qualité des données
    "methode_application_dpe", "modele_dpe", "date_etablissement_dpe",
]


# --------------------------------------------------------------------------
# 2. APPEL DE L'API AVEC NOUVEAUX ESSAIS
# --------------------------------------------------------------------------
def get_avec_essais(session, url, params=None, essais=5):
    """GET avec nouveaux essais si l'API est lente (429) ou en erreur serveur (5xx)."""
    for tentative in range(1, essais + 1):
        try:
            reponse = session.get(url, params=params, timeout=90)
        except requests.RequestException as erreur:
            print(f"  Erreur réseau ({erreur}), essai {tentative}/{essais}")
        else:
            if reponse.status_code == 200:
                return reponse
            if reponse.status_code in (429, 500, 502, 503, 504):
                print(f"  Statut {reponse.status_code}, essai {tentative}/{essais}")
            else:
                # 400, 403, 404... : inutile de réessayer, on affiche le message de l'API
                print(f"Erreur {reponse.status_code} de l'API :\n{reponse.text[:500]}")
                return None
        time.sleep(5 * tentative)
    print("Abandon après plusieurs essais.")
    return None


def telecharger(fichier_sortie, pages_max=None):
    params = {
        "size": TAILLE_PAGE,
        "select": ",".join(VARIABLES),
        "code_departement_ban_in": CODE_DEPARTEMENT,
    }
    session = requests.Session()
    url = URL
    nb_lignes = 0
    nb_pages = 0
    debut = time.perf_counter()

    # On repart d'un fichier vide à chaque lancement
    if os.path.exists(fichier_sortie):
        os.remove(fichier_sortie)

    while url:
        reponse = get_avec_essais(session, url, params)
        if reponse is None:
            print("Téléchargement interrompu. Les lignes déjà reçues sont dans", fichier_sortie)
            return False

        contenu = reponse.json()
        lignes = contenu.get("results", [])
        nb_pages += 1

        if nb_pages == 1:
            print(f"Nombre total de DPE du département {CODE_DEPARTEMENT} d'après l'API : "
                  f"{contenu.get('total')}")

        if lignes:
            # reindex : force TOUJOURS les mêmes colonnes dans le même ordre
            # (l'API omet les champs vides, donc chaque page peut avoir des colonnes différentes)
            page = pd.DataFrame(lignes).reindex(columns=VARIABLES)
            page.to_csv(fichier_sortie, mode="a", index=False,
                        header=not os.path.exists(fichier_sortie))
            nb_nul = (page.notna().sum() == 0)
            if nb_pages == 1 and nb_nul.any():
                print("ATTENTION : colonnes entièrement vides sur la 1re page "
                      "(nom incorrect ou colonne peu renseignée) :")
                print("  ", list(page.columns[nb_nul]))
            nb_lignes += len(lignes)

        if nb_pages % 10 == 0 or pages_max:
            minutes = (time.perf_counter() - debut) / 60
            print(f"Page {nb_pages} | {nb_lignes} lignes | {minutes:.1f} min")

        if pages_max and nb_pages >= pages_max:
            break

        # L'URL de la page suivante contient déjà tous les paramètres
        url = contenu.get("next")
        params = None

    duree = time.perf_counter() - debut
    print(f"\nTerminé : {nb_lignes} lignes, {nb_pages} pages, "
          f"{int(duree // 60)} min {int(duree % 60)} s")
    print("Fichier :", os.path.abspath(fichier_sortie))
    return True


# --------------------------------------------------------------------------
# 3. LANCEMENT
# --------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Téléchargement des DPE du Rhône (69)")
    parser.add_argument("--test", action="store_true",
                        help=f"Télécharge seulement {PAGES_TEST} pages pour vérifier que tout fonctionne")
    args = parser.parse_args()

    if args.test:
        ok = telecharger(FICHIER_TEST, pages_max=PAGES_TEST)
        if ok:
            df = pd.read_csv(FICHIER_TEST)
            print("\nDimensions :", df.shape)
            print("\nTaux de valeurs renseignées par colonne :")
            print((df.notna().mean() * 100).round(1).sort_values().to_string())
            print("\nType de bâtiment :\n", df["type_batiment"].value_counts(dropna=False).to_string())
    else:
        ok = telecharger(FICHIER_COMPLET)
    sys.exit(0 if ok else 1)