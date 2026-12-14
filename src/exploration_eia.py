# src/exploration_eia.py
import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
CLE = os.getenv("EIA_API_KEY")
BASE = "https://api.eia.gov/v2"


def appel(route, params, essais=4):
    """Appel API avec timeout long et nouvelles tentatives."""
    params = {**params, "api_key": CLE}
    for n in range(1, essais + 1):
        try:
            r = requests.get(f"{BASE}/{route}", params=params, timeout=180)
            r.raise_for_status()
            return r.json()["response"]
        except (requests.exceptions.Timeout,
                requests.exceptions.ConnectionError,
                requests.exceptions.HTTPError) as e:
            print(f"  essai {n}/{essais} echoue : {type(e).__name__}")
            if n == essais:
                raise
            time.sleep(5 * n)


def extraire(route, params, taille=1000, max_lignes=20000):
    """Extraction paginee."""
    lignes, offset = [], 0
    while offset < max_lignes:
        rep = appel(route, {**params, "offset": offset, "length": taille})
        data = rep["data"]
        if not data:
            break
        lignes.extend(data)
        print(f"  {len(lignes)} lignes recuperees sur {rep['total']}")
        offset += taille
        if offset >= int(rep["total"]):
            break
    return pd.DataFrame(lignes)


if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)

    # Echantillon : 1 region, 1 semaine, demande (D) et prevision (DF)
    df = extraire(
        "electricity/rto/region-data/data",
        {
            "frequency": "hourly",
            "data[0]": "value",
            "facets[respondent][]": ["CISO"],
            "facets[type][]": ["D", "DF"],
            "start": "2024-01-01T00",
            "end": "2024-01-30",
            "sort[0][column]": "period",
            "sort[0][direction]": "asc",
        },
    )
    print(df.head())
    print(df.dtypes)
    df.to_parquet("data/raw/echantillon_region.parquet", index=False)
    print("Fichier ecrit : data/raw/echantillon_region.parquet")