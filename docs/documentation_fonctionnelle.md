# Documentation fonctionnelle de DPE Insight

Ce document s'adresse aux utilisateurs de l'application. Il explique à quoi sert chaque page et comment l'utiliser.

## À quoi sert l'application ?

DPE Insight aide à comprendre le **diagnostic de performance énergétique (DPE)** des logements du **Rhône**. Elle permet de :

1. explorer les DPE déjà réalisés (carte, chiffres clés, graphiques) ;
2. estimer l'**étiquette DPE** (de A, très performant, à G, très énergivore) d'un logement ;
3. estimer sa **consommation d'énergie** annuelle.

Les données viennent de l'ADEME (base publique des DPE). Les estimations sont **indicatives** et ne remplacent pas un diagnostic réalisé par un professionnel.

## Navigation

Un menu à gauche, avec le logo de l'application, donne accès aux cinq pages.

## Les pages

### 1. Accueil

- Présente le projet.
- Affiche **quatre indicateurs clés** : nombre de DPE, surface moyenne, âge moyen des logements et coût moyen du chauffage.
- Montre une **carte interactive** du Rhône : un point par logement, de couleur verte (A) à rouge (G). Au survol d'un point, une bulle indique l'adresse, l'étiquette, la surface et le coût du chauffage.

### 2. Contexte

Explique ce qu'est le DPE, pourquoi il existe et sur quelles données l'application repose. Les informations des données sont regroupées en trois thèmes : localisation, caractéristiques du logement, performance énergétique et équipements.

### 3. Statistiques

Permet d'explorer les données avec deux **filtres** : la commune et le type de logement (tous, appartement ou maison). Tous les graphiques se mettent à jour quand on change un filtre.

| Graphique | Ce qu'il montre |
|---|---|
| Barres | Nombre de DPE par étiquette, de A à G |
| Nuage de points | Coût du chauffage selon la surface, l'isolation globale (Ubat) ou l'année de construction, avec une droite de tendance |
| Histogramme | Répartition des surfaces habitables |
| Boîte à moustaches | Besoin de chauffage selon l'étiquette |

Deux réglages supplémentaires s'appliquent au nuage de points : la **taille de l'échantillon** (curseur) et la **variable en abscisse** (liste déroulante).

### 4. Estimer votre DPE

1. Remplissez le formulaire : besoin et coût annuels de chauffage, hauteur sous plafond, surface, ventilation, isolation de la toiture, qualité des isolations, types de chauffage et d'eau chaude.
2. Cliquez sur **Estimer mon DPE**.
3. L'étiquette prédite s'affiche dans un cadre de la couleur correspondante.

### 5. Estimer votre consommation

1. Décrivez votre logement en quatre blocs : le logement (type, commune, période de construction, surface, hauteur, niveaux, étage, inertie), l'isolation (murs, fenêtres, plancher bas, combles, globale), le chauffage et l'eau chaude (énergie, émetteurs, type d'installation, solaire).
2. Cliquez sur **Estimer ma consommation**.
3. Vous obtenez :
   - la consommation **par m²** et **par an** ;
   - la consommation **annuelle totale** (par m² multipliée par la surface) ;
   - la **médiane** des logements du même type dans le Rhône, avec votre écart en pourcentage ;
   - une **fourchette indicative**, égale à l'erreur moyenne du modèle de part et d'autre de la valeur estimée.

Le bloc **Comment lire ce résultat ?** précise que la valeur est une consommation théorique, calculée comme dans un DPE, et non votre facture réelle.

Pour une maison, l'étage et le type d'installation (individuel ou collectif) ne sont pas pris en compte.

## Limites à connaître

- Les estimations reposent sur des logements du Rhône. Elles ne sont pas fiables pour d'autres régions.
- La précision est limitée : le modèle de consommation explique environ 69 % des écarts entre logements.
- Le formulaire de l'étiquette DPE demande des valeurs de chauffage (besoin et coût) que l'utilisateur ne connaît pas toujours.
- L'application ne permet pas d'exporter les graphiques ni les données.