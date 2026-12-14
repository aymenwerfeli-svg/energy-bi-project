import os, time, requests
from dotenv import load_dotenv

load_dotenv()
t = time.time()
r = requests.get(
    "https://api.eia.gov/v2/electricity/rto/region-data/data/",
    params={
        "api_key": os.getenv("EIA_API_KEY"),
        "frequency": "hourly",
        "data[0]": "value",
        "facets[respondent][]": "CISO",
        "facets[type][]": "D",
        "start": "2024-01-01T00",
        "end": "2024-01-01T23",
        "length": 24,
    },
    timeout=180,
)
print(r.status_code, f"{time.time() - t:.1f}s")
print(r.text[:500])