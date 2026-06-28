"""
╔══════════════════════════════════════════════════════════╗
║         STOCK PORTFOLIO TRACKER — CodeAlpha              ║
║          Python Programming Internship                   ║
║              Intern : Bhuva Viraj Dinesh                 ║
║              ID     : CA/DF1/102864                      ║
╚══════════════════════════════════════════════════════════╝

Features:
  • Add / remove / update holdings interactively
  • Real-time-style P&L with simulated price fluctuation
  • Sector-wise allocation breakdown
  • Terminal bar chart for portfolio distribution
  • Price alerts (set a target; get notified on next refresh)
  • Export to CSV + JSON
  • Persistent portfolio saved locally (JSON)
"""

import json, csv, os, random, time
from datetime import datetime

# ── ANSI colours ───────────────────────────────────────────────────────────────
class C:
    R = "\033[91m"; G = "\033[92m"; Y = "\033[93m"
    B = "\033[94m"; M = "\033[95m"; CY= "\033[96m"
    BO= "\033[1m";  DI= "\033[2m";  RE= "\033[0m"

def r(s): return f"{C.R}{s}{C.RE}"
def g(s): return f"{C.G}{s}{C.RE}"
def y(s): return f"{C.Y}{s}{C.RE}"
def b(s): return f"{C.B}{s}{C.RE}"
def cy(s):return f"{C.CY}{s}{C.RE}"
def bo(s):return f"{C.BO}{s}{C.RE}"
def di(s):return f"{C.DI}{s}{C.RE}"

PORTFOLIO_FILE = "portfolio.json"

# ── Master stock list with sector & base price (INR) ──────────────────────────
MASTER = {
    # Indian
    "RELIANCE": {"name": "Reliance Industries",  "sector": "Energy",      "price": 2952.00},
    "TCS":      {"name": "Tata Consultancy",      "sector": "IT",          "price": 3821.00},
    "INFY":     {"name": "Infosys Ltd",           "sector": "IT",          "price": 1583.00},
    "HDFC":     {"name": "HDFC Bank",             "sector": "Finance",     "price": 1724.00},
    "WIPRO":    {"name": "Wipro Ltd",             "sector": "IT",          "price": 482.00},
    "TITAN":    {"name": "Titan Company",         "sector": "Consumer",    "price": 3450.00},
    "BAJFINANCE":{"name":"Bajaj Finance",         "sector": "Finance",     "price": 6870.00},
    "ITC":      {"name": "ITC Ltd",               "sector": "FMCG",        "price": 452.00},
    "ONGC":     {"name": "ONGC Ltd",              "sector": "Energy",      "price": 273.00},
    "ZOMATO":   {"name": "Zomato Ltd",            "sector": "Consumer",    "price": 198.00},
    # US (prices in INR equiv)
    "AAPL":     {"name": "Apple Inc",             "sector": "Tech",        "price": 18450.00},
    "TSLA":     {"name": "Tesla Inc",             "sector": "EV",          "price": 21100.00},
    "GOOGL":    {"name": "Alphabet (Google)",     "sector": "Tech",        "price": 14620.00},
    "MSFT":     {"name": "Microsoft Corp",        "sector": "Tech",        "price": 37600.00},
    "AMZN":     {"name": "Amazon.com Inc",        "sector": "E-Commerce",  "price": 16900.00},
    "NVDA":     {"name": "NVIDIA Corp",           "sector": "Semiconductors","price":105000.00},
    "META":     {"name": "Meta Platforms",        "sector": "Tech",        "price": 55000.00},
}

# ── Portfolio file helpers ─────────────────────────────────────────────────────
def load_portfolio() -> dict:
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE) as f:
            return json.load(f)
    return {"holdings": {}, "alerts": {}}

def save_portfolio(pf: dict):
    with open(PORTFOLIO_FILE, "w") as f:
        json.dump(pf, f, indent=2)

# ── Simulated live price (±0.5 % random walk) ─────────────────────────────────
def live_price(symbol: str) -> float:
    base = MASTER[symbol]["price"]
    return round(base * (1 + random.uniform(-0.005, 0.005)), 2)

# ── Terminal bar chart ─────────────────────────────────────────────────────────
def bar_chart(holdings: dict, current_prices: dict, total: float):
    print(bo(cy("\n  📊  PORTFOLIO DISTRIBUTION\n")))
    BAR_WIDTH = 30
    for sym, h in sorted(holdings.items(), key=lambda x: -x[1]["qty"] * current_prices[x[0]]):
        val   = h["qty"] * current_prices[sym]
        pct   = val / total if total else 0
        filled= int(pct * BAR_WIDTH)
        bar   = g("█" * filled) + di("░" * (BAR_WIDTH - filled))
        print(f"  {sym:<12} {bar}  {pct*100:5.1f}%  ₹{val:>12,.2f}")
    print()

