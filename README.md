# Double Entry Accounting

**ACCT-223 — Principles of Accounting I** · Rockford University

Follow a fictional photography studio from journal to financial statements. `books.py` maps a six-account chart to ledger postings in integer cents. It validates each pair, calculates a trial balance and checks assets against liabilities plus equity including current earnings.

This project is an original, AI-assisted portfolio application inspired by concepts studied in a Rockford University course. It was developed independently as a portfolio project and is not presented as a previously submitted academic assignment.

## Run from the repository root

Python 3.9+ standard library.

```sh
python books.py journal.csv
```

Copy the sample journal and append a row per transaction using the exact chart names. Dates use YYYY-MM-DD. Debit and credit amounts are unsigned USD. The sample earns 184.50 and ends with 2734.50 in assets.

## Verification

```sh
python -m unittest
```

## Privacy and limitations

Use fictional data only. This educational application is not certified accounting software. A balanced journal can still misclassify a transaction. One period and simple two-line entries only. Future work could add compound entries.

Private portfolio. No license is granted.
