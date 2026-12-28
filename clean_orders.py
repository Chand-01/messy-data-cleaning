"""Cleans a messy order export. Standard library only.

    python clean_orders.py data/messy_orders.csv output

Writes cleaned_orders.csv, needs_review.csv, change_log.csv and REPORT.md.
Rule: fix what has one certain answer, never guess the rest, log every change.
"""
import csv, re, sys, difflib, datetime as dt
from collections import Counter
from pathlib import Path

FIELDS = ["order_id", "order_date", "customer", "email", "country", "product", "qty", "unit_price", "total", "status"]
COUNTRIES = {"United Kingdom": ["uk", "gb"], "United States": ["us", "usa"], "Germany": ["de"], "Canada": ["ca"], "Australia": ["aus", "au"]}
STATUSES = {"Delivered": [], "Pending": ["pend"], "Cancelled": ["cancel", "canceled"], "Returned": ["return"]}
PRODUCTS = ["Steel Water Bottle", "LED Desk Lamp", "Laptop Stand", "Travel Backpack", "Cotton Throw Blanket", "Notebook Pack of 5"]
NUMBERS = {w: i for i, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split(), 1)}

def squeeze(s): return re.sub(r"\s+", " ", (s or "").replace("\u00a0", " ")).strip()

def to_date(s):
    """ISO, day/month/year, day.month.year, '5 Nov 2026', 'November 5, 2026' and Excel serial numbers."""
    s = squeeze(s)
    if re.fullmatch(r"\d{5}", s): return (dt.date(1899, 12, 30) + dt.timedelta(int(s))).isoformat()
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%y", "%d.%m.%Y", "%d %b %Y", "%d %B %Y", "%B %d, %Y", "%b %d, %Y"):
        try: return dt.datetime.strptime(s, f).date().isoformat()
        except ValueError: pass
    return None

def to_name(s):
    s = squeeze(s)
    if "," in s: s = " ".join(reversed([p.strip() for p in s.split(",", 1)]))
    return s.title()

def to_choice(s, options):
    """Exact name, known short form, or one clear spelling mistake."""
    key = re.sub(r"[.]", "", squeeze(s)).lower()
    names = {n.lower(): n for n in options}
    for n, short in (options.items() if isinstance(options, dict) else []): names.update({x: n for x in short})
    if key in names: return names[key]
    close = difflib.get_close_matches(key, [n for n in names if len(n) > 4], 1, 0.82)
    return names[close[0]] if close else None

def to_number(s):
    s = squeeze(s).lower()
    if s in NUMBERS: return float(NUMBERS[s])
    m = re.fullmatch(r"(?:usd|\$)?\s*(-?[\d,]+(?:\.\d+)?)\s*(?:usd|pcs)?", s)
    return float(m.group(1).replace(",", "")) if m else None

def clean_row(r):
    """Returns (clean row, list of reasons why a person must look at it)."""
    c, why = dict(r), []
    c["order_id"] = squeeze(r["order_id"]).upper(); c["customer"] = to_name(r["customer"])
    d = to_date(r["order_date"]); c["order_date"] = d or squeeze(r["order_date"])   # keep an unreadable date visible
    if not d: why.append("date missing or impossible")
    c["email"] = re.sub(r"\s", "", r["email"].replace("\u00a0", "")).lower()
    if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", c["email"]): why.append("email missing or invalid")
    for k, o in (("country", COUNTRIES), ("status", STATUSES), ("product", PRODUCTS)):
        c[k] = to_choice(r[k], o) or squeeze(r[k])
        if c[k] not in o: why.append(f"{k} not recognised")
    q, p, t = (to_number(r[k]) for k in ("qty", "unit_price", "total"))
    if q is None or q <= 0 or q != int(q): why.append("quantity missing or not positive")
    if p is None or p <= 0: why.append("price missing")
    good = q and p and q > 0
    if good and t is not None and abs(q * p - t) > 0.01: why.append("total does not match qty x price")
    c["qty"] = str(int(q)) if q is not None else ""; c["unit_price"] = f"{p:.2f}" if p else ""
    c["total"] = f"{t:.2f}" if t is not None else f"{q*p:.2f}" if good else ""
    return c, why

