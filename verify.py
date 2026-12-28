"""Scores the cleaning script against the original values and checks the workbook totals."""
import csv
from pathlib import Path
import openpyxl
from clean_orders import run, FIELDS
D = Path(__file__).parent; T = {r["order_id"]: r for r in csv.DictReader(open(D / "data/truth.csv", encoding="utf8"))}
clean, review, log, st = run(D / "data/messy_orders.csv"); wrong = [(c["order_id"], f, c[f], T[c["order_id"]][f]) for c in clean for f in FIELDS if c[f] != T[c["order_id"]][f]]
assert not wrong, wrong[:5]
need = {i for i, r in T.items() if r["needs_review"]}; assert {r["order_id"] for r in review} == need; assert {c["order_id"] for c in clean} == set(T) - need and len(clean) + len(review) == len(T)
assert st["rows_in"] == st["empty"] + st["duplicates"] + st["clean"] + st["review"]
wb = openpyxl.load_workbook(D / "Data_Cleaning_Before_After.xlsx", data_only=True); s = wb["Summary"]; val = sum(float(c["total"]) for c in clean)
assert abs(s["E15"].value - val) < 0.01 and s["D15"].value == len(clean) and s["B5"].value == st["rows_in"] and s["D5"].value == st["empty"] + st["duplicates"] and s["F5"].value == st["cells"] and s["H5"].value == len(review)
bad = [(w.title, c.coordinate) for w in wb for l in w.iter_rows() for c in l if isinstance(c.value, str) and c.value.startswith("#")]; assert not bad, bad
print(f"OK: {len(clean)*len(FIELDS)} cleaned cells equal the original values, {len(review)} rows correctly sent to review, value {val:,.2f}, 0 formula errors")
