from pathlib import Path
import re

import joblib
import pandas as pd
import torch
from fastapi import FastAPI
from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from store import add_review

LIMIT = 0.6
URGENT_WORDS = ["fraud", "scam", "stole", "evict", "foreclos", "homeless"]
DATA = Path.home() / "complaint-data"
SIMPLE_FILE = DATA / "simple-model.joblib"
ROBERTA_FOLDER = DATA / "complaint-model-roberta"


def load_simple():
    if SIMPLE_FILE.exists():
        return joblib.load(SIMPLE_FILE)
    print("Training the simple model once...")
    train = pd.read_csv(DATA / "clean" / "ready" / "train.csv")
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=100_000, sublinear_tf=True),
        LogisticRegression(max_iter=1000),
    )
    model.fit(train["text"], train["category"])
    joblib.dump(model, SIMPLE_FILE)
    return model


simple = load_simple()
tokenizer = AutoTokenizer.from_pretrained(ROBERTA_FOLDER)
roberta = AutoModelForSequenceClassification.from_pretrained(ROBERTA_FOLDER).eval()
names = [roberta.config.id2label[i] for i in range(roberta.config.num_labels)]
assert names == list(simple.classes_), "The two models use different categories"


def classify(text):
    """Average both models and return the best category and its confidence."""
    inputs = tokenizer(text, truncation=True, max_length=512, return_tensors="pt")
    with torch.no_grad():
        p_roberta = torch.softmax(roberta(**inputs).logits[0], dim=0).numpy()
    p = (simple.predict_proba([text])[0] + p_roberta) / 2
    best = int(p.argmax())
    return names[best], float(p[best])


app = FastAPI(title="Complaint Triage")


class Complaint(BaseModel):
    complaint: str = Field(min_length=1, max_length=20_000)


@app.get("/")
def home():
    return {"status": "ready"}


@app.post("/triage")
def triage(item: Complaint):
    text = re.sub(r"\s+", " ", item.complaint).strip()
    category, confidence = classify(text)
    result = {
        "complaint": text,
        "category": category,
        "confidence": round(confidence, 3),
        "urgent": any(word in text.lower() for word in URGENT_WORDS),
        "status": "Awaiting approval" if confidence >= LIMIT else "Needs human review",
    }
    add_review(result)
    return result
