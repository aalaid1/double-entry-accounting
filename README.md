# Double Entry Accounting

Post balanced entries in Python and reconcile an integer-cent ledger with trial and financial statements.

Follow a fictional photography studio from journal to financial statements. `books.py` maps a six-account chart to ledger postings in integer cents. It validates each pair, calculates a trial balance and checks assets against liabilities plus equity including current earnings.

[![double-entry-accounting desktop view](docs/desktop.png)](docs/desktop.png)

[Mobile view](docs/mobile.png)

## Getting started

Python 3.9+ standard library.

```sh
python books.py journal.csv
```

Copy the sample journal and append a row per transaction using the exact chart names. Dates use YYYY-MM-DD. Debit and credit amounts are unsigned USD. The sample earns 184.50 and ends with 2734.50 in assets.

## Walkthrough

Start `python server.py` and open http://127.0.0.1:8000. Post a service fee by debiting Cash and crediting Service fees. Inspect both ledger accounts, switch to Trial balance and export JSON. Removal recalculates the entire journal. No files are updated and refreshing resets the sample.

## Verification

Use Python 3.10+, Node.js and Chromium on Linux. Run `python -m pip install -r requirements-dev.txt` in a virtual environment. Set `CHROMIUM` if the executable is outside /usr/bin/chromium. `python capture.py` checks basic labels, focus, images and responsive width and refreshes the two screenshots.

```sh
python -m unittest test_books && node --check app.js && python test_ui.py
```

## Limits and privacy

Use fictional data only. This educational application is not certified accounting software. A balanced journal can still misclassify a transaction. One period and simple two-line entries only. Future work could add compound entries.

Private portfolio. No license is granted.

## Academic context

**ACCT-223 — Principles of Accounting I** · Rockford University

An independent portfolio implementation inspired by coursework, developed with AI assistance. It was never submitted as a course assignment.
