from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import make_pipeline

folder = Path.home() / "complaint-data" / "clean" / "ready"
train = pd.read_csv(folder / "train.csv")
tune = pd.read_csv(folder / "tune.csv")

model = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=100_000, sublinear_tf=True),
    LogisticRegression(max_iter=1000),
)
model.fit(train["text"], train["category"])
guess = model.predict(tune["text"])

print(classification_report(tune["category"], guess, digits=3))
names = list(model.classes_)
table = pd.DataFrame(confusion_matrix(tune["category"], guess, labels=names),
                     index=names, columns=names)
print("ROWS = correct answer, COLUMNS = model's guess")
print(table.to_string())