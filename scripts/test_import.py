
import sys
import hashlib
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "backend"))

from app.database import supabase

CSV_PATH = ROOT_DIR / "dataset/processed/cicids2017_cleaned.csv"

df = pd.read_csv(CSV_PATH, nrows=5)

feature_columns = [
    col for col in df.columns
    if col not in ("Label", "source_file")
]

records = []

for index, row in df.iterrows():
    features = {
        col: None if pd.isna(row[col]) else row[col]
        for col in feature_columns
    }

    records.append({
        "import_key": hashlib.sha256(
            f"cicids2017_cleaned.csv:{index}".encode()
        ).hexdigest(),
        "label": str(row["Label"]),
        "source_file": str(row["source_file"]),
        "features": features,
    })

response = (
    supabase
    .table("network_traffic")
    .upsert(records, on_conflict="import_key")
    .execute()
)

print("Uji impor berhasil!")
print("Baris yang dikirim:", len(records))

result = (
    supabase
    .table("network_traffic")
    .select("id", count="exact")
    .limit(1)
    .execute()
)

print("Total baris di database:", result.count)

