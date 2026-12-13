import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score


# ==========================================
# 1. CHARGEMENT ET PREPARATION DES DONNEES
# ==========================================

df = pd.read_csv("data/dpe_data_cleaned.csv")
print("Chargement des données...", flush=True)

print(df.info())

# Suppression des immeubles
df = df[df["type_batiment"] != "immeuble"].copy()

# Suppression des variables inutiles
cols_drop = ["nom_commune_ban", 
            "classe_altitude",
            "annee_construction",
            "deperditions_planchers_bas",
            "deperditions_planchers_hauts", 
            "deperditions_renouvellement_air",
            "deperditions_baies_vitrees",
            "deperditions_murs",
            "deperditions_ponts_thermiques",
            "deperditions_enveloppe",
            "coordonnee_cartographique_x_ban",
            "coordonnee_cartographique_y_ban",
            "adresse_ban", 
            "code_postal_ban",
            "type_energie_n1",
            "ubat_w_par_m2_k",
            "besoin_chauffage"]
df = df.drop(columns=cols_drop, errors="ignore")

# Suppression des doublons
df = df.drop_duplicates()

# Suppression des lignes sans cible
df = df.dropna(subset=["etiquette_dpe"])


# ==========================================
# 2. SEPARATION X / Y
# ==========================================

X = df.drop(columns=["etiquette_dpe"])
y = df["etiquette_dpe"]


# ==========================================
# 3. IDENTIFICATION DES VARIABLES
# ==========================================

cat_features = X.select_dtypes(
    include=["object", "category"]
).columns.tolist()

num_features = X.select_dtypes(
    include=["number"]
).columns.tolist()

# Isolation toiture : traitement spécifique
num_features.remove("isolation_toiture")

print(X.info())

# ==========================================
# 4. PREPROCESSING
# ==========================================

# Variables quantitatives
num_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

# Variable isolation toiture
isolation_pipeline = Pipeline([
    ("imputer", SimpleImputer(
        strategy="constant",
        fill_value=-1
    ))
])

# Variables qualitatives
cat_pipeline = Pipeline([
    ("imputer", SimpleImputer(
        strategy="constant",
        fill_value="Inconnu"
    )),
    ("encoder", OneHotEncoder(
        handle_unknown="ignore"
    ))
])

# Regroupement des transformations
preprocessor = ColumnTransformer(
    transformers=[
        ("num", num_pipeline, num_features),
        ("isolation", isolation_pipeline, ["isolation_toiture"]),
        ("cat", cat_pipeline, cat_features)
    ]
)


# ==========================================
# 5. RANDOM FOREST
# ==========================================

rf = RandomForestClassifier(
    n_estimators=50,
    class_weight=None,
    n_jobs=-1,
    random_state=42,
    max_features=None,
    min_samples_leaf=3,
    min_samples_split=10,
    max_depth = 30
)


# ==========================================
# 6. PIPELINE COMPLET
# ==========================================

model_pipeline = Pipeline([
    ("preprocessing", preprocessor),
    ("random_forest", rf)
])


# ==========================================
# 7. ENTRAINEMENT ET EVALUATION
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model_pipeline.fit(X_train, y_train)

y_pred = model_pipeline.predict(X_test)

print("Accuracy :", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))


# ==========================================
# 8. SAUVEGARDE DU MODELE
# ==========================================

joblib.dump(model_pipeline, "models/modele_dpe.joblib")

print("Modèle sauvegardé avec succès !")
