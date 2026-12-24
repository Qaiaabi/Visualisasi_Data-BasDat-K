from pathlib import Path
import pandas as pd

RAW_DIR = Path("dataset/raw")
OUTPUT_DIR = Path("dataset/processed")

BENIGN_LIMIT = 10_000
ATTACK_LIMIT = 5_000
RANDOM_STATE = 42

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

csv_files = sorted(RAW_DIR.glob("*.csv"))
all_samples = []

print("=" * 65)
print("          CICIDS2017 STRATIFIED SAMPLING")
print("=" * 65)

for file in csv_files:
    print(f"\nMemproses: {file.name}")

    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        low_memory=False
    )

    # Bersihkan nama kolom
    df.columns = (
        df.columns
        .str.replace("\ufeff", "", regex=False)
        .str.strip()
    )

    # Bersihkan spasi pada label
    df["Label"] = df["Label"].astype(str).str.strip()

    # Simpan asal file
    df["source_file"] = file.name

    samples = []

    for label, group in df.groupby("Label", sort=False):
        limit = (
            BENIGN_LIMIT
            if label.upper() == "BENIGN"
            else ATTACK_LIMIT
        )

        sampled = group.sample(
            n=min(len(group), limit),
            random_state=RANDOM_STATE
        )

        samples.append(sampled)

    file_sample = pd.concat(samples, ignore_index=True)
    all_samples.append(file_sample)

    print(f"  Data asli : {len(df):,}")
    print(f"  Data sampel: {len(file_sample):,}")

    del df

# Gabungkan sampel seluruh file
result = pd.concat(all_samples, ignore_index=True)

# Acak urutan data
result = result.sample(
    frac=1,
    random_state=RANDOM_STATE
).reset_index(drop=True)

output_file = OUTPUT_DIR / "cicids2017_sampled.csv"

result.to_csv(output_file, index=False)

print("\n" + "=" * 65)
print("                  SAMPLING SELESAI")
print("=" * 65)

print(f"Total data sampel: {len(result):,}")
print(f"Jumlah kolom     : {len(result.columns)}")
print(f"Lokasi output    : {output_file}")

print("\nDISTRIBUSI LABEL:")
print(result["Label"].value_counts().to_string())

print("\nDISTRIBUSI SUMBER FILE:")
print(result["source_file"].value_counts().to_string())
