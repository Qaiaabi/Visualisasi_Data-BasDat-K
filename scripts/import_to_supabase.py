
import sys
import hashlib
import time
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "backend"))

from app.database import supabase

CSV_PATH = ROOT_DIR / "dataset/processed/cicids2017_cleaned.csv"

BATCH_SIZE = 100
MAX_RETRIES = 5
TABLE_NAME = "network_traffic"


def make_import_key(index):
    raw = f"cicids2017_cleaned.csv:{index}"
    return hashlib.sha256(raw.encode()).hexdigest()


def clean_value(value):
    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        value = value.item()

    return value


def get_database_count():
    result = (
        supabase
        .table(TABLE_NAME)
        .select("id", count="exact")
        .limit(1)
        .execute()
    )
    return result.count or 0


def send_batch(records, batch_number):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            (
                supabase
                .table(TABLE_NAME)
                .upsert(records, on_conflict="import_key")
                .execute()
            )
            return True

        except Exception as error:
            print(
                f"\nBatch {batch_number}: percobaan "
                f"{attempt}/{MAX_RETRIES} gagal."
            )
            print("Error:", str(error))

            if attempt == MAX_RETRIES:
                raise

            delay = min(2 ** attempt, 30)
            print(f"Mencoba kembali dalam {delay} detik...")
            time.sleep(delay)

    return False


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Dataset tidak ditemukan: {CSV_PATH}")

    print("Membaca dataset...")
    df = pd.read_csv(CSV_PATH)

    total = len(df)
    print(f"Total baris dataset: {total:,}")

    required = {"Label", "source_file"}
    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Kolom wajib tidak ditemukan: {missing}")

    feature_columns = [
        col for col in df.columns
        if col not in ("Label", "source_file")
    ]

    current_count = get_database_count()

    if current_count > total:
        raise ValueError(
            f"Jumlah data database ({current_count}) "
            f"melebihi jumlah dataset ({total})."
        )

    print(f"Data sudah ada di database: {current_count:,}")
    print(f"Melanjutkan dari baris: {current_count + 1:,}")
    print(f"Ukuran batch: {BATCH_SIZE}")

    for start in range(current_count, total, BATCH_SIZE):
        end = min(start + BATCH_SIZE, total)
        batch_df = df.iloc[start:end]

        records = []

        for index, row in batch_df.iterrows():
            features = {
                col: clean_value(row[col])
                for col in feature_columns
            }

            records.append({
                "import_key": make_import_key(index),
                "label": str(row["Label"]),
                "source_file": str(row["source_file"]),
                "features": features,
            })

        batch_number = (start // BATCH_SIZE) + 1

        send_batch(records, batch_number)

        print(
            f"Berhasil mengirim batch: "
            f"{end:,}/{total:,}"
        )

    final_count = get_database_count()

    print("\n=== HASIL IMPORT ===")
    print(f"Total dataset : {total:,}")
    print(f"Total database: {final_count:,}")

    if final_count == total:
        print("STATUS: IMPORT BERHASIL")
    else:
        print("STATUS: JUMLAH DATA BELUM SESUAI")


if __name__ == "__main__":
    main()
