import requests
import pandas as pd
import time

# URL de base de l'API
url = "https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/lines"


cp = ["69006","69007","69008"]  # Liste des codes postaux à filtrer
colonnes = [
    "etiquette_dpe",
    "numero_dpe",
    "type_batiment",
    "annee_construction",
    "periode_construction",
    "type_installation_chauffage",
    "type_installation_ecs",
    "hauteur_sous_plafond",
    "nombre_appartement",
    "nombre_niveau_immeuble",
    "nombre_niveau_logement",
    "typologie_logement",
    "appartement_non_visite",
    "surface_habitable_immeuble",
    "surface_habitable_logement",
    "surface_tertiaire_immeuble",
    "classe_inertie_batiment",
    "qualite_isolation_enveloppe",
    "qualite_isolation_murs",
    "qualite_isolation_plancher_haut_comble_amenage",
    "qualite_isolation_plancher_haut_comble_perdu",
    "qualite_isolation_plancher_haut_toit_terrasse",
    "qualite_isolation_plancher_bas",
    "qualite_isolation_menuiseries",
    "ubat_w_par_m2_k",
    "type_energie_principale_chauffage",
    "type_generateur_chauffage_principal",
    "type_installation_chauffage_n1",
    "type_emetteur_installation_chauffage_n1",
    "configuration_installation_chauffage_n1",
    "description_installation_chauffage_n1",
    "conso_chauffage_installation_chauffage_n1",
    "surface_chauffee_installation_chauffage_n1",
    "type_generateur_n1_installation_n1",
    "type_energie_generateur_n1_installation_n1",
    "usage_generateur_n1_installation_n1",
    "description_generateur_chauffage_n1_installation_n1",
    "conso_chauffage_generateur_n1_installation_n1",
    "type_generateur_n2_installation_n1",
    "type_energie_generateur_n2_installation_n1",
    "usage_generateur_n2_installation_n1",
    "description_generateur_chauffage_n2_installation_n1",
    "conso_chauffage_generateur_n2_installation_n1",
    "type_installation_chauffage_n2",
    "type_emetteur_installation_chauffage_n2",
    "configuration_installation_chauffage_n2",
    "description_installation_chauffage_n2",
    "conso_chauffage_installation_chauffage_n2",
    "surface_chauffee_installation_chauffage_n2",
    "type_generateur_n1_installation_n2",
    "type_energie_generateur_n1_installation_n2",
    "usage_generateur_n1_installation_n2",
    "description_generateur_chauffage_n1_installation_n2",
    "conso_chauffage_generateur_n1_installation_n2",
    "type_generateur_n2_installation_n2",
    "type_energie_generateur_n2_installation_n2",
    "usage_generateur_n2_installation_n2",
    "description_generateur_chauffage_n2_installation_n2",
    "conso_chauffage_generateur_n2_installation_n2",
    "type_energie_principale_ecs",
    "type_generateur_chauffage_principal_ecs",
    "type_installation_ecs_n1",
    "configuration_installation_ecs_n1",
    "description_installation_ecs_n1",
    "conso_ef_installation_ecs_n1",
    "nombre_logements_desservis_par_installation_ecs_n1",
    "surface_habitable_desservie_par_installation_ecs_n1",
    "type_installation_solaire_n1",
    "production_ecs_solaire_installation_n1",
    "facteur_couverture_solaire_n1",
    "facteur_couverture_solaire_saisi_n1",
    "type_generateur_n1_ecs_n1",
    "type_energie_generateur_n1_ecs_n1",
    "usage_generateur_n1_ecs_n1",
    "description_generateur_n1_ecs_n1",
    "volume_stockage_generateur_n1_ecs_n1",
    "cop_generateur_n1_ecs_n1",
    "date_installation_generateur_n1_ecs_n1",
]

