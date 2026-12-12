import csv
import os
import calendar
from datetime import datetime

FILENAME = "expenses.csv"
FIELDS = ["date", "category", "amount"]

SAMPLE = [
    ("2026-11-01", "Rent", 8000), ("2026-11-02", "Food", 250),
    ("2026-11-03", "Transport", 120), ("2026-11-05", "Food", 180),
    ("2026-11-06", "Entertainment", 400), ("2026-11-08", "Utilities", 950),
    ("2026-11-09", "Food", 320), ("2026-11-10", "Transport", 80),
    ("2026-11-12", "Shopping", 1500), ("2026-11-14", "Food", 210),
    ("2026-11-15", "Health", 600), ("2026-11-18", "Transport", 150),
    ("2026-11-20", "Entertainment", 350), ("2026-11-22", "Food", 275),
    ("2026-11-25", "Shopping", 900), ("2026-11-28", "Utilities", 300),
]


def load_expenses(filename):
    expenses = []
    if os.path.exists(filename):
        with open(filename, newline="") as f:
            for row in csv.DictReader(f):
                expenses.append({"date": row["date"], "category": row["category"],
                                 "amount": float(row["amount"])})
    return expenses


def save_expenses(expenses, filename):
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for e in expenses:
            writer.writerow({"date": e["date"], "category": e["category"],
                             "amount": f"{e['amount']:.2f}"})


def add_expense(expenses, date, category, amount):
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return "Invalid date. Use YYYY-MM-DD."
    category = category.strip().title()
    if not category:
        return "Category cannot be empty."
    try:
        amount = float(amount)
    except ValueError:
        return "Amount must be a number."
    if amount <= 0:
        return "Amount must be greater than 0."
    expenses.append({"date": date, "category": category, "amount": amount})
    return f"Added: {date} {category} {amount:.2f}"


def show_all(expenses):
    if not expenses:
        print("No expenses yet.")
        return
    for i, e in enumerate(sorted(expenses, key=lambda x: x["date"]), 1):
        print(f"{i:>2}. {e['date']}  {e['category']:<14}{e['amount']:>9.2f}")
    print(f"{len(expenses)} expenses, total {sum(e['amount'] for e in expenses):.2f}")


def totals_by_category(expenses):
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    return totals


def monthly_summary(expenses, month):
    try:
        first = datetime.strptime(month, "%Y-%m")
    except ValueError:
        return "invalid"
    chosen = [e for e in expenses if e["date"].startswith(month)]
    if not chosen:
        return None
    totals = totals_by_category(chosen)
    total = sum(totals.values())
    top = max(totals, key=totals.get)
    days = calendar.monthrange(first.year, first.month)[1]
    return {"count": len(chosen), "total": total, "top": top,
            "top_amount": totals[top], "days": days, "average": total / days}


def load_sample(expenses):
    added = 0
    for date, category, amount in SAMPLE:
        record = {"date": date, "category": category, "amount": float(amount)}
        if record not in expenses:
            expenses.append(record)
            added += 1
    return added


def main():
    expenses = load_expenses(FILENAME)
    print(f"Loaded {len(expenses)} expenses from {FILENAME}")
    while True:
        print("\n1.Add 2.All 3.Category 4.Month 5.Sample 6.Exit")
        choice = input("Choice: ")
        if choice == "1":
            msg = add_expense(expenses, input("Date (YYYY-MM-DD): "),
                              input("Category: "), input("Amount: "))
            print(msg)
            if msg.startswith("Added"):
                save_expenses(expenses, FILENAME)
        elif choice == "2":
            show_all(expenses)
        elif choice == "3":
            totals = totals_by_category(expenses)
            for cat in sorted(totals, key=totals.get, reverse=True):
                print(f"{cat:<14}{totals[cat]:>9.2f}")
            if not totals:
                print("No expenses yet.")
        elif choice == "4":
            month = input("Month (YYYY-MM): ")
            s = monthly_summary(expenses, month)
            if s == "invalid":
                print("Invalid month. Use YYYY-MM.")
            elif s is None:
                print(f"No expenses found for {month}.")
            else:
                print(f"Summary for {month}")
                print(f"Expenses entered : {s['count']}")
                print(f"Total spent      : {s['total']:.2f}")
                print(f"Highest category : {s['top']} ({s['top_amount']:.2f}, "
                      f"{s['top_amount'] / s['total'] * 100:.1f}%)")
                print(f"Average per day  : {s['average']:.2f} (over {s['days']} days)")
        elif choice == "5":
            n = load_sample(expenses)
            save_expenses(expenses, FILENAME)
            print(f"Loaded {n} sample expenses.")
        elif choice == "6":
            save_expenses(expenses, FILENAME)
            print(f"Saved {len(expenses)} expenses to {FILENAME}. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1-6.")


if __name__ == "__main__":
    main()
