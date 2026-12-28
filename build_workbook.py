"""Before / after workbook for the client. Totals in the Summary sheet are live formulas."""
import datetime as dt
from pathlib import Path
from sheet_kit import *
from clean_orders import run, load, to_date, FIELDS
D = Path(__file__).parent; OUT = D / "Data_Cleaning_Before_After.xlsx"; clean, review, log, st = run(D / "data/messy_orders.csv"); raw = load(D / "data/messy_orders.csv")
k = Kit(OUT, "Data cleaning, before and after"); W = [11, 18, 20, 30, 17, 24, 9, 12, 12, 13]; T = ["Order ID", "Order date", "Customer", "Email", "Country", "Product", "Qty", "Unit price", "Total", "Status"]
su = k.sheet("Summary", [2] + [15] * 8 + [2], TEAL); a = k.sheet("After", W, TEAL); b = k.sheet("Before", W, AMBER); rv = k.sheet("Needs review", W + [34], AMBER); lg = k.sheet("Change log", [8, 12, 13, 30, 30, 26], GREY)
k.title(b, "Before", "The file as it was received", 9); k.header(b, 3, 0, ["Order ID ", "order date", "CUSTOMER", "E-mail", "Country", "Product Name", "Qty.", "Unit Price", "Total ", "status"], bg=AMBER, align="left")
bad = k.cell(bg_color="#FCE9D2")
from clean_orders import clean_row
seen = set()
for i, r in enumerate(raw):
    c, why = clean_row(r); rep = c["order_id"] in seen or not r["order_id"]; seen.add(c["order_id"])
    for j, f in enumerate(FIELDS): b.write_string(4+i, j, r[f], k.cell(bg_color="#F9D9D6") if rep else bad if c[f] != r[f] or not r[f] else k.cell())
b.write("A3", "Orange = cell to correct, red = repeated or empty row", k.fmt(font_color=GREY, font_size=10))
def table(ws, title, sub, rows, extra=()):
    k.title(ws, title, sub, 9 + len(extra)); k.header(ws, 3, 0, T + list(extra))
    for i, r in enumerate(rows):
        for j, f in enumerate(FIELDS + (["reason"] if extra else [])):
            v = r[f]
            if f == "order_date" and to_date(v): ws.write_datetime(4+i, j, dt.datetime.fromisoformat(v), k.cell("yyyy-mm-dd", align="left"))
            elif f in ("qty", "unit_price", "total") and v: ws.write_number(4+i, j, float(v), k.cell("0" if f == "qty" else "#,##0.00"))
            else: ws.write(4+i, j, v, k.cell())
    ws.freeze_panes(4, 1); ws.autofilter(3, 0, 3 + len(rows), 9 + len(extra))
table(a, "After", "One spelling, real dates and numbers, no repeats", clean); table(rv, "Needs review", "Not guessed: the owner decides", review, ["Reason"]); b.freeze_panes(4, 1)
k.title(lg, "Change log", "Every corrected cell, old and new value", 5); k.header(lg, 3, 0, ["Line", "Order ID", "Column", "Before", "After", "Action"], align="left")
for i, r in enumerate(log):
    for j, v in enumerate(r): lg.write(4+i, j, v, k.cell())
lg.freeze_panes(4, 0); lg.autofilter(3, 0, 3 + len(log), 5)
Z = 4 + len(clean); L = 4 + len(log)
k.title(su, "Messy order list, cleaned", "Before and after summary", 9); su.set_row(2, 8)
B = 4 + len(raw)
k.card(su, 3, 1, 2, "Rows received", f"=ROWS(Before!A5:A{B})", "#,##0", "as exported"); k.card(su, 3, 3, 2, "Rows removed", f"=COUNTIF('Change log'!F5:F{L},\"*removed\")", "0", "empty or repeated")
k.card(su, 3, 5, 2, "Cells corrected", f"=COUNTA('Change log'!A5:A{L})-COUNTIF('Change log'!C5:C{L},\"row\")", "#,##0", "all listed in the log"); k.card(su, 3, 7, 2, "Rows to review", f"=COUNTA('Needs review'!A5:A{4+len(review)})", "0", "with the reason")
k.section(su, 7, 1, 4, "Orders by country"); k.header(su, 8, 1, ["Country", "Spellings before", "Orders after", "Value"]); k.section(su, 7, 6, 8, "Cells corrected per column"); k.header(su, 8, 6, ["Column", "Cells", ""])
from clean_orders import COUNTRIES, STATUSES
for i, c in enumerate(COUNTRIES):
    e = 10 + i; su.write(e-1, 1, c, k.cell()); su.write(e-1, 2, len({r["country"] for r in raw if clean_row(r)[0]["country"] == c}), k.cell("0"))
    k.f(su, f"D{e}", f"=COUNTIF(After!$E$5:$E${Z},B{e})", k.cell("0")); k.f(su, f"E{e}", f"=SUMIFS(After!$I$5:$I${Z},After!$E$5:$E${Z},B{e})", k.cell('"$"#,##0'))
su.write("B15", "Total", k.cell(bold=True, bg_color=LIGHT))
for c, n in zip("CDE", ("0", "0", '"$"#,##0')): k.f(su, f"{c}15", f"=SUM({c}10:{c}14)", k.cell(n, bold=True, bg_color=LIGHT))
cols = sorted([f for f in FIELDS if st["f_" + f]], key=lambda f: -st["f_" + f])
for i, f in enumerate(cols): e = 10 + i; su.write(e-1, 6, f, k.cell()); k.f(su, f"H{e}", f"=COUNTIF('Change log'!$C$5:$C${L},G{e})", k.cell("0")); k.f(su, f"I{e}", f'=REPT("|",ROUND(H{e}/8,0))', k.fmt(font_color=TEAL, font_name="Arial", bold=True))
su.write("B17", "Status after cleaning", k.fmt(bold=True, font_color=NAVY))
for i, s in enumerate(STATUSES): su.write(17+i, 1, s, k.cell()); k.f(su, f"C{18+i}", f"=COUNTIF(After!$J$5:$J${Z},B{18+i})", k.cell("0"))
su.fit_to_pages(1, 1); su.activate(); k.close(); print(OUT)
