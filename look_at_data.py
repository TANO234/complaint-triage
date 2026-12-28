from pathlib import Path
import pandas as pd

folder = Path.home() / "complaint-data"
files = sorted(folder.glob("*.csv"))
if len(files) != 1:
    raise SystemExit(f"Expected 1 CSV file in {folder}, found {len(files)}")
path = files[0]
print("FILE:", path.name)

columns = list(pd.read_csv(path, nrows=0).columns)
print("\nCOLUMNS:")
for c in columns:
    print(" -", c)

text_col = next((c for c in columns if "narrative" in c.lower()), None)
product_col = next((c for c in columns if c.strip().lower() == "product"), None)
if not text_col or not product_col:
    raise SystemExit("Could not find the text or product column. Send me the list above.")

total, with_text, counts = 0, 0, pd.Series(dtype="int64")
for part in pd.read_csv(path, usecols=[text_col, product_col],
                        dtype=str, chunksize=100_000):
    total += len(part)
    part = part[part[text_col].fillna("").str.strip() != ""]
    with_text += len(part)
    counts = counts.add(part[product_col].value_counts(), fill_value=0)

print(f"\nTotal complaints: {total:,}")
print(f"With written text: {with_text:,}")
print("\nCOMPLAINTS WITH TEXT, BY PRODUCT:")
print(counts.astype(int).sort_values(ascending=False).to_string())