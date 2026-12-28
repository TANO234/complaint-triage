# AI Complaint Triage

A tool that sorts bank complaints by topic, flags urgent ones and sends unclear ones to a person. The AI suggests a category, and a person checks it and approves a draft reply. Nothing is sent to customers automatically.

**[View the results dashboard on Tableau Public](https://public.tableau.com/app/profile/tarun.diwakar/viz/AIComplaintTriage/Dashboard1)**

## How it works

```mermaid
flowchart TD
    A[Complaint form] --> B[n8n]
    B --> C[FastAPI]
    C --> D[Simple model + RoBERTa]
    D --> E{At least 60% sure?}
    E -->|Yes| F[AI category suggested]
    E -->|No| G[Marked for human review]
    F --> H[Person checks and approves]
    G --> H
    H --> I[Decision saved]
```

![n8n form titled "Submit a complaint", with one complaint box, a note not to include personal details and a Submit button](images/form.png)

*The complaint form, where each complaint starts.*

![n8n workflow with three connected steps: On form submission, HTTP Request to the local API, and Insert row](images/workflow.png)

*The n8n workflow takes each complaint from the form, sends it to the API and saves the result.*

## What it does
- An n8n workflow: the complaint form sends each complaint to the trained model through FastAPI (`api.py`)
- The category, confidence, urgent flag and status are saved
- Anything below 0.6 confidence is marked for human review
- The urgent flag comes from a short list of words such as "fraud" and "evict"
- A cleaned dataset of about 24,000 complaints in six categories
- A trained and tested model that averages a simple model and RoBERTa
- A Streamlit approval screen (`app.py`), described below
- Complaints and decisions are saved in a local SQLite database (`store.py`)

## The approval screen
The approval screen (`app.py`, built with Streamlit) is where a person makes the final decision.

- It shows one waiting complaint at a time, with urgent ones first
- If the AI is at least 60% sure, its category is already selected and the person can change it
- If it is less sure, no category is selected and the person has to choose one
- Once there is a category, a draft reply appears, which the person can edit before clicking "Approve and save"
- The draft replies are fixed templates, not written by AI
- Approving only saves the decision. Nothing is sent to customers

![Approval screen showing a waiting complaint about bailiff calls, with the AI suggesting Loan at 42% sure and asking the person to choose the category](images/approval.png)

*A made-up complaint the AI is not sure about, waiting for a person to choose the category.*

## Results
- Final test on 2,400 unseen US complaints, run once
- Simple model (TF-IDF with logistic regression): macro F1 0.845, accuracy 84.5%
- RoBERTa: macro F1 0.858, accuracy 85.9%
- Final model (average of both): macro F1 0.866, accuracy 86.7%
- With a 0.6 confidence limit, chosen before the final test, the AI labels 86% of complaints and is right 91.7% of the time. The other 14% go to a person
- On the final test, the AI was right 91.7% of the time on the 2,067 complaints it was sure about, and 55.6% on the 333 it sent to a person.
- DistilBERT was also tried and scored about the same as the simple model on the tuning data (0.840 and 0.838), so it was not used
- Main weakness: bank account and money transfer complaints were mixed up 96 times out of 320 mistakes

![Tableau dashboard with three charts: accuracy for sure and unsure complaints, a table of category mix-ups, and accuracy by category from mortgages (93.25%) to bank accounts (80.25%)](images/dashboard.png)

*Final test results, from the [dashboard on Tableau Public](https://public.tableau.com/app/profile/tarun.diwakar/viz/AIComplaintTriage/Dashboard1).*

## Next step
- A test on UK-style synthetic complaints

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
