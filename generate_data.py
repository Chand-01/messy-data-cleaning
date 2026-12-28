"""Creates a clean fictional order list, then damages it the way real exports are damaged.
data/truth.csv is only used by verify.py to score the cleaning script."""
import csv, random, datetime as dt
from pathlib import Path
random.seed(904); D = Path(__file__).parent / "data"
HEAD = ["order_id", "order_date", "customer", "email", "country", "product", "qty", "unit_price", "total", "status"]
FIRST = "Alice Ben Carla David Emma Frank Gina Henry Ines Jack Karen Leo Maria Nick Olga Paul Rosa Sam Tina Umar".split()
LAST = "Adams Baker Clark Diaz Evans Foster Green Hughes Irwin Jones King Lewis Moore Nolan Owens Perez Reed Scott Turner Wood".split()
COUNTRY = {"United Kingdom": ["UK", "U.K.", "united kingdom", "Untied Kingdom"], "United States": ["USA", "U.S.", "united states", "US"], "Germany": ["germany", "DE", "Germny"], "Canada": ["CANADA", "CA", "canada"], "Australia": ["AUS", "australia", "Austrailia"]}
STATUS = {"Delivered": ["delivered", "DELIVERED", "Deliverd"], "Pending": ["pending", "PENDING", "pend."], "Cancelled": ["canceled", "CANCELLED", "cancel"], "Returned": ["returned", "Return", "RETURNED"]}
PRODUCT = {"Steel Water Bottle": 18.0, "LED Desk Lamp": 39.0, "Laptop Stand": 36.0, "Travel Backpack": 64.0, "Cotton Throw Blanket": 45.0, "Notebook Pack of 5": 14.0}
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}

def spaces(s): return random.choice([" " + s, s + "  ", s.replace(" ", "  "), "\u00a0" + s])
def damage(t):
    r = dict(t); d = dt.date.fromisoformat(t["order_date"]); hit = lambda p: random.random() < p
    if hit(.6): r["order_date"] = random.choice([d.strftime("%d/%m/%Y"), f"{d.day} {d:%b %Y}", d.strftime("%d.%m.%y"), f"{d:%B} {d.day}, {d.year}", str((d - dt.date(1899, 12, 30)).days)])
    if hit(.4): r["customer"] = random.choice([t["customer"].upper(), t["customer"].lower(), spaces(t["customer"]), "{1}, {0}".format(*t["customer"].split())])
    if hit(.25): r["email"] = random.choice([t["email"].upper(), " " + t["email"], t["email"].replace("@", " @ ")])
    if hit(.45): r["country"] = random.choice(COUNTRY[t["country"]])
    if hit(.25): r["product"] = random.choice([t["product"].lower(), t["product"].upper(), spaces(t["product"])])
    if hit(.12): r["qty"] = WORDS.get(int(t["qty"]), t["qty"] + " pcs")
    if hit(.35): r["unit_price"] = random.choice(["${}", "USD {}", "{} USD"]).format(t["unit_price"])
    x = float(t["total"])
    if hit(.4): r["total"] = random.choice([f"${x:,.2f}", f"{x:,.2f}", "", "", f"USD {x:.2f}"])
    if hit(.45): r["status"] = random.choice(STATUS[t["status"]])
    return r

if __name__ == "__main__":
    D.mkdir(exist_ok=True); truth = []
    for i in range(420):
        n = f"{random.choice(FIRST)} {random.choice(LAST)}"; p = random.choice(list(PRODUCT)); q = random.choices(range(1, 13), [9, 9, 7, 6, 5, 4, 2, 2, 1, 2, 1, 2])[0]
        truth.append(dict(zip(HEAD, [f"SO-{5001+i}", (dt.date(2026, 7, 1) + dt.timedelta(random.randrange(150))).isoformat(), n, n.lower().replace(" ", ".") + "@example.com", random.choice(list(COUNTRY)), p, str(q), f"{PRODUCT[p]:.2f}", f"{q*PRODUCT[p]:.2f}", random.choices(list(STATUS), [70, 14, 9, 7])[0]])))
    messy = [damage(t) for t in truth]; review = {}
    for i in random.sample(range(420), 13):                       # real problems nobody should guess
        k = random.choice(["email", "qty", "date"]); review[truth[i]["order_id"]] = k
        if k == "email": messy[i]["email"] = random.choice(["", "n/a", truth[i]["email"].replace("@", "")])
        if k == "qty": messy[i]["qty"] = "-" + truth[i]["qty"]; messy[i]["total"] = ""
        if k == "date": messy[i]["order_date"] = random.choice(["31/02/2026", "??", ""])
    dup = [dict(messy[i]) for i in random.sample(range(420), 22)] + [damage(truth[i]) for i in random.sample([j for j in range(420) if truth[j]["order_id"] not in review], 17)]
    rows = messy + dup; random.shuffle(rows)
    for i in sorted(random.sample(range(len(rows)), 9), reverse=True): rows.insert(i, dict.fromkeys(HEAD, ""))
    with open(D / "messy_orders.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["Order ID ", "order date", "CUSTOMER", "E-mail", "Country", "Product Name", "Qty.", "Unit Price", "Total ", "status"]); w.writerows([r[h] for h in HEAD] for r in rows)
    with open(D / "truth.csv", "w", newline="", encoding="utf8") as f: w = csv.writer(f); w.writerow(HEAD + ["needs_review"]); w.writerows([t[h] for h in HEAD] + [review.get(t["order_id"], "")] for t in truth)
    print(len(rows), "messy rows,", len(truth), "true orders,", len(review), "need a person")
