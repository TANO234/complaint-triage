from pathlib import Path
import pandas as pd

path = Path.home() / "complaint-data" / "clean" / "train.csv"
df = pd.read_csv(path)
for category, group in df.groupby("category"):
    print(f"\n=== {category} ===")
    for text in group["text"].sample(3, random_state=1):
        print("-", text[:300], "\n")