colonnes_a_ajouter = [
    # ── LOCALISATION : priorité 1 (le climat pèse beaucoup dans le calcul du DPE) ──
    "zone_climatique",                  # H1a à H3 : du plus froid au plus chaud
    "classe_altitude",                  # plus froid en altitude, à zone égale
    "code_departement_ban",             # plus fin que la zone (~100 modalités)

    # ── POSITION DANS L'IMMEUBLE : priorité 1 (appartements) ──
    "position_logement_dans_immeuble",  # rez-de-chaussée et dernier étage perdent plus de chaleur
    "numero_etage_appartement",

    # ── VENTILATION : priorité 2 ──
    "type_ventilation",                 # pertes par renouvellement d'air
    "ventilation_posterieure_2012",     # à vérifier : signalée comme toujours égale à 0 dans certains exports

    # ── CONFORT D'ÉTÉ ET BÂTI : priorité 2 (indicateurs 0/1) ──
    "isolation_toiture",
    "inertie_lourde",
    "logement_traversant",
    "protection_solaire_exterieure",
    "presence_brasseur_air",
    "indicateur_confort_ete",

    # ── CLIMATISATION : priorité 3 ──
    "type_generateur_froid",
    "type_energie_climatisation",
    "surface_climatisee",

    # ── ÉNERGIES RENOUVELABLES : priorité 3 ──
    "presence_production_pv",           # 0/1 : panneaux photovoltaïques (à utiliser plutôt que la production en kWh)
    "categorie_enr",
    "surface_totale_capteurs_pv",

    # ── 2E GÉNÉRATEUR D'EAU CHAUDE : priorité 3 ──
    "type_generateur_n2_ecs_n1",
    "type_energie_generateur_n2_ecs_n1",

    # ── CHAUFFAGE SOLAIRE : valeurs saisies par le diagnostiqueur ──
    "facteur_couverture_solaire_saisi_installation_chauffage_n1",

    # ── CONTEXTE : pour filtrer ou créer des variables, pas comme variables directes ──
    "date_etablissement_dpe",           # seuils modifiés en juillet 2024 pour les petites surfaces
    "methode_application_dpe",          # DPE logement, immeuble, ou "à partir de l'immeuble"
    "version_dpe",
    "modele_dpe",
]
code_dpt = "69"

# Paramètres de la requête
params = {
    "page": 1,
    "size": 1000,
    # "select": ",".join(colonnes + colonnes_a_ajouter),
    #"code_postal_ban_in": ",".join(cp)
    "code_departement_ban_in" : code_dpt
}

all_results = []

# Enregitrement du temps de départ
temps_debut = time.perf_counter()

# Effectuer la requête GET avec les paramètres
while url : 
    response = requests.get(url, params=params)

    # Vérifier le statut de la réponse
    print(f"Statut de la réponse : {response.status_code}")

    # Si la requête a été effectuée avec succès, traiter le contenu
    if response.status_code != 200:
        print("Erreur lors de la requête")
        print(response.text)
        break


    # Charger le contenu de la réponse en JSON
    content = response.json()

    # Ajouter les résultats
    results = content.get("results", [])
    all_results.extend(results)

    print(f"Nombre de lignes récupérées : {len(results)}")
    print(f"Total récupéré actuellement : {len(all_results)}")

    # Récupérer l'URL de la page suivante
    url = content.get("next")

    # Les paramètres ne doivent être utilisés que pour la première requête
    params = None

# Enregristrement de temps de fin
temps_fin = time.perf_counter()

# Calcul de la durée en secondes
duree = temps_fin - temps_debut

# Conversion en minutes-secondes
duree_m = int(duree // 60)
duree_s = int(duree % 60)

print(f"\nNombre total de lignes récupérées : {len(all_results)}")
print(f"durée de la requête : {duree_m} min {duree_s} sec")
# Conversion en DataFrame
df = pd.DataFrame(all_results)

print(f"Dimensions finales : {df.shape}")
print(df.head())

# enregistrement des données dans un fichier CSV
df.to_csv("dpe_data_full.csv", index=False)