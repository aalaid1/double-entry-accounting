"""Single-period journal. Internal balances are debit-positive integer cents."""
import argparse
import csv
import re
from datetime import date

CHART = {
    "Cash": "assets", "Equipment": "assets", "Payables": "liabilities",
    "Capital": "equity", "Service fees": "revenue", "Rent": "expenses",
}


def cents(value):
    if not re.fullmatch(r"[0-9]{1,12}(\.[0-9]{1,2})?", value):
        raise ValueError("use a positive decimal with at most two places")
    whole, _, fraction = value.partition(".")
    return int(whole) * 100 + int(fraction.ljust(2, "0"))


def display(amount):
    return f"{'-' if amount < 0 else ''}{abs(amount)//100}.{abs(amount)%100:02}"


def post(rows):
    ledger = {name: [] for name in CHART}
    for line, row in enumerate(rows, 2):
        try:
            day, memo, debit, dr, credit, cr = row
            date.fromisoformat(day)
            amount = cents(dr)
            if not memo.strip() or debit == credit or debit not in CHART or credit not in CHART:
                raise ValueError("check memo and accounts")
            if not amount or amount != cents(cr):
                raise ValueError("debits and credits must match and be positive")
        except ValueError as error:
            raise ValueError(f"record {line}: {error}") from error
        ledger[debit].append((day, memo, amount))
        ledger[credit].append((day, memo, -amount))
    return ledger


def statements(ledger):
    balances = {name: sum(row[2] for row in lines) for name, lines in ledger.items()}
    totals = {kind: 0 for kind in CHART.values()}
    for name, amount in balances.items():
        kind = CHART[name]
        totals[kind] += amount if kind in ("assets", "expenses") else -amount
    totals["income"] = totals["revenue"] - totals["expenses"]
    totals["closing equity"] = totals["equity"] + totals["income"]
    if sum(balances.values()) or totals["assets"] != totals["liabilities"] + totals["closing equity"]:
        raise ValueError("accounting equation failed")
    return balances, totals


def report(ledger):
    balances, totals = statements(ledger)
    print("GENERAL LEDGER · debit positive")
    for account, lines in ledger.items():
        print(account, CHART[account])
        for day, memo, amount in lines:
            print(" ", day, memo, display(amount))
    print("TRIAL BALANCE            Debit       Credit")
    for account, amount in balances.items():
        print(f"{account:20} {display(max(amount, 0)):>10} {display(max(-amount, 0)):>12}")
    trial = sum(max(amount, 0) for amount in balances.values())
    print(f"{'Total':20} {display(trial):>10} {display(trial):>12}")
    for title, keys in [
        ("INCOME STATEMENT", ["revenue", "expenses", "income"]),
        ("BALANCE SHEET", ["assets", "liabilities", "closing equity"]),
    ]:
        print(title)
        for key in keys:
            print(key, display(totals[key]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("journal")
    args = parser.parse_args()
    try:
        with open(args.journal, newline="", encoding="utf-8") as source:
            reader = csv.reader(source, strict=True)
            if next(reader, []) != "date memo debit dr credit cr".split():
                raise ValueError("expected date,memo,debit,dr,credit,cr")
            report(post(reader))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
