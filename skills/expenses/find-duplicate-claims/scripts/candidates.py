"""Prints pairs of claims that could be one purchase. Usage: candidates.py claims.csv"""

import csv
import sys
from datetime import date
from itertools import combinations

MAX_DAYS = 3

with open(sys.argv[1], newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

for first, second in combinations(rows, 2):
    same = all(first[key] == second[key] for key in ("employee", "merchant", "amount"))
    days = abs((date.fromisoformat(first["date"]) - date.fromisoformat(second["date"])).days)
    if same and days <= MAX_DAYS:
        print(f"{first['id']} + {second['id']}: {first['merchant']}, {first['amount']}, {days} day(s) apart")
