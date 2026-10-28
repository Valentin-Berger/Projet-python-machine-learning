import requests
import pandas as pd

# URL de base de l'API
url = "https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/lines"


cp = ["69006", "69007", "69008"]  # Liste des codes postaux à filtrer
variables = ["numero_dpe", "code_postal_ban", "adresse_ban", "coordonnee_cartographique_x_ban", "coordonnee_cartographique_y_ban", 
             "etiquette_dpe", "type_batiment", "periode_construction", 
             "surface_habitable_immeuble", "surface_habitable_logement","hauteur_sous_plafond", "nombre_niveau_immeuble", 
             "nombre_appartement", "zone_climatique", "classe_altitude", "qualite_isolation_murs","isolation_toiture",
             "qualite_isolation_menuiseries", "qualite_isolation_plancher_bas", 
             "qualite_isolation_plancher_haut_comble_perdu", "qualite_isolation_enveloppe", 
             "ubat_w_par_m2_k", "type_energie_principale_chauffage", 
             "type_generateur_chauffage_principal", "type_installation_chauffage", 
             "type_energie_principale_ecs", "type_installation_ecs", 
             "type_generateur_chauffage_principal_ecs", "deperditions_murs", 
             "deperditions_planchers_bas", "deperditions_planchers_hauts", 
             "deperditions_baies_vitrees", "deperditions_ponts_thermiques", 
             "deperditions_renouvellement_air", "type_emetteur_installation_chauffage_n1", 
             "type_installation_solaire_n1", "ventilation_posterieure_2012", "cout_chauffage"]


# Paramètres de la requête
params = {
    "page": 1,
    "size": 1000,
    "select": ",".join(variables),
    "code_postal_ban_in": ",".join(cp)
}

all_results = []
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

print(f"\nNombre total de lignes récupérées : {len(all_results)}")

# Conversion en DataFrame
df = pd.DataFrame(all_results)

print(f"Dimensions finales : {df.shape}")
print(df.head())

# enregistrement des données dans un fichier CSV
df.to_csv("dpe_data.csv", index=False)