# ── Sector breakdown ───────────────────────────────────────────────────────────
def sector_breakdown(holdings: dict, current_prices: dict, total: float):
    sectors: dict = {}
    for sym, h in holdings.items():
        sec = MASTER[sym]["sector"]
        sectors[sec] = sectors.get(sec, 0) + h["qty"] * current_prices[sym]
    print(bo(cy("  🏭  SECTOR ALLOCATION\n")))
    for sec, val in sorted(sectors.items(), key=lambda x: -x[1]):
        pct = val / total * 100 if total else 0
        print(f"  {sec:<18} ₹{val:>12,.2f}   ({pct:.1f}%)")
    print()

# ── Main dashboard ─────────────────────────────────────────────────────────────
def show_dashboard(pf: dict):
    holdings = pf["holdings"]
    alerts   = pf.get("alerts", {})
    if not holdings:
        print(y("\n  Portfolio is empty. Add stocks first.\n"))
        return

    current_prices = {sym: live_price(sym) for sym in holdings}
    rows = []
    total_invested = 0
    total_current  = 0
    triggered_alerts = []

    for sym, h in holdings.items():
        cp   = current_prices[sym]
        bp   = h["buy_price"]
        qty  = h["qty"]
        invested = bp * qty
        current  = cp * qty
        pl       = current - invested
        pl_pct   = (pl / invested * 100) if invested else 0
        rows.append((sym, qty, bp, cp, invested, current, pl, pl_pct))
        total_invested += invested
        total_current  += current

        # alert check
        if sym in alerts:
            tgt = alerts[sym]
            if cp >= tgt:
                triggered_alerts.append((sym, cp, tgt))

    total_pl     = total_current - total_invested
    total_pl_pct = (total_pl / total_invested * 100) if total_invested else 0

    os.system("cls" if os.name == "nt" else "clear")
    now = datetime.now().strftime("%d %b %Y  %H:%M:%S")
    print(bo(cy(f"""
  ╔══════════════════════════════════════════════════════════════════════╗
  ║            📈  STOCK PORTFOLIO TRACKER  |  CodeAlpha                ║
  ║                    Bhuva Viraj Dinesh  •  {now}              ║
  ╚══════════════════════════════════════════════════════════════════════╝
""")))

    # ── Alerts ────────────────────────────────────────────────────────────────
    for sym, cp, tgt in triggered_alerts:
        print(y(f"  🔔  ALERT: {sym} hit your target of ₹{tgt:,.2f}  (Current: ₹{cp:,.2f})"))
    if triggered_alerts:
        print()

    # ── Holdings table ────────────────────────────────────────────────────────
    hdr = f"  {'Symbol':<12}{'Qty':>5}  {'Buy ₹':>10}  {'Now ₹':>10}  {'Invested':>13}  {'Current':>13}  {'P&L':>12}  {'%':>7}"
    print(bo(hdr))
    print("  " + "─" * 90)

    for sym, qty, bp, cp, inv, cur, pl, pl_pct in rows:
        colour = g if pl >= 0 else r
        arrow  = "▲" if pl >= 0 else "▼"
        print(
            f"  {cy(sym):<20}"   # sym padded
            f"{qty:>5}  "
            f"₹{bp:>10,.2f}  "
            f"₹{cp:>10,.2f}  "
            f"₹{inv:>12,.2f}  "
            f"₹{cur:>12,.2f}  "
            f"{colour(f'{arrow} ₹{abs(pl):>10,.2f}')}  "
            f"{colour(f'{pl_pct:>+6.2f}%')}"
        )

    print("  " + "─" * 90)
    total_colour = g if total_pl >= 0 else r
    print(
        f"  {bo('TOTAL'):<20}"
        f"{'':>5}  {'':>12}  {'':>12}  "
        f"₹{total_invested:>12,.2f}  "
        f"₹{total_current:>12,.2f}  "
        f"{total_colour(f'₹{total_pl:>+12,.2f}')}  "
        f"{total_colour(f'{total_pl_pct:>+6.2f}%')}"
    )
    print()

    bar_chart(holdings, current_prices, total_current)
    sector_breakdown(holdings, current_prices, total_current)

