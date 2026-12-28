# AI Complaint Triage (in progress)

A tool that sorts bank complaints by topic, flags urgent ones and sends unclear ones to a person. The goal is for AI to suggest a category and a first reply, with a person always approving it before anything is sent.

## What works now
- An n8n workflow: complaint form, keyword sorting, urgent flag and saved results
- Unclear complaints are marked for human review
- A cleaned dataset of about 24,000 complaints in six categories
- A simple baseline model (TF-IDF with logistic regression)

The n8n workflow still uses keyword rules. The model is not connected to it yet.

## Results so far
The baseline scores a macro F1 of 0.838 on the tuning data (2,370 complaints). This is a development score, not a final test result.

Its most common mistake is mixing up bank account and money transfer complaints.

## Still to build
- A fine-tuned DistilBERT model, compared with the baseline on an unseen test set
- A connection between the model and the n8n workflow
- An approval screen and a results dashboard

## Data
Complaint text comes from the US Consumer Financial Protection Bureau's public archive, received September 2023 to March 2024. The data files are not included here.

Categories: bank account, credit card, debt collection, loan, money transfer and mortgage.

## Known limits
- The data is from the US, so UK complaints may differ. A separate test on UK-style synthetic complaints is planned.
- Credit reporting complaints are left out. They made up about 71% of complaints with text in the source file.
- The dataset is balanced, so it does not match how often each complaint type happens in real life.
