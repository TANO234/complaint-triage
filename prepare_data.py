from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

SIMILAR = 0.8  # 1.0 means identical wording
folder = Path.home() / "complaint-data" / "clean"
output = folder / "ready"
output.mkdir(exist_ok=True)


def tidy(text):
    text = text.str.replace(r"XX/(?:XX/?)?(?:XXXX|\d{4}|year)?>?", " ", regex=True)
    text = text.str.replace(r"X{2,}", " ", regex=True)
    text = text.str.replace(r"\{(\$[\d.,]+)\}", r"\1", regex=True)
    return text.str.replace(r"\s+", " ", regex=True).str.strip()


data = {}
for name in ["train", "tune", "test"]:
    df = pd.read_csv(folder / f"{name}.csv", dtype=str)
    df["text"] = tidy(df["text"])
    data[name] = df[df["text"].str.split().str.len() >= 5].reset_index(drop=True)

vec = TfidfVectorizer(sublinear_tf=True, min_df=2)
vec.fit(data["train"]["text"])


def drop_near_copies(df, other):
    """Remove rows of df that are nearly the same as any row in other."""
    a, b = vec.transform(df["text"]), vec.transform(other["text"]).T.tocsr()
    keep = []
    for i in range(0, a.shape[0], 1000):
        best = (a[i:i + 1000] @ b).max(axis=1).toarray().ravel()
        keep.extend(best < SIMILAR)
    return df[keep].reset_index(drop=True)


before = {k: len(v) for k, v in data.items()}
data["tune"] = drop_near_copies(data["tune"], data["test"])
data["train"] = drop_near_copies(data["train"], pd.concat([data["tune"], data["test"]]))

for name, df in data.items():
    df.to_csv(output / f"{name}.csv", index=False)
    print(f"{name}: {before[name]:,} -> {len(df):,}")
print("\nTRAIN PER CATEGORY:")
print(data["train"]["category"].value_counts().to_string())