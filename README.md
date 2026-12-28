# AI Complaint Triage (in progress)

A tool that sorts bank complaints by topic, flags urgent ones and sends unclear ones to a person. The goal is for AI to suggest a category and a first reply, with a person always approving it before anything is sent.

## What works now
- An n8n workflow: complaint form, keyword sorting, urgent flag and saved results
- Unclear complaints are marked for human review
- A cleaned dataset of about 24,000 complaints in six categories
- A trained and tested model that averages a simple model and RoBERTa

The model is not connected to n8n yet. The workflow still uses keyword rules.

## Results so far
- Final test on 2,400 unseen US complaints, run once
- Simple model (TF-IDF with logistic regression): macro F1 0.845, accuracy 84.5%
- RoBERTa: macro F1 0.858, accuracy 85.9%
- Final model (average of both): macro F1 0.866, accuracy 86.7%
- With a 0.6 confidence limit, chosen before the final test, the AI labels 86% of complaints and is right 91.7% of the time. The other 14% go to a person
- DistilBERT was also tried and scored about the same as the simple model on the tuning data (0.840 and 0.838), so it was not used
- Main weakness: bank account and money transfer complaints were mixed up 96 times out of 320 mistakes

## Still to build
- A connection between the model and the n8n workflow
- An approval screen and a results dashboard

## Data
Complaint text comes from the US Consumer Financial Protection Bureau's public archive, received September 2023 to March 2024. The data files are not included here.

Categories: bank account, credit card, debt collection, loan, money transfer and mortgage.

## Known limits
- The data is from the US, so UK complaints may differ. A separate test on UK-style synthetic complaints is planned.
- Credit reporting complaints are left out. They made up about 71% of complaints with text in the source file.
- The dataset is balanced, so it does not match how often each complaint type happens in real life.
