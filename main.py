#!/usr/bin/env python3
"""Rent vs buy: when does buying overtake renting?

Simulates buying and renting month by month and reports the break-even year.

Usage:
    python main.py

Reads: data/inputs.csv  (key,value)

This is a simplified model. It ignores property taxes, insurance,
maintenance, and rent increases -- see README.md.
"""

import csv
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "inputs.csv")
CHART_FILE = os.path.join(BASE, "charts", "breakeven.png")

YEARS = 15
HOME_APPRECIATION = 0.03      # 3% a year
INVESTMENT_RETURN = 0.05      # renter invests the difference at 5%
CLOSING_COST_PCT = 0.03       # 3% to buy
SELLING_COST_PCT = 0.06       # 6% to sell
MAINTENANCE_PCT = 0.01        # 1% of value a year


def load_inputs(path):
    if not os.path.exists(path):
        print("Data file not found: %s" % path)
        return {}
    out = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            try:
                out[row["key"].strip()] = float(row["value"])
            except (KeyError, TypeError, ValueError):
                continue
    return out


def mortgage_payment(principal, annual_rate, months):
    """Standard amortised monthly payment."""
    if principal <= 0 or months <= 0:
        return 0.0
    r = annual_rate / 12.0
    if r == 0:
        return principal / months
    return principal * r / (1 - (1 + r) ** -months)


def main():
    cfg = load_inputs(DATA_FILE)
    need = ["home_price", "monthly_rent", "down_payment_pct", "mortgage_rate_pct"]
    missing = [k for k in need if k not in cfg]
    if missing:
        print("Missing input(s): %s" % ", ".join(missing))
        print("See README.md for the format of data/inputs.csv.")
        return 0

    price = cfg["home_price"]
    rent = cfg["monthly_rent"]
    down = price * cfg["down_payment_pct"] / 100.0
    rate = cfg["mortgage_rate_pct"] / 100.0
    loan = price - down
    term_months = 30 * 12
    payment = mortgage_payment(loan, rate, term_months)

    print("Rent vs Buy Calculator")
    print("-" * 58)
    print("Home price:        $%s" % format(price, ",.0f"))
    print("Down payment:      $%s (%.1f%%)" % (format(down, ",.0f"), cfg["down_payment_pct"]))
    print("Mortgage:          $%s/mo at %.2f%%" % (format(payment, ",.0f"), cfg["mortgage_rate_pct"]))
    print("Rent alternative:  $%s/mo" % format(rent, ",.0f"))

    balance = loan
    home_value = price
    buyer_net = down + price * CLOSING_COST_PCT  # money already out the door
    renter_pot = down + price * CLOSING_COST_PCT  # renter keeps that cash invested

    breakeven_year = None
    series = []
    for month in range(1, YEARS * 12 + 1):
        interest = balance * rate / 12.0
        principal = min(payment - interest, balance)
        balance -= principal
        home_value *= (1 + HOME_APPRECIATION) ** (1 / 12.0)

        upkeep = home_value * MAINTENANCE_PCT / 12.0
        buy_outflow = payment + upkeep
        rent_outflow = rent
        renter_pot += max(0.0, buy_outflow - rent_outflow)
        renter_pot *= (1 + INVESTMENT_RETURN) ** (1 / 12.0)

        equity = home_value * (1 - SELLING_COST_PCT) - balance
        if month % 12 == 0:
            year = month // 12
            series.append((year, equity, renter_pot))
            if breakeven_year is None and equity > renter_pot:
                breakeven_year = year

    print()
    print("%-6s %14s %16s %10s" % ("Year", "Buyer net", "Renter pot", "Leader"))
    print("-" * 58)
    for year, eq, pot in series:
        leader = "BUY" if eq > pot else "rent"
        print(
            "%-6d %14s %16s %10s"
            % (year, "$%s" % format(eq, ",.0f"), "$%s" % format(pot, ",.0f"), leader)
        )

    print()
    if breakeven_year:
        print("Break-even: buying pulls ahead around year %d." % breakeven_year)
    else:
        print("Within %d years, renting stays ahead on these inputs." % YEARS)
    print("Simplified model -- ignores property tax, insurance, and rent rises.")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return 0

    years = [s[0] for s in series]
    plt.figure(figsize=(10, 6))
    plt.plot(years, [s[1] for s in series], marker="o", label="Buyer net worth")
    plt.plot(years, [s[2] for s in series], marker="o", label="Renter invested")
    if breakeven_year:
        plt.axvline(breakeven_year, color="#c1440e", linestyle="--",
                    label="Break-even (year %d)" % breakeven_year)
    plt.xlabel("Years from purchase")
    plt.ylabel("Net position (USD)")
    plt.title("Rent vs buy: net position over time")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    os.makedirs(os.path.dirname(CHART_FILE), exist_ok=True)
    plt.savefig(CHART_FILE, dpi=150)
    print("Chart saved to %s" % CHART_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
