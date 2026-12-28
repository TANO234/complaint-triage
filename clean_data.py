from pathlib import Path
import pandas as pd

PER_CATEGORY = 4000
MIN_WORDS = 10
SEED = 42

CATEGORIES = {
    "Debt collection": "Debt collection",
    "Credit card": "Credit card",
    "Checking or savings account": "Bank account",
    "Mortgage": "Mortgage",
    "Student loan": "Loan",
    "Vehicle loan or lease": "Loan",
    "Payday loan, title loan, personal loan, or advance loan": "Loan",
    "Money transfer, virtual currency, or money service": "Money transfer",
}

folder = Path.home() / "complaint-data"
source = folder / "CCDB_Export_5_September_2023_through_March_2024.csv"
output = folder / "clean"
output.mkdir(exist_ok=True)

# 1. Load only the columns and products we need
cols = {
    "Complaint ID": "id",
    "Date received": "date",
    "Product": "product",
    "Consumer complaint narrative": "text",
}
parts = []
for part in pd.read_csv(source, usecols=list(cols), dtype=str, chunksize=100_000):
    part = part.rename(columns=cols)
    parts.append(part[part["product"].isin(CATEGORIES) & part["text"].notna()])
df = pd.concat(parts, ignore_index=True)
df["category"] = df["product"].map(CATEGORIES)
print(f"Complaints in our categories: {len(df):,}")

# 2. Tidy spaces and line breaks, then drop very short complaints
df["text"] = df["text"].str.replace(r"\s+", " ", regex=True).str.strip()
df = df[df["text"].str.split().str.len() >= MIN_WORDS]
print(f"After removing very short ones: {len(df):,}")

# 3. Remove copies, ignoring capitals, numbers, punctuation and XXXX masks
df["key"] = (df["text"].str.lower()
             .str.replace(r"x{2,}|[^a-z]+", " ", regex=True)
             .str.replace(r"\s+", " ", regex=True).str.strip())
df = df[df["key"] != ""]
labels = df.groupby("key")["category"].transform("nunique")
df = df[labels == 1].drop_duplicates("key")
print(f"After removing copies: {len(df):,}")
print("\nAVAILABLE:")
print(df["category"].value_counts().to_string())

# 4. Take the same number from each category, in random order
df = df.sample(frac=1, random_state=SEED)
df["n"] = df.groupby("category").cumcount()
smallest = df["category"].value_counts().min()
size = min(PER_CATEGORY, smallest)
df = df[df["n"] < size]

# 5. Split: 80% train, 10% tune, 10% final test
splits = {
    "train": df[df["n"] < size * 0.8],
    "tune": df[(df["n"] >= size * 0.8) & (df["n"] < size * 0.9)],
    "test": df[df["n"] >= size * 0.9],
}
print("\nSAVED:")
for name, data in splits.items():
    data[["id", "date", "text", "category"]].to_csv(output / f"{name}.csv", index=False)
    print(f"{name}: {len(data):,} ({len(data) // data['category'].nunique():,} per category)")