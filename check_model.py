from pathlib import Path
import pandas as pd
from api import classify

base = Path.home() / "complaint-data"
places = [base / "test_results.csv", Path.home() / "Downloads" / "test_results.csv"]
results_file = next((p for p in places if p.exists()), None)
if results_file is None:
    raise SystemExit("Could not find test_results.csv in complaint-data or Downloads")

colab = pd.read_csv(results_file)
test = pd.read_csv(base / "clean" / "ready" / "test.csv")
rows = colab.merge(test[["id", "text"]], on="id").head(100)

same, gap = 0, 0.0
for row in rows.itertuples():
    category, confidence = classify(row.text)
    same += category == row.ai_category
    gap = max(gap, abs(confidence - row.confidence))

print(f"Same category as Colab: {same} out of {len(rows)}")
print(f"Biggest confidence difference: {gap:.3f}")