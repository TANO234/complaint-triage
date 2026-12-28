# AI Complaint Triage (in progress)

A tool that sorts bank complaints by topic, flags urgent ones and sends unclear ones to a person. The goal is for AI to suggest a category and a first reply, with a person always approving it before anything is sent.

## What works now
- An n8n workflow: the complaint form sends each complaint to the trained model through FastAPI (`api.py`)
- The category, confidence, urgent flag and status are saved
- Anything below 0.6 confidence is marked for human review
- The urgent flag comes from a short list of words such as "fraud" and "evict"
- A cleaned dataset of about 24,000 complaints in six categories
- A trained and tested model that averages a simple model and RoBERTa
- A Streamlit approval screen (`app.py`): a person sees the complaint and the AI's category and confidence, corrects the category if needed, and approves a draft reply
- The draft replies are fixed templates, not written by AI, and nothing is sent to customers
- Complaints and decisions are saved in a local SQLite database (`store.py`)

## Results so far
- Final test on 2,400 unseen US complaints, run once
- Simple model (TF-IDF with logistic regression): macro F1 0.845, accuracy 84.5%
- RoBERTa: macro F1 0.858, accuracy 85.9%
- Final model (average of both): macro F1 0.866, accuracy 86.7%
- With a 0.6 confidence limit, chosen before the final test, the AI labels 86% of complaints and is right 91.7% of the time. The other 14% go to a person
- DistilBERT was also tried and scored about the same as the simple model on the tuning data (0.840 and 0.838), so it was not used
- Main weakness: bank account and money transfer complaints were mixed up 96 times out of 320 mistakes

## Still to build
- A results dashboard

## Data
Complaint text comes from the US Consumer Financial Protection Bureau's public archive, received September 2023 to March 2024. The data files are not included here.

Categories: bank account, credit card, debt collection, loan, money transfer and mortgage.

## How to run it
The data and trained model files are not included. You must create them first with the scripts and notebook. You need Python (with pandas, scikit-learn, joblib, PyTorch, Transformers, FastAPI, Uvicorn and Streamlit) and n8n on the same computer.

1. Download the complaint export from the CFPB archive into a folder called `complaint-data` in your home folder. `clean_data.py` expects the name `CCDB_Export_5_September_2023_through_March_2024.csv`.
2. Run `python clean_data.py`, then `python prepare_data.py`.
3. Run `train_models.ipynb` in Google Colab with a GPU, using the files in `complaint-data/clean/ready`. Unzip the downloaded `complaint-model-roberta.zip` into `complaint-data/complaint-model-roberta`.
4. Start the API from the project folder: `uvicorn api:app --port 8000`. The first start also trains and saves the simple model.
5. In n8n, create a data table called `complaints` with the columns `complaint`, `category`, `confidence` (number), `urgent` (true/false) and `status`. Import `complaint-triage-workflow.json`, select that table in the "Insert row" step, and run the form.
6. In a second terminal, from the project folder, run `streamlit run app.py` to open the approval screen. Complaints sent to the API appear there. Reload the page to see new ones.

`check_model.py` is optional. It compares the model's answers on your computer with `test_results.csv` from the notebook.

## Known limits
- The data is from the US, so UK complaints may differ. A separate test on UK-style synthetic complaints is planned.
- Credit reporting complaints are left out. They made up about 71% of complaints with text in the source file.
- The dataset is balanced, so it does not match how often each complaint type happens in real life.