# ── Add / remove helpers ───────────────────────────────────────────────────────
def add_stock(pf: dict):
    print(bo(cy("\n  Available Stocks:\n")))
    for i, (sym, info) in enumerate(MASTER.items(), 1):
        print(f"  {i:>2}. {cy(sym):<12} {info['name']:<28} {info['sector']:<15} ₹{info['price']:>10,.2f}")

    sym = input("\n  Enter stock symbol: ").strip().upper()
    if sym not in MASTER:
        print(r(f"  '{sym}' not found.")); return

    try:
        qty = int(input(f"  Quantity to buy: ").strip())
        if qty <= 0: raise ValueError
    except ValueError:
        print(r("  Invalid quantity.")); return

    buy_price = MASTER[sym]["price"]
    cost      = qty * buy_price

    if sym in pf["holdings"]:
        # Average down / up
        h = pf["holdings"][sym]
        total_qty   = h["qty"] + qty
        avg_price   = (h["qty"] * h["buy_price"] + cost) / total_qty
        pf["holdings"][sym] = {"qty": total_qty, "buy_price": round(avg_price, 2)}
        print(g(f"  Updated {sym}: {total_qty} shares @ avg ₹{avg_price:,.2f}"))
    else:
        pf["holdings"][sym] = {"qty": qty, "buy_price": buy_price}
        print(g(f"  Added {qty} × {sym} @ ₹{buy_price:,.2f}  (Cost: ₹{cost:,.2f})"))
    save_portfolio(pf)

def remove_stock(pf: dict):
    if not pf["holdings"]:
        print(y("  No holdings to remove.")); return
    sym = input("  Symbol to remove: ").strip().upper()
    if sym not in pf["holdings"]:
        print(r(f"  {sym} not in portfolio.")); return
    confirm = input(y(f"  Remove all {sym}? (y/n): ")).strip().lower()
    if confirm == "y":
        del pf["holdings"][sym]
        save_portfolio(pf)
        print(g(f"  {sym} removed."))

def set_alert(pf: dict):
    sym = input("  Symbol for alert: ").strip().upper()
    if sym not in MASTER:
        print(r("  Symbol not found.")); return
    try:
        target = float(input(f"  Target price for {sym} (₹): ").strip())
    except ValueError:
        print(r("  Invalid price.")); return
    pf.setdefault("alerts", {})[sym] = target
    save_portfolio(pf)
    print(g(f"  Alert set: {sym} @ ₹{target:,.2f}"))

def export_data(pf: dict):
    holdings = pf["holdings"]
    if not holdings:
        print(y("  Nothing to export.")); return

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    # CSV
    csv_file = f"portfolio_{ts}.csv"
    with open(csv_file, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Symbol", "Company", "Sector", "Qty", "Buy Price (₹)", "Current Price (₹)",
                    "Invested (₹)", "Current Value (₹)", "P&L (₹)", "P&L %"])
        for sym, h in holdings.items():
            cp  = live_price(sym)
            inv = h["qty"] * h["buy_price"]
            cur = h["qty"] * cp
            pl  = cur - inv
            pl_pct = pl / inv * 100 if inv else 0
            w.writerow([sym, MASTER[sym]["name"], MASTER[sym]["sector"],
                        h["qty"], h["buy_price"], cp, round(inv,2),
                        round(cur,2), round(pl,2), round(pl_pct,2)])

    # JSON
    json_file = f"portfolio_{ts}.json"
    with open(json_file, "w") as f:
        json.dump(pf, f, indent=2)

    print(g(f"  Exported → {csv_file}  &  {json_file}"))

# ── Menu ───────────────────────────────────────────────────────────────────────
def main():
    pf = load_portfolio()
    while True:
        os.system("cls" if os.name == "nt" else "clear")
        show_dashboard(pf)
        print(bo(cy("  ══ MENU ══")))
        print(f"  {cy('1')} Add stock     {cy('2')} Remove stock")
        print(f"  {cy('3')} Set alert     {cy('4')} Export (CSV + JSON)")
        print(f"  {cy('5')} Refresh       {cy('6')} Quit\n")
        choice = input("  Choice: ").strip()

        if   choice == "1": add_stock(pf)
        elif choice == "2": remove_stock(pf)
        elif choice == "3": set_alert(pf)
        elif choice == "4": export_data(pf)
        elif choice == "5": pf = load_portfolio()
        elif choice == "6":
            print(bo(cy("\n  CodeAlpha Python Internship — Portfolio Tracker  🎓\n")))
            break
        else:
            print(y("  Invalid option."))

        if choice not in ("5", "6"):
            input(di("\n  Press Enter to continue..."))

if __name__ == "__main__":
    main()
