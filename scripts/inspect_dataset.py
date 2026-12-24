from pathlib import Path
import pandas as pd

DATA_DIR = Path("dataset/raw")
CHUNK_SIZE = 100_000

csv_files = sorted(DATA_DIR.glob("*.csv"))

if not csv_files:
    raise FileNotFoundError("Tidak ditemukan file CSV!")

print("=" * 70)
print("       CICIDS2017 DATASET INSPECTION")
print("=" * 70)

all_labels = {}
total_rows = 0
reference_columns = None

for file in csv_files:
    print(f"\n[FILE] {file.name}")

    file_rows = 0
    file_labels = {}

    try:
        for chunk in pd.read_csv(
            file,
            chunksize=CHUNK_SIZE,
            encoding="utf-8-sig",
            low_memory=False
        ):
            chunk.columns = (
                chunk.columns.str.strip()
                .str.replace("\ufeff", "", regex=False)
            )

            if "Label" not in chunk.columns:
                raise ValueError("Kolom Label tidak ditemukan!")

            if reference_columns is None:
                reference_columns = list(chunk.columns)

            file_rows += len(chunk)

            labels = chunk["Label"].astype(str).str.strip()
            counts = labels.value_counts()

            for label, count in counts.items():
                file_labels[label] = (
                    file_labels.get(label, 0) + int(count)
                )
                all_labels[label] = (
                    all_labels.get(label, 0) + int(count)
                )

        total_rows += file_rows

        print(f"  Rows   : {file_rows:,}")
        print(f"  Columns: {len(reference_columns)}")
        print("  Labels :")

        for label, count in sorted(file_labels.items()):
            print(f"    {label:<35} {count:>12,}")

    except Exception as error:
        print(f"  ERROR: {error}")
        raise

print("\n" + "=" * 70)
print("                 FINAL SUMMARY")
print("=" * 70)

print(f"Total files : {len(csv_files)}")
print(f"Total rows  : {total_rows:,}")
print(f"Total cols  : {len(reference_columns or [])}")
print(f"Total labels: {len(all_labels)}")

print("\nGLOBAL LABEL DISTRIBUTION:")

for label, count in sorted(all_labels.items()):
    percentage = count / total_rows * 100 if total_rows else 0

    print(
        f"{label:<40} "
        f"{count:>12,} "
        f"({percentage:>6.2f}%)"
    )

print("\nINSPECTION COMPLETED.")
