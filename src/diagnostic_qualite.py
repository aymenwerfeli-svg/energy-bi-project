import pandas as pd

df = pd.read_parquet("data/raw/echantillon_region.parquet")

print("Forme :", df.shape)
print("\nTypes :\n", df.dtypes)

# 1) Conversion de value en nombre
df["valeur_num"] = pd.to_numeric(df["value"], errors="coerce")
print("\nValeurs non convertibles :", df["valeur_num"].isna().sum())

# 2) Lignes attendues : 7 jours x 24 h x 2 types
print("Lignes attendues :", 7 * 24 * 2, "| obtenues :", len(df))

# 3) Doublons
cle = ["period", "respondent", "type"]
print("Doublons :", df.duplicated(subset=cle).sum())

# 4) Valeurs negatives ou nulles
print("Valeurs <= 0 :", (df["valeur_num"] <= 0).sum())

# 5) Heures manquantes par type
df["periode_dt"] = pd.to_datetime(df["period"], format="%Y-%m-%dT%H")
for t, g in df.groupby("type"):
    attendues = pd.date_range(g["periode_dt"].min(), g["periode_dt"].max(), freq="h")
    manquantes = attendues.difference(g["periode_dt"])
    print(f"Type {t} : {len(manquantes)} heures manquantes")

# 6) Statistiques descriptives
print("\n", df.groupby("type")["valeur_num"].describe())
print("\nUnites :", df["value-units"].unique())