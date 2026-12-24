from pathlib import Path
import pandas as pd
import numpy as np

INPUT_FILE = Path("dataset/processed/cicids2017_sampled.csv")
OUTPUT_FILE = Path("dataset/processed/cicids2017_cleaned.csv")

print("=" * 65)
print("             CICIDS2017 DATA CLEANING")
print("=" * 65)

df = pd.read_csv(INPUT_FILE, low_memory=False)

# 1. Bersihkan nama kolom
df.columns = (
    df.columns
    .str.replace("\ufeff", "", regex=False)
    .str.strip()
)

# 2. Bersihkan spasi pada label
df["Label"] = df["Label"].astype(str).str.strip()

# 3. Normalisasi label Web Attack
label_mapping = {
    "Web Attack \uFFFD Brute Force":
        "Web Attack - Brute Force",

    "Web Attack \uFFFD Sql Injection":
        "Web Attack - Sql Injection",

    "Web Attack \uFFFD XSS":
        "Web Attack - XSS",
}

df["Label"] = df["Label"].replace(label_mapping)

# 4. Ubah infinity menjadi NaN
numeric_columns = df.select_dtypes(include="number").columns

df[numeric_columns] = df[numeric_columns].replace(
    [np.inf, -np.inf],
    np.nan
)

# 5. Periksa hasil
print("\nHASIL PEMBERSIHAN:")
print("Total baris       :", f"{len(df):,}")
print("Total kolom       :", len(df.columns))
print("Nilai kosong      :", f"{df.isna().sum().sum():,}")
print("Nilai infinity    :", int(
    np.isinf(df[numeric_columns]).sum().sum()
))
print("Baris duplikat    :", f"{df.duplicated().sum():,}")

print("\nDISTRIBUSI LABEL:")
print(df["Label"].value_counts().to_string())

# 6. Simpan dataset bersih
df.to_csv(OUTPUT_FILE, index=False)

print("\nFILE BERHASIL DISIMPAN:")
print(OUTPUT_FILE)
print(
    f"Ukuran: {OUTPUT_FILE.stat().st_size / (1024 * 1024):.2f} MB"
)

