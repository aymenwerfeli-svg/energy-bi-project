# src/exploration_carburant.py
import os
import pandas as pd
from exploration_eia import extraire

df = extraire(
    "electricity/rto/fuel-type-data/data",
    {
        "frequency": "hourly",
        "data[0]": "value",
        "facets[respondent][]": ["CISO"],
        "start": "2024-01-01T00",
        "end": "2024-01-30",
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
    },
)
print(df.head(10))
print(df.dtypes)
print("\nTypes de carburant :")
print(df[["fueltype", "type-name"]].drop_duplicates().to_string(index=False))

df["valeur_num"] = pd.to_numeric(df["value"], errors="coerce")
print("\nValeurs <= 0 par carburant :")
print(df[df["valeur_num"] <= 0].groupby("fueltype").size())
print("\nUnites :", df["value-units"].unique())
df.to_parquet("data/raw/echantillon_carburant.parquet", index=False)