def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f: rows = list(csv.reader(f))
    return [dict(zip(FIELDS, r)) for r in rows[1:]]

def run(path):
    raw = load(path); stats = Counter(rows_in=len(raw)); log, seen, clean, review = [], {}, [], []
    for line, r in enumerate(raw, 2):
        if not any(squeeze(v) for v in r.values()): stats["empty"] += 1; log.append([line, "", "row", "", "", "empty row removed"]); continue
        c, why = clean_row(r)
        if c["order_id"] in seen:
            if {k: v for k, v in c.items()} == seen[c["order_id"]]: stats["duplicates"] += 1; log.append([line, c["order_id"], "row", "", "", "duplicate removed"]); continue
            why.append("same order ID with different values")
        seen.setdefault(c["order_id"], c)
        for k in FIELDS:
            if c[k] != r[k]:
                stats["cells"] += 1; stats["f_" + k] += 1; log.append([line, c["order_id"], k, r[k], c[k], "filled from qty x price" if k == "total" and not squeeze(r[k]) and c[k] else "standardised"])
        (review if why else clean).append(dict(c, reason="; ".join(why)) if why else c)
    clean.sort(key=lambda c: c["order_id"]); review.sort(key=lambda c: c["order_id"]); stats.update(clean=len(clean), review=len(review))
    return clean, review, log, stats

def report(s, clean, review):
    names = {"order_date": "Order date", "customer": "Customer", "email": "Email", "country": "Country", "product": "Product", "qty": "Quantity", "unit_price": "Unit price", "total": "Total", "status": "Status", "order_id": "Order ID"}
    rows = "\n".join(f"| {names[k]} | {s['f_'+k]} |" for k in FIELDS if s["f_" + k]); why = Counter(w for r in review for w in r["reason"].split("; "))
    return f"""# Data cleaning report

**Sample project - fictional data**

## Result
| | Rows |
|---|---|
| Received | {s['rows_in']} |
| Empty rows removed | {s['empty']} |
| Duplicates removed | {s['duplicates']} |
| Clean and ready to use | {s['clean']} |
| Need a decision from the owner | {s['review']} |

{s['cells']} cells were corrected. Every correction is listed in `change_log.csv` with the old and new value.
Total value of the clean orders: ${sum(float(c['total']) for c in clean):,.2f}.

## Cells corrected per column
| Column | Cells |
|---|---|
{rows}

## What was done
- Dates in six formats, including Excel serial numbers, became YYYY-MM-DD. Dates with slashes were read as day/month/year.
- Names, countries, products and statuses now have one spelling each.
- Currency signs and words were removed from prices, so the columns can be summed.
- Missing totals were calculated from quantity x price.
- Repeated orders were removed only when every cleaned value was the same.

## What needs a decision
""" + "\n".join(f"- {n} x {w}" for w, n in why.most_common()) + "\n\nThese rows were not guessed. They are in `needs_review.csv` with the reason.\n"

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "data/messy_orders.csv"; out = Path(sys.argv[2] if len(sys.argv) > 2 else "output"); out.mkdir(exist_ok=True)
    clean, review, log, stats = run(src)
    for name, head, rows in (("cleaned_orders", FIELDS, [[c[k] for k in FIELDS] for c in clean]), ("needs_review", FIELDS + ["reason"], [[c[k] for k in FIELDS + ["reason"]] for c in review]), ("change_log", ["line", "order_id", "column", "before", "after", "action"], log)):
        with open(out / f"{name}.csv", "w", newline="", encoding="utf-8-sig") as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
    (out / "REPORT.md").write_text(report(stats, clean, review), encoding="utf8"); print(dict(stats))
