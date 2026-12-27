"""Prints pairs of invoices that could be one invoice. Usage: candidates.py invoices.csv"""

import csv
import sys
from datetime import date
from itertools import combinations

MAX_DAYS = 30

with open(sys.argv[1], newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

for first, second in combinations(rows, 2):
    same = all(first[key] == second[key] for key in ("vendor", "amount"))
    days = abs((date.fromisoformat(first["date"]) - date.fromisoformat(second["date"])).days)
    if same and days <= MAX_DAYS:
        print(f"{first['id']} + {second['id']}: {first['vendor']}, {first['amount']}, {days} day(s) apart")
